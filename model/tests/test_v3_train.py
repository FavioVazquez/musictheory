"""v3 M3 (docs/v3/F1.md): the 30M configs at 2k/8k/16k under prereg_dir docs/v3, one prepared stream per context
(mt-prepare at the level's block size, chunks at context - 2, the %v3h line repeated), the no-header variant
(--strip-v3h), and the gates: a v3 run refuses data prepared at another block size, and the frozen v3 protocol
refuses c1750v3 until amendment A1 pins it. Toy data and CPU only."""

import json
import os
import subprocess
from dataclasses import fields
from pathlib import Path

import numpy as np
import pytest

from mtmodel.corpus import V3H_LINE, iter_records
from mtmodel.prepare import prepare
from mtmodel.tokenizer import MusicTokenizer, save_tokenizer, train_tokenizer
from mtmodel.train import TrainConfig, check_data_pinned, check_prereg_frozen, train

MODEL = Path(__file__).resolve().parents[1]
REPO = MODEL.parent
C30 = REPO / "experiment_c" / "configs" / "c1750-30m.json"
LEVELS = {"2k": 2048, "8k": 8192, "16k": 16384}
HEAD = "%v3h voices=1 bars=b2 metre=4/4"


@pytest.mark.parametrize("name", LEVELS)
def test_v3_configs_are_c_recipe_at_each_context(name):
    c = json.loads((MODEL / "configs" / f"v3-30m-{name}.json").read_text())
    assert {k for k in c if not k.startswith("_")} <= {f.name for f in fields(TrainConfig)}
    assert c["block_size"] == LEVELS[name] and c["micro_batch"] * c["block_size"] == 16_384
    assert c["micro_batch"] * c["grad_accum"] * c["block_size"] == 262_144
    assert (c["preset"], c["mix"], c["prereg_dir"], c["seed"], c["budget_tpp"], c["budget_ref_abc_weight"]) == \
        ("30m", "abc=1", "docs/v3", 1337, 20, 0.3)
    if C30.exists():  # everything else as Experiment C's 30M recipe
        base = json.loads(C30.read_text())
        diff = {k for k in set(base) | set(c) if base.get(k) != c.get(k)}
        assert diff <= {"_comment", "block_size", "micro_batch", "prereg_dir"}, diff


def _headed_corpus(path: Path, n: int = 24) -> Path:
    recs = []
    for i in range(n):
        bars = "".join(f"CDEF GABc|c2B2 A2G{(i + j) % 7}|\n" for j in range(3 + i % 9))
        recs.append({"id": f"w{i}", "abc": f"X:1\n{HEAD}\nM:4/4\nL:1/8\nK:C\n{bars}", "year": 1700,
                     "experiments": ["main1909"]})
    path.write_text("".join(json.dumps(r) + "\n" for r in recs))
    return path


