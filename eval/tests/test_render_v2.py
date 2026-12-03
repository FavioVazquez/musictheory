"""v2 report.md rendering (render_v2): section order, key numbers copied, tolerance of missing keys, path redaction.
Synthetic report dicts only (eval/v2/REPORT_SCHEMA.md shape); no real report is read."""

import json
import os
import re

from mteval.render import REPO
from mteval.render_v2 import render_v2_files, render_v2_markdown


def _hyp(metric, diff, p_holm, supported, base_p=0.002):
    return {"metric": metric, "supported": supported,
            "vs_corpus": {"mean_x": 0.5, "mean_y": 0.5 - diff, "diff": diff, "ci_lo": diff / 2, "ci_hi": diff * 2,
                          "p": p_holm / 6, "p_holm": p_holm, "cliffs_delta": 0.3},
            "vs_best_baseline": {"baseline": "ngram5", "mean_y": 0.2, "diff": 0.1, "ci_lo": 0.05, "ci_hi": 0.15,
                                 "p_holm": base_p}, "secondary": {}}


def _arm(n, h3_diff=0.123, h3_p=0.0042):
    return {"confirmatory": True, "n": n, "reference": "training corpus", "baseline_pool": ["ngram5"],
            "hypotheses": {"H3": _hyp("h3_extended_share", h3_diff, h3_p, True),
                           "H4": _hyp("h4_blues_score", -0.01, 0.9, False, 0.8)},
            "cooccurrence": {"share_model": 0.07, "share_heldout": 0.01, "p_vs_heldout": 0.003,
                             "heldout_copy_free": {"n": 777, "share": 0.011, "p": 0.004},
                             "share_ngram5": 0.02, "p_vs_ngram5": 0.01},
            "coherence_ok_share": 0.91, "coherence_ok_share_heldout": 0.9,
            "coherence_ok_share_baselines": {"ngram5": 0.5}}


def _success(verdict):
    return {"supported_H1_H5": ["H3"], "S1_three_of_H1_H5_supported": False, "S2_cooccurrence_same_pieces": True,
            "S3_coherence_not_below_baselines": True, "S4_no_copies_and_originality_in_baseline_range": True,
            "S5_beyond_ragtime": False, "S6_listening_panel_median_year_after_1910": "not computed here (human panel)",
            "H6_coherent_modernism_supported": False, "verdict_without_panel": verdict, "S6_auto": "not met"}


def _s6_arm(arm, med):
    return {"arm": arm, "n": 100, "value": 1903.4, "ci_lo": 1901.0, "ci_hi": 1905.0, "median": med,
            "median_ci_lo": med - 2, "median_ci_hi": med + 2, "unit_of_test": "excerpt",
            "vs_heldout": {"diff": 1.5, "ci_lo": -0.5, "ci_hi": 3.5, "p": 0.07, "p_holm": 0.14},
            "vs_baseline": {"baseline": "ngram5", "diff": 4.25, "ci_lo": 2.0, "ci_hi": 6.0, "p": 0.001,
                            "p_holm": 0.002},
            "median_above_threshold": False, "met": False, "n_recognised": 2}


