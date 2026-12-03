"""v2_chain.sh stage order, the conditional 500M rung, stop-on-failure and resume, with stub scripts (no GPU)."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parents[1] / "scripts"
CHAIN = SCRIPTS / "v2_chain.sh"
D = "v1.4.2-main1909-fulltext"


def complete(run: Path):
    run.mkdir(parents=True, exist_ok=True)
    (run / "sessions.jsonl").write_text('{"event": "end", "status": "complete"}\n')


def setup(tmp_path, sizes=("30m", "100m", "250m"), needs="no", recipe="100m at 1x", ladder_rc=0, main_rc=0):
    runs = tmp_path / "runs"
    (runs / "data" / D).mkdir(parents=True)
    for s in sizes:
        for r in ("stable", "cool0.5x", "cool1x", "cool2x"):
            complete(runs / f"v2ladder-{D}-{s}-{r}")
    calls = tmp_path / "calls.txt"
    ladder = tmp_path / "ladder.sh"
    ladder.write_text(f"""echo "ladder $*" >> {calls}
for r in stable cool0.5x cool1x cool2x; do d={runs}/v2ladder-{D}-$1-$r; mkdir -p $d
  echo '{{"status": "complete"}}' > $d/sessions.jsonl; done
exit {ladder_rc}
""")
    main = tmp_path / "main_runs.sh"
    main.write_text(f'echo "main $* CONFIG=${{CONFIG:-}} TAG=${{TAG:-}} BUDGET_MULT=${{BUDGET_MULT:-}} '
                    f'VARIANT=${{VARIANT:-}} NEED=${{NEED_GIB_OVERRIDE:-}}" >> {calls}\nexit {main_rc}\n')
    choice = tmp_path / "choice.py"
    choice.write_text(f"""import sys
open({str(calls)!r}, "a").write("choice " + " ".join(a.rsplit("-", 2)[-2] + "-" + a.rsplit("-", 1)[-1]
                                                   for a in sys.argv[1:]) + "\\n")
has500 = any("-500m-" in a for a in sys.argv[1:])
print("CHOSEN RECIPE (v2 plan section 2): " + ("250m at 2x" if has500 else {recipe!r}) + " (x)")
if not has500:
    print("NEEDS_500M {needs} (250m vs 100m at their chosen budgets)")
