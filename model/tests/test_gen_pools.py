import collections
import os
import re
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "scripts" / "gen_pools.sh"


def dry(phase, tmp_path):
    env = {**os.environ, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path), "BUILD": "/build", "NULL_ROOT": "/nulls"}
    return subprocess.run(["bash", str(SCRIPT), phase, "v9", "30m"], capture_output=True, text=True, env=env,
                          check=True).stdout.splitlines()


def test_generate_counts_match_prereg_and_seeds_are_per_arm(tmp_path):
    lines = [l for l in dry("generate", tmp_path) if "mtmodel.sample" in l]
    per = collections.Counter()
    arm_of_seed = {}
    for l in lines:
        run = Path(re.search(r"--run (\S+)", l).group(1)).name
        if run.startswith("pools-v9-control-"):  # the control lives apart from every gen-* (main1909) dir
            assert re.fullmatch(r"pools-v9-control-30m-s\d-armA", run) and "--arm A_scores_only" in l
            assert "/main-v9-main1909-scores-30m-s" in l
            exp_arm = "control-A_scores_only"
        else:
            assert run.startswith("gen-v9-") and "scores" not in l
            exp_arm = re.sub(r"^gen-v9-|-s\d$", "", run)
        per[exp_arm] += int(re.search(r"--n-total (\d+)", l).group(1))
        seed = int(re.search(r"--seed (\d+)", l).group(1))
        arm = exp_arm.split("-", 1)[1]
        assert arm_of_seed.setdefault(seed, arm) == arm, (seed, arm)  # a base seed belongs to one arm
        if arm in ("A", "B", "B0", "ckpt10", "ckpt30", "A_scores_only"):
            assert "--temperature 1.0" in l and "--min-p" not in l and "--top" not in l
    for exp in ("main1909", "calib1890"):  # prereg section 3/4/8: 2,000 per arm per seed, 10,000 pools per seed
        for arm in ("A", "B", "B0", "ckpt10", "ckpt30"):
            assert per[f"{exp}-{arm}"] == 6000, (exp, arm)
        for arm in ("C", "ckpt10C", "ckpt30C"):
            assert per[f"{exp}-{arm}"] == 30000, (exp, arm)
    assert per["control-A_scores_only"] == 6000 and sum(per.values()) == 246000
    c = [l for l in lines if "-C-s0" in l and "main1909" in l]
    assert sorted(re.search(r"--temperature (\S+)", l).group(1) for l in c) == ["0.8", "1.0", "1.2", "1.5"]
    assert all("--min-p 0.05" in l and "--n-total 2500" in l for l in c)
    b = [l for l in lines if "calib1890-B-s1" in l][0]
    assert "B_calib1890.jsonl" in b and "/main-v9-calib1890-30m-s1/ckpt/best.pt" in b
    assert all("frac_0.10.pt" in l for l in lines if "-ckpt10" in l)


def test_score_uses_each_seeds_own_model_and_strips_prompts(tmp_path):
    lines = [l for l in dry("score", tmp_path) if "mtmodel.score" in l]
    for l in lines:
        if "pools-v9-control" in l:
            assert "/pools-v9-control-nll/" in l and "main1909-scores-30m-s" in l
            continue
        m = re.search(r"-s(\d)-[\w-]+\.jsonl", l)
        assert f"-30m-s{m.group(1)}/ckpt/best.pt" in l
        assert ("--strip-prompt" in l) == bool(re.search(r"-(B|B0)\.jsonl", l))
    assert any("calib1890/val.jsonl" in l for l in lines) and any("calib1890/test.jsonl" in l for l in lines)


def test_sampling_seed_ranges_are_disjoint(tmp_path):
    # base + train_seed * 1,000,000 (+ 10,000,000 for calib1890); each command uses seeds [seed, seed + n);
    # no two commands share a seed, and none touches the bench/preview seeds 900000-911023
    spans = []
    for l in (l for l in dry("generate", tmp_path) if "mtmodel.sample" in l):
        seed = int(re.search(r"--seed (\d+)", l).group(1)); n = int(re.search(r"--n-total (\d+)", l).group(1))
        ts = int(re.search(r"-30m-s(\d)/ckpt/", l).group(1))
        off = 10_000_000 if "calib1890" in l else 0
        assert off + ts * 1_000_000 <= seed < off + (ts + 1) * 1_000_000, l
        if ts == 0 and not off:
            assert "-s0" in l  # train seed 0 keeps the plan's original base seeds
        spans.append((seed, seed + n, l))
    spans.append((900000, 911024, "bench/preview"))
    spans.sort()
    for (a0, a1, la), (b0, b1, lb) in zip(spans, spans[1:]):
        assert a1 <= b0, (la, lb)


def test_score_covers_eval_null_pools(tmp_path):
    lines = [l for l in dry("score", tmp_path) if "mtmodel.score" in l]
    nulls = [l for l in lines if "-null-" in l]
    assert len(nulls) == 2 * 3 * 7  # experiments x train seeds x kinds = eval's 42 frozen null dirs
    for l in nulls:
        m = re.search(r"null-v9-(main1909|calib1890)-(\w+)-s(\d) ", l + " ")
        assert m and f"/main-v9-{m.group(1)}-30m-s{m.group(3)}/ckpt/best.pt" in l
        assert f"{m.group(1)}-s{m.group(3)}-null-{m.group(2)}.jsonl" in l and "--strip-prompt" not in l


def test_score_refuses_missing_null_pools(tmp_path):
    env = {**os.environ, "RUNS_ROOT": str(tmp_path), "NULL_ROOT": str(tmp_path / "none"), "BUILD": "/build"}
    ck = tmp_path / "main-v9-main1909-30m-s0" / "ckpt"
    ck.mkdir(parents=True)
    (ck / "best.pt").write_text("")
    for what in ("C", "ckpt10C", "ckpt30C", "A", "ckpt10", "ckpt30", "B", "B0", "val", "test"):
        f = tmp_path / "gen-v9-nll" / f"main1909-s0-{what}.jsonl"
        f.parent.mkdir(exist_ok=True)
        f.write_text("{}\n")  # existing outputs are kept, so no GPU command runs
    r = subprocess.run(["bash", str(SCRIPT), "score", "v9", "30m", "main1909:0"], capture_output=True, text=True, env=env)
    assert r.returncode == 4 and r.stderr.count("MISSING eval null pool") == 7


def test_null_only_scores_nothing_of_ours(tmp_path):
    env = {**os.environ, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path), "NULL_ONLY": "1", "BUILD": "/build", "NULL_ROOT": "/nulls"}
    out = subprocess.run(["bash", str(SCRIPT), "score", "v9", "30m"], capture_output=True, text=True, env=env,
                         check=True).stdout.splitlines()
    lines = [l for l in out if "mtmodel.score" in l]
    assert len(lines) == 42 and all("/null-v9-" in l and "-null-" in l for l in lines)
    assert not any("gen-v9-main1909-" in l.split("--input ")[1].split()[0] or "pools-v9" in l for l in lines)


def test_score_needs_build_and_null_root_from_the_environment(tmp_path):
    """No machine path is committed (director 2026-11-30): score says what to set."""
    env = {k: v for k, v in os.environ.items() if k not in ("BUILD", "NULL_ROOT")}
    r = subprocess.run(["bash", str(SCRIPT), "score", "v9", "30m"], capture_output=True, text=True,
                       env={**env, "DRY_RUN": "1", "RUNS_ROOT": str(tmp_path)})
    assert r.returncode == 2 and "score needs BUILD" in r.stderr and "/ho" + "me/" not in SCRIPT.read_text()
