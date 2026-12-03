"""Arm C "sample many, keep the most novel" selection, and the identical selection for the null pools.

Knowledge-free by construction: this module imports only the score reader (mteval.piece), the freeze check
(mteval.freezing) and the run reader (mteval.io). It never imports a detector, trend metric, classifier or the
report (a test enforces this). No H1-H6, trend or classifier quantity may enter the descriptor space or the NLL.

Descriptors (pinned in eval/prereg.json "selection_C"):
  * pc12: attack counts per pitch class, relative to the major tonic of the opening key signature, sum 1;
  * iv25: melodic intervals between consecutive attacks of voice 1 (highest note of chords), clipped to -12..12,
    sum 1;
  * on16: attack positions of all voices as a fraction of their bar's length, 16 equal bins, sum 1;
  * dens: attacks per quarter note, z-scored with the reference set's mean and SD.
Distance = L1(pc12) + L1(iv25) + L1(on16) + 0.5 * |dens difference| (each histogram block contributes 0..2).
Novelty = mean distance to the 10 nearest pieces of the reference set: a seeded sample (seed 20261121) of at most
20,000 pieces of the experiment's train.jsonl. Ties broken by sample_id. Pieces with no attacks are never kept.

Procedure (per pool, per train_seed group): require the pool to be frozen (committed manifest); drop samples whose
own-model NLL per token is above the 90th percentile of the same model's NLL on the *val* split; keep the
`keep_fraction` (2,000 of 10,000 = 20%) most novel of the pool. The kept run is written as a new run directory and
must itself be frozen before scoring. Baseline pools and the held-out (test split) pool go through the same call,
with NLLs from the same model.

v2 (eval/v2/PREREGISTRATION.md section 4.3): with `coherence` given ({"floors": ..., "bounds": [lo, hi]}, the frozen
numbers of eval/v2/frozen_numbers.json), the coherence floor and the voice bound are applied
first, then the NLL floor and the novelty ranking above. Without it, the phase-one rule runs unchanged (v2's
sensitivity analysis). Coherence comes only from mtcoh, which imports no detector.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random

import numpy as np

from mtcoh.coherence import coherent_item, voice_count
from mteval.freezing import check_frozen
from mteval.io import iter_jsonl, iter_run
from mteval.piece import Piece, parse_abc

SEED = 20261121
REF_MAX = 20000
KNN = 10
DENS_WEIGHT = 0.5


def descriptors(piece: Piece) -> np.ndarray | None:
    """53-dim vector [pc12 | iv25 | on16 | dens(raw)] or None when the piece has no attacks or its length overflows
    a float."""
    tonic = (7 * piece.bars[0].key_sharps) % 12 if piece.bars else 0
    pc = np.zeros(12)
    on = np.zeros(16)
    n_att = 0
    for v, evs in piece.voices.items():
        for e in evs:
            if not e.attack:
                continue
            for m in e.midis:
                pc[(m - tonic) % 12] += 1
            bi = piece.bar_index_at(e.onset)
            b = piece.bars[bi]
            frac = float((e.onset - b.start) / b.length) if b.length else 0.0
            on[min(15, int(frac * 16))] += 1
            n_att += 1
    if n_att == 0:
        return None
    iv = np.zeros(25)
    if piece.voices:
        top = [max(e.midis) for e in piece.voices[min(piece.voices)] if e.attack]
        for a, b in zip(top, top[1:]):
            iv[max(-12, min(12, b - a)) + 12] += 1
    try:
        quarters = float(piece.end) or 1.0
    except OverflowError:  # a length too large for a float: excluded like a piece without attacks (2026-12-01)
        return None
    vec = np.concatenate([pc / pc.sum(), iv / iv.sum() if iv.sum() else iv, on / on.sum(), [n_att / quarters]])
    return vec


def reference_set(train_jsonl: str, experiment: str) -> tuple[np.ndarray, str]:
    if os.path.basename(train_jsonl) != "train.jsonl":
        raise SystemExit("the reference set must be the experiment's train.jsonl")
    items = [it for it in iter_jsonl(train_jsonl, experiment) if it.abc]
    items.sort(key=lambda it: it.id)
    rng = random.Random(SEED)
    if len(items) > REF_MAX:
        items = rng.sample(items, REF_MAX)
    vecs, ids = [], []
    for it in items:
        d = descriptors(parse_abc(it.abc))
        if d is not None:
            vecs.append(d)
            ids.append(it.id)
    ids_sha = hashlib.sha256("\n".join(sorted(ids)).encode()).hexdigest()
    return np.array(vecs), ids_sha


def reference_voice_bounds(train_jsonl: str, experiment: str) -> tuple[int, int]:
    """Voice bound for arm C and arm E (v2 section 4.3): the 1st and 99th percentiles (numpy method "nearest") of the
    sounding-voice count (mtcoh.coherence.voice_count) over the same seeded reference sample as `reference_set`
    (pieces with at least one attack). Inclusive."""
    items = [it for it in iter_jsonl(train_jsonl, experiment) if it.abc]
    items.sort(key=lambda it: it.id)
    if len(items) > REF_MAX:
        items = random.Random(SEED).sample(items, REF_MAX)
    counts = []
    for it in items:
        p = parse_abc(it.abc)
        if descriptors(p) is not None:
            counts.append(voice_count(p))
    lo, hi = np.percentile(counts, [1, 99], method="nearest")
    return int(lo), int(hi)


def novelty(vecs: np.ndarray, ref: np.ndarray, k: int = KNN) -> np.ndarray:
    from sklearn.neighbors import NearestNeighbors

    mu, sd = ref[:, -1].mean(), ref[:, -1].std() or 1.0

    def scale(x):
        x = x.copy()
        x[:, -1] = DENS_WEIGHT * (x[:, -1] - mu) / sd
        return x

    nn = NearestNeighbors(n_neighbors=min(k, len(ref)), metric="manhattan", algorithm="brute", n_jobs=-1)
    nn.fit(scale(ref))
    dist, _ = nn.kneighbors(scale(vecs))
    return dist.mean(1)


def select(pool_dir: str, nll_file: str, val_nll_file: str, train_jsonl: str, experiment: str, keep_fraction: float,
           out_dir: str, frozen_dir: str | None = None, require_frozen: bool = True,
           coherence: dict | None = None) -> dict:
    if require_frozen:
        ok, msg, _ = check_frozen(pool_dir, frozen_dir)
        if not ok:
            raise SystemExit(f"pool {pool_dir} is not frozen: {msg}")
    nll = {r["sample_id"]: float(r["nll"]) for r in map(json.loads, open(nll_file)) if r.get("nll") is not None}
    val = np.array([float(r["nll"]) for r in map(json.loads, open(val_nll_file)) if r.get("nll") is not None])
    floor = float(np.percentile(val, 90))
    ref, ref_sha = reference_set(train_jsonl, experiment)
    items = list(iter_run(pool_dir))
    groups: dict[str, list] = {}
    for it in items:
        groups.setdefault(str(it.meta.get("train_seed")), []).append(it)
    kept_all = []
    summary = {"pool": pool_dir, "floor_nll_p90_val": floor, "reference_ids_sha256": ref_sha, "reference_n": len(ref),
               "keep_fraction": keep_fraction, "groups": {},
               "rule": "v2: coherence floor + voice bound, then NLL floor, then novelty" if coherence else
               "phase one: NLL floor, then novelty", "coherence": coherence}
    fl = coherence["floors"] if coherence else None
    bounds = tuple(coherence["bounds"]) if coherence else None
    for g, its in sorted(groups.items()):
        its.sort(key=lambda it: it.id)
        n_keep = int(round(keep_fraction * len(its)))
        cand, vecs = [], []
        n_coh = n_voice = 0
        for it in its:
            if coherence:
                c = coherent_item(it.abc or "", it.meta, fl, bounds)
                n_coh += c["ok"] or c["reason"] == "voice bound"
                if not c["ok"]:
                    continue
                n_voice += 1
            if it.id not in nll or nll[it.id] > floor:
                continue
            d = descriptors(parse_abc(it.abc or ""))
            if d is None:
                continue
            cand.append(it)
            vecs.append(d)
        nov = novelty(np.array(vecs), ref) if vecs else np.zeros(0)
        order = sorted(range(len(cand)), key=lambda i: (-nov[i], cand[i].id))
        kept = [(cand[i], float(nov[i])) for i in order[:n_keep]]
        kept_all.extend(kept)
        summary["groups"][g] = {"pool": len(its), "pass_nll_floor": len(cand), "kept": len(kept),
                                "target_keep": n_keep}
        if coherence:
            summary["groups"][g].update(pass_coherence_floor=n_coh, pass_voice_bound=n_voice)
    sdir = os.path.join(out_dir, "samples")
    os.makedirs(sdir, exist_ok=True)
    with open(os.path.join(sdir, "index.jsonl"), "w", encoding="utf-8") as idx:
        for it, nv in kept_all:
            row = dict(it.meta, selection="C", novelty=round(nv, 6), selected_from=os.path.basename(
                os.path.normpath(pool_dir)))
            idx.write(json.dumps(row, sort_keys=True) + "\n")
            with open(os.path.join(sdir, f"{it.id}.abc"), "w", encoding="utf-8") as fh:
                fh.write(it.abc or "")
    with open(os.path.join(out_dir, "selection.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(prog="select-c", description=__doc__.split("\n\n")[0])
    p.add_argument("--pool", required=True, help="frozen pool run dir (10,000 per train_seed for arm C)")
    p.add_argument("--nll", required=True, help="jsonl {sample_id, nll}: pool NLL per token under the arm's model")
    p.add_argument("--val-nll", required=True, help="jsonl {id, nll}: the same model's NLL on the val split")
    p.add_argument("--train", required=True, help="the experiment's train.jsonl (reference set)")
    p.add_argument("--experiment", required=True)
    p.add_argument("--keep-fraction", type=float, default=0.2)
    p.add_argument("--frozen-dir")
    p.add_argument("--out", required=True)
    p.add_argument("--v2-filter", action="store_true",
                   help="v2 rule: coherence floor + voice bound from the frozen numbers (eval/v2/frozen_numbers.json) "
                        "before the NLL floor; omit for the phase-one rule")
    a = p.parse_args(argv)
    coh = None
    if a.v2_filter:
        from mtcoh.frozen import numbers

        from .inputs import pinned_split

        pinned_split(a.train)
        n = numbers()["experiments"][a.experiment]
        coh = {"floors": n["floors"], "bounds": n["voice_bounds"]}
    s = select(a.pool, a.nll, a.val_nll, a.train, a.experiment, a.keep_fraction, a.out, a.frozen_dir, coherence=coh)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
