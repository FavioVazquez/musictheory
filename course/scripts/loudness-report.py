"""Measure every sound the built course plays (out/<chapter>/media/*.mp3) and print a Markdown table: integrated
loudness (EBU R128, LUFS) and true peak (dBTP) per file, with a summary per chapter. Explorer note samples
(out/<chapter>/samples/) are summarised separately: they are single notes played live by the explorer, at the
studio renderer's levels, not tracks.

    PYTHONPATH=src .venv/bin/python scripts/loudness-report.py [OUT_DIR] > docs/LOUDNESS.md
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from course.loud import LUFS_TARGET, TP_MAX, loudness

out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "out")
chapters = sorted(p for p in out.iterdir() if (p / "media").is_dir())
print(f"# Loudness of every track in the built course\n\nTarget {LUFS_TARGET:g} LUFS (EBU R128) by plain gain, true peak "
      f"at or below {TP_MAX:g} dBTP; the build fails outside 1 LU unless a track declares `loudness_exception`. "
      f"Measured with ffmpeg's ebur128 filter on the built files.\n")
with ThreadPoolExecutor(4) as ex:      # CPU budget: 4 cores
    for ch in chapters:
        files = sorted((ch / "media").glob("*.mp3"))
        if not files:
            continue
        rows = list(ex.map(lambda f: (f.name, *loudness(f)), files))
        ok = sum(abs(i - LUFS_TARGET) <= 1 and tp <= TP_MAX for _, i, tp in rows)
        print(f"## {ch.name}: {ok} of {len(rows)} within 1 LU\n\n| file | LUFS | dBTP |\n|---|---|---|")
        for n, i, tp in rows:
            flag = "" if abs(i - LUFS_TARGET) <= 1 and tp <= TP_MAX else " **(exception)**"
            print(f"| {n} | {i:.1f}{flag} | {tp:.1f} |")
        samples = sorted((ch / "samples").rglob("*.mp3")) if (ch / "samples").is_dir() else []
        if samples:
            pick = samples[:: max(1, len(samples) // 12)]
            lv = [loudness(f)[0] for f in pick]
            print(f"\nExplorer note samples: {len(samples)} files; {len(pick)} measured range {min(lv):.1f} to "
                  f"{max(lv):.1f} LUFS (single notes at the renderer's levels; not matched).")
        print()
