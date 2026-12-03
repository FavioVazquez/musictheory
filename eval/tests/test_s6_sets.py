"""S6-auto real-piece sets (v2 sections 14.1, 14.3, 14.4): drawn from metadata only, development set excluded."""

import json
import random

import pytest

from fixtures import ALL
from mtjudge import sets as S
from mtjudge.s6 import development_ids

ABC = next(iter(ALL.values()))


def _w(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))


def _build(tmp_path):
    dev = sorted(development_ids())[0]
    r = lambda i, **k: {"id": i, "abc": ABC, "year": k.pop("year", 1850), "tags": k.pop("tags", []),
                        "omr": k.pop("omr", False), "experiments": k.pop("exp", ["main1909", "calib1890"]),
                        "source": "fx", **k}
    test = [r(f"t{i:03d}") for i in range(90)] + [r("t-omr", omr=True), r(dev)]
    test += [r("t-rag1900", year=1900, tags=["rag"], exp=["main1909"])]
    val = [r(f"v{i:03d}") for i in range(10)] + [r("v-march1899", year=1899, tags=["march"], exp=["main1909"]),
                                                r("v-omr", omr=True)]
    refs = [r("solo", year=1925, tags=["jazz_solo_transcription"], exp=[]),
            r("blues", year=1920, tags=["blues"], exp=[]), r("rag1915", year=1915, tags=["rag"], exp=[]),
            r("folk", year=1932, tags=["eval_only"], exp=[]), r("late", year=1940, tags=["blues"], exp=[])]
    _w(tmp_path / "test.jsonl", test)
    _w(tmp_path / "val.jsonl", val)
    _w(tmp_path / "eval_only" / "reference_post1911.jsonl", refs)
    return dev


def test_gate_sets_follow_the_registered_rules(tmp_path):
    dev = _build(tmp_path)
    o = S.build_sets(str(tmp_path))
    v1, v2, vc = o["sets"]["V1"], o["sets"]["V2"], o["sets"]["Vcalib"]
    ids = lambda rs: [x["id"] for x in rs]
    assert dev not in {i for d in o["sets"].values() for side in d.values() for i in ids(side)}
    pool = sorted(x for x in [f"t{i:03d}" for i in range(90)] + ["t-rag1900"])  # non-OMR main1909 test, dev removed
    assert ids(v1["neg"]) == random.Random("20261121|s6|V1").sample(pool, 60) and "t-omr" not in ids(v1["neg"])
    assert sorted(ids(v1["pos"])) == ["blues", "rag1915", "solo"]  # 1940 is outside 1912-1935; folk is not jazz-tagged
    assert sorted(ids(v2["pos"])) == ["blues", "rag1915"]  # transcribed solos excluded
    assert sorted(ids(v2["neg"])) == ["t-rag1900", "v-march1899"]
    assert ids(vc["pos"]) == ["t-rag1900"] and len(vc["neg"]) == 60
    assert ids(o["anchors_post"]) == ["folk"]  # references in no V1/V2 set
    assert "v-omr" not in ids(o["anchors_pre"]["main1909"])
    held = set(ids(o["heldout"]["main1909"]))
    assert not held & (set(ids(v1["neg"])) | set(ids(vc["neg"]))) and dev not in held and "t-omr" not in held
    m = S.manifest(o, "x" * 64)
    assert m["counts"]["V1"] == {"neg": 60, "pos": 3} and "abc" not in json.dumps(m)


def test_gate_items_group_every_listed_set(tmp_path):
    _build(tmp_path)
    o = S.build_sets(str(tmp_path))
    items, skipped = S.gate_items(o["sets"], "calib1890", ["V1", "V2", "Vcalib"])
    assert {x["group"] for x in items} == {f"gate:{s}:{p}" for s in ("V1", "V2", "Vcalib") for p in ("neg", "pos")}
    assert all(v == [] for v in skipped.values())


def test_pinned_build_is_required(tmp_path):
    _build(tmp_path)
    (tmp_path / "manifest.json").write_text("{}")
    with pytest.raises(SystemExit, match="not the pinned v2 build"):
        S.check_pinned(str(tmp_path))


def test_pilot_refuses_an_index_of_another_train_split(tmp_path):
    from mteval.copying import CopyIndex
    from mteval.piece import parse_abc
    from mtselect.pilot import copy_index

    rows = [{"id": f"a{i}", "abc": t, "experiments": ["main1909"]} for i, t in enumerate(list(ALL.values())[:4])]
    _w(tmp_path / "train.jsonl", rows)
    idx = CopyIndex.build((r["id"], parse_abc(r["abc"])) for r in rows[:3])
    idx.save(str(tmp_path / "idx.npz"))
    with pytest.raises(SystemExit, match="not the 4"):
        copy_index(str(tmp_path / "train.jsonl"), "main1909", str(tmp_path / "idx.npz"))
    CopyIndex.build((r["id"], parse_abc(r["abc"])) for r in rows).save(str(tmp_path / "idx.npz"))
    assert len(copy_index(str(tmp_path / "train.jsonl"), "main1909", str(tmp_path / "idx.npz")).ids) == 4
