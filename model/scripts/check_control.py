"""Check that a v2 score-only control run follows the v2 recipe at the main runs' score epochs (prereg 3.4).

    model/.venv/bin/python -I model/scripts/check_control.py RUN LADDER_PREFIX

RUN is a control main run (mt-train --config configs/v2-<size>.json --budget-mult k --mix abc=1 on scores-only data);
LADDER_PREFIX is e.g. runs/v2ladder-v1.4.2-main1909-fulltext, whose <size>-cool<k>x branch is the recipe the main
runs follow (check_straight.py checks those). The control differs from the recipe only in its mix (abc=1), so the
budget arithmetic (R x budget_ref_abc_weight / abc weight) gives the same score tokens in fewer steps. Checks, one line
each, exiting 1 if any fails:
- straight budget run (budget_tpp > 0, no init_from, no branch_mults), mult = the branch's;
- the effective mix is abc only and the data has no text stream;
- plan: n_params and tokens_per_step equal the ladder's; abc_weight is 1; score tokens per R
  (ref_tokens x abc_weight) equal the ladder's; budget_plan recomputed from RUN's config equals the recorded plan;
- score tokens of the whole run (max_steps x tokens/step x 1) equal the branch's (max_steps x tokens/step x 0.3) to
  within one step;
- schedule settings lr, micro_batch, grad_accum, decay_frac, min_lr_frac, budget_tpp, budget_mult,
  budget_ref_abc_weight, warmup_ref_frac, optimizer, preset equal the branch's;
- every logged train row (step s) has tokens = s x tokens_per_step and lr_mult = train.lr_mult(s - 1) of RUN's config
  (the multiplier the update to step s used).
Needs at least one eval row in RUN (it is meant to run after the first eval). Seed and data order may differ.
"""

from __future__ import annotations

import dataclasses
import json
import math
import sys
from pathlib import Path

from mtmodel.train import TrainConfig, budget_plan, lr_mult


def load(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def tcfg(c: dict) -> TrainConfig:
    names = {f.name for f in dataclasses.fields(TrainConfig)}
    return TrainConfig(**{k: v for k, v in c["config"].items() if k in names})


def main(argv: list[str]) -> int:
    run, prefix = Path(argv[0]), argv[1]
    c = json.loads((run / "config.json").read_text())
    cfg = c["config"]
    bad: list[str] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")
        if not ok:
            bad.append(name)

    k = float(cfg.get("budget_mult") or 0)
    check("straight budget run", float(cfg.get("budget_tpp") or 0) > 0 and not cfg.get("init_from")
          and not cfg.get("branch_mults") and k > 0, f"budget_tpp {cfg.get('budget_tpp')}, mult {k}, "
          f"init_from {cfg.get('init_from')!r}, branch_mults {cfg.get('branch_mults')!r}")
    if bad:
        return 1
    size = cfg["preset"]
    stable_dir, branch_dir = Path(f"{prefix}-{size}-stable"), Path(f"{prefix}-{size}-cool{k:g}x")
    s, b = json.loads((stable_dir / "config.json").read_text()), json.loads((branch_dir / "config.json").read_text())
    sp, rp = s["budget_plan"], c["budget_plan"]

    mix = c.get("mix_effective") or {}
    check("mix abc only", set(mix) == {"abc"} and math.isclose(float(mix["abc"]), 1.0), f"{mix}")
    dm = c.get("data_meta") or {}
    streams = sorted((dm.get("streams") or {}).keys())
    check("scores-only data", streams == ["abc"] and dm.get("scores_only") is True,
          f"streams {streams}, scores_only {dm.get('scores_only')}")
    for key in ("n_params", "tokens_per_step"):
        check(f"plan {key}", float(rp[key]) == float(sp[key]), f"{rp[key]} vs ladder {sp[key]}")
    check("plan abc_weight 1", math.isclose(float(rp["abc_weight"]), 1.0), f"{rp['abc_weight']}")
    sr, ss = float(rp["ref_tokens"]) * float(rp["abc_weight"]), float(sp["ref_tokens"]) * float(sp["abc_weight"])
    check("score tokens per R", math.isclose(sr, ss, rel_tol=1e-12), f"{sr:,.0f} vs ladder {ss:,.0f}")
    re = budget_plan(tcfg(c), int(rp["n_params"]), int(rp["tokens_per_step"]), float(rp["abc_weight"]))
    diff = {x: (re[x], rp.get(x)) for x in re if re[x] != rp.get(x)}
    check("budget_plan recomputed", not diff and c["max_steps"] == re["max_steps"]
          and c["warmup_steps"] == re["warmup_steps"], f"max_steps {re['max_steps']}, warmup {re['warmup_steps']}"
          + (f"; differs {diff}" if diff else ""))
    tps = int(rp["tokens_per_step"])
    run_score = c["max_steps"] * tps * float(rp["abc_weight"])
    branch_score = b["max_steps"] * int(b["budget_plan"]["tokens_per_step"]) * float(b["budget_plan"]["abc_weight"])
    check("score tokens of the run", abs(run_score - branch_score) <= tps,
          f"{run_score:,.0f} vs branch {branch_score:,.0f} ({c['max_steps']} vs {b['max_steps']} steps)")
    for key in ("lr", "micro_batch", "grad_accum", "decay_frac", "min_lr_frac", "budget_tpp", "budget_mult",
                "budget_ref_abc_weight", "warmup_ref_frac", "optimizer", "preset"):
        check(f"config {key}", cfg.get(key) == b["config"].get(key), f"{cfg.get(key)} vs branch {b['config'].get(key)}")

    rows = load(run / "metrics.jsonl")
    train = [r for r in rows if "lr_mult" in r]
    evals = [r for r in rows if "val_loss_stream" in r]
    check("has an eval", bool(evals), f"{len(evals)} eval rows, {len(train)} train rows")
    tok_bad = [r["step"] for r in train if r["tokens"] != r["step"] * tps]
    check("logged tokens/step", bool(train) and not tok_bad, f"{tps} per step; mismatching steps {tok_bad[:5]}")
    t = tcfg(c)
    t.max_steps, t.warmup_steps = c["max_steps"], c["warmup_steps"]
    # mt-train logs the row for step s after the update, with the multiplier it used: lr_mult(s - 1)
    lr_bad = [r["step"] for r in train if not math.isclose(r["lr_mult"], lr_mult(r["step"] - 1, t), abs_tol=1e-12)]
    check("logged lr_mult vs schedule", bool(train) and not lr_bad,
          f"{len(train)} rows (up to step {max((r['step'] for r in train), default=0)}); differing {lr_bad[:5]}")
    print("CONTROL-RUN CHECK " + ("PASS" if not bad else "FAIL " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
