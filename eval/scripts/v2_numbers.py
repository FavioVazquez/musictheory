"""Write eval/v2/frozen_numbers.json from the pinned v2 build (v2 pre-registration sections 4.3, 5, 8, 18).

Per experiment: the coherence floors (p10 of non-OMR val, mtcoh), the strict floors (p25) and the voice bound (p1-p99
of the sounding-voice count over mtselect's seeded 20k reference sample of train). Refuses unless val.jsonl and
train.jsonl match the manifest the v2 prereg.json pins. Run once at the manifest amendment; commit the file with it.

    cd eval && uv run python scripts/v2_numbers.py <v2 build dir>
"""

from __future__ import annotations

import json
import os
import sys

from mtcoh.coherence import experiment_floors
from mtselect.inputs import pinned_split
from mtselect.select import reference_voice_bounds

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "v2", "frozen_numbers.json")


def main(build: str) -> None:
    if os.path.exists(OUT):
        raise SystemExit(f"{OUT} exists: frozen numbers are written once (a change is an amendment)")
    val, train = os.path.join(build, "val.jsonl"), os.path.join(build, "train.jsonl")
    # record build-relative paths (no machine paths in a committed file); the sha256 values pin the bytes
    pins = [{**pinned_split(f), "file": f"data/build/v2/{os.path.basename(f)}"} for f in (val, train)]
    out = {"manifest_sha256": pins[0]["manifest_sha256"], "inputs": pins, "experiments": {}}
    for exp in ("main1909", "calib1890"):
        f10 = experiment_floors(val, exp, 10)
        f25 = experiment_floors(val, exp, 25)
        out["experiments"][exp] = {"floors": f10["floors"], "floors_strict_p25": f25["floors"],
                                   "floor_n": f10["n"], "floor_omr_excluded": f10["n_omr_excluded"],
                                   "voice_bounds": list(reference_voice_bounds(train, exp))}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(OUT)


if __name__ == "__main__":
    main(sys.argv[1])