MAIN = {
    "phase": "v2", "experiment": "main1909", "sensitivity": None, "created": "2026-12-01",
    "prereg_version": "v2.0",
    "headline": "Arm A keeps extended harmony; nothing reaches S1.",
    "provenance": {"code_sha": "c0de" * 10, "build_manifest_sha256": "b1d" * 21 + "x", "eval_tree_clean": True,
                   "protocol": {"verified": True, "commit": "abcdef1234567890", "freeze_commit": "4f61394",
                                "main_ref": "main", "prereg_sha256": "dbae7000", "amendment_ids": ["A1", "A6"]},
                   "data_builds": [{"name": "v2", "manifest_sha256": "feedface"}]},
    "report_facts": [{"id": "omr_dev", "kind": "deviation", "date": "2026-11-28", "text": "OMR tuning came first."},
                     {"id": "nd_scope", "kind": "implementation_note", "date": "2026-11-29",
                      "text": "Hand check scope note."}],
    "success": {"A": _success("proto-features only"), "C": _success("no elevation over corpus/baselines")},
    "primary": {"A": _arm(1830), "C": _arm(412, 0.02, 0.6)},
    "coherence_floors": {"nll_per_note": 3.25, "voice_leading": 0.42},
    "coherence_floor_rule": {"percentile": 10, "sources_excluded": ["omr"]},
    "population_filters": {"exclude_sources": [], "removed": {"corpus": 0}},
    "analysis_population": {"rule": "copies out, coherent in", "sizes": {"model:A": 1830}},
    "arm_C_pools": {"rule": "missing = not given", "reference": "heldout_sel",
                    "rows": [{"name": "heldout_sel", "given": True, "n": 600, "n_coherent": 555,
                              "status": "reference (arm C is tested against it)"},
                             {"name": "C:ngram5", "given": True, "n": 321, "n_coherent": 12,
                              "status": "excluded: fewer than 30 coherent pieces (section 9)"}]},
    "copy": {"model:A": {"n": 2000, "disqualified_share": 0.01, "copy_bars_median": 1, "copy_bars_max": 6}},
    "originality": {"model:A": {"16": {"mean": 0.61, "ci_lo": 0.6, "ci_hi": 0.62, "n": 200}},
                    "heldout_pre1910 (baseline)": {"16": {"mean": 0.55, "ci_lo": 0.53, "ci_hi": 0.57, "n": 300}},
                    "heldout_pre1910 copy-free (baseline)": {"16": {"mean": 0.567, "ci_lo": 0.548, "ci_hi": 0.589,
                                                                    "n": 250}}},
    "heldout_copy_free": {"path": "eval/v2/copy_free.txt", "sha256": "cf" * 32, "n_copy_free": 777,
                          "rule": "no 4-bar copy of a training piece"},
    "s6_auto": {"rule": "v2 section 14", "verdict": "S6-auto not met for any arm", "status": {"A": "not met",
                                                                                               "C": "not met"},
                "judges_passed": ["judge1"],
                "judges": [{"id": "judge1", "label": "blind score reader", "measure": "judged_year", "unit": "year",
                            "model": {"id": "judge-model-x"},
                            "validation_gate": {"passed": True, "text": "V1 and V2 pass",
                                                "sets": {"V1": {"auc": 0.912, "ci_lo": 0.85, "ci_hi": 0.95,
                                                                "n_pos": 40, "n_neg": 40,
                                                                "n_recognised_excluded": 1, "passed": True}},
                                                "year_mae": 14.2},
                            "threshold": {"value": 1910, "label": "judged year > 1910"},
                            "arms": [_s6_arm("A", 1904.5), _s6_arm("C", 1902.0)]}],
                "extraction_error_pieces": {"n": 3, "per_group": {"arm:A": 2, "base:ngram5": 1},
                                            "ids": {}, "unresolved_ids": 0}},
    "sensitivities": {
        "strict_coherence": {"exploratory": True, "n": {"A": 1500, "C": 380},
                             "coherence_floors": {"nll_per_note": 3.9},
                             "hypotheses": {"A": {"H3": _hyp("h3_extended_share", 0.0987, 0.0123, True)},
                                            "C": {"H3": _hyp("h3_extended_share", 0.01, 0.7, False)}},
                             "success": {"A": {"verdict_without_panel": "proto-features only"}}},
        "h4_without_proto_blues": {"exploratory": True, "n_excluded": 0,
                                   "text": "The v2 build flags no record proto_blues.",
                                   "hypotheses": {"A": {"H4": _hyp("h4_blues_score", -0.01, 0.9, False)}}},
        "classifiers_v142_references": {"descriptive": True, "text": "References from v1.4.2 kept.",
                                        "classifiers": {"logreg": {"kind": "logistic", "threshold": 0.5,
                                                                   "share_above": {"model:A": 0.25},
                                                                   "mean_p": {"model:A": 0.3}}}},
        "split_policies": {"counts_only": True, "source": "data lane split log",
                           "rows": [{"policy": "primary", "new_train": 1234, "new_val": 56, "new_test": 78,
                                     "new_excluded": 9, "cross_split_new_new_links": 0,
                                     "cross_split_new_v142_links": 0, "new_train_linked_to_v142_heldout": 0},
                                    {"policy": "c_as_heldout", "new_train": 1200, "new_val": 60, "new_test": 99,
                                     "new_excluded": 9, "cross_split_new_new_links": 3,
                                     "cross_split_new_v142_links": 1, "new_train_linked_to_v142_heldout": 2}]}},
    "changes": [{"observation": "Arm C pools were too small.", "consequence": "Coherence before the NLL floor."}],
    "replication": {"experiment": "main1909", "arm": "A", "hypothesis": "H3", "supported": True,
                    "text": "Phase one's only supported headline hypothesis is supported in v2."},
    "phase_one": {"verdicts": {"A": "proto-features only", "C": "no elevation over corpus/baselines"},
                  "s6": "not run (owner decision, 2026-11-23)"},
    "notes": ["baseline random: 0 coherent pieces < 30; excluded from comparisons"],
    "examples": {"rule": "first 10 by id", "arms": {"A": {"first_by_id": [{"sample_id": "A_0001",
                                                                          "cooccurrence_count": 2,
                                                                          "path": "samples/A_0001.abc"}]}}},
}

