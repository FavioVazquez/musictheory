"""Put a score's note highlight onto a real recording's clock.

The studio renders the score to audio and writes notes.json ([id, on_ms, off_ms, midi, staff] and measures
[id, label, on_ms], times on the render's clock). This aligns that render to the recording with chroma features and
dynamic time warping (global DTW; trim the recording to the music with --rec-start/--rec-end), then
maps every note and measure onto the recording's time line.

A recording often plays the strains in another order or skips repeats. `--plan` gives the strains the recording
plays as ranges of the render's measures, in order, e.g. "1-16,1-16,17-32,17-32,1-16" (labels as in notes.json,
inclusive; a repeated label range takes the next unused occurrence). Without a plan the whole render is used.

    uv run --project course python -m course.align --render audio.ogg --notes notes.json --recording rec.mp3 \
        [--plan ...] [--rec-start S] [--rec-end S] --out sync.json
"""
from __future__ import annotations

import argparse
import json

import librosa
import numpy as np

SR = 22050
HOP = 512


def chroma(y):
    c = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=HOP, bins_per_octave=36)
    c = librosa.decompose.nn_filter(c, aggregate=np.median, metric="cosine") if c.shape[1] > 40 else c
    c = c / (np.linalg.norm(c, axis=0, keepdims=True) + 1e-9)
    return c


def plan_segments(measures, plan, total_ms):
    """measures: [[id, label, on_ms], ...] in render order (repeats unrolled). Returns [(start_ms, end_ms, [labels])]."""
    ons = [m[2] for m in measures] + [total_ms]
    used = set()
    segs = []
    for part in plan.split(","):
        a, b = (part.split("-") + [part])[:2]
        cands = []
        for i, m in enumerate(measures):
            if m[1] != a:
                continue
            j = i
            while j < len(measures) and measures[j][1] != b:
                j += 1
            if j < len(measures):
                cands.append((i, j))
        if not cands:
            raise SystemExit(f"plan part {part!r} not found")
        fresh = [c for c in cands if not used & set(range(c[0], c[1] + 1))]
        i, j = (fresh or cands)[0]          # an already used occurrence is reused when the render lacks a repeat
        used.update(range(i, j + 1))
        segs.append((ons[i], ons[j + 1], i, j))
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", required=True)
    ap.add_argument("--notes", required=True)
    ap.add_argument("--recording", required=True)
    ap.add_argument("--plan")
    ap.add_argument("--rec-start", type=float, default=0.0)
    ap.add_argument("--rec-end", type=float)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    nj = json.load(open(a.notes))
    notes, measures = nj["notes"], nj["measures"]
    y_r, _ = librosa.load(a.render, sr=SR, mono=True)
    total_ms = len(y_r) / SR * 1000
    if a.plan:
        segs = plan_segments(measures, a.plan, max(n[2] for n in notes))
    else:
        segs = [(0, max(n[2] for n in notes), 0, len(measures) - 1)]

    # Build the virtual render in plan order: a list of (virtual_start_ms, render_start_ms, render_end_ms)
    pieces, vt, chunks = [], 0.0, []
    for s, e, i, j in segs:
        chunks.append(y_r[int(s / 1000 * SR):int(e / 1000 * SR)])
        pieces.append((vt, s, e, i, j))
        vt += e - s
    y_v = np.concatenate(chunks)

    y_c, _ = librosa.load(a.recording, sr=SR, mono=True)
    off = int(a.rec_start * SR)
    y_c = y_c[off:int(a.rec_end * SR) if a.rec_end else None]

    X, Y = chroma(y_v), chroma(y_c)
    C = 1 - X.T @ Y          # cosine distance
    # Global DTW over the sounding span of the recording (trim with --rec-start/--rec-end); a small band of steps
    # with diagonal preference keeps the tempo curve smooth.
    D, wp = librosa.sequence.dtw(C=C, subseq=False, step_sizes_sigma=np.array([[1, 1], [1, 0], [0, 1]]),
                                 weights_mul=np.array([1.0, 1.5, 1.5]))
    wp = wp[::-1]
    fr = HOP / SR
    v_t = wp[:, 0] * fr * 1000            # virtual render ms
    r_t = wp[:, 1] * fr + a.rec_start     # recording seconds
    # make v_t strictly increasing for interpolation
    keep = np.r_[True, np.diff(v_t) > 0]
    v_t, r_t = v_t[keep], r_t[keep]
    cost = float(np.mean([C[i, j] for i, j in wp]))

    def v2r(ms):
        return float(np.interp(ms, v_t, r_t))

    out_notes, out_measures = [], []
    for vstart, s, e, i, j in pieces:
        for n in notes:
            if s <= n[1] < e:
                out_notes.append([n[0], round(v2r(vstart + n[1] - s), 3), round(v2r(vstart + min(n[2], e) - s), 3), n[3], n[4]])
        for k in range(i, j + 1):
            m = measures[k]
            out_measures.append([m[0], m[1], round(v2r(vstart + m[2] - s), 3)])
    out_notes.sort(key=lambda n: n[1])
    # tempo sanity: seconds per measure on the recording
    dur = np.diff([m[2] for m in out_measures])
    res = {"notes": out_notes, "measures": out_measures, "path_cost": round(cost, 4),
           "rec_span": [round(float(r_t[0]), 2), round(float(r_t[-1]), 2)],
           "measure_seconds": {"median": round(float(np.median(dur)), 3), "min": round(float(dur.min()), 3),
                               "max": round(float(dur.max()), 3)}}
    json.dump(res, open(a.out, "w"))
    print(json.dumps({k: v for k, v in res.items() if k not in ("notes", "measures")}))


