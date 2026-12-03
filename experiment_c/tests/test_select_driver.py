"""scripts/c1750_select.sh: the 20 selections per seed (prereg 5.2) under the fixed names, refused without inputs,
resumable. A stand-in python records each select_c call; nothing real is read."""
import os
import stat
import subprocess
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "c1750_select.sh"
NULLS = ["ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random"]


@pytest.fixture
def xdir():
    import shutil
    d = ROOT / "runs" / ".test-exec" / uuid.uuid4().hex[:12]
    d.mkdir(parents=True)
    yield d
    shutil.rmtree(d, ignore_errors=True)


def setup(d: Path, s=0, skip=()):
    runs = d / "runs"
    for p in [f"gen/c1750-{a}-s{s}" for a in ("C", "ckpt10C", "ckpt30C")] + \
             [f"null/c1750-null-{k}-s{s}" for k in NULLS + ["heldout_pool"]]:
        (runs / p).mkdir(parents=True)
    (runs / "nll").mkdir()
    for w in ["C", "ckpt10C", "ckpt30C", "val"] + [f"null-{k}" for k in NULLS + ["heldout_pool"]]:
        if w not in skip:
            (runs / "nll" / f"s{s}-{w}.jsonl").write_text("{}\n")
    py = d / "py"
    py.write_text(f"""#!/usr/bin/env bash
echo "$*" >> {d}/calls
out=""; prev=""; for a in "$@"; do [[ "$prev" == --out ]] && out="$a"; prev="$a"; done
mkdir -p "$out/samples"; echo '{{}}' > "$out/samples/index.jsonl"; echo '{{}}' > "$out/selection.json"
echo '{{"groups": 1}}'
""")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    return runs, py


def run(d, runs, py, s="0"):
    env = {"PATH": os.environ["PATH"], "HOME": str(d), "RUNS_ROOT": str(runs), "PY": str(py), "SKIP_GATE": "1"}
    return subprocess.run(["bash", str(SCRIPT), s], capture_output=True, text=True, env=env, timeout=60)


def test_twenty_selections_with_the_fixed_names(xdir):
    runs, py = setup(xdir)
    r = run(xdir, runs, py)
    assert r.returncode == 0, r.stdout + r.stderr
    calls = (xdir / "calls").read_text().splitlines()
    assert len(calls) == 20
    outs = sorted(c.split("--out ")[1].split()[0].rsplit("/", 1)[1] for c in calls)
    want = sorted(["c1750-Csel-s0", "c1750-CN-s0", "c1750-heldout_sel-s0", "c1750-heldout_selN-s0"]
                  + [f"c1750-null-{k}-{t}-s0" for k in NULLS + ["ckpt10C", "ckpt30C"] for t in ("sel", "selN")])
    assert outs == want
    for c in calls:
        name = c.split("--out ")[1].split()[0].rsplit("/", 1)[1]
        assert ("--population N" in c) == (name in ("c1750-CN-s0", "c1750-heldout_selN-s0") or "-selN-" in name)
        assert ("--keep-fraction 0.2" in c) == ("heldout" in name) and ("--keep 2000" in c) != ("heldout" in name)
        assert f"--val-nll {runs}/nll/s0-val.jsonl" in c
    c = next(c for c in calls if "c1750-null-ckpt10C-sel-s0" in c)
    assert f"--pool {runs}/gen/c1750-ckpt10C-s0 " in c and f"--nll {runs}/nll/s0-ckpt10C.jsonl " in c
    c = next(c for c in calls if "c1750-heldout_sel-s0" in c)
    assert f"--pool {runs}/null/c1750-null-heldout_pool-s0 " in c
    assert '"groups"' not in r.stdout  # select_c's summary goes to runs/logs/select/, not the terminal
    r2 = run(xdir, runs, py)  # resumable: everything done is kept
    assert r2.returncode == 0 and len((xdir / "calls").read_text().splitlines()) == 20 and "(0 new)" in r2.stdout


def test_refuses_without_every_nll_file(xdir):
    runs, py = setup(xdir, skip=("null-random",))
    r = run(xdir, runs, py)
    assert r.returncode == 3 and "inputs incomplete" in r.stderr and not (xdir / "calls").exists()


def test_refuses_when_the_frozen_gate_fails(xdir):
    runs, py = setup(xdir)
    gate = xdir / "gate"
    gate.write_text("#!/usr/bin/env bash\nexit 1\n")
    gate.chmod(gate.stat().st_mode | stat.S_IEXEC)
    env = {"PATH": os.environ["PATH"], "HOME": str(xdir), "RUNS_ROOT": str(runs), "PY": str(py), "GATE_PY": str(gate)}
    r = subprocess.run(["bash", str(SCRIPT), "0"], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 3 and "frozen gate failed" in r.stderr and not (xdir / "calls").exists()


def test_partial_selection_is_redone(xdir):
    runs, py = setup(xdir)
    part = runs / "sel" / "c1750-Csel-s0"
    (part / "samples").mkdir(parents=True)  # no selection.json: interrupted
    r = run(xdir, runs, py)
    assert r.returncode == 0 and "c1750-Csel-s0" in (xdir / "calls").read_text() and (part / "selection.json").exists()


def test_no_selected_run_shares_a_name_with_a_frozen_pool(xdir):
    """Manifests are named by the run dir's basename: a selection named like its pool would overwrite the pool's."""
    runs, py = setup(xdir)
    assert run(xdir, runs, py).returncode == 0
    outs = {c.split("--out ")[1].split()[0].rsplit("/", 1)[1] for c in (xdir / "calls").read_text().splitlines()}
    pools = {p.stem for p in (ROOT / "frozen").glob("*.json") if not (p.stem in outs)} | {f"c1750-{a}-s{s}" for a in
             ("A", "C", "ckpt10", "ckpt30", "ckpt10C", "ckpt30C") for s in (0, 1, 2)}
    assert not outs & pools


def test_pops_runs_r_only(xdir):
    runs, py = setup(xdir)
    env = {"PATH": os.environ["PATH"], "HOME": str(xdir), "RUNS_ROOT": str(runs), "PY": str(py), "SKIP_GATE": "1",
           "POPS": "R"}
    r = subprocess.run(["bash", str(SCRIPT), "0"], capture_output=True, text=True, env=env, timeout=60)
    calls = (xdir / "calls").read_text().splitlines()
    assert r.returncode == 0 and len(calls) == 10 and all("--population R" in c for c in calls)


def test_a_busy_seed_population_is_skipped(xdir):
    runs, py = setup(xdir)
    (runs / "sel").mkdir()
    lock = runs / "sel" / ".lock-s0-R"
    holder = subprocess.Popen(["flock", str(lock), "sleep", "20"])
    try:
        import time
        time.sleep(0.5)
        env = {"PATH": os.environ["PATH"], "HOME": str(xdir), "RUNS_ROOT": str(runs), "PY": str(py), "SKIP_GATE": "1",
               "POPS": "R"}
        r = subprocess.run(["bash", str(SCRIPT), "0"], capture_output=True, text=True, env=env, timeout=60)
        assert r.returncode == 0 and "busy" in r.stdout and not (xdir / "calls").exists()
    finally:
        holder.kill()
