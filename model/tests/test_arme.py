"""Arm E loop on synthetic data (CPU). The end-to-end test runs every stage for real except the sampler (pools are
copies of the toy corpus's scores, so the NLL floor and the canonical-ABC filter have something to pass); it needs the
eval lane's python (sklearn) and main:eval/src, and is skipped without them."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from mtmodel import arme
from mtmodel.corpus import iter_records

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"
REAL_REPO = Path(__file__).resolve().parents[2]
EVAL_PY = Path(os.environ.get("MT_EVAL_PY") or "/nonexistent/MT_EVAL_PY-unset")  # eval's venv python, from the environment


def test_pool_seeds_are_slots_disjoint_and_outside_other_ranges():
    seen = {}
    for exp in ("main1909", "calib1890"):
        for s in range(0, 50):
            for slot in range(10):
                lo = arme.slot_seed(exp, s, slot)
                rng = range(lo, lo + 10_000)
                for other, r in seen.items():
                    assert rng.stop <= r.start or r.stop <= rng.start, (exp, s, slot, other)
                seen[(exp, s, slot)] = rng
    assert min(r.start for r in seen.values()) >= 100_000_000  # phase one and v2 main runs stay below 50,000,000
    for k in range(1, 5):  # eval v2 protocol section 12: slot k = E generation k, k + 4 = E0; gen 4 = the outcome
        assert arme.pool_seed("main1909", 20, "E", k) == arme.slot_seed("main1909", 20, k)
        assert arme.pool_seed("main1909", 20, "E0", k) == arme.slot_seed("main1909", 20, k + 4)
    assert arme.pool_seed("calib1890", 20, "E0", 0) == arme.pool_seed("calib1890", 20, "E", 0) == \
        arme.slot_seed("calib1890", 20, 0)
    assert arme.slot_seed("main1909", 20, arme.BASELINE_SLOT) == 120_090_000
    with pytest.raises(ValueError):
        arme.pool_seed("main1909", 20, "E", 5)
    with pytest.raises(ValueError):
        arme.slot_seed("main1909", 20, 10)  # slots 10-14 are eval's n-gram pools


def test_arm_e_mix_keeps_the_abc_total():
    m = dict(p.split("=") for p in arme.arm_e_mix().split(","))
    assert float(m["abc"]) == pytest.approx(0.21) and float(m["sel"]) == pytest.approx(0.09)
    assert float(m["music_prose"]) == 0.2 and float(m["general"]) == 0.5


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                          capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    subprocess.run(["git", "init", "-q", "-b", "main", str(r)], check=True)
    (r / "README").write_text("x\n")
    _git(r, "add", "README")
    _git(r, "commit", "-q", "-m", "init")
    return r


def _fake_selection(root: Path, n=3, tag="Eg0") -> tuple[Path, Path, Path]:
    pool, sel = root / "pool", root / "select"
    abcs = [rec["abc"] for rec in iter_records([TOY], "main1909") if rec.get("abc")][:n]
    for d in (pool, sel):
        (d / "samples").mkdir(parents=True)
        with open(d / "samples" / "index.jsonl", "w") as f:
            for i, abc in enumerate(abcs):
                sid = f"{tag}-ts20-x-s{i}"
                f.write(json.dumps({"sample_id": sid, "train_seed": 20}) + "\n")
                (d / "samples" / f"{sid}.abc").write_text(abc)
    (sel / "selection.json").write_text("{}")
    nll = root / "nll.jsonl"
    nll.write_text("".join(json.dumps({"sample_id": f"{tag}-ts20-x-s{i}", "nll": 1.0}) + "\n" for i in range(n)))
    (root / "val.jsonl").write_text(json.dumps({"id": "v", "nll": 1.0}) + "\n")
    return pool, nll, sel


def test_commit_point_gate(tmp_path, repo):
    from mtmodel.tokenizer import save_tokenizer, train_tokenizer
    from mtmodel.prepare import prepare
    pool, nll, sel = _fake_selection(repo / "runs" / "g0")
    c = repo / "model" / "armE" / "commits" / "t" / "main1909-s20-E-g0.json"
    rec = arme.commit_record({"experiment": "main1909"}, 0, pool, nll, sel, repo / "runs" / "g0" / "val.jsonl")
    uncommitted = repo / "model" / "armE" / "commits" / "t" / "loose.json"
    uncommitted.parent.mkdir(parents=True)
    uncommitted.write_text(json.dumps(rec))
    with pytest.raises(SystemExit, match="not committed"):
        arme.verify_commit(uncommitted, repo)
    sha = arme.write_and_commit(rec, c, repo)
    assert len(sha) == 40 and arme.verify_commit(c, repo)["generation"] == 0
    val = repo / "runs" / "g0" / "val.jsonl"
    val.write_text(val.read_text() + "\n")
    with pytest.raises(SystemExit, match="val_nll"):
        arme.verify_commit(c, repo)
    val.write_text(val.read_text()[:-1])
    log = _git(repo, "log", "--name-only", "-1", "--format=%s").stdout
    assert "main1909-s20-E-g0.json" in log and "loose.json" not in log  # only the commit point is committed

    # data for generation 1: the original streams plus a 'sel' stream, accepted by the trainer's gate
    d = tmp_path / "data"
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    out = tmp_path / "g1data"
    meta = arme.build_gen_data(d, [c], out, repo, workers=1)
    sel_info = meta["streams"]["sel"]["train"]
    assert sel_info["files"] == [f"train_sel_e{k}.bin" for k in range(3)] and min(sel_info["tokens"]) > 0
    assert (out / "train_abc_e0.bin").is_symlink() and meta["arm_e"]["n_pieces"] == 3
    assert arme.check_arm_e(meta, out)["commits"] == 1

    # tampering with a committed selection, or with the commit file, is refused
    victim = next((sel / "samples").glob("*.abc"))
    good = victim.read_text()
    victim.write_text(good + " ")
    with pytest.raises(SystemExit, match="no longer match"):
        arme.check_arm_e(meta, out)
    victim.write_text(good)
    c.write_text(c.read_text().replace('"generation": 0', '"generation": 9'))
    with pytest.raises(SystemExit, match="changed since"):
        arme.check_arm_e(meta, out)
    _git(repo, "checkout", "--", str(c.relative_to(repo)))
    assert arme.check_arm_e(meta, out)
    with pytest.raises(SystemExit, match="arm E data dir"):
        arme.build_gen_data(out, [c], tmp_path / "again", repo, workers=1)


def test_selection_strips_the_unseen_mark(tmp_path):
    """Selections from unseen pools carry the in-file mark; it never reaches generation k+1's training data."""
    from mtmodel.corpus import unseen_mark_line
    pool, nll, sel = _fake_selection(tmp_path)
    before = arme.selection_pieces(sel)
    for f in (sel / "samples").glob("*.abc"):
        f.write_text(unseen_mark_line(pool.name) + f.read_text())
    assert arme.selection_pieces(sel) == before


