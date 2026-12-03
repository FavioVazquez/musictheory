"""CPU end-to-end: tokenizer -> prepare -> train (interrupt + resume) -> sample. No GPU needed."""

import json
from pathlib import Path

import numpy as np
import pytest
import torch

from mtmodel.corpus import iter_records
from mtmodel.prepare import prepare
from mtmodel.sample import filter_logits, sample
from mtmodel.tokenizer import MusicTokenizer, save_tokenizer, train_tokenizer
from mtmodel.data import Mixture, load_meta, parse_mix
from mtmodel.model import GPT, GPTConfig, doc_block_mask, doc_ids
from mtmodel.train import TrainConfig, build_parser, lr_mult, train, warmup_of
from mtmodel.train import main as train_main

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"


@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("data")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    tok = train_tokenizer(texts, 300)
    save_tokenizer(tok, d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    return d


def overrides(run, data, **kw):
    o = dict(run=str(run), data=str(data), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
             micro_batch=4, grad_accum=2, max_steps=8, warmup_steps=2, decay_frac=0.25, eval_interval=4,
             eval_iters=2, log_interval=2, device="cpu", compile=False, dropout=0.0)
    o.update(kw)
    return o


def test_lr_schedule_wsd():
    c = TrainConfig(max_steps=100, warmup_steps=10, decay_frac=0.2, min_lr_frac=0.0)
    assert lr_mult(0, c) == pytest.approx(0.1)
    assert lr_mult(9, c) == 1.0 and lr_mult(50, c) == 1.0 and lr_mult(79, c) == 1.0
    assert lr_mult(80, c) == 1.0 and lr_mult(90, c) == pytest.approx(0.5) and lr_mult(99, c) == pytest.approx(0.05)


def test_parser_only_keeps_given_flags():
    a = vars(build_parser().parse_args(["--run", "r", "--max-steps", "5", "--no-compile"]))
    assert a == {"run": "r", "max_steps": 5, "compile": False, "fresh": False}


@pytest.mark.parametrize("optimizer", ["adamw", "muon"])
def test_resume_matches_uninterrupted(tmp_path, data_dir, optimizer):
    straight = train(overrides(tmp_path / "a", data_dir, optimizer=optimizer))
    assert straight["status"] == "complete" and straight["step"] == 8

    first = train(overrides(tmp_path / "b", data_dir, optimizer=optimizer), on_step=lambda s: s == 3)
    assert first["status"] == "interrupted" and first["step"] == 3
    second = train(overrides(tmp_path / "b", data_dir, optimizer=optimizer))
    assert second["status"] == "complete" and second["step"] == 8

    a = torch.load(tmp_path / "a" / "ckpt" / "latest.pt", weights_only=False)
    b = torch.load(tmp_path / "b" / "ckpt" / "latest.pt", weights_only=False)
    for k in a["model"]:
        assert torch.allclose(a["model"][k], b["model"][k], atol=1e-6), k
    sessions = [json.loads(x) for x in open(tmp_path / "b" / "sessions.jsonl")]
    assert [s["event"] for s in sessions] == ["start", "end", "resume", "end"]
    metrics = [json.loads(x) for x in open(tmp_path / "b" / "metrics.jsonl")]
    assert any("val_bpb" in m for m in metrics) and (tmp_path / "b" / "ckpt" / "best.pt").exists()
    assert not list((tmp_path / "b" / "ckpt").glob("*.tmp"))


def test_resume_refuses_arch_change(tmp_path, data_dir):
    train(overrides(tmp_path / "c", data_dir, max_steps=2))
    with pytest.raises(SystemExit):
        train(overrides(tmp_path / "c", data_dir, max_steps=4, n_embd=64))
    with pytest.raises(SystemExit):
        train(overrides(tmp_path / "c", data_dir, max_steps=4), fresh=True)
    assert train(overrides(tmp_path / "c", data_dir, max_steps=4))["step"] == 4  # schedule extension is allowed


def test_sample_writes_architecture_format(tmp_path, data_dir):
    run = tmp_path / "s"
    train(overrides(run, data_dir, max_steps=4))
    prompts = tmp_path / "prompts.jsonl"
    prompts.write_text(json.dumps({"prompt_id": "p1", "mode": "abc", "text": "X:1\nM:4/4\n"}) + "\n")
    rows = sample(str(run), "latest", str(prompts), n=3, temperatures=[0.8, 1.0], max_new_tokens=40, batch=2,
                  device="cpu")
    assert len(rows) == 6
    index = [json.loads(x) for x in open(run / "samples" / "index.jsonl")]
    assert index == rows
    for r in index:
        assert {"sample_id", "checkpoint", "arm", "prompt_id", "temperature", "seed"} <= set(r)
        text = (run / "samples" / f"{r['sample_id']}.abc").read_text()
        assert text.startswith("X:1\nM:4/4\n")
        assert "<abc>" not in text and "<eos>" not in text
    # same seed, same settings -> same sample (independent of batch layout); move the first output aside, since
    # re-running into the same samples/ dir resumes and skips existing sample_ids
    first = next(r for r in rows if r["temperature"] == 0.8 and r["seed"] == 0)
    kept = (run / "samples" / f"{first['sample_id']}.abc").read_text()
    (run / "samples" / "index.jsonl").unlink()
    again = sample(str(run), "latest", str(prompts), n=1, temperatures=[0.8], max_new_tokens=40, batch=1,
                   device="cpu")
    assert again[0]["sample_id"] == first["sample_id"]
    assert (run / "samples" / f"{again[0]['sample_id']}.abc").read_text() == kept


def test_sample_ids_differ_across_training_seeds(tmp_path, data_dir):
    # two training seeds, same step count, same sampling seed, one shared samples dir: no collision, no skipped seed
    for ts in (0, 1):
        train(overrides(tmp_path / f"m{ts}", data_dir, max_steps=2, seed=ts))
    out = tmp_path / "pool"
    rows = []
    for ts in (0, 1):
        rows += sample(str(out), str(tmp_path / f"m{ts}" / "ckpt" / "latest.pt"), None, n=2, temperatures=[1.0],
                       max_new_tokens=8, batch=2, device="cpu", arm="A")
    assert len(rows) == 4 and len({r["sample_id"] for r in rows}) == 4
    assert sorted({r["train_seed"] for r in rows}) == [0, 1]
    assert all(f"-ts{r['train_seed']}-" in r["sample_id"] for r in rows)
    assert len((out / "samples" / "index.jsonl").read_text().splitlines()) == 4


def test_sample_slides_past_block_size(tmp_path, data_dir):
    run = tmp_path / "w"
    train(overrides(run, data_dir, max_steps=2))
    rows = sample(str(run), "latest", None, n=2, temperatures=[1.0], max_new_tokens=100, batch=2, device="cpu")
    assert all(r["n_new_tokens"] <= 100 for r in rows) and all(r["prompt_id"] is None for r in rows)
    assert all((run / "samples" / f"{r['sample_id']}.abc").read_text().startswith("X:1\n") for r in rows)


def test_filter_logits():
    x = torch.tensor([[1.0, 3.0, 2.0, 0.0]])
    assert torch.isinf(filter_logits(x, 2, 1.0)).tolist() == [[True, False, False, True]]
    kept = ~torch.isinf(filter_logits(x, 0, 0.5))
    assert kept.tolist() == [[False, True, False, False]]
    # min-p 0.3: p = softmax([1,3,2,0]) = [.087,.644,.237,.032]; keep p >= 0.3*0.644 = 0.193
    assert (~torch.isinf(filter_logits(x, 0, 1.0, 0.3))).tolist() == [[False, True, True, False]]


def test_mixture_weights_and_variants(data_dir):
    meta = load_meta(data_dir)
    assert parse_mix("natural") is None and parse_mix("abc=0.3, general=0.7") == {"abc": 0.3, "general": 0.7}
    nat = Mixture(data_dir, meta, "train", "natural")
    n_abc, n_txt = nat.tokens("abc"), nat.tokens("music_prose")
    assert nat.weights["abc"] == pytest.approx(n_abc / (n_abc + n_txt))
    m = Mixture(data_dir, meta, "train", "abc=0.3,music_prose=0.2,general=0.5")  # no general stream: renormalized
    assert m.weights == pytest.approx({"abc": 0.6, "music_prose": 0.4})
    vs = m.streams["abc"]
    assert len(vs) == 3 and m.variant("abc", 0) is vs[0] and m.variant("abc", len(vs[0]) * 1.5) is vs[1]
    assert m.variant("abc", len(vs[0]) * 3.2) is vs[0]  # epochs cycle through the variants
    x1, _ = m.batch(np.random.default_rng(1), 8, 16, "cpu", 0)
    x2, _ = m.batch(np.random.default_rng(1), 8, 16, "cpu", 0)
    assert torch.equal(x1, x2)
    with pytest.raises(ValueError):
        Mixture(data_dir, meta, "train", "general=1")


def test_epochs_set_max_steps_and_warmup(tmp_path, data_dir):
    r = train(overrides(tmp_path / "e", data_dir, epochs=2.0, mix="abc=0.5,music_prose=0.5", max_steps=999,
                        warmup_frac=0.1, eval_interval=1000))
    cfg = json.loads((tmp_path / "e" / "config.json").read_text())
    tokens_per_step = 4 * 32 * 2
    n_abc = load_meta(data_dir)["streams"]["abc"]["train"]["tokens"][0]
    assert cfg["max_steps"] == r["step"] == -(-2 * n_abc // (0.5 * tokens_per_step))
    assert cfg["epochs_per_stream"]["abc"] == pytest.approx(2.0, rel=0.05)
    assert cfg["warmup_steps"] == int(cfg["max_steps"] * 0.1)
    assert warmup_of(TrainConfig(max_steps=100, warmup_frac=0.02)) == 2


def test_doc_mask_isolates_documents():
    torch.manual_seed(0)
    m = GPT(GPTConfig(vocab_size=50, block_size=32, n_layer=2, n_head=2, n_embd=32)).eval()
    eos = 1
    a = torch.tensor([[5, 6, 7, eos]])
    b = torch.tensor([[8, 9, 10, 11, 12]])
    x = torch.cat([a, b], dim=1)
    assert doc_ids(x, eos).tolist() == [[0, 0, 0, 0, 1, 1, 1, 1, 1]]
    with torch.no_grad():
        packed, _ = m(x, x, block_mask=doc_block_mask(x, eos))
        alone, _ = m(b, b)
        causal, _ = m(x, x)
    assert torch.allclose(packed[0, 4:], alone[0], atol=1e-4)  # RoPE is relative, so the offset does not matter
    assert not torch.allclose(causal[0, 4:], alone[0], atol=1e-4)


def test_doc_mask_training_runs(tmp_path, data_dir):
    r = train(overrides(tmp_path / "dm", data_dir, attn_mask="doc", max_steps=2))
    assert r["status"] == "complete"


def test_config_file(tmp_path, data_dir):
    cfgf = tmp_path / "c.json"
    o = overrides(tmp_path / "cf", data_dir, max_steps=3)
    o.pop("run")
    cfgf.write_text(json.dumps({"_comment": "test", **o}))
    train_main(["--config", str(cfgf), "--run", str(tmp_path / "cf"), "--max-steps", "2"])
    saved = json.loads((tmp_path / "cf" / "config.json").read_text())
    assert saved["config"]["max_steps"] == 2 and saved["config"]["preset"] == "tiny"
    cfgf.write_text(json.dumps({"no_such_key": 1}))
    with pytest.raises(SystemExit):
        train_main(["--config", str(cfgf), "--run", str(tmp_path / "x")])


def test_eval_fields_prompt_formats_counts_and_resume(tmp_path, data_dir):
    run = tmp_path / "ev"
    train(overrides(run, data_dir, max_steps=4, seed=2))
    prompts = tmp_path / "B.jsonl"
    prompts.write_text("".join(json.dumps(r) + "\n" for r in [
        {"prompt_id": "B-march-01", "source_id": "toy:x", "prompt_bars": 4, "category": "march",
         "abc": "X:1\nM:2/4\nL:1/8\nK:G\nV:1\n[V:1]GGAB|\n"},
        {"prompt_id": "B-hornpipe-01", "source_id": "toy:y", "prompt_bars": 4, "category": "hornpipe/reel",
         "abc": "X:1\nM:4/4\nL:1/8\nK:D\nV:1\n[V:1]DFAd|\n"}]))
    rows = sample(str(run), "best", str(prompts), None, [1.0], n_total=5, max_new_tokens=8, batch=4, device="cpu",
                  arm="B")
    assert len(rows) == 5 and [r["prompt_id"] for r in sorted(rows, key=lambda r: r["seed"])] == \
        ["B-march-01", "B-hornpipe-01"] * 2 + ["B-march-01"]
    r = rows[0]
    assert r["train_seed"] == 2 and r["prompt_bars"] == 4 and r["prompt_category"] in ("march", "hornpipe/reel")
    assert r["checkpoint_name"] == "best" and r["checkpoint_select_metric"] == "abc" and r["checkpoint_best_val"]
    again = sample(str(run), "best", str(prompts), None, [1.0], n_total=5, max_new_tokens=8, batch=4,
                   device="cpu", arm="B")
    assert again == []  # resume: nothing left to do
    assert len(open(run / "samples" / "index.jsonl").readlines()) == 5
    bad = tmp_path / "bad.jsonl"
    bad.write_text(json.dumps({"prompt_id": "x", "abc": "X:1\nT:Title\nK:C\n[V:1]C|\n"}) + "\n")
    from mtmodel.corpus import LeakageError
    with pytest.raises(LeakageError):
        sample(str(run), "best", str(bad), 1, [1.0], max_new_tokens=4, batch=4, device="cpu")
    uncond = sample(str(tmp_path / "pool-C"), str(run / "ckpt" / "latest.pt"), None, None, [0.8, 1.5], n_total=3,
                    min_p=0.05, max_new_tokens=6, batch=4, device="cpu", arm="C")  # a pool of its own
    assert len(uncond) == 6 and all(u["prompt_bars"] is None and u["prompt_category"] is None for u in uncond)
    assert all(u["min_p"] == 0.05 and u["max_total_tokens"] == 2048 for u in uncond)


def test_keep_fracs_checkpoints(tmp_path, data_dir):
    run = tmp_path / "kf"
    train(overrides(run, data_dir, max_steps=10, keep_fracs="0.1,0.3"))
    assert (run / "ckpt" / "frac_0.10.pt").exists() and (run / "ckpt" / "frac_0.30.pt").exists()
    assert torch.load(run / "ckpt" / "frac_0.30.pt", weights_only=False)["step"] == 3


def test_prereg_freeze_guard(tmp_path):
    import subprocess
    from mtmodel.train import check_prereg_frozen
    repo = tmp_path / "repo"
    (repo / "data" / "build" / "v1").mkdir(parents=True)
    (repo / "data" / "build" / "v1" / "train.jsonl").write_text("")
    meta = {"inputs": {"train": [{"path": str(repo / "data/build/v1/train.jsonl")}], "val": []}}
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta)  # nothing frozen yet
    (repo / "docs").mkdir()
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (repo / "docs" / f).write_text("frozen\n")
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta)  # present but not committed
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git + ["add", "docs"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "freeze"], check=True)
    assert check_prereg_frozen(meta) == str(repo.resolve())
    (repo / "docs" / "prereg.json").write_text("edited\n")
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta)  # changed after the freeze
    assert check_prereg_frozen({"inputs": {"train": [{"path": str(TOY)}], "val": []}}) is None  # toy data: no gate


