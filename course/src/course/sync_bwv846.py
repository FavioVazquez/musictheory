"""Score sync for the Bach prelude track (Prelude in C major, BWV 846; Kimiko Ishizaka, piano, 2015, CC0).

Score: Mutopia no. 5 (public domain; typeset by Tobias Erbsland), 35 bars, without the bar Schwencke added after
bar 22, which matches the recording. The studio's LilyPond reader does not take two things in that file, so the
render reads a copy made by `prepare()` (written to work/how-to-listen/bwv846/wtk1-prelude1.ly): the line
`\\pointAndClickOff` (a display switch; the reader then skips the `right = {` assignment after it) is dropped, and the
right hand's `\\transpose c c' { ... }` is written out (every right-hand note one octave higher, the wrapper removed).
No note name, duration or spelling changes (`prepare()` checks the note names).

Sync, in two steps (piano against piano: the studio render, General MIDI piano, against the recording):
1. chroma DTW (course.align, the same code as `python -m course.align`) over the sounding span 1.2-160 s gives every
   score onset a first estimate on the recording's clock (good to a few tenths of a second: inside a bar the chord,
   and so the chroma, does not change);
2. each of the 545 score onsets (one per sixteenth, then the final chord) is matched to a detected onset of the
   recording by dynamic programming (monotonic; a score onset may stay unmatched, extra detections are ignored): the
   score's new pitch classes against the recording's onset chroma (rise of the log-CQT, folded to 12 pitch classes),
   candidates within 0.8 s of the DTW estimate, the time between consecutive matches kept near the local sixteenth
   (the DTW path's slope over two bars). Matched onsets are anchors; notes and bars are placed by linear interpolation
   between anchors.
Checks (written to sync.json "checks"): pitch agreement at the chosen alignment against the same alignment shifted by
one to three sixteenths, onset z-scores at zero and shifted offsets (as for Maple Leaf Rag), and the bar times read
off the spectrogram (content/how-to-listen/MEASURE.md).

    uv run --project course python -m course.sync_bwv846 --prepare     # write the render input
    STUDIO=... bash course/scripts/render-score.sh course/work/how-to-listen/bwv846/wtk1-prelude1.ly how-to-listen bwv846
    uv run --project course python -m course.sync_bwv846               # write work/how-to-listen/bwv846/sync.json
"""
import json
import re
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
RAW = COURSE / "assets/raw/www.mutopiaproject.org/score-bwv846-mutopia.ly"
WORK = COURSE / "work/how-to-listen/bwv846"
REC = COURSE / "assets/raw/upload.wikimedia.org/rec-ishizaka-wtc1-p1.ogg"
REC_SPAN = (1.2, 160.0)
NOTE = re.compile(r"(?<![\\A-Za-z])([a-g](?:isis|eses|is|es)?)([',]*)(?=[\d\s\]\[>~|!]|$)")
SR, HOP = 22050, 128
WINDOW = 0.8      # s around the DTW estimate in which a score onset may match
IOI_W = 3.0       # cost per unit |log(time between matches / expected time)|
SKIP_COST = 0.8   # cost of a score onset left unmatched


def _up_octave(m):
    name, octs = m.group(1), m.group(2)
    return name + (octs[1:] if octs.startswith(",") else octs + "'")


def prepare():
    src = RAW.read_text()
    out = re.sub(r"^\\pointAndClickOff\s*\n", "", src, flags=re.M)
    a, b = out.index("right = {"), out.index("left = {")
    right = out[a:b]
    t0 = right.index("\\transpose c c' {")
    body_start = t0 + len("\\transpose c c' {")
    body_end = right.rstrip().rstrip("}").rstrip().rindex("}")      # the transpose block's closing brace
    body = right[body_start:body_end]
    lines = []
    for ln in body.split("\n"):
        code, _, comment = ln.partition("%")
        if re.match(r"\s*\\(clef|tempo|set|time)", code) or not code.strip():
            lines.append(ln)
            continue
        lines.append(NOTE.sub(_up_octave, code) + (("%" + comment) if comment else ""))
    out = out[:a] + right[:t0] + "\n".join(lines) + right[body_end + 1:] + out[b:]
    WORK.mkdir(parents=True, exist_ok=True)
    dst = WORK / "wtk1-prelude1.ly"
    dst.write_text(out)
    old = [m.group(1) for m in NOTE.finditer(body.split('\\clef "violin"', 1)[1])]
    new = [m.group(1) for m in NOTE.finditer("\n".join(lines).split('\\clef "violin"', 1)[1])]
    assert old == new, "note names changed"
    print(f"wrote {dst} ({len(new)} right-hand notes, one octave up)")