def test_selection_refuses_non_canonical_abc(tmp_path):
    pool, nll, sel = _fake_selection(tmp_path)
    f = next((sel / "samples").glob("*.abc"))
    f.write_text(f.read_text() + '\n"Cmaj7" C2 |\n')
    with pytest.raises(Exception, match="non-canonical"):
        arme.selection_pieces(sel)


class FakePoolLoop(arme.Loop):
    """Everything real except the 10,000-sample pools: a pool is the toy corpus's scores under fresh sample ids, marked
    unseen as mt-sample --unseen would (the outcome and baseline samples use the real sampler)."""

    def do(self, exp, s, cond, k, stage):
        if stage != "pool":
            return super().do(exp, s, cond, k, stage)
        sdir = self.pool_dir(exp, s, cond, k) / "samples"
        sdir.mkdir(parents=True, exist_ok=True)
        abcs = [rec["abc"] for rec in iter_records([TOY], "main1909") if rec.get("abc")]
        arm = f"{cond}g{k}" if k else "Eg0"
        with open(sdir / "index.jsonl", "w") as f:
            for i, abc in enumerate(abcs[: self.cfg.pool_n]):
                sid = f"{arm}-ts{s}-step1-uncond-t1-k0-p1-m0-s{arme.pool_seed(exp, s, cond, k) + i}"
                f.write(json.dumps({"sample_id": sid, "train_seed": s, "arm": arm, "unseen": True}) + "\n")
                (sdir / f"{sid}.abc").write_text(abc)


def _eval_ref():
    """A ref of the real repo whose eval tree has mtcoh and reference_voice_bounds (main once eval merges)."""
    r = subprocess.run(["git", "-C", str(REAL_REPO), "cat-file", "-e", "main:eval/src/mtcoh/coherence.py"])
    return "main" if r.returncode == 0 else None


