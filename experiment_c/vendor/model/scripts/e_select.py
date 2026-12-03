"""Arm E selection for one lineage-generation (v2 plan section 5). Knowledge-free; run with the eval lane's python:

    <eval venv>/bin/python -I model/scripts/e_select.py --eval-src runs/armE-v2/eval@<sha>/eval/src \
        --pool <gen dir>/pool --nll <pool NLL under the generation-0 model> --val-nll <generation-0 val NLL> \
        --train <experiment train.jsonl> --experiment main1909 --condition E --keep 2000 \
        --lineage-selected <earlier selection dirs of this lineage> --coherence <module:function> \
        --val-nll-sha256 <from generation 0's commit point> --seed-key armE-v2-main1909-s20-E-g1 --out <dir>

Uses eval's own arm C code (mtselect: descriptors, reference set, Manhattan kNN, reference_voice_bounds; mtcoh:
voice_count) from a snapshot of the whole main:eval tree (mtcoh reads eval/v2/ next to src/), so arm E ranks and
bounds exactly as arm C does; the only arm E selector (eval v2 protocol, eae1290); it never imports a detector, trend metric, classifier or report (checked after the
imports: the run stops if any such module was loaded).

Filters, in order (every candidate passes all of them; counts of each are recorded):
1. NLL floor: own pool NLL per token under the *generation-0* model <= the 90th percentile of that model's NLL on the
   val split (the same floor for every generation of the lineage);
2. training-data syntax: the piece passes the corpus's canonical-ABC check (mtmodel.corpus.check_canonical_abc),
   since a selection becomes training data for the next generation;
3. coherence floor: `--coherence module:function`, a callable abc_text -> bool from eval's detector-free coherence
   module (floors frozen there); required, there is no default and no skip;
4. voice bound: sounding voices (mtcoh.coherence.voice_count) within mtselect.select.reference_voice_bounds (p1-p99,
   numpy "nearest", inclusive, on mtselect's seeded 20k reference sample);
5. at least one attack (mtselect.descriptors is not None).
Ranking: E = novelty, the mean Manhattan distance to the 10 nearest of (reference set + every piece this lineage
selected in earlier generations), density z-scored with the reference set alone (fixed across generations); ties by
sample_id. E0 = uniform random order from random.Random(seed_key) over the candidates sorted by sample_id.
Keeps the first --keep (fewer when fewer pass; the shortfall is recorded).
Fail-closed (leakage re-audit, eval v2 text): a pool row without "unseen": true is refused (every pool selected from
is generation 0-3, a pilot-like intermediate, or eval's unseen n-gram/held-out pools); --val-nll-sha256, when given
(every generation after 0: the sha256 generation 0's commit point recorded), must match the --val-nll file. Writes <out>/samples/{index.jsonl,*.abc}
and <out>/selection.json. Re-running with the same inputs writes the same bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import random
import sys

FORBIDDEN = ("mteval.features", "mteval.classifier", "mteval.report", "mteval.baserates", "mteval.stats",
             "mteval.theory", "mteval.copying", "mteval.render", "mteval.validation", "mteval.arm_e", "mtjudge")


def load_eval(eval_src: str):
    src = os.path.abspath(eval_src)
    if not os.path.isdir(os.path.join(src, "mtselect")):
        raise SystemExit(f"--eval-src {src} has no mtselect/ (snapshot main:eval/src there)")
    sys.path.insert(0, src)
    import mtselect.select as ms  # noqa: E402
    from mteval.io import iter_run  # noqa: E402
    from mteval.piece import parse_abc  # noqa: E402
    if not os.path.abspath(ms.__file__).startswith(src + os.sep):
        raise SystemExit(f"mtselect resolved to {ms.__file__}, not the snapshot {src}")
    return ms, iter_run, parse_abc


def load_callable(spec: str):
    mod, _, fn = spec.partition(":")
    if not mod or not fn:
        raise SystemExit("--coherence must be module:function")
    return getattr(importlib.import_module(mod), fn)


def check_no_detectors() -> None:
    bad = sorted(m for m in sys.modules if any(m == f or m.startswith(f + ".") for f in FORBIDDEN))
    if bad:
        raise SystemExit(f"arm E selection must stay detector-free, but these modules were imported: {bad}")


def novelty_fixed_scale(ms, vecs, ref, extra):
    """mtselect.novelty with the density scale taken from `ref` alone, neighbours from ref + extra."""
    import numpy as np
    from sklearn.neighbors import NearestNeighbors

    mu, sd = ref[:, -1].mean(), ref[:, -1].std() or 1.0

    def scale(x):
        x = x.copy()
        x[:, -1] = ms.DENS_WEIGHT * (x[:, -1] - mu) / sd
        return x

    pool = np.concatenate([ref, extra]) if len(extra) else ref
    nn = NearestNeighbors(n_neighbors=min(ms.KNN, len(pool)), metric="manhattan", algorithm="brute", n_jobs=-1)
    nn.fit(scale(pool))
    dist, _ = nn.kneighbors(scale(vecs))
    return dist.mean(1)


def sha256_file(p: str) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--eval-src", required=True)
    ap.add_argument("--model-src", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
    ap.add_argument("--pool", required=True)
    ap.add_argument("--nll", required=True)
    ap.add_argument("--val-nll", required=True)
    ap.add_argument("--val-nll-sha256", help="sha256 the generation-0 commit point recorded for --val-nll")
    ap.add_argument("--first-use", action="store_true",
                    help="the lineage's first selection (E, generation 0): no commit point holds the val NLL yet; "
                         "every other call must pass --val-nll-sha256")
    ap.add_argument("--test-unpinned", action="store_true",
                    help="tests only: skip pinned_split and the frozen voice-bound check (real data is pinned)")
    ap.add_argument("--train", required=True)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--condition", choices=["E", "E0"], required=True)
    ap.add_argument("--keep", type=int, default=2000)
    ap.add_argument("--lineage-selected", action="append", default=[])
    ap.add_argument("--coherence", required=True)
    ap.add_argument("--coherence-path", action="append", default=[], help="extra sys.path entry (tests' stub module)")
    ap.add_argument("--seed-key", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    import numpy as np

    ms, iter_run, parse_abc = load_eval(a.eval_src)
    from mtcoh.coherence import voice_count
    sys.path.insert(1, os.path.abspath(a.model_src))
    from mtmodel.corpus import LeakageError, check_canonical_abc  # stdlib-only module
    for extra_path in a.coherence_path:
        sys.path.insert(2, os.path.abspath(extra_path))
    coherent = load_callable(a.coherence)
    check_no_detectors()

    if not a.first_use and not a.val_nll_sha256:
        raise SystemExit("--val-nll-sha256 is required (from generation 0's commit point) unless --first-use")
    if a.first_use and a.val_nll_sha256:
        raise SystemExit("--first-use and --val-nll-sha256 exclude each other")
    if a.val_nll_sha256 and sha256_file(a.val_nll) != a.val_nll_sha256:
        raise SystemExit(f"--val-nll {a.val_nll} does not hash to the generation-0 commit point's {a.val_nll_sha256}")
    pool_items = sorted(iter_run(a.pool), key=lambda it: it.id)
    marked = [it.id for it in pool_items if it.meta.get("unseen") is not True]
    if marked or not pool_items:
        raise SystemExit(f"pool {a.pool}: {len(marked)} rows lack \"unseen\": true (e.g. {marked[:1]}) or it is "
                         f"empty; arm E selects only from unseen pools")
    nll = {r["sample_id"]: float(r["nll"]) for r in map(json.loads, open(a.nll)) if r.get("nll") is not None}
    val = np.array([float(r["nll"]) for r in map(json.loads, open(a.val_nll)) if r.get("nll") is not None])
    floor = float(np.percentile(val, 90))
    ref, ref_sha = ms.reference_set(a.train, a.experiment)
    pinned = None
    if not a.test_unpinned:  # SF-9: the reference split is the pinned build's, and the bound is the frozen one
        from mtselect.inputs import pinned_split
        from mtcoh.frozen import numbers
        pinned = pinned_split(a.train)
    lo, hi = ms.reference_voice_bounds(a.train, a.experiment)
    if not a.test_unpinned:
        frozen = tuple(int(x) for x in numbers()["experiments"][a.experiment]["voice_bounds"])
        if (lo, hi) != frozen:
            raise SystemExit(f"live voice bounds {(lo, hi)} differ from frozen_numbers.json {frozen}; refusing")
    check_no_detectors()  # again, after the late imports

    extra, extra_ids = [], []
    for d in a.lineage_selected:
        for it in iter_run(d):
            v = ms.descriptors(parse_abc(it.abc or ""))
            if v is not None:
                extra.append(v)
                extra_ids.append(it.id)
    extra = np.array(extra) if extra else np.zeros((0, ref.shape[1]))

    counts = {"pool": 0, "no_nll": 0, "above_nll_floor": 0, "not_canonical": 0, "not_coherent": 0,
              "voices_out_of_bounds": 0, "no_attacks": 0, "candidates": 0}
    cand, vecs = [], []
    for it in pool_items:
        counts["pool"] += 1
        if it.id not in nll:
            counts["no_nll"] += 1
            continue
        if nll[it.id] > floor:
            counts["above_nll_floor"] += 1
            continue
        text = it.abc or ""
        try:
            check_canonical_abc(text, it.id)
        except LeakageError:
            counts["not_canonical"] += 1
            continue
        if not coherent(text):
            counts["not_coherent"] += 1
            continue
        piece = parse_abc(text)
        if not lo <= voice_count(piece) <= hi:
            counts["voices_out_of_bounds"] += 1
            continue
        v = ms.descriptors(piece)
        if v is None:
            counts["no_attacks"] += 1
            continue
        cand.append(it)
        vecs.append(v)
    counts["candidates"] = len(cand)

    if a.condition == "E":
        nov = novelty_fixed_scale(ms, np.array(vecs), ref, extra) if vecs else np.zeros(0)
        order = sorted(range(len(cand)), key=lambda i: (-nov[i], cand[i].id))
    else:
        nov = None
        order = list(range(len(cand)))
        random.Random(a.seed_key).shuffle(order)
    kept = order[: a.keep]

    sdir = os.path.join(a.out, "samples")
    os.makedirs(sdir, exist_ok=True)
    with open(os.path.join(sdir, "index.jsonl.tmp"), "w", encoding="utf-8") as idx:
        for rank, i in enumerate(kept):
            it = cand[i]
            row = dict(it.meta, selection=a.condition, rank=rank, nll_gen0=nll[it.id],
                       novelty=None if nov is None else round(float(nov[i]), 6),
                       selected_from=os.path.basename(os.path.normpath(a.pool)))
            idx.write(json.dumps(row, sort_keys=True) + "\n")
            with open(os.path.join(sdir, f"{it.id}.abc"), "w", encoding="utf-8") as fh:
                fh.write(it.abc or "")
    os.replace(os.path.join(sdir, "index.jsonl.tmp"), os.path.join(sdir, "index.jsonl"))
    summary = {"condition": a.condition, "seed_key": a.seed_key, "keep": a.keep, "kept": len(kept),
               "shortfall": max(0, a.keep - len(kept)), "floor_nll_p90_val_gen0": floor, "counts": counts,
               "voice_bounds_p1_p99": [lo, hi], "train_pinned": pinned, "test_unpinned": a.test_unpinned,
               "val_nll_sha256_checked": a.val_nll_sha256, "reference_ids_sha256": ref_sha, "reference_n": int(len(ref)),
               "lineage_selected": [os.path.abspath(d) for d in a.lineage_selected],
               "lineage_selected_n": len(extra_ids), "coherence": a.coherence,
               "eval_src": os.path.abspath(a.eval_src), "pool": os.path.abspath(a.pool),
               "nll": {"path": os.path.abspath(a.nll), "sha256": sha256_file(a.nll)},
               "val_nll": {"path": os.path.abspath(a.val_nll), "sha256": sha256_file(a.val_nll)},
               "train": os.path.abspath(a.train)}
    with open(os.path.join(a.out, "selection.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
    print(json.dumps({k: summary[k] for k in ("condition", "kept", "shortfall", "counts")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
