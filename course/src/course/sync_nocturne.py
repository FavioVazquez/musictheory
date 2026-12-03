"""Score sync for the nocturne track (Chopin, Nocturne in E-flat, Op. 9 No. 2; Frank Lévy, piano, about 2014, CC0).

Score: Mutopia no. 1590 (score-nocturne-mutopia, CC BY-SA 3.0; typeset by Renato Biolcati Rinaldi from G. Schirmer,
1881; LilyPond 2.12.2): a one-eighth pickup, bars 1-31 in 12/8, bar 32 the cadenza (written without bar lines), bars
33-34. The studio's LilyPond reader does not take some of the 2.12 file, so the render reads a copy made by
`prepare()` (written to work/romantic-piano-and-song/nocturne/nocturne-op9-2.ly). The changes, all display or timing
switches (`prepare()` checks that every note name, octave mark, duration and dot is unchanged, in order):
- the eight layout variables that hold only `\\override`s (`dis`, `ddd`, `ttt`, `dpp`, `did`, `dif`, `sot`, `pri`:
  dynamic and text padding, fingering and script placement, the "poco ritard." spanner text) are dropped, both their
  definitions and their uses (the reader parses a variable as music and reads past the override into the next line);
- `\\tiny` before the cadenza's small notes, `\\normalsize` after it, and `\\tupletUp` / `\\tupletDown` (sizes and
  bracket directions the reader does not know) are dropped;
- the cadenza: `\\cadenzaOn` ... `\\cadenzaOff` in each staff becomes `\\set Score.measureLength` to the cadenza's
  written length, 24 quarters (both staves add up to it: 2. s4 2. + 60 sixteenths + 4 eighths above; 8 eighths, d2.,
  s1 s s s s8 s below), and back to 12/8 after it. That is how LilyPond itself treats a cadenza, one bar with no
  bar line inside it; the reader otherwise ignores `\\cadenzaOn` and splits the cadenza into four 12/8 bars, where its
  dotted halves cross bar lines.

Sync, in two steps (piano against piano: the studio render, General MIDI piano, against the recording):
1. chroma DTW (course.align, the same code as `python -m course.align`) over the sounding span gives every score
   onset a first estimate on the recording's clock;
2. each score onset is matched to a detected onset of the recording by dynamic programming (monotonic; a score onset
   may stay unmatched, extra detections are ignored): the score's pitch classes at that onset against the recording's
   onset chroma (rise of the log-CQT, folded to 12 pitch classes), candidates within WINDOW of the DTW estimate, the
   time between consecutive matches kept near what the DTW path's local slope predicts for that score interval (the
   rubato is heavy and the onsets are uneven, so the expected gap is the DTW's own time for that stretch of score,
   not a fixed grid). Matched onsets are anchors; notes and bars are placed by linear interpolation between anchors.
   Where the matching went astray by a note (FIXED: the end of the stretto in bar 30, the cadenza's opening chords
   and close, bars 33-34), the onset was read off the recording, its rising CQT bins naming the score's notes, and
   pinned; the DTW estimates near it are moved onto it before matching.
Result (2026-11-26): 572 score onsets, 509 matched (12 of them pinned); mean pitch agreement 0.554 at the alignment
against 0.37-0.41 shifted by one to three onsets; onset z +1.91 at 0 s against -0.26 at -30 ms and -0.01 / -0.15
a quarter eighth early / late. Against MEASURE.md's bar starts: 12 of 15 within 0.11 s (bar 4; the rest 0.000);
bars 14, 15 and 25 differ by 0.31, 1.16 and 6.50 s because MEASURE.md is wrong there (DISPUTED: its bar 25 at
182.28 is bar 26; the Coda starts at 175.79).
Checks (written to sync.json "checks"): pitch agreement at the chosen alignment against the same alignment shifted
by one to three score onsets, onset z-scores at zero and shifted offsets, and the bar times against the bar starts
measured on the recording (content/romantic-piano-and-song/MEASURE.md, "Nocturne": nocalign.py's refined onsets and
the notes.py readings).

    uv run --project course python -m course.sync_nocturne --prepare     # write the render input
    STUDIO=... bash course/scripts/render-score.sh course/work/romantic-piano-and-song/nocturne/nocturne-op9-2.ly \
        romantic-piano-and-song nocturne --tempo-bpm 66            # eighth = 132 (the reader's default would be 120)
    uv run --project course python -m course.sync_nocturne               # write work/romantic-piano-and-song/nocturne/sync.json
"""
import json
import re
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
RAW = COURSE / "work/quiet-discs/ch6/score-nocturne-op9-2/mutopia-1590/chopin_nocturne_op9_n2.ly"
WORK = COURSE / "work/romantic-piano-and-song/nocturne"
REC = COURSE / "work/quiet-discs/ch6/chopin-nocturne-op9-2/commons-scf-levy/nocturne-op9-2-levy.flac"
REC_SPAN = (0.9, 268.0)
LAYOUT_VARS = ("dis", "ddd", "ttt", "dpp", "did", "dif", "sot", "pri")
NOTE = re.compile(r"(?<![\\A-Za-z#\"'])([a-g](?:ss|s|ff|f)?)([',]*)(!?)(\d*)(\.*)(?![A-Za-z])")
SR, HOP = 22050, 128
WINDOW = 1.0      # s around the DTW estimate in which a score onset may match
IOI_W = 1.0       # cost per unit |log(time between matches / expected time)|
SKIP_COST = 0.8   # cost of a score onset left unmatched
# Onsets read off the recording (onset_detect hop 128, with the CQT bins that rise there) where the matching alone
# went one note astray: the stretto's last two octaves in bar 30, the closing bar 34, and the
# cadenza (bar 32): its opening, where single low notes of the arpeggio give weak onset chroma and the DTW runs late,
# and its close, where the soft small notes end 2-3 s before the DTW's estimate.
# (bar, eighths from the bar's start, recording seconds, what rises there)
FIXED = [("30", 10, 218.735, "D octave, D7 rises"), ("30", 11, 219.176, "C octave, C7 rises"),
         ("32", 0, 226.227, "C-flat octave over B-flat, B5/B6 and A-sharp5 rise (ff)"),
         ("32", 8, 229.240, "fermata chord, B-flat octave and D5: D5 and A-sharp5 rise"),
         ("32", 14, 231.864, "the small notes' first C-flat (B6/C7 rises; high band from -40 to -26 dB)"),
         ("32", 43.5, 243.179, "the small notes' last C-flat, B5 (C6/B5 rise)"),
         ("32", 44, 243.649, "B-flat5, the last four eighths' first (A-sharp5 rises)"),
         ("32", 46, 244.851, "C5 (C5 rises)"), ("32", 47, 245.826, "D5 (D5 rises)"),
         ("33", 0, 247.846, "bar 33 (Tempo I, pp): E-flat bass with G4/E-flat5, the strongest onset since 229.24"),
         ("34", 0, 254.346, "bar 34, G4/E-flat5 (ppp): D-sharp5 rises (bar 33's last G5 rises at 253.783)"),
         ("34", 3, 256.505, "G5/E-flat6: D-sharp6 rises (the last chord follows at 259.361)")]