@pytest.mark.skipif(not EVAL_PY.exists() or _eval_ref() is None,
                    reason="needs MT_EVAL_PY (the eval venv python) and mtcoh on main")
def test_loop_end_to_end_on_cpu(tmp_path, repo):
    from mtmodel.model import build_model
    from mtmodel.prepare import prepare
    from mtmodel.tokenizer import save_tokenizer, train_tokenizer
    arc = subprocess.run(["git", "-C", str(REAL_REPO), "archive", _eval_ref(), "eval"], capture_output=True,
                         check=True)
    subprocess.run(["tar", "-x", "-C", str(repo)], input=arc.stdout, check=True)
    _git(repo, "add", "eval")
    _git(repo, "commit", "-q", "-m", "eval tree")

    exp_dir = tmp_path / "build"
    exp_dir.mkdir()
    shutil.copy(TOY, exp_dir / "train.jsonl")
    abc_only = [line for line in TOY.read_text().splitlines() if '"abc"' in line]
    (exp_dir / "val.jsonl").write_text("\n".join(abc_only) + "\n")
    d = repo / "runs" / "data" / "toy"
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    vocab = json.loads((d / "meta.json").read_text())["tokenizer"]["vocab_size"]
    n = build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=vocab, block_size=32).num_params()
    tcfg = tmp_path / "tiny.json"
    tcfg.write_text(json.dumps({
        "preset": "tiny", "n_layer": 2, "n_head": 2, "n_embd": 32, "block_size": 32, "micro_batch": 4,
        "grad_accum": 2, "dropout": 0.0, "mix": arme.BASE_MIX, "budget_tpp": 8 * 256 / n,
        "budget_ref_abc_weight": 0.6, "warmup_ref_frac": 0.1, "decay_frac": 0.2, "eval_interval": 4,
        "eval_iters": 2, "log_interval": 2, "keep_fracs": "", "device": "cpu", "compile": False}))
    stub = tmp_path / "stub"
    stub.mkdir()
    (stub / "coh_stub.py").write_text("def ok(abc):\n    return bool(abc.strip())\n")
    conf = dict(
        name="armE-test", experiments={"main1909": {"data": str(d), "train_jsonl": str(exp_dir / "train.jsonl"),
                                                    "val_jsonl": str(exp_dir / "val.jsonl")}},
        seeds=[20], train_config=str(tcfg), budget_mult=1.0, coherence={"main1909": "coh_stub:ok"},
        coherence_path=[str(stub)], eval_python=str(EVAL_PY), eval_src_commit="main", generations=2, pool_n=9,
        keep=3, outcome_n=3, baseline_n=2, sample_max_new_tokens=8, device="cpu", scoped=False, gpu_rule=False,
        frozen_dir=str(repo / "eval" / "frozen"), test_mode=True)
    cpath = repo / "model" / "configs" / "arme-test.json"
    cpath.parent.mkdir(parents=True)
    cpath.write_text(json.dumps(conf))
    logs = []
    loop = FakePoolLoop(arme.LoopConfig.load(cpath), repo, log=logs.append)
    with pytest.raises(SystemExit, match="must be committed"):
        loop.run()
    _git(repo, "add", str(cpath.relative_to(repo)))
    _git(repo, "commit", "-q", "-m", "arm E config")
    assert all(t[-1] in ("todo", "n/a") for t in loop.plan())
    loop.run()
    assert all(t[-1] in ("done", "n/a") for t in loop.plan()), [t for t in loop.plan() if t[-1] == "todo"]

    commits = sorted(p.name for p in loop.commits.glob("*.json"))
    assert commits == [f"main1909-s20-{c}-g{k}.json" for c in ("E", "E0") for k in range(2)]  # never the outcome
    for p in loop.commits.glob("*.json"):
        assert arme.verify_commit(p, repo)["val_nll"]["sha256"]
    names = sorted(p.name for p in (loop.seed_dir("main1909", 20) / "pools").iterdir())
    assert names == ["armE-test-main1909-s20-E-g1", "armE-test-main1909-s20-E-outcome", "armE-test-main1909-s20-E0-g1",
                     "armE-test-main1909-s20-E0-outcome", "armE-test-main1909-s20-g0"]
    for c in ("E", "E0"):
        sel = json.loads((loop.select_dir("main1909", 20, c, 1) / "selection.json").read_text())
        assert sel["kept"] == 3 and sel["condition"] == c and sel["lineage_selected_n"] == 3  # g0's 3
        g2 = json.loads((loop.data_dir("main1909", 20, c, 2) / "meta.json").read_text())["arm_e"]
        assert [x["generation"] for x in g2["commits"]] == [0, 1]  # sliding window of two generations
        cfg2 = json.loads((loop.model_run("main1909", 20, c, 2) / "config.json").read_text())
        assert cfg2["arm_e"]["commits"] == 2 and cfg2["mix_effective"]["sel"] > 0
        out = [json.loads(x) for x in open(loop.pool_dir("main1909", 20, c, 2) / "samples" / "index.jsonl")]
        assert len(out) == 3 and not any(r.get("unseen") for r in out)  # the outcome is seen, and unselected
        assert out[0]["seed"] == arme.pool_seed("main1909", 20, c, 2, 3)
    g1 = json.loads((loop.model_run("main1909", 20, "E", 1) / "config.json").read_text())
    g0 = json.loads((loop.model_run("main1909", 20, "E", 0) / "config.json").read_text())
    assert g1["max_steps"] == g0["max_steps"]  # same score-token budget with the selection stream in
    e_rank = [json.loads(x)["novelty"] for x in open(loop.select_dir("main1909", 20, "E", 1) / "samples" / "index.jsonl")]
    assert e_rank == sorted(e_rank, reverse=True)
    before = _git(repo, "rev-parse", "HEAD").stdout
    loop.run()  # resume: nothing left to do
    assert _git(repo, "rev-parse", "HEAD").stdout == before

    # the selector refuses a pool that is not marked unseen (the outcome), and a val-NLL file off its commit point
    with pytest.raises(SystemExit):
        loop.select("main1909", 20, "E", loop.pool_dir("main1909", 20, "E", 2), loop.nll_file("main1909", 20, "E", 1),
                    [], "k", tmp_path / "bad-sel", None)
    with pytest.raises(SystemExit):
        loop.select("main1909", 20, "E", loop.pool_dir("main1909", 20, "E", 1), loop.nll_file("main1909", 20, "E", 1),
                    [], "k", tmp_path / "bad-sel2", "0" * 64)

    # baseline (slot 9) only after eval froze every outcome pool
    with pytest.raises(SystemExit, match="not every pool is frozen"):
        loop.baseline()
    freeze = ("import sys; sys.path.insert(0, sys.argv[1]); from mteval.freezing import freeze\n"
              "[freeze(p, sys.argv[2]) for p in sys.argv[3:]]")
    subprocess.run([str(EVAL_PY), "-I", "-c", freeze, str(loop.eval_src()), loop.cfg.frozen_dir,
                    *map(str, loop.outcome_pools())], check=True)
    _git(repo, "add", "eval/frozen")
    _git(repo, "commit", "-q", "-m", "freeze outcomes")
    loop.baseline()
    base = [json.loads(x) for x in open(loop.baseline_dir("main1909", 20) / "samples" / "index.jsonl")]
    assert len(base) == 2 and base[0]["seed"] == arme.slot_seed("main1909", 20, 9) and not base[0].get("unseen")

    # e_select itself: the val-NLL sha is required unless --first-use, and real (non-test) runs need pinned data
    sel_cmd = [str(EVAL_PY), "-I", str(loop.model_dir / "scripts" / "e_select.py"), "--eval-src",
               str(loop.eval_src()), "--pool", str(loop.pool_dir("main1909", 20, "E", 1)),
               "--nll", str(loop.nll_file("main1909", 20, "E", 1)), "--val-nll", str(loop.val_nll("main1909", 20)),
               "--train", str(exp_dir / "train.jsonl"), "--experiment", "main1909", "--condition", "E",
               "--coherence", "coh_stub:ok", "--coherence-path", str(stub), "--seed-key", "k"]
    r = subprocess.run(sel_cmd + ["--out", str(tmp_path / "x1")], capture_output=True, text=True)
    assert r.returncode != 0 and "--val-nll-sha256 is required" in r.stderr
    r = subprocess.run(sel_cmd + ["--first-use", "--out", str(tmp_path / "x2")], capture_output=True, text=True)
    # mtselect.inputs.pinned_split (SF-9): "not pinned" before a v2 pin existed, "not the pinned data build" after A6
    assert r.returncode != 0 and ("not pinned" in r.stderr or "not the pinned data build" in r.stderr), r.stderr