def onset_chroma(y, frames, L):
    """Rise of the log-CQT just after each onset frame, folded to 12 pitch classes (unit length)."""
    import numpy as np
    out = []
    for f in frames:
        d = np.maximum(0, L[:, f + 2:f + 5].mean(1) - L[:, max(0, f - 5):max(1, f - 1)].mean(1))
        s = d.reshape(-1, 3).max(1)
        ch = np.zeros(12)
        for i, v in enumerate(s):
            ch[i % 12] += v
        out.append(ch / (np.linalg.norm(ch) + 1e-9))
    return np.array(out)


def align_onsets(E, P, C, T, last_free=True):
    """Score onsets k (expected chroma E[k], DTW estimate P[k], one sixteenth apart) against detected onsets j (chroma
    C[j], time T[j]): a path through candidate pairs (detected onsets within WINDOW of P[k]) that maximises pitch
    agreement while keeping the time between consecutive matches close to the local sixteenth (the DTW path's slope
    over two bars). A score onset may go unmatched (a missed detection: SKIP_COST); unused detections cost nothing.
    Returns match[k] = j or -1."""
    import numpy as np
    K = len(E)
    m = 8
    per = np.array([(P[min(K - 2, k + m)] - P[max(0, k - m)]) / (min(K - 2, k + m) - max(0, k - m)) for k in range(K)])
    cands = [np.where(np.abs(T - P[k]) <= WINDOW)[0] for k in range(K)]
    score = [{int(j): float(E[k] @ C[j]) for j in cands[k]} for k in range(K)]
    best = [dict() for _ in range(K)]                       # best[k][j] = (total, previous (k', j'))
    for k in range(K):
        for j, s in score[k].items():
            top = (s - SKIP_COST * k, None)                 # start here (earlier onsets unmatched)
            for d in (1, 2, 3):
                kp = k - d
                if kp < 0:
                    break
                for jp, (tot, _) in best[kp].items():
                    if T[jp] >= T[j]:
                        continue
                    ioi = T[j] - T[jp]
                    pen = 0.0 if (last_free and k == K - 1) else IOI_W * abs(np.log(ioi / (d * per[k])))
                    v = tot + s - pen - SKIP_COST * (d - 1)
                    if v > top[0]:
                        top = (v, (kp, jp))
            best[k][j] = top
    end_k, end_j, end_v = None, None, -np.inf
    for k in range(K - 1, max(-1, K - 4), -1):
        for j, (tot, _) in best[k].items():
            v = tot - SKIP_COST * (K - 1 - k)
            if v > end_v:
                end_k, end_j, end_v = k, j, v
    match = [-1] * K
    node = (end_k, end_j)
    while node is not None:
        k, j = node
        match[k] = j
        node = best[k][j][1]
    return match


