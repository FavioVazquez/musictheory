"""Command line: `uv run eval <command> ...` (run from eval/). See eval/README.md for the full workflow."""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # eval/
DEFAULT_PREREG = os.path.join(HERE, "prereg.json")


def cmd_features(a):
    from .extract import extract, save
    from .io import iter_any

    if os.path.isdir(a.src):
        # a generation run: detectors may only see it once it is frozen (charter rule 4)
        from .freezing import check_frozen
        from .io import iter_run

        ok, msg, _ = check_frozen(a.src, a.frozen_dir)
        arms = {str(it.meta.get("arm")) for it in iter_run(a.src)}
        import json as _json

        conf = {k for k, v in _json.load(open(DEFAULT_PREREG))["arms"].items() if v.get("confirmatory")}
        if not ok and (arms & conf or not a.allow_unfrozen):
            raise SystemExit(f"{a.src} is not frozen ({msg}); detectors run only on frozen runs "
                             "(--allow-unfrozen works only for runs without confirmatory arms)")
    df = extract(list(iter_any(a.src, a.experiment, a.limit)), workers=a.workers)
    out = a.out or os.path.join(HERE, "out", "features.parquet")
    save(df, out)
    err = (df["error"] != "").sum() if "error" in df else 0
    print(f"{len(df)} pieces -> {out} ({err} errors)")


def cmd_freeze(a):
    from .freezing import freeze

    path = freeze(a.run, a.frozen_dir, relative_keys=a.relative_keys)
    print(f"{path}\nNext: git add {path} && git commit (the report refuses runs whose manifest is not committed)")


def cmd_index(a):
    from .copying import CopyIndex
    from .io import iter_jsonl
    from .piece import parse_abc

    items = ((it.id, parse_abc(it.abc)) for it in iter_jsonl(a.corpus, a.experiment) if it.abc)
    idx = CopyIndex.build(items, k=a.k)
    idx.save(a.out)
    print(f"index: {len(idx.ids)} pieces, {len(idx.hashes)} {a.k}-grams -> {a.out}")


def _sha(path: str) -> str:
    import hashlib

    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_baseline(a):
    from .baselines import first_bars, generate, write_run
    from .io import iter_jsonl

    held_kinds = ("real_continuation", "heldout_pool")
    base = os.path.basename(a.corpus)
    if a.kind in held_kinds:
        if base not in ("val.jsonl", "test.jsonl"):
            raise SystemExit(f"{a.kind} reads held-out pieces: --corpus must be val.jsonl or test.jsonl")
    elif base != "train.jsonl" and not a.dev:
        raise SystemExit("baselines are trained on the training split only: --corpus must be train.jsonl")
    if a.max_train and not a.dev:
        raise SystemExit("--max-train is not pre-registered (use --dev for development)")
    meta = {"train_seed": a.seed, "experiment": a.experiment, "corpus_file": base, "corpus_sha256": _sha(a.corpus)}
    if a.lineage_seed is not None:  # v2 arm E n-gram lineage / heldout analogue: the lineage is the cluster
        if a.kind == "ngram":  # pool seed computed, never free (v2 section 12.2; leakage audit N-7)
            if a.generation is None:
                raise SystemExit("--lineage-seed needs --generation")
            want = 100_000_000 + (50_000_000 if a.experiment == "calib1890" else 0) + 1_000_000 * a.lineage_seed \
                + 10_000 * (10 + a.generation)
            if a.seed != want:
                raise SystemExit(f"n-gram lineage pool seed must be {want} (got --seed {a.seed})")
        meta.update(train_seed=a.lineage_seed, lineage_seed=a.lineage_seed, generation=a.generation)
    if a.unseen and a.kind == "ngram" and a.lineage_seed is None:
        raise SystemExit("--unseen n-gram pools are arm E lineage pools: give --lineage-seed and --generation")
    if a.unseen:  # v2 section 0.6: pools of generations 0-3 are refused by every detector until the reports are final
        meta["unseen"] = True
    if a.extra_corpus and (a.kind != "ngram" or a.prompts):
        raise SystemExit("--extra-corpus is only for the unconditional n-gram lineage (v2 section 12.2)")
    prompts = None
    if a.prompts:
        prompts = [__import__("json").loads(l) for l in open(a.prompts) if l.strip()]
        meta["prompts_sha256"] = _sha(a.prompts)
    if a.kind in held_kinds:
        recs = {it.id: it for it in iter_jsonl(a.corpus, a.experiment) if it.abc}
        if a.kind == "real_continuation":  # prompts are drawn from val + test (prereg prompts.source_splits)
            for sib in ("val.jsonl", "test.jsonl"):
                sp = os.path.join(os.path.dirname(a.corpus), sib)
                if sib != base and os.path.exists(sp):
                    recs.update({it.id: it for it in iter_jsonl(sp, a.experiment) if it.abc})
            missing = [pr["source_id"] for pr in prompts or [] if pr["source_id"] not in recs]
            if missing:
                raise SystemExit(f"{len(missing)} prompt sources not in the held-out files, e.g. {missing[0]}")
        if a.kind == "heldout_pool":
            ids = sorted(recs)
            samples = [recs[i].abc for i in ids]
            rows = [{"source_id": i} for i in ids]
        else:
            if not prompts:
                raise SystemExit("real_continuation needs --prompts")
            samples, rows = [], []
            for pr in prompts:
                if pr["source_id"] in recs:
                    samples.append(recs[pr["source_id"]].abc)
                    rows.append({"prompt_id": pr["prompt_id"], "prompt_bars": pr["prompt_bars"],
                                 "prompt_category": pr.get("category"), "prompt_source_id": pr["source_id"]})
        write_run(a.out, a.kind, samples, a.seed, meta, rows)
        print(f"{len(samples)} {a.kind} pieces -> {a.out}")
        return
    texts = [it.abc for it in iter_jsonl(a.corpus, a.experiment) if it.abc]
    if a.extra_corpus:  # the lineage's own earlier selections (kept run dirs), added to the training texts
        from .io import iter_run

        meta["extra_corpus"] = []
        for d in a.extra_corpus:
            sdir = os.path.join(d, "samples") if os.path.isdir(os.path.join(d, "samples")) else d
            add = [it.abc for it in iter_run(d) if it.abc]
            texts += add
            meta["extra_corpus"].append({"dir": os.path.basename(os.path.normpath(d)), "n": len(add),
                                         "index_sha256": _sha(os.path.join(sdir, "index.jsonl"))})
    if a.max_train and len(texts) > a.max_train:
        import random

        texts = random.Random(a.seed).sample(texts, a.max_train)
    arm = f"{a.kind}{a.order}" if a.kind == "ngram" else a.kind
    rows = None
    ptexts = None
    if prompts:
        if a.kind != "ngram":
            raise SystemExit("--prompts is only for the n-gram baseline")
        arm += "p"
        ptexts = [pr.get("abc") or "" for pr in prompts]
        rows = [{"prompt_id": prompts[i % len(prompts)]["prompt_id"],
                 "prompt_bars": prompts[i % len(prompts)]["prompt_bars"],
                 "prompt_category": prompts[i % len(prompts)].get("category"),
                 "prompt_source_id": prompts[i % len(prompts)].get("source_id")} for i in range(a.n)]
    samples = generate(a.kind, texts, a.n, a.seed, a.order, ptexts)
    write_run(a.out, arm, samples, a.seed, meta, rows)
    _ = first_bars
    print(f"{len(samples)} {arm} samples -> {a.out}")


