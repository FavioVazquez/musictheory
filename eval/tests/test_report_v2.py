"""v2 report gates and sections (docs/v2/PREREGISTRATION.md, frozen on main 4f61394, + amendments)."""

import json
import os
import subprocess
from types import SimpleNamespace

import pytest

from fixtures import ALL
from mteval.baselines import generate, write_run
from mteval.cli import main
from mteval import report_v2 as r2

EVAL = os.path.join(os.path.dirname(__file__), "..")
REPO = os.path.abspath(os.path.join(EVAL, ".."))


def _has(commit):
    return subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{commit}^{{commit}}"]).returncode == 0


needs_main = pytest.mark.skipif(not (_has("4f61394") and _has("main")), reason="main history not available")


@needs_main
def test_protocol_from_main_with_amendments():
    head = subprocess.run(["git", "-C", REPO, "rev-parse", "main"], capture_output=True, text=True).stdout.strip()
    proto, prov = r2.protocol_v2(REPO, head)
    assert prov["verified"] and "A1" in prov["amendment_ids"] and proto["arm_E"]["window"] == 2
    assert any(h.startswith("Amendment 1") for h in prov["amendment_headings"])
    with pytest.raises(SystemExit, match="missing"):  # before docs/v2 existed
        r2.protocol_v2(REPO, "8add256")
    mine = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if subprocess.run(["git", "-C", REPO, "merge-base", "--is-ancestor", mine, "main"]).returncode:
        with pytest.raises(SystemExit, match="ancestor"):  # a lane commit that is not on main
            r2.protocol_v2(REPO, mine)


@needs_main
def test_effective_prereg_pins_and_changes_table():
    head = subprocess.run(["git", "-C", REPO, "rev-parse", "main"], capture_output=True, text=True).stdout.strip()
    proto, _ = r2.protocol_v2(REPO, head)
    assert r2.effective_prereg(proto, "v1.4.2")["data_build"]["manifest_sha256"].startswith("e7d4f99b")
    v2pin = next(b["manifest_sha256"] for b in proto["data_builds"] if b["name"] == "v2")
    if not v2pin:
        with pytest.raises(SystemExit, match="not pinned"):
            r2.effective_prereg(proto, "v2")
    md = subprocess.run(["git", "-C", REPO, "show", f"{head}:docs/v2/PREREGISTRATION.md"], capture_output=True,
                        text=True).stdout
    rows = r2.changes_table(md)
    assert len(rows) >= 10 and rows[0]["observation"].startswith("30M parameters")


def test_arm_c_gate(tmp_path):
    write_run(str(tmp_path / "selC"), "C", [ALL["hymn"]], 1, {"train_seed": 0, "selection": "C"})
    (tmp_path / "selC" / "selection.json").write_text(json.dumps({"rule": "phase one: NLL floor, then novelty"}))
    with pytest.raises(SystemExit, match="v2"):
        r2.arm_c_gate([str(tmp_path / "selC")], [])
    assert r2.arm_c_gate([str(tmp_path / "selC")], [], sensitivity=True)[0]["rule"].startswith("phase one")
    (tmp_path / "selC" / "selection.json").write_text(json.dumps({"rule": "v2: coherence floor + voice bound, ..."}))
    write_run(str(tmp_path / "nul"), "ngram4", [ALL["hymn"]], 1, {"train_seed": 0, "selection": "C"})
    with pytest.raises(SystemExit):  # a C-scoped null pool without a v2 selection.json
        r2.arm_c_gate([str(tmp_path / "selC")], [f"C:ngram4_sel={tmp_path / 'nul'}"])
    (tmp_path / "nul" / "selection.json").write_text(json.dumps({"rule": "v2: coherence floor + voice bound"}))
    assert len(r2.arm_c_gate([str(tmp_path / "selC")], [f"C:ngram4_sel={tmp_path / 'nul'}"])) == 2


