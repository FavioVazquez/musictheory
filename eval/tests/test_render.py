"""report.md rendering: formatting, the pre-registered/not status line, verdict wording (no statistics here)."""

import math

from mteval.render import REPO, analysis_status, f, pct, public_paths, pval, render, signed, tidy_tables, write_tables

GOOD = {"experiment": "main1909", "created": "2026-11-22", "notes": [],
        "runs": {"r": {"frozen": True, "frozen_check": "ok", "count_errors": [], "counts": {"A|0": 3}}},
        "provenance": {"prereg_sha256": "x", "build_manifest_sha256": "y", "eval_tree_clean": True,
                       "prereg_committed_unchanged": True},
        "primary": {"A": {"confirmatory": True, "n": 3, "reference": "training corpus", "baseline_pool": ["ngram"],
                          "hypotheses": {"H1": {"metric": "h1_long_short_share", "supported": True,
                                                "vs_corpus": {"mean_x": 0.5, "mean_y": 0.1, "diff": 0.4, "ci_lo": 0.2,
                                                              "ci_hi": 0.6, "p": 0.0001, "p_holm": 0.0006},
                                                "vs_best_baseline": None, "secondary": {}}},
                          "cooccurrence": {"share_model": 0.2, "share_heldout": 0.01, "p_vs_heldout": 0.001},
                          "coherence_ok_share": 0.9, "coherence_ok_share_heldout": 0.95,
                          "coherence_ok_share_baselines": {}}},
        "success": {"A": {"supported_H1_H5": ["H1"], "verdict_without_panel": "proto-features only",
                          "S1_three_of_H1_H5_supported": False, "H6_coherent_modernism_supported": False}}}


def test_formatting():
    assert f(None) == "-" and f(float("nan")) == "nan" and f(math.inf) == "inf" and f(1516.0) == "1516"
    assert f(0.123456) == "0.123" and signed(0.2) == "+0.2" and signed(-0.2) == "-0.2"
    assert pval(0.0002) == "<0.001" and pval(0.0312) == "0.031" and pct(0.041) == "4.1%"


def test_status_and_verdict_wording():
    ok, why = analysis_status(GOOD)
    assert ok and why == []
    md = render(GOOD, {"alpha": 0.05, "hypotheses": [{"id": "H1", "name": "notated swing"}]})
    assert "> **Pre-registered analysis.**" in md and "never \"invented\"" in md and "H1 (notated swing)" in md
    bad = {**GOOD, "notes": ["--allow-unfrozen: NOT a pre-registered analysis (development or baseline-only run)"],
           "provenance": {**GOOD["provenance"], "build_manifest_sha256": None}}
    ok, why = analysis_status(bad)
    assert not ok and len(why) == 2
    assert "> **NOT a pre-registered analysis.**" in render(bad)


def test_tidy_tables_copy_numbers_untouched():
    t = tidy_tables(GOOD)
    h = t["hypotheses"][0]
    assert (h["diff"], h["ci_lo"], h["p_holm"], h["comparator"]) == (0.4, 0.2, 0.0006, "training corpus")
    assert {r["criterion"] for r in t["checklist"]} >= {"S1", "S6", "H6", "verdict"}


def test_protocol_provenance_accepts_appended_amendments_only(tmp_path):
    import os
    import shutil

    from mteval.report import protocol_provenance

    repo = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    real = protocol_provenance(repo)
    assert real["frozen_text_unchanged"] is True and len(real["amendments"]) >= 2
    assert all(a.startswith("Amendment ") for a in real["amendments"])
    (tmp_path / "docs").mkdir()
    shutil.copy(os.path.join(repo, "docs", "FREEZE.md"), tmp_path / "docs" / "FREEZE.md")
    text = open(os.path.join(repo, "docs", "PREREGISTRATION.md"), encoding="utf-8").read()
    (tmp_path / "docs" / "PREREGISTRATION.md").write_text(text + "\n### Amendment 99 (test)\n", encoding="utf-8")
    p = protocol_provenance(str(tmp_path))
    assert p["frozen_text_unchanged"] is True and p["amendments"][-1] == "Amendment 99 (test)"
    (tmp_path / "docs" / "PREREGISTRATION.md").write_text(text.replace("alpha", "alfa", 1), encoding="utf-8")
    assert protocol_provenance(str(tmp_path))["frozen_text_unchanged"] is False
    bad = {**GOOD, "provenance": {**GOOD["provenance"], "protocol": {"path": "docs/PREREGISTRATION.md",
                                                                     "frozen_text_unchanged": False,
                                                                     "committed_unchanged": True, "amendments": []}}}
    ok, why = analysis_status(bad)
    assert not ok and "frozen text" in why[0]


