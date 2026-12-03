"""Power for the v2 pre-registration (section 4 of eval/v2/PREREGISTRATION.md), from phase-one numbers.

Reads only phase-one main1909 feature tables (build v1.4.2: train, val) and the frozen phase-one arm A pools' cached
features and copy spans (eval/out/runs/gen-v1.4.2-main1909-A-s<s>_*). Writes eval/v2/power.json.

Primary metrics (H1-H6), one-sided test at the strictest Holm step (alpha 0.05/6), power 0.8, normal approximation:
  var(arm mean)    = sd_between_seed^2 / S + sd_within^2 / n_arm      (S = 5 training seeds, the outer cluster)
  var(corpus mean) = sd_corpus^2 / n_corpus
  MDE = (z_{1-alpha} + z_{power}) * sqrt(var(arm mean) + var(corpus mean))
sd_within: pooled within-seed SD of phase-one arm A's analysed pieces; sd_between: SD of the 3 phase-one seed means,
corrected for within-seed noise (floored at 0). Both come from 3 seeds and a 12.8% coherent share, so they are rough.
Binary primaries: the smallest rate p1 > p0 detectable with n_arm vs n_corpus (no clustering term), as phase one.
Arm E: exact one-sided Wilcoxon signed-rank on 10 pairs; critical W+ and the power by simulation for paired normal
differences of d lineage-SD units.
Run: cd eval && uv run python scripts/power_v2.py
"""

from __future__ import annotations

import glob
import itertools
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import norm

from mteval.report import add_derived, coherence_floors, select_experiment

HERE = os.path.dirname(os.path.abspath(__file__))
EVAL = os.path.dirname(HERE)
ALPHA, POWER, S = 0.05 / 6, 0.8, 5
N_ARM = [1280, 2500, 5000, 8000]  # analysed pieces per arm over 5 seeds: phase-one A share (12.8%), 25%, gate 50%, 80%
Z = norm.ppf(1 - ALPHA) + norm.ppf(POWER)


def keep_ok(df: pd.DataFrame) -> pd.DataFrame:
    df = df[df.get("error", "").fillna("") == ""] if "error" in df else df
    return df[df["coherence_ok"] == 1]


def main() -> None:
    prereg = json.load(open(os.path.join(EVAL, "prereg.json")))
    hyps = [(h["id"], h["primary"]) for h in prereg["hypotheses"]]
    fx = os.path.join(EVAL, "out", "build_v1.4.2")
    val = select_experiment(pd.read_parquet(os.path.join(fx, "features_val.parquet")), "main1909")
    floors = coherence_floors(val, prereg)
    corpus = keep_ok(add_derived(select_experiment(pd.read_parquet(os.path.join(fx, "features_train.parquet")),
                                                   "main1909"), floors))
    arms = []
    for s in (0, 1, 2):
        (d,) = glob.glob(os.path.join(EVAL, "out", "runs", f"gen-v1.4.2-main1909-A-s{s}_*"))
        f = pd.read_parquet(os.path.join(d, "features_v2.parquet"))
        (cp,) = glob.glob(os.path.join(d, "copies_*.parquet"))
        c = pd.read_parquet(cp)[["id", "copy_bars"]]
        f = f.merge(c, on="id", how="left")
        f = f[~(f["copy_bars"].fillna(0) >= prereg["copy"]["disqualify_bars"])]
        f = keep_ok(add_derived(f, floors))
        f["train_seed"] = s
        arms.append(f)
    arm = pd.concat(arms, ignore_index=True)
    n_c = len(corpus)
    out = {"inputs": {"build": "v1.4.2 main1909", "floors_val_p10": floors, "n_corpus_coherent": n_c,
                      "phase_one_arm_A_analysed": {int(s): int((arm.train_seed == s).sum()) for s in (0, 1, 2)}},
           "alpha_one_sided": ALPHA, "power": POWER, "seeds": S, "n_arm_analysed": N_ARM, "primaries": {},
           "binary": {}, "arm_E": {}}
    for hid, m in hyps:
        g = arm.groupby("train_seed")[m]
        sw = float(np.sqrt(np.average(g.var(ddof=1), weights=g.count() - 1)))
        means = g.mean()
        sb2 = max(0.0, float(means.var(ddof=1)) - sw**2 / float(g.count().mean()))
        sc = float(corpus[m].std(ddof=1))
        rows = {}
        for n in N_ARM:
            mde = Z * np.sqrt(sb2 / S + sw**2 / n + sc**2 / n_c)
            mde0 = Z * np.sqrt(sw**2 / n + sc**2 / n_c)
            rows[n] = {"mde": float(mde), "mde_over_corpus_sd": float(mde / sc) if sc else None,
                       "mde_no_seed_term": float(mde0)}
        out["primaries"][hid] = {"metric": m, "corpus_mean": float(corpus[m].mean()), "corpus_sd": sc,
                                 "arm_A_sd_within": sw, "arm_A_sd_between_seed": float(np.sqrt(sb2)),
                                 "arm_A_seed_means": [float(x) for x in means], "by_n_arm": rows}
    for p0 in (0.003, 0.01, 0.05):
        r = {}
        for n in N_ARM:
            p1 = p0
            while p1 < 1:
                p1 += 0.0001
                se0 = np.sqrt(p0 * (1 - p0) * (1 / n + 1 / n_c))
                se1 = np.sqrt(p1 * (1 - p1) / n + p0 * (1 - p0) / n_c)
                if (p1 - p0) - norm.ppf(1 - ALPHA) * se0 >= norm.ppf(POWER) * se1:
                    break
            r[n] = round(float(p1), 4)
        out["binary"][str(p0)] = r
    # arm E: exact signed-rank null distribution of W+ for 10 pairs (no ties)
    ranks = np.arange(1, 11)
    w = np.array([ranks[list(c)].sum() if c else 0 for k in range(11) for c in itertools.combinations(range(10), k)])
    tail = {int(x): float((w >= x).mean()) for x in range(int(w.max()) + 1)}
    crit = {a: min(x for x, p in tail.items() if p <= a) for a in (0.05, 0.05 / 6)}
    rng = np.random.default_rng(20261121)
    sim = {}
    for d in (0.5, 1.0, 1.5, 2.0):
        x = rng.normal(d, 1.0, size=(20000, 10))
        rk = np.argsort(np.argsort(np.abs(x), axis=1), axis=1) + 1
        wp = (rk * (x > 0)).sum(axis=1)
        sim[str(d)] = {"power_alpha_0.05/6": float((wp >= crit[0.05 / 6]).mean()),
                       "power_alpha_0.05": float((wp >= crit[0.05]).mean())}
    out["arm_E"] = {"pairs": 10, "min_exact_p": tail[55], "critical_W_plus": {"0.05": crit[0.05],
                    "0.05/6": crit[0.05 / 6]}, "p_at_critical": {"0.05": tail[crit[0.05]],
                    "0.05/6": tail[crit[0.05 / 6]]}, "power_by_effect_in_lineage_sd": sim,
                    "simulation": "20,000 draws, seed 20261121, paired differences ~ N(d, 1)"}
    os.makedirs(os.path.join(EVAL, "v2"), exist_ok=True)
    json.dump(out, open(os.path.join(EVAL, "v2", "power.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
