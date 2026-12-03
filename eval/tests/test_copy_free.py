"""v2 Amendment 6 item 10: S2 and S4 are also computed against the copy-free held-out set, and both must pass."""

import hashlib
import json
import os

import numpy as np
import pandas as pd
import pytest

from mteval.arm_e import arm_e_section
from mteval.report import COPY_FREE_KEY, load_copy_free, success_checklist
from mteval.report_v2 import copy_free_gate

EVAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = "9" * 64


def _list(tmp_path, counts, experiment="main1909", manifest=MANIFEST):
    p = tmp_path / f"spans_{experiment}.json"
    p.write_text(json.dumps({"experiment": experiment, "manifest_sha256": manifest, "counts": counts}))
    return str(p), {"rule": "both", "files": {experiment: {"path": p.name,
                                                           "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}}}


def test_copy_free_list_is_pinned_and_keeps_zero_counts(tmp_path):
    path, entry = _list(tmp_path, {"a": 0, "b": 2, "c": 0})
    assert load_copy_free(path, "main1909", entry, MANIFEST) == {"a", "c"}
    with pytest.raises(SystemExit, match="no pinned file"):
        load_copy_free(path, "calib1890", entry, MANIFEST)
    with pytest.raises(SystemExit, match="built on manifest"):
        load_copy_free(path, "main1909", entry, "8" * 64)
    bad = {"files": {"main1909": {"sha256": "0" * 64}}}
    with pytest.raises(SystemExit, match="differs from the pinned"):
        load_copy_free(path, "main1909", bad, MANIFEST)


def test_report_v2_requires_the_list_when_the_protocol_pins_one(tmp_path):
    path, entry = _list(tmp_path, {"a": 0, "b": 1})
    pre = {"heldout": {"copy_free": entry}, "data_builds": [{"name": "v2", "manifest_sha256": MANIFEST}]}
    with pytest.raises(SystemExit, match="requires --copy-free-list"):
        copy_free_gate(pre, None, "main1909", "v2")
    with pytest.raises(SystemExit, match="no heldout.copy_free"):
        copy_free_gate({"data_builds": []}, path, "main1909", "v2")
    assert copy_free_gate({"data_builds": []}, None, "main1909", "v2") == (None, None)  # phase one / unpinned
    ids, prov = copy_free_gate(pre, path, "main1909", "v2")
    assert ids == {"a"} and prov["n_copy_free"] == 1 and prov["sha256"] == entry["files"]["main1909"]["sha256"]


def _rep(p_full, p_cf, arm_mean, base_lo, cf_lo):
    co = {"share_model": 0.3, "share_heldout": 0.1, "p_vs_heldout": p_full, "share_ngram3": 0.1, "p_vs_ngram3": 0.001}
    if p_cf is not None:
        co[COPY_FREE_KEY] = {"n": 40, "share": 0.12, "p": p_cf}
    orig = {"heldout_pre1910 (baseline)": {"16": {"ci_lo": base_lo}}, "model:A": {"16": {"mean": arm_mean}}}
    if cf_lo is not None:
        orig["heldout_pre1910 copy-free (baseline)"] = {"16": {"ci_lo": cf_lo}}
    return {"primary": {"A": {"confirmatory": True, "hypotheses": {}, "cooccurrence": co, "coherence_ok_share": 0.9,
                              "coherence_ok_share_baselines": {"ngram3": 0.5}}},
            "originality": orig, "trend": {}}


def test_s2_and_s4_need_both_held_out_versions():
    pre = {"alpha": 0.05}
    ok = success_checklist(_rep(0.001, 0.001, 0.6, 0.5, 0.55), pre)["A"]
    assert ok["S2_cooccurrence_same_pieces"] and ok["S4_no_copies_and_originality_in_baseline_range"]
    s2 = success_checklist(_rep(0.001, 0.2, 0.6, 0.5, 0.55), pre)["A"]  # passes the full set, fails copy-free
    assert not s2["S2_cooccurrence_same_pieces"]
    s4 = success_checklist(_rep(0.001, 0.001, 0.6, 0.5, 0.65), pre)["A"]  # copy-free range is higher: fails
    assert s4["S4_no_copies_and_originality_in_baseline_range"] is False
    full_only = success_checklist(_rep(0.2, 0.001, 0.4, 0.5, 0.3), pre)["A"]  # copy-free can never rescue a fail
    assert not full_only["S2_cooccurrence_same_pieces"]
    assert full_only["S4_no_copies_and_originality_in_baseline_range"] is False
    old = success_checklist(_rep(0.001, None, 0.6, 0.5, None), pre)["A"]  # no list (phase one): unchanged
    assert old["S2_cooccurrence_same_pieces"] and old["S4_no_copies_and_originality_in_baseline_range"]


def test_arm_e_s2_needs_the_copy_free_comparison_too():
    prereg = json.load(open(os.path.join(EVAL, "v2", "prereg.json")))
    hyps = [h["primary"] for h in prereg["hypotheses"]]
    rng = np.random.default_rng(1)

    def table(shift, n=60):
        df = pd.DataFrame({m: rng.normal(shift, 1, n) for m in hyps})
        df["coherence_ok"], df["copy_disqualified"] = 1.0, 0
        return df

    lin = {"E": {s: table(3.0) for s in range(20, 30)}, "E0": {s: table(0.0) for s in range(20, 30)},
           "ngram": {s: table(0.0) for s in range(20, 30)}}
    corpus = table(0.0, 400)
    base = arm_e_section(lin, corpus, table(0.0), prereg)
    assert base["cooccurrence"]["met"] and "vs_heldout_copy_free" not in base["cooccurrence"]["tests"]
    cf_easy = arm_e_section(lin, corpus, table(0.0), prereg, heldout_copy_free=table(0.0))
    assert cf_easy["cooccurrence"]["met"] and "vs_heldout_copy_free" in cf_easy["cooccurrence"]["tests"]
    cf_hard = arm_e_section(lin, corpus, table(0.0), prereg, heldout_copy_free=table(6.0))  # copy-free set elevated
    assert not cf_hard["cooccurrence"]["met"] and cf_hard["criteria"]["S2_cooccurrence"] is False


def test_pins_are_read_through_the_amendments_overlay(tmp_path):
    """The frozen prereg.json keeps data_builds v2 null; Amendment 6 pins it in amendments.json, and the readers
    (mtselect.inputs.pinned_split, mtcoh.frozen.numbers) see the overlay."""
    from mtcoh import frozen
    from mtselect.inputs import pinned_split

    (tmp_path / "val.jsonl").write_text("{}\n")
    sha = hashlib.sha256(b"{}\n").hexdigest()
    (tmp_path / "manifest.json").write_text(json.dumps({"files": {"val.jsonl": {"sha256": sha}}}))
    msha = hashlib.sha256((tmp_path / "manifest.json").read_bytes()).hexdigest()
    proto = tmp_path / "proto"
    proto.mkdir()
    builds = [{"name": "v1.4.2", "manifest_sha256": "x"}, {"name": "v2", "manifest_sha256": None}]
    (proto / "prereg.json").write_text(json.dumps({"data_builds": builds}))
    with pytest.raises(SystemExit, match="not pinned"):
        pinned_split(str(tmp_path / "val.jsonl"), str(proto / "prereg.json"))
    nums = tmp_path / "n.json"
    nums.write_text(json.dumps({"manifest_sha256": msha, "experiments": {}}))
    pinned = [builds[0], {"name": "v2", "manifest_sha256": msha}]
    (proto / "amendments.json").write_text(json.dumps([
        {"id": "A6", "date": "2026-11-24", "path": "data_builds", "value": pinned, "reason": "pin"},
        {"id": "A6b", "date": "2026-11-24", "path": "frozen_numbers_sha256",
         "value": hashlib.sha256(nums.read_bytes()).hexdigest(), "reason": "pin"}]))
    assert pinned_split(str(tmp_path / "val.jsonl"), str(proto / "prereg.json"))["manifest_sha256"] == msha
    assert frozen.numbers.__wrapped__(str(nums), str(proto / "prereg.json"))["manifest_sha256"] == msha
