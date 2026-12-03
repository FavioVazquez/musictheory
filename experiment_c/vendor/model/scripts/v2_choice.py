"""v2 budget and size choice (plan section 2) from finished cooldown branches.

    python3 -I model/scripts/v2_choice.py runs/v2ladder-v1.4.2-main1909-*-cool*

Each argument is a branch run dir (mt-train --budget-mult k --init-from <stable>/ckpt/step_N.pt). Runs are grouped by
size (config preset) and ordered by budget multiple (config budget_mult). Per run the score is phase one's: best.pt =
the eval with the lowest abc-stream val loss, and its abc val BPB decides (Amendment 1).
- Budget choice per size: multiples in increasing order; a larger budget replaces the current pick only if
  (pick - larger) / pick >= 0.01 in abc val BPB (exactly 1% wins; Amendment 3's rule, size_choice.choose).
- Size choice: sizes in increasing parameter count, each at its chosen budget, the same 1% rule.
- 500m: run it only if 250m (chosen budget) beats 100m (chosen budget) by >= 1%; printed as NEEDS_500M yes/no when
  both are present and 500m is not.
Only val numbers decide; train loss and wall time are reported, never used. Pure stdlib (-I).
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from size_choice import MIN_GAIN, choose, rung  # noqa: E402


def branch(run: Path) -> dict:
    r = rung(run)
    c = json.loads((run / "config.json").read_text())
    cfg = c["config"]
    if not cfg.get("init_from") or float(cfg.get("budget_tpp") or 0) <= 0:
        raise SystemExit(f"{run}: not a cooldown branch (needs budget_tpp and init_from)")
    r.update(size=cfg["preset"], mult=float(cfg["budget_mult"]), tokens=c["tokens_total"],
             init_from=(c.get("init_from") or {}).get("path"))
    return r


def gain(a: dict, b: dict) -> float:
    """Relative abc val BPB gain of b over a."""
    return (a["val_bpb"]["abc"] - b["val_bpb"]["abc"]) / a["val_bpb"]["abc"]


def decide(runs: list[dict]) -> dict:
    by_size: dict[str, list[dict]] = defaultdict(list)
    for r in runs:
        by_size[r["size"]].append(r)
    per_size = {}
    for size, rs in by_size.items():
        rs.sort(key=lambda r: r["mult"])
        mults = [r["mult"] for r in rs]
        if len(set(mults)) != len(mults):
            raise SystemExit(f"{size}: two runs with the same budget multiple {mults}")
        incomplete = [Path(r["run"]).name for r in rs if r["status"] != "complete"]
        per_size[size] = {"runs": rs, "incomplete": incomplete,
                          "pick": None if incomplete else rs[choose(rs)]}
    out = {"per_size": per_size, "size_pick": None, "needs_500m": None}
    if any(v["incomplete"] for v in per_size.values()):
        return out
    picks = sorted((v["pick"] for v in per_size.values()), key=lambda r: r["params"])
    out["size_pick"] = picks[choose(picks)]
    if "100m" in per_size and "250m" in per_size and "500m" not in per_size:
        out["needs_500m"] = gain(per_size["100m"]["pick"], per_size["250m"]["pick"]) >= MIN_GAIN - 1e-12
    return out


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    res = decide([branch(Path(a)) for a in argv])
    for size, v in sorted(res["per_size"].items(), key=lambda kv: kv[1]["runs"][0]["params"]):
        for r in v["runs"]:
            b = r["val_bpb"]
            print(f"{size} {r['mult']:g}x ({r['tokens'] / 1e9:.2f}B tokens): status {r['status']}, best step "
                  f"{r['best_step']}/{r['max_steps']}, abc val BPB {b['abc']:.4f}, music_prose "
                  f"{b.get('music_prose', float('nan')):.4f}, general {b.get('general', float('nan')):.4f}")
        if v["incomplete"]:
            print(f"{size}: incomplete {v['incomplete']}: no budget choice")
        else:
            print(f"{size}: BUDGET {v['pick']['mult']:g}x (abc val BPB {v['pick']['val_bpb']['abc']:.4f})")
    if res["size_pick"] is None:
        print("not every size is complete: no size choice made")
        return 1
    p = res["size_pick"]
    print(f"CHOSEN RECIPE (v2 plan section 2): {p['size']} at {p['mult']:g}x ({Path(p['run']).name})")
    if res["needs_500m"] is not None:
        print(f"NEEDS_500M {'yes' if res['needs_500m'] else 'no'} (250m vs 100m at their chosen budgets)")
    print(json.dumps({k: v for k, v in res.items() if k != "per_size"} | {
        "budgets": {s: v["pick"]["mult"] for s, v in res["per_size"].items()}}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
