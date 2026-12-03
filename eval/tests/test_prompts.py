"""Arm B/B0 prompt draw (draft-3 rule): metadata only, scarcest category first, controls carry no ingredient tag."""

from __future__ import annotations

import json
import subprocess
import sys

from fixtures import abc
from mteval.baserates import load_prereg
from mteval.prompts import draw

PREREG = load_prereg(__file__.rsplit("/tests/", 1)[0] + "/prereg.json")

PLAIN = abc("4/4", "C", ["C2 D2 E2 F2"] * 12)
PICKUP = "X:1\nM:4/4\nL:1/8\nK:C\nV:1 clef=treble\n[V:1]G2|\n" + "".join("[V:1]C2 D2 E2 F2|\n" for _ in range(12))
SHORT = abc("4/4", "C", ["C2 D2 E2 F2"] * 6)  # 4 prompt bars + 2: too short to continue


def _build(tmp_path, recs):
    for split in ("train", "val", "test"):
        with open(tmp_path / f"{split}.jsonl", "w") as fh:
            for r in recs:
                if r.get("split", "test") == split:
                    fh.write(json.dumps({"experiments": ["main1909", "calib1890"], "year": 1900, **r}) + "\n")
    return str(tmp_path)


def _rec(i, tags, text=PLAIN, **kw):
    return {"id": f"r{i:03d}", "tags": tags, "abc": text, **kw}


def test_draw_rules(tmp_path):
    recs = [_rec(i, ["march"]) for i in range(30)]
    recs += [_rec(100 + i, ["march", "rag"]) for i in range(6)]  # rags also tagged march
    recs += [_rec(200 + i, ["minstrel_song"]) for i in range(4)]  # below the minimum of 5
    recs += [_rec(300, ["reel"], PICKUP), _rec(301, ["reel"], SHORT)] + [_rec(302 + i, ["reel"]) for i in range(5)]
    recs += [_rec(400 + i, ["waltz"]) for i in range(5)] + [_rec(410, ["waltz", "rag"])]
    recs += [_rec(420 + i, ["waltz"], composer="Joplin") for i in range(3)]  # waltzes by a rag composer
    recs += [_rec(430, ["rag"], composer="Joplin", split="train")]
    recs += [_rec(500 + i, ["chorale"], split="train") for i in range(30)]  # training records are never prompts
    b = _build(tmp_path, recs)
    rows, summ = draw(b, "main1909", "B", PREREG)
    by = {}
    for r in rows:
        by.setdefault(r["category"], []).append(r)
    assert len(by["rag_cakewalk"]) == 7  # the rags go to the scarcer category, not to march
    assert len(by["march"]) == 20 and all(r["source_id"] < "r100" for r in by["march"])
    assert "minstrel_parlour" not in by and summ["categories"]["minstrel_parlour"]["status"].startswith("dropped")
    reel = {r["source_id"]: r for r in by["hornpipe_reel"]}
    assert "r301" not in reel and reel["r300"]["prompt_bars"] == 5
    assert reel["r300"]["abc"].count("[V:1]") == 5
    assert "r42" not in "".join(r["source_id"][:3] for r in by.get("rag_cakewalk", []))
    assert len({r["source_id"] for r in rows}) == len(rows)
    assert rows == draw(b, "main1909", "B", PREREG)[0]  # deterministic
    assert summ["categories"]["rag_cakewalk"]["composers"] == {"(none)": 7}
    assert sum(summ["categories"]["march"]["sources"].values()) == 20

    rows0, _ = draw(b, "main1909", "B0", PREREG)
    assert {r["category"] for r in rows0} == {"waltz"} and "r410" not in {r["source_id"] for r in rows0}
    assert not any(r["source_id"].startswith("r42") for r in rows0)

    rowsc, summc = draw(b, "calib1890", "B", PREREG)
    assert "rag_cakewalk" not in {r["category"] for r in rowsc}
    assert not any("r1" == r["source_id"][:2] for r in rowsc)  # rag-tagged records excluded from calib1890


def test_calib1890_year_limit(tmp_path):
    recs = [_rec(i, ["march"], year=1891 + (i % 2) * -10) for i in range(20)]
    rows, _ = draw(_build(tmp_path, recs), "calib1890", "B", PREREG)
    assert rows and all(r["source_year"] <= 1890 for r in rows)


def test_prompts_never_loads_detectors():
    code = ("import sys, mteval.prompts; bad=[m for m in sys.modules if m.startswith(('mteval.features', "
            "'mteval.classifier','mteval.report','mteval.stats','mteval.theory','mteval.copying','mteval.extract'))]; "
            "assert not bad, bad")
    subprocess.run([sys.executable, "-c", code], check=True)


def test_first_bars_header_only_from_the_top():
    import pytest

    from mteval.baselines import first_bars

    t = "X:1\nM:4/4\nL:1/8\nK:C\n[V:1]C8|\n[V:1]D8|\nw:words here\n[V:1]E8|\n"
    assert first_bars(t, 2) == "X:1\nM:4/4\nL:1/8\nK:C\n[V:1]C8|\n[V:1]D8|\n"
    with pytest.raises(ValueError):
        first_bars(t, 3)
    with pytest.raises(ValueError):
        first_bars("X:1\nT:Title\nK:C\n[V:1]C8|\n", 1)
