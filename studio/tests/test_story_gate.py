"""Design's gate on studio 1badd15, the results story (never gated before):
SM1, a story built where the repository's files were not found showed no charter, no prompt categories, a calibration
line that fell back to the main one, and "No freeze manifests were found"; the public build now refuses such a page,
and the story reads the tree it sits in when there is no git. Wave 1 minor: the pages showed the reader's raw
exceptions (and the ABC padding's own marker); a piece it could not engrave now gives its reason in words."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio import cli, page, site  # noqa: E402


def test_the_public_story_refuses_missing_inputs():
    full = {"intent": {"question": ["Jazz was not invented from nothing."]},
            "prereg": {"categories": ["march"], "calibration_B": {"targets": ["h5"]}, "hypotheses": [{"id": "H1"}]},
            "frozen": {"pools": [{"run": "gen-v1.4.2-main1909-A-s0"}], "commits": ["ca15c7e 2026-11-22"]}}
    assert site.story_inputs_missing(full) == []
    # design's quote of the empty page data
    empty = {"prereg": {"categories": [], "prompt_bars": None, "alpha": None, "calibration_B": None, "version": None}, "frozen": {}}
    assert site.story_inputs_missing(empty) == ["docs/INTENT.md's question (the charter)", "docs/prereg.json's prompt categories",
                                                "docs/prereg.json's calibration_B", "docs/prereg.json's hypotheses",
                                                "eval/frozen's freeze manifests",
                                                "the freeze commits (the reports' runs.<run>.committed)"]
    no_commits = dict(full, frozen={"pools": full["frozen"]["pools"], "commits": []})  # design ST2 (011cbe7): "Freeze commits: —"
    assert site.story_inputs_missing(no_commits) == ["the freeze commits (the reports' runs.<run>.committed)"]


def test_freeze_commits_travel_with_the_reports(tmp_path):
    """Design ST2 (011cbe7): the commits came from git history, which an archive build or a one-commit release lacks."""
    import json
    from studio import story
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(); b.mkdir()
    (a / "report.json").write_text(json.dumps({"runs": {"x": {"committed": "ca15c7ee4cfa9133a7c1b5de5ac5da99628c1e4d 2026-11-22T12:27:10Z"},
                                                        "y": {"committed": "0061735dae38c47bc356be2fc6bfb356a40e4ebc 2026-11-22T14:15:41Z"},
                                                        "z": {"committed": None}, "w": {}}}))
    (b / "report.json").write_text(json.dumps({"runs": {"x": {"committed": "ca15c7ee4cfa 2026-11-22T12:27:10Z"}, "bad": {"committed": "not a commit"}}}))
    assert story.freeze_commits([a, b, tmp_path / "none"]) == ["0061735 2026-11-22", "ca15c7e 2026-11-22"]
    fz = story.frozen(None, [a])
    assert fz == {}  # no manifests folder: nothing to count (the build refuses it on the manifests)


def test_without_git_the_story_reads_its_own_tree(monkeypatch):
    from studio import pools
    monkeypatch.setattr(pools, "default_frozen_dir", lambda: None)
    root = cli._repo_root()
    here = Path(cli.__file__).resolve().parents[3]
    assert root == (here if (here / "docs" / "INTENT.md").is_file() else None)


def test_engraver_errors_read_as_words():
    seen = ["ValueError: no playable notes in the score",
            "ABCHandlerException: Bad chord indicator: [M:2/2 \"@studio-pad\"z8 z1 z1/2|: no closing bracket found.",
            "ABCHandlerException: no active default note length provided for note processing. tPrev: <music21.abcFormat.ABCBar '|:'>",
            "MeterException: Cannot set partition by 2 (2/4222)",
            "AttributeError: 'Opus' object has no attribute 'parts'",
            "ValueError: too many values to unpack (expected 2)",
            "TimeoutError: render took too long"]
    from studio.i18n import t
    said = [page.plain_error(e) for e in seen]
    assert said == [t(f"page.error.{c}") for c in ("no_notes", "chord_bracket", "no_note_length", "time_signature",
                                                   "abc_reader", "abc_reader", "timeout")]
    assert said[0] == "it holds no playable notes"  # the words, in English
    p = page.text_piece({"id": "x"}, "X:1\n", seen[1])
    assert p.render == {"error": t("page.error.chord_bracket")}
    assert not any(w in str(p.render) for w in ("Error", "Exception", "studio-pad", "music21"))
