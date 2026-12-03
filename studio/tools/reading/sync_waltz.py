"""Note-level sync of the Chopin waltz (Op. 64 No. 2) engraving to Olga Gurevich's recording (Musopen "Set Chopin Free",
Commons FLAC, Public Domain Mark; sha256 d90a5976...08c9cb), for the Reading music track (reading lane spec 2026-11-29).

The method is the course's for the Nocturne (course/src/course/sync_nocturne.py, read from the main checkout, not
copied): chroma DTW (course.align) of the studio render against the recording gives each score onset a first
estimate; each score onset is then matched to a detected onset of the recording by dynamic programming (pitch classes
of the onset against the recording's onset chroma, the time between matches kept near the DTW's own time for that
stretch); matched onsets are anchors, notes and bars are placed between them by linear interpolation.

    <course venv python> -I tools/reading/sync_waltz.py out/reading/<id>      # writes out/reading/<id>/sync.json

Output: {"notes": [[id, on_s, off_s, midi, staff]], "measures": [[id, n, on_s]]} in recording SECONDS (the shape of the
course's sync.json files; the course turns them into the guide's ms), the method, and checks (pitch agreement at the alignment against shifted alignments,
onset z-scores at zero and shifted offsets)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

COURSE_SRC = Path("<repo>/course/src")
sys.path.insert(0, str(COURSE_SRC))
import course.sync_nocturne as N  # noqa: E402

import os  # noqa: E402
N.IOI_W = float(os.environ.get("WALTZ_IOI_W", N.IOI_W))  # the weight on even gaps between matches (BWV 846's sync used 3.0)

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / "sources/raw/reading/gurevich-op64-2.flac"
REC_SHA = "d90a5976d1ead5acda249ac8073a512ef2549caf0530f294b03b62203a08c9cb"
SR, HOP = 22050, 128


def sounding_span(y, sr, floor_db=-45.0):
    import numpy as np
    import librosa
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    db = 20 * np.log10(rms / rms.max() + 1e-9)
    on = np.where(db > floor_db)[0]
    t = librosa.frames_to_time(on, sr=sr, hop_length=512)
    return max(0.0, float(t[0]) - 0.2), float(t[-1]) + 0.2


def excerpt_end(render, rec_y, start: float) -> float:
    """Where the render's music ends in a recording that plays on past it (Für Elise: the score stops after bar 24, the
    pianist plays the whole piece): open-ended (subsequence) DTW of the render's chroma against the recording's from
    `start`, the recording time the render's last frame lands on."""
    import librosa
    import numpy as np
    from course.align import HOP as AH, SR as ASR, chroma
    r, _ = librosa.load(render, sr=ASR, mono=True)
    y = librosa.resample(rec_y, orig_sr=SR, target_sr=ASR) if SR != ASR else rec_y
    y = y[int(start * ASR):]
    Cr, Cy = chroma(r), chroma(y)
    D, wp = librosa.sequence.dtw(C=1 - Cr.T @ Cy, subseq=True)
    end_frame = int(wp[0][1])  # the path runs backwards: its first row is the render's last frame
    return start + end_frame * AH / ASR