def sync():
    import librosa
    import numpy as np

    dtw_path = WORK / "dtw.json"
    cmd = [sys.executable, "-m", "course.align", "--render", str(WORK / "index/audio-0.ogg"),
           "--notes", str(WORK / "index/notes.json"), "--recording", str(REC),
           "--rec-start", str(REC_SPAN[0]), "--rec-end", str(REC_SPAN[1]), "--out", str(dtw_path)]
    subprocess.run(cmd, check=True, cwd=COURSE / "src")
    dtw = json.loads(dtw_path.read_text())
    nj = json.loads((WORK / "index/notes.json").read_text())
    notes, measures = nj["notes"], nj["measures"]
    prior = {n[0]: n[1] for n in dtw["notes"]}

    # score onsets: render ms -> expected pitch classes, DTW estimate on the recording
    ons = sorted({n[1] for n in notes})
    E = np.zeros((len(ons), 12))
    P = np.zeros(len(ons))
    idx = {t: i for i, t in enumerate(ons)}
    for n in notes:
        E[idx[n[1]], n[3] % 12] = 1
        P[idx[n[1]]] = prior[n[0]]
    E /= np.linalg.norm(E, axis=1, keepdims=True)

    # recording onsets and their chroma
    y, _ = librosa.load(REC, sr=SR, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    frames = librosa.onset.onset_detect(onset_envelope=oenv, sr=SR, hop_length=HOP, units="frames")
    Cq = np.abs(librosa.cqt(y, sr=SR, hop_length=HOP, fmin=librosa.note_to_hz("C2"), n_bins=72 * 3, bins_per_octave=36))
    L = np.log1p(1000 * Cq / Cq.max())
    C = onset_chroma(y, frames, L)
    T = librosa.frames_to_time(frames, sr=SR, hop_length=HOP)

    match = align_onsets(E, P, C, T)
    got = [k for k in range(len(ons)) if match[k] >= 0]
    anc_v = np.array([ons[k] for k in got], float)
    anc_r = np.array([T[match[k]] for k in got])
    # beyond the last anchor (the final chord's ring), follow the DTW path's end
    v_end = max(n[2] for n in notes)
    if anc_v[-1] < v_end:
        anc_r = np.r_[anc_r, max(max(n[2] for n in dtw["notes"]), anc_r[-1] + 0.5)]
        anc_v = np.r_[anc_v, v_end]

    def v2r(ms):
        return round(float(np.interp(ms, anc_v, anc_r)), 3)

    out_notes = sorted(([n[0], v2r(n[1]), v2r(n[2]), n[3], n[4]] for n in notes), key=lambda n: n[1])
    out_measures = [[m[0], m[1], v2r(m[2])] for m in measures]

    # ---- checks ----
    z = (oenv - oenv.mean()) / oenv.std()
    mapped = np.array([v2r(t) for t in ons])

    def zat(sh):
        fr = np.clip(np.round((mapped + sh) * SR / HOP).astype(int), 0, len(z) - 1)
        return round(float(z[fr].mean()), 3)

    six = float(np.median(np.diff(mapped[:528])))          # a sixteenth on the recording (bars 1-33)
    pitch = {}
    for sh in (-3, -2, -1, 0, 1, 2, 3):                    # score onset k against the detected onset of k+sh
        vals = [float(E[k] @ C[match[k + sh]]) for k in got if 0 <= k + sh < len(ons) and match[k + sh] >= 0]
        pitch[sh] = round(float(np.mean(vals)), 3)
    dtw_bars = {m[1]: m[2] for m in dtw["measures"]}
    bars = {m[1]: m[2] for m in out_measures}
    measured = {"3": 10.00, "19": 79.39, "23": 97.01, "24": 101.60}
    checks = {
        "score_onsets": len(ons), "detected_onsets": int(len(T)), "matched": len(got),
        "sixteenth_s": round(six, 4),
        "onset_z": {f"{s:+.3f}": zat(s) for s in (-six / 2, -six / 4, -0.03, 0.0, 0.03, six / 4, six / 2)},
        "pitch_agreement_by_shift": pitch,
        "bars_vs_measure_md": {k: [bars[k], v, round(bars[k] - v, 3)] for k, v in measured.items()},
        "bars_vs_chroma_dtw_s": {"median_abs": round(float(np.median([abs(bars[k] - dtw_bars[k]) for k in bars])), 3),
                                 "max_abs": round(float(max(abs(bars[k] - dtw_bars[k]) for k in bars)), 3)},
    }
    res = {"notes": out_notes, "measures": out_measures, "method": "chroma-dtw+onsets",
           "rec_span": [out_notes[0][1], out_notes[-1][2]], "path_cost": dtw["path_cost"], "checks": checks,
           "score": {"source": "score-bwv846-mutopia", "render_input": "work/how-to-listen/bwv846/wtk1-prelude1.ly"}}
    (WORK / "sync.json").write_text(json.dumps(res))
    print(json.dumps(checks, indent=1))
    print(json.dumps({k: bars[k] for k in ("1", "2", "3", "4", "5", "19", "23", "24", "31", "32", "33", "34", "35")}))


if __name__ == "__main__":
    prepare() if "--prepare" in sys.argv else sync()