""")
    env = {**os.environ, "RUNS_ROOT": str(runs), "LADDER_SH": str(ladder), "MAIN_RUNS_SH": str(main),
           "CHOICE_PY": str(choice), "LADDER_TMUX": "no-such-session-v2chain-test",
           "LADDER_PGREP": "no-such-process-v2chain-test", "POLL_S": "1"}
    return runs, calls, env


def run(env):
    return subprocess.run(["bash", str(CHAIN)], capture_output=True, text=True, env=env)


def test_chain_no_500m(tmp_path):
    runs, calls, env = setup(tmp_path)
    r = run(env)
    assert r.returncode == 0, r.stderr
    lines = calls.read_text().splitlines()
    assert lines[0].startswith("choice ") and "500m" not in lines[0] and len(lines[0].split()) == 10
    assert not any(l.startswith("ladder") for l in lines)
    v2, p1 = lines[1], lines[2]
    assert v2.startswith("main 100m v1.4.2 main1909:0 main1909:1 main1909:2 main1909:3 main1909:4 ")
    assert "configs/v2-100m.json" in v2 and "TAG=v2r1x" in v2 and "BUDGET_MULT=1" in v2
    assert "VARIANT=fulltext" in v2 and "NEED=11" in v2
    assert p1.startswith("main 30m v1.4.2 main1909:3 main1909:4 CONFIG= TAG= BUDGET_MULT= VARIANT=")
    assert "CHAIN DONE" in r.stdout and "100m at 1x" in r.stdout
    assert (runs / "v2-chain" / "choice.txt").read_text().startswith("CHOSEN RECIPE")
    r = run(env)  # resume: every stage is marked, nothing reruns
    assert r.returncode == 0 and len(calls.read_text().splitlines()) == 3


def test_chain_runs_500m_then_rechooses(tmp_path):
    runs, calls, env = setup(tmp_path, needs="yes")
    r = run(env)
    assert r.returncode == 0, r.stderr
    lines = calls.read_text().splitlines()
    assert lines[1] == f"ladder 500m {runs}/data/{D}"
    assert lines[2].startswith("choice ") and "500m-cool2x" in lines[2] and len(lines[2].split()) == 13
    assert lines[3].startswith("main 250m ") and "TAG=v2r2x" in lines[3] and "NEED=19" in lines[3]
    assert "recipe from choice-500m.txt: 250m at 2x" in r.stdout


def test_chain_stops_on_incomplete_rung(tmp_path):
    runs, calls, env = setup(tmp_path)
    (runs / f"v2ladder-{D}-250m-cool2x" / "sessions.jsonl").write_text('{"status": "stopped"}\n')
    r = run(env)
    assert r.returncode != 0 and "CHAIN STOPPED at stage check" in r.stderr and "250m-cool2x" in r.stderr
    assert not calls.exists()
    complete(runs / f"v2ladder-{D}-250m-cool2x")  # fixed by hand: the rerun resumes at check
    r = run(env)
    assert r.returncode == 0, r.stderr


@pytest.mark.parametrize("what", ["ladder", "main"])
def test_chain_failed_stage_stops_without_skipping(tmp_path, what):
    runs, calls, env = setup(tmp_path, needs="yes" if what == "ladder" else "no",
                             ladder_rc=3 if what == "ladder" else 0, main_rc=3 if what == "main" else 0)
    r = run(env)
    assert r.returncode != 0 and "CHAIN STOPPED" in r.stderr
    lines = calls.read_text().splitlines()
    if what == "ladder":
        assert "at stage 500m" in r.stderr and not any(l.startswith("main") for l in lines)
        assert not (runs / "v2-chain" / "500m.done").exists()
    else:
        assert "at stage ablation" in r.stderr and len([l for l in lines if l.startswith("main")]) == 1
        assert not (runs / "v2-chain" / "ablation.done").exists()


def test_chain_waits_for_ladder(tmp_path):
    runs, calls, env = setup(tmp_path)
    p = subprocess.Popen(["bash", "-c", "exec -a v2chain-test-fake-ladder sleep 3"])
    try:
        env["LADDER_PGREP"] = "v2chain-test-fake-ladder"
        r = run(env)
    finally:
        p.wait()
    assert r.returncode == 0, r.stderr
    assert "waiting for the ladder" in r.stdout


def test_chain_dry_run(tmp_path):
    runs, calls, env = setup(tmp_path)
    env["MAIN_RUNS_SH"] = str(SCRIPTS / "main_runs.sh")
    env["DATA_ROOT"] = str(runs / "data")  # main_runs.sh reads these, not the checkout's runs/data (off the box)
    for d in ("v1.4.2-main1909", f"{D}"):
        (runs / "data" / d).mkdir(parents=True, exist_ok=True)
        (runs / "data" / d / "meta.json").write_text("{}")
    r = subprocess.run(["bash", str(CHAIN)], capture_output=True, text=True,
                       env={**env, "DRY_RUN": "1", "DRY_RECIPE": "100m 2"})
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "wait: pending" in out and "stop: pending" in out and not calls.exists()
    dry = [l.strip() for l in out.splitlines() if "DRY_RUN mtmodel.train" in l]
    assert len(dry) == 7
    assert "main-v1.4.2-main1909-100m-v2r2x-s0 " in dry[0] and "--budget-mult 2" in dry[0]
    assert f"/data/{D} " in dry[0] and "configs/v2-100m.json" in dry[0]
    assert "main-v1.4.2-main1909-30m-s3 " in dry[5] and "--budget-mult" not in dry[5]
    assert "configs/ladder-30m.json" in dry[5] and "/data/v1.4.2-main1909 " in dry[5]


GUARD = SCRIPTS / "v2_guard.sh"
MAIN = SCRIPTS / "main_runs.sh"


def guard_env(tmp_path, check_rc):
    runs = tmp_path / "runs"
    run = runs / "main-v1.4.2-main1909-100m-v2r1x-s0"
    run.mkdir(parents=True)
    (run / "metrics.jsonl").write_text('{"step": 10, "lr_mult": 0.1, "tokens": 1}\n{"step": 250, "val_loss_stream": {"abc": 1.0}}\n')
    check = tmp_path / "check.py"
    check.write_text(f"import sys\nprint('STRAIGHT-RUN CHECK ' + ('PASS' if {check_rc} == 0 else 'FAIL max_steps'))\n"
                     f"sys.exit({check_rc})\n")
    env = {**os.environ, "RUNS_ROOT": str(runs), "CHECK_PY": str(check), "PY": "python3",
           "CHAIN_TMUX": "no-such-session-v2guard-test", "POLL_S": "1"}
    return runs, run, env


def test_guard_pass_marks_run(tmp_path):
    runs, run, env = guard_env(tmp_path, 0)
    r = subprocess.run(["bash", str(GUARD)], capture_output=True, text=True, env=env)
    assert r.returncode == 2, r.stderr  # tmux v2-chain absent in the test: exits after the first pass
    assert "PASS main-v1.4.2-main1909-100m-v2r1x-s0" in r.stdout
    assert (runs / "v2-chain" / f"guard-{run.name}.ok").read_text().startswith("STRAIGHT-RUN CHECK PASS")
    assert not (runs / "v2-chain" / "GUARD-FAILED").exists()


def test_guard_fail_writes_file_and_stops_the_run(tmp_path):
    runs, run, env = guard_env(tmp_path, 1)
    fake = subprocess.Popen(["bash", "-c", f'exec -a "python -m mtmodel.train --config c --run {run} --data d" sleep 30'])
    try:
        r = subprocess.run(["bash", str(GUARD)], capture_output=True, text=True, env=env, timeout=20)
        assert fake.wait(timeout=10) == -15
    finally:
        if fake.poll() is None:
            fake.kill()
    assert r.returncode == 1 and "GUARD FAILED" in r.stdout and "SIGTERM mt-train pid" in r.stdout
    assert "FAIL max_steps" in (runs / "v2-chain" / "GUARD-FAILED").read_text()


def stub_main_env(tmp_path, status):
    runs, data = tmp_path / "runs", tmp_path / "data"
    (data / "v1.4.2-main1909").mkdir(parents=True)
    (data / "v1.4.2-main1909" / "meta.json").write_text("{}")
    calls = tmp_path / "train-calls.txt"
    pkg = tmp_path / "stub" / "mtmodel"  # /tmp is noexec: stub modules for `python3 -m`, not an executable
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text("")
    (pkg / "gpu.py").write_text("print(42)\n")
    (pkg / "train.py").write_text(f"""import sys, pathlib