ORDER = ["Provenance", "Report facts", "Replication", "Headline", "Success checklist", "Hypotheses H1-H6",
         "Coherence floors and population filters", "Arm C pools", "Co-occurrence and coherence",
         "Copying and originality", "S6-auto", "Sensitivities", "Changes from phase one",
         "Phase one beside v2", "Notes and limitations", "Examples"]  # section 10.1: replication before any result


def _headings(md):
    return [m.group(1) for m in re.finditer(r"^## (?:\d+\. )?(.+)$", md, flags=re.M)]


def test_confirmatory_report_sections_in_order_and_numbers_copied():
    md = render_v2_markdown(MAIN)
    assert md.startswith("# ") and "main1909" in md.splitlines()[0] and "v2" in md.splitlines()[0]
    assert "SENSITIVITY" not in md
    heads = _headings(md)
    pos = []
    for want in ORDER:
        hit = [i for i, h in enumerate(heads) if h.startswith(want)]
        assert hit, f"missing section {want!r}: {heads}"
        pos.append(hit[0])
    assert pos == sorted(pos), heads
    # provenance: protocol commit, data build pin, created date
    assert "abcdef1234567890" in md and "feedface" in md and "2026-12-01" in md
    # report facts: the deviation, first
    assert md.index("OMR tuning came first.") < md.index("Hand check scope note.")
    assert "deviation" in md
    # hypotheses and the checklist with S6-auto
    assert "+0.123" in md and "0.004" in md and "S6-auto" in md and "proto-features only" in md
    # coherence floors and their rule
    sec = md.split("Coherence floors and population filters", 1)[1].split("\n## ", 1)[0]
    assert "3.25" in sec and "10" in sec and "omr" in sec
    # arm C pools
    assert "C:ngram5" in md and "321" in md and "excluded: fewer than 30 coherent pieces" in md
    # copy-free held-out side by side
    assert "0.567" in md and "777" in md and "copy-free" in md
    # S6-auto: rule, verdict, status, gate, arms rows, extraction errors
    s6 = md.split("S6-auto (automated", 1)[1].split("\n## ", 1)[0]
    for want in ("v2 section 14", "S6-auto not met for any arm", "judge1", "0.912", "1904.5", "+4.25", "0.002", "base:ngram5", "arm:A", "14.2"):
        assert want in s6, want
    # sensitivities
    sens = md.split("Sensitivities", 1)[1].split("\n## ", 1)[0]
    assert "strict_coherence" in sens and "+0.0987" in sens and "0.012" in sens and "1500" in sens
    assert "The v2 build flags no record proto_blues." in sens
    assert "References from v1.4.2 kept." in sens
    assert "logreg" in sens  # the v1.4.2-reference classifier tables (numbers only)
    assert "c_as_heldout" in sens and "1234" in sens and "cross_split_new_v142_links" in sens
    # changes, replication, phase one beside v2, notes, examples
    assert "Arm C pools were too small." in md and "Coherence before the NLL floor." in md
    assert "Phase one's only supported headline hypothesis is supported in v2." in md
    assert "not run (owner decision, 2026-11-23)" in md
    assert "baseline random: 0 coherent pieces" in md and "A_0001" in md


def test_sensitivity_report_banner():
    rep = {**MAIN, "sensitivity": "no_omr", "sensitivities": {}}
    md = render_v2_markdown(rep)
    assert "SENSITIVITY: no_omr (exploratory)" in md
    assert md.index("SENSITIVITY: no_omr") < md.index("## ")


def test_near_empty_report_renders():
    md = render_v2_markdown({"phase": "v2", "experiment": "control"})
    assert "control" in md and "not present" in md.lower()
    assert render_v2_markdown({}) is not None


def test_machine_paths_redacted():
    home = os.path.expanduser("~")
    rep = {**MAIN, "notes": [f"read {home}/work/scratch/run/report.json and {REPO}/runs/x/y.json"]}
    md = render_v2_markdown(rep)
    assert home + "/" not in md and REPO not in md
    assert "~/work/scratch/run/report.json" in md and "runs/x/y.json" in md


def test_render_v2_files_writes_report_md(tmp_path):
    p = tmp_path / "report.json"
    p.write_text(json.dumps(MAIN), encoding="utf-8")
    out = render_v2_files(str(p))
    assert out == str(tmp_path / "report.md") and os.path.exists(out)
    assert open(out, encoding="utf-8").read() == render_v2_markdown(MAIN)
    other = render_v2_files(str(p), str(tmp_path / "x.md"))
    assert other == str(tmp_path / "x.md") and os.path.exists(other)


