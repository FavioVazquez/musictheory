"""The v2 coherence entry points with frozen floors (v2 pre-registration sections 4.1, 4.3, 12.1).

`mtcoh.frozen:coherent_main1909` and `mtcoh.frozen:coherent_calib1890` are callables abc_text -> bool for the model
lane's arm E selector (and anything else that needs "passes the coherence floor"): the piece as scored (length cap
applied) passes both floors and is not empty. The floors and voice bounds come from eval/v2/frozen_numbers.json,
written once by eval/scripts/v2_numbers.py from the pinned v2 build at the manifest amendment; every call checks that
file's manifest SHA-256 against the v2 pin in eval/v2/prereg.json `data_builds` (with eval/v2/amendments.json
overlaid) and refuses otherwise.
Imports only mtcoh.coherence, mtselect.protocol (standard library) and the standard library; never a detector.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache

from .coherence import measures, passes, scored

EVAL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NUMBERS = os.path.join(EVAL, "v2", "frozen_numbers.json")
PREREG = os.path.join(EVAL, "v2", "prereg.json")


@lru_cache(maxsize=4)
def numbers(path: str = NUMBERS, prereg_path: str = PREREG) -> dict:
    if not os.path.exists(path):
        raise SystemExit(f"{path} does not exist: written by eval/scripts/v2_numbers.py at the v2 manifest amendment")
    import hashlib

    from mtselect.protocol import effective  # prereg.json overlaid with its amendments.json (pins arrive by amendment)

    pre = effective(prereg_path)
    want = pre.get("frozen_numbers_sha256")
    if not want or hashlib.sha256(open(path, "rb").read()).hexdigest() != want:
        raise SystemExit(f"{path}: sha256 does not match prereg.json frozen_numbers_sha256 ({want}); the manifest "
                         "amendment pins it")
    n = json.load(open(path))
    pin = next((b.get("manifest_sha256") for b in pre.get("data_builds", [])
                if b.get("name") == "v2"), None)
    if not pin or n.get("manifest_sha256") != pin:
        raise SystemExit(f"{path} was computed on manifest {n.get('manifest_sha256')}, not the pinned v2 build {pin}")
    return n


def coherent(abc_text: str, experiment: str) -> bool:
    fl = numbers()["experiments"][experiment]["floors"]
    try:
        return passes(measures(scored(abc_text)), fl)
    except Exception:  # noqa: BLE001 - unparsable or over the length cap: not coherent
        return False


def coherent_main1909(abc_text: str) -> bool:
    return coherent(abc_text, "main1909")


def coherent_calib1890(abc_text: str) -> bool:
    return coherent(abc_text, "calib1890")
