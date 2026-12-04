"""v3 mechanism (a) pieces for stage 1 (12.2 steps 4-6; director's rulings Q1-Q3, 2026-12-04): the seed table and
report-baseline slots, the unseen mark under the refill layout, a round's training data (mround), mt-train's
fine-tune-from-weights mode, and H's fine-tune (hft). CPU only, made-up pools of toy-corpus pieces."""

import json
import subprocess
from pathlib import Path

import pytest
import torch

from mtmodel import mecha
from mtmodel.corpus import UNSEEN_MARK, iter_records, unseen_mark_line
from mtmodel.prepare import prepare
from mtmodel.tokenizer import save_tokenizer, train_tokenizer
from mtmodel.train import train

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"
F2 = {"pool_n": 6000, "keep_n": 1200, "dose": 0.3, "h_rate": 0.5, "rounds": 5, "g_finetune_tokens": 20185088,
      "h_step_tokens": 32768, "h0": "gen0", "seeds": [0, 1, 2], "pool_seed_base": 300000000, "pool_batch": 128,
      "arm_index": {"A0": 0, "M-a": 1, "M-B": 2, "L0": 3, "ckpt10": 4, "ckpt30": 5}, "l0_run": "v3-c1750"}
TWIN = {"design_b": {"d_grid": [0.1, 0.3, 0.5], "h_grid": [0.25, 1.0], "rounds": 5}}
REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _scratch_repos_allowed(monkeypatch):
    """Round commits live in scratch repos here (btune.check_repo is tested in test_btune)."""
    from mtmodel import btune
    monkeypatch.setattr(btune, "check_repo", lambda repo: Path(repo))


# ------------------------------------------------------------------------------------------- seeds (Q1, Q3)
def test_outcome_and_report_seeds_follow_the_scheme():
    assert mecha.outcome_seeds(300_000_000, 1, 0) == (310_990_000, 310_991_999)          # A0, s = 1
    assert mecha.outcome_seeds(300_000_000, 0, 4) == (304_990_000, 304_991_999)          # report ckpt10, s = 0
    assert mecha.outcome_seeds(300_000_000, 2, 5) == (325_990_000, 325_991_999)          # report ckpt30, s = 2
    assert mecha.outcome_seeds(300_000_000, 5 + 2, 3) == (373_990_000, 373_991_999)      # B final pool, t 2, a 3
    with pytest.raises(ValueError, match="1..10,000"):
        mecha.outcome_seeds(300_000_000, 0, 0, 0)


def test_the_stage1_seed_table_is_disjoint_and_complete():
    rows = mecha.seed_table(F2, TWIN)
    kinds = {r["what"] for r in rows}
    assert kinds == {"A0 outcome", "report ckpt10", "report ckpt30", "M-a pool", "M-a outcome", "M-B pool",
                     "M-B outcome", "L0 pool", "L0 outcome", "B pool", "B final pool"}
    assert sum(r["what"] == "B pool" for r in rows) == 90 and sum(r["what"] == "B final pool" for r in rows) == 18
    assert sum(r["what"].endswith("pool") and r["what"][0] in "ML" for r in rows) == 45
    lo, hi = min(r["range"][0] for r in rows), max(r["range"][1] for r in rows)
    assert 300_000_000 <= lo and hi < 380_000_000                     # 12.2: stage 1 lies in 300M-380M


def _cfg(tmp_path, arm, f2):
    return {"name": "m-a", "experiment": "c1750", "prereg_dir": "docs/v3", "mode": "arm", "arm": arm,
            "ranker": "shuffle" if arm == "L0" else "h_nll", "gen0_checkpoint": "g.pt", "c0_checkpoint": "c.pt",
            "train_jsonl": "t.jsonl", "val_jsonl": "v.jsonl", "out_root": str(tmp_path),
            "f2": {k: f2[k] for k in mecha.F2_KEYS}}


