"""v2 report: coherence floors on non-OMR val (section 8), the frozen-floor check, and the pre-registered sensitivities
(section 16): strict coherence, no OMR, H4 without proto_blues, arm C under the phase-one rule, split policies. Synthetic
tables only; no generated sample is read."""

import hashlib
import json

import pandas as pd
import pytest

from mteval import report as R
from mteval import report_v2 as r2

PRE = {"coherence": {"metrics": ["coh_bar_validity", "coh_groove_consistency"], "floor_percentile_of_heldout": 10,
                     "floor_sources_excluded": ["omr"], "strict_sensitivity_percentile": 25}}


def _val():
    # 20 encoded pieces with values 0.80..0.99, and 5 OMR pieces at 0.0 that would pull the 10th percentile down
    rows = [{"id": f"e{i}", "source": "ccarh/essen", "coh_bar_validity": 0.80 + i / 100,
             "coh_groove_consistency": 0.50 + i / 100} for i in range(20)]
    rows += [{"id": f"o{i}", "source": "omr:loc", "coh_bar_validity": 0.0, "coh_groove_consistency": 0.0}
             for i in range(5)]
    return pd.DataFrame(rows)


def test_floors_exclude_the_protocols_excluded_sources():
    v = _val()
    enc = v[~v["source"].str.startswith("omr")]
    got = R.coherence_floors(v, PRE)
    assert got == {m: float(enc[m].quantile(0.10)) for m in PRE["coherence"]["metrics"]}
    # phase one (no exclusion key) is unchanged: every row counts
    p1 = {"coherence": {k: x for k, x in PRE["coherence"].items() if k != "floor_sources_excluded"}}
    assert R.coherence_floors(v, p1)["coh_bar_validity"] == float(v["coh_bar_validity"].quantile(0.10))


def test_floors_at_another_percentile_for_the_strict_sensitivity():
    v = _val()
    enc = v[~v["source"].str.startswith("omr")]
    assert R.coherence_floors(v, PRE, percentile=25)["coh_groove_consistency"] == \
        float(enc["coh_groove_consistency"].quantile(0.25))


def test_drop_sources_and_ids():
    v = _val()
    assert len(R.drop_sources(v, ["omr"])) == 20 and len(R.drop_sources(v, [])) == 25
    assert len(R.drop_sources(v.drop(columns="source"), ["omr"])) == 25  # a table without sources is kept whole
    assert list(R.drop_ids(v, {"e0", "o1"})["id"])[:2] == ["e1", "e2"] and len(R.drop_ids(v, set())) == 25


def test_frozen_floor_check_refuses_a_mismatch():
    fl = {"coh_bar_validity": 0.9, "coh_groove_consistency": 0.6}
    assert r2.check_floors(dict(fl), fl, "primary") == fl
    with pytest.raises(SystemExit, match="frozen_numbers"):
        r2.check_floors({"coh_bar_validity": 0.89, "coh_groove_consistency": 0.6}, fl, "primary")
    with pytest.raises(SystemExit, match="frozen_numbers"):
        r2.check_floors({"coh_bar_validity": 0.9}, fl, "primary")


def test_sensitivity_settings():
    s = r2.sensitivity_settings("strict_coherence", PRE)
    assert s == {"floor_percentile": 25, "frozen_floors_key": "floors_strict_p25", "exclude_sources": [],
                 "arm_c_sensitivity": False}
    s = r2.sensitivity_settings("no_omr", PRE)
    assert s["exclude_sources"] == ["omr"] and s["floor_percentile"] is None and s["frozen_floors_key"] == "floors"
    assert r2.sensitivity_settings("arm_C_phase_one_rule", PRE)["arm_c_sensitivity"] is True
    assert r2.sensitivity_settings(None, PRE)["frozen_floors_key"] == "floors"
    with pytest.raises(SystemExit):
        r2.sensitivity_settings("h4_without_proto_blues", PRE)  # merged from the build's flags, never a rerun flag
    with pytest.raises(SystemExit):
        r2.sensitivity_settings("made_up", PRE)


def test_proto_blues_ids_from_the_build(tmp_path):
    for sp, flags in (("train", [False, True]), ("val", [False]), ("test", [True, False])):
        (tmp_path / f"{sp}.jsonl").write_text("".join(
            json.dumps({"id": f"{sp}{i}", "proto_blues": f, "experiments": ["main1909"]}) + "\n"
            for i, f in enumerate(flags)))
    assert r2.proto_blues_ids(str(tmp_path)) == {"train1", "test0"}