EIGHTH_MS = 60000 / 132          # the render's eighth note (--tempo-bpm 66: quarter = 66, eighth = 132)
# bar starts measured on the recording (MEASURE.md, Nocturne): refined onsets where given, else notes.py / DTW
MEASURED = {"1": 2.043, "2": 9.143, "4": 22.75, "5": 30.755, "9": 60.500, "10": 66.978, "11": 74.942, "12": 80.968,
            "13": 88.932, "14": 96.705, "15": 104.10, "16": 109.772, "17": 118.404, "21": 146.170, "25": 182.282}


# MEASURE.md bar starts that the recording's own onsets contradict (read 2026-11-26 with onset_detect hop 128 and the
# CQT bins rising at each onset; the sync agrees with the onsets, not with these three)
DISPUTED = {
    "14": "MEASURE.md 96.705 is bar 14's second sixteenth (B4 among the weakly rising bins); its first, G5, rises "
          "strongly at 96.392",
    "15": "MEASURE.md 104.10 (DTW only, no onset) falls at the end of bar 15's trill on F5 (F/G alternation "
          "103.2-104.1, grace E5 104.33, G5 eighth 104.83); the trill and bar 15 start at 102.93",
    "25": "MEASURE.md 182.282 is bar 26 (E-flat5 again over the A-flat minor chord); bar 25, the Coda, starts at "
          "175.78: E-flat5 175.783, F 177.525, E-flat 178.012, F 178.430, G5 179.069 = e4. f8 e f g2., with A-flat "
          "and C-flat in the chroma 176-178 s; bar 24's B-flat-seventh run 166.7-171.95 comes before it",
}


