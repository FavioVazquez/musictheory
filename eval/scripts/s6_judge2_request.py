"""Judge-2 render request for the S6-auto validation gate (v2 sections 14.2, 14.3; Amendment 3).

    uv run python -I scripts/s6_judge2_request.py --build <pinned v2 build> --out ../runs/s6/judge2

For each experiment it writes, under <out>/<experiment>/:
- render_request.jsonl: {key, abc}, one row per piece, deduplicated. abc is the same excerpt judge 1 sees (header
  X/M/L/K/V, first 16 bars), untransposed, for the studio to render. Amendment 3: FluidSynth 2.6.0, the pinned
  MuseScore_General.sf2, reverb and chorus off, every note at velocity 80, quarter = 100, mono, -20 LUFS, 16 kHz 16-bit
  WAV, first 30 s. The studio returns renders.jsonl {key, wav, sha256, synth, soundfont_sha256, velocity}.
- items.jsonl: {key, group, id}, mapping render keys to the gate groups for mtjudge.s6.collect_judge2.

Sets per experiment (prereg.json s6_auto.gate.sets_per_judge_experiment.judge2): main1909 V1 and V2 (jazz-family
score); calib1890 V-calib (ragtime score). Metadata only; no judge runs here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

EVAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(EVAL, "src"))

from mtjudge.s6 import excerpt  # noqa: E402
from mtjudge.sets import build_sets, check_pinned  # noqa: E402
from mtselect.protocol import effective  # noqa: E402


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    msha = check_pinned(a.build)
    sets = build_sets(a.build)["sets"]
    per = effective(os.path.join(EVAL, "v2", "prereg.json"))["s6_auto"]["gate"]["sets_per_judge_experiment"]["judge2"]
    for exp, names in per.items():
        d = os.path.join(a.out, exp)
        os.makedirs(d, exist_ok=True)
        req, items = {}, []
        for s in names:
            for side in ("neg", "pos"):
                for r in sets[s][side]:
                    key = "g2-" + hashlib.sha1(r["id"].encode()).hexdigest()[:16]
                    req[key] = excerpt(r["abc"], 0)
                    items.append({"key": key, "group": f"gate:{s}:{side}", "id": r["id"]})
        with open(os.path.join(d, "render_request.jsonl"), "w", encoding="utf-8") as fh:
            for k in sorted(req):
                fh.write(json.dumps({"key": k, "abc": req[k]}) + "\n")
        with open(os.path.join(d, "items.jsonl"), "w", encoding="utf-8") as fh:
            for it in items:
                fh.write(json.dumps(it) + "\n")
        print(json.dumps({"experiment": exp, "sets": names, "renders": len(req), "items": len(items),
                          "manifest_sha256": msha[:12]}))


if __name__ == "__main__":
    main()
