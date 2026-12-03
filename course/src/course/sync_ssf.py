"""Score sync for "The Stars and Stripes Forever" (Sousa's Band, Edison Amberol 285, November 1909).

Score: Mutopia no. 626 (public domain; John Church 1897 piano edition, typeset by Benjamin Bloomfield), rendered by
the studio with the repeats written out (212 bars, labelled 1-212 in notes.json; 2/2, one half-note beat = 1000 ms of
the render). Printed form and its unfolded bars: introduction 1-4; first strain twice, 5-20 (first ending) and 21-36
(second ending); second strain twice, 37-52 and 53-68 (second ending); trio 69-100; then breakstrain + grandioso trio
twice, 101-124 + 125-156 (first ending) and 157-180 + 181-212 (final ending).

The record plays (content/american-roots/MEASURE.md, from the recording's own repetitions): introduction, A, B once
each, trio soft, breakstrain, trio with piccolo, breakstrain, trio full, then from the top: introduction, A, B, trio
soft, breakstrain, trio full. A and B are played once, so the plan uses the second pass of each (it carries the second
ending, which leads on: the record has the A-flat eighth into the second strain and the held E-flat into the trio).
The soft and piccolo trios are the plain trio (69-100); the full trios are the grandioso (125-156 with the first
ending, which leads back to the introduction; 181-212 with the final ending, whose closing chord falls on beat 2 of
the last bar). The band sounds at written pitch (E-flat, trio A-flat).

Beat-level sync as for Maple Leaf Rag (course.align.beat_sync: 612 tracked half-note beats, 0.441 s, s.d. 14 ms;
the introduction's first downbeat is tracked beat 3), with one correction: the band broadens the last two bars of the
second soft trio by one beat before the second-pass breakstrain. Matching the second pass against the first (the same
music; onset and chroma features, cross-correlation) shows the second pass in step with the tracked grid up to there
and exactly one beat later from the breakstrain on. So score beat n is tracked beat 3 + n up to the soft trio's last
two bars, tracked beat 4 + n from four beats into the breakstrain, the breakstrain's downbeat is placed where it
matches the first breakstrain's, and the beats in between are interpolated.

    uv run --project course python -m course.sync_ssf
"""
import json
from pathlib import Path

import librosa
import numpy as np

from .align import SR, plan_segments

COURSE = Path(__file__).resolve().parents[2]
WORK = COURSE / "work/american-roots/ssf"
REC = COURSE / "assets/raw/upload.wikimedia.org/rec-sousa-ssf.ogg"
FORM = [("i", "Introduction", "1-4"), ("A", "First strain", "21-36"), ("B", "Second strain", "53-68"),
        ("C", "Trio, soft", "69-100"), ("D", "Breakstrain", "101-124"), ("C", "Trio with piccolo", "69-100"),
        ("D", "Breakstrain", "157-180"), ("C", "Trio, full band (grandioso)", "125-156"),
        ("i", "Introduction again", "1-4"), ("A", "First strain", "21-36"), ("B", "Second strain", "53-68"),
        ("C", "Trio, soft", "69-100"), ("D", "Breakstrain", "101-124"), ("C", "Trio, full band (grandioso)", "181-212")]
PLAN = ",".join(p for _, _, p in FORM)
DOWNBEAT = 3          # tracked beat of the introduction's first downbeat
BEAT_MS = 1000        # one half-note beat of the render
HOP = 256


def features(y):
    """Frame features for matching one pass of the record against another: rises of low and high band energy, chroma."""
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    f = librosa.fft_frequencies(sr=SR, n_fft=2048)
    L = np.log1p(S)
    low, high = L[(f > 60) & (f < 400)].mean(0), L[(f > 900) & (f < 4000)].mean(0)
    ch = librosa.feature.chroma_stft(S=S ** 2, sr=SR, hop_length=HOP)
    F = np.vstack([np.diff(low, prepend=low[0]).clip(0) * 3, np.diff(high, prepend=high[0]).clip(0) * 3, ch])
    return (F - F.mean(1, keepdims=True)) / (F.std(1, keepdims=True) + 1e-9)


def match_time(F, t1, t2, w=3.0, search=1.0):
    """Where near t2 the 3-s stretch starting at t1 recurs (cross-correlation): returns (time, correlation)."""
    fr = HOP / SR
    a, n = int(t1 / fr), int(w / fr)
    A = F[:, a:a + n]
    best = max((float((A * F[:, int(t2 / fr) + d:int(t2 / fr) + d + n]).mean()), d)
               for d in range(int(-search / fr), int(search / fr) + 1))
    return round(t2 + best[1] * fr, 3), round(best[0], 3)