if __name__ == "__main__":
    main()


def beat_sync(notes_path, recording, plan, downbeat_index, render_beat_ms, start_bpm, pickup=None, out=None):
    """Beat-level sync for steady-tempo recordings (marches, rags): track the recording's beats, then map score beat n of
    the plan (strains in the order the recording plays them) to tracked beat downbeat_index + n, linear in between.
    `pickup` is a measure label played before the first downbeat (e.g. an upbeat bar). Used when chroma DTW is too noisy
    on an acoustic recording; the form and downbeat come from the recording's own repetition structure."""
    nj = json.load(open(notes_path))
    notes, measures = nj["notes"], nj["measures"]
    y, _ = librosa.load(recording, sr=SR, mono=True)
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=256)
    _, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=SR, hop_length=256, start_bpm=start_bpm, tightness=400)
    bt = librosa.frames_to_time(beats, sr=SR, hop_length=256)
    ibi = float(np.median(np.diff(bt)))

    def beat_time(b):   # b: score beat (float) counted from the first downbeat
        k = downbeat_index + b
        if k < 0:
            return float(bt[0] + k * ibi)
        if k >= len(bt) - 1:
            return float(bt[-1] + (k - (len(bt) - 1)) * ibi)
        i = int(np.floor(k))
        return float(bt[i] + (k - i) * (bt[i + 1] - bt[i]))

    segs = plan_segments(measures, plan, max(n[2] for n in notes))
    out_notes, out_measures, sections, pos = [], [], [], 0.0
    if pickup is not None:
        segs_p = plan_segments(measures, f"{pickup}-{pickup}", max(n[2] for n in notes))[0]
        s, e, i, j = segs_p
        b0 = -(e - s) / render_beat_ms
        for n in notes:
            if s <= n[1] < e:
                out_notes.append([n[0], round(beat_time(b0 + (n[1] - s) / render_beat_ms), 3),
                                  round(beat_time(b0 + (min(n[2], e) - s) / render_beat_ms), 3), n[3], n[4]])
        out_measures.append([measures[i][0], measures[i][1], round(beat_time(b0), 3)])
    for s, e, i, j in segs:
        for n in notes:
            if s <= n[1] < e:
                out_notes.append([n[0], round(beat_time(pos + (n[1] - s) / render_beat_ms), 3),
                                  round(beat_time(pos + (min(n[2], e) - s) / render_beat_ms), 3), n[3], n[4]])
        for k in range(i, j + 1):
            out_measures.append([measures[k][0], measures[k][1], round(beat_time(pos + (measures[k][2] - s) / render_beat_ms), 3)])
        sections.append([round(beat_time(pos), 3), round(beat_time(pos + (e - s) / render_beat_ms), 3)])
        pos += (e - s) / render_beat_ms
    out_notes.sort(key=lambda n: n[1])
    res = {"notes": out_notes, "measures": out_measures, "sections": sections, "beats": [round(float(x), 3) for x in bt],
           "ibi_median": round(ibi, 4), "ibi_sd": round(float(np.std(np.diff(bt))), 4), "score_beats": pos,
           "tracked_beats": len(bt), "method": "beat"}
    if out:
        json.dump(res, open(out, "w"))
    return res
