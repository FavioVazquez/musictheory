"""Score the S6-auto validation gate once every run of an analysis is in (v2 section 14.3).

    uv run python -I scripts/s6_gate_score.py --experiment main1909 --keys ../runs/s6/keys/<b-...>.key.json \
        --runs ../runs/s6/runs/main1909 [--judge2-activations A.jsonl --judge2-items I.jsonl] --out <result.json>

Judge 1: mtjudge.s6.collect_judge1 (one model id per analysis, Amendment 4; median of the 5 years; recognised =
at least 3 of 5), then mtjudge.s6.gate per registered set. A piece can sit in two sets under different shifts
(e.g. a held-out rag in V2 and V-calib), so ids are scored within their own set. Recognised pieces are excluded from
every set for both judges, and counted. The year MAE (descriptive, report_facts judge1_year_mae_scope) is over the
gate pieces that were not recognised.
Judge 2 (optional): mtjudge.s6.collect_judge2 on the activations from scripts/s6_judge2.py. main1909 uses the
jazz-family score; calib1890 uses the Jazz---Ragtime score.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

EVAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(EVAL, "src"))

from mtjudge.s6 import GATE_SETS, collect_judge1, collect_judge2, family_labels, gate  # noqa: E402


def _per_set(scores: dict[str, dict[str, float]], names: list[str], recognised: set[str]):
    sets, flat = {}, {}
    for s in names:
        sets[s] = {}
        for side in ("pos", "neg"):
            g = scores.get(f"gate:{s}:{side}", {})
            sets[s][side] = [f"{s}:{i}" for i in sorted(g)]
            flat.update({f"{s}:{i}": v for i, v in g.items()})
    rec = {f"{s}:{i}" for s in names for i in recognised}
    return sets, flat, rec


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--keys", required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--judge2-activations")
    ap.add_argument("--judge2-items")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = {"experiment": a.experiment, "keys": os.path.basename(a.keys)}
    scores, recognised, info = collect_judge1([a.keys], a.runs)
    names = list(GATE_SETS[("judge1", a.experiment)])
    sets, flat, rec = _per_set(scores, names, recognised)
    out["judge1"] = {"model_ids": info["model_ids"], "n_recognised": len(recognised),
                     "recognised": sorted(recognised), "gate": gate(flat, sets, rec, judge="judge1",
                                                                   experiment=a.experiment)}
    key = json.load(open(a.keys))["codes"]
    true = {(m["group"], m["id"]): m.get("year") for m in key.values() if m["role"] == "scored"}
    err = [abs(scores[g][i] - float(y)) for (g, i), y in true.items()
           if y is not None and i not in recognised and i in scores.get(g, {})]
    out["judge1"]["year_mae"] = float(np.mean(err)) if err else None
    out["judge1"]["year_mae_n"] = len(err)
    if a.judge2_activations and a.judge2_items:
        items = [json.loads(x) for x in open(a.judge2_items) if x.strip()]
        id2label = {}
        for x in open(a.judge2_activations):
            if x.strip():
                id2label = {i: k for i, k in enumerate(json.loads(x)["activations"])}
                break
        fam = family_labels(id2label, a.experiment)
        s2 = collect_judge2(a.judge2_activations, items, fam)
        n2 = list(GATE_SETS[("judge2", a.experiment)])
        sets2, flat2, rec2 = _per_set(s2, n2, recognised)
        out["judge2"] = {"labels": fam, "gate": gate(flat2, sets2, rec2, judge="judge2", experiment=a.experiment)}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    j1 = out["judge1"]["gate"]
    print(json.dumps({"experiment": a.experiment, "judge1_passed": j1["passed"],
                      **{n: {k: j1[n][k] for k in ("auc", "ci_lo", "ci_hi", "n_pos", "n_neg", "passed")}
                         for n in names}, "year_mae": out["judge1"]["year_mae"]}))


if __name__ == "__main__":
    main()