def test_report_baselines_are_slots_never_loop_arms(tmp_path):   # D-S1 (main 1ef0d53), audit K2
    twin = {"mechanism_a": F2, **TWIN}
    for arm in ("M-a", "M-B", "L0"):
        c = _cfg(tmp_path, arm, F2)
        if arm == "M-B":
            continue   # M-B's dose / h_rate come from the B pick (tested in test_mecha)
        assert mecha.validate(c, twin)
    for arm in ("ckpt10", "ckpt30"):
        with pytest.raises(ValueError, match="runs no loop"):
            mecha.validate(_cfg(tmp_path, arm, F2), twin)
    odd = {**F2, "arm_index": {**F2["arm_index"], "X9": 9}}
    with pytest.raises(ValueError, match="unknown slots"):
        mecha.validate(_cfg(tmp_path, "M-a", odd), {"mechanism_a": odd, **TWIN})
    no_ckpt = {**F2, "arm_index": {"A0": 0, "M-a": 1, "M-B": 2, "L0": 3}}
    with pytest.raises(ValueError, match="no 'ckpt10' slot"):
        mecha.seed_table(no_ckpt, TWIN)


def test_mains_committed_twin_validates_and_gives_a_disjoint_table(tmp_path):
    from mtmodel.protocol import effective
    twin = effective(REPO)
    a = twin["mechanism_a"]
    assert a["arm_index"]["ckpt10"] == 4 and a["arm_index"]["ckpt30"] == 5
    assert mecha.validate(_cfg(tmp_path, "M-a", a), twin)
    rows = mecha.seed_table(a, twin)
    assert len(rows) == 171


# ------------------------------------------------------------------------------------------------ fixtures
@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("data")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    return d


def overrides(run, data, **kw):
    o = dict(run=str(run), data=str(data), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
             micro_batch=4, grad_accum=2, max_steps=4, warmup_steps=1, decay_frac=0.25, eval_interval=4,
             eval_iters=2, log_interval=2, device="cpu", compile=False, dropout=0.0)
    o.update(kw)
    return o


@pytest.fixture(scope="module")
def base(tmp_path_factory, data_dir):
    run = tmp_path_factory.mktemp("g0") / "run"
    train(overrides(run, data_dir))
    return run / "ckpt" / "latest.pt"


def _corpus(data_dir):
    from mtmodel.data import load_meta
    from mtmodel.mround import corpus_inputs
    return corpus_inputs(load_meta(data_dir))


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                          capture_output=True, text=True)