def sync(work: Path, rec: Path = None, rec_sha: str = None, rec_end=None) -> dict:
    import hashlib
    import librosa
    import numpy as np

    rec = rec or REC
    rec_sha = rec_sha or REC_SHA
    got_sha = hashlib.sha256(rec.read_bytes()).hexdigest()
    assert got_sha == rec_sha, f"recording sha256 {got_sha}"
    idx = work / "index"
    render = next(p for p in (idx / "audio-0.mp3", idx / "audio-0.ogg", idx / "audio-0.opus") if p.exists())
    y, _ = librosa.load(rec, sr=SR, mono=True)
    span = sounding_span(y, SR)
    if rec_end == "auto":
        span = (span[0], excerpt_end(render, y, span[0]) + 0.3)
    elif rec_end is not None:
        span = (span[0], float(rec_end))
    dtw_path = work / "dtw.json"
    cmd = [sys.executable, "-m", "course.align", "--render", str(render), "--notes", str(idx / "notes.json"), "--recording", str(rec),
           "--rec-start", f"{span[0]:.3f}", "--rec-end", f"{span[1]:.3f}", "--out", str(dtw_path)]
    subprocess.run(cmd, check=True, cwd=COURSE_SRC)
    dtw = json.loads(dtw_path.read_text())
    nj = json.loads((idx / "notes.json").read_text())
    notes, measures = nj["notes"], nj["measures"]
    # the DTW estimate of each note ROW (a score with repeats plays a note id twice: keyed by id, the first pass took the
    # second pass's time; course.align keeps the rows in notes.json's order)
    assert [r[0] for r in dtw["notes"]] == [r[0] for r in notes], "course.align changed the notes' order"
    prior = [r[1] for r in dtw["notes"]]
    ons = sorted({n[1] for n in notes})
    E = np.zeros((len(ons), 12))
    P = np.zeros(len(ons))
    at = {t: i for i, t in enumerate(ons)}
    for i, n in enumerate(notes):
        E[at[n[1]], n[3] % 12] = 1
        P[at[n[1]]] = prior[i]
    E /= np.linalg.norm(E, axis=1, keepdims=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    frames = librosa.onset.onset_detect(onset_envelope=oenv, sr=SR, hop_length=HOP, units="frames")
    Cq = np.abs(librosa.cqt(y, sr=SR, hop_length=HOP, fmin=librosa.note_to_hz("C2"), n_bins=72 * 3, bins_per_octave=36))
    L = np.log1p(1000 * Cq / Cq.max())
    C = N.onset_chroma(frames, L)
    T = librosa.frames_to_time(frames, sr=SR, hop_length=HOP)
    match = N.align_onsets(E, P, C, T)
    got = [k for k in range(len(ons)) if match[k] >= 0]
    anc_v = np.array([ons[k] for k in got], float)
    anc_r = np.array([T[match[k]] for k in got])
    v_end = max(n[2] for n in notes)
    if anc_v[-1] < v_end:
        anc_r = np.r_[anc_r, max(max(n[2] for n in dtw["notes"]), anc_r[-1] + 0.5)]
        anc_v = np.r_[anc_v, v_end]

    def v2r(ms):  # recording seconds, as the course's sync.json files
        return round(float(np.interp(ms, anc_v, anc_r)), 3)

    # a run the score writes even, placed by the matcher with gaps that differ more than 3.5 times (bars 35, 43, 59 of
    # the first draft: two notes late, four squeezed to 56 ms; reading lane 2026-11-29): that bar's notes are placed in
    # proportion between its measured start and end instead (its bar line times stay as measured)
    mstarts = sorted(m[2] for m in measures)
    evened = []

    def bar_of(ms):
        k = 0
        for i, t in enumerate(mstarts):
            if t <= ms:
                k = i
        return k
    fix = {}
    for k in range(len(mstarts) - 1):
        a, z = mstarts[k], mstarts[k + 1]
        rh = sorted({n[1] for n in notes if n[4] == 1 and a <= n[1] < z})
        sg = [y - x for x, y in zip(rh, rh[1:])]
        if len(rh) < 4 or max(sg) - min(sg) > 2:
            continue
        rg = [v2r(y) - v2r(x) for x, y in zip(rh, rh[1:])]
        if min(rg) > 0 and max(rg) / min(rg) > 3.5:
            fix[k] = (a, z, v2r(a), v2r(z))
            evened.append(k)

    def place(ms):
        k = bar_of(ms)
        if k in fix:
            a, z, ra, rz = fix[k]
            return round(ra + (ms - a) / (z - a) * (rz - ra), 3)
        return v2r(ms)
    rows = [[n[0], place(n[1]), max(place(n[1]) + 0.02, v2r(n[2])) if bar_of(n[2]) != bar_of(n[1]) else place(n[2]), n[3], n[4]] for n in notes]
    out_measures = [[m[0], m[1], v2r(m[2])] for m in measures]
    out_notes = rows
    # the excerpt's last bar, in a recording that plays on (Für Elise: bar 24, then the C section): the matcher can take
    # the next section's chords for its last ones and stretch it (5.1 s for a bar of 1.4). If it runs past 1.5 times what
    # the recent bars predict, its notes are placed in proportion over the predicted length, and that is where it ends
    end_s = v2r(v_end)
    if len(out_measures) > 4:
        import statistics
        rt = [m[2] for m in out_measures]
        rr = [m[2] for m in measures]
        rec_med = statistics.median([b - a for a, b in zip(rt[-6:-1], rt[-5:])])
        ren_med = statistics.median([b - a for a, b in zip(rr[-6:-1], rr[-5:])])
        want = rec_med * (v_end - rr[-1]) / ren_med
        if end_s - rt[-1] > 1.5 * want:
            a, ra = rr[-1], rt[-1]
            span_v = v_end - a

            def last(ms):
                return round(ra + (ms - a) / span_v * want, 3)
            for n, r in zip(notes, rows):  # rows are in notes.json's order, one per played note
                if n[1] >= a:
                    r[1], r[2] = last(n[1]), last(n[2])
            end_s = round(ra + want, 3)
            evened.append("last bar")
    out_notes = sorted(rows, key=lambda n: (n[1], n[4], n[3]))
    z = (oenv - oenv.mean()) / oenv.std()
    mapped = np.array([v2r(t) for t in ons])

    def zat(sh):
        fr = np.clip(np.round((mapped + sh) * SR / HOP).astype(int), 0, len(z) - 1)
        return round(float(z[fr].mean()), 3)

    pitch = {}
    for sh in (-3, -2, -1, 0, 1, 2, 3):
        vals = [float(E[k] @ C[match[k + sh]]) for k in got if 0 <= k + sh < len(ons) and match[k + sh] >= 0]
        pitch[sh] = round(float(np.mean(vals)), 3)
    bars = [m[2] for m in out_measures]
    checks = {"evened_bars": [measures[k][1] if isinstance(k, int) else k for k in evened],
              "score_onsets": len(ons), "detected_onsets": int(len(T)), "matched": len(got), "rec_span_s": span,
              "onset_z": {f"{s:+.3f}": zat(s) for s in (-0.1, -0.05, -0.03, 0.0, 0.03, 0.05, 0.1)},
              "pitch_agreement_by_shift": pitch, "bars_monotonic": all(b2 > b1 for b1, b2 in zip(bars, bars[1:])),
              "path_cost": dtw.get("path_cost")}
    res = {"notes": out_notes, "measures": out_measures, "end_s": end_s,  # where the score's last bar ends on the recording "method": "chroma-dtw+onsets (course.sync_nocturne's)",
           "recording": {"file": rec.name, "sha256": rec_sha}, "checks": checks}
    (work / "sync.json").write_text(json.dumps(res), encoding="utf-8")
    print(json.dumps(checks, indent=1))
    return res


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--rec", help="another recording (default: Gurevich's waltz)")
    ap.add_argument("--sha", help="its sha256")
    ap.add_argument("--rec-end", help="seconds, or auto: where the score's music ends in a recording that plays on")
    a = ap.parse_args()
    sync(Path(a.work).resolve(), Path(a.rec).resolve() if a.rec else None, a.sha, a.rec_end)