def cmd_classifier(a):
    from .classifier import feature_columns, progress, save, sequence_tokens, train
    from .extract import load
    from .io import iter_jsonl
    from .piece import parse_abc

    pos = load(a.ref_features)
    neg = load(a.neg_features)
    held = load(a.heldout_features) if a.heldout_features else None
    pos = pos[pos.get("error", "") == ""]
    neg = neg[neg.get("error", "") == ""]
    if a.experiment:
        neg = neg[neg["experiments"].fillna("").str.contains(a.experiment)]
    if a.max_neg and len(neg) > a.max_neg:
        neg = neg.sample(a.max_neg, random_state=0)
    gkey = a.group_key
    pg = pos.get(gkey, pos["id"]).fillna(pos["id"]).astype(str).tolist()
    ng = neg.get(gkey, neg["id"]).fillna(neg["id"]).astype(str).tolist()
    if a.kind == "features":
        cols = feature_columns(pd_concat(pos, neg))
        clf = train("features", pos, neg, pg, ng, held, columns=cols)
    else:
        texts = {}
        for src in (a.ref_jsonl, a.neg_jsonl, a.heldout_jsonl):
            if src:
                for it in iter_jsonl(src):
                    texts[it.id] = it.abc
        progress("sequence: texts loaded")
        P = [sequence_tokens(parse_abc(texts[i])) for i in pos["id"] if i in texts]
        progress("sequence: reference tokens done")
        N = [sequence_tokens(parse_abc(texts[i])) for i in neg["id"] if i in texts]
        progress("sequence: negative tokens done")
        H = [sequence_tokens(parse_abc(texts[i])) for i in held["id"] if i in texts] if held is not None else None
        progress("sequence: held-out tokens done")
        pg = [g for g, i in zip(pg, pos["id"]) if i in texts]
        ng = [g for g, i in zip(ng, neg["id"]) if i in texts]
        clf = train("sequence", P, N, pg, ng, H)
    save(clf, a.out)
    print(json.dumps({"out": a.out, "threshold": clf.threshold, **clf.metrics}, indent=1))


