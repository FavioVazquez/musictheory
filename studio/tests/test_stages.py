"""Where the experiment stands (studio stages.py, site/stages.json; owner 2026-11-26 via the director): one text for the
Experiment landing, the showcase and the results story. Phase one, v2 and Experiment C complete (their reports are
final; the owner's STORY paragraph, 2026-12-02 16:12Z, via the director); nothing that would publish a v2 or Experiment C
output; every number in it has its source."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio import site, stages  # noqa: E402

DATA = json.loads(stages.SITE.read_text(encoding="utf-8"))


def visible(d):
    return " ".join(stages._texts(d))


def test_the_file_is_clean_and_in_order():
    assert stages.check(DATA) == []
    # STORY (owner 2026-12-02 16:12Z): all three final; both v2 and Experiment C link the results page, never model output
    assert [(s["key"], s["state"]) for s in DATA["stages"]] == [("phase-one", "complete"), ("v2", "complete"), ("expc", "complete")]
    for k in ("v2", "expc"):
        st = next(s for s in DATA["stages"] if s["key"] == k)
        assert "writeup/public/RESULTS-v2.md" in st["status"], k
        assert "now" not in st, k  # the dated line says what runs; nothing does
    low = visible(DATA).lower()
    for stale in ("being evaluated", "will be published when", "under way", "is running", "runs in this order",
                  "main verdicts final", "trains whenever", "follow, each when it is final"):
        assert stale not in low, stale
    assert DATA["lede"].startswith("Phase one, v2 and Experiment C are final; a third attempt is in preparation.")
    # Experiment C's samples are published with its report (experiment_c/results/samples/, minus the copy check's
    # removals); the note says so, and only says that nothing generated is played here (director 2026-12-02)
    assert "Experiment C\u2019s generated samples are in the repository" in DATA["note"]
    assert "is played on this site" in DATA["note"] and "v2\u2019s follow after launch" in DATA["note"]


def test_the_guard_refuses_what_is_not_final():
    v2 = DATA["stages"][1]
    for held in stages.HELD:  # the release's held-results strings, in any case
        assert stages.check(dict(DATA, note=held.upper())), held
    assert stages.HELD == tuple(site.PENDING_MARKERS)
    for h in ("runs/gen-v2-main1909-A/x.abc", "model-samples/v2/index.html", "eval/results/report-v2/report.json",
              "experiment_c/runs/x", "data/pools/v2"):
        f = dict(v2, facts=[{"label": "x", "text": "y", "href": h}])
        assert stages.check(dict(DATA, stages=[DATA["stages"][0], f, DATA["stages"][2]])), h
    # the judges' validation on real pieces is not a model output
    assert not stages.NO_LINK.search("eval/results/s6_gate_v2/")


def test_every_number_has_its_source():
    """Each figure in the text (counts, scores, sizes, times) appears in the file's _sources, so it was checked
    against main; years and day numbers of dates are exempt."""
    src = json.dumps(DATA["_sources"], ensure_ascii=False).replace(",", "")
    hrefs = {f.get("href") for s in DATA["stages"] for f in s.get("facts") or []}
    text = " ".join(t for t in stages._texts(DATA) if t not in hrefs)
    # links, dates, years, commit ids and build versions are not figures
    text = re.sub(r"https://\S+|\b\d{4}-\d\d-\d\d\b|\b\d{1,2} (?:November|December) \d{4}\b|\b(?:31 December )?1[5-9]\d\d\b"
                  r"|\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7}\b|\bv\d+(?:\.\d+)+", " ", text)
    nums = set(re.findall(r"\d[\d,]*(?:\.\d+)?", text))
    missing = [n for n in sorted(nums) if n.replace(",", "") not in src]
    assert missing == [], missing


def test_html_escapes_and_resolves_links():
    d = dict(DATA, note="a <b> & [the story](page:story) and [elsewhere](page:none)")
    out = stages.html(d, {"story": "../story/index.html"})
    assert "a &lt;b&gt; &amp;" in out
    assert '<a href="../story/index.html" data-page="story">the story</a>' in out
    assert "elsewhere" in out and 'data-page="none"' not in out  # a page this tree lacks stays plain text
    assert f"{stages.REPO}/blob/main/docs/v2/PREREGISTRATION.md" in out
    assert f"{stages.REPO}/tree/main/eval/results/s6_gate_v2" in out
    assert out.count('class="stg-item') == 3 and 'role="status"' in out


def test_the_pages_carry_it(tmp_path):
    """verify_stages: each of the three pages shows the block; a page without it, or with a held string, fails."""
    blk = stages.html(DATA)
    for rel in ("experiment/index.html", "showcase/index.html", "story/index.html"):
        (tmp_path / rel).parent.mkdir(parents=True)
        (tmp_path / rel).write_text(f"<script>var D={json.dumps({'stages': {'html': blk}}, ensure_ascii=False)}</script>", encoding="utf-8")
    assert site.verify_stages(tmp_path) == []
    (tmp_path / "story/index.html").write_text("<p>nothing</p>", encoding="utf-8")
    assert site.verify_stages(tmp_path) == ["story/index.html: does not show where the experiment stands (site/stages.json)"]
    (tmp_path / "showcase/index.html").write_text(blk + stages.HELD[1], encoding="utf-8")
    assert any("held-results" in m for m in site.verify_stages(tmp_path))


def test_the_page_scripts_parse():
    """The block's code in app.js (showcase, story) and experiment.js: a redeclared name is a syntax error that no
    Python test sees (the story's chapter 9 first declared a second `G` in one function)."""
    import shutil
    import subprocess

    import pytest
    if not shutil.which("node"):
        pytest.skip("needs node")
    for f in ("app.js", "experiment.js", "sound.js"):
        r = subprocess.run(["node", "--check", str(ROOT / "src/studio/web" / f)], capture_output=True, text=True)
        assert r.returncode == 0, (f, r.stderr)


def test_home_cards_resolve(tmp_path):
    """The home's Experiment C card opens the Experiment page at its stage (director 2026-11-26: it pointed at a page
    that does not exist); every card link of a built home resolves to a page and its #anchor (home.card_links)."""
    from studio import home

    site = json.loads(home.SITE.read_text(encoding="utf-8"))
    card = next(p for d in site["doors"] for p in d["pages"] if p["title"] == "Experiment C")
    assert card["href"] == "experiment/index.html#stage-expc"
    assert 'id="stage-expc"' in stages.html(DATA)
    (tmp_path / "experiment").mkdir()
    (tmp_path / "experiment/index.html").write_text("<script>var D=" + json.dumps({"html": stages.html(DATA)}) + "</script>", encoding="utf-8")
    assert home.status_of(card, [tmp_path]) == "ready"  # the file part decides; the anchor is checked on the built page
    links = '<a class="card" href="experiment/index.html#stage-expc">C</a><div class="card pending" aria-disabled="true">W</div>'
    (tmp_path / "index.html").write_text(links, encoding="utf-8")
    assert home.card_links(tmp_path) == []
    (tmp_path / "index.html").write_text(links + '<a class="card" href="experiment/index.html#stage-x">x</a>'
                                         '<a class="card" href="experiment-c/index.html">y</a>', encoding="utf-8")
    assert home.card_links(tmp_path) == ["home card experiment/index.html#stage-x: the page has no element #stage-x",
                                         "home card experiment-c/index.html: no such page in the tree"]


def test_the_now_line_names_no_outcome():
    """design W4: the dated line says what runs, never what a run decided."""
    v2 = DATA["stages"][1]
    assert stages.check(DATA) == []
    ok = dict(DATA, stages=[DATA["stages"][0], dict(v2, state="running", now={"date": "2026-11-27", "text": "The ladder is training."}),
                            DATA["stages"][2]])
    assert stages.check(ok) == []
    for text in ("The ladder chose 250M at 2x.", "The 500M rung is training.", "The pilot passed its gate.",
                 "Pilot coherence gate: FAIL, 0.41 of the 500.", "62% of the pilot samples are coherent."):
        bad = dict(DATA, stages=[DATA["stages"][0], dict(v2, now={"date": "2026-11-27", "text": text}), DATA["stages"][2]])
        assert any("never what a run decided" in m for m in stages.check(bad)), text


def test_the_block_follows_status_md():
    """director 2026-11-26 (design W6/W7: the block lagged the writeup lane's STATUS.md twice): stages.json records the
    sha256 of the STATUS.md it was written from, and check fails when main's differs; without a record it fails too."""
    rec = DATA["_status"]["sha256"]
    assert stages.check(DATA, status=rec) == []
    assert stages.check(DATA, status="0" * 64) == [
        f"STATUS changed: re-read and update (writeup/public/STATUS.md on main is sha256 {'0' * 12}, the block was written from {rec[:12]})"]
    assert stages.check(DATA, status=None) == []  # main's STATUS.md unreadable: check skips, verify_stages fails
    assert stages.check({k: v for k, v in DATA.items() if k != "_status"}, status=rec)[0].startswith("no _status.sha256")
    main = stages.status_sha256()
    if main:  # where main is readable, the committed block is current with it
        assert rec == main, "STATUS changed: re-read writeup/public/STATUS.md on main and update site/stages.json"


def test_the_guard_without_a_main_ref(tmp_path):
    """director 2026-11-26: the public repository is one fresh commit, and a reader's clone may have no `main` ref.
    Then the guard reads the STATUS.md in its own tree; with neither, it has nothing to compare (None)."""
    import hashlib
    import shutil
    import subprocess

    import pytest
    if not shutil.which("git"):
        pytest.skip("needs git")
    body = b"# Project status\n\n> **As of 26 November 2026:** a line.\n"
    (tmp_path / "writeup/public").mkdir(parents=True)
    (tmp_path / stages.STATUS_PATH).write_bytes(body)
    g = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=nobody"]
    subprocess.run(g + ["init", "-q", "-b", "export"], check=True)
    subprocess.run(g + ["add", stages.STATUS_PATH], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "one fresh commit"], check=True)
    assert subprocess.run(g + ["rev-parse", "--verify", "-q", "main"], capture_output=True).returncode != 0  # no main
    want = hashlib.sha256(body).hexdigest()
    assert stages.status_sha256(root=tmp_path) == want  # from the tree
    d = dict(DATA, _status={"sha256": want})
    assert stages.check(d, status=stages.status_sha256(root=tmp_path)) == []
    assert stages.check(dict(DATA, _status={"sha256": "1" * 64}), status=want)[0].startswith("STATUS changed")
    (tmp_path / stages.STATUS_PATH).unlink()
    shutil.rmtree(tmp_path / ".git")  # a copy without git and without the file
    stages.status_sha256.cache_clear()
    assert stages.status_sha256(root=tmp_path) is None