def test_prereg_freeze_on_main_reaches_lane_worktree(tmp_path):
    # the data build lives in a lane worktree whose branch lacks the director's freeze commit on main
    import subprocess
    from mtmodel.train import check_prereg_frozen
    repo, lane = tmp_path / "repo", tmp_path / "lane"
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git + ["init", "-q", "-b", "main", str(repo)], check=True)
    (repo / "README").write_text("x\n")
    subprocess.run(git + ["-C", str(repo), "add", "README"], check=True)
    subprocess.run(git + ["-C", str(repo), "commit", "-q", "-m", "init"], check=True)
    subprocess.run(git + ["-C", str(repo), "worktree", "add", "-q", "-b", "lane", str(lane)], check=True)
    (lane / "data" / "build" / "v1").mkdir(parents=True)
    (lane / "data" / "build" / "v1" / "train.jsonl").write_text("")
    meta = {"inputs": {"train": [{"path": str(lane / "data/build/v1/train.jsonl")}], "val": []}}
    with pytest.raises(SystemExit, match="not committed on main"):
        check_prereg_frozen(meta)
    (repo / "docs").mkdir()
    (repo / "docs" / "prereg.json").write_text("frozen\n")
    subprocess.run(git + ["-C", str(repo), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(repo), "commit", "-q", "-m", "half"], check=True)
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta)  # only one of the two files on main
    (repo / "docs" / "PREREGISTRATION.md").write_text("frozen\n")
    subprocess.run(git + ["-C", str(repo), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(repo), "commit", "-q", "-m", "freeze"], check=True)
    assert check_prereg_frozen(meta).startswith(f"{lane.resolve()} (main ")
    (lane / "docs").mkdir()
    (lane / "docs" / "prereg.json").write_text("edited in the lane\n")
    with pytest.raises(SystemExit):
        check_prereg_frozen(meta)  # an untracked copy in the worktree is refused, not overridden by main


