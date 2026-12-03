"""v2_main.sh (director 2026-11-27): the v2 main runs after the final recipe, fail-closed on the data audit, the
preflight of each experiment and the guard; resume; and v2_guard.sh's WATCH / control routing. Stubs only (no GPU)."""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parents[1] / "scripts"
MAIN = SCRIPTS / "v2_main.sh"
GUARD = SCRIPTS / "v2_guard.sh"
DIRS = ("v2-main1909-fulltext", "v2-calib1890-fulltext", "v2-main1909-scores")


def _rulings_on_main() -> bool:
    """v2_main.sh reads R1 from `git show main:docs/v2/RULINGS.md`: false in a copy without git or without main."""
    if not shutil.which("git"):
        return False
    r = subprocess.run(["git", "-C", str(SCRIPTS.parents[1]), "show", "main:docs/v2/RULINGS.md"], capture_output=True,
                       text=True)
    return r.returncode == 0 and any(ln.startswith("## R1,") for ln in r.stdout.splitlines())


needs_main_rulings = pytest.mark.skipif(not _rulings_on_main(), reason="v2_main.sh needs a git repository whose main "
                                        "has docs/v2/RULINGS.md with R1 (git show main:)")


def setup(tmp_path, audit=True, preflight_fail="", main_rc=0, recipe="FINAL RECIPE: 100m at 1x (pilot gate passed at 1x; no remedy)", guard_up=True):
    runs = tmp_path / "runs"
    for d in DIRS:
        (runs / "data" / d).mkdir(parents=True)
        (runs / "data" / d / "meta.json").write_text("{}")
    (runs / "v2-chain").mkdir(parents=True)
    (runs / "v2-chain" / "final-recipe.txt").write_text(recipe + "\n")
    state = runs / "v2-main"
    state.mkdir()
    if audit:
        (state / "data-audit.CLEAN").write_text("CLEAN\n")
    calls = tmp_path / "calls.txt"
    pre = tmp_path / "preflight.py"
    pre.write_text(f"""import sys
open({str(calls)!r}, "a").write("preflight " + " ".join(sys.argv[1:]) + "\\n")
exp = sys.argv[sys.argv.index("--experiment") + 1]
bad = exp == {preflight_fail!r}
print("PILOT PREFLIGHT " + ("FAIL experiment" if bad else "PASS"))
sys.exit(1 if bad else 0)
""")
    main = tmp_path / "main_runs.sh"
    main.write_text(f"""echo "main $* RULINGS=${{RULINGS:-}} TAG=${{TAG:-}} BUDGET_MULT=${{BUDGET_MULT:-}} VARIANT=${{VARIANT:-}} CONFIG=$(basename "${{CONFIG:-}}") GUARD_FILE=${{GUARD_FILE:-}}" >> {calls}
exit {main_rc}
""")
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": "python3", "PREFLIGHT_PY": str(pre), "MAIN_RUNS_SH": str(main),
           "GUARD_PROBE": "true" if guard_up else "false"}
    return runs, state, calls, env


def run(env, **extra):
    return subprocess.run(["bash", str(MAIN)], capture_output=True, text=True, env={**env, **extra}, timeout=60)


@needs_main_rulings
def test_full_order_and_markers(tmp_path):
    runs, state, calls, env = setup(tmp_path)
    r = run(env)
    assert r.returncode == 0, r.stdout + r.stderr
    lines = calls.read_text().splitlines()
    pre = [x for x in lines if x.startswith("preflight")]
    assert [x.split("--experiment ")[1].split()[0] for x in pre] == ["main1909", "calib1890", "control"]
    assert "/v2-calib1890-fulltext " in pre[1] and "/v2-main1909-scores " in pre[2] and "--seed 0" in pre[2]
    assert "main-v2-main1909-scores-100m-v2r1x-s0" in pre[2] and "--budget-mult 1 " in pre[0]
    main = [x for x in lines if x.startswith("main")]
    assert len(main) == 1
    want = " ".join(f"main1909:{s} calib1890:{s} control:{s}" for s in range(5))
    assert main[0].startswith(f"main 100m v2 {want} RULINGS=R1 docs/v2/RULINGS.md @ main ")
    assert " TAG=v2r1x BUDGET_MULT=1 VARIANT=fulltext CONFIG=v2-100m.json" in main[0]
    log = (state / "RUNLOG.md").read_text()
    assert "rulings: R1 docs/v2/RULINGS.md @ main " in log and "- run control:4: runs/main-v2-main1909-scores-100m-v2r1x-s4" in log
    assert log.count("- data ") == 3

    assert main[0].endswith(f"GUARD_FILE={state}/GUARD-FAILED")
    for s in ("recipe", "preflight", "runs", "main"):
        assert (state / f"{s}.done").exists()
    assert "MAIN RUNS DONE" in r.stdout and " UTC v2-main: " in r.stdout
    r2 = run(env)  # resume: every stage done, nothing reruns
    assert r2.returncode == 0 and len(calls.read_text().splitlines()) == len(lines)