def _notes(text):
    return [m.groups() for m in NOTE.finditer(text)]


def prepare():
    src = RAW.read_text()
    out = src
    for v in LAYOUT_VARS:                                     # definitions (one line each), then uses
        out, n = re.subn(rf"^[ \t]*{v} = \\(?:once \\)?override[^\n]*\n", "", out, flags=re.M)
        assert n == 1, (v, n)
    out, n = re.subn(r"\\(?:" + "|".join(LAYOUT_VARS) + r")(?![A-Za-z])", "", out)
    print(f"dropped {n} uses of the layout variables")
    for old, new, count in (("\\tiny{", "{", 1), ('\\bar "|" \\normalsize', '\\bar "|"', 1),
                            ("\\tupletUp ", "", 2), ("\\tupletDown ", "", 1),
                            ("\\cadenzaOn", "\\set Score.measureLength = #(ly:make-moment 24 4)", 2),
                            ("\\cadenzaOff", "\\set Score.measureLength = #(ly:make-moment 12 8)", 2)):
        assert out.count(old) == count, (old, out.count(old))
        out = out.replace(old, new)
    a, b = src.index("upper = \\relative"), out.index("upper = \\relative")
    old, new = _notes(src[a:]), _notes(out[b:])
    assert old == new, "notes changed"
    WORK.mkdir(parents=True, exist_ok=True)
    dst = WORK / "nocturne-op9-2.ly"
    dst.write_text(out)
    print(f"wrote {dst} ({len(new)} note tokens unchanged)")


def onset_chroma(frames, L):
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