def pd_concat(*dfs):
    import pandas as pd

    return pd.concat(dfs, ignore_index=True)


def cmd_baserates(a):
    from .baserates import load_prereg, write_tables
    from .extract import extract, save
    from .io import iter_jsonl

    prereg = load_prereg(a.prereg)
    name = os.path.basename(os.path.normpath(a.build))
    cache = a.cache or os.path.join(HERE, "out", f"build_{name}")
    os.makedirs(cache, exist_ok=True)
    frames = {}
    for split in ("train", "val", "test", "reference_post1911"):
        src = os.path.join(a.build, f"{split}.jsonl")
        if split == "reference_post1911":
            # ARCHITECTURE.md (2026-11-21): eval-only references live in <build>/eval_only/
            alt = os.path.join(a.build, "eval_only", f"{split}.jsonl")
            src = alt if os.path.exists(alt) else src
        if not os.path.exists(src) or os.path.getsize(src) == 0:
            continue
        out = os.path.join(cache, f"features_{split}.parquet")
        cached = None
        if os.path.exists(out) and not a.force:
            from .extract import load
            from .features import FEATURE_VERSION

            cached = load(out)
            if "feature_version" not in cached or set(cached["feature_version"].astype(str)) != {FEATURE_VERSION}:
                cached = None  # computed by an older detector version
        if cached is not None:
            frames[split] = cached
        else:
            frames[split] = extract(list(iter_jsonl(src, limit=a.limit)), workers=a.workers, split=split)
            save(frames[split], out)
        print(f"{split}: {len(frames[split])} pieces", file=sys.stderr)
    heldout = {}
    if "val" in frames or "test" in frames:
        import pandas as pd

        h = pd.concat([frames[s] for s in ("val", "test") if s in frames], ignore_index=True)
        for exp in ("main1909", "calib1890"):
            sel = h[h["experiments"].fillna("").apply(lambda v: exp in str(v).split(","))]
            if len(sel):
                heldout[exp] = sel
    results = a.results or os.path.join(HERE, "results", f"baserates_{name}")
    extra = [f"Feature cache: `{os.path.relpath(cache, HERE)}` (not committed; data curation and prompt choice must "
             "never read it). Held-out = val + test splits, per experiment.", ""]
    for spec in a.copy_index or []:
        exp, path = spec.split("=", 1)
        from .baserates import heldout_copy_rates

        extra += heldout_copy_rates(a.build, exp, path, results, a.workers)
    write_tables(results, f"data build {name}", frames["train"], heldout, prereg, extra)
    print(f"tables -> {results}")


def cmd_music21(a):
    from .baserates import load_prereg, write_tables
    from .extract import extract, save
    from .io import iter_music21_dated

    prereg = load_prereg(a.prereg)
    items = list(iter_music21_dated(a.limit))
    df = extract(items, workers=a.workers)
    cache = os.path.join(HERE, "out", "music21")
    save(df, os.path.join(cache, "features.parquet"))
    res = a.results or os.path.join(HERE, "results", "music21_validation")
    pre = df[df["bucket"] == "pre1910"].copy()
    pre["experiments"] = "music21_pre1910"
    write_tables(res, "music21 bundled corpus (validation only)", pre, pre, prereg,
                 ["Validation of the detectors on dated pieces bundled with music21 10.5.2 before the real corpus "
                  "exists. Dates: see `MUSIC21_DATED` / `MUSIC21_COLLECTIONS` in src/mteval/io.py. 'Held-out' FPRs "
                  "below are computed on all pre-1910 items (nothing here is training data).", ""])
    from .validation import single_piece_table

    with open(os.path.join(res, "README.md"), "a", encoding="utf-8") as fh:
        fh.write("\n" + single_piece_table(df) + "\n")
    print(f"{len(df)} items; tables -> {res}")


def cmd_prompts(a):
    from .baserates import load_prereg
    from .prompts import draw, write

    prereg = load_prereg(a.prereg)
    arms = ["B", "B0"] if a.arm == "both" else [a.arm]
    for arm in arms:
        rows, summary = draw(a.build, a.experiment, arm, prereg)
        out = os.path.join(a.out_dir, f"{arm}_{a.experiment}.jsonl")
        sha = write(rows, summary, out)
        print(f"{arm} {a.experiment}: {len(rows)} prompts -> {out} (sha256 {sha[:16]})")
        for cat, info in summary["categories"].items():
            print(f"  {cat}: {info}")


def cmd_report(a):
    from .render import render_files
    from .report import build_report

    rep = build_report(a)
    os.makedirs(a.out, exist_ok=True)
    rj = os.path.join(a.out, "report.json")
    with open(rj, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=str)
    md, tables = render_files(rj, prereg_path=a.prereg, training_facts=a.training_facts)
    print(f"report -> {rj}, {md}, {len(tables)} tables in {os.path.dirname(tables[0]) if tables else '-'}")