def test_report_facts_deviations_first(tmp_path):
    f = tmp_path / "f.json"
    f.write_text(json.dumps({"items": [{"id": "n", "kind": "implementation_note"}, {"id": "d", "kind": "deviation"}]}))
    assert [x["id"] for x in r2.report_facts(str(f))] == ["d", "n"]
    real = r2.report_facts()
    assert real[0]["kind"] == "deviation"


def test_arm_e_report_end_to_end(tmp_path):
    """Outcome samples of 10 E, E0 and n-gram lineages (tiny, synthetic): gate, lineage tests, S1-S5 wiring."""
    recs = [{"id": f"fx:{k}:{i}", "source": "fx", "omr": False, "composer": f"c{i % 5}", "year": 1700 + 4 * i,
             "experiments": ["main1909"], "abc": v} for i, (k, v) in enumerate(list(ALL.items()) * 4)]
    tr, va = recs[: len(recs) * 3 // 4], recs[len(recs) * 3 // 4:]
    for name, rs in (("train", tr), ("test", va)):
        (tmp_path / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))
    cf, hf = tmp_path / "c.parquet", tmp_path / "h.parquet"
    main(["features", str(tmp_path / "train.jsonl"), "--out", str(cf), "--workers", "1"])
    main(["features", str(tmp_path / "test.jsonl"), "--out", str(hf), "--workers", "1"])
    idx = tmp_path / "idx.npz"
    main(["index", "--corpus", str(tmp_path / "train.jsonl"), "--experiment", "main1909", "--out", str(idx)])
    texts = [r["abc"] for r in tr]
    fz = tmp_path / "frozen"
    fz.mkdir()
    subprocess.run(["git", "-C", str(fz), "init", "-q"], check=True)
    spec = {}
    for c, kind in (("E", "shuffle_bars"), ("E0", "shuffle_pitches"), ("ngram", "random")):
        spec[c] = {}
        for s in range(20, 30):
            d = tmp_path / f"{c}-s{s}"
            write_run(str(d), "A", generate(kind, texts, 6, seed=s), s, {"train_seed": s})
            main(["freeze", str(d), "--frozen-dir", str(fz)])
            spec[c][str(s)] = str(d)
    (tmp_path / "spec.json").write_text(json.dumps(spec))
    pre = json.load(open(os.path.join(EVAL, "v2", "prereg.json")))
    pre["n_boot"], pre["originality"]["n_samples_per_group"] = 50, 4
    args = SimpleNamespace(arm_e_spec=str(tmp_path / "spec.json"), frozen_dir=str(fz), index=str(idx), workers=1,
                           corpus_features=str(cf), heldout_features=str(hf), experiment="main1909",
                           corpus_jsonl=str(tmp_path / "train.jsonl"), heldout_jsonl=str(tmp_path / "test.jsonl"))
    rep = {"coherence_floors": {"coh_bar_validity": 0.0, "coh_groove_consistency": 0.0}}
    with pytest.raises(SystemExit, match="not frozen"):  # manifests written but not committed
        r2.arm_e_report(args, pre, rep)
    subprocess.run(["git", "-C", str(fz), "-c", "user.name=t", "-c", "user.email=t@t", "add", "."], check=True)
    subprocess.run(["git", "-C", str(fz), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "f"],
                   check=True)
    out = r2.arm_e_report(args, pre, rep)
    assert out["unit"] == "lineage" and set(out["criteria"]) >= {"S1", "S2", "S3", "S4", "S5", "S6"}
    assert out["criteria"]["S6"] is None  # S6-auto comes from the judges, after the pools are frozen
    h = out["section"]["hypotheses"]["H1"]
    assert h["vs_E0"]["n"] + h["vs_E0"]["zeros_dropped"] == 10 and "p_holm" in h["vs_ngram"]
    assert "model:E" in out["originality"] and out["criteria"]["S4"] in (True, False)