def test_split_policies_copied_only_at_the_pinned_sha(tmp_path):
    p = tmp_path / "split_policies.json"
    p.write_text(json.dumps({"counts_only": True, "source": "log", "rows": [{"policy": "primary", "new_train": 1}]}))
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    got = r2.split_policies(str(p), sha)
    assert got["counts_only"] is True and got["rows"][0]["policy"] == "primary" and got["sha256"] == sha
    with pytest.raises(SystemExit, match="sha256"):
        r2.split_policies(str(p), "0" * 64)


def _rep(h, s6=None, n=10):
    rep = {"primary": {"A": {"confirmatory": True, "n": n, "hypotheses": h}, "Q": {"confirmatory": False,
                                                                                  "hypotheses": {"H1": 0}}},
           "coherence_floors": {"coh_bar_validity": 0.5}, "analysis_population": {"sizes": {"model:A": n}}}
    if s6 is not None:
        rep["s6_auto"] = s6
    return rep


def test_merge_places_each_variant_under_sensitivities():
    prim = _rep({"H1": {"p": 0.5}, "H4": {"p": 0.2}}, s6={"verdict": "x"})
    prim["sensitivities"] = {"classifiers_v142_references": {"descriptive": True}}
    variants = {"strict_coherence": _rep({"H1": {"p": 0.6}, "H4": {"p": 0.3}}, n=8),
                "no_omr": _rep({"H1": {"p": 0.7}, "H4": {"p": 0.4}}, s6={"verdict": "y"})}
    out = r2.merge_sensitivities(prim, variants, proto_blues={"n_excluded": 0}, split_policies={"rows": []})
    s = out["sensitivities"]
    assert s["classifiers_v142_references"] == {"descriptive": True}  # the primary's own entry is kept
    assert s["strict_coherence"]["hypotheses"] == {"A": {"H1": {"p": 0.6}, "H4": {"p": 0.3}}}  # confirmatory only
    assert s["strict_coherence"]["exploratory"] is True and s["strict_coherence"]["n"] == {"A": 8}
    assert s["no_omr"]["s6_auto"] == {"verdict": "y"} and "s6_auto" not in s["strict_coherence"]
    # 0 flagged records: H4 without them is the primary's H4, stated as such (no rerun)
    assert s["h4_without_proto_blues"]["hypotheses"] == {"A": {"H4": {"p": 0.2}}}
    assert s["h4_without_proto_blues"]["n_excluded"] == 0 and "identical" in s["h4_without_proto_blues"]["text"]
    assert s["split_policies"] == {"rows": []}
    assert "sensitivities" not in prim or prim["sensitivities"] == {"classifiers_v142_references": {"descriptive": True}}


def test_merge_refuses_a_variant_of_another_protocol_or_experiment():
    prim = _rep({"H1": 1})
    prim.update(experiment="main1909", provenance={"protocol": {"commit": "abc"}})
    v = _rep({"H1": 2})
    v.update(experiment="calib1890", provenance={"protocol": {"commit": "abc"}})
    with pytest.raises(SystemExit, match="experiment"):
        r2.merge_sensitivities(prim, {"no_omr": v})
    v.update(experiment="main1909", provenance={"protocol": {"commit": "def"}})
    with pytest.raises(SystemExit, match="protocol"):
        r2.merge_sensitivities(prim, {"no_omr": v})
    with pytest.raises(SystemExit, match="unknown"):
        r2.merge_sensitivities(prim, {"other": _rep({})})


def test_omr_ids_from_the_build_include_the_references(tmp_path):
    (tmp_path / "eval_only").mkdir()
    rows = {"train": [("t0", "omr:loc", True), ("t1", "ccarh", False)], "val": [("v0", "ccarh", False)],
            "test": [("x0", "omr:imslp-ia", True)], "eval_only/reference_post1911": [("r0", "omr:loc", True)]}
    for sp, rs in rows.items():
        (tmp_path / f"{sp}.jsonl").write_text("".join(
            json.dumps({"id": i, "source": s, "omr": o}) + "\n" for i, s, o in rs))
    assert r2.omr_ids(str(tmp_path)) == {"t0", "x0", "r0"}


def test_no_omr_s6_scores_drop_omr_pieces_from_every_group():
    judges = {"judge1": {"heldout": {"x0": 1900.0, "x1": 1880.0}, "V1:pos": {"r0": 1920.0, "r1": 1925.0},
                         "arm:A": {"gen-v2-main1909-A-s0/A_00000": 1890.0}}}
    got = r2.drop_score_ids(judges, {"x0", "r0"})
    assert got == {"judge1": {"heldout": {"x1": 1880.0}, "V1:pos": {"r1": 1925.0},
                              "arm:A": {"gen-v2-main1909-A-s0/A_00000": 1890.0}}}
    assert judges["judge1"]["heldout"] == {"x0": 1900.0, "x1": 1880.0}  # the input is not changed


