"""scripts/make_plan.py: a selection-aware null kind whose three pools are all empty leaves the C / CN baselines and is
named in dropped_empty_baselines; a kind with any non-empty seed stays; nothing else changes. Synthetic dirs only."""
import importlib.util
import json
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "make_plan.py"


def load(runs: Path):
    spec = importlib.util.spec_from_file_location("make_plan_t", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.RUNS = runs
    return m


@pytest.fixture
def runs():
    import shutil
    d = ROOT / "runs" / ".test-exec" / uuid.uuid4().hex[:12] / "runs"
    d.mkdir(parents=True)
    yield d
    shutil.rmtree(d.parent, ignore_errors=True)


def pool(runs: Path, rel: str, n: int | None):
    s = runs / rel / "samples"
    s.mkdir(parents=True)
    if n is not None:
        (s / "index.jsonl").write_text("".join("{}\n" for _ in range(n)))


def test_all_empty_kind_is_dropped_others_kept(runs):
    m = load(runs)
    full = m.plan()
    for d in m.all_dirs(full):
        pool(runs, str(Path(d).relative_to(runs)), 3)
    for s in (0, 1, 2):  # random empty in every seed (R); ngram3 empty in two seeds only; shuffle_bars empty (N)
        for rel, n in ((f"sel/c1750-null-random-sel-s{s}", 0), (f"sel/c1750-null-shuffle_bars-selN-s{s}", 0),
                       (f"sel/c1750-null-ngram3-sel-s{s}", 0 if s < 2 else 3)):
            (runs / rel / "samples" / "index.jsonl").write_text("" if n == 0 else "{}\n" * n)
    p = m.drop_empty_baselines(m.plan())
    assert {a: sorted(v) for a, v in p["dropped_empty_baselines"].items()} == {"C": ["random"], "CN": ["shuffle_bars"]}
    assert all(e["n"] == 0 and "ruling" in e["ruling"] for v in p["dropped_empty_baselines"].values() for e in v.values())
    assert "random" not in p["baselines"]["C"] and "random" in p["baselines"]["CN"]
    assert "shuffle_bars" not in p["baselines"]["CN"] and "ngram3" in p["baselines"]["C"]
    want = json.loads(json.dumps(full))
    del want["baselines"]["C"]["random"], want["baselines"]["CN"]["shuffle_bars"]
    assert {k: v for k, v in p.items() if k != "dropped_empty_baselines"} == want


def test_no_empty_kind_is_a_no_op(runs):
    """dropped: none. Every pool non-empty: the plan equals the frozen make_plan's except the empty dropped key."""
    m = load(runs)
    full = m.plan()
    for d in m.all_dirs(full):
        pool(runs, str(Path(d).relative_to(runs)), 3)
    p = m.drop_empty_baselines(m.plan())
    assert p.pop("dropped_empty_baselines") == {"C": {}, "CN": {}}
    assert p == json.loads(json.dumps(full)) and len(m.all_dirs(p)) == 114


def test_missing_index_is_not_empty(runs):
    m = load(runs)
    for d in m.all_dirs(m.plan()):
        pool(runs, str(Path(d).relative_to(runs)), None)
    p = m.drop_empty_baselines(m.plan())
    assert p["dropped_empty_baselines"] == {"C": {}, "CN": {}}


def test_cli_prints_no_count_or_name(runs):
    import shutil
    (runs.parent / "scripts").mkdir()
    shutil.copy(SCRIPT, runs.parent / "scripts" / "make_plan.py")  # ROOT = the synthetic tree, never the real runs/
    out = runs.parent / "plan.json"
    r = subprocess.run([sys.executable, "-I", str(runs.parent / "scripts" / "make_plan.py"), str(out)],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0 and "plan written" in r.stdout and "run dirs;" not in r.stdout
    assert "dropped_empty_baselines" in json.loads(out.read_text())
