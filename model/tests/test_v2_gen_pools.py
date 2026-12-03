import collections
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parents[1] / "scripts"
SCRIPT = SCRIPTS / "v2_gen_pools.sh"
CHECK = SCRIPTS / "v2_gen_check.py"
sys.path.insert(0, str(SCRIPTS))
import v2_gen_check  # noqa: E402


def dry(tmp_path, *items):
    env = {**os.environ, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path)}
    return subprocess.run(["bash", str(SCRIPT), "generate", *items], capture_output=True, text=True, env=env,
                          check=True).stdout.splitlines()


def test_generate_counts_match_prereg(tmp_path):
    lines = [l for l in dry(tmp_path) if "mtmodel.sample" in l]
    per = collections.Counter()
    arm_of_seed = {}
    for l in lines:
        assert "--unseen" not in l and "--max-total-tokens 2048" in l  # main-run pools are not unseen pools
        run = Path(re.search(r"--run (\S+)", l).group(1)).name
        if run.startswith("pools-v2-control-"):
            assert re.fullmatch(r"pools-v2-control-100m-s\d-armA", run) and "--arm A_scores_only" in l
            assert "/main-v2-main1909-scores-100m-v2r1x-s" in l
            exp_arm = "control-A_scores_only"
        else:
            assert run.startswith("gen-v2-") and "scores" not in l
            exp_arm = re.sub(r"^gen-v2-|-s\d$", "", run)
        per[exp_arm] += int(re.search(r"--n-total (\d+)", l).group(1))
        seed = int(re.search(r"--seed (\d+)", l).group(1))
        arm = exp_arm.split("-", 1)[1]
        assert arm_of_seed.setdefault(seed, arm) == arm, (seed, arm)
        if arm in ("A", "B", "B0", "ckpt10", "ckpt30", "A_scores_only"):
            assert "--temperature 1.0" in l and "--min-p" not in l and "--top" not in l
    for exp in ("main1909", "calib1890"):  # prereg 4.2/5/9: 2,000 per arm per seed, 10,000 pools, 5 seeds
        for arm in ("A", "B", "B0", "ckpt10", "ckpt30"):
            assert per[f"{exp}-{arm}"] == 10000, (exp, arm)
        for arm in ("C", "ckpt10C", "ckpt30C"):
            assert per[f"{exp}-{arm}"] == 50000, (exp, arm)
    assert per["control-A_scores_only"] == 10000 and sum(per.values()) == 410000
    c = [l for l in lines if "gen-v2-main1909-C-s0" in l]
    assert sorted(re.search(r"--temperature (\S+)", l).group(1) for l in c) == ["0.8", "1.0", "1.2", "1.5"]
    assert all("--min-p 0.05" in l and "--n-total 2500" in l for l in c)
    b = [l for l in lines if "calib1890-B-s1" in l][0]
    assert "/v2-gen/prompts/B_calib1890.jsonl" in b and "/main-v2-calib1890-100m-v2r1x-s1/ckpt/best.pt" in b
    assert all("frac_0.10.pt" in l for l in lines if "-ckpt10" in l)
    assert all("frac_0.30.pt" in l for l in lines if "-ckpt30" in l)


def test_order_is_seed_interleaved(tmp_path):
    runs = [re.search(r"--run \S+/(\S+)", l).group(1) for l in dry(tmp_path) if "mtmodel.sample" in l]
    firsts = []
    for r in runs:
        key = "control" if r.startswith("pools-") else r.split("-")[2]
        seed = re.search(r"-s(\d)", r).group(1)
        if not firsts or firsts[-1] != (key, seed):
            firsts.append((key, seed))
    assert firsts == [(e, str(s)) for s in range(5) for e in ("main1909", "calib1890", "control")]


def test_sampling_seed_ranges_are_disjoint(tmp_path):
    spans = []
    for l in (l for l in dry(tmp_path) if "mtmodel.sample" in l):
        seed = int(re.search(r"--seed (\d+)", l).group(1)); n = int(re.search(r"--n-total (\d+)", l).group(1))
        ts = int(re.search(r"-v2r1x-s(\d)/ckpt/", l).group(1))
        off = 10_000_000 if "calib1890" in l else 0
        assert off + ts * 1_000_000 <= seed < off + (ts + 1) * 1_000_000, l
        spans.append((seed, seed + n, l))
    spans.append((900000, 911024, "bench/preview"))
    spans.append((9_100_000, 9_100_500, "v2 pilot pool"))
    spans.sort()
    for (a0, a1, la), (b0, b1, lb) in zip(spans, spans[1:]):
        assert a1 <= b0, (la, lb)