def _succ(**kw):
    s = {"S1_three_of_H1_H5_supported": True, "S2_cooccurrence_same_pieces": True,
         "S3_coherence_not_below_baselines": True, "S4_no_copies_and_originality_in_baseline_range": True,
         "S5_beyond_ragtime": True}
    s.update(kw)
    return s


def test_v2_verdict_uses_the_frozen_wording_with_s6_auto():
    h = {"H1": {"supported": True}, "H3": {"supported": True}, "H2": {"supported": False}, "H6": {"supported": False}}
    assert r2.v2_verdict(_succ(), h, "met") == "the model produced post-1909-like music in the sense pre-registered here"
    assert r2.v2_verdict(_succ(), h, "not met") == "proto-features (H1, H3)"
    assert r2.v2_verdict(_succ(S4_no_copies_and_originality_in_baseline_range=None), h, "met") == "proto-features (H1, H3)"
    none = {k: {"supported": False} for k in ("H1", "H2", "H3", "H4", "H5", "H6")}
    assert r2.v2_verdict(_succ(S1_three_of_H1_H5_supported=False), none, "not met") == \
        "no elevation over its corpus and baselines"
    assert r2.v2_verdict(_succ(), {"H6": {"supported": True}}, "not evaluable") == "proto-features (H6)"
    assert r2.v2_verdict(_succ(), h, None) is None  # no S6-auto scores yet: no verdict


def test_ladder_block_copied_at_the_pinned_sha(tmp_path):
    p = tmp_path / "v2_ladder.json"
    p.write_text(json.dumps({"rungs": [{"size": "100m", "budget": "1x", "val_bpb_abc": 1.0}], "needs_500m": False,
                             "chosen_recipe": "100m 1x"}))
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    got = r2.ladder_block(str(p), sha)
    assert got["rungs"][0]["size"] == "100m" and got["sha256"] == sha and got["needs_500m"] is False
    with pytest.raises(SystemExit, match="sha256"):
        r2.ladder_block(str(p), "1" * 64)
    p.write_text(json.dumps({"rungs": [], "note": "/".join(["", "home", "u", "runs", "x"])}))  # built at run time: no literal path in the source
    with pytest.raises(SystemExit, match="machine path"):
        r2.ladder_block(str(p), hashlib.sha256(p.read_bytes()).hexdigest())


def test_calibration_success_needs_every_target_and_s3_and_s4():
    rep = {"calibration_B": {"arms": {"A": {"all_targets_supported": True}, "B": {"all_targets_supported": True},
                                      "C": {"all_targets_supported": False}}},
           "success": {"A": {"S3_coherence_not_below_baselines": True,
                             "S4_no_copies_and_originality_in_baseline_range": True},
                       "B": {"S3_coherence_not_below_baselines": True,
                             "S4_no_copies_and_originality_in_baseline_range": None},
                       "C": {"S3_coherence_not_below_baselines": True,
                             "S4_no_copies_and_originality_in_baseline_range": True}}}
    r2.calibration_success(rep)
    arms = rep["calibration_B"]["arms"]
    assert arms["A"]["success"] is True and arms["B"]["success"] is False and arms["C"]["success"] is False
    assert rep["calibration_B"]["success_rule"].startswith("section 10.2")
    r2.calibration_success({})  # no calibration section: nothing to do


def test_merge_attaches_dated_notes_to_their_sensitivity_and_refreshes_report_facts(tmp_path):
    prim = _rep({"H1": {"p": 0.5}})
    prim["report_facts"] = [{"id": "old", "kind": "limitation", "text": "t"}]
    facts = tmp_path / "report_facts.json"
    facts.write_text(json.dumps({"items": [
        {"id": "old", "kind": "limitation", "date": "2026-11-30", "text": "t"},
        {"id": "g", "kind": "implementation_note", "date": "2026-12-01", "text": "guard text",
         "sensitivity": "arm_C_phase_one_rule"},
        {"id": "op", "kind": "operation", "date": "2026-12-01", "text": "restart"}]}))
    out = r2.merge_sensitivities(prim, {"arm_C_phase_one_rule": _rep({"H1": {"p": 0.4}})}, report_facts_path=str(facts),
                                 s6_published_dir="eval/results/v2/s6/main1909")
    assert out["sensitivities"]["arm_C_phase_one_rule"]["text"] == "guard text"
    assert [x["id"] for x in out["report_facts"]] == ["old", "g", "op"]
    assert out["report_facts_source"]["sha256"] == hashlib.sha256(facts.read_bytes()).hexdigest()
    assert out["s6_published_dir"] == "eval/results/v2/s6/main1909"
    assert prim["report_facts"] == [{"id": "old", "kind": "limitation", "text": "t"}]  # the primary is not changed


