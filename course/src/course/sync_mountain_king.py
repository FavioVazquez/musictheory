"""Score sync for the mountain-king track (Grieg, In the Hall of the Mountain King; Musopen Symphony, 2012, PDM).

Score: Mutopia no. 1888 (score-mountain-king-mutopia, public domain; Grieg's own piano version, The University
Society, 1918; typeset by Coyau, LilyPond 2.16.1): 88 bars of 4/4, bar 1 the held F-sharp under a fermata. The studio's
LilyPond reader does not take three things in the file, so the render reads a copy made by `prepare()` (written to
work/opera-orchestra-nations/mountain-king/mountain-king.ly). The changes (`prepare()` checks that every note name,
octave mark, duration and dot from `rightOne` on is unchanged, in order):
- `\\include "articulate.ly"` is dropped (a LilyPond system file that only shapes the second, MIDI-only `\\score`; the
  reader looks for it beside the score and stops);
- `\\partcombine \\rightOne \\rightTwo` becomes `<< \\rightOne \\\\ \\rightTwo >>` (the same two voices on the upper
  staff, drawn as two voices instead of merged; the reader does not know `\\partcombine`). Unisons between the two
  voices now sound twice in the render (8 notes);
- `\\repeat tremolo 4` (three times: the left hand's B tremolo in bars 86-87) becomes `\\repeat unfold 4`, the
  written-out sixteenths LilyPond's own MIDI plays (the reader does not know tremolo repeats).
Reader behaviour seen, not patched: `\\ottava` is read past, so bars 50-86 are engraved at sounding pitch with ledger
lines instead of under "8va" (pitches are right); each `\\appoggiatura` takes the first half of its main note's beat
(grace notes on the beat, the chord an eighth later).

Sync (the render, General MIDI piano at quarter = 138, against an orchestra: the orchestration doubles and moves
octaves, and the piece speeds up from about 105 to over 230 beats a minute, so the match is on pitch classes and on
onsets, not on notes):
1. chroma DTW (course.align, the same code as `python -m course.align`) over 0.3-151.5 s; its bar times, smoothed by
   a robust cubic spline (knots every 6 bars, outliers down-weighted: the DTW loses its way in bars 26-29, where the
   piano's sixteenth figures have no counterpart in the orchestra), give each beat a window of +-0.8 bar;
2. a beat-level dynamic programme places every quarter from bar 2 to bar 74: each beat on a frame of the onset
   envelope (hop 128), scored by the envelope there plus the agreement between the score's pitch classes on that
   beat and the recording's onset chroma (rise of the log-CQT folded to 12 classes), with a second-order tempo term
   (the log ratio of consecutive beat lengths) so the accelerando is followed but a beat cannot be dropped or added
   (a first-order version slipped by a beat in bars 22-25, and with narrower windows lost the true bar 24 at 53.65 s);
3. from bar 74 the music is crash chords and rests, a roll and a final chord, where onset strength is not a beat
   track: those onsets are read off the recording and pinned (FIXED, with evidence). The recording plays three crash
   bars (134.00, 135.15, 136.10 s) where this piano version has two (bars 74-75); the third has no bar in the score,
   so bar 75's rest is held through it. Bar 1 is pinned to the held F-sharp's start.
Beats and pins are anchors; notes and bars are placed by linear interpolation between them (an eighth note falls
half way between its beats).
Result (2026-11-26): 727 score onsets; 288 beats placed (bars 2-73), 21 onsets pinned. Pitch agreement 0.507 at the
alignment against 0.407-0.434 shifted by one to three onsets; best beat shift 0 in 17 of 18 four-bar blocks (bars
58-61: +1 by 0.005, a tie; the bass there agrees with 0). Onset z +1.10 at 0 s against +0.50 at +30 ms and +0.03 at
-30 ms. The local tempo matches tempo_windows.py within 2.2 beats a minute from 54 to 96 s (152 against 143.6 at
90-102 s, 161.5 against 156.6 at 96-108 s, where the windows straddle the jump into Più vivo). Against MEASURE.md's
undisputed times the largest difference is 0.28 s (bar 18, 40.22 against the allmatch return at 39.94); bar 50
differs by 1.92 s and the "pause" and the first of the "two crashes" are not what MEASURE.md calls them (DISPUTED).
Checks (sync.json "checks"): pitch agreement at the alignment against the same alignment shifted by one to three score
onsets, and per 4-bar block against shifts of one to four beats; onset z at the mapped onsets and shifted; the bass
evidence for bar parity in the tutti (where onset chroma is weak): the F-sharp bass of tune bars 53, 57 and 69 and
the D bass of bars 41 and 45; section and bar times against content/opera-orchestra-nations/MEASURE.md and the local
tempo against its tempo_windows.py figures.

    uv run --project course python -m course.sync_mountain_king --prepare     # write the render input
    STUDIO=... bash course/scripts/render-score.sh \\
        course/work/opera-orchestra-nations/mountain-king/mountain-king.ly opera-orchestra-nations mountain-king \\
        --tempo-bpm 138
    uv run --project course python -m course.sync_mountain_king               # write .../mountain-king/sync.json
"""
import json
import re
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[2]
RAW = COURSE / "work/quiet-discs/ch7/score-mountain-king/mutopia-1888/Dans_l_antre_du_roi_de_la_montagne.ly"
WORK = COURSE / "work/opera-orchestra-nations/mountain-king"
PREPARED = WORK / "mountain-king.ly"
REC = COURSE / "work/quiet-discs/ch7/grieg-mountain-king/ia-musopen/mountain-king-musopen.flac"
REC_SHA256 = "1c1be6b3e0042ee031cee42a8d151b04c78bfccf3126c4de6271e7b2fdcb6937"
REC_SPAN = (0.3, 151.5)
# a Dutch note name (fis, bes, eis, ...) with octave marks, duration and dots; rests and spacers are not notes
NOTE = re.compile(r"(?<![\\A-Za-z#\"'])([a-g](?:isis|eses|is|es|s)?)([',]*)(!?)(\d*)(\.*)(?![A-Za-z])")
SR, HOP = 22050, 128
QUARTER_MS = 60000 / 138   # the render's quarter (--tempo-bpm 138, the score's "Alla marcia molto marcato")
WINDOW = 0.8               # bars either side of the smoothed DTW in which a beat may fall
STEP = 3                   # candidate frames every 3 hops (17 ms)
L1 = 1.0                   # cost per unit (log(beat / smoothed DTW beat))^2
L2 = 20.0                  # cost per unit (log(beat / previous beat))^2
BETA = 1.5                 # weight of the pitch agreement against the onset envelope (z units)
DP_END = ("74", 0)         # the beat programme runs from bar 2's downbeat to this pinned beat
# Onsets read off the recording (onset_strength / onset_detect, hop 128; levels from a 36-bin-per-octave CQT, whose
# low bins smear by up to +-0.4 s, so low-note levels only confirm what the onset envelope times):
# (bar, quarters from the bar's start in the render, recording seconds, evidence). A grace-note chord is pinned at
# its main chord (quarter 1.5: the reader gives the grace notes the first half of beat 2).
FIXED = [
    ("1", 0, 0.48, "the held F-sharp: F#4 from -88 dB (0.45 s) to -52 dB (0.55 s)"),
    ("74", 0, 134.00, "bar 74's low B: the tenth beat of the steady 0.30-s beat that runs from bar 69's downbeat (127.88; "
                      "tune bar D, F-sharp bass 127.95-128.9 s as in bars 53 and 57): 127.88 128.20 128.56 128.82 129.17 "
                      "129.43 129.82 130.05 130.40 130.67 131.00 131.29 131.62 131.91 132.24 132.53 132.82 133.10 133.45 "
                      "133.70 134.00"),
    ("74", 1.5, 134.28, "bar 74's chord: onset z 7.0, then the rest (total level -3.5 dB at 134.35, -28.6 dB at 135.05)"),
    ("75", 0, 135.15, "after the rest: onset z 7.5"),
    ("75", 1.5, 135.42, "chord: onset z 9.3, then a rest (-22.7 dB at 136.0); a third crash, 136.10 and 136.37 (z 13.2, "
                        "5.4), has no bar in this score"),
    ("76", 0, 137.12, "the tune again, soft (total -18 dB) after the third crash's rest (-24 dB at 137.05)"),
    ("78", 0, 139.10, "crash: onset z 4.0"), ("78", 1.5, 139.35, "chord: z 4.5"),
    ("79", 0, 140.05, "crash: z 4.1"), ("79", 1.5, 140.29, "chord: z 4.3"),
    ("80", 0, 141.04, "the tune again (onsets 141.04, 141.08)"),
    ("82", 0, 142.98, "crash: z 2.1"), ("82", 1.5, 143.22, "chord: z 4.8"),
    ("83", 0, 143.92, "crash: z 5.6"), ("83", 1.5, 144.14, "chord: z 4.1"),
    ("84", 0, 144.86, "the eight repeated chords of bars 84-85, every 0.25 s: 144.86 145.11 145.37 145.62 145.87 146.13 "
                      "146.38 146.63"),
    ("85", 0, 145.87, "bar 85's first chord"), ("85", 3, 146.63, "bar 85's last chord"),
    ("86", 2, 147.25, "the roll on B (the score's B tremolo): B2 rises out of the chords' decay from 147.1-147.3 (-53 dB) "
                      "and swells to 0 dB at 148.7"),
    ("88", 0, 149.54, "the final low B: onset z 9.5, B1 from -31 to -23 dB"),
    ("88", 1.5, 149.84, "the final chord: z 2.7, high bins (B5, C#7) rising"),
]
END = 150.9   # the last chord's ring: total level below -30 dB from 150.9 s (MEASURE.md: silence from 151 s)
# MEASURE.md ("In the Hall of the Mountain King") times against the score event they describe:
# (label, bar, quarter, seconds, what MEASURE.md says)
MEASURED = [
    ("tune begins", "2", 0, 4.2, "The tune begins at 4.2 s, low"),
    ("tune back on its first notes", "18", 0, 39.94, "allmatch: the tune back on its starting notes at 39.9 s"),
    ("higher", "26", 1, 58.6, "Higher from 58.6 s (the high band rises; onsets 58.392, 58.613)"),
    ("whole orchestra", "50", 0, 100.1, "The whole orchestra from 100.1 s"),
    ("pause", "86", 2, 147.0, "a pause 147.0-147.9 s"),
    ("last crash", "88", 0, 149.537, "two last crashes: onsets 148.271 and 149.537"),
]
# local tempo by tempo_windows.py (12-s windows), beats a minute (MEASURE.md)
TEMPO_WINDOWS = {(54, 66): 112, (60, 72): 117.5, (66, 78): 123, (72, 84): 126, (78, 90): 132.5, (84, 96): 139.7,
                 (90, 102): 143.6, (96, 108): 156.6}
