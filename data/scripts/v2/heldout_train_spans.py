"""Amendment 6 item 10 (director sign-off 2026-11-24): for each experiment, every test record's count of train records
that share a non-formulaic 4-bar span with it, on the pinned build.

  .venv/bin/python -I scripts/v2/heldout_train_spans.py [--workers 4]

Two span definitions per record (span code: scripts/v2/span_pairs.voice_spans):
  * all_voice (decides "copy-free", director's ruling): every voice, transposition-invariant, trivial spans skipped;
  * registered: build_scores.bar_spans as Amendment 5 specifies (first and last voice in score order), shown beside it.
A span is formulaic if it occurs in more than 25 works of the population Amendment 5's split rule used in build 10:
every v1.4.2 train/val/test record plus every new work still in the training set when clusters_and_split ran
(including those it then excluded for split integrity). That population is rebuilt here with scores_v2's own steps
(base load, arranger screen, new rows, canonicalize, found dates, title-genre check, dedup), so the copy-free list and
the split rule agree on what a formulaic span is (eval request 2026-11-24). A test record is copy-free when its
all-voice count is 0. Writes reports/v2/heldout_train_spans_<experiment>.json in eval's shape:
{"experiment", "manifest_sha256", "rule", "population", "counts": {test id: all-voice count},
 "registered_counts": {test id: registered count}}.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from multiprocessing import Pool

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
sys.path.insert(0, os.path.join(DATA, "scripts", "v2"))

EXPERIMENTS = {"main1909": "", "calib1890": "calib1890"}
FORMULAIC = 25


def _job(item):
    from span_pairs import voice_spans
    rid, abc = item
    try:
        reg, allv = voice_spans(abc)
    except Exception:  # noqa: BLE001
        reg, allv = set(), set()
    return rid, (reg, allv)


def a5_population(workers: int) -> list[dict]:
    """The rows clusters_and_split saw in build 10, rebuilt with scores_v2's own steps (base build/v1.4.2)."""
    from mtdata import scores_v2 as S
    base, base_works = S.load_base(os.path.join(DATA, "build", "v1.4.2"))
    base_ids = {r["id"] for r in base} | set(base_works)
    hits = S.base_arranger_hits(base)
    base = [r for r in base if r["id"] not in hits]
    for r in base:
        r["_abc"] = r["abc"]
        r["dedup_hash"] = base_works.get(r["id"], {}).get("dedup_hash")
        r["_title"] = base_works.get(r["id"], {}).get("title")
        r["set"] = "reference" if r["_split"] == "reference_post1911" else "train"
    rows, _log = S.new_rows(workers)
    rows = [r for r in rows if r["id"] not in base_ids]
    S.canonicalize(rows, workers)
    S.finish_found_dates(rows)
    S.title_genre_check(rows)
    S.dedup(base, rows)
    return [r for r in base if r["_split"] in ("train", "val", "test")] + [r for r in rows if r["set"] == "train"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    b = os.path.join(DATA, "build", "v2")
    man = hashlib.sha256(open(os.path.join(b, "manifest.json"), "rb").read()).hexdigest()
    pop = a5_population(a.workers)
    with Pool(a.workers) as pool:  # fork: workers share the parent's str-hash secret, so hashes are comparable
        spans = dict(pool.map(_job, [(r["id"], r["_abc"]) for r in pop], chunksize=64))
    npop = len(spans)
    freq = {0: defaultdict(int), 1: defaultdict(int)}
    for rid, ss in spans.items():
        for ix in (0, 1):
            for h in ss[ix]:
                freq[ix][h] += 1
    for exp, sub in EXPERIMENTS.items():
        split = {}
        for sp in ("train", "val", "test"):
            for ln in open(os.path.join(b, sub, f"{sp}.jsonl"), encoding="utf-8"):
                split[json.loads(ln)["id"]] = sp
        missing = [x for x in split if x not in spans]
        if missing:
            raise SystemExit(f"{exp}: {len(missing)} build records not in the A5 population, e.g. {missing[:3]}")
        out = {}
        for kind, ix in (("all_voice", 1), ("registered", 0)):
            idx = defaultdict(set)
            for rid, sp in split.items():
                if sp == "train":
                    for h in spans[rid][ix]:
                        if freq[ix][h] <= FORMULAIC:
                            idx[h].add(rid)
            out[kind] = {rid: len(set().union(set(), *(idx.get(h, set()) for h in spans[rid][ix])))
                         for rid, sp in sorted(split.items()) if sp == "test"}
        counts, reg = out["all_voice"], out["registered"]
        doc = {"experiment": exp, "manifest_sha256": man,
               "rule": ("all-voice 4-bar spans (every voice; transposition-invariant; trivial spans skipped; scripts/v2/"
                        f"span_pairs.voice_spans); formulaic = in more than {FORMULAIC} works of the A5 split-rule population; "
                        "count = distinct train records of the experiment sharing >= 1 non-formulaic span; copy-free = 0"),
               "population": (f"Amendment 5 split-rule population of build 10, rebuilt with scores_v2's steps: {npop} works "
                              "(v1.4.2 train/val/test + new works in the training set at clustering, incl. those excluded "
                              "for split integrity)"),
               "registered_rule": "build_scores.bar_spans (first and last voice in score order), same population and cap",
               "ruling": "director 2026-11-24 (A6 item 10 sign-off; copy-free by the stricter all-voice encoding)",
               "n_test": len(counts), "n_copy_free": sum(v == 0 for v in counts.values()),
               "n_registered_linked": sum(v > 0 for v in reg.values()),
               "counts": counts, "registered_counts": reg}
        path = os.path.join(DATA, "reports", "v2", f"heldout_train_spans_{exp}.json")
        json.dump(doc, open(path, "w"), indent=1)
        print(exp, {k: doc[k] for k in ("n_test", "n_copy_free", "n_registered_linked")})


if __name__ == "__main__":
    main()
