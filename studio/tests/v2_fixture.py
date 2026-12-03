"""A synthetic v2 fixture: two v2 experiment reports (main1909, calib1890) built on the story fixture, with every
confirmatory arm of v2 (A, B, C, E, E0), arm E lineages over generations and the 2x2 ablation. The numbers are drawn
from a seeded random generator and mean nothing: layout tests and previews only, never a result.

    uv run python tests/v2_fixture.py <out dir>     # writes <out>/v2-main1909, <out>/v2-calib1890 (+ phase-one fixture)

The keys follow eval's v2 report schema (eval/v2/REPORT_SCHEMA.md, eval lane commit 6cd8308, which adopted the
studio's provisional schema with eval's changes): "phase", "headline", "phase_one" {verdicts, s6}, "changes",
"replication", "report_facts", "arm_E" (tests with the Hodges-Lehmann diff and CI, w_plus, n_pairs, zeros_dropped;
criteria S1..S6), "s6_auto" (status per arm, judges_passed, judges judge1/judge2 with model, validation_gate.sets
V1/V2/Vcalib and year_mae, threshold, interval_note, arms and references with value/ci and median/median_ci
(eval ee512ed), unit_of_test, median_above_threshold, met, n_recognised,
vs_E0/vs_ngram for arm E, references, style_labels, ragtime_reported), "sensitivities" and "ablation" (+ heldout);
provenance adds protocol {path, sha256_frozen, amendments} and data_builds. Everything else keeps phase one's shape.
"""

from __future__ import annotations

import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import story_fixture  # noqa: E402

V2_ARMS = ["A", "B", "C", "E", "E0"]
HS = ["H1", "H2", "H3", "H4", "H5", "H6"]


def _cmp(rnd: random.Random, centre: float = 0.0) -> dict:
    d = centre + rnd.uniform(-0.08, 0.08)
    w = rnd.uniform(0.03, 0.09)
    p = round(rnd.uniform(0.001, 0.6), 4)
    return {"diff": round(d, 4), "ci_lo": round(d - w, 4), "ci_hi": round(d + w, 4), "p": p,
            "p_holm": round(min(1.0, p * 3), 4), "cliffs_delta": round(d * 1.5, 3), "mean_x": round(0.3 + d, 4),
            "mean_y": 0.3, "n_x": 9000, "n_y": 1200}