# MEASURE.md readings the score and the recording's onsets contradict (read 2026-11-26)
DISPUTED = {
    "whole orchestra": "100.1 s is bar 48's fourth beat (bar 48 98.99, bar 49 100.50), in the crescendo's last two bars "
                       "(the descending octave bass of bars 48-49); the tune's fortissimo statement (Più vivo, bar 50) "
                       "starts at 102.02 s, where the total level reaches -4.6 dB (-13.0 at 100.0)",
    "pause": "the music does not stop at 147.0: the decay of bar 85's chords (146.7-147.1) runs into the roll on B of "
             "the score's bars 86-87 (B tremolo, crescendo): B2 rises from -53 dB (147.1) to -37 (147.6), -22 (148.0) and "
             "0 dB (148.7), total level -33 dB at 147.5; the low level 147.0-147.9 is the roll's soft start",
    "second-last crash": "148.271 is inside the roll's crescendo (bar 87; B2 -17 dB at 148.2, peak 0 dB at 148.7, no new "
                         "pitch: the strongest bins stay B2, A#2, C3); the score has one final event, bar 88: the low B at "
                         "149.54 and its chord at 149.84",
}
# MEASURE.md events that are not bar times but are read here: the high instruments enter on bar 26's second beat
NOTES = [
    "bar 26's downbeat is 58.12 s (the low B, onsets 58.10/58.13; total level -35.1 dB at 57.9 -> -25.8 at 58.1); "
    "the high band (above G5) rises at 58.6-58.7 (-66 -> -47 dB) with F#5/D5, the score's <fis d'> on beat 2 (58.64): "
    "MEASURE.md's 58.6 is that beat",
    "the recording plays three crash bars (134.00/134.28, 135.15/135.42, 136.10/136.37) where the piano version has two "
    "(bars 74-75); the third has no bar in the score, and bar 75's rest is held through it",
]


