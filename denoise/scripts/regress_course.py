"""Regression against the course's shipped processed files (the owner's picks).

For each row of COURSE/scripts/processed.tsv whose COURSE/assets/processed/<id>.flac exists: decode the original
(COURSE/assets/SOURCES.csv local_path, checked against its sha256) with denoise.load, render the row's method with
denoise.process, apply denoise.save's fixed-point rule, and compare with the shipped file sample by sample.

    .venv/bin/python scripts/regress_course.py COURSE_DIR [--out TSV] [id ...]

PASS when the difference is at most TOL_MAX_ABS at every sample and its RMS is at most TOL_REL_DB under the shipped
file's RMS. The shipped files are 24-bit FLAC (quantisation step 1.2e-7), so a faithful re-render differs by about that
much on the DSP rows; the model rows add float32 rounding that depends on the CPU thread split.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from denoise import api

TOL_MAX_ABS = 1e-4      # -80 dB re full scale at any sample
TOL_REL_DB = -80.0      # difference RMS re the shipped file's RMS

STEP = {
    "lowpass": re.compile(r"^lowpass fc=(?P<fc>\d+(?:\.\d+)?) order=(?P<order>\d+) zerophase$"),
    "peak": re.compile(r"^peak f0=(?P<f0>\d+(?:\.\d+)?) gain=(?P<gain>[+-]?\d+(?:\.\d+)?) q=(?P<q>\d+(?:\.\d+)?)$"),
    "moliner": re.compile(r"^moliner weights=(?P<weights>v0\.0) mix=(?P<mix>0(?:\.\d+)?|1(?:\.0+)?)$"),
}


def kwargs_for(method: str) -> dict:
    """The course's method grammar as denoise.process arguments. Its steps must come in the tool's order."""
    kw: dict = {"strength": 0.0, "lowpass": "off", "notch": "off", "peaks": []}
    order = []
    for s in method.split("; "):
        name = s.split(" ", 1)[0]
        m = STEP.get(name) and STEP[name].match(s)
        if not m:
            raise SystemExit(f"step not in the grammar: {s!r}")
        p = m.groupdict()
        order.append(name)
        if name == "moliner":
            kw["strength"] = float(p["mix"])
        elif name == "lowpass":
            if int(p["order"]) != 2:
                raise SystemExit(f"the tool's low-pass is order 2: {s!r}")
            kw["lowpass"] = float(p["fc"])
        elif name == "peak":
            kw["peaks"].append((float(p["f0"]), float(p["gain"]), float(p["q"])))
    rank = {"moliner": 0, "lowpass": 1, "peak": 2}
    if [rank[n] for n in order] != sorted(rank[n] for n in order):
        raise SystemExit(f"steps out of the tool's order (moliner, lowpass, peak): {method!r}")
    return kw


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    out_tsv = None
    if "--out" in argv:
        out_tsv = Path(argv[argv.index("--out") + 1])
        args.remove(str(out_tsv))
    course, only = Path(args[0]), set(args[1:])
    src = {r["id"]: r for r in csv.DictReader(open(course / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    rows = []
    for line in (course / "scripts" / "processed.tsv").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            pid, of, method, *_ = line.split("\t")
            rows.append((pid, of, method))
    results, bad = [], 0
    for pid, of, method in rows:
        if only and pid not in only:
            continue
        shipped = course / "assets" / "processed" / f"{pid}.flac"
        if not shipped.exists():
            print(f"skip {pid}: {shipped.name} not rendered", flush=True)
            continue
        raw = course / src[of]["local_path"]
        if sha256(raw) != src[of]["sha256"]:
            raise SystemExit(f"{pid}: {raw} does not match its SOURCES sha256")
        kw = kwargs_for(method)
        t0 = time.time()
        x = api.load(raw)
        y = api.process(x, api.SR, **kw).audio
        peak = float(np.max(np.abs(y)))
        if peak > 1.0:
            y = y / peak * 0.999
        s, sr = sf.read(shipped, dtype="float64")
        assert sr == api.SR, sr
        n = min(len(s), len(y))
        d = y[:n] - s[:n]
        max_abs = float(np.max(np.abs(d)))
        rel = 10 * np.log10(np.mean(d ** 2) / np.mean(s[:n] ** 2) + 1e-30)
        ok = len(s) == len(y) and max_abs <= TOL_MAX_ABS and rel <= TOL_REL_DB
        bad += not ok
        r = {"id": pid, "method": method, "len_shipped": len(s), "len_tool": len(y), "max_abs": f"{max_abs:.3g}",
             "diff_rel_db": f"{rel:.1f}", "pass": "PASS" if ok else "FAIL", "seconds": f"{time.time() - t0:.0f}"}
        results.append(r)
        print("\t".join(str(v) for v in r.values()), flush=True)
    if out_tsv:
        with open(out_tsv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(results[0]), delimiter="\t")
            w.writeheader()
            w.writerows(results)
    print(f"{len(results) - bad}/{len(results)} within tolerance (max |diff| <= {TOL_MAX_ABS:g}, "
          f"diff RMS <= {TOL_REL_DB:g} dB re the shipped file)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
