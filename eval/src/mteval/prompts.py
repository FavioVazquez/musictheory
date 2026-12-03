"""Draw the arm B / B0 prompt lists from a data build (PREREGISTRATION section 3, prereg.json "prompts").

Metadata only: a record is chosen from its id, split, experiment membership, year and data-lane tags. No feature,
detector, classifier or trend quantity is read (a test enforces that this module imports none of them), so the draw
cannot favour pieces that already look "jazzy".

Rule (draft-3):
  * pool = the experiment's val + test records (held out from training) whose tags name the category; calib1890 also
    requires year <= 1890 and no rag/cakewalk/coon_song tag; B0 (control) records carry no ingredient tag and are not
    by a composer with a rag/cakewalk-tagged work anywhere in the build; the piece needs at least `min_continuation_bars` bars after the
    prompt bars;
  * prompt = the header plus the first `bars` bars, plus a leading pickup bar when the first bar is shorter than its
    metre; `prompt_bars` records the number of bars in the prompt (4 or 5), which the report strips before scoring;
  * per category: n = min(per_category, pool size); a category whose pool is smaller than `min_prompts_per_category`
    is dropped from the arm (reported, never back-filled from another category); categories are drawn scarcest first
    (fewest eligible records, ties in prereg order) and a record is used at most once per arm;
  * the draw is random.Random(f"{seed}|{experiment}|{arm}|{category}").sample(pool sorted by id, n), and the list is
    ordered by prereg category order, then prompt_id. Sampling cycles the list (sample i uses prompt i % len), so
    every prompt gets the same number of samples up to one.
"""

from __future__ import annotations

import hashlib
import json
import os
import random

from .baselines import first_bars
from .io import iter_jsonl
from .piece import parse_abc


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _pickup(abc: str) -> bool:
    p = parse_abc(abc)
    if not p.bars:
        return False
    b = p.bars[0]
    return b.nominal is not None and b.length < b.nominal


def _body_lines(abc: str) -> int:
    return sum(1 for ln in abc.strip("\n").split("\n") if ln and not (len(ln) > 1 and ln[1] == ":" and ln[0].isalpha()))


def _counts(values) -> dict[str, int]:
    """Concentration report: how many drawn prompts share a source or a composer (None -> "(none)")."""
    out: dict[str, int] = {}
    for v in values:
        out[str(v) if v else "(none)"] = out.get(str(v) if v else "(none)", 0) + 1
    return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))


def draw(build: str, experiment: str, arm: str, prereg: dict) -> tuple[list[dict], dict]:
    cfg = prereg["prompts"]
    cats = cfg["categories"] if arm == "B" else cfg["control_categories"]
    excluded_cats = set(cfg.get("calib1890_excluded_categories", [])) if experiment == "calib1890" else set()
    excluded_tags = {t for c in excluded_cats for t in cats.get(c, cfg["categories"].get(c, []))}
    excluded_tags |= set(cfg.get("calib1890_excluded_tags", [])) if experiment == "calib1890" else set()
    ingredient = {t for ts in cfg["categories"].values() for t in ts}
    if arm == "B0":  # a control prompt carries no ingredient tag (e.g. a ragtime waltz is not a waltz control)
        excluded_tags |= ingredient
    bars = int(cfg["bars"])
    per_cat = int(cfg["per_category"])
    min_n = int(cfg["min_prompts_per_category"])
    min_cont = int(cfg["min_continuation_bars"])
    max_year = cfg.get("max_year", {}).get(experiment)
    seed = int(cfg["seed"])
    rag_composers: set[str] = set()
    if arm == "B0":  # nor is any work by a composer with a rag/cakewalk in the build (Joplin's Augustan Club Waltz)
        rag_tags = {t for c in cfg.get("b0_exclude_composers_of", []) for t in cfg["categories"][c]}
        for split in ("train", "val", "test"):
            for it in iter_jsonl(os.path.join(build, f"{split}.jsonl")):
                if it.meta.get("composer") and set(it.meta.get("tags") or []) & rag_tags:
                    rag_composers.add(it.meta["composer"])
    recs = []
    for split in cfg["source_splits"]:
        for it in iter_jsonl(os.path.join(build, f"{split}.jsonl"), experiment):
            if not it.abc:
                continue
            tags = set(it.meta.get("tags") or [])
            if tags & excluded_tags or (it.meta.get("composer") in rag_composers):
                continue
            if max_year is not None and (it.meta.get("year") is None or int(it.meta["year"]) > max_year):
                continue
            recs.append((it, split, tags))
    recs.sort(key=lambda r: r[0].id)
    used: set[str] = set()
    rows: list[dict] = []
    summary = {"build": os.path.basename(os.path.normpath(build)), "experiment": experiment, "arm": arm,
               "inputs_sha256": {f"{sp}.jsonl": _sha(os.path.join(build, f"{sp}.jsonl"))
                                 for sp in sorted(set(cfg["source_splits"]) | ({"train"} if arm == "B0" else set()))},
               "excluded_composers": sorted(rag_composers), "categories": {}}
    pools: dict[str, list] = {}
    for cat, ctags in cats.items():
        if cat in excluded_cats:
            continue
        pool = []
        for it, split, tags in recs:
            if not (tags & set(ctags)):
                continue
            k = bars + (1 if _pickup(it.abc) else 0)
            if _body_lines(it.abc) < k + min_cont:
                continue
            pool.append((it, split, k))
        pools[cat] = pool
    order = list(cats)
    # scarcest category first, so a record carrying two tags (a Joplin rag also tagged march) serves the rarer one
    for cat in sorted(pools, key=lambda c: (len(pools[c]), order.index(c))):
        pool = [p for p in pools[cat] if p[0].id not in used]
        if len(pool) < min_n:
            summary["categories"][cat] = {"status": f"dropped: {len(pool)} eligible < {min_n}", "eligible": len(pool)}
            continue
        n = min(per_cat, len(pool))
        chosen = random.Random(f"{seed}|{experiment}|{arm}|{cat}").sample(pool, n)
        for i, (it, split, k) in enumerate(chosen):
            used.add(it.id)
            rows.append({"prompt_id": f"{arm}-{experiment}-{cat}-{i:02d}", "source_id": it.id, "prompt_bars": k,
                         "category": cat, "experiment": experiment, "source_split": split,
                         "source_year": it.meta.get("year"), "abc": first_bars(it.abc, k)})
        summary["categories"][cat] = {"status": "ok" if n == per_cat else f"short: {n} prompts",
                                      "eligible": len(pool), "drawn": n,
                                      "sources": _counts(it.meta.get("source") for it, _, _ in chosen),
                                      "composers": _counts(it.meta.get("composer") for it, _, _ in chosen)}
    for cat in excluded_cats & set(cats):
        summary["categories"][cat] = {"status": "excluded for this experiment"}
    rows.sort(key=lambda r: (order.index(r["category"]), r["prompt_id"]))
    summary["n_prompts"] = len(rows)
    return rows, summary


def write(rows: list[dict], summary: dict, out: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    text = "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    summary = dict(summary, sha256=hashlib.sha256(text.encode()).hexdigest())
    with open(out.removesuffix(".jsonl") + ".summary.json", "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    return summary["sha256"]