def test_pools_before_the_outcome_are_unseen(tmp_path, repo, monkeypatch):
    cfg = arme.LoopConfig(name="t", experiments={"main1909": {"data": "d", "train_jsonl": "t", "val_jsonl": "v"}},
                          seeds=[20], train_config="c.json", budget_mult=1.0, coherence="m:f", eval_python="py",
                          eval_src_commit="main", generations=4, device="cpu", scoped=False, gpu_rule=False)
    loop = arme.Loop(cfg, repo, log=lambda m: None)
    cmds = {}
    monkeypatch.setattr(loop, "run_cmd", lambda cmd, kind, log: cmds.setdefault(cmd[cmd.index("--arm") + 1], cmd))
    for k in range(4):
        loop.do("main1909", 20, "E", k, "pool")
    loop.do("main1909", 20, "E0", 4, "outcome")
    assert all("--unseen" in cmds[f"Eg{k}"] for k in range(4))
    out = cmds["E0-outcome"]
    assert "--unseen" not in out and out[out.index("--n-total") + 1] == "2000"
    assert out[out.index("--seed") + 1] == str(arme.slot_seed("main1909", 20, 8))
    stages = [t[-1] for t in loop.tasks() if t[3] == 4]
    assert "select" not in stages and "commit" not in stages and "outcome" in stages  # never selected from