def align_onsets(E, P, C, T, last_free=True, fixed=None):
    """Score onsets k (expected chroma E[k], DTW estimate P[k]) against detected onsets j (chroma C[j], time T[j]): a
    path through candidate pairs (detected onsets within WINDOW of P[k]) that maximises pitch agreement while keeping
    the time between consecutive matches close to the DTW's time for the same score interval (P[k] - P[k'], floored
    at 40 ms). A score onset may go unmatched (SKIP_COST); unused detections cost nothing. `fixed` {k: seconds} pins
    score onset k to the detection at that time; the estimates P around it are shifted onto it first. Returns
    match[k] = j or -1."""
    import numpy as np
    K = len(E)
    if fixed:   # move the DTW estimates onto the fixed onsets, linearly between them, back to the DTW 6 onsets away
        xs, ys, ks = [], [], sorted(fixed)
        for i, k in enumerate(ks):
            if i == 0 or k - ks[i - 1] > 12:
                xs.append(k - 6), ys.append(0.0)
            xs.append(k), ys.append(fixed[k] - P[k])
            if i == len(ks) - 1 or ks[i + 1] - k > 12:
                xs.append(k + 6), ys.append(0.0)
        P = P + np.interp(np.arange(K), xs, ys, left=0.0, right=0.0)
    cands = [np.where(np.abs(T - P[k]) <= WINDOW)[0] for k in range(K)]
    score = [{int(j): float(E[k] @ C[j]) for j in cands[k]} for k in range(K)]
    for k, t in (fixed or {}).items():                      # a fixed onset: that detection only, and it must be used
        j = int(np.argmin(np.abs(T - t)))
        assert abs(T[j] - t) < 0.02, (k, t, T[j])
        score[k] = {j: 10.0}
    best = [dict() for _ in range(K)]                       # best[k][j] = (total, previous (k', j'))
    for k in range(K):
        for j, s in score[k].items():
            top = (s - SKIP_COST * k, None)
            for d in (1, 2, 3, 4):
                kp = k - d
                if kp < 0:
                    break
                exp = max(0.04, P[k] - P[kp])
                for jp, (tot, _) in best[kp].items():
                    if T[jp] >= T[j]:
                        continue
                    ioi = T[j] - T[jp]
                    pen = 0.0 if (last_free and k == K - 1) else IOI_W * abs(np.log(ioi / exp))
                    v = tot + s - pen - SKIP_COST * (d - 1)
                    if v > top[0]:
                        top = (v, (kp, jp))
            best[k][j] = top
    end_k, end_j, end_v = None, None, -np.inf
    for k in range(K - 1, max(-1, K - 6), -1):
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

    ons = sorted({n[1] for n in notes})
    E = np.zeros((len(ons), 12))
    P = np.zeros(len(ons))
    idx = {t: i for i, t in enumerate(ons)}
    for n in notes:
        E[idx[n[1]], n[3] % 12] = 1
        P[idx[n[1]]] = prior[n[0]]
    E /= np.linalg.norm(E, axis=1, keepdims=True)

    y, _ = librosa.load(REC, sr=SR, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    frames = librosa.onset.onset_detect(onset_envelope=oenv, sr=SR, hop_length=HOP, units="frames")
    Cq = np.abs(librosa.cqt(y, sr=SR, hop_length=HOP, fmin=librosa.note_to_hz("C2"), n_bins=72 * 3, bins_per_octave=36))
    L = np.log1p(1000 * Cq / Cq.max())
    C = onset_chroma(frames, L)
    T = librosa.frames_to_time(frames, sr=SR, hop_length=HOP)

    mstart = {m[1]: m[2] for m in measures}
    fixed = {}
    for bar, e8, t, _ in FIXED:
        k = int(np.argmin([abs(o - (mstart[bar] + e8 * EIGHTH_MS)) for o in ons]))
        assert abs(ons[k] - (mstart[bar] + e8 * EIGHTH_MS)) < 5, (bar, e8)
        fixed[k] = t
    match = align_onsets(E, P, C, T, fixed=fixed)
    got = [k for k in range(len(ons)) if match[k] >= 0]
    anc_v = np.array([ons[k] for k in got], float)
    anc_r = np.array([T[match[k]] for k in got])
    v_end = max(n[2] for n in notes)
    if anc_v[-1] < v_end:                                   # the last chord's ring: follow the DTW path's end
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

    pitch = {}
    for sh in (-3, -2, -1, 0, 1, 2, 3):                    # score onset k against the detected onset of k+sh
        vals = [float(E[k] @ C[match[k + sh]]) for k in got if 0 <= k + sh < len(ons) and match[k + sh] >= 0
                and k not in fixed and k + sh not in fixed]
        pitch[sh] = round(float(np.mean(vals)), 3)
    dtw_bars = {m[1]: m[2] for m in dtw["measures"]}
    bars = {m[1]: m[2] for m in out_measures}
    # bar n's written downbeat; MEASURE.md's bar 1 time is the G5's onset (the downbeat), as for the others
    diffs = {k: [bars[k], v, round(bars[k] - v, 3)] for k, v in MEASURED.items()}
    worst = max(diffs, key=lambda k: abs(diffs[k][2]))
    ok_worst = max((k for k in diffs if k not in DISPUTED), key=lambda k: abs(diffs[k][2]))
    eighth = float(np.median(np.diff([bars[str(b)] for b in range(1, 32)]))) / 12
    checks = {
        "score_onsets": len(ons), "detected_onsets": int(len(T)), "matched": len(got), "fixed": len(fixed),
        "eighth_s_median": round(eighth, 4),
        "onset_z": {f"{s:+.3f}": zat(s) for s in (-eighth / 2, -eighth / 4, -0.03, 0.0, 0.03, eighth / 4, eighth / 2)},
        "pitch_agreement_by_shift": pitch,
        "bars_vs_measure_md": diffs,
        "bars_vs_measure_md_max_abs": [worst, abs(diffs[worst][2])],
        "bars_vs_measure_md_max_abs_undisputed": [ok_worst, abs(diffs[ok_worst][2])],
        "measure_md_disputed": DISPUTED,
        "bars_vs_chroma_dtw_s": {"median_abs": round(float(np.median([abs(bars[k] - dtw_bars[k]) for k in bars])), 3),
                                 "max_abs": round(float(max(abs(bars[k] - dtw_bars[k]) for k in bars)), 3)},
    }
    res = {"notes": out_notes, "measures": out_measures, "method": "chroma-dtw+onsets",
           "rec_span": [out_notes[0][1], out_notes[-1][2]], "path_cost": dtw["path_cost"], "checks": checks,
           "score": {"source": "score-nocturne-mutopia",
                     "render_input": "work/romantic-piano-and-song/nocturne/nocturne-op9-2.ly"}}
    (WORK / "sync.json").write_text(json.dumps(res))
    print(json.dumps(checks, indent=1))
    print(json.dumps({m[1]: m[2] for m in out_measures}))


if __name__ == "__main__":
    prepare() if "--prepare" in sys.argv else sync()