def main():
    nj = json.loads((WORK / "index/notes.json").read_text())
    notes, measures = nj["notes"], nj["measures"]
    y, _ = librosa.load(REC, sr=SR, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    _, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=SR, hop_length=HOP, start_bpm=136, tightness=400)
    bt = librosa.frames_to_time(beats, sr=SR, hop_length=HOP)
    ibi = float(np.median(np.diff(bt)))

    segs = plan_segments(measures, PLAN, max(n[2] for n in notes))
    starts, pos = [], 0.0
    for s, e, i, j in segs:
        starts.append(pos)
        pos += (e - s) / BEAT_MS
    brk2 = starts[12]                       # score beat of the second-pass breakstrain's downbeat (496)
    brk1_t = float(bt[DOWNBEAT + int(starts[4])])
    F = features(y)
    brk2_t, brk2_c = match_time(F, brk1_t, float(bt[DOWNBEAT + int(brk2)]))

    # anchors: score beat -> recording time
    anc = [(n, float(bt[DOWNBEAT + n])) for n in range(0, int(brk2) - 4 + 1)]
    anc.append((brk2, brk2_t))
    anc += [(n, float(bt[DOWNBEAT + n + 1])) for n in range(int(brk2) + 4, len(bt) - 1 - DOWNBEAT)]
    ab, at = np.array([a for a, _ in anc], float), np.array([t for _, t in anc])

    def beat_time(b):
        if b > ab[-1]:
            return float(at[-1] + (b - ab[-1]) * ibi)
        return float(np.interp(b, ab, at))

    out_notes, out_measures, sections = [], [], []
    for (s, e, i, j), p in zip(segs, starts):
        for n in notes:
            if s <= n[1] < e:
                out_notes.append([n[0], round(beat_time(p + (n[1] - s) / BEAT_MS), 3),
                                  round(beat_time(p + (min(n[2], e) - s) / BEAT_MS), 3), n[3], n[4]])
        for k in range(i, j + 1):
            out_measures.append([measures[k][0], measures[k][1], round(beat_time(p + (measures[k][2] - s) / BEAT_MS), 3)])
        sections.append([round(beat_time(p), 3), round(beat_time(p + (e - s) / BEAT_MS), 3)])
    out_notes.sort(key=lambda n: n[1])

    # ---- checks ----
    z = (oenv - oenv.mean()) / oenv.std()
    ons = np.array(sorted({n[1] for n in out_notes}))

    def zat(sh):
        fr = np.clip(np.round((ons + sh) * SR / HOP).astype(int), 0, len(z) - 1)
        return round(float(z[fr].mean()), 3)

    ch = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP, bins_per_octave=36)
    grid = np.array([beat_time(b) for b in np.arange(0, pos + 1)])   # the score's beats on the recording
    R = librosa.util.sync(ch, librosa.time_to_frames(grid, sr=SR, hop_length=HOP), aggregate=np.mean)[:, 1:len(grid)]
    Sx = np.zeros((12, len(grid) - 1))
    for n in out_notes:
        k0, k1 = np.searchsorted(grid, n[1], side="right") - 1, np.searchsorted(grid, n[2], side="left")
        for k in range(max(0, k0), min(len(grid) - 1, k1)):
            Sx[n[3] % 12, k] += max(0.0, min(n[2], grid[k + 1]) - max(n[1], grid[k]))
    R /= np.linalg.norm(R, axis=0, keepdims=True) + 1e-9
    Sx /= np.linalg.norm(Sx, axis=0, keepdims=True) + 1e-9

    def corr(a, b, sh, tr=0):
        ks = [k for k in range(a, b) if 0 <= k + sh < R.shape[1] and Sx[:, k].any()]
        return round(float(np.mean([np.roll(R[:, k + sh], -tr) @ Sx[:, k] for k in ks])), 3)

    per_section = []
    for (lab, name, _), p, (s, e, i, j) in zip(FORM, starts, segs):
        a, b = int(p), int(p + (e - s) / BEAT_MS)
        cs = {sh: corr(a, b, sh) for sh in (-2, -1, 0, 1, 2)}
        trs = [corr(a, b, 0, t) for t in range(12)]
        per_section.append([lab, name, cs, int(np.argmax(trs))])
    p1 = [(int(starts[3]), int(starts[11]), 64), (int(starts[4]), int(starts[12]), 48), (int(starts[7]), int(starts[13]), 64)]
    lags = []
    for a, b, nb in p1:                     # second pass against first pass, every two bars, after the correction
        for k in range(0, nb, 4):
            t2 = beat_time(b + k)
            got, c = match_time(F, beat_time(a + k), t2)
            lags.append(round(got - t2, 3))
    checks = {"onset_z": {f"{f:+.4g} beat": zat(f * ibi) for f in (-0.5, -0.25, -0.125, 0, 0.125, 0.25, 0.5)},
              "chroma_by_beat_shift": per_section,
              "second_vs_first_pass_lag_s": {"median_abs": round(float(np.median(np.abs(lags))), 3),
                                             "max_abs": round(float(np.max(np.abs(lags))), 3), "n": len(lags)},
              "breakstrain2_downbeat": {"tracked": round(float(bt[DOWNBEAT + int(brk2)]), 3), "matched": brk2_t,
                                        "corr": brk2_c}}
    res = {"notes": out_notes, "measures": out_measures, "sections": sections,
           "strains": [[k, label, s[0], s[1]] for (k, label, _), s in zip(FORM, sections)],
           "beats": [round(float(x), 3) for x in bt], "ibi_median": round(ibi, 4),
           "ibi_sd": round(float(np.std(np.diff(bt))), 4), "score_beats": pos, "tracked_beats": len(bt),
           "method": "beat+pass-match", "checks": checks,
           "score": {"source": "score-ssf-mutopia626"}}
    (WORK / "sync.json").write_text(json.dumps(res))
    print(json.dumps({k: res[k] for k in ("ibi_median", "ibi_sd", "score_beats", "tracked_beats", "strains")}))
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