def test_sel_stream_needs_an_arm_e_record(tmp_path):
    with pytest.raises(SystemExit, match="no arm_e record"):
        arme.check_arm_e({"streams": {"abc": {}, "sel": {}}}, tmp_path)
    assert arme.check_arm_e({"streams": {"abc": {}}}, tmp_path) is None


def test_extra_jobs_file_is_checked_before_running(tmp_path, repo, monkeypatch):
    cfg = arme.LoopConfig(name="t", experiments={"main1909": {"data": "d", "train_jsonl": "t", "val_jsonl": "v"}},
                          seeds=[20], train_config="c.json", budget_mult=1.0, coherence="m:f", eval_python="py",
                          eval_src_commit="main", device="cpu", scoped=False, gpu_rule=False)
    loop = arme.Loop(cfg, repo, log=lambda m: None)
    calls = []
    monkeypatch.setattr(loop, "extra", lambda *a: calls.append(a))
    job = {"experiment": "main1909", "seed": 20, "pool": "p1", "lineage_selected": ["s0"], "seed_key": "t-NG-g1",
           "out": str(tmp_path / "o1")}
    f = tmp_path / "jobs.jsonl"
    f.write_text(json.dumps(job) + "\n" + json.dumps({**job, "pool": "p2", "seed_key": "t-HO-g1"}) + "\n")
    with pytest.raises(SystemExit, match="duplicate out"):
        arme.run_jobs(loop, f)
    assert not calls
    f.write_text(json.dumps(job) + "\n" + json.dumps({**job, "out": str(tmp_path / "o2"), "seed_key": "k2"}) + "\n")
    (tmp_path / "o2").mkdir()
    (tmp_path / "o2" / "selection.json").write_text("{}")
    assert arme.run_jobs(loop, f) == 1 and calls[0][1] == 20 and calls[0][4] == "t-NG-g1"
    f.write_text(json.dumps({k: v for k, v in job.items() if k != "seed_key"}) + "\n")
    with pytest.raises(SystemExit, match="keys"):
        arme.run_jobs(loop, f)


def _prereg_repo(repo):
    arc = subprocess.run(["git", "-C", str(REAL_REPO), "show", "a797e2d:eval/v2/prereg.json"], capture_output=True,
                         text=True)
    if arc.returncode != 0:
        pytest.skip("eval's v2 prereg (a797e2d) not available")
    (repo / "docs" / "v2").mkdir(parents=True)
    (repo / "docs" / "v2" / "prereg.json").write_text(arc.stdout)
    _git(repo, "add", "docs")
    _git(repo, "commit", "-q", "-m", "v2 frozen")
    frozen = _git(repo, "rev-parse", "HEAD").stdout.strip()
    (repo / "docs" / "v2" / "amendments.json").write_text(json.dumps([{
        "id": "A1", "date": "2026-11-23", "path": "arm_E.window", "value": 2, "reason": "section 12"}]))
    _git(repo, "add", "docs")
    _git(repo, "commit", "-q", "-m", "amendment 1")
    return frozen, _git(repo, "rev-parse", "HEAD").stdout.strip()


