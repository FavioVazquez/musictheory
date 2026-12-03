"""Arm C selection (src/expc/select_c.py): knowledge-free imports (transitive) and the pre-registered steps."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
FORBIDDEN = ("expc.targets", "expc.validate", "expc.validate_population", "expc.guard_numbers", "mteval.features",
             "mteval.theory", "mteval.stats", "mteval.report", "mteval.classifier", "mteval.copying")


def test_transitive_imports_are_detector_free():
    code = ("import sys; sys.path.insert(0, %r); import expc.select_c as s; "
            "s.descriptors; import sklearn.neighbors; print('\\n'.join(sorted(sys.modules)))" % str(SRC))
    mods = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True).stdout.split()
    bad = [m for m in mods if any(m == f or m.startswith(f + ".") for f in FORBIDDEN)]
    assert not bad, bad


def test_source_never_names_results_paths_except_the_refusal():
    lines = [l for l in (SRC / "expc" / "select_c.py").read_text().splitlines() if "results" in l]
    assert lines and all("refus" in l or "never" in l or "experiment_c/results\" in" in l or "review L1" in l
                         for l in lines), lines


@pytest.mark.parametrize("bad", ["results", "runs/analysis/cache"])
def test_refuses_a_results_or_analysis_path(tmp_path, bad):
    sys.path.insert(0, str(SRC))
    from expc import select_c
    with pytest.raises(SystemExit, match="never reads"):
        select_c.main(["--pool", str(ROOT / bad), "--nll", "x", "--val-nll", "y", "--population", "R",
                       "--keep", "1", "--out", str(tmp_path)])


VAL = ROOT / "data/build/c1750-v1/c1750/val.jsonl"


def _toy_pool(tmp_path, seeds=(0,), n=30, bad_every=5):
    pool = tmp_path / "pool" / "samples"
    pool.mkdir(parents=True)
    recs = [json.loads(l) for l in open(VAL)][:n]
    with open(pool / "index.jsonl", "w") as idx, open(tmp_path / "nll.jsonl", "w") as nf:
        for i, r in enumerate(recs):
            sid = f"s{i:03d}"
            idx.write(json.dumps({"sample_id": sid, "train_seed": seeds[i % len(seeds)], "arm": "C"}) + "\n")
            (pool / f"{sid}.abc").write_text(r["abc"])
            nf.write(json.dumps({"sample_id": sid, "nll": 1.0 if i % bad_every else 9.0}) + "\n")
    with open(tmp_path / "val_nll.jsonl", "w") as vf:
        for i, l in enumerate(open(VAL)):
            vf.write(json.dumps({"id": json.loads(l)["id"], "nll": 1.0 + i / 100}) + "\n")
    return str(tmp_path / "pool"), str(tmp_path / "nll.jsonl"), str(tmp_path / "val_nll.jsonl")


@pytest.mark.skipif(not VAL.exists(), reason="derived build not written")
def test_selection_steps_on_a_toy_pool(tmp_path, monkeypatch):
    sys.path.insert(0, str(SRC))
    from expc import select_c

    monkeypatch.setattr(select_c, "check_frozen", lambda *a, **k: (True, "", {}))
    pool, nll, val = _toy_pool(tmp_path)
    s = select_c.select(pool, nll, val, "R", str(tmp_path / "out"), keep=5)
    assert s["voice_bounds"][0] >= 1 and s["voice_bounds"][1] >= s["voice_bounds"][0]
    g = s["groups"]["0"]
    assert g["pool"] == 30 and g["pass_nll_floor"] <= g["pass_voice_bound"] <= g["pass_population"] <= 30
    assert g["kept"] == min(5, g["pass_nll_floor"])
    rows = [json.loads(l) for l in open(tmp_path / "out" / "samples" / "index.jsonl")]
    assert all(int(r["sample_id"][1:]) % 5 for r in rows)  # NLL-floor failures never kept
    nov = [r["novelty"] for r in rows]
    assert nov == sorted(nov, reverse=True)
    sN = select_c.select(pool, nll, val, "N", str(tmp_path / "outN"), keep=5)
    assert sN["population_numbers"]["guard_maxrun"] == 3


@pytest.mark.skipif(not VAL.exists(), reason="derived build not written")
def test_refuses_multi_seed_pool_and_incomplete_nll(tmp_path, monkeypatch):
    sys.path.insert(0, str(SRC))
    from expc import select_c

    monkeypatch.setattr(select_c, "check_frozen", lambda *a, **k: (True, "", {}))
    pool, nll, val = _toy_pool(tmp_path / "a", seeds=(0, 1))
    with pytest.raises(SystemExit, match="train_seeds"):  # audit-select N1: one floor per model
        select_c.select(pool, nll, val, "R", str(tmp_path / "o1"), keep=5)
    pool, nll, val = _toy_pool(tmp_path / "b")
    lines = open(val).read().splitlines()
    open(val, "w").write("\n".join(lines[:-1]) + "\n")
    with pytest.raises(SystemExit, match="c_val"):  # audit-select N2
        select_c.select(pool, nll, val, "R", str(tmp_path / "o2"), keep=5)
    pool, nll, val = _toy_pool(tmp_path / "c")
    lines = open(nll).read().splitlines()
    open(nll, "w").write("\n".join(lines[1:]) + "\n")
    with pytest.raises(SystemExit, match="lacks NLLs"):
        select_c.select(pool, nll, val, "R", str(tmp_path / "o3"), keep=5)


def test_refuses_a_changed_prereg(tmp_path, monkeypatch):
    sys.path.insert(0, str(SRC))
    from expc import select_c
    fake = tmp_path / "prereg.json"
    fake.write_text("{}")
    monkeypatch.setattr(select_c, "PREREG", fake)
    with pytest.raises(SystemExit):
        select_c.frozen_numbers()
