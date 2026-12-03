# v2 report.json: the keys eval writes on top of phase one's (contract with the studio lane)

Adopted from the studio's provisional schema (`studio/tests/v2_fixture.py` docstring at d2cdea4), with the changes
marked **[eval]**. They are needed to state what the frozen v2 protocol (docs/v2/PREREGISTRATION.md, main 4f61394 +
amendments) computes. One report per experiment (main1909, calib1890), as in phase one. Every number is copied from
the computation; the studio renders and never recomputes.

```
"phase": "v2"
"headline": str
"phase_one": {"verdicts": {arm: str}, "s6": "not run (owner decision, 2026-11-23)"}      [eval] phase one beside v2
"changes": [{"observation": str, "consequence": str}]                                     protocol section 17
"replication": {"experiment", "arm", "hypothesis", "supported": bool, "text": str}       main1909 A H3
"report_facts": [{"id", "kind", "date", "text"}]                 [eval] eval/v2/report_facts.json (deviations first)

"arm_E": {
    "final_generation": int, "generations": [int, ...],            0 = generation-0 baseline (descriptive)
    "conditions": {"E": {"label"}, "E0": {...}, "ngram": {...}},
    "keys": [str, ...], "metrics": {key: metric name},             H1..H6, or the calibration B targets kept
    "lineages": [{"condition", "seed", "values": {key: [value per generation]}}],
    "means": {condition: {key: [mean per generation]}},
    "corpus": {key: value},
    "tests": {key: {
        "E_vs_E0":     {"diff", "ci_lo", "ci_hi", "w_plus", "n_pairs", "zeros_dropped", "p", "p_holm"},
        "E_vs_corpus": {"diff", "ci_lo", "ci_hi", "w_plus", "n_pairs", "zeros_dropped", "p", "p_holm"},
        "E_vs_ngram":  {"diff", "ci_lo", "ci_hi", "w_plus", "n_pairs", "zeros_dropped", "p", "p_holm"},
        "supported": bool}},
        [eval] diff = Hodges-Lehmann median difference of the lineage means, ci = its 95% CI; exact one-sided
        Wilcoxon signed-rank; p_holm = Holm across the keys within each comparison; supported = all three p_holm < 0.05
    "criteria": {"S1", "S2", "S3", "S4", "S5", "S6": bool or null, "supported_H1_H5": [str]},   [eval]
    "verdict": str, "rule": str
}

"s6_auto": {
    "rule": str, "verdict": str,
    "status": {arm: "met" | "not met" | "not evaluable"},                       [eval] per arm, per experiment
    "judges_passed": [judge id],                                                [eval] for this experiment
    "judges": [{
        "id": "judge1" | "judge2", "label", "input", "unit",
        "measure": "judged_year" | "jazz_family" | "ragtime",                 [eval] calib1890 judge 2 = ragtime
            unit: "year" for judge 1; "probability" (max sigmoid, 0-1) for judge 2   [eval] not a share
        "model": {"id" | "repo", "revision", "sha256"},                         [eval] model id / pinned files
        "validation_gate": {
            "passed": bool, "text": str,
            "sets": {"V1" | "V2" | "Vcalib": {"auc", "ci_lo", "ci_hi", "n_pos", "n_neg",
                                              "n_recognised_excluded", "passed"}},   [eval] per set, not a flat map
            "year_mae": float | null},                                          judge 1 only, descriptive
        "threshold": {"value": 1910 | 1895, "label"},                           judge 1 only
        "arms": [{"arm", "n", "value", "ci_lo", "ci_hi", "median", "median_ci_lo", "median_ci_hi",
                  value = mean score, ci = 95% bootstrap CI of the mean; median_ci = of the median (judge 1's
                  criterion uses the median); resampling unit = excerpts, arm E = the 10 lineage medians   [eval]
                  "vs_heldout":  {"diff", "ci_lo", "ci_hi", "p", "p_holm"},
                  "vs_baseline": {"baseline", "diff", "ci_lo", "ci_hi", "p", "p_holm"},
                  "vs_E0": {...}, "vs_ngram": {...},                            [eval] arm E only (lineage medians)
                  "unit_of_test": "excerpt" | "lineage median",                 [eval]
                  "median_above_threshold": bool | null,                        judge 1 only
                  "met": bool,                                                  [eval] replaces "supported"
                  "n_recognised": int}],                                        [eval] judge 1, reported not removed
        "references": [{"group", "label", "n", "value", "ci_lo", "ci_hi", "median", "median_ci_lo", "median_ci_hi"}],
        "style_labels": {group or arm: [{"label", "share"}]},                   judge 2: top-5 labels; judge 1: styles
        "ragtime_reported": {group or arm: float}}]                             [eval] main1909 judge 2 only
}

"sensitivities": {                                                              [eval] exploratory, protocol 16
    "no_omr":          {"hypotheses": {...same shape as primary...}, "s6_auto": {...same shape...}},
    "strict_coherence": {...}, "arm_C_phase_one_rule": {...}, "h4_without_proto_blues": {...},
    "classifiers_v142_references": {"descriptive": true, "text": str,                 [eval] report_facts
        "classifiers": {name: same shape as the primary "classifiers" entries}},     classifier_references_v142
    "split_policies": {"counts_only": true, "source": str,                            [eval] Amendment 5 (e)
        "rows": [{"policy": "primary" | "c_as_heldout" | "A_component_heldout" | "B_direct_heldout" | "C_seeded",
                  "new_train", "new_val", "new_test", "new_excluded", "cross_split_new_new_links",
                  "cross_split_new_v142_links", "new_train_linked_to_v142_heldout"}]}}   copied from the build log

"ablation": {
    "exploratory": true, "recipes": [str, str], "corpora": [str, str], "metrics": [str, ...],
    "cells": [{"recipe", "corpus", "n_seeds", "values": {metric: {"mean", "ci_lo", "ci_hi"}}}],
    "heldout": "v1.4.2 test (main1909, 825)", "text": str                       [eval]
}
```

**[eval] Amendment 6 item 10 (copy-free held-out set; S2 and S4 must pass both versions):**
```
"heldout_copy_free": {"path", "sha256", "n_copy_free", "rule"}                    the pinned list used
primary[arm].cooccurrence.heldout_copy_free: {"n", "share", "p"}                 S2's second held-out comparison
originality["heldout_pre1910 copy-free (baseline)"]: {window: {"mean", "ci_lo", "ci_hi", "n", "min"}}   S4's second range
arm_E.section.cooccurrence.heldout_copy_free_share: float; ...tests.vs_heldout_copy_free: {...}   arm E's S2
```
The full-set keys are unchanged, and `success[arm]` S2/S4 already combine both versions. Render both versions side by
side.

Everything else (primary H1-H6 per arm, coherence, copy/originality, trends, classifiers, calibration B, examples,
provenance) keeps phase one's report.json shape. Provenance adds `protocol: {path, sha256_frozen, amendments: [ids]}`
and `data_builds: [{name, manifest_sha256}]`.