def _status_text(name: str) -> str:
    """writeup/public/<name> as the block was written from it: at the pinned commit where git has it, else the file in
    this tree (the public repository ships it), which for STATUS.md must then hash to the pin."""
    import hashlib
    import subprocess
    repo = ROOT.parent
    rel = f"writeup/public/{name}"
    r = subprocess.run(["git", "-C", str(repo), "show", f"{DATA['_status']['commit']}:{rel}"], capture_output=True)
    raw = r.stdout if r.returncode == 0 else (repo / rel).read_bytes()
    if name == "STATUS.md":
        assert hashlib.sha256(raw).hexdigest() == DATA["_status"]["sha256"], "STATUS.md is not the pinned one"
    return raw.decode("utf-8")


def test_v2_and_c_quote_the_status_box():
    """The owner's STORY paragraph (2026-12-02 16:12Z), which writeup's STATUS box carries byte for byte: v2's status
    line is its v2 sentences and Experiment C's opens with its verdict and marker, EN from STATUS.md, ES from
    STATUS.es.md, both at the pinned commit (or as shipped)."""
    en, es = _status_text("STATUS.md"), _status_text("STATUS.es.md")
    es_cat = json.loads((ROOT / "src/studio/i18n/es/c_stages.json").read_text(encoding="utf-8"))
    v2_en = DATA["stages"][1]["status"].rsplit(" [", 1)[0]
    v2_es = es_cat["c_stages.stages.v2.status"].rsplit(" [", 1)[0]
    assert v2_en.startswith("v2, a larger second attempt") and v2_en in en, v2_en
    assert v2_es.startswith("v2, un segundo intento") and v2_es in es, v2_es
    c_en = DATA["stages"][2]["status"]
    c_es = es_cat["c_stages.stages.expc.status"]
    for part in ('"proto-Classical features (c_drum_bass)"', "one Classical marker rose in its headline arm"):
        assert part in c_en and part in en, part
    for part in ('"proto-Classical features (c_drum_bass)" (rasgos protoclásicos: el bajo de tambor)',
                 "subió un marcador clásico en su brazo central"):
        assert part in c_es and part in es, part