def test_render_puts_operations_and_s6_facts_in_their_own_sections():
    from mteval.render_v2 import render_v2_markdown

    rep = {"report_facts": [{"id": "op1", "kind": "operation", "date": "2026-12-01", "text": "restarted X"},
                            {"id": "s6inv", "kind": "descriptive", "section": "s6_auto", "date": "2026-12-01",
                             "text": "12 invalid runs"},
                            {"id": "lim", "kind": "limitation", "date": "2026-12-01", "text": "a limit"}],
           "s6_auto": {"rule": "r", "verdict": "v"}, "s6_published_dir": "eval/results/v2/s6/main1909"}
    md = render_v2_markdown(rep, prereg={})
    facts = md.split("Report facts", 1)[1].split("\n## ", 1)[0]
    assert "a limit" in facts and "restarted X" not in facts and "12 invalid runs" not in facts
    s6 = md.split("S6-auto (automated listening panel", 1)[1].split("\n## ", 1)[0]
    assert "12 invalid runs" in s6 and "eval/results/v2/s6/main1909/" in s6
    ops = md.split("Operations log", 1)[1]
    assert "restarted X" in ops


def test_merge_keeps_every_arm_of_a_descriptive_report():
    prim = {"primary": {"A_scores_only": {"confirmatory": False, "n": 9, "hypotheses": {"H1": 1, "H4": {"p": 0.3}}}}}
    v = {"primary": {"A_scores_only": {"confirmatory": False, "n": 5, "hypotheses": {"H1": 2, "H4": {"p": 0.4}}}}}
    out = r2.merge_sensitivities(prim, {"strict_coherence": v}, proto_blues={"n_excluded": 0})
    assert out["sensitivities"]["strict_coherence"]["hypotheses"] == {"A_scores_only": {"H1": 2, "H4": {"p": 0.4}}}
    assert out["sensitivities"]["strict_coherence"]["n"] == {"A_scores_only": 5}
    assert out["sensitivities"]["h4_without_proto_blues"]["hypotheses"] == {"A_scores_only": {"H4": {"p": 0.3}}}


def test_render_keeps_s6_facts_in_the_facts_list_without_an_s6_section():
    from mteval.render_v2 import render_v2_markdown

    rep = {"report_facts": [{"id": "s6inv", "kind": "descriptive", "section": "s6_auto", "text": "12 invalid runs"}],
           "primary": {"A_scores_only": {"confirmatory": False}}, "experiment": "main1909"}
    md = render_v2_markdown(rep, prereg={})
    assert "12 invalid runs" in md.split("Report facts", 1)[1]
    assert "score-only control" in md.splitlines()[0]


def test_render_puts_success_facts_under_the_checklist():
    from mteval.render_v2 import render_v2_markdown

    rep = {"report_facts": [{"id": "dev", "kind": "deviation", "section": "success", "text": "S3 for C not registered"}],
           "success": {"C": {"S1_three_of_H1_H5_supported": False}}, "primary": {"C": {"confirmatory": True}},
           "experiment": "main1909"}
    md = render_v2_markdown(rep, prereg={})
    chk = md.split("Success checklist", 1)[1].split("\n## ", 1)[0]
    assert "S3 for C not registered" in chk


def test_render_overrides_a_checklist_cell_and_notes_the_changes_table():
    from mteval.render_v2 import render_v2_markdown

    rep = {"report_facts": [{"id": "dev", "kind": "deviation", "section": "success", "text": "S3 C on selected pools",
                             "cell": {"row": "S3", "arm": "C", "text": "not computed under the registered rule"}},
                            {"id": "chg", "kind": "deviation", "section": "changes", "text": "S3 row not computed"}],
           "success": {"A": {"S3_coherence_not_below_baselines": False}, "C": {"S3_coherence_not_below_baselines": True}},
           "primary": {"A": {"confirmatory": True}, "C": {"confirmatory": True}}, "experiment": "main1909",
           "changes": [{"observation": "o", "consequence": "Arm C S3 compares unselected pools"}]}
    md = render_v2_markdown(rep, prereg={})
    s3 = [ln for ln in md.splitlines() if ln.startswith("| S3 |")][0]
    assert "not computed under the registered rule" in s3 and s3.split("|")[-2].strip() != "yes"
    assert "S3 row not computed" in md.split("Changes from phase one", 1)[1]