@needs_main_rulings
def test_stops_without_data_audit(tmp_path):
    runs, state, calls, env = setup(tmp_path, audit=False)
    r = run(env)
    assert r.returncode == 1 and "MAIN STOPPED at preflight" in r.stdout and not calls.exists()


@needs_main_rulings
def test_stops_on_failed_preflight(tmp_path):
    runs, state, calls, env = setup(tmp_path, preflight_fail="control")
    r = run(env)
    assert r.returncode == 1 and "preflight control FAILED" in r.stdout and "MAIN STOPPED at preflight" in r.stdout
    assert not any(x.startswith("main") for x in calls.read_text().splitlines())
    assert not (state / "preflight.done").exists()


@needs_main_rulings
def test_stops_without_guard_and_on_failed_runs(tmp_path):
    runs, state, calls, env = setup(tmp_path, guard_up=False)
    r = run(env, GUARD_WAIT_S="5")
    assert r.returncode == 1 and "is not running after 5 s" in r.stdout and "waiting for tmux v2-main-guard" in r.stdout
    assert not any(x.startswith("main") for x in calls.read_text().splitlines())
    runs, state, calls, env = setup(tmp_path / "b", main_rc=4)
    r = run(env)
    assert r.returncode == 1 and "main_runs.sh exited 4" in r.stdout and not (state / "runs.done").exists()


@needs_main_rulings
def test_recipe_from_final_recipe_and_bad_recipe(tmp_path):
    runs, state, calls, env = setup(tmp_path, recipe="FINAL RECIPE: 100m at 2x (pilot gate failed at 1x; remedy 2x)")
    r = run(env)
    assert r.returncode == 0, r.stdout
    assert "TAG=v2r2x BUDGET_MULT=2 " in [x for x in calls.read_text().splitlines() if x.startswith("main")][0]
    runs, state, calls, env = setup(tmp_path / "b", recipe="nothing")
    r = run(env)
    assert r.returncode == 1 and "MAIN STOPPED at recipe" in r.stdout


@needs_main_rulings
def test_dry_run_writes_no_markers(tmp_path):
    runs, state, calls, env = setup(tmp_path, guard_up=False)
    r = run(env, DRY_RUN="1")
    assert r.returncode == 0, r.stdout
    assert not any(state.glob("*.done"))


def test_guard_watch_routes_control_to_control_check(tmp_path):
    runs = tmp_path / "runs"
    names = ["main-v2-main1909-100m-v2r1x-s0", "main-v2-calib1890-100m-v2r1x-s0", "main-v2-main1909-scores-100m-v2r1x-s0",
             "main-v2-main1909-100m-v2pilot1x-s9", "main-v1.4.2-main1909-100m-v2r1x-s0"]
    for n in names:
        (runs / n).mkdir(parents=True)
        (runs / n / "metrics.jsonl").write_text('{"step": 250, "val_loss_stream": {"abc": 1.0}}\n')
    calls = tmp_path / "checks.txt"
    for f, word in (("straight.py", "STRAIGHT"), ("control.py", "CONTROL")):
        (tmp_path / f).write_text(f"import sys\nopen({str(calls)!r}, 'a').write('{word} ' + sys.argv[1] + '\\n')\n"
                                  f"print('{word}-RUN CHECK PASS')\n")
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": "python3", "CHECK_PY": str(tmp_path / "straight.py"),
           "CONTROL_CHECK_PY": str(tmp_path / "control.py"), "WATCH": "main-v2-*-v2r1x-s*",
           "STATE_DIR": str(runs / "v2-main"), "DONE_MARKER": "main.done", "CHAIN_TMUX": "no-such-session-v2main-test",
           "POLL_S": "1"}
    r = subprocess.run(["bash", str(GUARD)], capture_output=True, text=True, env=env, timeout=30)
    assert r.returncode == 2, r.stdout + r.stderr  # tmux absent: exits after one pass
    got = sorted(x.split()[0] + " " + Path(x.split()[1]).name for x in calls.read_text().splitlines())
    assert got == ["CONTROL main-v2-main1909-scores-100m-v2r1x-s0", "STRAIGHT main-v2-calib1890-100m-v2r1x-s0",
                   "STRAIGHT main-v2-main1909-100m-v2r1x-s0"]
    assert (runs / "v2-main" / "guard-main-v2-main1909-scores-100m-v2r1x-s0.ok").exists()
    assert "score-only control" in r.stdout and "before main.done" in r.stdout
    (runs / "v2-main" / "main.done").write_text("x\n")
    r = subprocess.run(["bash", str(GUARD)], capture_output=True, text=True, env=env, timeout=30)
    assert r.returncode == 0 and "chain stage done (main.done)" in r.stdout