def cmd_report_v2(a):
    from .report_v2 import build_report_v2

    from .render_v2 import render_v2_files

    rep = build_report_v2(a)
    rj = os.path.join(a.out, "report.json")
    with open(rj, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=str)
    print(f"report -> {rj}, {render_v2_files(rj)}")


def cmd_report_v2_s6_refresh(a):
    """Re-apply the report's own S6-auto block (report_v2.apply_s6) to a finished report.json with a corrected scores
    file; nothing else in the report reads S6. Writes a new report.json and report.md; the input stays as written."""
    from .render_v2 import render_v2_files
    from .report_v2 import apply_s6, sensitivity_settings

    rep = json.load(open(a.report, encoding="utf-8"))
    before = json.loads(json.dumps(rep))
    pre = json.load(open(os.path.join(os.path.dirname(os.path.abspath(a.report)), "prereg_effective.json")))
    st = sensitivity_settings(rep.get("sensitivity"), pre)
    old = (rep.get("s6_auto") or {}).get("status")
    apply_s6(rep, a.s6_scores, rep["experiment"], st["exclude_sources"], a.build_dir, pre["n_boot"],
             list(rep.get("runs") or {}))
    from .report_v2 import s6_refresh_checks

    rec_raw = open(a.gate_record, "rb").read()
    bad = s6_refresh_checks(before, rep, json.loads(rec_raw))
    if bad:
        raise SystemExit(f"{a.report}: refresh refused: " + "; ".join(bad))
    import hashlib

    rep["s6_auto"]["refreshed"] = {"reason": a.reason, "previous_status": old, "checks": "passed",
                                   "gate_record": os.path.basename(a.gate_record),
                                   "gate_record_sha256": hashlib.sha256(rec_raw).hexdigest()}
    if os.path.abspath(a.out) == os.path.abspath(a.report):
        raise SystemExit("--out must be a new file (the report stays as written)")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(rep, fh, indent=1, default=str)
    print(f"{a.out} {render_v2_files(a.out, os.path.splitext(a.out)[0] + '.md')} status {old} -> "
          f"{rep['s6_auto']['status']}")


def cmd_report_v2_merge(a):
    from .report_v2 import merge_sensitivities, proto_blues_ids, split_policies

    prim = json.load(open(a.primary, encoding="utf-8"))
    if prim.get("sensitivity"):
        raise SystemExit(f"{a.primary} is the {prim['sensitivity']!r} sensitivity, not the confirmatory report")
    variants = {}
    for spec in a.variant:
        name, _, path = spec.partition("=")
        v = json.load(open(path, encoding="utf-8"))
        if v.get("sensitivity") != name:
            raise SystemExit(f"{path} was built as {v.get('sensitivity')!r}, not {name!r}")
        variants[name] = v
    ids = proto_blues_ids(a.build_dir)
    sp = split_policies(a.split_policies, a.split_policies_sha256) if a.split_policies else None
    out = merge_sensitivities(prim, variants, proto_blues={"n_excluded": len(ids)}, split_policies=sp,
                              report_facts_path=a.report_facts, s6_published_dir=a.s6_published_dir)
    if os.path.abspath(a.out) == os.path.abspath(a.primary):
        raise SystemExit("--out must be a new file (the primary report stays as written)")
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, default=str)
    from .render_v2 import render_v2_files

    md = render_v2_files(a.out, os.path.splitext(a.out)[0] + ".md")
    print(f"merged {sorted(out['sensitivities'])} -> {a.out}, {md}")


def cmd_s6_gate_batches(a):
    """S6-auto validation gate (v2 section 14.3): the real-piece sets from the pinned build, an ids-only manifest, and
    one experiment's judge-1 gate batches (every set listed for judge 1 there). Builds files only; running the judge
    waits for the owner's go-ahead (prereg.json s6_auto.owner_asked_before_batches)."""
    from mtjudge.s6 import build_batches
    from mtjudge.sets import buildable, build_sets, check_pinned, gate_items, write_manifest
    from mtselect.protocol import effective

    msha = check_pinned(a.build)
    out = build_sets(a.build)
    m = write_manifest(a.sets_out, out, msha)
    sets_for = effective(a.prereg)["s6_auto"]["gate"]["sets_per_judge_experiment"]["judge1"][a.experiment]
    items, skipped = gate_items(out["sets"], a.experiment, sets_for)
    pre, bad_pre = buildable(out["anchors_pre"][a.experiment], "anchor_pre")
    post, bad_post = buildable(out["anchors_post"], "anchor_post")
    r = build_batches(items, pre, post, f"v2:{a.experiment}:gate", a.batches_out, a.keys_out)
    print(json.dumps({"experiment": a.experiment, "sets": sets_for, "counts": m["counts"], "gate_items": len(items),
                      "unbuildable": {g: len(v) for g, v in skipped.items()},
                      "anchors_unbuildable": [len(bad_pre), len(bad_post)], **{k: r[k] for k in ("n_batches",
                                                                                                    "n_codes")}}))


