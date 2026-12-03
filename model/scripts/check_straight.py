"""Check that a straight v2 budget run follows the ladder's branch path for the same budget (director 2026-11-23).

    model/.venv/bin/python -I model/scripts/check_straight.py RUN LADDER_PREFIX

RUN is a straight run (mt-train --config configs/v2-<size>.json --budget-mult k, no --init-from, no --branch-mults);
LADDER_PREFIX is e.g. runs/v2ladder-v1.4.2-main1909-fulltext, so the branch path is <prefix>-<size>-stable then
<prefix>-<size>-cool<k>x. Checks, printing one line each and exiting 1 if any differs:
- budget plan: ref_tokens, ref_steps, warmup_steps, tokens_per_step, n_params, abc_weight equal the stable run's;
- max_steps equals the branch's and the branch's init step is decay_start_of(max_steps, decay_frac);
- schedule settings: lr, micro_batch, grad_accum, decay_frac, min_lr_frac, warmup_steps, budget_tpp, mult equal;
- the LR multiplier at every step 0..max_steps-1 (train.lr_mult on the saved configs) equals the stable run's
  before the branch step and the branch run's from it;
- every logged train row of RUN (so far) has tokens = step x tokens_per_step and the same lr_mult as the ladder's
  row at that step. Needs at least one eval row in RUN (it is meant to run after the first eval).
The seed and the data order are allowed to differ (seed 0-4 vs the ladder's 1337).
"""

from __future__ import annotations

import dataclasses
import json
import math
import sys
from pathlib import Path

from mtmodel.train import TrainConfig, decay_start_of, lr_mult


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
    for key in ("ref_tokens", "ref_steps", "warmup_steps", "tokens_per_step", "n_params", "abc_weight"):
        check(f"plan {key}", math.isclose(float(rp[key]), float(sp[key]), rel_tol=0, abs_tol=1e-9),
              f"{rp[key]} vs ladder {sp[key]}")
    check("max_steps", c["max_steps"] == b["max_steps"], f"{c['max_steps']} vs branch {b['max_steps']}")
    bstep = int(b["init_from"]["step"])
    check("branch step", bstep == decay_start_of(c["max_steps"], float(cfg["decay_frac"])),
          f"branch init step {bstep}, decay start {decay_start_of(c['max_steps'], float(cfg['decay_frac']))}")
    for key in ("lr", "micro_batch", "grad_accum", "decay_frac", "min_lr_frac", "warmup_steps", "budget_tpp",
                "budget_mult", "budget_ref_abc_weight", "warmup_ref_frac", "optimizer", "preset"):
        check(f"config {key}", cfg.get(key) == b["config"].get(key), f"{cfg.get(key)} vs branch {b['config'].get(key)}")
    check("warmup (top level)", c["warmup_steps"] == b["warmup_steps"] == s["warmup_steps"],
          f"{c['warmup_steps']} / branch {b['warmup_steps']} / stable {s['warmup_steps']}")
    t, ts, tb = tcfg(c), tcfg(s), tcfg(b)
    diffs = [st for st in range(c["max_steps"])
             if not math.isclose(lr_mult(st, t), lr_mult(st, ts if st < bstep else tb), abs_tol=1e-12)]
    check("LR schedule, all steps", not diffs, f"{c['max_steps']} steps, first differences {diffs[:5]}")
    ref = {r["step"]: r for r in load(stable_dir / "metrics.jsonl") if "lr_mult" in r and r["step"] < bstep}
    ref.update({r["step"]: r for r in load(branch_dir / "metrics.jsonl") if "lr_mult" in r and r["step"] >= bstep})
    rows = load(run / "metrics.jsonl")
    train = [r for r in rows if "lr_mult" in r]
    evals = [r for r in rows if "val_loss_stream" in r]
    check("has an eval", bool(evals), f"{len(evals)} eval rows, {len(train)} train rows")
    tps = int(rp["tokens_per_step"])
    tok_bad = [r["step"] for r in train if r["tokens"] != r["step"] * tps]
    check("logged tokens/step", bool(train) and not tok_bad, f"{tps} per step; mismatching steps {tok_bad[:5]}")
    common = [r for r in train if r["step"] in ref]
    lr_bad = [r["step"] for r in common if not math.isclose(r["lr_mult"], ref[r["step"]]["lr_mult"], abs_tol=1e-12)]
    check("logged lr_mult vs ladder", bool(common) and not lr_bad,
          f"{len(common)} steps compared (up to {max((r['step'] for r in common), default=0)}); differing {lr_bad[:5]}")
    print("STRAIGHT-RUN CHECK " + ("PASS" if not bad else "FAIL " + ", ".join(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