def test_s6_refresh_checks_gate_and_the_rest_of_the_report():
    old = {"a": 1, "s6_auto": {"x": 0}, "success": {"A": {"S6_auto": "not evaluable", "verdict": "v", "S1": False}}}
    rec = {"judge1": {"gate": {"sets": ["V1"], "passed": True,
                               "V1": {"auc": 0.9, "ci_lo": 0.8, "ci_hi": 1.0, "n_pos": 2, "n_neg": 3, "passed": True}}}}
    new = {"a": 1, "s6_auto": {"judges": [{"id": "judge1", "validation_gate": {"passed": True, "V1": dict(
        rec["judge1"]["gate"]["V1"])}}]}, "success": {"A": {"S6_auto": "not met", "verdict": "v", "S1": False}}}
    assert r2.s6_refresh_checks(old, new, rec) == []
    bad = json.loads(json.dumps(new)); bad["a"] = 2
    assert any("outside" in m for m in r2.s6_refresh_checks(old, bad, rec))
    bad = json.loads(json.dumps(new)); bad["s6_auto"]["judges"][0]["validation_gate"]["V1"]["ci_lo"] = 0.7
    assert any("gate" in m for m in r2.s6_refresh_checks(old, bad, rec))


def test_render_appends_a_note_to_matching_changes_rows():
    from mteval.render_v2 import render_v2_markdown

    rep = {"report_facts": [{"id": "chg", "kind": "deviation", "section": "changes", "text": "t",
                             "changes_rows": {"match": ["unselected pools"], "append": "Not computed here."}}],
           "changes": [{"observation": "o", "consequence": "S3 for C on unselected pools"},
                       {"observation": "p", "consequence": "other"}]}
    md = render_v2_markdown(rep, prereg={})
    rows = [ln for ln in md.splitlines() if ln.startswith("| o |") or ln.startswith("| p |")]
    assert "Not computed here." in rows[0] and "Not computed here." not in rows[1]


def test_render_population_sizes_arm_scoped_notes_and_control_s6_reason():
    from mteval.render_v2 import render_v2_markdown

    rep = {"primary": {"A_scores_only": {"confirmatory": False}}, "experiment": "main1909",
           "report_facts": [{"id": "chg", "kind": "deviation", "section": "changes", "requires_arm": "C", "text": "C note"}],
           "changes": [{"observation": "o", "consequence": "c"}],
           "sensitivities": {"strict_coherence": {"exploratory": True, "n": {"A_scores_only": 5},
                                                  "analysis_population": {"sizes": {"corpus": 12, "model:A_scores_only": 5}}}}}
    md = render_v2_markdown(rep, prereg={})
    assert "C note" not in md
    assert "corpus 12" in md.split("strict_coherence", 1)[1]
    assert "main1909 and calib1890" in md.split("S6-auto", 1)[1].split("\n## ", 1)[0]


def test_render_s6_without_verdict_key_pointer_to_facts_elsewhere_and_revised_tag():
    from mteval.render_v2 import render_v2_markdown

    rep = {"s6_auto": {"rule": "v2 section 14", "status": {"A": "not met"}, "judges_passed": ["judge1"]},
           "primary": {"A": {"confirmatory": True}}, "success": {"A": {"S6_auto": "not met"}}, "experiment": "main1909",
           "report_facts": [{"id": "lim", "kind": "limitation", "date": "2026-12-01", "revised": "2026-12-02", "text": "x"},
                            {"id": "dev", "kind": "deviation", "section": "s6_auto", "date": "2026-12-02", "text": "y"}]}
    md = render_v2_markdown(rep, prereg={})
    assert "Verdict: **not present**" not in md
    facts = md.split("Report facts", 1)[1].split("\n## ", 1)[0]
    assert "dev" in facts and "revised 2026-12-02" in facts


def test_merge_annotates_success_cells_named_by_a_fact(tmp_path):
    prim = _rep({"H1": {"p": 0.5}}); prim["success"] = {"A": {"S3_coherence_not_below_baselines": True}}
    facts = tmp_path / "f.json"
    facts.write_text(json.dumps({"items": [{"id": "dev", "kind": "deviation", "date": "2026-12-02", "text": "t",
                                            "cell": {"row": "S3", "arm": "A", "text": "not computed"}}]}))
    out = r2.merge_sensitivities(prim, {}, report_facts_path=str(facts))
    assert out["success"]["A"]["S3_note"] == "not computed (report fact dev)"
    assert out["success"]["A"]["S3_coherence_not_below_baselines"] is True
