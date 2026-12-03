"""v2_chain2.sh (director 2026-11-25): pilot after the final choice and before the ablation, the one remedy, the
waits for the sampling go and the gate result, resume and fail-closed stops, with stub scripts (no GPU)."""

import json
import os
import subprocess
from pathlib import Path

SCRIPTS = Path(__file__).parents[1] / "scripts"
CHAIN = SCRIPTS / "v2_chain2.sh"
D = "v1.4.2-main1909-fulltext"
POOL = "v2pilot-pool-v2-main1909-{size}-{k}x-s9"


def complete(run: Path):
    run.mkdir(parents=True, exist_ok=True)
    (run / "sessions.jsonl").write_text('{"event": "end", "status": "complete"}\n')


def setup(tmp_path, needs="no", recipe="100m at 1x", pool_rows=500, preflight_rc=0, audit=True, go=True):
    runs = tmp_path / "runs"
    (runs / "data" / D).mkdir(parents=True)
    for s in ("30m", "100m", "250m"):
        for r in ("stable", "cool0.5x", "cool1x", "cool2x"):
            complete(runs / f"v2ladder-{D}-{s}-{r}")
    calls = tmp_path / "calls.txt"
    ladder = tmp_path / "ladder.sh"
    ladder.write_text(f"""echo "ladder $*" >> {calls}
for r in stable cool0.5x cool1x cool2x; do d={runs}/v2ladder-{D}-$1-$r; mkdir -p $d
  echo '{{"status": "complete"}}' > $d/sessions.jsonl; done
""")
    main = tmp_path / "main_runs.sh"  # records the call; a pilot run gets a complete session and a best.pt
    main.write_text(f"""echo "main $* TAG=${{TAG:-}} BUDGET_MULT=${{BUDGET_MULT:-}} VARIANT=${{VARIANT:-}} NEED=${{NEED_GIB_OVERRIDE:-}} CONFIG=$(basename "${{CONFIG:-}}")" >> {calls}
if [[ "${{TAG:-}}" == v2pilot* ]]; then d={runs}/main-$2-main1909-$1-$TAG-s9; mkdir -p $d/ckpt
  echo '{{"status": "complete"}}' > $d/sessions.jsonl; : > $d/ckpt/best.pt; fi
""")
    choice = tmp_path / "choice.py"
    choice.write_text(f"""import sys
open({str(calls)!r}, "a").write("choice " + str(len(sys.argv) - 1) + "\\n")
has500 = any("-500m-" in a for a in sys.argv[1:])
print("CHOSEN RECIPE (v2 plan section 2): " + ("250m at 2x" if has500 else {recipe!r}) + " (x)")
if not has500:
    print("NEEDS_500M {needs} (250m vs 100m at their chosen budgets)")
""")
    stub = tmp_path / "stub" / "mtmodel"  # /tmp is noexec: a stub package for python3 -m, a stub preflight file
    stub.mkdir(parents=True)
    (stub / "__init__.py").write_text("")
    (stub / "gpu.py").write_text("print(40)\n")
    (stub / "sample.py").write_text(f"""import json, sys
from pathlib import Path
open({str(calls)!r}, "a").write("sample " + " ".join(sys.argv[1:]) + "\\n")
run = Path(sys.argv[sys.argv.index("--run") + 1]) / "samples"
run.mkdir(parents=True, exist_ok=True)
with open(run / "index.jsonl", "w") as f:
    for i in range({pool_rows}):
        f.write(json.dumps({{"sample_id": f"p{{i}}", "arm": "A", "temperature": 1.0, "unseen": True}}) + "\\n")
""")
    pre = tmp_path / "preflight.py"
    pre.write_text(f"""import sys
open({str(calls)!r}, "a").write("preflight " + " ".join(sys.argv[1:]) + "\\n")
print("PILOT PREFLIGHT PASS")
sys.exit({preflight_rc})
""")
    state = runs / "v2-chain"
    state.mkdir(parents=True)
    if audit:
        (state / "pilot-data-audit.CLEAN").write_text("CLEAN\n")
    if go:
        (state / "SAMPLE-GO").write_text("go\n")
    env = {**os.environ, "RUNS_ROOT": str(runs), "LADDER_SH": str(ladder), "MAIN_RUNS_SH": str(main),
           "CHOICE_PY": str(choice), "PY": "python3", "PYTHONPATH": str(tmp_path / "stub"),
           "PREFLIGHT_PY": str(pre), "NO_SCOPE": "1",
           "LADDER_TMUX": "no-such-session-v2chain2-test", "LADDER_PGREP": "no-such-process-v2chain2-test",
           "POLL_S": "1", "MAX_WAIT_H": "0"}
    return runs, state, calls, env