def test_config_must_match_the_frozen_prereg(tmp_path, repo):
    frozen, sha = _prereg_repo(repo)
    with pytest.raises(SystemExit, match="amendments.json is not in"):  # the frozen commit alone lacks the overlay
        arme.Loop(arme.LoopConfig(name="armE-v2", experiments={"main1909": {}}, seeds=list(range(20, 30)),
                                  train_config="c.json", budget_mult=1.0, coherence="m:f", eval_python="py",
                                  eval_src_commit=frozen), repo).check_prereg_pins()
    _git(repo, "checkout", "-q", "-b", "side")
    (repo / "side.txt").write_text("x")
    _git(repo, "add", "side.txt")
    _git(repo, "commit", "-q", "-m", "off main")
    off = _git(repo, "rev-parse", "HEAD").stdout.strip()
    _git(repo, "checkout", "-q", "main")
    with pytest.raises(SystemExit, match="not on main"):
        arme.Loop(arme.LoopConfig(name="armE-v2", experiments={"main1909": {}}, seeds=list(range(20, 30)),
                                  train_config="c.json", budget_mult=1.0, coherence="m:f", eval_python="py",
                                  eval_src_commit=off), repo).check_prereg_pins()
    base = dict(name="armE-v2", experiments={"main1909": {"data": "d", "train_jsonl": "t", "val_jsonl": "v"}},
                seeds=list(range(20, 30)), train_config="c.json", budget_mult=1.0,
                coherence={"main1909": "mtcoh.frozen:coherent_main1909"}, eval_python="py", eval_src_commit=sha)
    assert arme.Loop(arme.LoopConfig(**base), repo).check_prereg_pins()["pool_n"] == 10_000
    for bad, match in (({"pool_n": 9000}, "pool_n"), ({"keep": 1000}, "keep"), ({"dose": 0.2}, "dose"),
                       ({"window": 3}, "window"), ({"generations": 3}, "generations"), ({"seeds": [20]}, "seeds"),
                       ({"extra_train_args": ["--lr", "1"]}, "extra_train_args"),
                       ({"sample_max_new_tokens": 8}, "sample_max_new_tokens"), ({"name": "armE-x"}, "name"),
                       ({"eval_src_commit": "main"}, "full commit sha"), ({"test_mode": True}, "tests only")):
        with pytest.raises(SystemExit, match=match):
            arme.Loop(arme.LoopConfig(**{**base, **bad}), repo).check_prereg_pins()
    scale = {**base, "seeds": [0, 1, 2], "generations": 3, "gen0_runs": {"main1909": {"0": "runs/m0"}}}
    assert arme.Loop(arme.LoopConfig(**scale), repo).check_prereg_pins()["generations"] == 3
    with pytest.raises(SystemExit, match="generations"):
        arme.Loop(arme.LoopConfig(**{**scale, "generations": 4}), repo).check_prereg_pins()


def test_val_nll_sha_passed_to_every_selection_but_the_first(tmp_path, repo, monkeypatch):
    cfg = arme.LoopConfig(name="t", experiments={"main1909": {"data": "d", "train_jsonl": "t", "val_jsonl": "v"}},
                          seeds=[20], train_config="c.json", budget_mult=1.0, coherence="m:f", eval_python="py",
                          eval_src_commit="main", device="cpu", scoped=False, gpu_rule=False, test_mode=True)
    loop = arme.Loop(cfg, repo, log=lambda m: None)
    seen = []
    monkeypatch.setattr(loop, "select", lambda *a: seen.append((a[2], a[-1])))
    monkeypatch.setattr(arme, "verify_commit", lambda p, r: {"val_nll": {"sha256": f"sha-of-{Path(p).name}"}})
    for cond, k in (("E", 0), ("E0", 0), ("E", 1), ("E0", 2)):
        loop.do("main1909", 20, cond, k, "select")
    assert seen == [("E", None), ("E0", "sha-of-main1909-s20-E-g0.json"), ("E", "sha-of-main1909-s20-E-g0.json"),
                    ("E0", "sha-of-main1909-s20-E0-g0.json")]


