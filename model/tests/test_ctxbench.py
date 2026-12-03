"""mtmodel.ctxbench and scripts/v3_context_bench.sh on CPU (v3 context-length benchmark, director 2026-12-02).
Toy corpus and made-up work rows only; nothing here touches the GPU, the real train split or a real run directory."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import torch

from mtmodel import ctxbench as cb
from mtmodel.corpus import iter_records
from mtmodel.model import build_model
from mtmodel.prepare import prepare
from mtmodel.tokenizer import save_tokenizer, train_tokenizer

MODEL = Path(__file__).resolve().parents[1]
TOY = MODEL / "fixtures" / "toy_corpus.jsonl"
SCRIPT = MODEL / "scripts" / "v3_context_bench.sh"


@pytest.fixture(scope="module")
def toy(tmp_path_factory):
    d = tmp_path_factory.mktemp("ctx")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d / "data"), val_frac=0.25, augment_epochs=2)
    cfg = {"preset": "tiny", "micro_batch": 4, "grad_accum": 2, "block_size": 32, "lr": 1e-3, "dropout": 0.0,
           "mix": "natural", "seed": 1}
    (d / "cfg.json").write_text(json.dumps(cfg))
    return d


def test_summary_arithmetic_on_made_up_works():
    works = [{"id": "a", "source": "OpenScore/StringQuartets", "tags": [], "notes": 100, "tokens": 300},
             {"id": "b", "source": "x", "tags": ["rag"], "notes": 1000, "tokens": 3000},
             {"id": "c", "source": "x", "tags": [], "notes": 10, "tokens": 20000}]
    s = cb.summarize_counts(works)
    assert s["works"] == 3 and s["notes"] == 1110 and s["tokens"] == 23300
    assert s["fits"]["2048"] == {"works": 1, "works_share": 1 / 3, "notes": 100, "notes_share": 100 / 1110}
    assert s["fits"]["4096"]["notes"] == 1100 and s["fits"]["16384"]["works"] == 2
    assert s["percentiles"]["50"] == 3000 and s["max_tokens"] == 20000
    assert sum(h["works"] for h in s["histogram"]) == 3 and s["histogram"][-1]["to"] is None
    assert s["families"]["tag rag"]["mean_tokens"] == 3000 and s["families"]["tag rag"]["fit_share"]["2048"] == 0
    assert s["families"]["string quartets (OpenScore)"]["works"] == 1
    assert s["families"]["Haydn symphonies"] == {"works": 0}


@pytest.mark.parametrize("size", ["100m", "250m"])
def test_v2_configs_keep_tokens_per_micro_and_step_at_every_context(size):
    cfg = json.loads((MODEL / "configs" / f"v2-{size}.json").read_text())
    assert cfg["block_size"] == 2048
    shapes = {c: cb.setting_shape(cfg, c) for c in cb.CONTEXTS}
    assert shapes == {2048: (8, 16, 262144), 4096: (4, 16, 262144), 8192: (2, 16, 262144), 16384: (1, 16, 262144)}


def test_activation_checkpointing_gives_the_same_gradients():
    torch.manual_seed(0)
    a = build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=64, block_size=16)
    b = build_model("tiny", n_layer=2, n_head=2, n_embd=32, vocab_size=64, block_size=16)
    b.load_state_dict(a.state_dict())
    cb.enable_activation_checkpointing(b)
    x = torch.randint(0, 64, (2, 16))
    for m in (a, b):
        m.train()
        m(x, x)[1].backward()
    ga = dict(a.named_parameters())
    for n, p in b.named_parameters():
        assert torch.allclose(p.grad, ga[n.replace(".block.", ".")].grad, atol=1e-6), n
    b.eval()
    with torch.no_grad():  # inference path bypasses checkpointing
        assert torch.allclose(a.eval()(x)[0], b(x)[0])


@pytest.mark.parametrize("ckpt", [False, True])
def test_train_setting_on_cpu_records_speed_but_no_loss_and_writes_no_checkpoint(toy, tmp_path, ckpt):
    out = tmp_path / "train.jsonl"
    cb.main(["train", "--data", str(toy / "data"), "--config", str(toy / "cfg.json"), "--ctx", "64", "--steps", "3",
             "--warmup", "1", "--device", "cpu", "--no-compile", "--tiny", "--out", str(out)]
            + (["--ckpt"] if ckpt else []))
    (rec,) = [json.loads(x) for x in out.read_text().splitlines()]
    assert rec["status"] == "ok" and rec["timed_steps"] == 3 and rec["loss_finite"] is True
    assert (rec["micro_batch"], rec["grad_accum"], rec["tokens_per_step"]) == (2, 2, 256)
    assert rec["activation_checkpointing"] is ckpt and rec["tok_per_s"] > 0
    assert rec["projected_hours_20tpp"] == pytest.approx(20 * rec["params"] / rec["tok_per_s"] / 3600)
    assert not [k for k in rec if "loss" in k and k != "loss_finite"]
    assert [p.name for p in tmp_path.iterdir()] == ["train.jsonl"]


def test_gen_on_cpu_fills_the_cache_from_a_random_prompt_and_keeps_no_ids(tmp_path):
    out = tmp_path / "gen.jsonl"
    cb.main(["gen", "--preset", "tiny", "--ctx", "48", "--prompt-len", "8", "--batches", "1,2", "--device", "cpu",
             "--tiny", "--out", str(out)])
    recs = [json.loads(x) for x in out.read_text().splitlines()]
    assert [(r["batch"], r["status"], r["new_tokens"]) for r in recs] == [(1, "ok", 40), (2, "ok", 40)]
    assert all("ids" not in json.dumps(r) and r["new_tok_per_s"] > 0 for r in recs)


def test_token_counts_and_report_tables(toy, tmp_path):
    out = tmp_path / "run"
    cb.main(["tokens", "--train", str(TOY), "--tokenizer", str(toy / "tok.json"), "--out", str(out / "tokens.json")])
    t = json.loads((out / "tokens.json").read_text())
    from mtmodel.tokenizer import MusicTokenizer
    tok = MusicTokenizer.load(toy / "tok.json")
    abc = [r for r in iter_records([TOY], "main1909") if r.get("abc")]
    assert t["works"] == len(abc) and t["tokens"] == sum(len(tok.encode_doc("abc", r["abc"])) for r in abc)
    assert t["inputs"]["vocab_size"] == tok.vocab_size
    md = tmp_path / "r.md"
    md.write_text(f"# head\n{cb.BEGIN}\nold\n{cb.END}\ntail\n")
    cb.main(["report", str(out), "--md", str(md)])
    text = md.read_text()
    assert text.startswith("# head\n") and text.endswith(f"{cb.END}\ntail\n") and "old" not in text
    assert "| 2,048 |" in text and text.count("_Not run yet._") == 2


def _run_script(tmp_path, **env):
    data = tmp_path / "data"
    data.mkdir(exist_ok=True)
    (data / "meta.json").write_text("{}")
    e = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", ""), "DATA": str(data), "PY": sys.executable,
         "DRY_RUN": "1", "ROOM_DIR": str(tmp_path / "no-room"), **env}
    return subprocess.run(["bash", str(SCRIPT), str(tmp_path / "out")], capture_output=True, text=True, env=e,
                          timeout=120)


def test_script_dry_run_plans_every_setting_and_skips_recorded_ones(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    (out / "train.jsonl").write_text(json.dumps({"preset": "100m", "ctx": 8192, "activation_checkpointing": True,
                                                 "status": "ok"}) + "\n"
                                     + json.dumps({"preset": "250m", "ctx": 16384, "activation_checkpointing": False,
                                                   "status": "OOM"}) + "\n")
    p = _run_script(tmp_path)
    assert p.returncode == 0, p.stdout + p.stderr
    plans = [ln for ln in p.stdout.splitlines() if ln.startswith("plan ")]
    assert len(plans) == 16 + 4
    assert "plan train 100m ctx 8192 ckpt on: ok" in plans and "plan train 250m ctx 16384 ckpt off: OOM" in plans
    assert "plan train 100m ctx 8192 ckpt off: none" in plans and "plan gen 250m ctx 16384: none" in plans
    assert "16 train settings" in p.stdout and "steps=100+10" in p.stdout
    # director 2026-12-02: most informative first (100M 8k, 16k, then 250M), checkpointing off then on
    assert [ln.split(":")[0] for ln in plans[:6]] == [
        "plan train 100m ctx 8192 ckpt off", "plan train 100m ctx 8192 ckpt on", "plan train 100m ctx 16384 ckpt off",
        "plan train 100m ctx 16384 ckpt on", "plan train 250m ctx 8192 ckpt off", "plan train 250m ctx 8192 ckpt on"]
    assert plans[15].startswith("plan train 250m ctx 2048 ckpt on") and plans[16].startswith("plan gen 100m ctx 8192")


def test_script_refuses_a_bad_train_order(tmp_path):
    p = _run_script(tmp_path, TRAIN_ORDER="100m:8192 8k")
    assert p.returncode == 2 and "is not size:ctx" in p.stdout


def test_script_refuses_a_missing_data_dir(tmp_path):
    p = _run_script(tmp_path, DATA=str(tmp_path / "absent"))
    assert p.returncode == 2 and "STOP: missing" in p.stdout


def test_length_caps_follow_the_percentiles_and_the_cap(tmp_path):
    t = tmp_path / "tokens.json"
    t.write_text(json.dumps({"percentiles": {"10": 50, "50": 300, "90": 2000, "99": 9000}, "max_tokens": 30000}))
    caps = cb.length_caps(str(t), 4000, 8000, seed=1)
    assert len(caps) == 4000 and max(caps) == 8000 and min(caps) >= 1
    s = sorted(caps)
    assert 200 < s[2000] < 400 and 1500 < s[3600] < 2500        # median ~300, p90 ~2000
    assert cb.length_caps(str(t), 4000, 8000, seed=1) == caps    # seeded
    assert cb.length_caps(None, 3, 100, seed=1) == [100, 100, 100]


def test_genrows_on_cpu_times_refill_on_and_off_and_keeps_no_ids(tmp_path):
    t = tmp_path / "tokens.json"
    t.write_text(json.dumps({"percentiles": {"10": 2, "50": 10, "90": 30}, "max_tokens": 60}))
    out = tmp_path / "genrows.jsonl"
    cb.main(["genrows", "--preset", "tiny", "--ctx", "48", "--prompt-len", "8", "--slots", "2,3", "--jobs-per-slot", "2",
             "--lengths", str(t), "--device", "cpu", "--tiny", "--out", str(out)])
    recs = [json.loads(x) for x in out.read_text().splitlines()]
    assert [(r["slots"], r["refill"], r["status"]) for r in recs] == [
        (2, True, "ok"), (2, False, "ok"), (3, True, "ok"), (3, False, "ok")]
    assert recs[0]["new_tokens"] == recs[1]["new_tokens"] and recs[0]["cap_max"] <= 40
    assert all("ids" not in json.dumps(r) and r["new_tok_per_s"] > 0 for r in recs)
    assert [p.name for p in tmp_path.iterdir()] == ["tokens.json", "genrows.jsonl"] or \
        sorted(p.name for p in tmp_path.iterdir()) == ["genrows.jsonl", "tokens.json"]


def test_genrows_on_a_finished_checkpoint_keeps_counts_only(toy, tmp_path):
    """Director 2026-12-03: refill timing on a finished model is an engineering measurement. Rows stop at the
    model's own <eos>; only token counts, end-token counts and timings are kept; nothing is written but the record."""
    from mtmodel.train import train
    run = tmp_path / "m"
    train(dict(run=str(run), data=str(toy / "data"), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
               micro_batch=2, grad_accum=1, max_steps=3, warmup_steps=1, decay_frac=0.34, eval_interval=3,
               eval_iters=1, log_interval=1, device="cpu", compile=False, dropout=0.0))
    before = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    out = tmp_path / "rows.jsonl"
    cb.main(["genrows", "--preset", "x", "--ctx", "0", "--slots", "2,3", "--jobs-per-slot", "3", "--device", "cpu",
             "--checkpoint", str(run / "ckpt" / "latest.pt"), "--tokenizer", str(toy / "tok.json"), "--out", str(out)])
    recs = [json.loads(x) for x in out.read_text().splitlines()]
    assert [(r["slots"], r["refill"], r["status"]) for r in recs] == [(2, True, "ok"), (2, False, "ok"),
                                                                       (3, True, "ok"), (3, False, "ok")]
    for on, off in (recs[0:2], recs[2:4]):
        assert on["eos_stops"] + on["cap_hits"] == on["jobs"] and on["ctx"] == 32 and on["checkpoint"]
        assert (on["new_tokens"], on["eos_stops"], on["len_p50"]) == (off["new_tokens"], off["eos_stops"], off["len_p50"])
    assert all("ids" not in json.dumps(r) and "text" not in r for r in recs)
    after = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))
    assert [p for p in after if p not in before] == [Path("rows.jsonl")]