run = pathlib.Path(sys.argv[sys.argv.index("--run") + 1])
open({str(calls)!r}, "a").write(str(run) + "\\n")
run.mkdir(parents=True, exist_ok=True)
(run / "sessions.jsonl").write_text('{{"event": "end", "status": "{status}"}}\\n')
""")
    env = {**os.environ, "RUNS_ROOT": str(runs), "DATA_ROOT": str(data), "PY": "python3", "PYTHONPATH": str(tmp_path / "stub"), "NO_SCOPE": "1",
           "LOCK": str(tmp_path / "lock")}
    return runs, calls, env


def run_main(tmp_path, env, *args):
    """main_runs.sh with output to files: its lock holder's `sleep 120` keeps inherited pipes open after it exits."""
    out, err = tmp_path / "main.out", tmp_path / "main.err"
    with open(out, "w") as o, open(err, "w") as e:
        rc = subprocess.run(["bash", str(MAIN), *args], stdout=o, stderr=e, env=env).returncode
    return subprocess.CompletedProcess(args, rc, out.read_text(), err.read_text())


@pytest.mark.skipif(not shutil.which("flock"), reason="main_runs.sh serializes launches with flock (util-linux)")
def test_main_runs_stops_on_interrupted_run(tmp_path):
    runs, calls, env = stub_main_env(tmp_path, "interrupted")
    r = run_main(tmp_path, env, "30m", "v1.4.2", "main1909:3", "main1909:4")
    assert r.returncode == 4 and "not complete" in r.stderr
    assert calls.read_text().splitlines() == [str(runs / "main-v1.4.2-main1909-30m-s3")]
    runs, calls, env = stub_main_env(tmp_path / "ok", "complete")
    # a complete run passes (one run only: a second launch within 2 min waits on the lock holder's sleep 120)
    r = run_main(tmp_path / "ok", env, "30m", "v1.4.2", "main1909:3")
    assert r.returncode == 0, r.stderr
    assert len(calls.read_text().splitlines()) == 1 and "main runs 30m v1.4.2 done" in r.stdout


def test_main_runs_refuses_after_guard_failure(tmp_path):
    runs, calls, env = stub_main_env(tmp_path, "complete")
    (runs / "v2-chain").mkdir(parents=True)
    (runs / "v2-chain" / "GUARD-FAILED").write_text("check failed\n")
    r = run_main(tmp_path, env, "30m", "v1.4.2", "main1909:3")
    assert r.returncode == 4 and "refusing to launch" in r.stderr and not calls.exists()