def test_gumbel_noise_samples_the_softmax():
    from mtmodel.sample import _mix32, gumbel_noise
    logits = torch.tensor([1.0, 3.0, 2.0, 0.0], dtype=torch.float64)
    p = torch.softmax(logits, 0)
    vh = _mix32(torch.arange(4, dtype=torch.int64))
    seeds = torch.arange(40000, dtype=torch.int64)
    for step in (0, 7):
        draws = (logits[None, :] + gumbel_noise(seeds, step, vh)).argmax(1)
        freq = torch.bincount(draws, minlength=4).double() / len(seeds)
        assert torch.allclose(freq, p, atol=0.01), (step, freq, p)
    a = (logits + gumbel_noise(seeds, 0, vh)).argmax(1)
    b = (logits + gumbel_noise(seeds, 1, vh)).argmax(1)
    assert (a == b).double().mean() < 0.6  # steps draw fresh noise (agreement by chance ~ sum p^2 = 0.47)


def _pin_fixture(tmp_path):
    """Two data builds (old, new) whose train.jsonl is byte-identical and whose text differs; a data dir built from old."""
    import hashlib
    from mtmodel.corpus import input_record
    builds = {}
    for v, text in (("v1", "old prose\n"), ("v2", "new prose\n")):
        d = tmp_path / "repo" / "data" / "build" / v
        d.mkdir(parents=True)
        (d / "train.jsonl").write_text("same scores\n")
        (d / "text_train.jsonl").write_text(text)
        files = {k: {"sha256": hashlib.sha256((d / k).read_bytes()).hexdigest(), "bytes": (d / k).stat().st_size}
                 for k in ("train.jsonl", "text_train.jsonl")}
        (d / "manifest.json").write_text(json.dumps({"version": v, "files": files}))
        builds[v] = (d, hashlib.sha256((d / "manifest.json").read_bytes()).hexdigest())
    d1 = builds["v1"][0]
    meta = {"inputs": {"train": [input_record(d1 / "train.jsonl")], "val": []},
            "tokenizer": {"meta": {"inputs": [input_record(d1 / "train.jsonl")]}}}
    data = tmp_path / "runs" / "v1-main1909-scores"
    data.mkdir(parents=True)
    return builds, meta, data


