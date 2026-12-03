"""The recording-quality gate (TEACHING.md "Recordings"): every recording the course plays passes the strict bar of
hiss above the musical cutoff, or carries an owner-approved gate_exception in chapter.json.

    .venv/bin/python scripts/check-gate.py [OUT_DIR] [--content DIR] [--sources CSV] [slug ...]

OUT_DIR defaults to $COURSE_OUT, else course/out. For each built chapter (content/<slug>/chapter.json with
OUT_DIR/<slug>/media), the files a reader hears, as built: media/<track id>.mp3 for each track and
media/real-<instrument id>.mp3 for each band instrument with a "real" clip, media/mw-<id>.mp3 for each Meanwhile card with one. Only recordings are screened (SOURCES.csv
kind "audio"): our score renders and synth demos (demo-*.mp3) have no surface noise and are left out.

The measure, per file (whole built file, mono downmix at 48 kHz):
  gain      plain gain to -23 LUFS (ITU-R BS.1770-4 integrated loudness, computed here: K-weighting as two biquads,
            a +4 dB high shelf at 1500 Hz with Q 0.707 and a 38 Hz high pass with Q 0.5; 400 ms blocks with 75 %
            overlap; -70 LUFS absolute gate, -10 LU relative gate).
  span      first to last 100 ms window more than 15 dB above the file's quietest-5 % window level (the music,
            without lead-in and run-out groove).
  spectrum  STFT, Hann window of 4096 samples, hop 1024; band levels in 1/6-octave bands from 50 Hz.
  bw        the file's bandwidth: the top edge of the highest band within 70 dB of the loudest band (in the span).
  cutoff    the recording's own musical cutoff: the top edge of the highest band, centre 1-12 kHz and below bw, where
            loud frames (top half of the span) stay at least 6 dB above quiet frames (bottom 10 %), after a 3-band
            running median; 1500 Hz if none, clipped to 1.5-12 kHz, then at most bw. On a disc recorded before 1950
            (year from the SOURCES row's date, else the item's "year") a cutoff above 6 kHz is an estimator failure
            (acoustic cutterheads reach about 2.5-4 kHz), so it is capped at 6 kHz.
  hiss_db   mean power over the span in the band from the cutoff to min(bw, 12 kHz), dB re full scale: the static.
            A file band-limited at or near its cutoff (top <= 1.1 x cutoff) has no hiss band: -120.
PASS when hiss_db <= BAR_DB (-42.6: the median hiss of the files the owner picked as better in blind listening).
A FAIL is excepted when the track, or the band instrument's "real" object, carries
"gate_exception": {"reason": "...", "owner_heard": "YYYY-MM-DD"}. Exit 1 on any unexcepted FAIL.
Single-threaded; runs under nice.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[_v] = "1"

import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import scipy.signal as ss  # noqa: E402

COURSE = Path(__file__).resolve().parents[1]
SR = 48000
TARGET_LUFS = -23.0
BAR_DB = -42.6           # strict bar: hiss above the musical cutoff, dB re full scale after the gain
CAP_HZ = 6000.0          # acoustic-era discs: a cutoff estimated above this is an estimator failure
MODERN_YEAR = 1950       # recordings from this year on are not capped
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ------------------------------------------------------------------------------------------------------------ audio
def decode(path):
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
           "-map", "0:a:0", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    r = subprocess.run(cmd, capture_output=True)
    x = np.frombuffer(r.stdout, dtype=np.float32).astype(np.float64)
    if len(x) == 0:
        raise RuntimeError(f"decode failed: {r.stderr.decode(errors='replace')[-300:]}")
    return x


def biquad(kind, gain_db, q, fc, sr=SR):
    """RBJ audio-EQ-cookbook biquad (b, a), normalised by a0."""
    A = 10 ** (gain_db / 40.0)
    w0 = 2.0 * np.pi * fc / sr
    alpha = np.sin(w0) / (2.0 * q)
    c = np.cos(w0)
    if kind == "high_shelf":
        b = [A * ((A + 1) + (A - 1) * c + 2 * np.sqrt(A) * alpha), -2 * A * ((A - 1) + (A + 1) * c),
             A * ((A + 1) + (A - 1) * c - 2 * np.sqrt(A) * alpha)]
        a = [(A + 1) - (A - 1) * c + 2 * np.sqrt(A) * alpha, 2 * ((A - 1) - (A + 1) * c),
             (A + 1) - (A - 1) * c - 2 * np.sqrt(A) * alpha]
    else:  # high_pass
        b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
        a = [1 + alpha, -2 * c, 1 - alpha]
    return np.array(b) / a[0], np.array(a) / a[0]


def integrated_loudness(x, sr=SR, block=0.400, overlap=0.75):
    """ITU-R BS.1770-4 integrated loudness (LUFS) of a mono signal."""
    y = x
    for args in (("high_shelf", 4.0, 1 / np.sqrt(2), 1500.0), ("high_pass", 0.0, 0.5, 38.0)):
        b, a = biquad(*args, sr=sr)
        y = ss.lfilter(b, a, y)
    step = 1.0 - overlap
    n_blocks = int(np.round((len(y) / sr - block) / (block * step))) + 1
    if n_blocks < 1:
        return float("-inf")
    j = np.arange(n_blocks)
    lo = (block * (j * step) * sr).astype(int)
    hi = (block * (j * step + 1) * sr).astype(int)
    cs = np.concatenate([[0.0], np.cumsum(y * y)])
    z = (cs[np.minimum(hi, len(y))] - cs[np.minimum(lo, len(y))]) / (block * sr)
    with np.errstate(divide="ignore", invalid="ignore"):
        lk = -0.691 + 10 * np.log10(z)
        g = lk >= -70.0
        if not g.any():
            return float("-inf")
        rel = -0.691 + 10 * np.log10(z[g].mean()) - 10.0
        g = (lk > rel) & (lk > -70.0)
        if not g.any():
            return float("-inf")
        return float(-0.691 + 10 * np.log10(z[g].mean()))


def db(p):
    return float(10 * np.log10(max(float(p), 1e-20)))


def window_rms(x, win=0.1):
    n = int(SR * win)
    k = len(x) // n
    return np.sqrt((x[: k * n].reshape(k, n) ** 2).mean(axis=1) + 1e-20)


def music_span(rms_db):
    floor = np.percentile(rms_db, 5)
    idx = np.where(rms_db > floor + 15)[0]
    if len(idx) < 10:
        return 0, len(rms_db)
    return int(idx[0]), int(idx[-1]) + 1


def band_edges(fmin=50.0, fmax=24000.0, per_oct=6):
    n = int(np.floor(np.log2(fmax / fmin) * per_oct))
    return fmin * 2 ** (np.arange(n + 1) / per_oct)


def measure(path, acoustic):
    x = decode(path)
    L = integrated_loudness(x)
    gain_db = TARGET_LUFS - L if np.isfinite(L) else 0.0
    x = x * 10 ** (gain_db / 20)
    rms = window_rms(x)
    rdb = 20 * np.log10(rms)
    s0, s1 = music_span(rdb)
    span_db = rdb[s0:s1]

    f, t, Z = ss.stft(x, fs=SR, nperseg=4096, noverlap=4096 - 1024, window="hann", boundary=None, padded=False)
    P = (np.abs(Z) ** 2) * 2
    del Z
    tw = np.clip((t / 0.1).astype(int), 0, len(rdb) - 1)   # STFT frame -> 100 ms window
    in_span = (tw >= s0) & (tw < s1)
    fr_db = rdb[tw]
    loud = in_span & (fr_db >= np.percentile(span_db, 50))
    quiet = in_span & (fr_db <= np.percentile(span_db, 10))

    edges = band_edges()
    centres = np.sqrt(edges[:-1] * edges[1:])
    masks = [(f >= edges[i]) & (f < edges[i + 1]) for i in range(len(edges) - 1)]
    B = np.array([P[m].sum(axis=0) if m.any() else np.full(P.shape[1], np.nan) for m in masks])  # band x frame

    def levels(frames):
        with np.errstate(invalid="ignore"):
            return np.array([db(B[i, frames].mean()) if masks[i].any() else -200.0 for i in range(len(masks))])

    lv = levels(in_span)
    ok = np.where(lv >= lv.max() - 70)[0]
    bw = float(min(edges[ok[-1] + 1], SR / 2)) if len(ok) else SR / 2

    d = levels(loud) - levels(quiet)
    ds = np.array([np.median(d[max(0, i - 1): i + 2]) for i in range(len(d))])
    ok = np.where((centres >= 1000) & (centres <= min(12000.0, bw)) & (ds >= 6.0))[0]
    cutoff = float(np.clip(float(edges[ok[-1] + 1]) if len(ok) else 1500.0, 1500.0, 12000.0))
    cutoff = min(cutoff, bw)
    capped = acoustic and cutoff > CAP_HZ
    if acoustic:
        cutoff = min(cutoff, CAP_HZ)
    top = min(bw, 12000.0)
    if top <= cutoff * 1.1:
        hiss = -120.0
    else:
        m = (f >= cutoff) & (f < top)
        hiss = round(db(P[m][:, in_span].sum(axis=0).mean()), 2)
    return {"lufs_in": round(L, 2), "gain_db": round(gain_db, 2), "span_s": (round(s0 * 0.1, 1), round(s1 * 0.1, 1)),
            "duration_s": round(len(x) / SR, 2), "bw_hz": round(bw), "cutoff_hz": round(cutoff), "capped": capped,
            "hiss_db": hiss}


# ------------------------------------------------------------------------------------------------------------ items
def year_of(s):
    ys = [int(y) for y in re.findall(r"(1[5-9]\d\d|20\d\d)", str(s or ""))]
    return ys[0] if ys else None


def exception_problem(ex):
    """None if a gate_exception is well formed, else what is wrong with it."""
    if not isinstance(ex, dict):
        return "gate_exception must be an object {reason, owner_heard}"
    if not str(ex.get("reason") or "").strip():
        return "gate_exception has no reason"
    if not DATE_RE.match(str(ex.get("owner_heard") or "")):
        return "gate_exception.owner_heard must be YYYY-MM-DD"
    return None


def items(content, out, sources, only):
    rows, notes = [], []
    for chdir in sorted(content.iterdir()):
        cj = chdir / "chapter.json"
        if not cj.exists() or chdir.name.startswith("_") or (only and chdir.name not in only):
            continue
        media = out / chdir.name / "media"
        if not media.is_dir():
            notes.append(f"INFO {chdir.name}: not built in {out}, skipped")
            continue
        ch = json.loads(cj.read_text())
        found = [("track", t["id"], t, t, media / f"{t['id']}.mp3") for t in ch.get("tracks", [])]
        for ins in (ch.get("band") or {}).get("instruments", []):
            r = ins.get("real")
            if r and r.get("source"):
                found.append(("clip", ins["id"], r, ins, media / f"real-{ins['id']}.mp3"))
        for m in ch.get("meanwhile", []):   # a Meanwhile card's clip from a declared source (media/mw-<id>.mp3)
            r = m.get("real")
            if r and r.get("source"):
                found.append(("meanwhile clip", m["id"], r, m, media / f"mw-{m['id']}.mp3"))
        for use, iid, obj, owner, f in found:
            src = sources.get(obj.get("source"))
            if src is None:   # not listed yet: screen the file a reader hears anyway, era from the item's year
                notes.append(f"NOTE  {chdir.name}: {use} {iid}: source {obj.get('source')} is not in SOURCES.csv; "
                             "measured as a recording")
                src = {"kind": "audio"}
            if src.get("kind") != "audio":
                continue  # our score render: not a recording
            y = year_of(src.get("date")) or year_of(owner.get("year"))
            rows.append({"chapter": chdir.name, "number": ch.get("number"), "use": use, "item": iid,
                         "source": obj.get("source"), "year": y, "acoustic": not (y and y >= MODERN_YEAR),
                         "file": f, "exception": obj.get("gate_exception")})
    return rows, notes


def main(argv):
    args, only, content, sources_csv, out = [], set(), COURSE / "content", COURSE / "assets" / "SOURCES.csv", None
    it = iter(argv)
    for a in it:
        if a == "--content":
            content = Path(next(it))
        elif a == "--sources":
            sources_csv = Path(next(it))
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            args.append(a)
    if args and Path(args[0]).is_dir():
        out = Path(args.pop(0))
    only = set(args)
    out = out or Path(os.environ.get("COURSE_OUT") or COURSE / "out")
    try:
        os.nice(10)
    except OSError:
        pass
    sources = {r["id"]: r for r in csv.DictReader(open(sources_csv, newline=""))}
    rows, notes = items(content, out, sources, only)
    for n in notes:
        print(n)
    n_pass = n_fail = n_exc = 0
    for r in rows:
        name = f"{r['chapter']}/media/{r['file'].name}"
        era = f"{r['year'] or 'year?'}, " + ("acoustic-era cap 6 kHz" if r["acoustic"] else "modern")
        if not r["file"].exists():
            print(f"FAIL  {name}: built file missing ({r['use']} {r['item']}, {r['source']})")
            n_fail += 1
            continue
        try:
            m = measure(r["file"], r["acoustic"])
        except Exception as e:  # noqa: BLE001
            print(f"FAIL  {name}: cannot measure: {str(e)[:200]}")
            n_fail += 1
            continue
        print(f"INFO  {name}: {r['use']} {r['item']}, {r['source']} ({era}); {m['duration_s']:.1f} s, "
              f"{m['lufs_in']:.2f} LUFS in, gain {m['gain_db']:+.2f} dB, span {m['span_s'][0]}-{m['span_s'][1]} s, "
              f"bw {m['bw_hz']} Hz, cutoff {m['cutoff_hz']} Hz{' (capped)' if m['capped'] else ''}, "
              f"hiss {m['hiss_db']:.2f} dB")
        hv = m["hiss_db"]
        shown = "none" if hv <= -119 else f"{hv:.2f} dB"
        if hv <= BAR_DB:
            print(f"PASS  {name}: hiss {shown} <= {BAR_DB} dB")
            n_pass += 1
            continue
        ex = r["exception"]
        prob = exception_problem(ex) if ex is not None else None
        if ex is not None and prob is None:
            print(f"EXCEPTION  {name}: hiss {shown} > {BAR_DB} dB; owner heard {ex['owner_heard']}: {ex['reason']}")
            n_exc += 1
        else:
            print(f"FAIL  {name}: hiss {shown} > {BAR_DB} dB ({r['use']} {r['item']}, {r['source']})"
                  + (f"; {prob}" if prob else ""))
            n_fail += 1
    print(f"gate: {len(rows)} recordings, {n_pass} pass, {n_exc} excepted (owner heard), {n_fail} fail "
          f"(bar {BAR_DB} dB hiss above the musical cutoff, {out})")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
