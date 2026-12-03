import hashlib
import json
import os

import pandas as pd

import mtdata.drop_patch as dp


def _rec(i, exps):
    return json.dumps({"id": i, "kind": "general", "year": 1880, "experiments": exps, "text": "x" * 40}) + "\n"


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def test_exp_drop(tmp_path, monkeypatch):
    b = tmp_path / "build" / "vB"
    (b / "calib1890").mkdir(parents=True)
    (b / "audit_logs").mkdir()
    both, main_only = ["main1909", "calib1890"], ["main1909"]
    (b / "text_train.jsonl").write_text(_rec("a", both) + _rec("b", both) + _rec("c", main_only) + _rec("d", both))
    (b / "text_val.jsonl").write_text(_rec("v", both))
    (b / "calib1890/text_train.jsonl").write_text(_rec("a", both) + _rec("b", both) + _rec("d", both))
    (b / "calib1890/text_val.jsonl").write_text(_rec("v", both))
    (b / "train.jsonl").write_text('{"id": "s"}\n')
    (b / "audit_logs/doc_actions.jsonl").write_text("")
    (b / "text_stats.json").write_text(json.dumps({"v1_2_patch": {"text_chars": {"train:general:main1909": 160,
                                                   "train:general:calib1890": 120}, "text_records": {"train:general": 4}}}))
    (b / "patch_report.json").write_text(json.dumps({"remaining_tokens_chars_div_4": {"general:main1909": 40,
                                                                                        "general:calib1890": 30}}))
    (b / "finalize_report.json").write_text(json.dumps({"text_train.jsonl": {"main1909": 4, "calib1890": 3},
                                                        "text_val.jsonl": {"main1909": 1, "calib1890": 1}}))
    pd.DataFrame({"id": list("abcdv"), "decision": ["accept"] * 5, "reason": [""] * 5}).to_parquet(
        b / "text_docs.parquet", index=False)
    (tmp_path / "list.jsonl").write_text(json.dumps({"id": "a", "experiment": "calib1890", "evidence": "1894"}) + "\n" +
                                         json.dumps({"id": "d", "experiment": "main1909", "evidence": "1912"}) + "\n")
    monkeypatch.setattr(dp, "DATA", str(tmp_path))
    monkeypatch.setitem(dp.CALIB_DROPS, "vN", ("list.jsonl", "test"))
    dp.exp_drop("vB", "vN")
    n = tmp_path / "build" / "vN"
    ids = lambda p: [json.loads(x)["id"] for x in open(p)]
    assert ids(n / "text_train.jsonl") == ["a", "b", "c"]          # main1909 entry d leaves main
    assert ids(n / "calib1890/text_train.jsonl") == ["b"]           # a (calib) and d (main) leave calib
    for f in ("text_val.jsonl", "calib1890/text_val.jsonl", "train.jsonl"):
        assert _sha(n / f) == _sha(b / f)
    fin = json.load(open(n / "finalize_report.json"))
    assert fin["text_train.jsonl"] == {"main1909": 3, "calib1890": 1}
    acts = [json.loads(x) for x in open(n / "audit_logs/doc_actions.jsonl")]
    assert {(a["id"], a["action"]) for a in acts} == {("a", "remove_from_experiment"), ("d", "drop")}
    d = pd.read_parquet(n / "text_docs.parquet").set_index("id")
    assert d.loc["d", "decision"] == "reject" and d.loc["a", "decision"] == "accept"
    rem = json.load(open(n / "patch_report.json"))["remaining_tokens_chars_div_4"]
    assert rem == {"general:main1909": 30, "general:calib1890": 10}