def gate(state, runs, k, passed, size="100m", n=500):
    (state / f"pilot-gate-{k}x.json").write_text(json.dumps(
        {"run": str(runs / POOL.format(size=size, k=k)), "n": n, "passed": passed,
         "share_coherent_not_copy": 0.6 if passed else 0.3, "copy_rate": 0.01}))


def run(env):
    return subprocess.run(["bash", str(CHAIN)], capture_output=True, text=True, env=env)


def test_pilot_then_ablation_no_remedy(tmp_path):
    runs, state, calls, env = setup(tmp_path)
    gate(state, runs, 1, True)
    r = run(env)
    assert r.returncode == 0, r.stderr
    lines = calls.read_text().splitlines()
    assert [l.split()[0] for l in lines] == ["choice", "preflight", "main", "sample", "main", "main"]
    assert "--config" in lines[1] and "v2-100m.json --budget-mult 1 --run" in lines[1] and "v2pilot1x-s9" in lines[1]
    assert lines[2].startswith("main 100m v2 main1909:9 TAG=v2pilot1x BUDGET_MULT=1 VARIANT=fulltext NEED=11 CONFIG=v2-100m.json")
    s = lines[3]
    for want in ("--arm A", "--n-total 500", "--temperature 1.0", "--max-total-tokens 2048", "--seed 9100000",
                 "--unseen", "--batch 128", f"--run {runs}/{POOL.format(size='100m', k=1)}",
                 f"--checkpoint {runs}/main-v2-main1909-100m-v2pilot1x-s9/ckpt/best.pt"):
        assert want in s, (want, s)
    assert lines[4].startswith("main 100m v1.4.2 main1909:0 main1909:1 main1909:2 main1909:3 main1909:4 TAG=v2r1x")
    assert lines[5].startswith("main 30m v1.4.2 main1909:3 main1909:4 TAG= ")
    assert (state / "final-recipe.txt").read_text().startswith("FINAL RECIPE: 100m at 1x (pilot gate passed")
    assert "CHAIN DONE" in r.stdout and "PILOT POOL READY" in r.stdout and " UTC v2-chain2: " in r.stdout
    assert (state / "ablation.done").exists()  # v2_guard.sh's exit marker, in the same state dir as v2_chain.sh
    meta = json.loads((runs / POOL.format(size="100m", k=1) / "pilot_meta.json").read_text())
    assert meta == json.loads((state / "pilot-1x-meta.json").read_text())
    assert meta["sampling_seeds"]["base"] == 9100000 and meta["train_seed"] == 9 and meta["n"] == 500
    assert meta["recipe"] == "100m at 1x" and meta["unseen"] is True and meta["arm"] == "A"
    assert "pilot sampling seeds: 9100000 + i, i = 0..499" in r.stdout
    r = run(env)  # resume: every stage marked, nothing reruns
    assert r.returncode == 0 and len(calls.read_text().splitlines()) == 6


def test_remedy_doubles_budget_once_and_ablation_runs_both(tmp_path):
    runs, state, calls, env = setup(tmp_path)
    gate(state, runs, 1, False)
    gate(state, runs, 2, False)  # the second result does not matter: the main runs use 2x
    r = run(env)
    assert r.returncode == 0, r.stderr
    lines = calls.read_text().splitlines()
    assert [l.split()[0] for l in lines] == ["choice", "preflight", "main", "sample", "preflight", "main", "sample",
                                             "main", "main", "main"]
    assert "TAG=v2pilot2x BUDGET_MULT=2" in lines[5] and "v2pilot-pool-v2-main1909-100m-2x-s9" in lines[6]
    assert "TAG=v2r2x BUDGET_MULT=2" in lines[7] and "TAG=v2r1x BUDGET_MULT=1" in lines[8]
    assert lines[9].startswith("main 30m v1.4.2 ")
    final = (state / "final-recipe.txt").read_text()
    assert final.startswith("FINAL RECIPE: 100m at 2x (pilot gate failed at 1x; remedy 2x, re-measured passed=false")
    assert "the one remedy, budget 2x" in r.stdout


