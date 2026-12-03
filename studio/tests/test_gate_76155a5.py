"""Design's gate on studio 76155a5 (sheet f358962), the Python parts. ST11: a public build refuses a page whose pieces
ran out of engraving time (a slow, uncached or busy build shipped five story scores as text cards, silently); the
public builds give a piece 1800 s. ST10's test (the staves rule over the bars drawn) is in test_gate_011cbe7.py."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio import page, site  # noqa: E402


def _page(tmp_path, pieces):
    p = tmp_path / "index.html"
    p.write_text('<script type="application/json" id="studio-index">' + json.dumps({"site": {}, "pieces": pieces}) + "</script>", encoding="utf-8")
    return p


def _text(id_, error):  # a piece kept as text, its reason stored as a page stores it (in words, page.plain_error)
    return {"id": id_, "render": page.text_piece({"id": id_}, "X:1", error).render}


def test_a_public_page_with_a_timed_out_piece_is_refused(tmp_path):
    # the first matcher read the exception ("TimeoutError: ...") and missed the worded reason a page holds: the cold
    # build with a 20 s cap kept 54 story pieces as text and was not refused
    page_ = _page(tmp_path, [{"id": "A-ts0-s100001", "render": {}},
                             _text("C-ts0-step788-uncond-s410029", "TimeoutError: rendering took over 600 s"),
                             _text("C-ts0-s10411825", "ValueError: no playable notes in the score")])
    assert "TimeoutError" not in page_.read_text(encoding="utf-8")
    assert site.timed_out(page_) == ["C-ts0-step788-uncond-s410029"]  # an unreadable score is a text card by right
    with pytest.raises(SystemExit, match="1 pieces ran out of engraving time.*s410029"):
        site.refuse_timeouts(page_, "the results story")
    site.refuse_timeouts(_page(tmp_path, [{"id": "x", "render": {}}]), "the showcase")  # none: no refusal


def test_the_public_builds_give_a_piece_time():
    src = (ROOT / "src/studio/site.py").read_text(encoding="utf-8")
    assert site.PUBLIC_PIECE_TIMEOUT >= 1200
    assert src.count('"--piece-timeout", str(PUBLIC_PIECE_TIMEOUT)') == 3  # story, phase-one, showcase
    assert src.count("refuse_timeouts(") == 4  # the definition and the three builds