def test_score_plan_matches_phase_one(tmp_path):
    out = subprocess.run(["bash", str(SCRIPT), "score"], capture_output=True, text=True, check=True,
                         env={**os.environ, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path), "NULL_ROOT": "nulls",
                              "BUILD": "build"}).stdout.splitlines()
    cmds = [l for l in out if "mtmodel.score" in l]
    assert len(cmds) == 10 * (8 + 2 + 7) + 5 * 2  # per main/calib seed: 8 pools, val, test, 7 null pools; control 2
    assert all(f"main-v2-{'main1909-scores' if 'control-nll' in l else re.search(r'nll/(\w+)-s', l)[1]}-100m-v2r1x-s"
               in l for l in cmds)
    assert sum("--strip-prompt" in l for l in cmds) == 20 and sum("/null-v2-" in l for l in cmds) == 70
    assert out[-1].endswith("V2 SCORE DONE: " + " ".join(f"{e}:{s}" for s in range(5) for e in ("main1909", "calib1890", "control")))


EVAL_PY = Path(os.environ.get("MT_EVAL_PY") or "/nonexistent/MT_EVAL_PY-unset")  # eval's venv python (mteval.freezing)


def score_env(tmp_path, frozen=(), tamper=False, val_ok=True):
    """runs/ with one seed's checkpoints and a null pool; a fake main with chosen eval/frozen manifests; a fake build."""
    import pytest
    if not EVAL_PY.exists():
        pytest.skip("set MT_EVAL_PY to the eval venv python (eval/.venv/bin/python, has mteval.freezing) to run this test")
    runs, nulls, build = tmp_path / "runs", tmp_path / "evalruns", tmp_path / "build"
    for m in ("main1909", "main1909-scores"):
        ck = runs / f"main-v2-{m}-100m-v2r1x-s0" / "ckpt"
        ck.mkdir(parents=True)
        (ck / "best.pt").write_text("")
    for kind in ("ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random", "heldout_pool"):
        sd = nulls / f"null-v2-main1909-{kind}-s0" / "samples"
        sd.mkdir(parents=True)
        (sd / "index.jsonl").write_text("".join(json.dumps({"sample_id": f"{kind}_{i}", "arm": kind, "train_seed": 0}) + "\n" for i in range(3)))
        for i in range(3):
            (sd / f"{kind}_{i}.abc").write_text(f"X:1\nK:C\nC{i}|\n")
    build.mkdir()
    (build / "val.jsonl").write_text('{"id": "v1", "abc": "X:1"}\n')
    repo = fake_main(tmp_path / "m")
    fz = repo / "eval" / "frozen"
    fz.mkdir(parents=True)
    for kind in frozen:
        d = nulls / f"null-v2-main1909-{kind}-s0"
        subprocess.run([str(EVAL_PY), "-I", "-c", "import sys; from mteval.freezing import freeze; freeze(sys.argv[1], sys.argv[2])",
                        str(d), str(fz)], check=True, capture_output=True)
    if tamper:
        (nulls / f"null-v2-main1909-{frozen[0]}-s0" / "samples" / f"{frozen[0]}_0.abc").write_text("X:1\nK:C\nD|\n")
    val_sha = hashlib.sha256((build / "val.jsonl").read_bytes()).hexdigest() if val_ok else "0" * 64
    (repo / "data/build/v2").mkdir(parents=True)
    (repo / "data/build/v2/manifest.json").write_text(json.dumps({"files": {"val.jsonl": {"sha256": val_sha}}}))
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(g + ["add", "."], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "frozen"], check=True)
    fake = tmp_path / "fakepkg" / "mtmodel"
    fake.mkdir(parents=True)
    (fake / "__init__.py").write_text("")
    (fake / "gpu.py").write_text("print(0)\n")  # GPU budget 0: a command that passes every gate stops at the GPU wait
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": sys.executable, "GIT_MAIN": str(repo), "NULL_ROOT": str(nulls),
           "EVAL_PY": str(EVAL_PY), "BUILD": str(build), "WAIT_MIN": "0", "PYTHONPATH": str(tmp_path / "fakepkg")}
    env.pop("DRY_RUN", None)
    return runs, env