def _round(tmp_path, n=6, keep=(0, 2, 5)):
    """A made-up unseen pool of toy-corpus pieces, a kept list and its committed round commit."""
    from mtmodel import mround
    repo = tmp_path / "repo"
    _git(tmp_path, "init", "-q", "-b", "lane", str(repo))
    pool = repo / "runs" / "r0" / "pool"
    (pool / "samples").mkdir(parents=True)
    abcs = [r["abc"] for r in iter_records([TOY], "main1909") if r.get("abc")][:n]
    rows = []
    for i, abc in enumerate(abcs):
        sid = f"s{i:03d}"
        (pool / "samples" / f"{sid}.abc").write_text(unseen_mark_line("pool") + abc, encoding="utf-8")
        rows.append({"sample_id": sid, "unseen": True, "prompt_id": None, "batch": 128, "refill": True,
                     "temperature": 1.0, "max_total_tokens": 2048, "top_k": 0, "top_p": 1.0, "min_p": 0.0})
    (pool / "samples" / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (pool / "pool_record.json").write_text(json.dumps({
        "layout": mecha.pool_layout({"pool_batch": 128}, "s" * 64),
        "index_sha256": mround.file_sha256(pool / "samples" / "index.jsonl")}))
    kept = repo / "runs" / "r0" / "kept.json"
    kept.write_text(json.dumps({"kept": [f"s{i:03d}" for i in keep]}))
    commit = repo / "model" / "mecha" / "commits" / "t-r0.json"
    commit.parent.mkdir(parents=True)
    commit.write_text(json.dumps({"lineage": "M-a-s0", "round": 0, "pool": {
        "dir": str(pool), **mround.pool_digest(pool),
        "pool_record_sha256": mround.file_sha256(pool / "pool_record.json")},
                                  "kept": {"path": str(kept), "sha256": mround.file_sha256(kept)}}))
    (repo / ".gitignore").write_text("runs/\n")
    _git(repo, "add", ".gitignore", "model/mecha/commits/t-r0.json")
    _git(repo, "commit", "-q", "-m", "round commit")
    return repo, pool, kept, commit


# --------------------------------------------------------------------------------------------- Q2: unseen
def test_the_unseen_mark_never_enters_prompt_or_tokens_under_the_refill_layout(tmp_path, base):
    """Director's ruling Q2: every pool and outcome carries --unseen; the mark is written into the sample file only,
    after generation, so the same seeds give the same tokens with and without it (the layout is the pools')."""
    import shutil
    from mtmodel.corpus import strip_unseen_mark
    from mtmodel.sample import sample
    runs = []
    for tag, unseen in (("u", True), ("s", False)):
        run = tmp_path / f"pool-{tag}"
        (run / "ckpt").mkdir(parents=True)
        shutil.copy(base, run / "ckpt" / "latest.pt")
        rows = sample(str(run), "latest", None, n_total=4, max_new_tokens=12, batch=2, device="cpu", unseen=unseen,
                      refill=True, seed=310_990_000)
        runs.append((run, rows))
    (u, ru), (s, rs) = runs
    assert [r["seed"] for r in ru] == [r["seed"] for r in rs] == list(range(310_990_000, 310_990_004))
    for a, b in zip(ru, rs, strict=True):
        assert (a["n_prompt_tokens"], a["n_new_tokens"], a["batch"], a["refill"]) == \
            (b["n_prompt_tokens"], b["n_new_tokens"], b["batch"], b["refill"])
        fu = (u / "samples" / f"{a['sample_id']}.abc").read_text()
        fs = (s / "samples" / f"{b['sample_id']}.abc").read_text()
        assert fu.startswith(UNSEEN_MARK) and UNSEEN_MARK not in fs and strip_unseen_mark(fu) == fs


# ------------------------------------------------------------------------------------------- round data
def test_round_data_holds_the_committed_kept_pieces_only(tmp_path, data_dir, base):
    from mtmodel import mround
    from mtmodel.data import load_meta
    from mtmodel.tokenizer import MusicTokenizer
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    meta = mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    me = meta["mecha"]
    assert me["n_pieces"] == 3 and me["mix"] == "abc=0.7,sel=0.3" and me["commit"]["round"] == 0
    assert meta["streams"]["sel"]["train"]["files"] == [f"train_sel_e{k}.bin" for k in range(3)]
    assert mround.check_mecha_data(load_meta(out), out)["n_pieces"] == 3
    var = mround.h_variants(out)
    assert sorted(var) == ["s000", "s002", "s005"] and all(len(v) == 3 and all(v) for v in var.values())
    tok = MusicTokenizer.load(load_meta(out)["tokenizer"]["path"])
    assert all(UNSEEN_MARK not in tok.decode(v[0]) for v in var.values())      # the mark is not training data
    with pytest.raises(FileExistsError):                                       # written once
        mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    with pytest.raises(ValueError, match="not a corpus data dir"):
        mround.build_round_data(out, commit, tmp_path / "x", repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)


def test_round_data_refuses_an_uncommitted_or_changed_round(tmp_path, data_dir, base):
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    commit.write_text(commit.read_text().replace('"round": 0', '"round": 1'))
    with pytest.raises(ValueError, match="differs from HEAD"):
        mround.build_round_data(data_dir, commit, tmp_path / "a", repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    _git(repo, "checkout", "--", "model/mecha/commits/t-r0.json")
    kept.write_text(json.dumps({"kept": ["s000", "s001", "s005"]}))
    with pytest.raises(ValueError, match="kept.json no longer matches"):
        mround.build_round_data(data_dir, commit, tmp_path / "b", repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)


def test_train_refuses_round_data_whose_kept_list_changed_after_the_build(tmp_path, data_dir, base):
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    kept.write_text(json.dumps({"kept": ["s000", "s002"]}))
    with pytest.raises(SystemExit, match="kept.json no longer matches"):
        train(overrides(tmp_path / "g1", out, init_weights=str(base), mix="abc=0.7,sel=0.3", max_steps=2))


# --------------------------------------------------------------------------------------- G's fine-tune
def test_g_fine_tune_starts_from_the_weights_with_a_fresh_optimizer(tmp_path, data_dir, base):
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    run = tmp_path / "g1"
    train(overrides(run, out, init_weights=str(base), mix="abc=0.7,sel=0.3", max_steps=3, warmup_frac=0.1,
                    warmup_steps=0, decay_frac=0.2, lr=1e-4, seed=1000 * 0 + 0))
    cfgj = json.loads((run / "config.json").read_text())
    assert cfgj["init_weights"]["sha256"] == mround.file_sha256(base) and cfgj["mecha_data"]["n_pieces"] == 3
    assert cfgj["mix_effective"] == {"abc": 0.7, "sel": 0.3} and cfgj["max_steps"] == 3
    ck = torch.load(run / "ckpt" / "latest.pt", weights_only=False)
    assert ck["step"] == 3 and ck["config"]["init_weights"] == str(base)
    with pytest.raises(SystemExit, match="another architecture"):
        train(overrides(tmp_path / "g2", out, init_weights=str(base), n_embd=64, mix="abc=0.7,sel=0.3", max_steps=1))
    o = overrides(tmp_path / "g3", out, init_weights=str(base), budget_tpp=20)
    del o["max_steps"], o["warmup_steps"]
    with pytest.raises(SystemExit, match="max_steps, not a token budget"):
        train(o)
    with pytest.raises(SystemExit, match="--mix 'abc=0.5,sel=0.5' is not the round's"):        # audit K6
        train(overrides(tmp_path / "g4", out, init_weights=str(base), mix="abc=0.5,sel=0.5", max_steps=1))
    other = tmp_path / "other.pt"
    other.write_bytes(base.read_bytes() + b"")
    ck = torch.load(base, weights_only=False)
    ck["step"] = 999
    torch.save(ck, other)
    with pytest.raises(SystemExit, match="--init-weights must be that checkpoint"):           # audit K1
        train(overrides(tmp_path / "g5", out, init_weights=str(other), mix="abc=0.7,sel=0.3", max_steps=1))


def test_g_fine_tune_step_zero_weights_are_gk(tmp_path, data_dir, base):
    """With lr 0 the fine-tune changes nothing: its weights are exactly G_k's (only the weights are taken)."""
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    run = tmp_path / "g0copy"
    train(overrides(run, out, init_weights=str(base), mix="abc=0.7,sel=0.3", max_steps=1, lr=0.0, weight_decay=0.0,
                    warmup_steps=0))
    a = torch.load(base, weights_only=False)["model"]
    b = torch.load(run / "ckpt" / "latest.pt", weights_only=False)["model"]
    assert all(torch.equal(a[k], b[k]) for k in a)


# ------------------------------------------------------------------------------------------ H's fine-tune
def test_h_fine_tune_trains_ceil_h_k_steps_on_the_drawn_stream(tmp_path, data_dir, base):
    import math
    from mtmodel import hft, mround
    from mtmodel.sample import load_checkpoint
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    h0 = mround.file_sha256(base)
    rec = hft.hft(base, out, "M-a-s0", 0, 0.5, 256, tmp_path / "H1", device="cpu", h0_sha256=h0)
    assert rec["steps"] == max(1, math.ceil(0.5 * rec["K"] / 256)) and rec["tokens"] == rec["steps"] * 256
    assert len(rec["losses"]) == rec["steps"] and rec["n_pieces"] == 3
    again = hft.hft(base, out, "M-a-s0", 0, 0.5, 256, tmp_path / "H1b", device="cpu", h0_sha256=h0)
    for k in ("stream_sha256", "order_sha256", "variant_pick_sha256", "K", "steps", "torch_seed"):
        assert rec[k] == again[k]
    a = torch.load(tmp_path / "H1" / "ckpt" / "latest.pt", weights_only=False)["model"]
    b = torch.load(tmp_path / "H1b" / "ckpt" / "latest.pt", weights_only=False)["model"]
    assert all(torch.equal(a[k], b[k]) for k in a)                     # deterministic on CPU
    with pytest.raises(SystemExit, match="round 0 of 'M-a-s0', not round 0 of 'M-a-s1'"):
        hft.plan_stream(out, "M-a-s1", 0, 0.5, 256)                    # the data is that lineage's round
    model, ck = load_checkpoint(tmp_path / "H1" / "ckpt" / "latest.pt", "cpu")   # loadable by the sampler/scorer
    assert ck["hft"]["round"] == 0
    with pytest.raises(SystemExit, match="written once"):
        hft.hft(base, out, "M-a-s0", 0, 0.5, 256, tmp_path / "H1", device="cpu", h0_sha256=h0)
    with pytest.raises(SystemExit, match="whole micro-batches"):
        hft.hft(base, out, "M-a-s0", 0, 0.5, 100, tmp_path / "H2", device="cpu", h0_sha256=h0)
    with pytest.raises(SystemExit, match="not this lineage's H_0"):            # audit K4
        hft.hft(base, out, "M-a-s0", 0, 0.5, 256, tmp_path / "H3", device="cpu", h0_sha256="0" * 64)
    h1 = torch.load(tmp_path / "H1" / "ckpt" / "latest.pt", weights_only=False)
    hft.check_h_in(h1, tmp_path / "H1" / "ckpt" / "latest.pt", "M-a-s0", 1, None)       # H_1 starts round 1
    for lin, k in (("M-a-s1", 1), ("M-a-s0", 2)):
        with pytest.raises(SystemExit, match="hft output of round"):
            hft.check_h_in(h1, tmp_path / "H1" / "ckpt" / "latest.pt", lin, k, None)
    with pytest.raises(SystemExit, match="not this lineage's H_0"):            # an H_1 is no H_0
        hft.check_h_in(h1, tmp_path / "H1" / "ckpt" / "latest.pt", "M-a-s0", 0, mround.file_sha256(base))


def test_round_data_is_tied_to_the_lineages_corpus_and_g_k(tmp_path, data_dir, base):   # audit K1
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    good = _corpus(data_dir)
    with pytest.raises(ValueError, match="not built from this lineage's corpus"):
        mround.build_round_data(data_dir, commit, tmp_path / "a", repo, 0.3, "M-a-s0",
                                {"train": ["0" * 64], "val": good["val"]}, base, workers=1)
    with pytest.raises(ValueError, match="lineage 'M-a-s0', not 'B-t0-a2'"):
        mround.build_round_data(data_dir, commit, tmp_path / "b", repo, 0.3, "B-t0-a2", good, base, workers=1)
    other_data = tmp_path / "d2"
    from mtmodel.prepare import prepare
    from mtmodel.data import load_meta
    toy2 = tmp_path / "toy2.jsonl"
    toy2.write_text("".join(l for i, l in enumerate(open(TOY)) if i != 1))
    prepare([str(toy2)], [], "main1909", load_meta(data_dir)["tokenizer"]["path"], 32, str(other_data),
            val_frac=0.25, augment_epochs=3)
    g_other = tmp_path / "g-other"
    train(overrides(g_other, other_data))
    with pytest.raises(ValueError, match="G_k .* was not trained on this lineage's corpus"):
        mround.build_round_data(data_dir, commit, tmp_path / "c", repo, 0.3, "M-a-s0", good,
                                g_other / "ckpt" / "latest.pt", workers=1)


def test_a_changed_sel_token_file_is_refused(tmp_path, data_dir, base):   # audit K3
    from mtmodel import mround
    from mtmodel.data import load_meta
    repo, pool, kept, commit = _round(tmp_path)
    out = tmp_path / "data-r1"
    mround.build_round_data(data_dir, commit, out, repo, 0.3, "M-a-s0", _corpus(data_dir), base, workers=1)
    f = out / "train_sel_e1.bin"
    b = bytearray(f.read_bytes())
    b[0] ^= 1
    f.write_bytes(bytes(b))
    with pytest.raises(SystemExit, match="sel token files changed"):
        mround.check_mecha_data(load_meta(out), out)


def test_a_pool_without_its_frozen_layout_is_refused(tmp_path):   # 12.2 "Pool layout" (protocol lane's check)
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    f2 = {"pool_batch": 128}
    assert mecha.check_pool_record(pool, f2, "s" * 64)["layout"]["batch"] == 128
    rec = json.loads((pool / "pool_record.json").read_text())
    for change in ({"batch": 64}, {"refill": False}, {"unseen": False}, {"max_total_tokens": 4096},
                   {"temperature": 0.9}, {"sampler_sha256": "t" * 64}, {"batch": 128.0}):
        (pool / "pool_record.json").write_text(json.dumps({**rec, "layout": {**rec["layout"], **change}}))
        with pytest.raises(ValueError, match="not the frozen one"):
            mecha.check_pool_record(pool, f2, "s" * 64)
    (pool / "pool_record.json").write_text(json.dumps(rec))
    with pytest.raises(ValueError, match="not the frozen one"):
        mecha.check_pool_record(pool, f2, "u" * 64)                    # another sampler code
    idx = pool / "samples" / "index.jsonl"
    good_idx = idx.read_text()
    for change in ({"batch": 64}, {"refill": False}, {"temperature": 0.7}, {"top_k": 50}, {"unseen": False},
                   {"prompt_id": "p1"}):                               # the sampler's own rows (audit L-a)
        rows = [json.loads(x) for x in good_idx.splitlines()]
        rows[2].update(change)
        idx.write_text("".join(json.dumps(r) + "\n" for r in rows))
        (pool / "pool_record.json").write_text(json.dumps({**rec, "index_sha256": mround.file_sha256(idx)}))
        with pytest.raises(ValueError, match="not sampled with the frozen layout"):
            mecha.check_pool_record(pool, f2, "s" * 64)
    idx.write_text(good_idx)
    (pool / "pool_record.json").write_text(json.dumps(rec))
    (pool / "pool_record.json").unlink()
    with pytest.raises(ValueError, match="no pool_record.json"):
        mecha.check_pool_record(pool, f2, "s" * 64)
    with pytest.raises(ValueError, match="pool_record.json .* missing or changed"):
        mround.verify_round_commit(commit, repo)
    (pool / "pool_record.json").write_text(json.dumps({**rec, "n": 7}))
    with pytest.raises(ValueError, match="pool_record.json .* missing or changed"):
        mround.verify_round_commit(commit, repo)


def test_a_pools_rows_must_hold_exactly_the_schemes_seeds(tmp_path):   # audit (as stage05.verify_run)
    from mtmodel import mround
    repo, pool, kept, commit = _round(tmp_path)
    idx = pool / "samples" / "index.jsonl"
    rows = [json.loads(x) for x in idx.read_text().splitlines()]
    for i, r in enumerate(rows):
        r["seed"] = 300_010_000 + i
    idx.write_text("".join(json.dumps(r) + "\n" for r in rows))
    rec = json.loads((pool / "pool_record.json").read_text())
    rec.update(index_sha256=mround.file_sha256(idx), seeds=[300_010_000, 300_010_005])
    (pool / "pool_record.json").write_text(json.dumps(rec))
    f2 = {"pool_batch": 128}
    assert mecha.check_pool_record(pool, f2, "s" * 64, (300_010_000, 300_010_005))
    for want in ((300_010_001, 300_010_006), (300_010_000, 300_010_006)):
        with pytest.raises(ValueError, match="seeds are not exactly"):
            mecha.check_pool_record(pool, f2, "s" * 64, want)
