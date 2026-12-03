"""Experiment C arm C selection (docs/expc/PREREGISTRATION.md section 5.2, frozen on main a208dc7).

Per training seed, in this order:
  1. the pool must be frozen (committed manifest; mteval.freezing.check_frozen)
  2. population: R (registered P1 two-part floor; arm C, the primary) or N (bar validity + degeneracy guard; arm C-N,
     exploratory); thresholds read from the frozen prereg.json (SHA-256 checked)
  3. voice bound: sounding-voice count within p1-p99 (numpy "nearest", inclusive) of the reference sample
  4. NLL floor: own-model NLL per token <= p90 of the same model's NLL on c_val
  5. keep the `keep` most novel (mtselect descriptors and novelty against the reference sample; ties by sample_id);
     if fewer pass, keep all
  6. write the kept run (to be frozen before any scoring)
The reference sample is mtselect.select.reference_set(c_train): at most 20,000 pieces with attacks, seed 20261121
(c_train has 3,147, so all of them).

Knowledge-free: imports only expc.coherence, mtselect.select (descriptors, novelty, reference set), mteval.freezing,
mteval.io, mteval.piece and numpy. tests/test_select_c.py checks the transitive import set.
Rule: selection never reads any path under experiment_c/results/ or experiment_c/runs/analysis/ (main() refuses one).

One pool per training seed (the NLL floor is per model). Run inside a 4-core systemd scope: novelty's nearest-neighbour
search uses every core it sees (audit-select N4).

Usage: python3 -I src/expc/select_c.py --pool RUN --nll NLL.jsonl --val-nll VAL_NLL.jsonl --population R \
         --keep 2000 --out RUN_SEL [--keep-fraction 0.2 for heldout_sel] [--frozen-dir experiment_c/frozen]
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from expc.coherence import degeneracy, passes, passes_r  # noqa: E402
from mteval.freezing import check_frozen  # noqa: E402
from expc.pools import iter_pool, raw_text  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402
from mtselect.select import descriptors, novelty, reference_set  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PREREG = ROOT / "prereg.json"
PREREG_SHA256 = "76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162"  # main a208dc7 docs/expc/prereg.json
TRAIN = ROOT / "data/build/c1750-v1/c1750/train.jsonl"
VAL = ROOT / "data/build/c1750-v1/c1750/val.jsonl"
EXPERIMENT = "c1750"


def frozen_numbers() -> dict:
    raw = PREREG.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PREREG_SHA256:
        raise SystemExit(f"{PREREG} is not the frozen prereg.json (main a208dc7); refusing to select")
    return json.loads(raw)["populations"]


def voice_count(piece) -> int:
    return sum(1 for evs in piece.voices.values() if any(e.attack for e in evs))


@functools.lru_cache(maxsize=2)
def reference(train_jsonl: str):
    """(reference vectors, their ids sha256, voice bounds), computed once per process."""
    ref, sha = reference_set(train_jsonl, EXPERIMENT)
    return ref, sha, reference_voice_bounds(train_jsonl)


def reference_voice_bounds(train_jsonl: str) -> tuple[int, int]:
    """p1 and p99 (numpy 'nearest') of sounding-voice counts over the same pieces reference_set uses."""
    from mteval.io import iter_jsonl

    counts = []
    for it in iter_jsonl(train_jsonl, EXPERIMENT):
        if not it.abc:
            continue
        p = parse_abc(it.abc)
        if descriptors(p) is not None:
            counts.append(voice_count(p))
    lo, hi = np.percentile(counts, [1, 99], method="nearest")
    return int(lo), int(hi)


def select(pool_dir: str, nll_file: str, val_nll_file: str, population: str, out_dir: str, keep: int | None = None,
           keep_fraction: float | None = None, frozen_dir: str | None = None) -> dict:
    ok, msg, _ = check_frozen(pool_dir, frozen_dir)
    if not ok:
        raise SystemExit(f"pool {pool_dir} is not frozen: {msg}")
    pops = frozen_numbers()
    if population == "R":
        nums, test = pops["R"], passes_r
    elif population == "N":
        nums, test = pops["N"], passes
    else:
        raise SystemExit("population must be R or N")
    items = list(iter_pool(pool_dir))  # unseen mark stripped (expc.pools)
    seeds = {str(it.meta.get("train_seed")) for it in items}
    # the NLL floor is per model (audit-select N1): one pool = one training seed = one val-NLL file
    if len(seeds) != 1:
        raise SystemExit(f"pool {pool_dir} holds train_seeds {sorted(seeds)}; select one seed's pool at a time")
    nll = {r["sample_id"]: float(r["nll"]) for r in map(json.loads, open(nll_file)) if r.get("nll") is not None}
    missing = [it.id for it in items if it.id not in nll]
    if missing:  # audit-select N2: every pool sample needs its own-model NLL
        raise SystemExit(f"{nll_file} lacks NLLs for {len(missing)} pool samples (first {missing[:3]})")
    val_rows = [json.loads(l) for l in open(val_nll_file)]
    want = {json.loads(l)["id"] for l in open(VAL)}
    got = {str(r.get("id")) for r in val_rows if r.get("nll") is not None}
    if got != want:  # audit-select N2: the floor is the model's NLL on exactly c_val
        raise SystemExit(f"{val_nll_file} covers {len(got)} ids, not exactly the {len(want)} c_val records")
    val = np.array([float(r["nll"]) for r in val_rows if r.get("nll") is not None])
    floor = float(np.percentile(val, 90))
    ref, ref_sha, (vlo, vhi) = reference(str(TRAIN))
    groups: dict[str, list] = {}
    for it in items:
        groups.setdefault(str(it.meta.get("train_seed")), []).append(it)
    summary = {"rule": f"expc arm C ({population})", "prereg_sha256": PREREG_SHA256, "pool": pool_dir,
               "population": population, "population_numbers": nums, "voice_bounds": [vlo, vhi],
               "floor_nll_p90_val": floor, "reference_ids_sha256": ref_sha, "reference_n": int(len(ref)),
               "keep": keep, "keep_fraction": keep_fraction, "groups": {}}
    kept_all = []
    for g, its in sorted(groups.items()):
        its.sort(key=lambda it: it.id)
        n_keep = keep if keep is not None else int(round(keep_fraction * len(its)))
        counts = {"pool": len(its), "parse_error": 0, "pass_population": 0, "pass_voice_bound": 0, "pass_nll_floor": 0}
        cand, vecs = [], []
        for it in its:
            try:
                p = parse_abc(it.abc or "")
                ok = test(p, nums)
            except Exception:  # noqa: BLE001 - audit-select N3: an unparsable sample fails the floor, never crashes
                counts["parse_error"] += 1
                continue
            if not ok:
                continue
            counts["pass_population"] += 1
            if not vlo <= voice_count(p) <= vhi:
                continue
            counts["pass_voice_bound"] += 1
            if it.id not in nll or nll[it.id] > floor:
                continue
            d = descriptors(p)
            if d is None:
                continue
            counts["pass_nll_floor"] += 1
            cand.append(it)
            vecs.append(d)
        nov = novelty(np.array(vecs), ref) if vecs else np.zeros(0)
        order = sorted(range(len(cand)), key=lambda i: (-nov[i], cand[i].id))
        kept = [(cand[i], float(nov[i])) for i in order[:n_keep]]
        kept_all.extend(kept)
        summary["groups"][g] = {**counts, "kept": len(kept), "target_keep": n_keep}
    sdir = os.path.join(out_dir, "samples")
    os.makedirs(sdir, exist_ok=True)
    with open(os.path.join(sdir, "index.jsonl"), "w", encoding="utf-8") as idx:
        for it, nv in kept_all:
            row = dict(it.meta, selection=f"C-{population}" if population == "N" else "C", novelty=round(nv, 6),
                       selected_from=os.path.basename(os.path.normpath(pool_dir)))
            idx.write(json.dumps(row, sort_keys=True) + "\n")
            with open(os.path.join(sdir, f"{it.id}.abc"), "w", encoding="utf-8") as fh:
                fh.write(raw_text(it))  # the file as sampled: an unseen mark travels with the selection
    with open(os.path.join(out_dir, "selection.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pool", required=True)
    ap.add_argument("--nll", required=True, help="jsonl {sample_id, nll}: pool NLL per token under the arm's model")
    ap.add_argument("--val-nll", required=True, help="jsonl {id, nll}: the same model's NLL on c_val")
    ap.add_argument("--population", choices=["R", "N"], required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--keep", type=int, help="kept per train_seed (arm C and baseline pools: 2000)")
    g.add_argument("--keep-fraction", type=float, help="heldout_sel: 0.2")
    ap.add_argument("--frozen-dir", default=str(ROOT / "frozen"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    for p in (a.pool, a.nll, a.val_nll, a.out, a.frozen_dir):
        rp = str(Path(p).resolve())
        if "experiment_c/results" in rp or "experiment_c/runs/analysis" in rp:  # per-piece target scores (review L1)
            raise SystemExit(f"refusing {p}: selection never reads or writes experiment_c/results/ or runs/analysis/")
    s = select(a.pool, a.nll, a.val_nll, a.population, a.out, a.keep, a.keep_fraction, a.frozen_dir)
    print(json.dumps({k: s[k] for k in ("population", "voice_bounds", "floor_nll_p90_val", "groups")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