def test_score_skips_pools_not_frozen_on_main(tmp_path):
    runs, env = score_env(tmp_path)
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True,
                       env={**env, "NULL_ONLY": "1"})
    assert r.returncode == 4 and r.stderr.count("NOT FROZEN on main") == 7 and "mtmodel.score" not in r.stdout
    assert not (runs / "V2_GPU_CHAIN").exists()


def test_score_runs_only_after_the_frozen_check(tmp_path):
    runs, env = score_env(tmp_path, frozen=("ngram3",))
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True,
                       env={**env, "NULL_ONLY": "1"})
    # ngram3 matches its manifest, so the chain goes on to the GPU wait (budget 0 -> exit 3) for that very command
    assert "frozen OK null-v2-main1909-ngram3-s0: 3 samples" in r.stdout
    assert r.returncode == 3 and "GPU budget below 16 GiB" in r.stderr and not (runs / "V2_GPU_CHAIN").exists()


def test_score_stops_when_a_frozen_pool_changed(tmp_path):
    runs, env = score_env(tmp_path, frozen=("ngram3",), tamper=True)
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True,
                       env={**env, "NULL_ONLY": "1"})
    assert r.returncode == 1 and "frozen MISMATCH null-v2-main1909-ngram3-s0: samples differs" in r.stderr
    assert "GPU budget" not in r.stderr and "X:1" not in r.stdout + r.stderr  # no sample text in the log