def test_protocol_overlay_matches_eval_semantics():
    pre = {"arm_E": {"keep": 2000}, "x": 1}
    out = arme.protocol_overlay(pre, [{"id": "A1", "date": "d", "path": "arm_E.window", "value": 2, "reason": "r"},
                                      {"id": "A2", "date": "d", "path": "x", "value": 5, "reason": "r"}])
    assert out == {"arm_E": {"keep": 2000, "window": 2}, "x": 5} and pre == {"arm_E": {"keep": 2000}, "x": 1}
    for bad in ([{"id": "A1", "path": "arm_E.window", "value": 2}],
                [{"id": "A1", "date": "d", "path": "nope.window", "value": 2, "reason": "r"}],
                [{"id": "A1", "date": "d", "path": "x", "value": 2, "reason": "r"}] * 2):
        with pytest.raises(SystemExit):
            arme.protocol_overlay(pre, bad)


def test_committed_arme_v2_config_passes_the_pins_and_a_changed_copy_does_not(tmp_path, monkeypatch):
    """model/configs/arme-v2.json (director 2026-11-30) against the real repository's main: the loop accepts it as
    committed and refuses any copy that changes a pinned field or adds a test-only setting."""
    path = REAL_REPO / "model" / "configs" / "arme-v2.json"
    raw = json.loads(path.read_text())
    monkeypatch.setenv("MT_DATA_BUILD", "/data-build")  # operational paths only; the pins never read them
    monkeypatch.setenv("MT_EVAL_PY", "/eval-python")
    if arme._git(REAL_REPO, "merge-base", "--is-ancestor", raw["eval_src_commit"], "main").returncode != 0:
        pytest.skip("this checkout has no main holding the pinned eval_src_commit")
    want = arme.Loop(arme.LoopConfig.load(path), REAL_REPO).check_prereg_pins()
    assert want["name"] == "armE-v2" and want["generations"] == 4 and want["seeds"] == list(range(20, 30))
    assert "test_mode" not in raw and not raw.get("extra_train_args") and not raw.get("sample_max_new_tokens")
    for bad in ({"pool_n": 9999}, {"keep": 1999}, {"dose": 0.31}, {"window": 1}, {"generations": 3},
                {"seeds": list(range(20, 29))}, {"name": "armE-v2b"}, {"extra_train_args": ["--lr", "1"]},
                {"sample_max_new_tokens": 64}, {"eval_src_commit": raw["eval_src_commit"][:12]}):
        changed = tmp_path / "arme-changed.json"
        changed.write_text(json.dumps({**raw, **bad}))
        with pytest.raises(SystemExit):
            arme.Loop(arme.LoopConfig.load(changed), REAL_REPO).check_prereg_pins()


def test_config_paths_expand_from_the_environment_and_unset_is_refused(tmp_path, monkeypatch):
    """${NAME} in a committed config comes from the environment (director 2026-11-30); an unset one is refused."""
    raw = json.loads((REAL_REPO / "model" / "configs" / "arme-v2.json").read_text())
    assert raw["eval_python"] == "${MT_EVAL_PY}" and raw["experiments"]["calib1890"]["val_jsonl"] == "${MT_DATA_BUILD}/calib1890/val.jsonl"
    monkeypatch.delenv("MT_DATA_BUILD", raising=False)
    monkeypatch.setenv("MT_EVAL_PY", "/e/python")
    with pytest.raises(SystemExit, match=r"\$\{MT_DATA_BUILD\} is not set"):
        arme.LoopConfig.load(REAL_REPO / "model" / "configs" / "arme-v2.json")
    monkeypatch.setenv("MT_DATA_BUILD", "/d/build/v2")
    c = arme.LoopConfig.load(REAL_REPO / "model" / "configs" / "arme-v2.json")
    assert c.eval_python == "/e/python" and c.experiments["main1909"]["train_jsonl"] == "/d/build/v2/train.jsonl"
    assert c.name == "armE-v2" and c.frozen_dir == raw["frozen_dir"]  # strings without ${...} are unchanged
    monkeypatch.setenv("MT_EVAL_PY", "")
    with pytest.raises(SystemExit, match=r"MT_EVAL_PY"):
        arme.LoopConfig.load(REAL_REPO / "model" / "configs" / "arme-v2.json")