def _notes(text):
    return [m.groups() for m in NOTE.finditer(text)]


def prepare():
    src = RAW.read_text()
    out = src
    for old, new, count in (("\\partcombine \\rightOne \\rightTwo", "<< \\rightOne \\\\ \\rightTwo >>", 2),
                            ("\\repeat tremolo 4", "\\repeat unfold 4", 3),
                            ('\\include "articulate.ly"\n', "", 1)):
        assert out.count(old) == count, (old, out.count(old))
        out = out.replace(old, new)
    a, b = src.index("rightOne = \\relative"), out.index("rightOne = \\relative")
    old, new = _notes(src[a:]), _notes(out[b:])
    assert old == new, "notes changed"
    WORK.mkdir(parents=True, exist_ok=True)
    PREPARED.write_text(out)
    print(f"wrote {PREPARED} ({len(new)} note tokens unchanged)")


def features():
    """Onset envelope (z), its +-1 frame maximum, the log-CQT (C1, 84 semitones, 3 bins each) and, for every frame,
    the onset chroma: the rise of the log-CQT (frames +2..+5 against -5..-1), folded to 12 classes, unit length."""
    import librosa
    import numpy as np
    y, _ = librosa.load(REC, sr=SR, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP)
    z = (oenv - oenv.mean()) / oenv.std()
    zm = np.maximum.reduce([np.roll(z, s) for s in (-1, 0, 1)])
    Cq = np.abs(librosa.cqt(y, sr=SR, hop_length=HOP, fmin=librosa.note_to_hz("C1"), n_bins=84 * 3, bins_per_octave=36))
    L = np.log1p(1000 * Cq / Cq.max())
    n = L.shape[1]
    cs = np.cumsum(np.pad(L, ((0, 0), (1, 0))), axis=1)

    def wmean(a, b):
        f = np.arange(n)
        lo = np.clip(f + a, 0, n - 1)
        hi = np.maximum(np.clip(f + b, 1, n), lo + 1)
        return (cs[:, hi] - cs[:, lo]) / (hi - lo)

    R = np.maximum(0, wmean(2, 5) - wmean(-5, -1)).reshape(-1, 3, n).max(1)
    RC = np.zeros((12, n))
    for i in range(R.shape[0]):
        RC[i % 12] += R[i]
    RC /= np.linalg.norm(RC, axis=0, keepdims=True) + 1e-9
    LdB = 20 * np.log10(Cq / Cq.max() + 1e-6)
    return z, zm, RC, LdB