def test_score_refuses_a_split_that_differs(tmp_path):
    runs, env = score_env(tmp_path, val_ok=False)
    nll = runs / "pools-v2-control-nll"
    nll.mkdir(parents=True)
    (nll / "control-s0-armA.jsonl").write_text("{}\n")  # already scored: kept, so the val split is next
    r = subprocess.run(["bash", str(SCRIPT), "score", "control:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "does not match its manifest sha256" in r.stderr and "mtmodel.score" not in r.stdout


def fake_set(tmp_path, exp="main1909", s=0, break_one=False):
    """Index files exactly as the plan says (no sample files: the check never opens them)."""
    model = {"main1909": "main1909", "calib1890": "calib1890", "control": "main1909-scores"}[exp]
    ck = tmp_path / f"main-v2-{model}-100m-v2r1x-s{s}" / "ckpt"
    ck.mkdir(parents=True)
    shas = {}
    for name in ("best", "frac_0.10", "frac_0.30"):
        (ck / f"{name}.pt").write_bytes(name.encode())
        shas[name] = hashlib.sha256(name.encode()).hexdigest()
    prompts = tmp_path / "v2-gen" / "prompts"
    prompts.mkdir(parents=True)
    for arm in ("B", "B0"):
        (prompts / f"{arm}_{exp}.jsonl").write_text("\n".join(json.dumps({"prompt_id": f"{arm}-p{i}"}) for i in range(3)) + "\n")
    for d in v2_gen_check.plan(exp, s):
        idx = tmp_path / d["dir"].format(size="100m") / "samples" / "index.jsonl"
        idx.parent.mkdir(parents=True)
        rows = []
        for t, mp, base, n in d["parts"]:
            for i in range(n):
                pid = f"{d['prompts'].split('_')[0]}-p{i % 3}" if d["prompts"] else None
                rows.append({"sample_id": f"{d['arm']}-t{t}-s{base + i}", "arm": d["arm"], "temperature": t,
                             "seed": base + i, "train_seed": s, "min_p": mp, "top_k": 0, "top_p": 1.0,
                             "max_total_tokens": 2048, "checkpoint_sha256": shas[d["ck"]], "prompt_id": pid,
                             "checkpoint_best_val": 1.234, "n_new_tokens": 99})
        if break_one and d["arm"] == "C":
            rows = rows[:-1]
        idx.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_check_ready_and_prints_no_outputs(tmp_path):
    fake_set(tmp_path)
    r = subprocess.run([sys.executable, "-I", str(CHECK), "--runs", str(tmp_path), "--state", str(tmp_path / "v2-gen"),
                        "--exp", "main1909", "--seed", "0"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "READY (8 dirs, 40,000 rows)" in r.stdout and "1.234" not in r.stdout and "99" not in r.stdout
    ready = json.loads((tmp_path / "v2-gen" / "main1909-s0.ready").read_text())
    assert len(ready["dirs"]) == 8 and all(d["dir"].startswith("runs/gen-v2-main1909-") for d in ready["dirs"])
    assert "1.234" not in json.dumps(ready)


def test_check_not_ready_on_a_short_pool(tmp_path):
    fake_set(tmp_path, "calib1890", 2, break_one=True)
    r = subprocess.run([sys.executable, "-I", str(CHECK), "--runs", str(tmp_path), "--state", str(tmp_path / "v2-gen"),
                        "--exp", "calib1890", "--seed", "2"], capture_output=True, text=True)
    assert r.returncode == 1 and "NOT READY" in r.stdout and "gen-v2-calib1890-C-s2: 9999 rows, plan 10000" in r.stdout
    assert not (tmp_path / "v2-gen" / "calib1890-s2.ready").exists()


def test_check_control_set(tmp_path):
    fake_set(tmp_path, "control", 4)
    r = subprocess.run([sys.executable, "-I", str(CHECK), "--runs", str(tmp_path), "--state", str(tmp_path / "v2-gen"),
                        "--exp", "control", "--seed", "4"], capture_output=True, text=True)
    assert r.returncode == 0 and "READY (1 dirs, 2,000 rows)" in r.stdout, r.stdout


def fake_main(tmp_path, tamper=False):
    """A git repo whose main holds docs/v2/amendments.json (A6-prompts) and the four prompt lists."""
    repo = tmp_path / "repo"
    (repo / "eval/prompts/v2").mkdir(parents=True)
    (repo / "docs/v2").mkdir(parents=True)
    value = {}
    for arm in ("B", "B0"):
        for exp in ("main1909", "calib1890"):
            name = f"{arm}_{exp}"
            body = json.dumps({"prompt_id": f"{name}-0", "abc": "X:1\n"}) + "\n"
            (repo / f"eval/prompts/v2/{name}.jsonl").write_text(body)
            sha = hashlib.sha256(body.encode()).hexdigest()
            value[name] = {"path": f"eval/prompts/v2/{name}.jsonl", "sha256": ("0" * 64) if tamper and name == "B0_calib1890" else sha}
    (repo / "docs/v2/amendments.json").write_text(json.dumps([{"id": "A1"}, {"id": "A6-prompts", "value": value}]))
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run(g + ["add", "."], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "x"], check=True)
    return repo


def test_prompt_lists_pinned_by_a6(tmp_path):
    env = {**os.environ, "RUNS_ROOT": str(tmp_path / "runs"), "PY": sys.executable}
    ok = subprocess.run(["bash", str(SCRIPT), "generate", "calib1890:0"], capture_output=True, text=True,
                        env={**env, "GIT_MAIN": str(fake_main(tmp_path / "a"))})
    assert ok.returncode == 1 and "missing" in ok.stderr and "best.pt" in ok.stderr  # prompts passed, no checkpoint
    assert (tmp_path / "runs/v2-gen/prompts/B0_calib1890.jsonl").exists()
    bad = subprocess.run(["bash", str(SCRIPT), "generate", "calib1890:0"], capture_output=True, text=True,
                         env={**env, "RUNS_ROOT": str(tmp_path / "runs2"), "GIT_MAIN": str(fake_main(tmp_path / "b", tamper=True))})
    assert bad.returncode == 1 and "does not match its A6-prompts sha256" in bad.stderr


@pytest.mark.skipif(not Path("/proc/self").is_dir(), reason="v2_gen_pools.sh tells a live chain's pid by "
                    "/proc/<pid> (Linux); without /proc a live marker is not seen")
def test_expc_marker_written_and_removed(tmp_path):
    runs = tmp_path / "runs"
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": sys.executable, "GIT_MAIN": str(fake_main(tmp_path / "m"))}
    # no checkpoints: the chain exits 1 after writing the marker; the EXIT trap removes it
    r = subprocess.run(["bash", str(SCRIPT), "generate", "main1909:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "best.pt" in r.stderr and not (runs / "V2_GPU_CHAIN").exists()
    # a live pid in the marker (this test's own) means another chain runs: refuse, and leave its file alone
    (runs / "V2_GPU_CHAIN").write_text(f"{os.getpid()}\n")
    r = subprocess.run(["bash", str(SCRIPT), "generate", "main1909:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "another v2 GPU chain" in r.stderr
    assert (runs / "V2_GPU_CHAIN").read_text() == f"{os.getpid()}\n"


def test_expc_marker_removed_on_sigterm(tmp_path):
    import signal
    import time
    runs = tmp_path / "runs"
    ck = runs / "main-v2-main1909-scores-100m-v2r1x-s0" / "ckpt"  # the control's model
    ck.mkdir(parents=True)
    for f in ("best", "frac_0.10", "frac_0.30"):
        (ck / f"{f}.pt").write_text("")
    fake = tmp_path / "fakepkg" / "mtmodel"  # /tmp is noexec, so a fake module stands in for the GPU budget probe
    fake.mkdir(parents=True)
    (fake / "__init__.py").write_text("")
    (fake / "gpu.py").write_text("print(0)\n")  # budget 0: the chain waits before its first job
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": sys.executable, "GIT_MAIN": str(fake_main(tmp_path / "m")),
           "WAIT_MIN": "5", "PYTHONPATH": str(tmp_path / "fakepkg")}
    env.pop("DRY_RUN", None)
    p = subprocess.Popen(["bash", str(SCRIPT), "generate", "control:0"], env=env, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
    for _ in range(100):
        if (runs / "V2_GPU_CHAIN").exists():
            break
        time.sleep(0.05)
    assert (runs / "V2_GPU_CHAIN").read_text().strip() == str(p.pid)
    p.send_signal(signal.SIGTERM)
    p.wait(timeout=10)
    assert not (runs / "V2_GPU_CHAIN").exists()


def test_unreadable_gpu_budget_waits(tmp_path):
    fake = tmp_path / "fakepkg" / "mtmodel"
    fake.mkdir(parents=True)
    (fake / "__init__.py").write_text("")
    (fake / "gpu.py").write_text("import sys; sys.exit(1)\n")  # prints nothing
    runs = tmp_path / "runs"
    ck = runs / "main-v2-main1909-scores-100m-v2r1x-s0" / "ckpt"
    ck.mkdir(parents=True)
    (ck / "best.pt").write_text("")
    env = {**os.environ, "RUNS_ROOT": str(runs), "PY": sys.executable, "WAIT_MIN": "0",
           "PYTHONPATH": str(tmp_path / "fakepkg")}
    env.pop("DRY_RUN", None)
    r = subprocess.run(["bash", str(SCRIPT), "generate", "control:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 3 and "GPU budget below 16 GiB" in r.stderr and "mtmodel.sample" not in r.stdout


def test_score_paths_come_from_env_or_runs_paths_env(tmp_path):
    """No machine path is committed (director 2026-11-30): score needs NULL_ROOT/BUILD from the environment or from
    runs/paths.env (data, not code; the environment wins) and says so when they are missing."""
    env = {k: v for k, v in os.environ.items() if k not in ("NULL_ROOT", "BUILD", "EVAL_PY")}
    env.update({"DRY_RUN": "1", "RUNS_ROOT": str(tmp_path)})
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 2 and "score needs NULL_ROOT" in r.stderr and "paths.env" in r.stderr
    (tmp_path / "paths.env").write_text("NULL_ROOT=/n/$(touch pwned)\nBUILD=/b\nOTHER=x\n")
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True, env=env,
                       cwd=tmp_path)
    assert r.returncode == 0 and "/n/$(touch pwned)/null-v2-main1909-ngram3-s0" in r.stdout and "/b/val.jsonl" in r.stdout
    assert not (tmp_path / "pwned").exists()  # read as data, never sourced
    r = subprocess.run(["bash", str(SCRIPT), "score", "main1909:0"], capture_output=True, text=True,
                       env={**env, "NULL_ROOT": "/envwins"})
    assert "/envwins/null-v2-main1909-ngram3-s0" in r.stdout
    assert "/ho" + "me/" not in SCRIPT.read_text()  # and test_shipped_names.py
