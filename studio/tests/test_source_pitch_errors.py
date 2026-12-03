"""Pieces whose source encoding has a part at the wrong pitch (director 2026-11-27): 10 rows, 8 from studio's *ITr
scan (13 parts that sit 2 to 7 semitones off the chord the other parts sound; e.g. Elsner's Missa in B op. 47, Gloria,
horn 2 "in Es" converted with the F horn's interval) and 2 from data's KI-1 list that the scan cannot judge or backs
below its bar (BWV 1046g's horns by key signature; Staromiejski's Violino 2do). The point stays, closed like a GPL one,
labelled "score not shown: a part in the source encoding is at the wrong pitch"; no note is moved.
site.source_error_problems (run by verify()) fails a tree that ships any notation or audio of them."""
import hashlib
import json
from pathlib import Path

import pytest

from studio import atlas as A
from studio import i18n, site

RAW = A.DEFAULT_TRAIN.parents[2]  # the data tree the list's source_path is relative to


def test_the_list_pins_ten_rows_each_with_its_evidence():
    assert len(A.SOURCE_ERRORS) == 10
    scan = [r for r in A.SOURCE_ERRORS.values() if r["evidence"].startswith("harmonic (studio itrscan)")]
    assert len(scan) == 8
    for rid, r in A.SOURCE_ERRORS.items():
        assert len(r["sha256"]) == 64 and r["parts"] and r["source_path"].endswith(".krn") and r["evidence"]
    for r in scan:
        for p in r["parts"]:  # each part the scan lists fits the other parts' chords far better at another pitch
            assert p["best_shift_down_semitones"] != 0 and p["in_chord_at_best_shift"] >= 0.8
            assert p["in_chord_at_best_shift"] - p["in_chord_as_encoded"] >= 0.25
    for r in A.SOURCE_ERRORS.values():
        if r not in scan:
            assert r["evidence"].startswith("data KI-1: written")


@pytest.mark.skipif(not RAW.is_dir(), reason="the data tree with the raw kern is not on this machine")
def test_the_pins_match_the_raw_files():
    for r in A.SOURCE_ERRORS.values():
        assert hashlib.sha256((RAW / r["source_path"]).read_bytes()).hexdigest() == r["sha256"], r["id"]


def test_a_listed_row_is_closed_and_labelled():
    rid = next(iter(A.SOURCE_ERRORS))
    row = {"id": rid, "license_class": "open", "license": "CC-BY-4.0"}
    assert A.licence_class(row) == "restricted"
    assert A.licence_why(row) == A.SOURCE_ERROR_WHY == i18n.t("atlas.why.source_error")  # the list's own words = the catalogue's
    assert A.licence_why_code(row) == "source_error"
    assert A.licence_class({"id": "x:other", "license_class": "open", "license": "CC-BY-4.0"}) == "open"


def _tree(tmp_path, cls, engr, page="<html>nothing here</html>"):
    tmp_path.mkdir()
    rid = next(iter(A.SOURCE_ERRORS))
    pb = {"public": True, "pieces": [
        {"id": rid, "licence_class": cls, "license": "CC-BY-4.0", "engraving": engr, "audio": engr},
        {"id": "x:open", "licence_class": "open", "license": "CC0", "engraving": True, "audio": True}]}
    (tmp_path / "public-build.json").write_text(json.dumps(pb), encoding="utf-8")
    (tmp_path / "story").mkdir()
    (tmp_path / "story" / "index.html").write_text(page, encoding="utf-8")
    return tmp_path, rid


def test_the_check_fails_an_open_listed_piece_and_passes_a_closed_one(tmp_path):
    t, _ = _tree(tmp_path / "a", "open", True)
    bad = site.source_error_problems(t)
    assert bad and "source pitch error but licence_class open" in bad[0]
    t, _ = _tree(tmp_path / "b", "source_error", False)
    assert site.source_error_problems(t) == []


def test_a_page_carrying_a_listed_piece_fails(tmp_path):
    rid = next(iter(A.SOURCE_ERRORS))
    t, _ = _tree(tmp_path / "c", "source_error", False, f'<script>{{"prompt_source_id":{json.dumps(rid)}}}</script>')
    bad = site.source_error_problems(t)
    assert bad and "story/index.html: carries 1 piece(s) with a source pitch error" in bad[0]


OUT_PUBLIC = Path(__file__).resolve().parents[1] / "out-public"


@pytest.mark.skipif(not (OUT_PUBLIC / "public-build.json").exists(), reason="no built out-public here")
def test_the_held_out_public_is_checked():
    """On a tree built before the list (2a61114's out-public) the check fails: the 8 ship score, text and sound."""
    pb = json.loads((OUT_PUBLIC / "public-build.json").read_text(encoding="utf-8"))
    if any(p.get("licence_class") == "source_error" for p in pb["pieces"]):
        assert site.source_error_problems(OUT_PUBLIC) == []
    else:
        assert site.source_error_problems(OUT_PUBLIC)