def test_s6_section_shape_from_s6_py_renders():
    """mtjudge.s6.s6_section writes p / p_holm maps, best_baseline and a list of gate set names; render those too."""
    judge = {"id": "judge2", "measure": "jazz_family", "unit": "probability",
             "validation_gate": {"sets": ["V2"], "V2": {"auc": 0.633, "ci_lo": 0.5, "ci_hi": 0.75, "n_pos": 20,
                                                        "n_neg": 20, "n_recognised_excluded": 0, "passed": False},
                                 "passed": False},
             "arms": [{"arm": "A", "n": 100, "value": 0.21, "ci_lo": 0.2, "ci_hi": 0.22, "median": 0.19,
                       "median_ci_lo": 0.18, "median_ci_hi": 0.2, "best_baseline": "ngram4",
                       "p": {"vs_heldout": 0.031, "vs_best_baseline": 0.2},
                       "p_holm": {"vs_heldout": 0.0622, "vs_best_baseline": 0.2}, "met": False,
                       "unit_of_test": "excerpt"},
                      {"arm": "E", "n": 10, "value": 0.3, "median": 0.29, "unit_of_test": "lineage median",
                       "tests": {"vs_E0": {"p": 0.0137}, "vs_ngram": {"p": 0.5}, "vs_heldout": {"p": 0.2}},
                       "p_holm": {"vs_E0": 0.0411, "vs_ngram": 0.5, "vs_heldout": 0.4}, "met": False}]}
    md = render_v2_markdown({"phase": "v2", "experiment": "main1909",
                             "s6_auto": {"rule": "v2 section 14", "status": {"A": "not evaluable"},
                                         "judges_passed": [], "judges": [judge]}})
    s6 = md.split("S6-auto (automated", 1)[1]
    for want in ("0.633", "ngram4", "0.062", "vs_E0", "0.041", "lineage median", "not evaluable"):
        assert want in s6, want


def test_ladder_section_lists_every_rung_and_the_choice():
    from mteval.render_v2 import render_v2_markdown

    rep = {"phase": "v2", "experiment": "main1909",
           "ladder": {"sha256": "ab" * 32, "path": "model/results/v2_ladder.json", "needs_500m": False,
                      "chosen_recipe": "size 100m budget 1x", "final_recipe": "100m 1x, no remedy",
                      "budget_per_size": {"30m": "2x", "100m": "1x"},
                      "rungs": [{"size": "30m", "budget": "0.5x", "status": "done", "best_step": 900,
                                 "val_bpb_abc": 1.2345, "val_bpb_music_prose": 2.5, "val_bpb_general": 3.25},
                                {"size": "100m", "budget": "1x", "status": "done", "best_step": 4000,
                                 "val_bpb_abc": 1.1111, "val_bpb_music_prose": 2.4, "val_bpb_general": 3.1}]}}
    md = render_v2_markdown(rep, prereg={})
    lad = md.split("Ladder", 1)[1].split("\n## ", 1)[0]
    assert "30m" in lad and "0.5x" in lad and "1.23" in lad and "100m" in lad and "4000" in lad
    assert "size 100m budget 1x" in lad and "500M" in lad and "not trained" in lad
    assert "Ladder" not in render_v2_markdown({"phase": "v2"}, prereg={})  # no block, no section


def test_ladder_section_reads_the_model_lanes_extract_shape():
    from mteval.render_v2 import render_v2_markdown

    rep = {"phase": "v2", "ladder": {"sha256": "cd" * 32, "rows": [
        {"size": "250m", "budget": "2x", "status": "done", "best_step": 7000,
         "val_bpb": {"abc": 1.0987, "music_prose": 2.2, "general": 3.3}}],
        "budget_per_size": {"250m": {"budget": "2x"}},
        "chosen_recipe": {"size": "100m", "budget": "1x", "run": "main-x", "rule": "smallest within noise"},
        "needs_500m": {"answer": "no", "basis": "gain below threshold", "decided_utc": "2026-11-26T09:05:21Z"},
        "final_recipe": {"size": "100m", "budget": "1x", "note": "pilot gate passed at 1x; no remedy"}}}
    lad = render_v2_markdown(rep, prereg={}).split("Ladder", 1)[1]
    assert "250m" in lad and "1.099" in lad and "2x" in lad and "100m 1x (main-x; smallest within noise)" in lad
    assert "not trained" in lad and "2026-11-26T09:05:21Z" in lad and "no remedy" in lad
