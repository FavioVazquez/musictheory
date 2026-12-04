"""v3 M17 (docs/v3/PREREGISTRATION.md 6.2): grid runs keep their 10%/30% checkpoints; the D4 script samples the pick's
ckpt10/ckpt30 as A0 is sampled (header prompts from the note-weighted header distribution, seeded per sample;
1,000 each; seeds train seed x 1e6 + 4e6; cap = context). CPU and dry runs only."""

import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from mtmodel.corpus import LeakageError
from mtmodel.v3prompts import header_distribution, prompts

MODEL = Path(__file__).resolve().parents[1]
SCRIPT = MODEL / "scripts" / "v3_ckpt_pools.sh"
H = ["%v3h voices=1 bars=b1 metre=4/4", "%v3h voices=4 bars=b5 metre=3/4", "%v3h voices=2 bars=b2 metre=none"]


@pytest.mark.parametrize("name", ["2k", "8k", "16k"])
def test_grid_runs_keep_their_10_and_30_percent_checkpoints(name):
    assert json.loads((MODEL / "configs" / f"v3-30m-{name}.json").read_text())["keep_fracs"] == "0.1,0.3"


def _train(path: Path, rows=((0, 100), (1, 300), (0, 100), (2, 0))) -> Path:
    recs = [{"id": f"w{i}", "abc": f"X:1\n{H[h]}\nM:4/4\nK:C\nCDEF|", "year": 1700, "notes": n,
             "experiments": ["c1750"]} for i, (h, n) in enumerate(rows)]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in recs))
    return path


def test_header_prompts_follow_the_note_weights_and_are_seeded_per_sample(tmp_path):
    f = _train(tmp_path / "data/build/v9/c1750/train.jsonl", ((0, 100), (1, 300), (0, 100), (2, 500)))
    heads, p = header_distribution(f, "c1750")
    assert heads == H and list(p) == pytest.approx([0.2, 0.3, 0.5])
    rows = prompts(20_000, 1_341_000_000, heads, p)
    got = Counter(r["text"].split("\n")[1] for r in rows)
    assert [got[h] / 20_000 for h in H] == pytest.approx([0.2, 0.3, 0.5], abs=0.015)
    assert rows[:50] == prompts(50, 1_341_000_000, heads, p)                    # deterministic
    assert [r["text"] for r in prompts(5, 1_341_000_000 + 1, heads, p)] == [r["text"] for r in rows[1:6]]  # per sample
    assert all(r["text"].startswith("X:1\n%v3h ") and r["text"].count("\n") == 2 for r in rows[:100])
    assert {r["text"] for r in prompts(3, 7)} == {"X:1\n"} and len({r["prompt_id"] for r in rows}) == 20_000


def test_header_prompts_refuse_works_without_a_header_or_notes(tmp_path):
    f = _train(tmp_path / "data/build/v9/c1750/train.jsonl")       # last work has notes 0
    with pytest.raises(ValueError, match="no notes count"):
        header_distribution(f, "c1750")
    g = tmp_path / "data/build/v9/c1750/val.jsonl"
    g.write_text(json.dumps({"id": "a", "abc": "X:1\nK:C\nCDEF|", "year": 1700, "notes": 4, "experiments": ["c1750"]}) + "\n")
    with pytest.raises(ValueError, match="no %v3h line"):
        header_distribution(g, "c1750")
    with pytest.raises(LeakageError):
        header_distribution(_train(tmp_path / "loose" / "train.jsonl"), "c1750")   # STRICT_SOURCE: not a build


def _pick(tmp_path: Path, ctx: int, stripped: bool, train: Path) -> Path:
    import hashlib
    data = tmp_path / f"data-{ctx}-{stripped}"
    data.mkdir()
    (data / "meta.json").write_text(json.dumps({"v3h": {"stripped": {"train": 3, "val": 1}} if stripped else None,
                                                "inputs": {"train": [{"path": str(train), "sha256": hashlib.sha256(
                                                    train.read_bytes()).hexdigest()}], "val": []}}))
    run = tmp_path / f"pick-{ctx}-{stripped}"
    (run / "ckpt").mkdir(parents=True)
    import torch
    cfg = {"block_size": ctx, "seed": 1337, "data": str(data)}
    for f, step in (("frac_0.10.pt", 10), ("frac_0.30.pt", 30), ("best.pt", 100)):
        torch.save({"config": cfg, "data_meta_sha256": "d" * 64, "step": step, "tag": f"{f} {ctx} {stripped}"}, run / "ckpt" / f)
    (run / "config.json").write_text(json.dumps({"config": cfg, "max_steps": 100}))
    return run