def cmd_s6_scored_batches(a):
    """S6-auto scored sets (v2 section 14.4): one experiment's judge-1 batches over every scored group, pooled. Every
    judged run dir must be frozen on main. --dry-run builds nothing and prints counts only."""
    from mtcoh.frozen import numbers
    from mtjudge.s6 import build_batches
    from mtjudge.scored import scored_analysis
    from mtselect.protocol import effective

    from .copying import CopyIndex

    pre = effective(a.prereg)
    # the order is the protocol's (Amendment 7: per seed), never a free choice
    rule = pre["s6_auto"]["scored_sets"]["rule"]
    order = "per_seed" if rule.startswith("per seed") else "literal"
    if a.order and a.order != order:
        raise SystemExit(f"--order {a.order}: the protocol's scored-set rule is {order} ({rule[:60]}...)")
    a.order = order
    floors = numbers()["experiments"][a.experiment]["floors"]
    r = scored_analysis(a.experiment, a.gen_runs, a.eval_runs, a.frozen_dir, a.build, a.gate_sets, a.order, floors,
                        CopyIndex.load(a.index), pre["copy"]["disqualify_bars"], dry_run=a.dry_run)
    summary = {k: r[k] for k in ("experiment", "order", "n_scored", "n_batches", "population_computed",
                                 "anchors_unbuildable", "counts", "problems")}
    summary["floors"] = floors
    if a.dry_run:
        print(json.dumps(summary, indent=1))
        return
    if not (a.batches_out and a.keys_out and a.summary_out):
        raise SystemExit("--batches-out, --keys-out and --summary-out are required without --dry-run")
    b = build_batches(r["items"], r["anchors_pre"], r["anchors_post"], f"v2:{a.experiment}:scored", a.batches_out,
                      a.keys_out)
    summary.update({k: b[k] for k in ("n_batches", "n_codes")})
    ids: dict[str, list[str]] = {}
    for x in r["items"]:
        ids.setdefault(x["group"], []).append(x["id"])
    with open(a.summary_out, "w", encoding="utf-8") as fh:
        json.dump(dict(summary, ids=ids), fh, indent=1)
    print(json.dumps({k: summary[k] for k in ("experiment", "order", "n_scored", "n_batches", "n_codes")}))


def cmd_s6_collect(a):
    from mtjudge.s6 import collect_judge1, collect_judge2

    out = {"experiment": a.experiment, "judges": {}, "recognised": [], "meta": {}}
    if getattr(a, "judge1_gate", None) or getattr(a, "judge1_scored", None):  # one analysis, separate run folders
        from mtjudge.s6 import collect_judge1_analysis

        pair = lambda xs: [tuple(x.split("=", 1)) for x in xs or []]  # noqa: E731
        sc, rec, info = collect_judge1_analysis(pair(a.judge1_gate), pair(a.judge1_scored))
        out["judges"]["judge1"], out["recognised"] = sc, sorted(rec)
        out["meta"]["judge1"] = {"label": "score-reading agent", "unit": "year", "measure": "judged_year", **info}
    elif a.judge1_keys:
        sc, rec, info = collect_judge1(a.judge1_keys, a.judge1_runs)
        out["judges"]["judge1"], out["recognised"] = sc, sorted(rec)
        out["meta"]["judge1"] = {"label": "score-reading agent", "unit": "year", "measure": "judged_year", **info}
    if a.judge2_activations:
        j2 = json.load(open(a.prereg))["s6_auto"]["judge2"]
        items = [json.loads(x) for x in open(a.judge2_items) if x.strip()]
        out["judges"]["judge2"] = collect_judge2(a.judge2_activations, items, j2["family_labels"][a.experiment])
        out["meta"]["judge2"] = {"label": "MAEST audio style model", "unit": "probability",
                                 "measure": "ragtime" if a.experiment == "calib1890" else "jazz_family",
                                 "model": {"repo": j2["model"], "revision": j2["revision"]}}
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(a.out)


def cmd_render(a):
    from .render import render_files

    md, tables = render_files(a.report_json, a.out, a.tables_dir, a.prereg, a.training_facts, a.prose)
    print(f"{md}\n" + "\n".join(tables))