def _equivalence(data, man_path, man_sha, version="v2"):
    rec = {f"{version}_manifest": str(man_path), f"{version}_manifest_sha256": man_sha, "inputs": []}
    (data / f"manifest_{version}_equivalence.json").write_text(json.dumps(rec))


def test_data_pin_direct_and_refusals(tmp_path):
    from mtmodel.train import check_data_pinned
    builds, meta, data = _pin_fixture(tmp_path)
    v1sha, v2sha = builds["v1"][1], builds["v2"][1]
    got = check_data_pinned(meta, data, [("docs/prereg.json", {"data_build": {"manifest_sha256": v1sha}})])
    assert got["route"] == "pinned" and got["inputs"] == 2
    assert check_data_pinned(meta, data, []) is None  # no data/build inputs: no gate (toy data)
    with pytest.raises(SystemExit, match="no equivalence record"):
        check_data_pinned(meta, data, [("p", {"data_build": {"manifest_sha256": v2sha}})])
    with pytest.raises(SystemExit, match="no data_build.manifest_sha256"):
        check_data_pinned(meta, data, [("p", {"data_build": {}})])
    with pytest.raises(SystemExit, match="different data builds"):
        check_data_pinned(meta, data, [("a", {"data_build": {"manifest_sha256": v1sha}}),
                                       ("b", {"data_build": {"manifest_sha256": v2sha}})])


def test_data_pin_equivalence_record(tmp_path):
    from mtmodel.train import check_data_pinned
    builds, meta, data = _pin_fixture(tmp_path)
    (d2, v2sha) = builds["v2"]
    pre = [("main:docs/prereg.json", {"data_build": {"manifest_sha256": v2sha}})]
    _equivalence(data, d2 / "manifest.json", v2sha)
    got = check_data_pinned(meta, data, pre)
    assert got["route"] == "equivalence" and got["pinned_manifest"] == str(d2 / "manifest.json")
    # a record for the wrong manifest does not count
    (data / "manifest_v2_equivalence.json").unlink()
    _equivalence(data, d2 / "manifest.json", "0" * 64)
    with pytest.raises(SystemExit, match="no equivalence record"):
        check_data_pinned(meta, data, pre)
    # the record names the pinned manifest, but an input differs there (text changed between builds)
    (data / "manifest_v2_equivalence.json").unlink()
    _equivalence(data, d2 / "manifest.json", v2sha)
    meta_text = json.loads(json.dumps(meta))
    from mtmodel.corpus import input_record
    meta_text["inputs"]["train"].append(input_record(builds["v1"][0] / "text_train.jsonl"))
    with pytest.raises(SystemExit, match="not byte-identical.*text_train.jsonl"):
        check_data_pinned(meta_text, data, pre)
    # the record's "identical" claims are not trusted: a pinned manifest edited after the fact no longer hashes
    m = json.loads((d2 / "manifest.json").read_text())
    m["note"] = "edited"
    (d2 / "manifest.json").write_text(json.dumps(m))
    with pytest.raises(SystemExit, match="no longer hashes"):
        check_data_pinned(meta, data, pre)


def test_frozen_prereg_on_main_feeds_data_pin(tmp_path):
    import subprocess
    from mtmodel.train import check_data_pinned, check_prereg_frozen
    builds, meta, data = _pin_fixture(tmp_path)
    repo = tmp_path / "repo"
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(repo)]
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    subprocess.run(git + ["add", "data"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "data"], check=True)
    lane = tmp_path / "lane"
    subprocess.run(git + ["worktree", "add", "-q", "-b", "lane", str(lane)], check=True)
    (repo / "docs").mkdir()
    (repo / "docs" / "prereg.json").write_text(json.dumps({"data_build": {"manifest_sha256": builds["v2"][1]}}))
    (repo / "docs" / "PREREGISTRATION.md").write_text("frozen\n")
    subprocess.run(git + ["add", "docs"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "freeze"], check=True)
    # the data dir's inputs live in the lane worktree (which has no docs/): the freeze on main is read from git
    lane_meta = json.loads(json.dumps(meta).replace(str(repo), str(lane)))
    preregs: list = []
    assert check_prereg_frozen(lane_meta, preregs=preregs).startswith(f"{lane.resolve()} (main ")
    assert preregs[0][1]["data_build"]["manifest_sha256"] == builds["v2"][1]
    with pytest.raises(SystemExit, match="pins"):
        check_data_pinned(lane_meta, data, preregs)  # built from v1, prereg pins v2, no record
    _equivalence(data, builds["v2"][0] / "manifest.json", builds["v2"][1])
    assert check_data_pinned(lane_meta, data, preregs)["route"] == "equivalence"


