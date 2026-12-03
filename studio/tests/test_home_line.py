"""The home page's line (site/hero/tools/line.json) plays only pieces open with engraving and audio in public-build.json
(director 2026-11-28, after release's dry run 3: e482571's public-build.json did not list own/bwv269, the project's own
typesetting of the Breitkopf print that replaced a GPL corpus chorale, so the export failed the home page). Own
typesetting under site/hero/own/ is a source class of its own: open, with the sidecar's licence and credit."""
import hashlib
import json

import pytest

from studio import site as S


def _tree(tmp_path, rows, n_points):
    (tmp_path / "atlas").mkdir()
    ids = [f"corpus:{i}" for i in range(n_points)]
    (tmp_path / "atlas" / "atlas-data.js").write_text("window.__ATLAS=" + json.dumps({"points": {"id": ids}}) + ";\n")
    (tmp_path / "public-build.json").write_text(json.dumps({"public": True, "pieces": rows}))
    return ids


def test_own_typesetting_is_open_with_its_sidecars_licence_and_credit():
    rows = {r["id"]: r for r in S.own_rows()}
    r = rows["own/bwv269-aus-meines-herzens-grunde-breitkopf"]
    side = json.loads((S.OWN / "bwv269-aus-meines-herzens-grunde-breitkopf.krn.license.json").read_text())
    assert r["licence_class"] == "open" and r["engraving"] and r["audio"]
    assert r["license"] == side["license"] and "CC BY 4.0" in r["license"] and r["credit"] == side["attribution"]
    assert r["sha256"] == hashlib.sha256((S.OWN / "bwv269-aus-meines-herzens-grunde-breitkopf.krn").read_bytes()).hexdigest()


def test_a_line_piece_missing_from_public_build_json_fails_and_listing_it_passes(tmp_path):
    cfg = json.loads(S.HERO_LINE.read_text())
    n = max(int(c["atlas"]) for c in cfg["pieces"] if c.get("atlas") is not None) + 1
    ids = _tree(tmp_path, [], n)
    want, bad = S.home_line_ids(tmp_path)
    assert not bad and "own/bwv269-aus-meines-herzens-grunde-breitkopf" in want
    assert all(not x.startswith("corpus:") or x in ids for x in want)
    # every line piece open except the own typesetting: as on e482571
    rows = [{"id": x, "licence_class": "open", "license": "Public domain", "engraving": True, "audio": True}
            for x in want if not x.startswith("own/")]
    (tmp_path / "public-build.json").write_text(json.dumps({"public": True, "pieces": rows}))
    assert S.home_line_problems(tmp_path) == [
        "home line: own/bwv269-aus-meines-herzens-grunde-breitkopf is not open with engraving and audio in "
        "public-build.json (not listed)"]
    (tmp_path / "public-build.json").write_text(json.dumps({"public": True, "pieces": rows + S.own_rows()}))
    assert S.home_line_problems(tmp_path) == []
    # a closed piece on the line fails too
    rows[0] = rows[0] | {"licence_class": "gpl", "engraving": False, "audio": False}
    (tmp_path / "public-build.json").write_text(json.dumps({"public": True, "pieces": rows + S.own_rows()}))
    assert S.home_line_problems(tmp_path) == [f"home line: {rows[0]['id']} is not open with engraving and audio in public-build.json"]


def test_a_fixture_atlas_smaller_than_the_corpus_is_not_checked_against_the_line(tmp_path):
    _tree(tmp_path, [], 40)
    assert not S._line_fits(tmp_path)


def test_the_held_out_public_passes():
    out = S.ROOT / "out-public"
    if not (out / "public-build.json").exists():
        pytest.skip("no out-public in this checkout")
    assert S.home_line_problems(out) == []
