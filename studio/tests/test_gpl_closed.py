"""GPL-sourced pieces (director 2026-11-27, on release's GPL check of the public build: 293 DDMAL chorales and 1,654
O'Neill tunes shipped as open, with score, text, note lists and incipits): no notation, audio, MIDI, ABC/kern text,
excerpt or engraved image derived from a GPL-licensed encoding ships. The point stays, closed and labelled
"score not shown (GPL source)"; site.gpl_problems fails a tree that ships any of it (verify() runs it on every build)."""
import json

from studio import atlas as A
from studio import i18n, site


def test_gpl_text_closes_a_piece_and_labels_it():
    for lic in ("GPL v2+ (O'Neill's Project)", "GPL-3.0 (repo LICENSE)", "GNU General Public License v3"):
        row = {"license_class": "open", "license": lic}
        assert A.is_gpl(lic) and A.licence_class(row) == "restricted" and A.licence_why(row) == i18n.t("atlas.why.gpl")
        assert A.licence_why_code(row) == "gpl"
    for lic in ("LGPL-3.0", "CC BY 4.0", "public domain"):
        assert not A.is_gpl(lic)
    assert A.licence_class({"license_class": "open", "license": "CC BY 4.0"}) == "open"


def _tree(tmp_path, cls, engr):
    tmp_path.mkdir()
    pb = {"public": True, "pieces": [
        {"id": "music21-corpus:oneills1850/0001-0050#0", "licence_class": cls, "license": "GPL v2+ (O'Neill's Project)",
         "engraving": engr, "audio": engr},
        {"id": "x:open", "licence_class": "open", "license": "CC0", "engraving": True, "audio": True}]}
    (tmp_path / "public-build.json").write_text(json.dumps(pb), encoding="utf-8")
    (tmp_path / "story").mkdir()
    (tmp_path / "story" / "index.html").write_text("<html>no gpl here</html>", encoding="utf-8")
    return tmp_path


def test_the_check_fails_an_open_gpl_piece_and_passes_a_closed_one(tmp_path):
    bad = site.gpl_problems(_tree(tmp_path / "a", "open", True))
    assert bad and "GPL source but licence_class open" in bad[0]
    assert site.gpl_problems(_tree(tmp_path / "b", "gpl", False)) == []


def test_a_page_carrying_a_gpl_piece_fails(tmp_path):
    t = _tree(tmp_path / "c", "gpl", False)
    (t / "story" / "index.html").write_text('<script>{"prompt_source_id":"music21-corpus:oneills1850/0001-0050#0"}</script>', encoding="utf-8")
    bad = site.gpl_problems(t)
    assert bad and "story/index.html: carries 1 GPL-sourced piece" in bad[0]