def test_record_equivalence_script_feeds_data_pin(tmp_path):
    import subprocess, sys
    from mtmodel.train import check_data_pinned
    builds, meta, data = _pin_fixture(tmp_path)
    (data / "meta.json").write_text(json.dumps(meta))
    script = Path(__file__).parents[1] / "scripts" / "record_equivalence.py"
    d2, v2sha = builds["v2"]
    r = subprocess.run([sys.executable, "-I", str(script), str(d2 / "manifest.json"), str(data)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert check_data_pinned(meta, data, [("p", {"data_build": {"manifest_sha256": v2sha}})])["route"] == "equivalence"
    meta["inputs"]["train"][0]["sha256"] = "0" * 64  # an input that is not in v2 byte-for-byte: no record written
    (data / "meta.json").write_text(json.dumps(meta))
    (data / "manifest_v2_equivalence.json").unlink()
    r = subprocess.run([sys.executable, "-I", str(script), str(d2 / "manifest.json"), str(data)], capture_output=True, text=True)
    assert r.returncode == 1 and "NOT equivalent" in r.stderr and not (data / "manifest_v2_equivalence.json").exists()


def _budget_overrides(run, data, **kw):
    """Token-budget mode on the toy data: ~20 steps for the 1x budget (tpp chosen from the toy model's params)."""
    from mtmodel.model import build_model
    o = overrides(run, data, **kw)
    for k in ("max_steps", "warmup_steps"):
        o.pop(k)
    meta = load_meta(data)
    w = Mixture(data, meta, "train", o.get("mix", "natural"), 32).weights["abc"]
    n = build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=meta["tokenizer"]["vocab_size"],
                    block_size=32).num_params()
    tps = o["micro_batch"] * o["block_size"] * o["grad_accum"]
    o.update(budget_tpp=20 * tps / n, budget_ref_abc_weight=w, warmup_ref_frac=0.1, decay_frac=0.2, keep_fracs="",
             eval_interval=5)
    o.update(kw)
    return o


def test_budget_plan_arithmetic():
    from mtmodel.train import budget_plan
    c = TrainConfig(budget_tpp=20, budget_mult=1, decay_frac=0.2, warmup_ref_frac=0.02, branch_mults="0.5,1,2")
    p = budget_plan(c, 33_600_000, 262_144, 0.3)
    assert p["ref_tokens"] == pytest.approx(672e6) and p["warmup_steps"] == round(0.02 * 672e6 / 262_144)
    br = {b["mult"]: b for b in p["branches"]}
    assert br[2.0]["max_steps"] == round(2 * 672e6 / 262_144) and p["max_steps"] == br[2.0]["branch_step"]
    assert all(b["branch_step"] == int(b["max_steps"] * 0.8) for b in br.values())
    # score-only control (abc weight 1): same score tokens as the main mix at 0.3
    ctrl = budget_plan(TrainConfig(budget_tpp=20, budget_mult=2), 33_600_000, 262_144, 1.0)
    main = budget_plan(TrainConfig(budget_tpp=20, budget_mult=2), 33_600_000, 262_144, 0.3)
    assert ctrl["max_steps"] * 1.0 == pytest.approx(main["max_steps"] * 0.3, abs=1)


def test_branched_cooldown_matches_straight_run(tmp_path, data_dir):
    straight = train(_budget_overrides(tmp_path / "straight", data_dir, budget_mult=1.0))
    cfg = json.loads((tmp_path / "straight" / "config.json").read_text())
    assert straight["status"] == "complete" and straight["step"] == cfg["max_steps"] >= 15

    # stable run, interrupted once before its first branch point (branch points survive a resume)
    st = tmp_path / "stable"
    first = train(_budget_overrides(st, data_dir, branch_mults="0.5,1"), on_step=lambda s: s == 3)
    assert first["status"] == "interrupted"
    stable = train(_budget_overrides(st, data_dir, branch_mults="0.5,1"))
    scfg = json.loads((st / "config.json").read_text())
    br = {b["mult"]: b for b in scfg["branches"]}
    assert stable["status"] == "complete" and stable["step"] == br[1.0]["branch_step"] == int(cfg["max_steps"] * 0.8)
    assert br[1.0]["max_steps"] == cfg["max_steps"] and scfg["warmup_steps"] == cfg["warmup_steps"]
    for b in br.values():
        assert (st / "ckpt" / f"step_{b['branch_step']:07d}.pt").exists()

    init = st / "ckpt" / f"step_{br[1.0]['branch_step']:07d}.pt"
    branch = train(_budget_overrides(tmp_path / "branch", data_dir, budget_mult=1.0, init_from=str(init)))
    assert branch["status"] == "complete" and branch["step"] == cfg["max_steps"]
    a = torch.load(tmp_path / "straight" / "ckpt" / "latest.pt", weights_only=False)
    b = torch.load(tmp_path / "branch" / "ckpt" / "latest.pt", weights_only=False)
    for k in a["model"]:
        assert torch.equal(a["model"][k], b["model"][k]), k
    bcfg = json.loads((tmp_path / "branch" / "config.json").read_text())
    assert bcfg["init_from"]["step"] == br[1.0]["branch_step"] and (tmp_path / "branch" / "ckpt" / "best.pt").exists()
    sessions = [json.loads(x)["event"] for x in open(tmp_path / "branch" / "sessions.jsonl")]
    assert sessions[0] == "branch"

    # refusals: the wrong branch point, a changed recipe, a non-stable checkpoint, length flags in budget mode
    half = st / "ckpt" / f"step_{br[0.5]['branch_step']:07d}.pt"
    with pytest.raises(SystemExit, match="cooldown starts at step"):
        train(_budget_overrides(tmp_path / "wrong", data_dir, budget_mult=1.0, init_from=str(half)))
    with pytest.raises(SystemExit, match="differs from this branch"):
        train(_budget_overrides(tmp_path / "lr", data_dir, budget_mult=1.0, init_from=str(init), lr=1e-3))
    with pytest.raises(SystemExit, match="not from a stable run"):
        train(_budget_overrides(tmp_path / "ns", data_dir, budget_mult=1.0,
                                init_from=str(tmp_path / "straight" / "ckpt" / "latest.pt")))
    with pytest.raises(SystemExit, match="drop"):
        train({**_budget_overrides(tmp_path / "ms", data_dir), "max_steps": 5})
    # the half-budget branch also completes from its own branch point
    hb = train(_budget_overrides(tmp_path / "half", data_dir, budget_mult=0.5, init_from=str(half)))
    assert hb["step"] == br[0.5]["max_steps"]


def test_v2_prereg_dir_is_its_own_gate(tmp_path):
    """A v2 config (prereg_dir docs/v2) never trains under phase one's freeze, which pins the same v1.4.2 build."""
    import subprocess
    from mtmodel.train import check_prereg_frozen
    repo = tmp_path / "repo"
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    (repo / "data" / "build" / "v1.4.2").mkdir(parents=True)
    (repo / "data" / "build" / "v1.4.2" / "train.jsonl").write_text("")
    meta = {"inputs": {"train": [{"path": str(repo / "data/build/v1.4.2/train.jsonl")}], "val": []}}
    (repo / "docs").mkdir()
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (repo / "docs" / f).write_text('{"phase": 1}\n')
    subprocess.run(git + ["add", "docs"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "phase one freeze"], check=True)
    assert check_prereg_frozen(meta) == str(repo.resolve())
    with pytest.raises(SystemExit, match="docs/v2/prereg.json"):
        check_prereg_frozen(meta, prereg_dir="docs/v2")
    (repo / "docs" / "v2").mkdir()
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (repo / "docs" / "v2" / f).write_text('{"phase": 2}\n')
    subprocess.run(git + ["add", "docs/v2"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "v2 freeze"], check=True)
    pre: list = []
    assert check_prereg_frozen(meta, preregs=pre, prereg_dir="docs/v2") == str(repo.resolve())
    assert pre[0][0].endswith("docs/v2/prereg.json") and pre[0][1] == {"phase": 2}


def test_data_pin_accepts_any_build_a_v2_prereg_lists(tmp_path):
    from mtmodel.train import check_data_pinned, prereg_pins
    builds, meta, data = _pin_fixture(tmp_path)
    v1sha, v2sha = builds["v1"][1], builds["v2"][1]
    pre = {"data_build": {"manifest_sha256": v2sha}, "data_builds": [{"name": "v1", "manifest_sha256": v1sha}]}
    assert prereg_pins(pre) == [v2sha, v1sha]
    got = check_data_pinned(meta, data, [("docs/v2/prereg.json", pre)])
    assert got["route"] == "pinned" and got["manifest_sha256"] == v1sha
    got = check_data_pinned(meta, data, [("p", {"data_builds": [{"manifest_sha256": v1sha}]})])
    assert got["manifest_sha256"] == v1sha
    with pytest.raises(SystemExit, match="no equivalence record"):
        check_data_pinned(meta, data, [("p", {"data_builds": [{"manifest_sha256": v2sha}]})])


def test_sample_unseen_flag_on_every_row(tmp_path, data_dir):
    run = tmp_path / "u"
    train(overrides(run, data_dir, max_steps=2))
    rows = sample(str(run), "latest", None, n_total=3, max_new_tokens=8, batch=2, device="cpu", unseen=True)
    index = [json.loads(x) for x in open(run / "samples" / "index.jsonl")]
    assert len(index) == 3 and all(r["unseen"] is True for r in index) and index == rows
    with pytest.raises(SystemExit, match="unseen"):  # never a pool with both kinds of rows
        sample(str(run), "latest", None, n_total=4, max_new_tokens=8, batch=2, device="cpu")
    seen = tmp_path / "v"
    train(overrides(seen, data_dir, max_steps=2))
    assert all("unseen" not in r for r in sample(str(seen), "latest", None, n_total=2, max_new_tokens=8,
                                                  device="cpu"))
    from mtmodel.sample import main as sample_main
    sample_main(["--run", str(run), "--checkpoint", "latest", "--n-total", "3", "--max-new-tokens", "8",
                 "--device", "cpu", "--unseen", "--batch", "2"])   # the finished pool: nothing to add
    assert sum(1 for x in open(run / "samples" / "index.jsonl") if json.loads(x)["unseen"]) == 3


def test_unseen_mark_inside_every_sample_file(tmp_path, data_dir):
    """mt-sample --unseen also writes "%unseen v2-prereg-0.6 <run id>" as the first line of each sample file, so the mark
    travels with any copy (director 2026-11-25, closing the studio's gap); the rest of the file is the sample unchanged."""
    import shutil
    from mtmodel.corpus import UNSEEN_MARK, strip_unseen_mark, unseen_mark_line
    run = tmp_path / "pool-u"
    train(overrides(run, data_dir, max_steps=2))
    twin = tmp_path / "pool-s"  # the same checkpoint, sampled without --unseen
    shutil.copytree(run, twin)
    sample(str(run), "latest", None, n_total=3, max_new_tokens=8, batch=2, device="cpu", unseen=True)
    sample(str(twin), "latest", None, n_total=3, max_new_tokens=8, batch=2, device="cpu")
    files = sorted((run / "samples").glob("*.abc"))
    assert len(files) == 3
    for f in files:
        text = f.read_text()
        assert text.splitlines()[0] == "%unseen v2-prereg-0.6 pool-u" and text.startswith(UNSEEN_MARK + " ")
        assert text.splitlines()[1].startswith("X:1")
        plain = (twin / "samples" / f.name).read_text()
        assert UNSEEN_MARK not in plain and strip_unseen_mark(text) == plain  # same sample, mark aside
    assert strip_unseen_mark("X:1\n%unseen v2-prereg-0.6 x\n") == "X:1\n%unseen v2-prereg-0.6 x\n"  # first line only
    with pytest.raises(ValueError):
        unseen_mark_line("a\nb")
    from mtmodel.score import read_items  # the NLL scorer never sees the mark
    assert [it["text"] for it in read_items(str(run))] == [(twin / "samples" / f.name).read_text() for f in files]


def test_prereg_gate_reads_the_effective_protocol(tmp_path):
    """v2 pins arrive by amendment (Amendment 6): the gate passes on prereg.json overlaid with the amendments.json from
    the same place (main, or a worktree where it must be committed unchanged), as eval's protocol.effective."""
    import subprocess
    from mtmodel.train import check_prereg_frozen, prereg_pins
    repo, lane = tmp_path / "repo", tmp_path / "lane"
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(git + ["init", "-q", "-b", "main", str(repo)], check=True)
    (repo / "docs" / "v2").mkdir(parents=True)
    (repo / "docs" / "v2" / "PREREGISTRATION.md").write_text("frozen\n")
    v1, v2 = "a" * 64, "b" * 64
    (repo / "docs" / "v2" / "prereg.json").write_text(json.dumps(
        {"data_builds": [{"name": "v1.4.2", "manifest_sha256": v1}, {"name": "v2", "manifest_sha256": None}]}))
    subprocess.run(git + ["-C", str(repo), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(repo), "commit", "-q", "-m", "freeze"], check=True)
    subprocess.run(git + ["-C", str(repo), "worktree", "add", "-q", "-b", "lane", str(lane)], check=True)
    subprocess.run(["git", "-C", str(lane), "rm", "-rq", "docs"], check=True)          # a data lane without docs/v2
    subprocess.run(git + ["-C", str(lane), "commit", "-q", "-m", "no docs"], check=True)
    (lane / "data" / "build" / "v2").mkdir(parents=True)
    (lane / "data" / "build" / "v2" / "train.jsonl").write_text("")
    meta = {"inputs": {"train": [{"path": str(lane / "data/build/v2/train.jsonl")}], "val": []}}

    def pins():
        got: list = []
        check_prereg_frozen(meta, preregs=got, prereg_dir="docs/v2")
        return got[0][0], prereg_pins(got[0][1])

    where, p = pins()
    assert p == [v1] and "amendments" not in where                                     # v2 not pinned yet
    a6 = [{"id": "A6", "date": "2026-11-25", "path": "data_builds", "reason": "manifest amendment",
           "value": [{"name": "v1.4.2", "manifest_sha256": v1}, {"name": "v2", "manifest_sha256": v2}]}]
    (repo / "docs" / "v2" / "amendments.json").write_text(json.dumps(a6))
    assert pins()[1] == [v1]                                                            # uncommitted on main: not read
    subprocess.run(git + ["-C", str(repo), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(repo), "commit", "-q", "-m", "A6"], check=True)
    where, p = pins()
    assert p == [v1, v2] and where.startswith("main:docs/v2/prereg.json + amendments.json (")
    (lane / "docs" / "v2").mkdir(parents=True)                                        # a worktree copy is read instead
    for f in ("prereg.json", "PREREGISTRATION.md"):
        (lane / "docs" / "v2" / f).write_bytes((repo / "docs" / "v2" / f).read_bytes())
    subprocess.run(git + ["-C", str(lane), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(lane), "commit", "-q", "-m", "docs"], check=True)
    assert pins()[1] == [v1]
    (lane / "docs" / "v2" / "amendments.json").write_text(json.dumps(a6))
    with pytest.raises(SystemExit, match="amendments.json is not committed unchanged"):
        pins()
    subprocess.run(git + ["-C", str(lane), "add", "docs"], check=True)
    subprocess.run(git + ["-C", str(lane), "commit", "-q", "-m", "A6"], check=True)
    where, p = pins()
    assert p == [v1, v2] and where.endswith("docs/v2/prereg.json + amendments.json")
    (lane / "docs" / "v2" / "amendments.json").write_text(json.dumps([{**a6[0], "extra": 1}]))
    subprocess.run(git + ["-C", str(lane), "commit", "-qam", "bad"], check=True)
    with pytest.raises(SystemExit, match="bad amendment entry"):
        pins()


@pytest.fixture(scope="module")
def headed_run(tmp_path_factory):
    """A tiny model trained on headed scores, so %v3h prompts can be re-derived from its own training split."""
    from mtmodel.corpus import file_sha256
    from mtmodel.v3prompts import header_distribution
    d = tmp_path_factory.mktemp("headed")
    heads = ["%v3h voices=2 bars=b3 metre=3/4", "%v3h voices=1 bars=b1 metre=4/4"]
    recs = [{"id": f"w{i}", "abc": f"X:1\n{heads[i % 2]}\nM:3/4\nL:1/8\nK:G\n" + "GAB cde|d2B2 G2|\n" * (2 + i % 4),
             "year": 1800, "notes": 10 + i, "experiments": ["main1909"]} for i in range(24)]
    src = d / "train.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in recs))
    save_tokenizer(train_tokenizer([r["abc"] for r in recs], 300), d / "tok.json", "main1909")
    prepare([str(src)], [], "main1909", str(d / "tok.json"), 32, str(d / "data"), val_frac=0.2)
    run = d / "run"
    train(overrides(run, d / "data", max_steps=2))
    return run, src, header_distribution(src, "main1909"), file_sha256(src)


def test_sample_refill_writes_the_same_samples_with_a_prompt_per_row(tmp_path, headed_run):
    """v3 M6: mt-sample --refill runs every prompt of a temperature together (a prompt per row, finished rows
    refilled) and writes the same files and index rows as the default lockstep path. Header prompts are drawn by
    mtmodel.v3prompts from the model's own training split, one per sample (S9)."""
    import shutil
    from mtmodel.v3prompts import prompts as v3_prompts
    run, _, (heads, p), sha = headed_run
    rows = v3_prompts(6, 0, heads, p, sha)
    rows[1] = {"prompt_id": "plain", "mode": "abc", "text": "X:1\nK:D\nDEF|"}
    rows[2] = {"prompt_id": "uncond", "mode": "abc", "text": "X:1\n"}
    prompts = tmp_path / "prompts.jsonl"
    prompts.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = tmp_path / "out"
    kw = dict(n=None, n_total=6, temperatures=[0.8, 1.0], max_new_tokens=60, batch=2, device="cpu", min_p=0.05)
    ck = str(run / "ckpt" / "latest.pt")
    plain = sample(str(out), ck, str(prompts), **kw)
    files = {r["sample_id"]: (out / "samples" / f"{r['sample_id']}.abc").read_text() for r in plain}
    shutil.rmtree(out / "samples")
    refilled = sample(str(out), ck, str(prompts), refill=True, **kw)
    drop = lambda rows: sorted(json.dumps({k: v for k, v in r.items() if k != "refill"}) for r in rows)  # noqa: E731
    assert drop(refilled) == drop(plain) and {r["refill"] for r in refilled} == {True}
    assert {r["sample_id"]: (out / "samples" / f"{r['sample_id']}.abc").read_text() for r in refilled} == files
    assert len({r["prompt_id"] for r in refilled}) == 6 and any("%v3h" in f for f in files.values())


def test_sample_refuses_a_chosen_reused_or_foreign_header(tmp_path, headed_run):
    """S9: mt-sample re-derives every %v3h prompt from the checkpoint's own training split and refuses, before
    sampling, a hand-written header, a stamped but edited one, one drawn from another file, or one reused."""
    import numpy as np
    from mtmodel.v3prompts import prompts as v3_prompts
    run, _, (heads, p), sha = headed_run
    ck = str(run / "ckpt" / "latest.pt")

    def try_rows(rows, **kw):
        f = tmp_path / "p.jsonl"
        f.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return sample(str(tmp_path / "o"), ck, str(f), max_new_tokens=4, device="cpu", **{"n": None, **kw})

    with pytest.raises(SystemExit, match="never chosen"):
        try_rows([{"prompt_id": "h", "mode": "abc", "text": "X:1\n%v3h voices=2 bars=b3 metre=3/4\n"}], n_total=1)
    good = v3_prompts(2, 0, heads, p, sha)
    edited = [dict(r) for r in good]
    edited[0]["text"] = "X:1\n" + next(h for h in heads if h not in good[0]["text"]) + "\n"
    with pytest.raises(SystemExit, match="do not re-derive"):
        try_rows(edited, n_total=2)
    foreign = v3_prompts(2, 0, ["%v3h voices=4 bars=b5 metre=6/8"], np.array([1.0]), sha)
    with pytest.raises(SystemExit, match="do not re-derive"):
        try_rows(foreign, n_total=2)
    other_file = v3_prompts(2, 0, heads, p, "0" * 64)
    with pytest.raises(SystemExit, match="another training split"):
        try_rows(other_file, n_total=2)
    with pytest.raises(SystemExit, match="never chosen"):     # 4 samples cycle 2 prompts: seeds 2, 3 reuse them
        try_rows(good, n_total=4)
    assert not (tmp_path / "o" / "samples" / "index.jsonl").exists()
    assert len(try_rows(good, n_total=2)) == 2



def test_a_no_header_model_refuses_header_prompts(tmp_path, headed_run):
    """Re-audit note b (2026-12-03): a checkpoint whose data was prepared with --strip-v3h gets X:1 prompts only."""
    from mtmodel.v3prompts import prompts as v3_prompts
    run, src, (heads, p), sha = headed_run
    d = tmp_path / "stripped"
    prepare([str(src)], [], "main1909", str(src.parent / "tok.json"), 32, str(d), val_frac=0.2, strip_v3h=True)
    r2 = tmp_path / "r2"
    train(overrides(r2, d, max_steps=2))
    f = tmp_path / "p.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in v3_prompts(2, 0, heads, p, sha)))
    with pytest.raises(SystemExit, match="trained without headers"):
        sample(str(tmp_path / "o"), str(r2 / "ckpt" / "latest.pt"), str(f), n=None, n_total=2, max_new_tokens=4,
               device="cpu")


def test_a_resume_must_keep_the_pools_layout(tmp_path, data_dir):
    """Audit of ec9dbf2, finding 6: under bf16 a pool's samples depend on its batch layout, so a resume with another
    --batch or --refill is refused; every row records both."""
    run = tmp_path / "s"
    train(overrides(run, data_dir, max_steps=2))
    rows = sample(str(run), "latest", None, n_total=3, max_new_tokens=4, batch=2, device="cpu")
    assert {(r["batch"], r["refill"]) for r in rows} == {(2, False)}
    with pytest.raises(SystemExit, match="resuming with"):
        sample(str(run), "latest", None, n_total=5, max_new_tokens=4, batch=3, device="cpu")
    with pytest.raises(SystemExit, match="resuming with"):
        sample(str(run), "latest", None, n_total=5, max_new_tokens=4, batch=2, device="cpu", refill=True)
    with pytest.raises(SystemExit, match="one invocation"):      # the same layout: still no resume of a v3 pool
        sample(str(run), "latest", None, n_total=5, max_new_tokens=4, batch=2, device="cpu")
    assert sample(str(run), "latest", None, n_total=3, max_new_tokens=4, batch=2, device="cpu") == []   # finished