def main(argv=None):
    p = argparse.ArgumentParser(prog="eval", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("features", help="feature table for a corpus .jsonl, a run dir, or one file")
    s.add_argument("src")
    s.add_argument("--frozen-dir")
    s.add_argument("--allow-unfrozen", action="store_true")
    s.add_argument("--experiment")
    s.add_argument("--limit", type=int)
    s.add_argument("--workers", type=int)
    s.add_argument("--out")
    s.set_defaults(fn=cmd_features)

    s = sub.add_parser("freeze", help="write eval/frozen/<run>.json (commit it before `report`)")
    s.add_argument("run")
    s.add_argument("--frozen-dir", help="manifest directory (default eval/frozen; must be inside a git repo)")
    s.add_argument("--relative-keys", action="store_true", help="write checkpoint keys repository-relative "
                   "(runs/<run>/...); off by default until the v2 reports are final (arm E's pinned eval reads raw keys)")
    s.set_defaults(fn=cmd_freeze)

    s = sub.add_parser("index", help="build the copy-detection index for a training split")
    s.add_argument("--corpus", required=True)
    s.add_argument("--experiment", required=True)
    s.add_argument("--k", type=int, default=8)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_index)

    s = sub.add_parser("baseline", help="generate a baseline/comparator run")
    s.add_argument("kind", choices=["ngram", "shuffle_bars", "shuffle_pitches", "random", "real_continuation",
                                    "heldout_pool"])
    s.add_argument("--prompts", help="arm B prompt list jsonl {prompt_id, source_id, prompt_bars, category, abc}")
    s.add_argument("--dev", action="store_true", help="development only: allow non-train corpora/--max-train")
    s.add_argument("--corpus", required=True)
    s.add_argument("--experiment", required=True)
    s.add_argument("--n", type=int, default=2000)
    s.add_argument("--seed", type=int, default=101)
    s.add_argument("--order", type=int, default=5)
    s.add_argument("--max-train", type=int)
    s.add_argument("--out", required=True)
    s.add_argument("--unseen", action="store_true", help="v2: mark every row \"unseen\": true (arm E generations 0-3)")
    s.add_argument("--lineage-seed", type=int, help="v2 arm E n-gram lineage: lineage seed (recorded as train_seed)")
    s.add_argument("--generation", type=int, help="v2 arm E n-gram lineage: generation of this pool")
    s.add_argument("--extra-corpus", action="append", default=[],
                   help="v2 n-gram lineage: a kept selection run dir of this lineage, added to the training texts")
    s.set_defaults(fn=cmd_baseline)

    s = sub.add_parser("classifier", help="train an evaluation-only style classifier on 1912-1935 references")
    s.add_argument("kind", choices=["features", "sequence"])
    s.add_argument("--ref-features", required=True)
    s.add_argument("--neg-features", required=True)
    s.add_argument("--heldout-features")
    s.add_argument("--ref-jsonl")
    s.add_argument("--neg-jsonl")
    s.add_argument("--heldout-jsonl")
    s.add_argument("--experiment", default="main1909")
    s.add_argument("--group-key", default="composer")
    s.add_argument("--max-neg", type=int, default=20000)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_classifier)

    s = sub.add_parser("baserates", help="per-decade base rates and detector FPRs for a data build")
    s.add_argument("--build", required=True)
    s.add_argument("--prereg", default=DEFAULT_PREREG)
    s.add_argument("--workers", type=int)
    s.add_argument("--limit", type=int)
    s.add_argument("--cache")
    s.add_argument("--results")
    s.add_argument("--force", action="store_true")
    s.add_argument("--copy-index", action="append", help="EXP=INDEX.npz: also measure held-out copy spans")
    s.set_defaults(fn=cmd_baserates)

    s = sub.add_parser("prompts", help="draw the arm B/B0 prompt lists from a build (metadata only)")
    s.add_argument("--build", required=True)
    s.add_argument("--experiment", required=True, choices=["main1909", "calib1890"])
    s.add_argument("--arm", default="both", choices=["B", "B0", "both"])
    s.add_argument("--prereg", default=DEFAULT_PREREG)
    s.add_argument("--out-dir", default=os.path.join(HERE, "prompts"))
    s.set_defaults(fn=cmd_prompts)

    s = sub.add_parser("music21", help="validate detectors on dated pieces of the music21 bundled corpus")
    s.add_argument("--prereg", default=DEFAULT_PREREG)
    s.add_argument("--workers", type=int)
    s.add_argument("--limit", type=int, help="max tunes per collection")
    s.add_argument("--results")
    s.set_defaults(fn=cmd_music21)

    s = sub.add_parser("report", help="apply the pre-registered protocol to frozen run(s)")
    s.add_argument("runs", nargs="+")
    s.add_argument("--experiment", default="main1909")
    s.add_argument("--prereg", default=DEFAULT_PREREG)
    s.add_argument("--corpus-features", required=True)
    s.add_argument("--heldout-features", required=True, help="test-split features (comparisons)")
    s.add_argument("--corpus-jsonl")
    s.add_argument("--heldout-jsonl")
    s.add_argument("--baseline", action="append",
                   help="[ARMS:]NAME=RUN_DIR (repeatable; default arms ABE; arm C needs C:-scoped selected pools "
                        "including C:heldout_sel)")
    s.add_argument("--index")
    s.add_argument("--classifier", action="append")
    s.add_argument("--workers", type=int)
    s.add_argument("--rag-features", action="append",
                   help="main-corpus held-out feature tables (val and test; repeat) with year/tags: calibration B "
                        "direction check on the 1895-1909 rags")
    s.add_argument("--allow-unfrozen", action="store_true")
    s.add_argument("--dev", action="store_true", help="with --allow-unfrozen: allow confirmatory arm names (synthetic "
                   "development data only)")
    s.add_argument("--frozen-dir")
    s.add_argument("--floor-features", help="val-split features: coherence floors (default: --heldout-features)")
    s.add_argument("--build-dir", help="data build dir, to record its manifest checksum")
    s.add_argument("--training-facts", help="training facts stated as limitations in report section 11 "
                   "(eval/training_facts.json; descriptive, changes no rule)")
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_report)

    s = sub.add_parser("report-v2", help="v2: the frozen v2 protocol (docs/v2 on main + amendments) on frozen runs")
    for args_, kw in [(("runs",), {"nargs": "+"}), (("--experiment",), {"default": "main1909"}),
                      (("--corpus-features",), {"required": True}), (("--heldout-features",), {"required": True}),
                      (("--corpus-jsonl",), {}), (("--heldout-jsonl",), {}), (("--baseline",), {"action": "append"}),
                      (("--index",), {}), (("--classifier",), {"action": "append"}), (("--workers",), {"type": int}),
                      (("--rag-features",), {"action": "append"}), (("--frozen-dir",), {}),
                      (("--floor-features",), {}), (("--build-dir",), {"required": True}), (("--out",), {"required": True})]:
        s.add_argument(*args_, **kw)
    s.add_argument("--protocol-commit", required=True, help="main commit holding docs/v2 (prereg + amendments)")
    s.add_argument("--main-ref", default="main")
    s.add_argument("--repo", help="git repo holding main (default: this repository)")
    s.add_argument("--data-build", default="v2", help="data_builds entry the analysis is pinned to (v1.4.2: ablation)")
    s.add_argument("--arm-e-spec", help='json {"E": {seed: dir}, "E0": {...}, "ngram": {...}, "g0": {...}}')
    s.add_argument("--arm-c-sensitivity", action="store_true", help=argparse.SUPPRESS)
    s.add_argument("--ladder", help="model/results/v2_ladder.json (section 3.3 rungs and the chosen recipe)")
    s.add_argument("--ladder-sha256", help="its pinned sha256 (required with --ladder)")
    s.add_argument("--sensitivity", choices=["strict_coherence", "no_omr", "arm_C_phase_one_rule"],
                   help="one pre-registered exploratory sensitivity (section 16) as its own report; merge it into the "
                        "primary with report-v2-merge")
    s.add_argument("--phase-one-report", help="phase one's report.json (verdicts beside v2)")
    s.add_argument("--report-facts", help="default eval/v2/report_facts.json")
    s.add_argument("--s6-scores", help="S6-auto scores json from `eval s6-collect` (after every pool is frozen)")
    s.add_argument("--classifier-v142-refs", action="append",
                   help="descriptive sensitivity: a section-15 classifier trained on v1.4.2's references alone")
    s.add_argument("--copy-free-list", help="the experiment's pinned held-out span-count file (Amendment 6 item 10: "
                   "S2 and S4 also against the copy-free held-out set); required when the protocol pins one")
    s.set_defaults(fn=cmd_report_v2, allow_unfrozen=False, dev=False, training_facts=None)

    s = sub.add_parser("report-v2-s6-refresh", help="v2: re-apply the S6-auto block to a finished report.json with "
                       "a corrected s6-collect scores file (report_v2.apply_s6, the report's own code)")
    s.add_argument("--report", required=True)
    s.add_argument("--s6-scores", required=True)
    s.add_argument("--build-dir", help="the pinned v2 build (no_omr: OMR ids)")
    s.add_argument("--reason", required=True)
    s.add_argument("--gate-record", required=True, help="eval/results/s6_gate_v2/gate_judge1_<exp>.json: the rebuilt gate "
                   "must equal it exactly, and report.json outside the S6 block must not change (else refused)")
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_report_v2_s6_refresh)

    s = sub.add_parser("report-v2-merge", help="v2: put the sensitivity reports into the primary report.json "
                       "(REPORT_SCHEMA.md `sensitivities`)")
    s.add_argument("--primary", required=True, help="the confirmatory report.json")
    s.add_argument("--variant", action="append", default=[], help="NAME=report.json (strict_coherence, no_omr, "
                   "arm_C_phase_one_rule)")
    s.add_argument("--build-dir", required=True, help="the pinned v2 build (proto_blues flags)")
    s.add_argument("--split-policies", help="data/reports/v2/split_policies.json (pinned sha, Amendment 5)")
    s.add_argument("--split-policies-sha256", default="43c088f64a04990713424fca84b65e49b70e28982b198ace1096051560287527")
    s.add_argument("--report-facts", help="re-read report_facts from this file (eval/v2/report_facts.json; append-only, dated) so facts dated after the reports were computed reach the merged report")
    s.add_argument("--s6-published-dir", help="repository-relative dir of the published S6-auto scored sets")
    s.add_argument("--out", required=True, help="the merged report.json")
    s.set_defaults(fn=cmd_report_v2_merge)

    s = sub.add_parser("s6-gate-batches", help="v2 S6-auto: gate sets (ids manifest) and judge-1 gate batches")
    s.add_argument("--build", required=True, help="the pinned v2 build dir")
    s.add_argument("--experiment", required=True, choices=["main1909", "calib1890"])
    s.add_argument("--sets-out", required=True, help="ids-only manifest json (e.g. eval/v2/s6/gate_sets.json)")
    s.add_argument("--batches-out", required=True, help="parent dir; batch files go to a hashed subdir alone")
    s.add_argument("--keys-out", required=True, help="keys dir, outside the batch dir")
    s.add_argument("--prereg", default=os.path.join(os.path.dirname(DEFAULT_PREREG), "v2", "prereg.json"))
    s.set_defaults(fn=cmd_s6_gate_batches)

    s = sub.add_parser("s6-scored-batches", help="v2 S6-auto: scored-set judge-1 batches (every judged pool frozen)")
    s.add_argument("--experiment", required=True, choices=["main1909", "calib1890"])
    s.add_argument("--order", choices=["literal", "per_seed"],
                   help="default: the protocol's rule (Amendment 7: per_seed); any other value is refused")
    s.add_argument("--gen-runs", required=True, help="the model lane's runs dir (gen-v2-*)")
    s.add_argument("--eval-runs", required=True, help="eval's runs dir (base-v2-*, sel-v2-*)")
    s.add_argument("--frozen-dir", default=os.path.join(HERE, "frozen"))
    s.add_argument("--build", required=True, help="the pinned v2 build dir")
    s.add_argument("--gate-sets", required=True, help="eval/v2/s6/gate_sets.json")
    s.add_argument("--index", required=True, help="the experiment's copy index (eval/out/v2/index_<exp>.npz)")
    s.add_argument("--dry-run", action="store_true", help="counts only; no batch, key or summary file")
    s.add_argument("--batches-out", help="parent dir; batch files go to a hashed subdir alone")
    s.add_argument("--keys-out", help="keys dir, outside the batch dir")
    s.add_argument("--summary-out", help="ids-per-group json (held)")
    s.add_argument("--prereg", default=os.path.join(os.path.dirname(DEFAULT_PREREG), "v2", "prereg.json"))
    s.set_defaults(fn=cmd_s6_scored_batches)

    s = sub.add_parser("s6-collect", help="v2 S6-auto: judge scores per group from batch keys, runs and activations")
    s.add_argument("--experiment", required=True)
    s.add_argument("--judge1-keys", action="append", default=[], help="key json files written by build_batches")
    s.add_argument("--judge1-runs", help="dir with run1..run5/<batch>.json {model_id, transcript, transcript_sha256, meta, output}")
    s.add_argument("--judge1-gate", action="append", help="KEY=RUNS_DIR: the gate's key and its runs folder (one "
                   "analysis with --judge1-scored; section 14.1)")
    s.add_argument("--judge1-scored", action="append", help="KEY=RUNS_DIR: a scored set's key and its runs folder")
    s.add_argument("--judge2-activations", help="activations jsonl from scripts/s6_judge2.py")
    s.add_argument("--judge2-items", help="jsonl {key, group, id}: render key -> scored group")
    s.add_argument("--prereg", default=os.path.join(os.path.dirname(DEFAULT_PREREG), "v2", "prereg.json"))
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_s6_collect)

    s = sub.add_parser("render", help="re-render report.md + tables/*.csv from a report.json (no recomputation)")
    s.add_argument("report_json")
    s.add_argument("--out", help="markdown path (default: report.md next to report.json)")
    s.add_argument("--tables-dir", help="CSV dir (default: tables/ next to report.json)")
    s.add_argument("--prereg", help="prereg.json for names and alpha (default: docs/prereg.json, the frozen copy)")
    s.add_argument("--training-facts", help="attach or replace the section 11 limitations (rewrites report.json)")
    s.add_argument("--prose", help="JSON with the WRITE-slot texts (summary, exploratory, panel); every number in it "
                                   "must appear in the rendered report")
    s.set_defaults(fn=cmd_render)

    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