def test_examples_unselected_list_first_and_hindsight_label():
    rep = {**GOOD, "examples": {"rule": "r", "arms": {"A": {
        "first_by_id": [{"sample_id": "a1", "cooccurrence_count": 0, "path": "p1"}],
        "top_cooccurrence": [{"sample_id": "a9", "cooccurrence_count": 4, "path": "p9"}]}}}}
    md = render(rep)
    assert md.index("list (a), unselected") < md.index("chosen by detector score (hindsight)")


def test_pool_rule_stated_and_real_pool_for_A_flagged():
    md = render(GOOD)
    assert "Comparison pool (section 8): the unconditional baselines only" in md
    bad = {**GOOD, "primary": {"A": {**GOOD["primary"]["A"], "baseline_pool": ["ngram5", "heldout_pool"]}}}
    ok, why = analysis_status(bad)
    assert not ok and any("real-music pool" in w for w in why)
    b = {**GOOD, "primary": {"B": {**GOOD["primary"]["A"], "baseline_pool": ["ngram5p", "real_continuation"]}}}
    assert analysis_status(b)[0] and "can be real music" in render(b)
    # arm C: heldout_sel gets its own line (n kept per seed, coherent n), then every selected pool with its status
    c = {**GOOD, "primary": {"C": {**GOOD["primary"]["A"], "baseline_pool": ["shuffle_bars_sel"]}},
         "arm_C_pools": {"rule": "r", "reference": "heldout_sel", "missing": [], "rows": [
             {"name": "heldout_sel", "given": True, "n": 495, "n_per_seed": {"101": 165, "102": 165, "103": 165},
              "n_coherent": 400, "status": "reference (arm C is tested against it)"},
             {"name": "random_sel", "given": True, "n": 0, "n_per_seed": {}, "n_coherent": 0,
              "status": "excluded: fewer than 100 coherent pieces (section 9)"}]}}
    md = render(c)
    assert "Reference `heldout_sel`" in md and "495 pieces kept (101: 165, 102: 165, 103: 165" in md
    assert "400 coherent" in md and "| `random_sel` | 0 | - | 0 | excluded" in md
    assert [r["pool"] for r in tidy_tables(c)["arm_c_pools"]] == ["heldout_sel", "random_sel"]


def test_training_facts_section_and_missing_placeholder(tmp_path):
    import json
    import os

    import pytest

    from mteval.render import load_training_facts

    md = render(GOOD)
    assert "## 11. Deviations, training facts and limitations" in md and "No training facts were supplied" in md
    tf = load_training_facts(os.path.join(os.path.dirname(__file__), "..", "training_facts.json"))
    assert tf["path"] == "eval/training_facts.json" and len(tf["sha256"]) == 64
    md = render({**GOOD, "training_facts": tf})
    # the four facts the director gave on 2026-11-22, in order, and a pointer from the summary
    sec11 = md.split("## 11.")[1]
    assert sec11.index("### Deviations from the protocol") < sec11.index("canonical-ABC") < \
        sec11.index("### Training facts and limitations") < sec11.index("0.6121")
    assert "Disclosed deviations from the protocol (1)" in md.split("## 1. Summary")[0]
    for needle in ("0.6121", "from 100M to 30M", "218 optimizer steps", "descriptive only", "final step",
                   "0.624 to 0.698"):
        assert needle in md.split("## 11.")[1], needle
    assert "deviations and training limitations in section 11" in md.split("## 2.")[0]
    # status is unaffected: limitations are descriptive
    assert analysis_status({**GOOD, "training_facts": tf}) == analysis_status(GOOD)
    # pieces over the per-piece length cap are listed under the implementation notes, each with its group and length
    capped = {"cap_quarters": 100_000, "rows": [{"group": "model:A", "id": "A-x", "quarters": 2.925e9}]}
    sec11 = render({**GOOD, "training_facts": tf, "piece_length_cap": capped}).split("## 11.")[1]
    assert sec11.index("### Implementation notes") < sec11.index("Pieces over the length cap (100,000 quarter") < \
        sec11.index("### Training facts")
    assert "`model:A` `A-x` (2.925e+09 quarters)" in sec11
    assert "Pieces over the length cap" in render({**GOOD, "training_facts": tf, "piece_length_cap": {
        "cap_quarters": 100_000, "rows": []}}).split("## 11.")[1].split("none.")[0]
    bad = tmp_path / "f.json"
    bad.write_text(json.dumps({"items": [{"id": "x"}]}))
    with pytest.raises(SystemExit):
        load_training_facts(str(bad))


