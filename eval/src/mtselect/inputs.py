"""Input checks for the v2 selection code (v2 pre-registration sections 0.6, 3.5, 4.3, 12; leakage re-audit SF-A, SF-C).

* `pinned_split`: a val/train file must be the one listed in the pinned build's manifest.json, and that manifest's
  SHA-256 must equal the v2 entry of eval/v2/prereg.json `data_builds`, read with eval/v2/amendments.json overlaid
  (null = not pinned yet: refused). The floors,
  voice bounds and copy index computed from it are then exactly the amendment's numbers.
* `require_unseen`: pilot pools and arm E pools/kept runs of generations 0-3 must carry "unseen": true in every
  index row (written by the model lane's sampler); the readers allowed to touch them refuse unmarked pools.
Imports nothing that can score (standard library, numpy, the run reader).
"""

from __future__ import annotations

import hashlib
import json
import os
from mteval.io import iter_run

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL = os.path.dirname(os.path.dirname(HERE))
V2_PREREG = os.path.join(EVAL, "v2", "prereg.json")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pin(name: str = "v2", prereg_path: str = V2_PREREG) -> str | None:
    """The manifest SHA-256 a v2 prereg.json pins for a data build (`data_builds`: [{name, manifest_sha256, use}])."""
    from .protocol import effective  # prereg.json overlaid with its amendments.json (the pin arrives by amendment)

    for b in effective(prereg_path).get("data_builds", []):
        if b.get("name") == name:
            return b.get("manifest_sha256")
    raise SystemExit(f"{prereg_path} lists no data build {name!r} in data_builds")


def pinned_split(path: str, prereg_path: str = V2_PREREG, build: str = "v2") -> dict:
    pinned = pin(build, prereg_path)
    if not pinned:
        raise SystemExit(f"data {build} is not pinned yet (prereg.json data_builds[{build}].manifest_sha256 is null): "
                         "the manifest amendment comes before any v2 selection or gate")
    man = os.path.join(os.path.dirname(os.path.abspath(path)), "manifest.json")
    if not os.path.exists(man) or sha256(man) != pinned:
        raise SystemExit(f"{man}: not the pinned data build (sha256 must be {pinned})")
    entry = json.load(open(man)).get("files", {}).get(os.path.basename(path))
    if not entry or entry.get("sha256") != sha256(path):
        raise SystemExit(f"{path}: its sha256 does not match the pinned manifest")
    return {"file": path, "sha256": entry["sha256"], "manifest_sha256": pinned}


def require_unseen(run_dir: str) -> None:
    rows = [it.meta for it in iter_run(run_dir)]
    bad = sum(1 for m in rows if m.get("unseen") is not True)
    if not rows or bad:
        raise SystemExit(f"{run_dir}: {bad} of {len(rows)} rows lack \"unseen\": true; a pilot or arm E generation "
                         "0-3 pool must be marked by the sampler (v2 section 0.6)")
