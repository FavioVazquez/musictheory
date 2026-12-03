"""Phase one's story counts phase one's frozen generations only (director 2026-11-30, the final export): eval/frozen
also holds v2's frozen generation sets and baselines (gen-v2-*, pools-v2-*, base-v2-*, null-v2-*), and story.frozen
read every gen-*/pools-* manifest, filing "gen-v2-main1909-A-s0" under main1909, arm A. The story's chapter 5 then
showed 614,000 generations in 127 pools instead of phase one's 246,000 in 51. Fail-first: on 001e475 the mixed
directory counts the v2 manifests."""
import json
from pathlib import Path

import pytest

from studio import pools as P
from studio import story


def _put(d: Path, name: str, n: int):
    (d / name).write_text(json.dumps({"n": n}), encoding="utf-8")


def test_v2_manifests_are_not_phase_ones(tmp_path):
    for name, n in [("gen-v1.4.2-main1909-A-s0.json", 10000), ("gen-v1.4.2-calib1890-B-s1.json", 2000),
                    ("pools-v1.4.2-control-30m-s0-armA.json", 2000), ("base-v1.4.2-main1909-ngram3-s0.json", 500),
                    ("null-v1.4.2-main1909-shuffle-s0.json", 300),
                    ("gen-v2-main1909-A-s0.json", 2000), ("gen-v2-main1909-ckpt10C-s4.json", 10000),
                    ("pools-v2-control-100m-s0-armA.json", 2000), ("base-v2-main1909-ngram3-s0.json", 700),
                    ("null-v2-main1909-shuffle-s0.json", 900)]:
        _put(tmp_path, name, n)
    _put(tmp_path, "gen-v3-main1909-A-s0.json", 4000)  # an allowlist: a later version cannot leak in either
    fz = story.frozen(tmp_path, [])
    assert not any("v2" in p["run"] or "v3" in p["run"] for p in fz["pools"]), fz["pools"]
    assert sorted(p["run"] for p in fz["pools"]) == ["gen-v1.4.2-calib1890-B-s1", "gen-v1.4.2-main1909-A-s0",
                                                     "pools-v1.4.2-control-30m-s0-armA"], fz["pools"]
    assert fz["total"] == 14000 and fz["n_pools"] == 3 and fz["baseline_samples"] == 800, fz


def test_the_real_freeze_directory_gives_phase_ones_counts():
    d = P.default_frozen_dir()  # None without git (a copy or an archive of the repository)
    if d is None or not d.is_dir():
        pytest.skip("no eval/frozen in the main checkout (or no git)")
    fz = story.frozen(d, [])
    assert all("-v1." in p["run"] and "v2" not in p["run"] for p in fz["pools"]), [p["run"] for p in fz["pools"] if "v2" in p["run"] or "-v1." not in p["run"]][:5]
    # phase one's published counts (the mount of cd90df5, 2026-11-29): 51 pools, 246,000 generations, 472,383 baseline samples
    assert (fz["n_pools"], fz["total"], fz["baseline_samples"]) == (51, 246000, 472383), (fz["n_pools"], fz["total"], fz["baseline_samples"])
