"""Experiment C target validation on REAL pieces only (DESIGN.md section 5; rule fixed before this ran).

Reads data/build/c1750-v1/c1750/{train,val,test}.jsonl and data/build/c1750-v1/eval_only/target_1760_1800.jsonl (hashes checked against
data/build/c1750-v1/manifest.json), scores every piece with expc.targets, applies the c_val coherence floors and the >= 4-bar copy
check against c_train (eval lane's mteval.copying, read-only), and tests each candidate target:
  V1 one-sided permutation mean(target) > mean(c_train), 10,000 permutations, p < 0.05/9
  V2 Cliff's delta >= 0.147
  V3 Cliff's delta > 0 after removing the largest composer (by records) on each side
  late layer: V1 + V2 against c_train pieces by named composers with availability year 1700-1750
Writes results/validation/{validation.json, VALIDATION.md, features_real.csv.gz}.
Run: python3 -I src/expc/validate.py [--workers 4]   (CPU only; ~2 min with 4 workers)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from expc.split import composer_key, is_named  # noqa: E402
from expc.targets import FEATURE_VERSION, TARGETS, score_abc  # noqa: E402
from mteval.copying import CopyIndex, longest_copy  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402
from mteval.stats import cliffs_delta, perm_test_greater  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261121
N_PERM = 10_000
ALPHA = 0.05 / len(TARGETS)
DELTA_MIN = 0.147
LATE = (1700, 1750)
COPY_BARS = 4.0
FILES = {"c_train": "data/build/c1750-v1/c1750/train.jsonl", "c_val": "data/build/c1750-v1/c1750/val.jsonl", "c_test": "data/build/c1750-v1/c1750/test.jsonl",
         "target": "data/build/c1750-v1/eval_only/target_1760_1800.jsonl"}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _score(args):
    side, rec = args
    row = {"side": side, "id": rec["id"], "composer": composer_key(rec.get("composer"), rec.get("composer_birth")),
           "named": is_named(rec.get("composer")), "avail": rec["expc_availability_year"], "year": rec.get("year"),
           "source": rec["source"]}
    try:
        row.update(score_abc(rec["abc"]))
        row["error"] = ""
    except Exception as e:  # noqa: BLE001 - recorded per row
        row["error"] = f"{type(e).__name__}: {e}"[:200]
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args(argv)

    man = json.loads((ROOT / "data/build/c1750-v1/manifest.json").read_text())["files"]
    built = {f"data/build/c1750-v1/{k}": v for k, v in man.items()}
    recs: dict[str, list[dict]] = {}
    for side, rel in FILES.items():
        p = ROOT / rel
        if _sha(p) != built[rel]["sha256"]:
            print(f"{rel}: sha256 differs from data/build/c1750-v1/manifest.json; rebuild with split.py --write-build", file=sys.stderr)
            return 2
        recs[side] = [json.loads(l) for l in open(p)]

    jobs = [(s, r) for s, rs in recs.items() for r in rs]
    with mp.Pool(args.workers) as pool:
        rows = pool.map(_score, jobs, chunksize=8)
    df = pd.DataFrame(rows)

    # copy check of targets (and c_test, for the held-out base rate) against c_train
    index = CopyIndex.build((r["id"], parse_abc(r["abc"])) for r in recs["c_train"])
    copy_bars = {}
    for side in ("target", "c_test"):
        for r in recs[side]:
            copy_bars[r["id"]] = longest_copy(parse_abc(r["abc"]), index).longest_bars
    df["copy_bars"] = df["id"].map(copy_bars)

    val = df[(df.side == "c_val") & (df.error == "")]
    floors = {"coh_bar_validity": float(np.percentile(val.coh_bar_validity, 10)),
              "coh_groove_consistency": float(np.percentile(val.coh_groove_consistency, 10))}
    df["coherent"] = (df.error == "") & (df.coh_bar_validity >= floors["coh_bar_validity"]) & \
                     (df.coh_groove_consistency >= floors["coh_groove_consistency"])
    df["is_copy"] = df.copy_bars.fillna(0) >= COPY_BARS
    df["analysed"] = df.coherent & ~((df.side == "target") & df.is_copy)

    out_dir = ROOT / "results" / "validation"
    out_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_dir / "features_real.csv.gz", index=False)

    C = df[(df.side == "c_train") & df.analysed]
    T = df[(df.side == "target") & df.analysed]
    late = C[C.named & C.avail.between(*LATE)]
    big_t = T[T.named].composer.value_counts().index[0]
    big_c = C[C.named].composer.value_counts().index[0]

    results = {}
    for k in TARGETS:
        x, y = T[k].to_numpy(), C[k].to_numpy()
        p = perm_test_greater(x, y, N_PERM, SEED)
        d = cliffs_delta(x, y)
        d_loo = cliffs_delta(T[T.composer != big_t][k].to_numpy(), C[C.composer != big_c][k].to_numpy())
        p_late = perm_test_greater(x, late[k].to_numpy(), N_PERM, SEED)
        d_late = cliffs_delta(x, late[k].to_numpy())
        v1, v2, v3 = p < ALPHA, d >= DELTA_MIN, d_loo > 0
        retained = bool(v1 and v2 and v3)
        results[k] = {
            "mean_target": float(np.mean(x)), "mean_c_train": float(np.mean(y)), "mean_late_layer": float(late[k].mean()),
            "mean_c_val": float(df[(df.side == "c_val") & df.analysed][k].mean()),
            "mean_c_test": float(df[(df.side == "c_test") & df.analysed][k].mean()),
            "p_perm": p, "cliffs_delta": d, "cliffs_delta_without_largest_composers": d_loo,
            "p_perm_late": p_late, "cliffs_delta_late": d_late,
            "V1": bool(v1), "V2": bool(v2), "V3": bool(v3), "retained": retained,
            "late_layer_eligible": bool(retained and p_late < ALPHA and d_late >= DELTA_MIN),
            "share_nonzero_target": float((x > 0).mean()), "share_nonzero_c_train": float((y > 0).mean()),
        }
    # descriptive: per-composer means (largest 8 per side) and the corpus trend per half-century
    by_comp = {}
    for side, D in (("target", T), ("c_train", C)):
        top = D.composer.value_counts().index[:8]
        by_comp[side] = {c: {"n": int((D.composer == c).sum()), **{k: float(D[D.composer == c][k].mean()) for k in TARGETS}}
                         for c in top}
    C2 = C.assign(half=(C.avail // 50) * 50)
    trend = {str(int(h)): {"n": int(len(g)), **{k: float(g[k].mean()) for k in TARGETS}} for h, g in C2.groupby("half")}

    summary = {
        "feature_version": FEATURE_VERSION, "seed": SEED, "n_perm": N_PERM, "alpha_bonferroni": ALPHA,
        "delta_min": DELTA_MIN, "floors_from_c_val": floors, "copy_bars_threshold": COPY_BARS,
        "inputs_sha256": {rel: built[rel]["sha256"] for rel in FILES.values()},
        "counts": {s: {"records": int((df.side == s).sum()), "errors": int(((df.side == s) & (df.error != "")).sum()),
                       "coherent": int(((df.side == s) & df.coherent).sum()),
                       "analysed": int(((df.side == s) & df.analysed).sum())} for s in FILES},
        "late_layer_n": int(len(late)),
        "targets_removed_as_copies": sorted(df[(df.side == "target") & df.coherent & df.is_copy].id),
        "c_test_copy_share_ge4bars": float(df[df.side == "c_test"].is_copy.mean()),
        "target_copy_share_ge4bars": float(df[df.side == "target"].is_copy.mean()),
        "largest_composer_removed": {"target": big_t, "c_train": big_c},
        "results": results, "retained": [k for k in TARGETS if results[k]["retained"]],
        "late_layer_eligible": [k for k in TARGETS if results[k]["late_layer_eligible"]],
        "by_composer": by_comp, "c_train_by_half_century": trend,
    }
    (out_dir / "validation.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    write_md(summary, out_dir / "VALIDATION.md")
    print(json.dumps({k: (v["retained"], round(v["cliffs_delta"], 3), v["p_perm"]) for k, v in results.items()}, indent=0))
    return 0


def write_md(s: dict, path: Path) -> None:
    L = ["# Experiment C target validation (generated by src/expc/validate.py; do not edit)", "",
         f"Real pieces only. Floors from c_val (p10): bar validity >= {s['floors_from_c_val']['coh_bar_validity']:.4f}, "
         f"groove >= {s['floors_from_c_val']['coh_groove_consistency']:.4f}. Copy check: targets with a >= 4-bar span "
         f"shared with c_train removed ({len(s['targets_removed_as_copies'])}). Bonferroni alpha {s['alpha_bonferroni']:.5f}, "
         f"delta >= {s['delta_min']}. Largest composers removed for V3: target {s['largest_composer_removed']['target']}, "
         f"c_train {s['largest_composer_removed']['c_train']}. Late layer n = {s['late_layer_n']}.", "",
         "| side | records | parse errors | coherent | analysed |", "|---|---:|---:|---:|---:|"]
    L += [f"| {k} | {v['records']} | {v['errors']} | {v['coherent']} | {v['analysed']} |" for k, v in s["counts"].items()]
    L += ["", f"Held-out copy share (>= 4 bars vs c_train): c_test {s['c_test_copy_share_ge4bars']:.3f}, "
              f"targets {s['target_copy_share_ge4bars']:.3f}.", "",
          "| target | mean 1760-1800 | mean c_train | mean late layer | p (V1) | delta (V2) | delta w/o largest (V3) | "
          "p late | delta late | retained | late-eligible |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|"]
    for k, r in s["results"].items():
        L.append(f"| {k} | {r['mean_target']:.4f} | {r['mean_c_train']:.4f} | {r['mean_late_layer']:.4f} | "
                 f"{r['p_perm']:.4g} | {r['cliffs_delta']:.3f} | {r['cliffs_delta_without_largest_composers']:.3f} | "
                 f"{r['p_perm_late']:.4g} | {r['cliffs_delta_late']:.3f} | {'yes' if r['retained'] else 'no'} | "
                 f"{'yes' if r['late_layer_eligible'] else 'no'} |")
    L += ["", f"Retained: {', '.join(s['retained']) or 'none'}. Late-layer eligible: "
              f"{', '.join(s['late_layer_eligible']) or 'none'}.", "", "## Means by composer (descriptive)", ""]
    for side, comps in s["by_composer"].items():
        L += [f"### {side}", "", "| composer | n | " + " | ".join(TARGETS) + " |", "|---|---:|" + "---:|" * len(TARGETS)]
        for c, v in comps.items():
            L.append(f"| {c} | {v['n']} | " + " | ".join(f"{v[k]:.3f}" for k in TARGETS) + " |")
        L.append("")
    L += ["## c_train means by half-century of availability (descriptive corpus trend)", "",
          "| from | n | " + " | ".join(TARGETS) + " |", "|---|---:|" + "---:|" * len(TARGETS)]
    for h, v in s["c_train_by_half_century"].items():
        L.append(f"| {h} | {v['n']} | " + " | ".join(f"{v[k]:.3f}" for k in TARGETS) + " |")
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