def beat_dp(prior, per, pins, obs, nb):
    """Beat k (0..nb-1) on a frame: candidates every STEP frames within WINDOW bars of prior[k] (a pinned beat: one
    frame); maximise sum obs(k, frame) - L1 (log(d_k / per_k))^2 - L2 (log(d_k / d_k-1))^2, d_k the k-th beat length.
    Returns the beat times."""
    import numpy as np
    cands = []
    for k in range(nb):
        if k in pins:
            cands.append(np.array([int(round(pins[k] * SR / HOP))]))
            continue
        half = WINDOW * 4 * per[k]
        cands.append(np.arange(max(0, int((prior[k] - half) * SR / HOP)), int((prior[k] + half) * SR / HOP), STEP))
    ts = [c * HOP / SR for c in cands]
    D = ts[1][:, None] - ts[0][None, :]
    V = np.where(D > 0.1, obs(1, cands[1])[:, None] + obs(0, cands[0])[None, :]
                 - L1 * np.log(np.maximum(D, 1e-3) / per[1]) ** 2, -np.inf)
    backs = [None, None]
    for k in range(2, nb):
        lD1 = np.log(np.maximum(ts[k][:, None] - ts[k - 1][None, :], 1e-3))
        lD0 = np.log(np.maximum(ts[k - 1][:, None] - ts[k - 2][None, :], 1e-3))
        tot = V[None, :, :] - L2 * (lD1[:, :, None] - lD0[None, :, :]) ** 2
        h = np.argmax(tot, axis=2)
        best = np.take_along_axis(tot, h[:, :, None], 2)[:, :, 0]
        ok = (ts[k][:, None] - ts[k - 1][None, :]) > 0.1
        V = np.where(ok, best + obs(k, cands[k])[:, None] - L1 * (lD1 - np.log(per[k])) ** 2, -np.inf)
        backs.append(h)
    i, j = np.unravel_index(np.argmax(V), V.shape)
    path = [0] * nb
    path[-1], path[-2] = int(i), int(j)
    for k in range(nb - 1, 1, -1):
        path[k - 2] = int(backs[k][path[k], path[k - 1]])
    return np.array([ts[k][path[k]] for k in range(nb)])