def make(dst: Path) -> dict[str, Path]:
    p1 = story_fixture.make(dst / "phase1")
    run = (story_fixture.HERE / "run-demo").resolve()
    ids = [json.loads(x)["sample_id"] for x in (run / "samples" / "index.jsonl").read_text().splitlines() if x.strip()]
    rows = [{"sample_id": s, "run": str(run), "path": str(run / "samples" / f"{s}.abc"), "cooccurrence_count": 0}
            for s in ids]
    out = {}
    for exp in ("main1909", "calib1890"):
        rnd = random.Random(f"v2-fixture:{exp}")
        r = json.loads((p1[exp] / "report.json").read_text())
        r["phase"] = "v2"
        r["experiment"] = exp
        base = r["primary"]["A"]
        r["primary"] = {}
        for arm in V2_ARMS:
            a = copy.deepcopy(base)
            for h in a["hypotheses"].values():
                h["vs_corpus"].update(_cmp(rnd, 0.1 if (exp, arm) == ("main1909", "A") else 0.0))
                h["vs_best_baseline"].update(_cmp(rnd))
                h["supported"] = False
            a["confirmatory"] = True
            r["primary"][arm] = a
        if exp == "main1909":
            h3 = r["primary"]["A"]["hypotheses"].get("H3")
            if h3:
                h3["supported"] = True
                for k in ("vs_corpus", "vs_best_baseline"):
                    h3[k].update({"diff": 0.12, "ci_lo": 0.05, "ci_hi": 0.19, "p_holm": 0.004})
        r["success"] = {arm: dict(r["success"].get("A") or {}, verdict_without_panel="(fixture verdict line)")
                        for arm in V2_ARMS}
        r["examples"]["arms"] = {arm: {"first_by_id": rows, "top_cooccurrence": list(reversed(rows))} for arm in V2_ARMS}
        r["headline"] = ("FIXTURE. The real v2 report's headline goes here: phase one and v2 side by side, v2 described "
                         "as a second, redesigned attempt, never as the result.")
        r["changes"] = [
            {"observation": "Fixture: 30M params, 788 steps; every best checkpoint was the last step",
             "consequence": "Fixture: training budgets chosen by a knowledge-free rule"},
            {"observation": "Fixture: coherent share of non-copy samples far below held-out pieces",
             "consequence": "Fixture: a pilot coherence gate with one pre-declared remedy"},
            {"observation": "Fixture: 3 training seeds", "consequence": "Fixture: 5 seeds per experiment"},
        ]
        if exp == "main1909":
            r["replication"] = {"experiment": "main1909", "arm": "A", "hypothesis": "H3", "supported": True,
                                "text": "FIXTURE: the report's own sentence on the replication target."}
        keys = HS if exp == "main1909" else list((r.get("calibration_B") or {}).get("targets") or ["T1", "T2"])
        gens = [0, 1, 2, 3, 4]
        lineages, means = [], {}
        for cond, drift in (("E", 0.03), ("E0", 0.005), ("ngram", 0.01)):
            seeds = range(20, 30) if cond != "ngram" else range(40, 45)
            ls = []
            for sd in seeds:
                vals = {}
                for k in keys:
                    v, xs = 0.3 + rnd.uniform(-0.03, 0.03), []
                    for _g in gens:
                        xs.append(round(v, 4))
                        v += drift + rnd.uniform(-0.02, 0.02)
                    vals[k] = xs
                ls.append({"condition": cond, "seed": sd, "values": vals})
            lineages += ls
            means[cond] = {k: [round(sum(x["values"][k][g] for x in ls) / len(ls), 4) for g in range(len(gens))]
                           for k in keys}
        def wil(c=0.0):   # [eval] Hodges-Lehmann diff + CI, exact one-sided Wilcoxon signed-rank
            x = _cmp(rnd, c)
            z = rnd.randint(0, 1)
            return {k: x[k] for k in ("diff", "ci_lo", "ci_hi", "p", "p_holm")} | {
                "w_plus": rnd.randint(20, 55), "n_pairs": 10 - z, "zeros_dropped": z}
        tests = {k: {"E_vs_E0": wil(0.02), "E_vs_corpus": wil(0.05), "E_vs_ngram": wil(), "supported": False}
                 for k in keys}
        r["arm_E"] = {"final_generation": gens[-1], "generations": gens, "keys": keys,
                      "conditions": {"E": {"label": "E · most novel kept"}, "E0": {"label": "E0 · drift null, uniform"},
                                     "ngram": {"label": "n-gram lineage"}},
                      "metrics": {k: f"fixture_metric_{k.lower()}" for k in keys}, "lineages": lineages,
                      "means": means, "corpus": {k: 0.3 for k in keys}, "tests": tests,
                      "criteria": {"S1": False, "S2": False, "S3": True, "S4": True, "S5": False, "S6": None,
                                   "supported_H1_H5": []},
                      "verdict": "(fixture arm E verdict line)",
                      "rule": "FIXTURE: the report's rule for arm E (final generation, E vs E0 paired by seed, "
                              "one-sided exact Wilcoxon signed-rank, Holm across the keys)."}
        judges = []
        thr_year = 1910 if exp == "main1909" else 1895
        j2meas = "jazz_family" if exp == "main1909" else "ragtime"
        for jid, label, inp, meas, unit, centre, spread in (
                ("judge1", "Score-reading agent", "ABC text, 16 bars after any prompt", "judged_year", "year", 1880, 25),
                ("judge2", "MAEST Discogs-400 (audio)", "identical renders, 16 kHz mono, first 30 s", j2meas,
                 "probability", 0.08, 0.05)):
            yr = unit == "year"

            def val(c, w=spread, yr=yr):
                v = c + rnd.uniform(-w, w)
                m = v + rnd.uniform(-w / 4, w / 4)
                return {"value": round(v, 3), "ci_lo": round(v - w / 3, 3), "ci_hi": round(v + w / 3, 3),
                        "median": round(m, 3), "median_ci_lo": round(m - w / 2.5, 3), "median_ci_hi": round(m + w / 2.5, 3)}

            def cmpd(v, c=centre):
                x = _cmp(rnd)
                return {k: x[k] for k in ("p", "p_holm")} | {"diff": round(v - c, 3), "ci_lo": round(v - c - spread / 2, 3),
                                                             "ci_hi": round(v - c + spread / 2, 3)}
            arms_j = []
            for arm in V2_ARMS:
                v = val(centre)
                x = {"arm": arm, "n": 10 if arm == "E" else 100, **v, "vs_heldout": cmpd(v["value"]),
                     "vs_baseline": {**cmpd(v["value"]), "baseline": "ngram4"},
                     "unit_of_test": "lineage median" if arm == "E" else "excerpt", "met": False}
                if arm == "E":
                    x["vs_E0"], x["vs_ngram"] = cmpd(v["value"]), cmpd(v["value"])
                if yr:
                    x["median_above_threshold"] = v["median"] > thr_year
                    x["n_recognised"] = rnd.randint(0, 3)
                arms_j.append(x)
            refs = [{"group": "heldout_pre1910", "label": "held-out pieces, <= 1909", "n": 100, **val(centre)},
                    {"group": "base:ngram4", "label": "n-gram baseline (order 4)", "n": 100, **val(centre)},
                    {"group": "base:ngram3", "label": "n-gram baseline (order 3)", "n": 100, **val(centre)},
                    {"group": "post1911", "label": "eval-only references, 1912-1935", "n": 100,
                     **val(centre + (35 if yr else 0.3))}]
            styles = ["folk song", "dance", "hymn", "march", "art song"] if yr else \
                ["Folk", "Classical", "Hymn", "Ragtime", "Jazz"]
            sl = {}
            for g in [a["arm"] for a in arms_j] + ["heldout_pre1910", "post1911"]:
                w = [rnd.random() for _ in styles]
                sl[g] = [{"label": st, "share": round(x / sum(w), 3)} for st, x in zip(styles, w)]
            sets = {}
            for s in (("V1", "V2") if exp == "main1909" else ("Vcalib",)):
                auc = round(rnd.uniform(0.8, 0.92) if yr else rnd.uniform(0.62, 0.92), 3)
                sets[s] = {"auc": auc, "ci_lo": round(auc - 0.06, 3), "ci_hi": round(min(1, auc + 0.06), 3),
                           "n_pos": 60, "n_neg": 60, "n_recognised_excluded": rnd.randint(0, 4) if yr else 0,
                           "passed": auc - 0.06 > 0.7}
            passed = all(x["passed"] for x in sets.values())
            j = {"id": jid, "label": label, "input": inp, "measure": meas, "unit": unit,
                 "interval_note": "FIXTURE: value = mean, ci = 95% bootstrap CI of the mean; median_ci = of the median; "
                                  "resampling unit = excerpts, arm E = the 10 lineage medians.",
                 "model": ({"id": "FIXTURE score-reading agent (.claude/agents/music-judge.md)", "revision": "fixture",
                            "sha256": "0" * 64} if yr else
                           {"repo": "mtg-upf/discogs-maest-30s-pw-129e", "revision": "fixture", "sha256": "0" * 64}),
                 "validation_gate": {"passed": passed, "sets": sets, "year_mae": round(rnd.uniform(10, 30), 1) if yr else None,
                                     "text": "FIXTURE: the report's sentence on this judge's validation gate."},
                 "arms": arms_j, "references": refs, "style_labels": sl}
            if yr:
                j["threshold"] = {"value": thr_year, "label": f"FIXTURE criterion: median judged year after {thr_year}"}
            if not yr and exp == "main1909":
                j["ragtime_reported"] = {g: round(rnd.uniform(0.01, 0.2), 3) for g in sl}
            judges.append(j)
        passed_ids = [j["id"] for j in judges if j["validation_gate"]["passed"]]
        status = {arm: ("not evaluable" if not passed_ids else "not met") for arm in V2_ARMS}
        r["s6_auto"] = {"rule": "FIXTURE: the report's rule for S6-auto (judges, validation gate, comparisons).",
                        "verdict": "(fixture S6-auto verdict line)", "status": status, "judges_passed": passed_ids,
                        "judges": judges}
        r["phase_one"] = {"verdicts": {a: "(fixture phase-one verdict line)" for a in ("A", "B", "C")},
                          "s6": "not run (owner decision, 2026-11-23)"}
        r["report_facts"] = [
            {"id": "D1", "kind": "deviation", "date": "2026-11-23", "text": "FIXTURE: a deviation from the protocol."},
            {"id": "F1", "kind": "fact", "date": "2026-11-23", "text": "FIXTURE: a fact the report states."}]

        def sens():
            return {"hypotheses": {arm: {"hypotheses": {h: {"supported": rnd.random() < 0.15} for h in HS}}
                                   for arm in ("A", "B", "C")},
                    "s6_auto": {"status": {arm: "not met" for arm in ("A", "B", "C")}}}
        r["sensitivities"] = {k: sens() for k in ("no_omr", "strict_coherence", "arm_C_phase_one_rule",
                                                   "h4_without_proto_blues")}
        prov = r.setdefault("provenance", {})
        prov["protocol"] = {"path": "docs/v2/PREREGISTRATION.md", "sha256_frozen": "f" * 64, "amendments": ["A1"]}
        prov["data_builds"] = [{"name": "v2-fixture", "manifest_sha256": "e" * 64}]
        if exp == "main1909":
            recipes, corpora = ["phase-one recipe", "v2 recipe"], ["v1.4.2", "v2"]
            cells = []
            for i, rc in enumerate(recipes):
                for j, cp in enumerate(corpora):
                    vals = {}
                    for k in HS:
                        m = 0.3 + 0.02 * i + 0.015 * j + rnd.uniform(-0.01, 0.01)
                        w = rnd.uniform(0.01, 0.03)
                        vals[k] = {"mean": round(m, 4), "ci_lo": round(m - w, 4), "ci_hi": round(m + w, 4)}
                    cells.append({"recipe": rc, "corpus": cp, "n_seeds": 5, "values": vals})
            r["ablation"] = {"exploratory": True, "recipes": recipes, "corpora": corpora, "metrics": HS, "cells": cells,
                             "heldout": "v1.4.2 test (main1909, 825)",
                             "text": "FIXTURE: the report's own text on the ablation (exploratory; arm A, one "
                                     "common held-out set)."}
        d = dst / f"v2-{exp}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "report.json").write_text(json.dumps(r))
        (d / "report.md").write_text((p1[exp] / "report.md").read_text())
        out[exp] = d
    out["phase1"] = p1
    return out


if __name__ == "__main__":
    print(make(Path(sys.argv[1])))