def _code(tmp_path: Path) -> tuple[Path, str]:
    """A scratch code checkout: model/ entries link to this one (results/ real), main holds an A7 amendment commit."""
    repo = tmp_path / "code"
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    if not repo.exists():
        (repo / "model" / "results").mkdir(parents=True)
        for child in MODEL.iterdir():
            if child.name != "results":
                (repo / "model" / child.name).symlink_to(child)
        (repo / "docs" / "v3").mkdir(parents=True)
        (repo / "docs" / "v3" / "amendments.json").write_text(json.dumps([{"path": "stage0_5.a7.pick"}]))
        subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
        subprocess.run([*g, "add", "docs"], check=True)
        subprocess.run([*g, "commit", "-q", "-m", "A7"], check=True)
    a7 = subprocess.run(["git", "-C", str(repo), "log", "--format=%H", "--reverse"], capture_output=True, text=True).stdout.split()[0]
    return repo, a7


def _committed_pick(tmp_path: Path, run_dir: Path, commit: bool = True, rel: str = "model/results/v3-stage05-pick-a7.json",
                    a7: bool = True, a7_commit: str | None = None) -> Path:
    import hashlib
    repo, a7c = _code(tmp_path)
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    f = repo / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    ck = hashlib.sha256((run_dir / "ckpt" / "best.pt").read_bytes()).hexdigest()
    f.write_text(json.dumps({"pick": "x", "pick_run_dir": f"runs/{run_dir.name}", "pick_checkpoint_sha256": ck,
                             **({"grid": {"a7": True}, "a7": {"a7_commit": a7_commit or a7c}} if a7 else {"grid": {}})}))
    if commit:
        subprocess.run([*g, "add", rel], check=True)
        subprocess.run([*g, "commit", "-q", "--allow-empty", "-m", "pick"], check=True)
    return f


def _script(pj: Path) -> str:
    """The pool script inside the pick's (scratch) code checkout: its 'on main' checks ask that repository."""
    return str(pj.parents[2] / "model" / "scripts" / "v3_ckpt_pools.sh")


def _env(tmp_path):
    return {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", ""), "PY": sys.executable, "DRY_RUN": "1",
            "ROOM_DIR": str(tmp_path / "no-room")}