@pytest.fixture(scope="module")
def headed(tmp_path_factory):
    d = tmp_path_factory.mktemp("v3")
    src = _headed_corpus(d / "train.jsonl")
    texts = [r["abc"] for r in iter_records([src], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    return d, src


def _docs(out: Path, tok: MusicTokenizer, split: str = "train") -> list[str]:
    meta = json.loads((out / "meta.json").read_text())
    ids = np.concatenate([np.fromfile(out / f, dtype=np.uint16) for f in meta["streams"]["abc"][split]["files"]])
    docs, cur = [], []
    for t in ids.tolist():
        cur.append(t)
        if t == tok.eos_id:
            docs.append(tok.decode(cur[1:-1]))
            cur = []
    return docs


@pytest.mark.parametrize("block", [48, 96])
def test_prepare_per_context_repeats_the_header_and_strip_drops_it(headed, tmp_path, block):
    d, src = headed
    tok = MusicTokenizer.load(d / "tok.json")
    out = tmp_path / f"with-{block}"
    meta = prepare([str(src)], [], "main1909", str(d / "tok.json"), block, str(out), val_frac=0.2)
    docs = _docs(out, tok)
    assert meta["block_size"] == block and meta["v3h"] is None and len(docs) > 24 * 0.8   # long works chunked
    for doc in docs:
        assert doc.split("\n")[1] == HEAD and len(tok.encode_doc("abc", doc)) <= block
    out2 = tmp_path / f"strip-{block}"
    meta2 = prepare([str(src)], [], "main1909", str(d / "tok.json"), block, str(out2), val_frac=0.2, strip_v3h=True)
    stripped = _docs(out2, tok)
    assert all("%" not in doc and doc.startswith("X:1\nM:4/4\n") for doc in stripped)
    assert sum(meta2["v3h"]["stripped"].values()) == 24


def test_a_v3_run_trains_only_on_data_prepared_at_its_context(headed, tmp_path):
    d, src = headed
    prepare([str(src)], [], "main1909", str(d / "tok.json"), 32, str(tmp_path / "d32"), val_frac=0.2)
    kw = dict(preset="tiny", n_layer=2, n_head=2, n_embd=32, micro_batch=2, grad_accum=2, max_steps=4,
              warmup_steps=1, decay_frac=0.25, eval_interval=2, eval_iters=1, log_interval=1, device="cpu",
              compile=False, dropout=0.0, mix="abc=1", prereg_dir="docs/v3")
    ok = train(dict(run=str(tmp_path / "r32"), data=str(tmp_path / "d32"), block_size=32, **kw))
    assert ok["status"] == "complete" and ok["step"] == 4
    with pytest.raises(SystemExit, match="prepared at block_size 32, but this v3 run's context is 64"):
        train(dict(run=str(tmp_path / "r64"), data=str(tmp_path / "d32"), block_size=64, **kw))
    v2 = train(dict(run=str(tmp_path / "v2"), data=str(tmp_path / "d32"), block_size=16, **{**kw, "prereg_dir": "docs/v2"}))
    assert v2["status"] == "complete"                         # the check applies to v3 runs only


def _main_has(path: str) -> bool:
    r = subprocess.run(["git", "-C", str(REPO), "cat-file", "-e", f"main:{path}"], capture_output=True)
    return r.returncode == 0


@pytest.mark.skipif(not (REPO / ".git").exists() or not _main_has("docs/v3/prereg.json"),
                    reason="needs this repository's main with docs/v3 frozen")
def test_frozen_v3_protocol_refuses_data_it_does_not_pin(tmp_path):
    """Before amendment A1 the v3 protocol pins no build and refuses every data/build input; after it, it refuses
    any build but the pinned one (prereg_pins over prereg.json + amendments.json)."""
    from mtmodel.train import prereg_pins
    fake = REPO / "data" / "build" / "c1750v3" / "c1750" / "train.jsonl"   # a path only; nothing is read from it
    meta = {"inputs": {"train": [{"path": str(fake), "sha256": "0" * 64, "manifest_sha256": "1" * 64}], "val": []}}
    preregs: list = []
    try:
        where = check_prereg_frozen(meta, preregs=preregs, prereg_dir="docs/v3")
    except SystemExit as e:  # this checkout's own docs/v3 differs from its HEAD: refused before the pin, also fine
        assert "refusing" in str(e) or "not frozen" in str(e)
        return
    assert where and preregs
    pins = prereg_pins(preregs[0][1])
    want = "no data_build.manifest_sha256" if not pins else "but the frozen pre-registration .* pins"
    with pytest.raises(SystemExit, match=want):
        check_data_pinned(meta, tmp_path, preregs)


C1750V3 = Path(os.environ.get("MT_C1750V3_TRAIN", REPO / "data/build/c1750v3/c1750/train.jsonl"))
C1750V1 = Path(os.environ.get("MT_C1750V1_TRAIN", REPO / "experiment_c/data/build/c1750-v1/c1750/train.jsonl"))


def test_strip_removes_only_the_header_line():
    from mtmodel.prepare import strip_v3h_line
    assert strip_v3h_line(f"X:1\n{HEAD}\nM:4/4\nK:C\nCDEF|\n") == ("X:1\nM:4/4\nK:C\nCDEF|\n", True)
    for abc in ("X:1\nM:4/4\nK:C\nCDEF|\n", f"X:1\nM:4/4\n{HEAD}\nK:C\n"):
        assert strip_v3h_line(abc) == (abc, False)


@pytest.mark.skipif(not (C1750V3.exists() and C1750V1.exists()),
                    reason="needs the c1750v3 and c1750-v1 c_train files (MT_C1750V3_TRAIN / MT_C1750V1_TRAIN)")
@pytest.mark.parametrize("split,n", [("train", 3147), ("val", 83)])
def test_stripped_c1750v3_equals_c1750_v1_byte_for_byte(split, n):
    """Director 2026-12-03: the no-header runs' records (c1750v3 with the header stripped) are c1750-v1's, byte for
    byte, in c_train and c_val (the sibling val.jsonl of each train file)."""
    from mtmodel.prepare import strip_v3h_line
    f3, f1 = C1750V3.with_name(f"{split}.jsonl"), C1750V1.with_name(f"{split}.jsonl")
    v3 = [json.loads(x) for x in f3.read_text().splitlines() if x.strip()]
    v1 = [json.loads(x) for x in f1.read_text().splitlines() if x.strip()]
    assert len(v3) == len(v1) == n and [r["id"] for r in v3] == [r["id"] for r in v1]
    for a, b in zip(v3, v1):
        body, had = strip_v3h_line(a["abc"])
        assert had and body.encode() == b["abc"].encode(), a["id"]
        assert {k: v for k, v in a.items() if k != "abc"} == {k: v for k, v in b.items() if k != "abc"}, a["id"]



def test_v3_builds_need_the_tokenizer_the_protocol_pins_for_them(tmp_path):
    """A1 review (2026-12-03): under docs/v3 a pinned build trains and prepares only with its pinned tokenizer
    (c1750v3: A1's stage 1 tokenizer), so one fitted on train + val cannot pass."""
    from mtmodel.protocol import check_v3_tokenizer
    eff = {"tokenizer": {"stage1_sha256": "a" * 64},
           "data_builds": [{"name": "c1750v3", "manifest_sha256": "1" * 64},
                           {"name": "main1909v3", "manifest_sha256": "2" * 64, "tokenizer_sha256": "b" * 64},
                           {"name": "calib1890v3", "manifest_sha256": "3" * 64}]}
    inp = lambda man: [{"path": str(tmp_path / "data/build/x/c1750/train.jsonl"), "manifest_sha256": man}]  # noqa: E731
    with pytest.raises(SystemExit, match="not the stage 1 tokenizer"):
        check_v3_tokenizer(inp("1" * 64), "f" * 64, eff_of=lambda repo: eff)
    assert check_v3_tokenizer(inp("1" * 64), "a" * 64, eff_of=lambda repo: eff) == "a" * 64
    assert check_v3_tokenizer(inp("2" * 64), "b" * 64, eff_of=lambda repo: eff) == "b" * 64
    with pytest.raises(SystemExit):
        check_v3_tokenizer(inp("2" * 64), "a" * 64, eff_of=lambda repo: eff)
    assert check_v3_tokenizer(inp("3" * 64), "f" * 64, eff_of=lambda repo: eff) is None   # no tokenizer pinned yet
    assert check_v3_tokenizer(inp("9" * 64), "f" * 64, eff_of=lambda repo: eff) is None   # not a v3 build


@pytest.mark.parametrize("starts,q,ok", [("note", 0.5, True), ("note", 0.75, True), ("note", 0.6, False),
                                         ("work", 0.6, True)])
def test_v3_runs_allow_only_the_prereg_note_q(headed, tmp_path, starts, q, ok):
    d, src = headed
    prepare([str(src)], [], "main1909", str(d / "tok.json"), 32, str(tmp_path / "d"), val_frac=0.2)
    cfg = dict(run=str(tmp_path / "r"), data=str(tmp_path / "d"), preset="tiny", n_layer=2, n_head=2, n_embd=32,
               block_size=32, micro_batch=2, grad_accum=1, max_steps=2, warmup_steps=1, decay_frac=0.5,
               eval_interval=2, eval_iters=1, log_interval=1, device="cpu", compile=False, dropout=0.0, mix="abc=1",
               prereg_dir="docs/v3", starts=starts, note_q=q)
    if ok and starts == "work":
        assert train(cfg)["status"] == "complete"
    elif not ok:
        with pytest.raises(SystemExit, match="note_q"):
            train(cfg)


@pytest.mark.skipif(not C1750V3.exists(), reason="needs the c1750v3 c_train file (MT_C1750V3_TRAIN)")
def test_prepare_refuses_another_tokenizer_on_the_real_c1750v3(tmp_path):
    texts = ["X:1\nK:C\nCDEF|"] * 20
    save_tokenizer(train_tokenizer(texts, 300), tmp_path / "tok.json", "c1750")
    with pytest.raises(SystemExit, match="not the stage 1 tokenizer"):
        prepare([str(C1750V3)], [], "c1750", str(tmp_path / "tok.json"), 2048, str(tmp_path / "out"))


def test_valbpb_takes_the_header_setting_from_the_runs_data(headed, tmp_path):
    """Audit of db46266: valbpb derives header / no-header from the checkpoint's data meta.json (v3h), no hand flag."""
    from mtmodel.valbpb import headers_stripped, main as valbpb_main
    d, src = headed
    got = {}
    for strip in (False, True):
        data = tmp_path / f"d{int(strip)}"
        prepare([str(src)], [], "main1909", str(d / "tok.json"), 32, str(data), val_frac=0.2, strip_v3h=strip)
        run = tmp_path / f"r{int(strip)}"
        train(dict(run=str(run), data=str(data), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
                   micro_batch=2, grad_accum=1, max_steps=2, warmup_steps=1, decay_frac=0.5, eval_interval=2,
                   eval_iters=1, log_interval=1, device="cpu", compile=False, dropout=0.0, mix="abc=1"))
        assert headers_stripped(str(data)) is strip
        out = tmp_path / f"bpb{int(strip)}.json"
        valbpb_main(["--checkpoint", str(run / "ckpt" / "latest.pt"), "--val", str(src), "--experiment", "main1909",
                     "--device", "cpu", "--out", str(out)])
        got[strip] = json.loads(out.read_text())
    assert got[False]["header"] is True and got[True]["header"] is False
    assert got[False]["bytes"] == got[True]["bytes"] and got[False]["scored_tokens"] == got[True]["scored_tokens"]
    with pytest.raises(SystemExit, match="data meta.json"):
        headers_stripped(str(tmp_path / "nowhere"))
