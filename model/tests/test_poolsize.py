"""v3 M12 (mtmodel.poolsize): the prereg 12.2 pool-size rule against its worked values, L from a gate index (lengths
only), the training rate, and the dry-run round end to end on CPU with a toy checkpoint. No GPU."""

import json
from pathlib import Path

import pytest

from mtmodel import poolsize as ps
from mtmodel.corpus import iter_records
from mtmodel.prepare import prepare
from mtmodel.tokenizer import save_tokenizer, train_tokenizer
from mtmodel.train import train

TOY = Path(__file__).resolve().parents[1] / "fixtures" / "toy_corpus.jsonl"


@pytest.mark.parametrize("context,length,n,binds,b_hours,excess", [
    (8192, 1000, 7000, False, None, 0.0), (8192, 2000, 3500, False, None, 0.0),
    (8192, 3700, 2000, True, 24.1, 0.1),           # "floor binds just here"
    (8192, 4606, 2000, True, 29.3, 5.3),           # "floor: B ~ 29 h, +5 h"
    (16384, 1000, 3000, False, None, 0.0),
    (16384, 2000, 2000, True, 28.0, 4.0),          # "floor: B ~ 28 h, +4 h"
    (16384, 4606, 2000, True, 57.0, 33.0)])        # "B ~ 57 h, about +1.4 days"
def test_rule_gives_the_prereg_worked_values(context, length, n, binds, b_hours, excess):
    r = ps.rule(length, context)
    assert (r["n"], r["floor_binds"]) == (n, binds)
    if b_hours is not None:
        assert r["b_sampling_hours"] == pytest.approx(b_hours, abs=0.05)
    assert r["excess_hours"] == pytest.approx(excess, abs=0.05)
    assert r["b_sampling_hours"] <= 24.0 or binds


def test_rule_caps_at_10000_uses_8k_figures_for_2k_and_refuses_other_contexts():
    assert ps.rule(100, 8192)["n"] == 10_000 and ps.rule(100, 8192)["n_b"] > 10_000
    r = ps.rule(1000, 2048)
    assert (r["T"], r["slots"]) == (8757.0, 128) and r["n"] == 8000   # the shorter tail leaves room for more
    with pytest.raises(ValueError, match="no M9 sampler figure"):
        ps.rule(1000, 4096)
    with pytest.raises(ValueError, match="> 0"):
        ps.rule(0, 8192)


def _index(d: Path, rows: list[dict]) -> Path:
    s = d / "samples"
    s.mkdir(parents=True, exist_ok=True)
    (s / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return s


def test_gate_length_reads_a_complete_gate_pool_only(tmp_path):
    row = {"checkpoint_sha256": "a" * 64, "batch": 128, "refill": True, "stopped_at_eos": True}
    rows = [{**row, "n_new_tokens": 100 + i, "n_piece_tokens": 110 + i, "stopped_at_eos": i % 5 != 0}
            for i in range(500)]
    g = ps.gate_length(_index(tmp_path / "ok", rows))
    assert g["n"] == 500 and g["length"] == pytest.approx(349.5) and g["piece_length"] == pytest.approx(359.5)
    assert g["cap_hits"] == 100 and len(g["index_sha256"]) == 64
    for name, bad, msg in (("short", rows[:499], "499 rows"),
                           ("layout", [*rows[:-1], {**rows[-1], "batch": 64}], "layout"),
                           ("ckpt", [*rows[:-1], {**rows[-1], "checkpoint_sha256": "b" * 64}], "checkpoint"),
                           ("field", [*rows[:-1], {k: v for k, v in rows[-1].items() if k != "n_new_tokens"}],
                            "n_new_tokens")):
        with pytest.raises(ValueError, match=msg):
            ps.gate_length(_index(tmp_path / name, bad))


def test_train_rate_sums_sessions_and_needs_a_complete_run(tmp_path):
    ev = [{"event": "start"}, {"event": "end", "status": "interrupted", "tokens": 50, "session_s": 10.0},
          {"event": "resume"}, {"event": "end", "status": "complete", "tokens": 300, "session_s": 20.0}]
    (tmp_path / "sessions.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    assert ps.train_rate(tmp_path) == {"tokens": 300, "seconds": 30.0, "tokens_per_s": 10.0, "sessions": 2}
    (tmp_path / "sessions.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev[:2]))
    with pytest.raises(ValueError, match="complete"):
        ps.train_rate(tmp_path)


@pytest.fixture(scope="module")
def pick(tmp_path_factory):
    d = tmp_path_factory.mktemp("pick")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d / "data"), val_frac=0.25, augment_epochs=2)
    out = train(dict(run=str(d / "run"), data=str(d / "data"), preset="tiny", n_layer=2, n_head=2, n_embd=32,
                     block_size=32, micro_batch=4, grad_accum=2, max_steps=4, warmup_steps=1, decay_frac=0.25,
                     eval_interval=2, eval_iters=1, log_interval=2, device="cpu", compile=False, dropout=0.0,
                     seed=7))
    assert out["status"] == "complete"
    return d / "run"


def test_time_round_runs_every_step_and_projects(tmp_path, pick):
    rec = ps.time_round(pick, 6, 9_000, tmp_path / "dry", None, g_tokens=1000, h_tokens=500, filter_seconds=2.0,
                        slots=4, device="cpu")
    assert set(rec["steps_s"]) == {"prompts", "pool", "nll"} and all(v > 0 for v in rec["steps_s"].values())
    assert rec["n"] == 6 and rec["context"] == 32 and rec["slots"] == 4 and not rec["headers"]
    rows = [json.loads(x) for x in open(tmp_path / "dry" / "pool" / "samples" / "index.jsonl")]
    assert len(rows) == 6 and all(r["unseen"] and r["batch"] == 4 and r["refill"] for r in rows)
    assert sorted(r["seed"] for r in rows) == list(range(9_000, 9_006))
    assert len([x for x in open(tmp_path / "dry" / "c0_nll.jsonl") if x.strip()]) == 6
    s = rec["steps_s"]
    want = s["prompts"] + s["pool"] + 2 * s["nll"] + rec["finetune"]["g_s"] + rec["finetune"]["h_s"] + 2.0
    assert rec["round_s"] == pytest.approx(want)
    assert rec["finetune"]["g_s"] == pytest.approx(2 * rec["finetune"]["h_s"])
    assert rec["projection"]["b_tuning"]["gpu_hours"] == pytest.approx(90 * want / 3600)
    assert "cost_model_pool_s" not in rec   # no M9 figure at a toy context
    with pytest.raises(ValueError, match="not empty"):
        ps.time_round(pick, 6, 9_000, tmp_path / "dry", None, slots=4, device="cpu")
    with pytest.raises(ValueError, match="overlap the gate"):   # train seed 7: gate seeds 7e6 .. 7e6+499
        ps.time_round(pick, 6, 7_000_000 - 3, tmp_path / "dry2", None, slots=4, device="cpu")


def test_time_round_leaves_the_round_open_without_finetune_lengths(tmp_path, pick):
    rec = ps.time_round(pick, 2, 9_100, tmp_path / "dry", None, slots=2, device="cpu")
    assert rec["round_s"] is None and "projection" not in rec and rec["finetune"]["g_s"] is None
