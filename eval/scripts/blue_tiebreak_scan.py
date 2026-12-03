"""Exact count of the pieces whose H4 blue-note rates depend on Python's hash seed (stage-5 integrity pass,
2026-12-01). Detector code is not changed: this script only measures.

mteval.features.harmony.blues_features takes the first spelling of a chord's root from Chord.spells, a frozenset of
(letter, alter) pairs, whose iteration order follows the per-process string hash seed. When a chord segment spells
its root two ways (e.g. F# and Gb), the blue-note letter check can go either way. Per piece this script runs the
report's own analysis once and the blue-note detector twice: with every chord's spellings sorted ascending, and
sorted descending. A piece is seed-sensitive when the two disagree on any of h4_blue{3,5,7,any}_per100. With two
root spellings the two orders are the only two outcomes; a segment with three or more root spellings is counted
separately (its extremes may lie between the two orders).

    uv run python -I scripts/blue_tiebreak_scan.py --workers N --out OUT.json REPORT_JSON...

Run dirs are every `runs` key and every `baseline_dirs` value of the given report.json files (deduplicated).
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import multiprocessing as mp
import os
import time

from mteval.extract import scored_piece
from mteval.features.harmony import blues_features
from mteval.io import iter_jsonl, iter_run
from mtcoh.coherence import check_length
from mteval.theory import Analysis

COLS = ("h4_blue3_per100", "h4_blue5_per100", "h4_blue7_per100", "h4_blue_any_per100")


def _one(item) -> tuple[str, int, float, int]:
    """(status, sensitive, max abs delta of h4_blue_any_per100, multi) for one piece."""
    try:
        piece = scored_piece(item)
        check_length(piece)
        a = Analysis(piece)
        if not a.notes:
            return "empty", 0, 0.0, 0
        chords = a.chords
        multi = int(any(len({s for s in c.spells if (_pc(s) == c.root)}) > 2 for c in chords))
        res = []
        for rev in (False, True):
            a.__dict__["chords"] = [dataclasses.replace(c, spells=tuple(sorted(c.spells, reverse=rev))) for c in chords]
            out = blues_features(a)
            res.append([out[k] for k in COLS])
        a.__dict__["chords"] = chords
        sens = int(res[0] != res[1])
        return "ok", sens, abs(res[0][3] - res[1][3]), multi
    except Exception:  # noqa: BLE001 - the report records such pieces as extraction errors too
        return "error", 0, 0.0, 0


def _pc(s) -> int:
    from mteval.features.harmony import _spc

    return _spc(s)


def run_dirs(reports: list[str]) -> list[str]:
    seen = []
    for r in reports:
        rep = json.load(open(r, encoding="utf-8"))
        cand = list(rep.get("runs") or {})
        for v in (rep.get("baseline_dirs") or {}).values():
            cand += v.get("dirs", []) if isinstance(v, dict) else (v if isinstance(v, list) else [v])
        for x in cand:
            if isinstance(x, str) and x not in seen:
                seen.append(x)
    return seen


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reports", nargs="+")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", required=True)
    ap.add_argument("--split", action="append", default=[], help="NAME=JSONL=EXPERIMENT: a build split (corpus "
                    "features behind base rates, corpus comparisons and the features classifier)")
    a = ap.parse_args(argv)
    dirs = run_dirs(a.reports) + [f"split:{x}" for x in a.split]
    out = {"note": __doc__.split("\n\n")[0], "runs": {}}
    if os.path.exists(a.out):
        out = json.load(open(a.out, encoding="utf-8"))  # resumable by run
    t0 = time.time()
    with mp.get_context("fork").Pool(a.workers) as pool:
        for i, d in enumerate(dirs, 1):
            if d.startswith("split:"):
                name, path, exp = d[6:].split("=", 2)
                items = [it for it in iter_jsonl(path, exp or None) if it.abc]
            else:
                name = os.path.basename(os.path.normpath(d))
                items = None
            if name in out["runs"]:
                continue
            items = items if items is not None else list(iter_run(d))
            rows = pool.map(_one, items, chunksize=8)
            out["runs"][name] = {"dir": d, "n": len(rows), "errors": sum(r[0] == "error" for r in rows),
                                 "sensitive_ids": [it.id for it, r in zip(items, rows) if r[1]],
                                 "sensitive": sum(r[1] for r in rows),
                                 "max_abs_delta_blue_any_per100": max([r[2] for r in rows], default=0.0),
                                 "pieces_with_3plus_root_spellings": sum(r[3] for r in rows)}
            tmp = a.out + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(out, fh, indent=1)
            os.replace(tmp, a.out)
            print(f"{time.strftime('%H:%M:%SZ', time.gmtime())} {i}/{len(dirs)} {name} n={len(rows)} "
                  f"sensitive={out['runs'][name]['sensitive']} ({time.time() - t0:.0f}s)", flush=True)
    tot = {k: sum(r[k] for r in out["runs"].values()) for k in ("n", "errors", "sensitive",
                                                                 "pieces_with_3plus_root_spellings")}
    out["total"] = tot
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(tot))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