def sync():
    import hashlib

    import numpy as np
    from scipy.interpolate import LSQUnivariateSpline

    assert hashlib.sha256(REC.read_bytes()).hexdigest() == REC_SHA256, "recording changed"
    dtw_path = WORK / "dtw.json"
    cmd = [sys.executable, "-m", "course.align", "--render", str(WORK / "index/audio-0.ogg"),
           "--notes", str(WORK / "index/notes.json"), "--recording", str(REC),
           "--rec-start", str(REC_SPAN[0]), "--rec-end", str(REC_SPAN[1]), "--out", str(dtw_path)]
    subprocess.run(cmd, check=True, cwd=COURSE / "src")
    dtw = json.loads(dtw_path.read_text())
    nj = json.loads((WORK / "index/notes.json").read_text())
    notes, measures = nj["notes"], nj["measures"]
    mstart = {m[1]: m[2] for m in measures}
    dtw_bars = {m[1]: m[2] for m in dtw["measures"]}
    z, zm, RC, LdB = features()

    def pos(bar, q):
        return mstart[bar] + q * QUARTER_MS

    # ---- 1. the smoothed DTW: bar times -> beat prior ----
    bno = np.array([int(m[1]) for m in dtw["measures"]], float)
    btm = np.array([m[2] for m in dtw["measures"]])
    sel = (bno >= 2) & (bno <= 86)
    x, yv, w = bno[sel], btm[sel], np.ones(int(sel.sum()))
    for _ in range(8):
        spl = LSQUnivariateSpline(x, yv, np.arange(6, 84, 6.0), w=w, k=3)
        r = yv - spl(x)
        w = 1 / np.maximum(1, np.abs(r) / (2.5 * (np.median(np.abs(r)) + 1e-3))) ** 2
    b0 = pos("2", 0)
    nb = int(round((pos(*DP_END) - b0) / QUARTER_MS)) + 1
    prior = spl(2 + np.arange(nb) / 4)
    per = np.gradient(prior)
    pin_t = {(b, q): t for b, q, t, _ in FIXED}
    pins = {nb - 1: pin_t[DP_END]}
    off = pins[nb - 1] - prior[-1]                          # the prior onto the end pin, back to the spline 16 beats before
    prior = prior + off * np.clip(1 - (nb - 1 - np.arange(nb)) / 16, 0, 1)

    # ---- 2. the beat programme ----
    E = np.zeros((nb, 12))
    for n in notes:
        k = (n[1] - b0) / QUARTER_MS
        if n[1] >= b0 - 1 and abs(k - round(k)) < 0.01 and round(k) < nb:
            E[int(round(k)), n[3] % 12] = 1
    has = E.sum(1) > 0
    E[has] /= np.linalg.norm(E[has], axis=1, keepdims=True)

    def obs(k, fr):
        if k in pins:
            return np.zeros(len(fr))
        v = zm[fr].copy()
        if has[k]:
            v += BETA * (E[k] @ RC[:, fr])
        return v

    beats = beat_dp(prior, per, pins, obs, nb)

    # ---- 3. anchors: bar 1's pin, the beats, the coda's pins, the ring ----
    anc = [(pos("1", 0), pin_t[("1", 0)])] + [(b0 + k * QUARTER_MS, float(beats[k])) for k in range(nb)]
    anc += sorted((pos(b, q), t) for b, q, t, _ in FIXED if pos(b, q) > pos(*DP_END) + 1)
    v_end = max(n[2] for n in notes)
    anc.append((v_end, END))
    anc_v = np.array([a[0] for a in anc])
    anc_r = np.array([a[1] for a in anc])
    assert np.all(np.diff(anc_v) > 0) and np.all(np.diff(anc_r) > 0), "anchors not monotonic"

    def v2r(ms):
        return round(float(np.interp(ms, anc_v, anc_r)), 3)

    out_notes = sorted(([n[0], v2r(n[1]), v2r(n[2]), n[3], n[4]] for n in notes), key=lambda n: n[1])
    out_measures = [[m[0], m[1], v2r(m[2])] for m in measures]
    bars = {m[1]: m[2] for m in out_measures}

    # ---- checks ----
    ons = sorted({n[1] for n in notes})
    Eo = np.zeros((len(ons), 12))
    idx = {t: i for i, t in enumerate(ons)}
    for n in notes:
        Eo[idx[n[1]], n[3] % 12] = 1
    Eo /= np.linalg.norm(Eo, axis=1, keepdims=True)
    mapped = np.array([v2r(t) for t in ons])
    pinned = {round(pos(b, q)) for b, q, _, _ in FIXED}
    free = [k for k, t in enumerate(ons) if round(t) not in pinned and t < pos(*DP_END)]

    def frame(t):
        return int(np.clip(round(t * SR / HOP), 3, RC.shape[1] - 4))

    def agree(k, t):   # score onset k's pitch classes against the onset chroma at t (best frame within +-17 ms)
        f = frame(t)
        return float(max(Eo[k] @ RC[:, g] for g in range(f - 3, f + 4)))

    pitch = {}
    for sh in (-3, -2, -1, 0, 1, 2, 3):                     # score onset k against the mapped time of onset k+sh
        pitch[sh] = round(float(np.mean([agree(k, mapped[k + sh]) for k in free if 0 <= k + sh < len(ons)])), 3)
    blocks = {}
    for lo in range(2, 74, 4):                              # beat-level, per 4-bar block: shifts of -4..4 beats
        ks = [k for k in range(nb - 1) if has[k] and lo <= 2 + k / 4 < lo + 4]
        row = []
        for sh in range(-4, 5):
            vals = []
            for k in ks:
                f = frame(float(np.interp(k + sh, np.arange(nb), beats, left=beats[0] + (k + sh) * per[0],
                                          right=beats[-1] + (k + sh - nb + 1) * per[-1])))
                vals.append(max(E[k] @ RC[:, g] for g in range(f - 3, f + 4)))
            row.append(round(float(np.mean(vals)), 3))
        blocks[f"{lo}-{lo + 3}"] = {"by_shift_-4_to_4": row, "best_shift": int(np.argmax(row)) - 4}

    def zat(sh):
        return round(float(np.mean([z[frame(mapped[k] + sh)] for k in free])), 3)

    eighth = float(np.median(np.diff(beats))) / 2

    def bass(bar, half):   # mean level (dB) of D, F# and B in C1-B3 over half a bar
        t0, t1 = v2r(pos(bar, 2 * half)), v2r(pos(bar, 2 * half + 2))
        f0, f1 = frame(t0), max(frame(t1), frame(t0) + 2)
        lv = {}
        for name, pc in (("D", 2), ("F#", 6), ("B", 11)):
            rows = [(o * 12 + pc) * 3 + j for o in range(3) for j in range(3)]
            lv[name] = round(float(LdB[rows, f0:f1].max(0).mean()), 1)
        return lv
    bass_ev = {f"{b} beat {2 * h + 1}": bass(b, h) for b in ("40", "41", "44", "45", "52", "53", "56", "57", "68", "69",
                                                              "70") for h in (0, 1)}
    diffs = []
    for label, bar, q, t, _ in MEASURED:
        got = v2r(pos(bar, q))
        diffs.append([label, f"bar {bar}" + (f" beat {q + 1}" if q else ""), got, t, round(got - t, 3)])
    ok = [d for d in diffs if d[0] not in DISPUTED]
    tempo = {}
    for (a, b), bpm in TEMPO_WINDOWS.items():
        bt = beats[(beats >= a) & (beats < b)]
        tempo[f"{a}-{b}"] = [round(60 / float(np.median(np.diff(bt))), 1), bpm]
    checks = {
        "score_onsets": len(ons), "beats_placed": nb - 1, "fixed": len(FIXED),
        "pitch_agreement_by_shift": pitch,
        "pitch_agreement_blocks": blocks,
        "onset_z": {f"{s:+.3f}": zat(s) for s in (-eighth, -eighth / 2, -0.03, 0.0, 0.03, eighth / 2, eighth)},
        "eighth_s_median": round(eighth, 4),
        "bass_levels_db": bass_ev,
        "measure_md": diffs,
        "measure_md_max_abs": [(d := max(diffs, key=lambda d: abs(d[4])))[0], abs(d[4])],
        "measure_md_max_abs_undisputed": [(d := max(ok, key=lambda d: abs(d[4])))[0], abs(d[4])],
        "measure_md_disputed": DISPUTED,
        "notes": NOTES,
        "tempo_bpm_vs_measure_md": tempo,
        "bars_vs_chroma_dtw_s": {"median_abs": round(float(np.median([abs(bars[k] - dtw_bars[k]) for k in bars])), 3),
                                 "max_abs": round(float(max(abs(bars[k] - dtw_bars[k]) for k in bars)), 3)},
    }
    res = {"notes": out_notes, "measures": out_measures, "method": "chroma-dtw+beats+pins",
           "rec_span": [out_notes[0][1], out_notes[-1][2]], "path_cost": dtw["path_cost"], "checks": checks,
           "score": {"source": "score-mountain-king-mutopia",
                     "render_input": "work/opera-orchestra-nations/mountain-king/mountain-king.ly"}}
    (WORK / "sync.json").write_text(json.dumps(res))
    print(json.dumps(checks, indent=1, ensure_ascii=False))
    print(json.dumps(bars))


if __name__ == "__main__":
    prepare() if "--prepare" in sys.argv else sync()