def test_per_seed_table():
    rep = {**GOOD, "per_seed": {"rule": "r", "corpus_means": {"H1": 0.1}, "arms": {"A": [
        {"train_seed": "0", "n": 2, "coherent_share": 0.9, "means": {"H1": 0.4}},
        {"train_seed": "1", "n": 1, "coherent_share": 0.8, "means": {"H1": 0.7}}]}}}
    md = render(rep)
    assert "### Per training seed (descriptive)" in md and "| A | 1 | 1 | 80.0% | 0.7 |" in md
    rows = tidy_tables(rep)["per_seed"]
    assert [(r["arm"], r["mean"]) for r in rows] == [("A", 0.4), ("A", 0.7), ("corpus", 0.1)]


def test_prose_fills_write_slots_and_refuses_numbers_not_in_the_report():
    import pytest

    from mteval.render import apply_prose, prose_numbers

    md = render(GOOD)
    assert "<!-- WRITE: two or three sentences" in md
    n = GOOD["primary"]["A"]["n"]
    out = apply_prose(md, {"summary": f"Arm A (n = {n:,}) shows what the table shows; `h3_x` 0.5x is code.",
                           "exploratory": "None in this report."}, "p.json sha-256 x")
    assert "<!-- WRITE: two or three sentences" not in out and f"(n = {n:,})" in out
    assert "<!-- WRITE: anything not in the" not in out and "None in this report." in out
    assert "<!-- WRITE: S6 results" in out  # an empty slot stays open
    assert prose_numbers("H3 and S6 in section 10.1, `h2_lhl` 1,968 and 12.8%") == ["10.1", "1968", "12.8"]
    with pytest.raises(SystemExit, match="987654.321"):
        apply_prose(md, {"summary": "a number the report does not hold: 987654.321"}, "p.json")


def test_no_absolute_temp_repo_or_home_paths_in_rendered_output(tmp_path, monkeypatch):
    import os

    monkeypatch.setenv("TMPDIR", str(tmp_path))
    run = str(tmp_path / "e2e" / "run_model")
    home = os.path.expanduser("~")
    assert public_paths(f"`{run}/samples/A_1.abc`") == "`<tmp>/e2e/run_model/samples/A_1.abc`"
    sandbox = f"/tmp/claude-{os.getuid()}"  # a per-user sandbox dir is a temp dir even when TMPDIR differs
    assert public_paths(f"{sandbox}/x/y.json") == "<tmp>/x/y.json"
    assert public_paths(os.path.join(REPO, "runs", "a")) == "runs/a" and public_paths(REPO) == "."
    assert public_paths(home + "/elsewhere/b") == "~/elsewhere/b"
    assert public_paths("/data/tmp/z and /tmpfoo") == "/data/tmp/z and /tmpfoo"  # only whole roots, never inside
    assert public_paths(3) == 3 and public_paths(None) is None
    rep = {**GOOD, "runs": {run: GOOD["runs"]["r"]},
           "provenance": {**GOOD["provenance"], "build_manifest": str(tmp_path / "build" / "manifest.json")},
           "examples": {"rule": "r", "arms": {"A": {"first_by_id": [{"sample_id": "A_1", "run": run,
                                                                   "path": run + "/samples/A_1.abc"}]}}}}
    md = render(rep)
    out = tmp_path / "tables"
    write_tables(rep, str(out))
    texts = [md] + [p.read_text() for p in out.iterdir()]
    for t in texts:
        assert str(tmp_path) not in t and sandbox not in t
    assert "`<tmp>/e2e/run_model/samples/A_1.abc`" in md and "`<tmp>/build/manifest.json`" in md