@pytest.mark.parametrize("ctx,stripped", [(8192, False), (2048, True)])
def test_dry_run_plans_seeds_cap_prompts_and_unseen_refill_pools(tmp_path, ctx, stripped):
    train = _train(tmp_path / "data/build/v9/c1750/train.jsonl")
    pick = _pick(tmp_path, ctx, stripped, train)
    pj = _committed_pick(tmp_path, pick)
    r = subprocess.run(["bash", _script(pj), str(pj), str(pick), str(train), str(tmp_path / "out")],
                       capture_output=True, text=True, env=_env(tmp_path), timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    plans = [ln for ln in r.stdout.splitlines() if ln.startswith("plan ")]
    assert len(plans) == (4 if stripped else 6) and f"ctx {ctx} train seed 1337 headers {0 if stripped else 1}" in r.stdout
    for kind, frac in (("ckpt10", "0.10"), ("ckpt30", "0.30")):
        mine = [ln for ln in plans if ln.startswith(f"plan {kind}:")]
        pr, sm = mine[0], mine[-1]
        assert (len(mine) == 3 and "--check" in mine[1]) or (stripped and len(mine) == 2)
        assert "--seed-base 1341000000" in pr and ("--no-header" in pr) == stripped and "--n 1000" in pr
        assert f"frac_{frac}.pt" in sm and f"v3-{kind}-s1337" in sm and "--seed 1341000000" in sm
        for flag in ("--n-total 1000", f"--max-total-tokens {ctx}", "--temperature 1.0", "--top-k 0", "--top-p 1.0",
                     "--min-p 0.0", "--refill", "--unseen"):
            assert flag in sm, flag
    assert not (tmp_path / "out").exists()


def test_check_re_derives_drawn_headers_and_refuses_chosen_ones(tmp_path):
    from mtmodel.v3prompts import check_prompts
    f = _train(tmp_path / "data/build/v9/c1750/train.jsonl", ((0, 100), (1, 300), (0, 100), (2, 500)))
    heads, p = header_distribution(f, "c1750")
    rows = prompts(200, 1_341_000_000, heads, p)
    assert check_prompts(rows, f, "c1750") == 200
    chosen = [dict(r) for r in rows]
    other = next(h for h in H if h != chosen[5]["text"].split("\n")[1])
    chosen[5]["text"] = f"X:1\n{other}\n"                     # a hand-picked header with a valid draw stamp
    with pytest.raises(ValueError, match="not the draw for seed"):
        check_prompts(chosen, f, "c1750")
    no_stamp = [{k: v for k, v in r.items() if k != "v3h_draw"} for r in rows[:3]]
    with pytest.raises(ValueError, match="not drawn from"):
        check_prompts(no_stamp, f, "c1750")
    g = _train(tmp_path / "data/build/v9/c1750/val.jsonl", ((0, 100), (1, 100)))   # another distribution
    with pytest.raises(ValueError, match="not drawn from"):
        check_prompts(rows, g, "c1750")


def test_pool_script_refuses_a_train_file_that_is_not_the_picks_split(tmp_path):
    """Audit finding 3: TRAIN must be the pick's own training split (its sha256 a train input of the pick's data)."""
    train = _train(tmp_path / "data/build/v9/c1750/train.jsonl")
    pick = _pick(tmp_path, 8192, False, train)
    other = _train(tmp_path / "data/build/v9/c1750/val.jsonl", ((1, 100), (2, 100)))
    env = {**_env(tmp_path), "SEED_OFFSET": "123"}
    pj = _committed_pick(tmp_path, pick)
    r = subprocess.run(["bash", _script(pj), str(pj), str(pick), str(other), str(tmp_path / "out")], capture_output=True,
                       text=True, env=env, timeout=60)
    assert r.returncode == 2 and "not the pick's training split" in r.stdout
    r = subprocess.run(["bash", _script(pj), str(pj), str(pick), str(train), str(tmp_path / "out")], capture_output=True,
                       text=True, env=env, timeout=60)
    assert r.returncode == 0 and "--seed 1341000000" in r.stdout      # SEED_OFFSET from the environment is ignored


def test_pool_script_needs_the_committed_pick_of_this_run(tmp_path):
    """Audit of db46266 MED 2: no ckpt sampling before the pick commit (3.2 step 5), and only for the picked run."""
    train = _train(tmp_path / "data/build/v9/c1750/train.jsonl")
    pick = _pick(tmp_path, 8192, False, train)
    run = lambda pj, p=pick: subprocess.run(["bash", _script(pj), str(pj), str(p), str(train), str(tmp_path / "out")],  # noqa: E731
                                            capture_output=True, text=True, env=_env(tmp_path), timeout=60)
    loose = _committed_pick(tmp_path, pick, commit=False)
    r = run(loose)
    assert r.returncode == 2 and "is not committed" in r.stdout
    pj = _committed_pick(tmp_path, pick)
    pj.write_text(pj.read_text() + " ")
    r = run(pj)
    assert r.returncode == 2 and "differs from HEAD" in r.stdout
    pj = _committed_pick(tmp_path, pick)
    other = _pick(tmp_path, 2048, True, train)
    r = run(pj, other)
    assert r.returncode == 2 and "picks runs/pick-8192-False, not pick-2048-True" in r.stdout
    orig = (pick / "ckpt" / "best.pt").read_bytes()
    (pick / "ckpt" / "best.pt").write_text("retrained")
    r = run(pj)
    assert r.returncode == 2 and "is not the checkpoint" in r.stdout
    (pick / "ckpt" / "best.pt").write_bytes(orig)
    r = run(pj)
    assert r.returncode == 0 and "v3-stage05-pick-a7.json sha256" in r.stdout
    import re
    assert re.search(r"v3-stage05-pick-a7.json sha256 [0-9a-f]{12}, commit [0-9a-f]{12}\)", r.stdout), r.stdout   # commit found


def test_pool_script_takes_the_pick_only_from_a7s_pick_file(tmp_path):   # director 2026-12-03
    train = tmp_path / "train.jsonl"
    train.write_text("")
    pick = _pick(tmp_path, 2048, True, train)
    for rel, a7, msg in (("model/results/v3-stage05-pick.json", True, "is not model/results/v3-stage05-pick-a7.json"),
                         ("model/results/v3-stage05-pick-redesign.json", True, "is not model/results/v3-stage05-pick-a7.json"),
                         ("model/results/v3-stage05-pick-a7.json", False, "is not an A7 pick file")):
        pj = _committed_pick(tmp_path, pick, rel=rel, a7=a7)
        r = subprocess.run(["bash", _script(pj), str(pj), str(pick), str(train), str(tmp_path / "out")],
                           capture_output=True, text=True, env=_env(tmp_path), timeout=60)
        assert r.returncode == 2 and msg in r.stdout + r.stderr, (rel, r.stdout + r.stderr)


def test_on_main_checks_ask_the_project_repository_not_the_picks_own(tmp_path):   # audit C1
    train = tmp_path / "train.jsonl"
    train.write_text("")
    pick = _pick(tmp_path, 2048, True, train)
    pj = _committed_pick(tmp_path, pick)
    other = tmp_path / "scratch"                                   # a pick committed in some other repo
    (other / "model" / "results").mkdir(parents=True)
    (other / "model" / "results" / pj.name).write_text(pj.read_text())
    g = ["git", "-C", str(other), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", "-b", "main", str(other)], check=True)
    subprocess.run([*g, "add", "model"], check=True)
    subprocess.run([*g, "commit", "-q", "-m", "x"], check=True)
    r = subprocess.run(["bash", _script(pj), str(other / "model" / "results" / pj.name), str(pick), str(train),
                        str(tmp_path / "out")], capture_output=True, text=True, env=_env(tmp_path), timeout=60)
    assert r.returncode == 2 and "is not inside the project repository" in r.stdout


def test_a7_commit_must_be_a7s_commit_on_main(tmp_path):   # audit C2
    train = tmp_path / "train.jsonl"
    train.write_text("")
    pick = _pick(tmp_path, 2048, True, train)
    pj = _committed_pick(tmp_path, pick, a7_commit="f" * 40)
    r = subprocess.run(["bash", _script(pj), str(pj), str(pick), str(train), str(tmp_path / "out")],
                       capture_output=True, text=True, env=_env(tmp_path), timeout=60)
    assert r.returncode == 2 and "a7_commit is not A7's commit on main" in r.stdout


def test_frac_checkpoints_must_be_the_picks_own(tmp_path):   # audit C3
    import torch
    train = tmp_path / "train.jsonl"
    train.write_text("")
    pick = _pick(tmp_path, 2048, True, train)
    pj = _committed_pick(tmp_path, pick)
    run = lambda: subprocess.run(["bash", _script(pj), str(pj), str(pick), str(train), str(tmp_path / "out")],  # noqa: E731
                                 capture_output=True, text=True, env=_env(tmp_path), timeout=60)
    assert run().returncode == 0, run().stdout
    ck = pick / "ckpt" / "frac_0.30.pt"
    good = ck.read_bytes()
    d = torch.load(ck, weights_only=True)
    for bad in ({"step": 50}, {"data_meta_sha256": "e" * 64}, {"config": {**d["config"], "seed": 7}}):
        torch.save({**d, **bad}, ck)
        r = run()
        assert r.returncode == 2 and "not its own 10% / 30% checkpoints" in r.stdout, bad
    ck.write_bytes(good)