def test_pilot_follows_the_500m_choice(tmp_path):
    runs, state, calls, env = setup(tmp_path, needs="yes")
    gate(state, runs, 2, True, size="250m")
    r = run(env)
    assert r.returncode == 0, r.stderr
    lines = calls.read_text().splitlines()
    assert lines[1].startswith("ladder 500m") and lines[2] == "choice 12"
    assert lines[4].startswith("main 250m v2 main1909:9 TAG=v2pilot2x BUDGET_MULT=2") and "NEED=19" in lines[4]
    assert "--batch 64" in lines[5]


def test_no_audit_marker_stops_before_any_pilot_work(tmp_path):
    runs, state, calls, env = setup(tmp_path, audit=False)
    r = run(env)
    assert r.returncode != 0 and "CHAIN STOPPED at stage pilot" in r.stderr and "pilot-data-audit.CLEAN" in r.stderr
    assert [l.split()[0] for l in calls.read_text().splitlines()] == ["choice"]


def test_failed_preflight_stops(tmp_path):
    runs, state, calls, env = setup(tmp_path, preflight_rc=1)
    r = run(env)
    assert r.returncode != 0 and "pilot preflight failed" in r.stderr
    assert not any(l.startswith("main") for l in calls.read_text().splitlines())


def test_waits_for_sampling_go_and_gate_then_resumes(tmp_path):
    runs, state, calls, env = setup(tmp_path, go=False)
    r = run(env)  # MAX_WAIT_H=0: the wait gives up at once instead of blocking the test
    assert r.returncode != 0 and "at stage pilot-1x-sample" in r.stderr and "sampling go" in r.stderr
    assert (state / "pilot-1x-train.done").exists() and not (state / "pilot-1x-sample.done").exists()
    (state / "SAMPLE-GO").write_text("go\n")
    r = run(env)
    assert r.returncode != 0 and "at stage pilot-1x-gate" in r.stderr
    assert (state / "pilot-1x-sample.done").exists()
    gate(state, runs, 1, True)
    r = run(env)
    assert r.returncode == 0, r.stderr
    kinds = [l.split()[0] for l in calls.read_text().splitlines()]
    assert kinds.count("preflight") == 1 and kinds.count("sample") == 1  # neither training nor sampling reran


def test_bad_gate_file_and_short_pool_stop(tmp_path):
    runs, state, calls, env = setup(tmp_path)
    gate(state, runs, 1, True, n=499)
    r = run(env)
    assert r.returncode != 0 and "unreadable gate result" in r.stderr
    runs2, state2, calls2, env2 = setup(tmp_path / "b", pool_rows=499)
    r = run(env2)
    assert r.returncode != 0 and "pilot pool check failed" in r.stderr
    assert not (state2 / "pilot-1x-sample.done").exists()


def test_dry_run(tmp_path):
    runs, state, calls, env = setup(tmp_path)
    data = tmp_path / "data"
    for d in ("v1.4.2-main1909", D, "v2-main1909-fulltext"):
        (data / d).mkdir(parents=True, exist_ok=True)
        (data / d / "meta.json").write_text("{}")
    env = {**env, "MAIN_RUNS_SH": str(SCRIPTS / "main_runs.sh"), "DATA_ROOT": str(data), "DRY_RUN": "1",
           "DRY_RECIPE": "100m 1"}
    r = subprocess.run(["bash", str(CHAIN)], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "pilot: pending" in out and not calls.exists()
    dry = [l.strip() for l in out.splitlines() if "DRY_RUN mtmodel.train" in l]
    assert len(dry) == 8
    assert "main-v2-main1909-100m-v2pilot1x-s9 " in dry[0] and "/v2-main1909-fulltext " in dry[0] and "--seed 9" in dry[0]
    assert "main-v1.4.2-main1909-100m-v2r1x-s0 " in dry[1] and "main-v1.4.2-main1909-30m-s4 " in dry[7]
    assert "--unseen" in out and "SAMPLE-GO" in out
