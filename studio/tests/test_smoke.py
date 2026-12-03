"""Smoke tests: every input path engraves, produces a note timeline, and pages build.
Run: uv run pytest -q   (audio tests need a SoundFont: bash scripts/fetch-soundfont.sh)"""

import json
import re
from pathlib import Path

import pytest

from studio import i18n, page
from studio.engrave import engrave
from studio.load import interleaved_to_blocks, is_interleaved_abc, load_path, load_text

FIX = Path(__file__).parent / "fixtures"
# absolute-path fixtures are assembled at run time, so no home or scratch path appears literally in this file
_HOME = "/" + "home"
_TMP = "/" + "tmp"


def test_interleaved_abc_is_detected_and_split():
    text = (FIX / "interleaved.abc").read_text()
    assert is_interleaved_abc(text)
    blocks = interleaved_to_blocks(text)
    assert blocks.count("V:1") == 1 and blocks.count("V:2") == 1
    assert "[V:" not in blocks


def test_interleaved_abc_engraves_two_staves():
    src = load_path(FIX / "interleaved.abc")
    assert src.origin == "abc-interleaved" and src.abc
    e = engrave(src)
    assert len(e.staves) == 2
    assert {n[4] for n in e.notes} == {1, 2}
    assert len(e.measures) == 8
    assert e.duration_ms > 10_000
    assert 'class="note"' in e.svg and e.incipit.startswith("<svg")


def test_repeats_are_expanded():
    import music21

    src = load_path(Path(music21.__file__).parent / "corpus" / "joplin" / "maple_leaf_rag.mxl")
    e = engrave(src)
    ids = [n[0] for n in e.notes]
    assert len(ids) > len(set(ids))  # repeated passages sound twice, same drawn note ids
    onsets = [n[1] for n in e.notes]
    assert onsets == sorted(onsets)


def test_single_voice_abc_and_kern():
    e = engrave(load_text("X:1\nM:2/4\nL:1/8\nK:G\nGABc d2B2|c2A2 G4|]\n"))
    assert len(e.notes) == 9
    k = engrave(load_text("**kern\n*M2/4\n4c\n4e\n=\n2g\n*-\n"))
    assert [n[3] for n in k.notes] == [60, 64, 67]


def test_generation_record_meta():
    m = page.meta_from_record({"sample_id": "s001", "checkpoint": "ckpt_10k", "arm": "main", "prompt_id": "p3",
                               "temperature": 0.9, "seed": 1})
    assert m["kind"] == "generated" and m["details"]["temperature"] == 0.9


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_page_builds(tmp_path):
    p = page.build_piece(load_path(FIX / "interleaved.abc"), {"title": "Fixture"}, pid="fixture", log=lambda *a: None)
    out = page.write_page([p], tmp_path / "x.html", mode="piece")           # light page + x_files/
    html = out.read_text()
    assert 'id="studio-index"' in html and '"src":"x_files/pieces/0.js"' in html
    assert (tmp_path / "x_files" / "pieces" / "0.js").exists() and (tmp_path / "x_files" / "audio" / "0-0.ogg").stat().st_size > 1000
    one = page.write_page([p], tmp_path / "one.html", mode="piece", single_file=True)
    assert 'id="audio-0-0"' in one.read_text() and not (tmp_path / "one_files").exists()


# ---- ABC reader workarounds (music21 10.5.2 ignores inline [K:] and does not carry accidentals in a bar)
@pytest.mark.parametrize("abc,want", [
    ("X:1\nM:4/4\nL:1/4\nK:G\nF =F F F | F4 |]\n", [66, 65, 65, 65, 66]),
    ("X:1\nM:4/4\nL:1/4\nK:C\n^c c c' C | c4 |]\n", [73, 73, 84, 60, 72]),
    ("X:1\nM:4/4\nL:1/4\nK:C\nB B B B | [K:F] B B B B |]\n", [71] * 4 + [70] * 4),
    ("X:1\nM:4/4\nL:1/4\nK:C\nC D E ^F- | F G F2 |]\n", [60, 62, 64, 66, 66, 67, 65]),
    ("X:1\nM:4/4\nL:1/4\nK:C\n[^ce] c [ce] z | c4 |]\n", [73, 76, 73, 73, 76, 72]),
    # a tie that resolves inside its bar must not carry its accidental into the next bar (real corpus case)
    ("X:1\nM:4/4\nL:1/4\nK:C\nD ^C- C D | C4 |]\n", [62, 61, 61, 62, 60]),
])
def test_abc_pitches(abc, want):
    e = engrave(load_text(abc))
    assert [n[3] for n in sorted(e.notes, key=lambda r: (r[1], r[3]))] == want


def test_interleaved_key_change_mid_piece():
    abc = ("X:1\nM:2/4\nL:1/4\nK:C\nV:1\nV:2 clef=bass\n"
           "[V:1] B ^F | [V:2] B,, B,, |\n[V:1] [K:F] B F | [V:2] [K:F] B,, B,, |\n[V:1] F =B | [V:2] B,, B,, |]\n")
    e = engrave(load_text(abc))
    top = [n[3] for n in e.notes if n[4] == 1]
    assert top == [71, 66, 70, 65, 65, 71]
    assert [n[3] for n in e.notes if n[4] == 2] == [47, 47, 46, 46, 46, 46]


def test_ties_sound_once():
    e = engrave(load_text("X:1\nM:4/4\nL:1/4\nK:C\nC D E c- | c- c G A |]\n"))
    assert len(e.notes) == 8                    # every drawn notehead lights up
    assert [(n[1], n[2], n[3]) for n in e.audio_notes][3] == (1500, 3000, 72)  # one sounding note


# ---- real-data shapes (docs/ARCHITECTURE.md)
def _write(p, rows):
    import json
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_gallery_from_corpus_records_and_samples(tmp_path):
    from studio.cli import main

    abc = (FIX / "interleaved.abc").read_text()
    corpus = tmp_path / "val.jsonl"
    _write(corpus, [
        {"id": "x:1", "source": "test", "composer": "Anon", "year": 1850, "year_source": "test",
         "license": "PD", "tags": [], "experiments": ["main1909"], "abc": abc},
        {"id": "t:1", "source": "text", "year": 1880, "kind": "music_prose", "text": "Of harmony.", "experiments": ["main1909"]},
    ])
    out = tmp_path / "g" / "index.html"
    assert main(["gallery", str(corpus), "--out", str(out)]) == 0
    assert (out.parent / "pieces" / "0.js").exists() and list((out.parent / "audio").glob("0-0.*"))
    assert out.stat().st_size < 2_000_000
    run = tmp_path / "run" / "samples"
    run.mkdir(parents=True)
    (run / "s0001.abc").write_text(abc)
    _write(run / "index.jsonl", [{"sample_id": "s0001", "checkpoint": "ckpt", "arm": "main", "prompt_id": "p1",
                                  "temperature": 0.9, "seed": 3}])
    out2 = tmp_path / "s" / "index.html"
    assert main(["gallery", str(run / "index.jsonl"), "--out", str(out2)]) == 0
    html = out2.read_text()
    assert '"kind":"generated"' in html and '"temperature":0.9' in html


# ---- site/story configuration and builders
CORPUS_SHAPED = ("X:1\nM:3/4\nL:1/8\nK:G\nV:1 clef=treble\nV:2 clef=treble\nV:3 clef=treble-8\nV:4 clef=bass\n"
                 "[V:1]G2|[V:2]D2|[V:3]B,2|[V:4]G,,2|\n"
                 "[V:1]G4 d2|[V:2]D2 E2 D2|[V:3]B,2 C B, A,2|[V:4]G,2 E,2 F,2|\n"
                 "[V:1]B3 A G2:|[V:2]D4 B,2:|[V:3]G,2 F,2 G,2:|[V:4]G,2 D,2 E,2:|\n")


def test_corpus_shaped_record():
    """The data lane's format: no space after [V:n], clef=treble-8, repeat signs inside voice segments."""
    e = engrave(load_text(CORPUS_SHAPED))
    assert len(e.staves) == 4
    first = {s: next(n[3] for n in e.notes if n[4] == s) for s in (1, 2, 3, 4)}
    assert first == {1: 67, 2: 62, 3: 59, 4: 43}  # G4, D4, B3 (written B, in treble-8 sounds B3), G2
    assert len(e.measures) > 3                    # the repeat is played


def test_title_from_id_and_site_check():
    assert page._title_from_id("DDMAL:kernData/Chorales_Bach_073") == "Chorales Bach 073"
    site = {"story": {"stops": [{"id": "a"}, {"id": "missing"}], "generated": ["s1", "nope"], "hero_pieces": ["a"]}}
    pieces = [type("P", (), {"id": x})() for x in ("a", "s1")]
    assert page.check_site(site, pieces) == ["story stop 'missing' is not in this build",
                                             "story.generated 'nope' is not in this build"]


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_story_gallery_and_compare(tmp_path):
    import json

    from studio.cli import main

    (tmp_path / "c.abc").write_text(CORPUS_SHAPED)
    (tmp_path / "s0001.abc").write_text((FIX / "interleaved.abc").read_text())
    _write(tmp_path / "recs.jsonl", [
        {"id": "corpus-a", "path": "c.abc", "composer": "Anon", "year": 1850, "kind": "corpus"},
        {"sample_id": "s0001", "checkpoint": "ckpt-1", "temperature": 0.8},
    ])
    site = {"story": {"stops": [{"id": "corpus-a", "era": "Test", "ingredient": "x", "tour": [0, 5]}],
                      "generated": ["s0001"], "threshold": {"title": "t"}}}
    (tmp_path / "site.json").write_text(json.dumps(site))
    out = tmp_path / "g" / "index.html"
    assert main(["gallery", str(tmp_path / "recs.jsonl"), "--site", str(tmp_path / "site.json"), "--out", str(out)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    assert idx["site"]["story"]["generated"] == ["s0001"]
    assert [p["id"] for p in idx["pieces"]] == ["corpus-a", "s0001"]
    assert idx["pieces"][1]["meta"]["kind"] == "generated" and idx["pieces"][0]["meta"]["title"] == "corpus-a"
    cmp_out = tmp_path / "cmp" / "index.html"
    assert main(["compare", str(tmp_path / "c.abc"), str(tmp_path / "s0001.abc"), "--meta-left", '{"kind":"corpus"}',
                 "--meta-right", '{"kind":"generated"}', "--out", str(cmp_out)]) == 0
    cidx = json.loads(cmp_out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    assert cidx["site"]["mode"] == "compare" and len(cidx["pieces"]) == 2
    assert (cmp_out.parent / "audio" / "1-0.ogg").exists()


def test_cut_and_common_time_symbols():
    cut = load_text("X:1\nM:C|\nL:1/4\nK:C\nC D E F | G4 |]\n")
    common = load_text("X:1\nM:C\nL:1/4\nK:C\nC D E F | G4 |]\n")
    assert '<time symbol="cut">' in cut.data and '<time symbol="common">' in common.data


def test_bar_numbers_from_abc():
    import re as _re
    full = load_text("X:1\nM:2/4\nL:1/4\nK:C\nC D | E F | G2 |]\n")
    pickup = load_text("X:1\nM:2/4\nL:1/4\nK:C\nC | D E | F G | C2 |]\n")
    assert _re.findall(r'<measure[^>]*number="(\d+)"', full.data)[:3] == ["1", "2", "3"]
    assert _re.findall(r'<measure[^>]*number="(\d+)"', pickup.data)[:2] == ["0", "1"]


# ---- model samples and training progress (model lane formats; fixtures in tests/fixtures/run-demo)
RUN = FIX / "run-demo"


def test_sample_meta_from_model_index():
    import json

    row = json.loads((RUN / "samples" / "index.jsonl").read_text().splitlines()[1])
    m = page.meta_from_record(row)
    assert m["kind"] == "generated" and m["prompt_bars"] == 2 and m["prompt_source_id"] == "demo:src-1"
    assert m["details"]["checkpoint"] == i18n.t("page.meta.checkpoint_step", name="best", step=400) and "checkpoint_sha256" not in m


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_samples_gallery_unfiltered_with_source(tmp_path):
    import json

    from studio.cli import main

    out = tmp_path / "s" / "index.html"
    assert main(["samples", str(RUN), "--corpus", str(FIX / "corpus-demo.jsonl"), "--out", str(out)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    ids = [p["id"] for p in idx["pieces"]]
    order = [json.loads(x)["sample_id"] for x in (RUN / "samples" / "index.jsonl").read_text().splitlines()]
    assert ids[: len(order)] == order                      # every sample, in the sampler's order
    assert ids[-1] == "demo:src-1"                         # the prompt's source piece is there to compare
    bad = idx["pieces"][3]
    assert bad["audio"] == [] and bad["render"]["error"]   # unreadable output kept as text, not dropped
    assert idx["site"]["default_sort"] == "index"


@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")), reason="no SoundFont")
def test_showcase_with_samples_fills_story_generated(tmp_path):
    import json

    from studio.cli import main

    (tmp_path / "c.abc").write_text(CORPUS_SHAPED)
    _write(tmp_path / "recs.jsonl", [{"id": "corpus-a", "path": "c.abc", "year": 1850}])
    (tmp_path / "site.json").write_text(json.dumps({"story": {"stops": [{"id": "corpus-a", "era": "x"}]}}))
    out = tmp_path / "g" / "index.html"
    assert main(["gallery", str(tmp_path / "recs.jsonl"), "--site", str(tmp_path / "site.json"), "--out", str(out),
                 "--samples", str(RUN), "--samples-n", "2", "--samples-seed", "1"]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    gen = idx["site"]["story"]["generated"]
    assert len(gen) == 2 and all(g in [p["id"] for p in idx["pieces"]] for g in gen)


def test_progress_page(tmp_path):
    import json

    from studio.cli import main
    from studio.progress import collect

    d = collect([RUN])
    r = d["runs"][0]
    assert r["preset"] == "30m" and r["step"] == 400 and r["max_steps"] == 400 and r["params"] == 33564160
    assert len(r["train"]) == 40 and len(r["val"]) == 8 and set(r["val"][0][2]) == {"abc", "music_prose", "general"}
    out = tmp_path / "p" / "index.html"
    assert main(["progress", str(RUN), "--out", str(out), "--refresh-s", "120"]) == 0
    html = out.read_text()
    idx = json.loads(html.split('id="studio-index">')[1].split("</script>")[0])
    assert idx["site"]["mode"] == "progress" and idx["pieces"] == [] and 'http-equiv="refresh" content="120"' in html


# ---- results page (eval lane report; fixture copied from eval/results/render_example, synthetic)
RES = FIX / "results-demo"


def test_no_fixture_holds_a_machine_path():
    # fixtures ship in the public release: no temp or home directories from the machine they were made on
    bad = [str(f.relative_to(FIX)) for f in FIX.rglob("*") if f.is_file()
           and any(m in f.read_bytes() for m in (b"/tmp/", b"/home/"))]
    assert bad == []


def test_results_collect_uses_the_reports_own_words():
    from studio.results import collect, example_records

    d = collect(RES)
    assert d["status_lines"][0].startswith("**NOT a pre-registered analysis.**")
    assert d["criteria"]["S1"] == "at least 3 of H1-H5 supported"
    assert d["hypothesis_names"]["H4"] == "blues"
    assert d["trend_window"] == [1600, 1909]
    assert len(d["hypotheses"]) == 12 and {r["comparison"] for r in d["hypotheses"]} == {"corpus", "best_baseline"}
    labels = {r["list"]: r["label"] for r in d["examples"]}
    assert "chosen by detector score (hindsight)" in labels["top_cooccurrence"]
    recs = example_records(d, RES)
    assert {r["sample_id"] for r in recs} == {"demo-A-t1.0-s0", "demo-B-demo-prompt-t1.0-s0", "demo-C-t1.2-s3"}
    assert sum(1 for e in d["examples"] if not e["found"]) == 13   # missing files are listed, not dropped


def test_results_page_builds(tmp_path):
    import json

    from studio.cli import main

    out = tmp_path / "r" / "index.html"
    assert main(["results", str(RES), "--no-audio", "--out", str(out)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    assert idx["site"]["mode"] == "results" and len(idx["site"]["results"]["examples"]) == 20


# ---- tolerant reading of model output (repair.py): never change a written note, say what was done
def _by_staff(e):
    out = {}
    for n in sorted(e.notes, key=lambda r: (r[1], r[3])):
        out.setdefault(n[4], []).append((n[1], n[3]))
    return out


def test_tolerant_header_defaults_and_late_voice_stays_in_its_bar():
    # no L:, no K:, voice 2 starts in the second line (bar)
    src = load_text("X:1\n[V:1]C2 D2|\n[V:1]E2 F2|[V:2]G,4|\n", ".abc", tolerant=True)
    assert any("L:1/8" in f for f in src.fixes) and any("K:C" in f for f in src.fixes)
    assert any("hidden rests" in f for f in src.fixes)
    st = _by_staff(engrave(src))
    assert [p for _, p in st[1]] == [60, 62, 64, 65]
    e_start = st[1][2][0]
    assert st[2] == [(e_start, 55)]                  # G, sounds with E (bar 2), not with C (bar 1)
    with pytest.raises(Exception):
        load_text("X:1\n[V:1]C2 D2|\n[V:1]E2 F2|[V:2]G,4|\n", ".abc")  # the strict reader still refuses


def test_tolerant_blanks_only_the_unreadable_bar():
    abc = "X:1\nL:1/8\nK:C\n[V:1]C2 D2|[V:2]E2 F2|\n[V:1][Gc e2|[V:2]A2 B2|\n[V:1]c4|[V:2]d4|\n"
    src = load_text(abc, ".abc", tolerant=True)
    (note,) = [f for f in src.fixes if f.startswith("Blanked")]
    assert "line 5, voice 1" in note and "never closed" in note and "`[Gc e2|`" in note
    st = _by_staff(engrave(src))
    assert [p for _, p in st[1]] == [60, 62, 72]       # the bad bar is empty; nothing invented (no G/c/e)
    assert [p for _, p in st[2]] == [64, 65, 69, 71, 74]
    assert st[1][2][0] == st[2][4][0]                  # the last bars still line up
    assert src.abc == abc                              # the page shows the text as written


def test_tolerant_hides_voices_that_never_sound_and_reports_tokens():
    src = load_text("X:1\nL:1/8\nK:C\n[V:1]C4|[V:2]z4|[V:3]E4|\n[V:1]D4|[V:2]z4|[V:3]F p E|\n", ".abc", tolerant=True)
    assert any("V:2" in f and "never sound" in f for f in src.fixes)
    assert any("'p' is not a note" in f for f in src.fixes)
    e = engrave(src)
    assert len(e.staves) == 2 and sorted(n[3] for n in e.notes) == [60, 62, 64]


def test_site_title_subtitle_and_preview_banner():
    import argparse

    from studio.cli import PREVIEW_BANNER, _site

    a = argparse.Namespace(site='{"title": "First samples <30M>", "subtitle": "Twelve, unselected"}', title=None,
                           subtitle=None, banner=None, preview=True)
    s = _site(a, title="default", heading_html="default <em>x</em>", lede="default")
    assert s["title"] == "First samples <30M>" and s["heading_html"] == "First samples &lt;30M&gt;"
    assert s["lede"] == "Twelve, unselected" and s["banner"] == PREVIEW_BANNER
    b = _site(argparse.Namespace(site=None, title=None, subtitle=None, banner=None, preview=False), title="d")
    assert b == {"title": "d"}


# ---------------------------------------------------------------- studio pools (pre-registered pools pages)
PROMPT = {"prompt_id": "B-main1909-x-00", "prompt_bars": 2, "category": "x", "source_id": "src:1",
          "abc": "X:1\nM:4/4\nL:1/8\nK:G\nV:1 clef=treble\n[V:1]G2 A2 B2 c2|\n[V:1]d4 B4|\n"}


def _pool(runs, name, arm, seed, n, prompt=None, order=None):
    import json

    sd = runs / name / "samples"
    sd.mkdir(parents=True)
    rows = []
    for i in (order or range(n)):
        sid = f"{arm}-ts{seed}-{'p' if prompt else 'u'}-s{100 + i}"
        body = "[V:1]e2 d2 c2 B2|\n[V:1]A8|\n[V:1]G2 B2 d2 g2|\n[V:1]g8|\n"
        text = (prompt["abc"] if prompt else "X:1\nM:4/4\nL:1/8\nK:G\nV:1 clef=treble\n") + body
        (sd / f"{sid}.abc").write_text(text)
        r = {"sample_id": sid, "arm": arm, "temperature": 1.0, "seed": 100 + i, "train_seed": seed,
             "checkpoint_name": "best", "checkpoint_step": 7}
        if prompt:
            r.update(prompt_id=prompt["prompt_id"], prompt_bars=prompt["prompt_bars"], prompt_category="x",
                     prompt_source_id="src:1")
        rows.append(r)
    (sd / "index.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return runs / name, rows


def test_pools_first_by_sample_id_and_prompt_check(tmp_path):
    from studio import pools

    run, rows = _pool(tmp_path, "gen-v9-e-A-s0", "A", 0, 0, order=[12, 3, 10, 1])
    assert [r["sample_id"] for r in pools.first_n(rows, 3)] == ["A-ts0-u-s101", "A-ts0-u-s103", "A-ts0-u-s110"]
    assert [r["sample_id"] for r in pools.first_n(rows, 2, "index")] == ["A-ts0-u-s112", "A-ts0-u-s103"]
    brun, brows = _pool(tmp_path, "gen-v9-e-B-s0", "B", 0, 1, prompt=PROMPT)
    assert pools.check_prompt(brows[0], brun, {PROMPT["prompt_id"]: PROMPT}) is None
    other = dict(PROMPT, abc=PROMPT["abc"].replace("d4 B4", "d4 G4"))
    assert "does not start" in pools.check_prompt(brows[0], brun, {PROMPT["prompt_id"]: other})


def test_pools_freeze_guard_matches_eval_manifest(tmp_path):
    """A pool is shown only when eval/frozen/<run>.json is committed and matches the files (eval's own hashes)."""
    import hashlib
    import json
    import subprocess

    from studio import pools

    run, rows = _pool(tmp_path / "runs", "gen-v9-e-A-s0", "A", 0, 3)
    fz = tmp_path / "frozen"
    fz.mkdir()
    ok, msg = pools.freeze_status(run, rows, fz)
    assert not ok and "no eval/frozen/gen-v9-e-A-s0.json" in msg
    sdir = run / "samples"
    man = {"samples": {r["sample_id"]: hashlib.sha256((json.dumps(r, sort_keys=True) + "\n" +
                                                      (sdir / f"{r['sample_id']}.abc").read_text()).encode()).hexdigest()
                       for r in rows},
           "index_sha256": hashlib.sha256((sdir / "index.jsonl").read_bytes()).hexdigest()}
    (fz / "gen-v9-e-A-s0.json").write_text(json.dumps(man))
    assert "not committed" in pools.freeze_status(run, rows, fz)[1]
    g = ["git", "-C", str(fz), "-c", "user.name=t", "-c", "user.email=nobody"]
    subprocess.run(g + ["init", "-q"], check=True)
    subprocess.run(g + ["add", "gen-v9-e-A-s0.json"], check=True)
    subprocess.run(g + ["commit", "-qm", "freeze"], check=True)
    ok, msg = pools.freeze_status(run, rows, fz)
    assert ok and msg.startswith("frozen: matches eval/frozen/gen-v9-e-A-s0.json"), msg
    (sdir / f"{rows[1]['sample_id']}.abc").write_text("X:1\nK:C\nC|\n")  # a frozen sample changed afterwards
    ok, msg = pools.freeze_status(run, rows, fz)
    assert not ok and rows[1]["sample_id"] in msg


# the cards render audio (the SoundFont through fluidsynth, then ffmpeg); without either they stay text and carry no
# incipit_bars (director 2026-12-03: the skip its siblings have)
@pytest.mark.skipif(not any((page.synth.ROOT / "soundfonts").glob("*.sf[23]")) or not __import__("shutil").which("ffmpeg"),
                    reason="no SoundFont or no ffmpeg")
def test_pools_page_tabs_labels_prompt_bars_and_pending_banner(tmp_path):
    import json

    from studio.cli import PENDING_BANNER, main

    runs = tmp_path / "runs"
    _pool(runs, "gen-v9-main1909-A-s0", "A", 0, 3)
    _pool(runs, "gen-v9-main1909-B-s0", "B", 0, 2, prompt=PROMPT)
    _pool(runs, "gen-v9-main1909-C-s0", "C", 0, 2)
    _pool(runs, "pools-v9-control-30m-s0-armA", "A_scores_only", 0, 2)
    (runs / "gen-v9-prompts").mkdir()
    (runs / "gen-v9-prompts" / "B_main1909.jsonl").write_text(json.dumps(PROMPT) + "\n")
    out = tmp_path / "p" / "index.html"
    args = ["pools", "main1909", "--runs", str(runs), "--version", "v9", "--seeds", "0", "1", "--first", "2",
            "--arm", "A", "--arm", "B", "--arm", "C", "--arm", "control", "--out", str(out), "--one-page"]
    with pytest.raises(SystemExit, match="not frozen"):
        main(args + ["--frozen-dir", str(tmp_path / "nofreeze")])
    assert main(args + ["--unfrozen-ok"]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    site, by = idx["site"], {p["id"]: p for p in idx["pieces"]}
    assert site["mode"] == "pools" and site["banner"] == PENDING_BANNER
    tabs = {t["key"]: t for t in site["pools"]["tabs"]}
    assert list(tabs) == ["A", "B", "C", "control"]
    assert tabs["A"]["seeds"][0]["ids"] == ["A-ts0-u-s100", "A-ts0-u-s101"]  # first 2 of 3, never chosen
    assert tabs["A"]["seeds"][1]["missing"] and not tabs["A"]["seeds"][0]["frozen"]
    assert tabs["C"]["label"] == "Unselected pool, before novelty selection"
    assert tabs["control"]["label"] == "Descriptive, scores-only model"
    b = by["B-ts0-p-s100"]
    assert b["meta"]["prompt_bars"] == 2 and "prompt_check" not in b["meta"]
    assert b["render"]["incipit_bars"] == "3-6"  # the card shows the model's continuation, not the prompt
    assert by["C-ts0-u-s100"]["meta"]["pool_label"] == "Unselected pool, before novelty selection"
    # once eval's report exists, the pending banner goes
    rep = tmp_path / "report.json"
    rep.write_text("{}")
    assert main(args + ["--unfrozen-ok", "--eval-report", str(rep)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    assert "banner" not in idx["site"]


def test_showcase_after_1909_first_ten_and_link(tmp_path):
    import json

    from studio.cli import PENDING_BANNER, main

    run, rows = _pool(tmp_path / "runs", "gen-v9-main1909-A-s0", "A", 0, 0, order=[5, 2, 9, 1])
    recs = tmp_path / "recs.jsonl"
    recs.write_text(json.dumps({"id": "c1", "abc": PROMPT["abc"], "year": 1867}) + "\n")
    site = tmp_path / "site.json"
    site.write_text(json.dumps({"story": {"threshold": {"title": "t", "link_label": "All arms"}}}))
    out = tmp_path / "s" / "index.html"
    assert main(["gallery", str(recs), "--site", str(site), "--samples", str(run), "--samples-first", "2",
                 "--after-link", "../pools/x/index.html#/arm/A", "--out", str(out)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    assert idx["site"]["story"]["generated"] == ["A-ts0-u-s101", "A-ts0-u-s102"]
    assert idx["site"]["story"]["threshold"]["link"] == {"href": "../pools/x/index.html#/arm/A", "label": "All arms"}
    assert idx["site"]["banner"] == PENDING_BANNER


def _index(out):
    import json

    return json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])


def _story_inputs(tmp_path):
    """A charter, a freeze dir with two model manifests and one baseline manifest."""
    import json

    intent = tmp_path / "INTENT.md"
    intent.write_text("# Intent: can a model invent?\n\n## The question\n\nJazz was *combined*.\n\nThe real question.\n\n"
                      "## The answer must be honest\n\n- **Failure is a valid result.** We report it.\n\n## The cutoff\n\n"
                      "**31 Dec 1909.**\n")
    fz = tmp_path / "frozen"
    fz.mkdir()
    # phase one's names (data build v1.x): the story counts phase one's manifests only (story.frozen's allowlist, 6f77dda)
    for name, n in (("gen-v1.9-main1909-A-s0", 2000), ("gen-v1.9-calib1890-C-s1", 10000), ("pools-v1.9-control-30m-s2-armA", 2000),
                    ("base-v1.9-main1909-ngram3-s101", 500)):
        (fz / f"{name}.json").write_text(json.dumps({"n": n, "run": name}))
    return intent, fz


def test_story_pending_without_reports(tmp_path):
    from studio.cli import PENDING_BANNER, main

    intent, fz = _story_inputs(tmp_path)
    out = tmp_path / "st" / "index.html"
    assert main(["story", "--report", f"main1909={tmp_path / 'none'}", "--prereg", str(FIX / "results-demo" / "prereg.json"),
                 "--intent", str(intent), "--frozen-dir", str(fz), "--training-facts", str(tmp_path / "nofacts.json"),
                 "--out", str(out)]) == 0
    site = _index(out)["site"]
    d = site["story_data"]
    assert site["mode"] == "story" and site["banner"] == PENDING_BANNER
    assert site["results_status"] == "pending" and "main1909: no evaluation report given" in site["results_pending"]
    exps = {e["key"]: e for e in d["experiments"]}
    assert exps["main1909"]["given"] and exps["main1909"]["report"] is None  # pending, not missing
    assert not exps["calib1890"]["given"] and exps["calib1890"]["report"] is None
    assert d["intent"]["question"] == ["Jazz was *combined*.", "The real question."]
    assert d["intent"]["honest"] == ["**Failure is a valid result.** We report it."]
    assert d["frozen"]["total"] == 14000 and d["frozen"]["n_pools"] == 3 and d["frozen"]["baseline_samples"] == 500
    assert {(p["experiment"], p["arm"], p["seed"]) for p in d["frozen"]["pools"]} == {
        ("main1909", "A", 0), ("calib1890", "C", 1), ("main1909", "control", 2)}
    assert [h["id"] for h in d["prereg"]["hypotheses"]] == ["H1", "H2", "H3", "H4", "H5", "H6"]


def test_story_from_reports_uses_their_words_and_examples(tmp_path):
    import json

    from studio.cli import main
    from story_fixture import make

    reps = make(tmp_path / "rep")
    raw = json.loads((reps["main1909"] / "report.json").read_text())
    raw["trend"]["tr_nk_tritone_freq"]["decades"][1]["sd"] = float("nan")  # eval writes NaN; the page must still parse
    (reps["main1909"] / "report.json").write_text(json.dumps(raw))
    intent, fz = _story_inputs(tmp_path)
    out = tmp_path / "st" / "index.html"
    assert main(["story", "--report", f"main1909={reps['main1909']}", "--report", f"calib1890={reps['calib1890']}",
                 "--prereg", str(tmp_path / "rep" / "prereg.json"), "--intent", str(intent), "--frozen-dir", str(fz),
                 "--jobs", "2", "--out", str(out)]) == 0
    html = out.read_text()
    assert "NaN" not in html.split('id="studio-index">')[1].split("</script>")[0]
    idx = _index(out)
    site, d = idx["site"], idx["site"]["story_data"]
    assert "banner" not in site  # both reports exist: no pending banner
    assert site["results_status"] == "pending" and any("not final" in w for w in site["results_pending"])  # their own words
    m = next(e for e in d["experiments"] if e["key"] == "main1909")
    r = m["report"]
    assert r["rule"].startswith("Model minus comparison") and "Holm p < 0.05" in r["rule"]
    assert r["summary"] and r["status_lines"][0].startswith("**NOT a pre-registered analysis")
    arms = {a["arm"]: a for a in r["arms"]}
    assert arms["B"]["hypotheses"][1]["supported"] is True and arms["A"]["hypotheses"][1]["supported"] is False
    assert arms["A"]["success"]["verdict_without_panel"] == raw["success"]["A"]["verdict_without_panel"]
    assert arms["A"]["hypotheses"][0]["name"] == "notated swing (long-short split beats)"
    # listening room: the report's lists in the report's order, unselected first, missing files flagged, nothing added
    room = m["rooms"]["A"]
    assert [L["label"] for L in room["lists"]] == ["unselected", "hindsight"]
    want = [x["sample_id"] for x in raw["examples"]["arms"]["A"]["first_by_id"]]
    assert [i["sample_id"] for i in room["lists"][0]["items"]] == want
    assert "main1909~gone-0001" in d["missing_examples"]
    ids = [p["id"] for p in idx["pieces"]]
    assert len(ids) == len(set(ids)) and all(i.split("~")[0] in ("main1909", "calib1890") for i in ids)
    assert ids[0] == "main1909~" + want[0]  # page order follows the report even with --jobs 2
    c = next(e for e in d["experiments"] if e["key"] == "calib1890")["report"]
    assert c["calibration_B"]["arms"]["A"]["all_targets_supported"] is False
    assert r["B_vs_B0"] and not c.get("B_vs_B0")


def test_pools_one_page_per_arm_with_relative_tab_links(tmp_path):
    from studio.cli import main
    runs = tmp_path / "runs"
    _pool(runs, "gen-v9-main1909-A-s0", "A", 0, 3)
    _pool(runs, "gen-v9-main1909-C-s0", "C", 0, 2)
    out = tmp_path / "p" / "index.html"
    assert main(["pools", "main1909", "--runs", str(runs), "--version", "v9", "--seeds", "0", "--first", "2",
                 "--arm", "A", "--arm", "C", "--out", str(out), "--unfrozen-ok"]) == 0
    pages = {"A": out, "C": tmp_path / "p" / "c" / "index.html"}
    for arm, f in pages.items():
        idx = json.loads(f.read_text().split('id="studio-index">')[1].split("</script>")[0])
        P_ = idx["site"]["pools"]
        assert P_["page_arm"] == arm and {p["id"][0] for p in idx["pieces"]} == {arm}
        hrefs = {t["key"]: t["href"] for t in P_["tabs"]}
        assert all(not h.startswith("/") for h in hrefs.values())
        assert (f.parent / hrefs["C" if arm == "A" else "A"]).resolve() == pages["C" if arm == "A" else "A"].resolve()


def test_pools_selected_c_tab_and_verdict_link(tmp_path):
    from studio.cli import VERDICT_BANNER, main

    runs, sel = tmp_path / "runs", tmp_path / "eval-runs"
    _pool(runs, "gen-v9-main1909-C-s0", "C", 0, 3)
    _pool(sel, "sel-v9-main1909-C-s0", "C", 0, 0, order=[2, 0])  # a selection keeps some of the pool, in its own order
    out = tmp_path / "p" / "index.html"
    assert main(["pools", "main1909", "--runs", str(runs), "--sel-runs", str(sel), "--version", "v9", "--one-page", "--seeds", "0",
                 "--arm", "C", "--arm", "Csel", "--unfrozen-ok", "--verdict-link", "../../story/index.html#/verdict",
                 "--out", str(out)]) == 0
    idx = _index(out)
    site, ids = idx["site"], [p["id"] for p in idx["pieces"]]
    tabs = {t["key"]: t for t in site["pools"]["tabs"]}
    assert tabs["Csel"]["label"] == "After knowledge-free novelty selection"
    assert tabs["Csel"]["seeds"][0]["ids"] == ["Csel~C-ts0-u-s100", "Csel~C-ts0-u-s102"]  # by sample_id, not sel order
    assert "C-ts0-u-s100" in ids and "Csel~C-ts0-u-s100" in ids and len(ids) == len(set(ids))
    assert site["banner"] == VERDICT_BANNER and site["banner_link"]["href"].endswith("#/verdict")
    with pytest.raises(SystemExit, match="--sel-runs"):
        main(["pools", "main1909", "--runs", str(runs), "--version", "v9", "--seeds", "0", "--arm", "Csel",
              "--unfrozen-ok", "--out", str(out)])


def test_many_staff_thumbnail_shows_first_six_and_says_so():
    import re

    heads = "".join(f"V:{i} clef=treble\n" for i in range(1, 9))
    body = "".join(" ".join(f"[V:{i}] {bar} |" for i in range(1, 9)) + "\n" for bar in ("c2 d2 e2 f2", "g8"))
    e = engrave(load_text("X:1\nM:4/4\nL:1/8\nK:C\n" + heads + body, ".abc"))
    assert len(e.staves) == 8 and e.incipit_staves == "6 of 8"
    n_inc, n_full = (len(re.findall(r'class="staff"', x)) for x in (e.incipit, e.svg))
    assert n_inc * 8 == n_full * 6  # the thumbnail draws 6 of the 8 staves in every bar; the score keeps all 8


# ------------------------------------------------------------------------------------------- listening panel (S6)
def _fake_excerpts(n_by_stratum):
    from studio import panel as PN
    ex, i = [], 0
    for s, n in n_by_stratum.items():
        for _ in range(n):
            ex.append({"key": f"{s}/{i}", "stratum": s})
            i += 1
    for e, c in zip(ex, PN.make_codes(len(ex), 1)):
        e["code"] = c
    return ex


def test_panel_design_is_balanced_seeded_and_never_repeats_within_a_rater():
    from studio import panel as PN
    ex = _fake_excerpts({"phase1 main1909 A": 10, "phase1 main1909 B": 10, "v2 main1909 E": 10, "anchor pre1910": 15,
                         "anchor 1912-1935": 15, "phase1 calib1890 C": 9})
    d = PN.design(ex, per_rater=20, min_ratings=6, min_raters=5, seed=7)
    assert d["n_raters"] == PN.raters_needed(len(ex), 20, 6, 5) == 21
    counts = {}
    for r in d["raters"]:
        assert len(r["codes"]) == len(set(r["codes"])) == 20
        for c in r["codes"]:
            counts[c] = counts.get(c, 0) + 1
    assert set(counts) == {e["code"] for e in ex}
    assert min(counts.values()) >= 6 and max(counts.values()) - min(counts.values()) <= 1
    # every rater hears about the same mix: each stratum within one or two of its share
    for s, mm in d["stratum_mix_per_rater"].items():
        assert mm["max"] - mm["min"] <= 2, (s, mm)
    assert PN.design(ex, 20, 6, 5, 7)["raters"] == d["raters"]  # same seed, same assignment
    assert PN.design(ex, 20, 6, 5, 8)["raters"] != d["raters"]


def test_panel_guard_refuses_pilot_and_intermediate_generations():
    from studio import panel as PN
    with pytest.raises(PN.GuardError, match="pilot"):
        PN.guard_run(Path("/x/runs/gen-v2-main1909-pilot-A-s9"), "A", None)
    with pytest.raises(PN.GuardError, match="pilot"):
        PN.guard_run(Path("/x/pilot/gen-v2-main1909-A-s0"), "A", None)
    with pytest.raises(PN.GuardError, match="final-generation"):
        PN.guard_run(Path("/x/runs/gen-v2-main1909-E-s20-g4"), "E", None)
    with pytest.raises(PN.GuardError, match="intermediate"):
        PN.guard_run(Path("/x/runs/gen-v2-main1909-E0-s20-g2"), "E0", 4)
    PN.guard_run(Path("/x/runs/gen-v2-main1909-E-s20-g4"), "E", 4)
    PN.guard_run(Path("/x/runs/gen-v1.4.2-main1909-A-s0"), "A", None)


def test_panel_anchors_are_drawn_by_hash_not_content(tmp_path):
    from studio import panel as PN
    f = tmp_path / "refs.jsonl"
    f.write_text("\n".join(json.dumps({"id": f"w{i}", "year": 1905 + i, "abc": "X:1\nK:C\nC|"}) for i in range(30)))
    a = PN.anchor_excerpts(f, "1912-1935", 1912, 1935, 5, seed=3)
    assert len(a) == 5 and all(1912 <= x["year"] <= 1935 for x in a)
    assert [x["id"] for x in a] == [x["id"] for x in PN.anchor_excerpts(f, "1912-1935", 1912, 1935, 5, seed=3)]
    assert [x["id"] for x in a] != [x["id"] for x in PN.anchor_excerpts(f, "1912-1935", 1912, 1935, 5, seed=4)]


def test_panel_anchors_are_drawn_only_among_pieces_long_enough(tmp_path):
    from studio import panel as PN
    bar = "C D E F|"
    def abc(bars):
        return "X:1\nM:4/4\nL:1/4\nQ:1/4=200\nK:C\n" + bar * bars + "\n"
    f = tmp_path / "refs.jsonl"
    # 4 bars = 16 quarters = 9.6 s at quarter = 100 (the Q: mark is ignored); 20 bars = 48 s
    f.write_text("\n".join(json.dumps({"id": f"w{i}", "year": 1920, "abc": abc(4 if i % 2 else 20)}) for i in range(12)))
    p = dict(PN.DEFAULTS)
    assert abs(PN.score_seconds(abc(4), False, p) - 9.6) < 0.2
    a = PN.anchor_excerpts(f, "1912-1935", 1912, 1935, 3, 3, None, 30.0, p)
    assert len(a) == 3 and all(x["score_length_s"] >= 30 for x in a)
    plain = PN.anchor_excerpts(f, "1912-1935", 1912, 1935, 12, 3)
    longs = [x["id"] for x in plain if int(x["id"][1:]) % 2 == 0]
    assert [x["id"] for x in a] == longs[:3]  # same seeded order, short pieces skipped
    assert "length rule, not a content rule" in PN.ANCHOR_RULE


def test_panel_excerpt_is_straight_timed_and_starts_after_the_prompt():
    from studio import panel as PN
    p = dict(PN.DEFAULTS, seconds=3.0, tempo_qpm=60.0)
    # score at 120 qpm: bars of 2000 ms; the prompt is the first bar
    notes = [["a", 0, 500, 60, 1], ["b", 2000, 2500, 62, 1], ["c", 2500, 3000, 64, 1], ["d", 4000, 4500, 65, 1]]
    meas = [["m1", "1", 0], ["m2", "2", 2000], ["m3", "3", 4000]]
    out, length, cut, start = PN.excerpt_notes(notes, meas, 120.0, 1, p)
    assert start == 2000 and out[0] == (0, 1000, 62, 1) and out[1] == (1000, 2000, 64, 1)  # half speed, from bar 2
    assert cut and length == 3000 and len(out) == 2  # bar 3 starts at 4000 ms, past the 3 s window
    x = PN.render_wave(out, length, p, __import__("studio.synth", fromlist=["x"]).find_soundfont("GeneralUser"))
    assert x.ndim == 1 and len(x) >= 3 * 44100 and float(abs(x).max()) > 0  # mono, sounds


def test_panel_strip_tempo_and_forbidden_words():
    from studio import panel as PN
    assert "Q:" not in PN.strip_tempo("X:1\nQ:1/4=180\nK:C\nC [Q:1/4=60] D|")
    page_ = PN.rater_page("R03", ["AAAAA", "CCCCC"], "b1", False)
    assert PN.forbidden_hits(page_) == []
    assert "AAAAA" in page_ and "R03" in page_ and "http:" not in page_ and "https:" not in page_
    assert PN.forbidden_hits("an early jazz rag from 1911, generated by a model") != []


def test_panel_ngram_stratum_pools_seeds_and_orders_by_id_then_run(tmp_path):
    from studio import panel as PN
    for s in (0, 1, 2):
        d = tmp_path / f"base-v9-main1909-ngram4-s{s}" / "samples"
        d.mkdir(parents=True)
        (d / "index.jsonl").write_text("\n".join(json.dumps({"sample_id": f"ngram4_{i:05d}"}) for i in range(5)))
    (tmp_path / "base-v9-main1909-ngram4p-s0").mkdir()  # the prompted variant is not this stratum
    ex = PN.ngram_excerpts("phase1", "main1909", tmp_path, 4, 10, None, check_freeze=False)
    assert len(ex) == 10 and {e["stratum"] for e in ex} == {"phase1 main1909 ngram4"}
    assert [(e["sample_id"], Path(e["run"]).name[-2:]) for e in ex[:4]] == [
        ("ngram4_00000", "s0"), ("ngram4_00000", "s1"), ("ngram4_00000", "s2"), ("ngram4_00001", "s0")]
    assert len({e["key"] for e in ex}) == 10


def test_panel_build_end_to_end(tmp_path):
    from studio import cli
    from studio import panel as PN
    out = tmp_path / "panel"
    rc = cli.main(["panel", "--placeholders", "v2:main1909", "--anchors-pre", str(FIX / "corpus-demo.jsonl"),
                   "--anchors-n", "3", "--per-rater", "12", "--min-ratings", "3", "--min-raters", "2",
                   "--seconds", "4", "--jobs", "2", "--soundfont", "GeneralUser", "--anchor-min-s", "0",
                   "--out", str(out)])
    assert rc == 0
    key = json.loads((out / "key.json").read_text())
    assert all("played_s" in e for e in key["excerpts"] if "error" not in e) and "anchor_rule" in key
    assert key["test_build"] is True and key["soundfont"]["sha256"] and key["renderer"].startswith("fluidsynth ")
    n = len(key["excerpts"]) - len(key["excluded"])
    assert key["design"]["ratings_per_excerpt"]["min"] >= 3
    raters = sorted(p.name for p in (out / "raters").iterdir() if p.is_dir())
    assert raters == [f"R{i + 1:02d}" for i in range(key["design"]["n_raters"])]
    for r in raters:
        d = out / "raters" / r
        html_ = (d / "index.html").read_text()
        assert PN.forbidden_hits(html_) == [] and "Test build" in html_
        files = sorted(x.name for x in (d / "audio").iterdir())
        assert len(files) == 12 and all(re.fullmatch(r"[A-Z0-9]{5}\.mp3", f) for f in files)
        assert not (d / "key.json").exists()
        assert b"placeholder" not in b"".join((d / "audio" / f).read_bytes()[:4096] for f in files)
    assert (out / "raters" / "R01.zip").exists()
    # a returned answers file merges with the key
    codes = key["design"]["raters"][0]["codes"]
    ans = {"rater": "R01", "build": key["build"], "about": "?", "complete": True,
           "items": [{"code": c, "order": i + 1, "year": 1800 + i, "text": "t"} for i, c in enumerate(codes)]}
    (tmp_path / "answers-R01.json").write_text(json.dumps(ans))
    rc = cli.main(["panel-collect", str(tmp_path / "answers-R01.json"), "--key", str(out / "key.json"),
                   "--out", str(tmp_path / "r.csv")])
    assert rc == 0 and (tmp_path / "r.csv").read_text().count("\n") == 13
    assert n >= 12


def test_v2_story_sets_phase_one_beside_v2_with_lineages_and_ablation(tmp_path):
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).parent))
    import v2_fixture
    from studio import cli
    fx = v2_fixture.make(tmp_path / "fx")
    out = tmp_path / "v2" / "index.html"
    rc = cli.main(["story", "--report", f"main1909={fx['main1909']}", "--report", f"calib1890={fx['calib1890']}",
                   "--phase1-report", f"main1909={fx['phase1']['main1909']}",
                   "--phase1-report", f"calib1890={fx['phase1']['calib1890']}",
                   "--prereg", str(tmp_path / "fx" / "phase1" / "prereg.json"), "--frozen-dir", str(tmp_path / "none"),
                   "--no-audio", "--out", str(out)])
    assert rc == 0
    blob = out.read_text()
    assert '"story_data":' in blob
    for needle in ('"phase1":', '"arm_E":', '"ablation":', '"replication":', '"changes":', '"lineages":', '"s6_auto":',
                   '"validation_gate":', '"style_labels":', '"threshold":', '"sets":', '"judges_passed":',
                   '"phase_one_summary":', '"report_facts":', '"sensitivities":', '"w_plus":', '"unit_of_test":',
                   '"median_above_threshold":', '"ragtime_reported":', '"data_builds":',
                   '"median_ci_lo":', '"interval_note":', '"base:ngram4"'):
        assert needle in blob, needle
    p1 = json.loads((fx["phase1"]["main1909"] / "report.json").read_text())
    want = p1["success"]["A"]["verdict_without_panel"]
    assert want in blob  # phase one's verdict, copied
    assert "E0" in blob and re.search(r'"final_generation":\s*4', blob)


def test_v2_story_falls_back_to_the_reports_phase_one_verdicts(tmp_path):
    """Without --phase1-report the page is still v2 and the phase-one column comes from the report's phase_one."""
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).parent))
    import v2_fixture
    from studio import cli
    fx = v2_fixture.make(tmp_path / "fx")
    out = tmp_path / "v2" / "index.html"
    assert cli.main(["story", "--report", f"main1909={fx['main1909']}", "--prereg",
                     str(tmp_path / "fx" / "phase1" / "prereg.json"), "--frozen-dir", str(tmp_path / "none"),
                     "--no-audio", "--out", str(out)]) == 0
    blob = out.read_text()
    assert "not run (owner decision, 2026-11-23)" in blob and re.search(r'"phase":\s*"v2"', blob)
    assert re.search(r'"phase1":\s*null', blob) or '"phase1":' not in blob


# ------------------------------------------------------------------- "unseen" runs are refused everywhere (v2 protocol)
def _unseen_run(tmp_path, name="gen-v9-main1909-A-s0"):
    import shutil
    run = tmp_path / "runs" / name
    shutil.copytree(FIX / "run-demo", run)
    idx = run / "samples" / "index.jsonl"
    rows = [json.loads(x) for x in idx.read_text().splitlines() if x.strip()]
    rows[-1]["unseen"] = True  # one marked row is enough to refuse the whole run
    idx.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return run, rows


def _refused(argv):
    from studio import cli
    from studio.pools import UnseenRunError
    with pytest.raises(UnseenRunError, match="unseen"):
        cli.main(argv)


def test_unseen_runs_are_refused_by_render_compare_samples_and_galleries(tmp_path):
    run, rows = _unseen_run(tmp_path)
    one = str(run / "samples" / f"{rows[0]['sample_id']}.abc")  # even an unmarked sample of a marked run
    out = str(tmp_path / "o.html")
    _refused(["render", one, "--out", out])
    _refused(["compare", one, str(FIX / "interleaved.abc"), "--out", out])
    _refused(["samples", str(run), "--out", out])
    corpus = tmp_path / "c.jsonl"
    corpus.write_text((FIX / "corpus-demo.jsonl").read_text())
    _refused(["gallery", str(corpus), "--samples", str(run), "--out", out])
    marked = tmp_path / "m.jsonl"
    marked.write_text(json.dumps({"id": "x", "abc": "X:1\nK:C\nC|", "unseen": True}) + "\n")
    _refused(["gallery", str(marked), "--out", out])


def test_unseen_runs_are_refused_by_pools_story_and_panel(tmp_path):
    import sys as _sys
    run, rows = _unseen_run(tmp_path)
    out = str(tmp_path / "o.html")
    _refused(["pools", "main1909", "--runs", str(run.parent), "--version", "v9", "--seeds", "0", "--arm", "A",
              "--unfrozen-ok", "--out", out])
    _sys.path.insert(0, str(Path(__file__).parent))
    import story_fixture
    reps = story_fixture.make(tmp_path / "fx")
    rj = reps["main1909"] / "report.json"
    r = json.loads(rj.read_text())
    for lists in r["examples"]["arms"].values():
        for k in lists:
            for row in lists[k]:
                row["run"] = str(run)
                row["path"] = str(run / "samples" / Path(row["path"]).name)
    rj.write_text(json.dumps(r))
    _refused(["story", "--report", f"main1909={reps['main1909']}", "--prereg", str(tmp_path / "fx" / "prereg.json"),
              "--frozen-dir", str(tmp_path / "none"), "--no-audio", "--out", out])
    from studio import panel as PN
    from studio.pools import UnseenRunError
    with pytest.raises(UnseenRunError):
        PN.model_excerpts("phase1", "main1909", reps["main1909"], None, None, check_freeze=False)
    with pytest.raises(UnseenRunError):
        PN.render_excerpt({"kind": "model", "path": str(run / "samples" / f"{rows[0]['sample_id']}.abc")},
                          tmp_path / "x.mp3", PN.DEFAULTS, Path("unused.sf2"))


def test_unseen_runs_are_refused_by_judge_renders_atlas_results_and_the_site(tmp_path):
    """v2 prereg section 0.6: the sampler's marker ("unseen": true in a run's index rows, mt-sample --unseen) stops
    every other studio entry point too, before anything is read, rendered or written: the judge-2 renders (a run row,
    a marked list row, a marked corpus record), the atlas (a marked corpus row), results / progress (an example sample
    of a marked run) and the public site's phase-one samples. The error names the rule."""
    from studio import atlas as A
    from studio import results as R
    from studio import site as S
    from studio.pools import UnseenRunError
    run, rows = _unseen_run(tmp_path)  # gen-v9-main1909-A-s0: the name the site's phase-one rule accepts
    out = str(tmp_path / "ex")
    sid = rows[0]["sample_id"]  # an unmarked row of a marked run

    def excerpts(*lines):
        lst = tmp_path / "list.jsonl"
        lst.write_text("".join(json.dumps(x) + "\n" for x in lines))
        _refused(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--unfrozen-ok", "--jobs", "1",
                  "--inline-real", "--linear", "--out", out])
    excerpts({"run": str(run), "sample_id": sid, "arm": "A", "experiment": "main1909"})
    excerpts({"key": "main1909/abc:1", "abc": "X:1\nK:C\nC|", "unseen": True})
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text(json.dumps({"id": "c:1", "abc": "X:1\nK:C\nC|", "year": 1900, "unseen": True}) + "\n")
    excerpts({"corpus": str(corpus), "id": "c:1"})
    assert not (tmp_path / "ex" / "audio").exists()  # refused before any render
    train = tmp_path / "train.jsonl"
    train.write_text(json.dumps({"id": "a:1", "abc": "X:1\nK:C\nC|", "year": 1900, "experiments": ["main1909"]}) + "\n"
                     + json.dumps({"id": "a:2", "abc": "X:1\nK:C\nD|", "year": 1901, "unseen": True}) + "\n")
    with pytest.raises(UnseenRunError, match=r"marked unseen .*section 0\.6"):
        A.read_corpus(train, None)
    data = {"examples": [{"sample_id": sid, "path": str(run / "samples" / f"{sid}.abc"), "arm": "A"}]}
    with pytest.raises(UnseenRunError, match="unseen"):
        R.example_records(data, tmp_path)  # cmd_results and cmd_progress both take their samples from here
    with pytest.raises(UnseenRunError, match="unseen"):
        S.phase_one_records(run / "samples")


def test_a_score_carrying_the_unseen_mark_is_refused_wherever_it_sits(tmp_path):
    """The sampler's in-file mark (mt-sample --unseen: first line "%unseen v2-prereg-0.6 <run id>") refuses a sample
    copied out of its run dir (no index beside it), or concatenated into another file, at every entry point that reads
    score text: render, compare, gallery (a path or inline abc), judge-2 renders (inline row, corpus record, model
    path), the atlas, pages built from records (results / progress / story / the site), and the loaders themselves."""
    from studio import atlas as A
    from studio import load as L
    from studio import page as PG
    from studio import panel as PN
    from studio.pools import UNSEEN_MARK, UnseenRunError
    body = (FIX / "run-demo" / "samples" / "demo-A-t1.0-s0.abc").read_text()
    marked = f"{UNSEEN_MARK} v2pilot-pool-v2-main1909-100m-1x-s9\n" + body
    loose = tmp_path / "copied" / "x.abc"  # moved out of its run: no index.jsonl beside it
    loose.parent.mkdir()
    loose.write_text(marked)
    glued = tmp_path / "glued.abc"  # a copy concatenated after another tune: the mark is not on line 1
    glued.write_text((FIX / "interleaved.abc").read_text() + "\n\n" + marked)
    out = str(tmp_path / "o.html")
    for f in (loose, glued):
        _refused(["render", str(f), "--out", out])
    _refused(["compare", str(FIX / "interleaved.abc"), str(loose), "--out", out])
    recs = tmp_path / "recs.jsonl"
    recs.write_text(json.dumps({"id": "p", "path": str(loose)}) + "\n")
    _refused(["gallery", str(recs), "--out", out])
    recs.write_text(json.dumps({"id": "i", "abc": marked}) + "\n")
    _refused(["gallery", str(recs), "--out", out])

    def excerpts(*lines):
        lst = tmp_path / "list.jsonl"
        lst.write_text("".join(json.dumps(x) + "\n" for x in lines))
        _refused(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--unfrozen-ok", "--jobs", "1",
                  "--inline-real", "--linear", "--out", str(tmp_path / "ex")])
    excerpts({"key": "main1909/abc:1", "abc": marked})
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_text(json.dumps({"id": "c:1", "abc": marked, "year": 1900}) + "\n")
    excerpts({"corpus": str(corpus), "id": "c:1"})
    assert not (tmp_path / "ex" / "audio").exists()
    with pytest.raises(UnseenRunError, match="unseen mark"):
        PN.render_excerpt({"kind": "model", "path": str(loose)}, tmp_path / "x.mp3", PN.DEFAULTS, Path("unused.sf2"))
    train = tmp_path / "train.jsonl"
    train.write_text(json.dumps({"id": "a:1", "abc": marked, "year": 1900, "experiments": ["main1909"]}) + "\n")
    with pytest.raises(UnseenRunError, match="unseen mark"):
        A.read_corpus(train, None)
    with pytest.raises(UnseenRunError, match="unseen mark"):
        PG.source_from_record({"id": "p", "path": str(loose)}, tmp_path)  # what results / story / site pages build
    with pytest.raises(UnseenRunError, match=r"unseen mark .*section 0\.6"):
        L.load_text(marked)
    xml = tmp_path / "m.musicxml"
    xml.write_text(f"<!-- {UNSEEN_MARK} r -->\n<score-partwise/>")
    with pytest.raises(UnseenRunError):
        L.load_path(xml)
    L.load_text(body)  # the same tune without the mark still loads


def test_excerpts_for_the_audio_judge_write_mp3_and_16k_wav(tmp_path):
    import wave as _wave
    from studio import cli
    from studio import panel as PN
    run = FIX / "run-demo"
    rows = [{"run": str(run), "sample_id": "demo-A-t1.0-s0", "arm": "A", "experiment": "main1909"},
            {"run": str(run), "sample_id": "demo-B-demo-prompt-t1.0-s0", "arm": "B", "experiment": "main1909"},
            {"corpus": str(FIX / "corpus-demo.jsonl"), "id": "demo:src-1", "group": "heldout"}]
    lst = tmp_path / "list.jsonl"
    lst.write_text("\n".join(json.dumps(r) for r in rows))
    out = tmp_path / "ex"
    # a run eval has not frozen is refused unless the fixtures-only flag says so
    with pytest.raises(PN.GuardError):
        cli.main(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--out", str(out),
                  "--frozen-dir", str(tmp_path / "none")])
    rc = cli.main(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--unfrozen-ok", "--jobs", "1",
                   "--seconds", "5", "--out", str(out)])
    assert rc == 0
    key = json.loads((out / "key.json").read_text())
    assert key["wav"]["rate_hz"] == 16000 and key["freeze_checked"] is False
    rows_ = [json.loads(x) for x in (out / "renders.jsonl").read_text().splitlines()]
    assert rows_ and all(set(r) == {"key", "wav", "sha256", "synth", "soundfont_sha256", "velocity"} for r in rows_)
    assert all(r["synth"].startswith("fluidsynth ") and r["velocity"] == 80 for r in rows_)
    assert key["spec_deviations"]  # GeneralUser and 5 s: recorded as deviations (allowed only with --unfrozen-ok)
    rc_ = key["render_code"]  # eval's runner checks the render code commit next to the soundfont sha
    assert re.fullmatch(r"[0-9a-f]{40}", rc_["commit"]) and isinstance(rc_["clean"], bool)
    assert re.fullmatch(r"[0-9a-f]{64}", key["soundfont"]["sha256"])
    by = {e["key"].split("/")[-1]: e for e in key["excerpts"]}
    b = by["demo-B-demo-prompt-t1.0-s0"]
    if "error" not in b:  # a prompted sample starts after its prompt
        assert b["score_start_ms"] > 0
    for e in key["excerpts"]:
        if "error" in e:
            continue
        assert "played_s" in e and (out / e["mp3"]).exists()
        with _wave.open(str(out / e["wav"])) as w:
            assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2
            assert abs(w.getnframes() / 16000 - e["duration_s"]) < 0.1


# ------------------------------------------------------------------- the atlas (The world of 1909)
def _atlas_train(tmp_path, n=40):
    """A synthetic build: n seeded random tunes (single voice), tagged, dated; a train.jsonl named as the build's."""
    import random as _r
    rnd = _r.Random(5)
    d = tmp_path / "build"
    d.mkdir()
    notes = "CDEFGABcdefg"
    rows = []
    for i in range(n):
        body = "|".join(" ".join(rnd.choice(notes) for _ in range(4)) for _ in range(8))
        tags = ["march"] if i % 5 == 0 else ["spiritual"] if i % 7 == 0 else []
        src = "ccarh/essen-folksong-collection" if i % 2 else "music21-corpus/oneills1850"
        ident = f"x:europa/deutschl/t{i:03d}" if i % 2 else f"o:tune{i:03d}"
        rows.append({"id": ident, "source": src, "composer": None, "year": 1700 + 5 * i, "year_source": "fixture",
                     "tags": tags, "experiments": ["main1909"], "notes": 32,
                     "license_class": "open" if i % 3 == 0 else "research_only" if i % 3 == 1 else "nc",
                     "license": ("CC BY-SA 2.0+ (Test Holder 2007 edition)" if i % 6 == 0 else "CC BY 4.0") if i % 3 == 0 else "CCARH MuseData licence",
                     "abc": f"X:1\nT:Tune {i} &amp; co\nM:4/4\nL:1/4\nK:C\n{body}|]\n"})
    (d / "train.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    return d / "train.jsonl"


def test_atlas_refuses_eval_outputs_and_detector_paths(tmp_path):
    from studio import atlas as A
    for bad in ("/x/eval/out/build_main1909.parquet", "/x/eval/results/report.json", "/x/jazz_detector/out.json",
                "/x/classifier/scores.jsonl"):
        with pytest.raises(SystemExit):
            A.check_inputs(Path(bad))
    A.check_inputs(Path("/x/data/build/v1.4.2/train.jsonl"))  # the build's own files are fine


def test_atlas_regions_and_picks_follow_fixed_rules():
    from studio import atlas as A
    assert A.region({"source": "ccarh/essen-folksong-collection", "id": "c:europa/deutschl/x"}) == "German lands"
    assert A.region({"source": "ccarh/essen-folksong-collection", "id": "c:europa/polska/x"}) == "Poland"
    assert A.region({"source": "music21-corpus/oneills1850", "id": "o:1"}) == "Ireland"
    assert A.region({"source": "unknown/source", "id": "u:1"}) == "Mixed"
    rows = [{"id": f"p{i}", "tags": ["march"] if i % 2 else ["rag"]} for i in range(30)]
    picks = A.ingredient_picks(rows, list(range(30)), seed=7, k=3)
    m = next(x for x in picks if x["key"] == "marches")
    want = sorted((A.pick_order(7, "march", f"p{i}"), i) for i in range(1, 30, 2))[:3]
    assert m["picks"] == [i for _, i in want] and m["n"] == 15 and m["counts"] == {"march": 15}
    assert picks == A.ingredient_picks(rows, list(range(30)), seed=7, k=3)  # deterministic


@pytest.mark.skipif(not (__import__("studio.atlas").atlas.DEFAULT_EVAL_SRC / "mtselect").exists(),
                    reason="eval's source tree is not on this machine")
def test_atlas_builds_a_page_from_knowledge_free_descriptors(tmp_path):
    import sys as _sys
    from studio import atlas as A
    train = _atlas_train(tmp_path)
    prov = A.load_descriptor_code(A.DEFAULT_EVAL_SRC)
    assert not [m for m in _sys.modules if m.startswith("mteval.") and m.split(".")[-1] in A.FORBIDDEN_MODULES]
    assert prov["files_sha256"]["mtselect/select.py"] and prov["commit"]
    out = tmp_path / "atlas"
    data = A.build_data(train, None, A.DEFAULT_EVAL_SRC, out, 2, log=lambda *_: None)
    P_ = data["points"]
    assert P_["n"] == 40 and len(P_["x"]) == 40 and 0 <= min(P_["x"]) and max(P_["x"]) <= 1
    assert P_["title"][0] == "Tune 0 & co"  # entities decoded
    assert "German lands" in P_["regions"] and "Ireland" in P_["regions"]
    assert data["meta"]["descriptors"]["distance"].startswith("L1") and data["meta"]["umap"]["random_state"] == A.SEED
    again = A.build_data(train, None, A.DEFAULT_EVAL_SRC, out, 2, log=lambda *_: None)  # cached layout, same map
    assert again["points"]["x"] == P_["x"]
    page_ = A.write_page(out, data, None, {})
    html = page_.read_text()
    assert '<script src="atlas-index.js">' in html and 'src="atlas-data.js"' not in html  # the page loads the small index
    assert "/*JS*/" not in html and "/*CSS*/" not in html
    blob = (out / "atlas-data.js").read_text()  # the whole data, for the hero and design tools
    assert "runs/" not in blob and "eval/out" not in blob and '"ingredients"' in blob and '"play"' in blob
    assert (out / "abc" / "0.js").read_text().startswith("__atlasAbc(0,")
    core = A.read_index(out)
    assert set(core) == set(A.INDEX_COLUMNS) and "id" not in core and core["title"] == P_["title"]
    assert core["play"] == [0] * 40  # no score was engraved here, so nothing is marked playable
    d0 = (out / "detail" / "0.js").read_text()
    assert d0.startswith("__atlasDetail(0,")
    import base64 as _b, gzip as _g
    det = json.loads(_g.decompress(_b.b64decode(d0.split('"')[1])))
    assert set(det) == set(A.DETAIL_COLUMNS) and det["id"] == P_["id"]
    assert set(core["lic_whys"]) <= {i18n.t(f"atlas.why.{c}") for c in ("open", "research_only", "nc", "unconfirmed", "restricted_text")}
    assert [A.WHY_TEXT[c] for c in core["lic_why_codes"]] == core["lic_whys"]  # the page tests the codes, never the words



# ------------------------------------------------------------------- Amendment 3: fluidsynth renders, measured
_MSG = Path(__file__).resolve().parents[1] / "soundfonts" / "MuseScore_General.sf2"


def test_excerpts_refuse_a_render_spec_other_than_amendment_3(tmp_path):
    from studio import cli
    lst = tmp_path / "list.jsonl"
    lst.write_text(json.dumps({"corpus": str(FIX / "corpus-demo.jsonl"), "id": "demo:src-1", "group": "heldout"}))
    with pytest.raises(SystemExit, match="Amendment 3"):
        cli.main(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--out", str(tmp_path / "ex")])


@pytest.mark.skipif(not _MSG.exists(), reason="MuseScore_General.sf2 not fetched (scripts/fetch-soundfont.sh --panel)")
def test_render_levels_follow_the_soundfont_and_renders_are_identical():
    """The level table through the judge-2 render path (studio/scripts/check_renderer.py's measure): one note per key
    and velocity, RMS of its first 0.2 s. Louder with velocity at every key (1 dB allowed at a velocity-layer seam:
    fluidsynth's C5 is 0.4 dB softer at 110 than at 100), and C2-C7 within 12 dB at every velocity from 64 up (the
    soft layer, velocity 40, spans 13.2 dB in fluidsynth itself). tinysoundfont 0.3.7 failed both by 20-35 dB."""
    import hashlib as _h

    import numpy as np
    from studio import panel as PN
    p = dict(PN.DEFAULTS)
    keys, vels = (36, 48, 60, 72, 84, 96), (40, 64, 70, 75, 80, 90, 100, 110, 127)
    table = {}
    for v in vels:
        p["velocity"] = v
        table[v] = [float(20 * np.log10(np.sqrt((PN.render_wave([(0, 1000, k, 1)], 1000, p, _MSG)[: int(0.2 * PN.SR)] ** 2).mean()) + 1e-9))
                    for k in keys]
    for j, k in enumerate(keys):
        col = [table[v][j] for v in vels]
        assert all(b >= a - 1.0 for a, b in zip(col, col[1:])), (k, col)
        assert col[-1] - col[0] > 10, (k, col)  # velocity matters
    for v in vels:
        if v >= 64:
            assert max(table[v]) - min(table[v]) <= 12.0, (v, table[v])
    p["velocity"] = 80
    notes = [(i * 250, i * 250 + 400, 40 + (i * 7) % 48, i % 2) for i in range(60)]
    a = PN.render_wave(notes, 15000, p, _MSG)
    assert _h.sha256(a.tobytes()).hexdigest() == _h.sha256(PN.render_wave(notes, 15000, p, _MSG).tobytes()).hexdigest()
    assert float(np.abs(a).max()) < 1.0
    assert PN.fluidsynth_version() == PN.JUDGE2_SYNTH and PN.sha256_file(_MSG) == PN.JUDGE2_SF_SHA256



@pytest.mark.skipif(not (__import__("studio.atlas").atlas.DEFAULT_EVAL_SRC / "mtselect").exists(),
                    reason="eval's source tree is not on this machine")
def test_atlas_public_build_publishes_only_open_pieces(tmp_path):
    """--public: a restricted or unclear piece keeps its dot and metadata but loses its ABC text and its score."""
    import base64 as _b, gzip as _g
    from studio import atlas as A
    train = _atlas_train(tmp_path)
    priv = tmp_path / "atlas"
    data = A.build_data(train, None, A.DEFAULT_EVAL_SRC, priv, 2, log=lambda *_: None)
    lic = data["points"]["lic"]
    assert data["points"]["lic_names"] == ["open", "restricted", "unclear"] and set(lic) == {0, 1}
    assert data["meta"]["licence_counts"] == {"open": lic.count(0), "restricted": lic.count(1)}
    (priv / ".cache" / "mei").mkdir(parents=True)
    (priv / ".cache" / "mei" / "0.js").write_text(A.shard_js("__atlasMei", 0, {str(i): f"<mei n='{i}'/>" * 400 for i in range(40)}))
    pub = tmp_path / "pub"
    pdata = A.build_data(train, None, A.DEFAULT_EVAL_SRC, pub, 2, log=lambda *_: None, public=True, cache=priv / ".cache")
    assert pdata["points"]["x"] == data["points"]["x"]  # same map
    pm = A.public_mei(priv, pub, lic)
    unpack = lambda p: json.loads(_g.decompress(_b.b64decode(p.read_text().split('"')[1])))
    mei = {k: v for js in sorted((pub / "mei").glob("*.js")) for k, v in unpack(js).items()}
    abc = unpack(pub / "abc" / "0.js")
    assert not list((pub / "samples").glob("*.js")) if (pub / "samples").exists() else True  # samples: plain WAV
    assert set(mei) == set(abc) == {str(i) for i, c in enumerate(lic) if c == 0}
    assert pm["kept"] == lic.count(0) and pm["dropped_not_open"] == lic.count(1) and pdata["meta"]["public"] is True
    small = A.pack_mei(priv / ".cache" / "mei", tmp_path / "packed", limit=2000)  # size-bounded files, contiguous ranges
    assert len(small) > 1 and all(a <= b for a, b in small) and all(small[k][1] < small[k + 1][0] for k in range(len(small) - 1))
    assert sum(1 for k in range(len(small)) for _ in unpack(tmp_path / "packed" / "mei" / f"{k}.js")) == 40
    assert all(u is None or u.startswith("https://") for u in pdata["points"]["source_urls"])


def test_tracks_are_loudness_matched_by_plain_gain_and_verify_measures_them(tmp_path):
    import shutil as _sh
    import subprocess as _sp
    import numpy as np
    from studio import site as S
    from studio import synth
    t = np.arange(int(synth.SR * 8)) / synth.SR
    x = (0.8 * np.sin(2 * np.pi * 330 * t) * np.exp(-(t % 0.5) * 6)).astype(np.float32)
    d = tmp_path / "pub" / "showcase" / "audio"
    d.mkdir(parents=True)
    synth.encode(np.stack([x, x], 1).reshape(-1), d / "0-0.ogg", "opus")
    rec = json.loads((d / "0-0.ogg.loudness.json").read_text())
    assert abs(rec["lufs"] - synth.TARGET_LUFS) <= 0.5 and rec["true_peak"] <= synth.MAX_TRUE_PEAK and "gain_db" in rec
    (d / "0-0.ogg.loudness.json").unlink()
    assert S.verify_loudness(tmp_path / "pub") == []
    _sp.run([_sh.which("ffmpeg"), "-loglevel", "error", "-y", "-i", str(d / "0-0.ogg"), "-af", "volume=20dB", str(d / "1-0.ogg")], check=True)
    bad = S.verify_loudness(tmp_path / "pub")
    assert any("1-0.ogg" in b and "LUFS" in b for b in bad) and any("true peak" in b for b in bad)


def test_live_sampler_demos_are_calibrated_to_the_loudness_target():
    """The pages' live sound (the atlas piano, the explorer) is set by a master gain from synth.calibrate: the page's
    own mix (per-note gain, release) of the reference notes measures TARGET_LUFS within 1 LU at that gain."""
    import numpy as np
    from studio import instruments as I
    from studio import synth
    t = np.arange(int(synth.SR * 3)) / synth.SR
    waves = {k: (0.4 * np.sin(2 * np.pi * 440 * 2 ** ((k - 69) / 12) * t) * np.exp(-t * 1.5)).astype(np.float32) for k in range(40, 90)}
    for gain in (0.3, 0.5):
        ref = I.reference_notes(sorted(waves))
        c = synth.calibrate(waves, ref, gain)
        x = synth.mix_notes(waves, ref, gain) * c["master"]
        m = synth.measure_loudness(np.stack([x, x], 1).reshape(-1).astype(np.float32).tobytes())
        assert abs(m["lufs"] - synth.TARGET_LUFS) <= 1.0 and m["true_peak"] <= synth.MAX_TRUE_PEAK + 0.1, (gain, m, c)
    assert I.reference_notes(list(range(60, 72))) and all(60 <= n[2] < 72 for n in I.reference_notes(list(range(60, 72))))


def test_peak_capped_tracks_pass_verify_only_when_recorded_and_at_the_cap(tmp_path):
    """A sparse, peaky render cannot reach the target by plain gain under the true-peak cap (no limiting, by rule): the
    encoder records peak_limited and verify accepts it below the target only then, with its peak at the cap."""
    import numpy as np
    from studio import site as S
    from studio import synth
    x = np.zeros(int(synth.SR * 10), np.float32)
    for k in range(0, 10):  # one loud click a second over near-silence: a crest factor far above 20 dB
        x[k * synth.SR: k * synth.SR + 40] = 0.9
    x += 0.002 * np.sin(2 * np.pi * 220 * np.arange(x.size) / synth.SR).astype(np.float32)
    pub = tmp_path / "pub"; d = pub / "story" / "audio"; d.mkdir(parents=True)
    synth.encode(np.stack([x, x], 1).reshape(-1), d / "0-0.ogg", "opus")
    rec = json.loads((d / "0-0.ogg.loudness.json").read_text())
    assert rec["peak_limited"] and rec["lufs"] < synth.TARGET_LUFS - 1 and rec["true_peak"] <= synth.MAX_TRUE_PEAK + 0.05, rec
    idx = {"pieces": [{"id": "p", "audio": [{"src": "audio/0-0.ogg", "loudness": rec}]}]}
    page_ = f'<script type="application/json" id="studio-index">{json.dumps(idx)}</script>'
    (pub / "story" / "index.html").write_text(page_)
    assert S.verify_loudness(pub) == []
    (pub / "story" / "index.html").write_text(page_.replace('"peak_limited": true', '"peak_limited": false'))
    assert any("LUFS" in b for b in S.verify_loudness(pub))


def test_a_peak_limited_sample_says_it_is_quieter_where_it_plays(tmp_path):
    """Director 2026-11-24: no limiter for the peak-capped model samples; the player says the recording is quieter."""
    from studio import experiment as E
    from studio.page import WEB
    note = "This recording is quieter: it is mostly near-silence with a few loud notes."
    from studio import i18n
    assert i18n.t("app.player.quiet_note") == note and "const QUIET_NOTE = T('app.player.quiet_note');" in (WEB / "app.js").read_text()
    assert i18n.t("experiment.sbs.quiet_note") == note and "T('experiment.sbs.quiet_note')" in (WEB / "experiment.js").read_text()
    idx = {"site": {"story": {"generated": ["s1", "s2"]}}, "pieces": [
        {"id": "s1", "meta": {"kind": "generated"}, "audio": [{"src": "audio/0-0.ogg", "loudness": {"gain_db": 5.0, "peak_limited": True}}]},
        {"id": "s2", "meta": {"kind": "generated"}, "audio": [{"src": "audio/1-0.ogg", "loudness": {"gain_db": 9.0}}]}]}
    (tmp_path / "index.html").write_text(f'<script type="application/json" id="studio-index">{json.dumps(idx)}</script>')
    samples, _real = E.pieces_data(tmp_path)
    assert [x["quiet"] for x in samples] == [True, False]


def test_xray_frame_page_from_a_showtime_job(tmp_path):
    """sm-xray (design spec 3.5, section 12): a job becomes one frame page; it is refused without a passing receipt
    (status PASS, every event on its frame, audio within 20 ms); showtime's files ship byte for byte (no stage.js),
    the look comes from the frame's colour map, no prompt, commands or source hash, and the host spec has the events."""
    import shutil as _sh
    from studio import xray as XR
    try:
        ST = XR.find_showtime()
    except FileNotFoundError:
        pytest.skip("third_party/showtime not available")
    job = tmp_path / "job"
    _sh.copytree(ST / "templates" / "xray", job)
    sj = json.loads((job / "showtime.json").read_text()); sj["xray"]["made"] = {"prompt": "secret prompt", "commands": ["zz-private-command"]}
    (job / "showtime.json").write_text(json.dumps(sj))
    with pytest.raises(ValueError, match="receipt"):
        XR.frame(job, tmp_path / "out", "tw")
    (job / "xray").mkdir()
    bad = {"status": "PASS", "marker": True, "events": 19, "on_frame": 18, "audio_lag_ms": 3.0, "line": "18 of 19 events on their frame"}
    (job / "xray" / "verify.json").write_text(json.dumps(bad))
    with pytest.raises(ValueError, match="does not pass"):
        XR.frame(job, tmp_path / "out", "tw")
    good = {**bad, "on_frame": 19, "line": "19 of 19 events on their frame · audio 3.0 ms from the original"}
    (job / "xray" / "verify.json").write_text(json.dumps(good))
    spec = XR.frame(job, tmp_path / "out", "tw", era=4)
    d = tmp_path / "out" / "tw"; html = (d / "frame.html").read_text()
    assert spec["receipt"] == good["line"] and spec["verified"] and spec["schema"] == "xray/1" and spec["theme"] == "era4"
    assert (d / "showtime" / "templates" / "xray" / "xray.js").read_bytes() == (ST / "templates" / "xray" / "xray.js").read_bytes()
    assert '<script src="showtime/templates/xray/xray.js">' in html and "stage.js\"" not in html
    assert "secret prompt" not in html and "zz-private-command" not in html and "d37ef9b4409d" not in html and '"cmap"' in html
    assert "Permission is hereby granted" in (d / "LICENSE-showtime.txt").read_text()
    assert (d / "clip.webm").exists() and len(spec["events"]) == 18 and all(isinstance(e[0], int) for e in spec["events"])
    mechs = list((d / "showtime").rglob("mechanism.js"))  # showtime's own mechanism (the template's is the library typewriter's): as is
    assert len(mechs) == 1 and mechs[0].read_bytes() == (ST / "templates" / "xray" / "mechanism.js").read_bytes() and not (d / "job").exists()
    assert XR.verify_tree(tmp_path / "out") == []
    big = tmp_path / "job" / "media" / "clip.webm"; big.write_bytes(b"0" * (XR.MAX_CLIP_BYTES + 1))
    with pytest.raises(ValueError, match="budget"):
        XR.frame(job, tmp_path / "out2", "tw")
    assert XR.oklch_rgb(100, 0, 0) == [255, 255, 255] and XR.oklch_rgb(0, 0, 0) == [0, 0, 0]
    name, base, cm = XR.theme(2)
    assert name == "era2" and base == "light" and cm["accent"] == cm["ink"]  # eras II and III: the accent is the ink


def test_showtime_guard_only_the_vendored_copy_byte_for_byte_and_no_private_names(tmp_path):
    """Director 2026-11-24: (1) only the vendored open-source showtime is accepted as the source; (2) every shipped
    showtime file byte-matches it (verify fails otherwise); (3) a frame page or job file with a private name fails."""
    import shutil as _sh
    from studio import livefig as LF
    from studio import xray as XR
    try:
        ST = XR.find_showtime()
    except FileNotFoundError:
        pytest.skip("third_party/showtime not available")
    # (1) another showtime (any other copy, a local install) is refused, even with the same layout
    fake = tmp_path / "other" / "skills" / "showtime"; _sh.copytree(ST / "runtime", fake / "runtime"); _sh.copytree(ST / "templates" / "xray", fake / "templates" / "xray")
    with pytest.raises(ValueError, match="vendored open-source"):
        XR.find_showtime(fake)
    with pytest.raises(ValueError, match="vendored open-source"):
        LF.frame(ST / "templates" / "diagram" / "examples" / "econ-lab.js", tmp_path / "o", "x", showtime=fake)
    assert XR.find_showtime(ST) == ST.resolve()
    # (2) byte for byte, checked by verify()
    out = tmp_path / "pub"
    LF.frame(ST / "templates" / "diagram" / "examples" / "econ-lab.js", out / "experiment" / "figures", "econ", era=1)
    assert XR.verify_tree(out) == []
    f = out / "experiment" / "figures" / "econ" / "showtime" / "runtime" / "figure.js"
    f.write_bytes(f.read_bytes() + b"\n// changed")
    assert any("not byte-identical" in b for b in XR.verify_tree(out))
    f.write_bytes((ST / "runtime" / "figure.js").read_bytes())
    # (3) private names in a frame page or a job file fail; a job carrying one is refused at once
    page = out / "experiment" / "figures" / "econ" / "frame.html"
    page.write_text(page.read_text() + "<!-- built in /home/someone/x -->")
    assert any("private names" in b for b in XR.verify_tree(out))
    # the real list is hashed; a test-only list of neutral placeholders checks the matching (tokens, case, NFKC, entities)
    import hashlib as _hl
    H = {_hl.sha256(w.encode()).hexdigest() for w in ("acmecorp", "q&z")}
    for text in ("made by AcmeCorp", "Q&amp;Z studio", "built with acmecorp-tool", "ａｃｍｅｃｏｒｐ"):
        assert XR.private_names(text, hashes=H), text
    assert XR.private_names("acmecorporation, macmecorp, q&&z", hashes=H) == []  # whole tokens only
    assert XR.private_names("/home/someone/x") == ["a home path"] and XR.private_names("see ~/notes") == ["a home path"]
    assert XR.private_names("Credo in unum Deum, redo, tuxedo, a&b") == []  # no false hits on words
    sc = tmp_path / "scene.js"; sc.write_text("var SCENE = {title: 'x', source: '/home/someone/x'};")
    with pytest.raises(ValueError, match="private names"):
        LF.frame(sc, tmp_path / "o2", "y")
    job = tmp_path / "job"; _sh.copytree(ST / "templates" / "xray", job); (job / "xray").mkdir()
    (job / "xray" / "verify.json").write_text(json.dumps({"status": "PASS", "marker": True, "events": 19, "on_frame": 19, "audio_lag_ms": 1.0, "line": "ok"}))
    sj = json.loads((job / "showtime.json").read_text()); sj["xray"]["credit"] = "Clip: from /home/someone/clips"; (job / "showtime.json").write_text(json.dumps(sj))
    with pytest.raises(ValueError, match="private names"):
        XR.frame(job, tmp_path / "o3", "z")


def test_code_the_hero_lane_wrote_ships_only_with_its_provenance_certificate(tmp_path):
    """Director 2026-11-24: a mechanism or scene the hero lane wrote (not showtime's own file) ships as job content only
    with mechanism-provenance.json / scene-provenance.json ({written_in, originality_check: "pass", checked_at}); the
    certificate is checked, never copied."""
    import shutil as _sh
    from studio import livefig as LF
    from studio import xray as XR
    try:
        ST = XR.find_showtime()
    except FileNotFoundError:
        pytest.skip("third_party/showtime not available")
    job = tmp_path / "job"; _sh.copytree(ST / "templates" / "xray", job); (job / "xray").mkdir()
    (job / "xray" / "verify.json").write_text(json.dumps({"status": "PASS", "marker": True, "events": 19, "on_frame": 19, "audio_lag_ms": 1.0, "line": "ok"}))
    (job / "mechanism.js").write_text((job / "mechanism.js").read_text() + "\n// written in the hero lane\n")
    with pytest.raises(ValueError, match="provenance certificate"):
        XR.frame(job, tmp_path / "o1", "m")
    (job / "mechanism-provenance.json").write_text(json.dumps({"written_in": "hero worktree abc123", "originality_check": "fail", "checked_at": "2026-11-24T23:40:00Z"}))
    with pytest.raises(ValueError, match="needs written_in"):
        XR.frame(job, tmp_path / "o1", "m")
    (job / "mechanism-provenance.json").write_text(json.dumps({"written_in": "hero worktree abc123", "originality_check": "pass", "checked_at": "2026-11-24T23:40:00Z"}))
    XR.frame(job, tmp_path / "o1", "m")
    d = tmp_path / "o1" / "m"
    assert (d / "job" / "mechanism.js").exists() and not list(d.rglob("*provenance*")) and "hero worktree" not in (d / "frame.html").read_text()
    assert XR.verify_tree(tmp_path / "o1") == []
    sc = tmp_path / "fig" / "scene.js"; sc.parent.mkdir(); sc.write_text((ST / "templates" / "diagram" / "examples" / "econ-lab.js").read_text())
    with pytest.raises(ValueError, match="provenance certificate"):
        LF.frame(sc, tmp_path / "o2", "f")
    (sc.parent / "scene-provenance.json").write_text(json.dumps({"written_in": "hero sha 1234", "originality_check": "pass", "checked_at": "2026-11-24"}))
    LF.frame(sc, tmp_path / "o2", "f")
    assert (tmp_path / "o2" / "f" / "job" / "scene.js").exists() and not list((tmp_path / "o2").rglob("*provenance*"))


def test_livefig_frame_page_in_the_house_style(tmp_path):
    """sm-livefig (design spec 3.5, section 12): a showtime scene becomes one offline page: showtime's runtime byte for
    byte beside it, a CSP that allows only the page's own files, the faces as data URLs, the idle tour off and the board
    still (reduced mount), the era's paper, ink and accent over showtime's chrome (no link blue), and the night adds a
    'model' tone in vermilion."""
    from studio import livefig as LF
    from studio import xray as XR
    try:
        ST = XR.find_showtime()
    except FileNotFoundError:
        pytest.skip("third_party/showtime not available")
    spec = LF.frame(ST / "templates" / "diagram" / "examples" / "econ-lab.js", tmp_path, "econ", era=1)
    d = tmp_path / "econ"; html = (d / "frame.html").read_text()
    assert spec["schema"] == "livefig/1" and spec["frame"] == "econ/frame.html#embed" and spec["has_steps"]
    assert "default-src 'none'" in html and "url(data:font/woff2;base64," in html and "reduced: true" in html and "I.tour = []" in html
    for n in ("diagram.js", "figure-film.js", "figure.js", "diagram.css", "figure.css"):
        assert (d / "showtime" / "runtime" / n).read_bytes() == (ST / "runtime" / n).read_bytes(), n
    assert '<script src="showtime/runtime/figure.js">' in html and '<script src="job/scene.js">' in html and "/_st/" not in html
    assert "Permission is hereby granted" in (d / "LICENSE-showtime.txt").read_text()
    era1_accent = "#" + "".join(f"{v:02x}" for v in XR.oklch_rgb(*XR.ERA_OKLCH[1]["accent"]))
    assert f"--fg-blue:{era1_accent}" in html and ".fg-tour{display:none!important}" in html
    base, look = LF.look(night=True)
    assert base == "dark" and "model" in look["tones"] and look["shadow"] == "rgba(0,0,0,0)"
    assert "model" not in LF.look(era=1)[1]["tones"]  # vermilion only on the night, for what the model made
    with pytest.raises(ValueError):
        LF.frame(ST / "templates" / "diagram" / "examples" / "econ-lab.js", tmp_path, "Bad Id")


def test_experiment_rolls_come_from_the_samples_own_notes(tmp_path):
    """Spec 3.9 item 7: the right of the line draws the phase-one samples' own notes, read from the showcase's piece
    files at build time (tenths of a second, thinned to a cap), and the page names its showcase base (no probe 404)."""
    import base64 as _b64
    import gzip as _gz
    from studio import experiment as E
    sc = tmp_path / "showcase"; (sc / "pieces").mkdir(parents=True)
    notes = [["n%d" % k, k * 250, k * 250 + 200, 60 + k % 12, 1] for k in range(40)]
    blob = _b64.b64encode(_gz.compress(json.dumps({"notes": notes}).encode())).decode()
    (sc / "pieces" / "3.js").write_text(f'__studioPiece(3,"{blob}");')
    r = E.sample_rolls(sc, [{"src": "pieces/3.js"}, {"src": "pieces/missing.js"}], cap=10)
    assert len(r) == 2 and len(r[0]) == 30 and r[1] == [] and r[0][:3] == [0, 2, 60]
    js = (Path(E.__file__).parent / "web" / "experiment.js").read_text()
    assert "D.showcase_base" in js and "drawWake" in js and "denseStart" in js


def test_judge_list_takes_inline_real_rows_only_when_declared(tmp_path):
    """eval's judge-2 render request carries real excerpts inline as {key, abc}: accepted only with --inline-real (the
    run guards cannot see inline music, so the caller declares it real), keys kept as given."""
    from studio import panel as PN
    f = tmp_path / "render_request.jsonl"
    f.write_text(json.dumps({"key": "main1909/abc:123", "abc": "X:1\nM:4/4\nL:1/8\nK:C\nCDEF GABc|"}) + "\n")
    with pytest.raises(ValueError, match="inline-real"):
        PN.judge_list(f, None, None, check_freeze=False)
    ex = PN.judge_list(f, None, None, check_freeze=False, inline_real=True)
    assert len(ex) == 1 and ex[0]["key"] == "main1909/abc:123" and ex[0]["kind"] == "corpus" and ex[0]["inline"] and "/" not in ex[0]["file"]


def test_judge2_linear_mode_is_one_gain_to_minus_20_with_the_true_peak_capped(tmp_path):
    """The judge-2 linear mode (director's ruling on Amendment 3): one plain gain to -20.0 LUFS integrated, measured
    on the written 16 kHz WAV; if that gain would take the true peak over 0 dBTP, the gain that reaches the cap, and the
    file is marked peak_limited. The waveform is the input times one constant (no compression or limiting). The CLI's
    --linear writes WAVs only, with each file's lufs, true_peak_dbtp, gain_db and peak_limited in renders.jsonl."""
    import wave as _wave
    import numpy as np
    from studio import cli
    from studio import panel as PN
    from studio.synth import SR
    t48 = np.arange(48000 * 5) / 48000  # the meter: BS.1770-4's own figure, a 997 Hz sine at 0 dBFS reads -3.01 LUFS
    assert abs(PN.integrated_lufs(0.1 * np.sin(2 * np.pi * 997 * t48), 48000) - (-23.01)) < 0.005
    t = np.arange(int(SR * 6)) / SR
    calm = (0.05 * np.sin(2 * np.pi * 330 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t))).astype(np.float32)
    f = PN.write_linear_wav(calm, tmp_path / "calm.wav", -20.0, 16000)
    assert not f["peak_limited"] and abs(f["lufs"] + 20.0) < 0.002 and f["true_peak_dbtp"] <= 0.0 and f["passes"] == 1
    assert abs(f["gain_db"] - (-20.0 - f["source_lufs"])) < 0.002  # the meter is exact: one gain, one pass
    lufs, tp = PN.measure_loudness(tmp_path / "calm.wav")  # the file as written
    assert abs(lufs + 20.0) < 0.002 and abs(tp - f["true_peak_dbtp"]) < 0.001 and abs(f["ffmpeg_lufs"] + 20.0) < 0.05
    with _wave.open(str(tmp_path / "calm.wav")) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 1, 2)
        y = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2") / 32768.0
    ref = PN.resample(calm, 16000) * 10 ** (f["gain_db"] / 20)
    assert len(y) == len(ref) and np.max(np.abs(y - ref)) < 2 / 32768  # linear: the same wave, one gain
    spiky = calm * 0.2
    spiky[::SR // 2] = 0.9  # quiet music with clicks: -20 LUFS would push the clicks far over full scale
    g = PN.write_linear_wav(spiky, tmp_path / "spiky.wav", -20.0, 16000)
    assert g["peak_limited"] and g["lufs"] < -20.5 and -0.02 <= g["true_peak_dbtp"] <= 0.001
    assert abs(g["gain_db"] - (0.0 - g["source_true_peak_dbtp"])) < 0.02
    # the CLI mode, on one inline real row
    lst = tmp_path / "req.jsonl"
    lst.write_text(json.dumps({"key": "main1909/abc:1", "abc": "X:1\nM:4/4\nL:1/8\nQ:1/4=100\nK:C\n"
                                                          + "CDEF GABc|cBAG FEDC|" * 4}) + "\n")
    out = tmp_path / "ex"
    assert cli.main(["excerpts", "--list", str(lst), "--soundfont", "GeneralUser", "--unfrozen-ok", "--jobs", "1",
                     "--seconds", "5", "--inline-real", "--linear", "--out", str(out)]) == 0
    key = json.loads((out / "key.json").read_text())
    assert key["loudness"]["mode"] == "linear" and key["loudness"]["peak_cap_dbtp"] == 0.0
    (r,) = [json.loads(x) for x in (out / "renders.jsonl").read_text().splitlines()]
    assert {"lufs", "true_peak_dbtp", "gain_db", "peak_limited"} <= set(r) and r["true_peak_dbtp"] <= 0.001
    assert r["peak_limited"] or abs(r["lufs"] + 20.0) < 0.002
    assert abs(PN.measure_loudness(Path(r["wav"]))[0] - r["lufs"]) < 0.0006 and not list((out / "audio").glob("*.mp3"))
    (e,) = key["excerpts"]  # the gain reported is the gain of the file as written
    y, _ = PN.read_wav16(Path(r["wav"]))
    assert abs(PN.integrated_lufs(y, 16000) - (e["source_lufs"] + r["gain_db"])) < 0.002 or r["peak_limited"]


def test_explorer_band_demo_is_calibrated_as_a_whole():
    """The band demo sums its players: calibrated per player (the page sums a chosen set by power) and as a whole, the
    full band measures TARGET_LUFS within 1 LU at its gain, as the page mixes it."""
    import numpy as np
    from studio import instruments as I
    from studio import synth
    t = np.arange(int(synth.SR * 2)) / synth.SR
    mk = lambda f0: {k: (0.4 * np.sin(2 * np.pi * f0 * 2 ** ((k - 69) / 12) * t) * np.exp(-t * 2)).astype(np.float32) for k in range(50, 80)}
    waves = {"56": mk(440), "0": mk(220)}
    calib = {p: synth.calibrate(w, I.reference_notes(sorted(w)), 0.5) for p, w in waves.items()}
    spec = {"instruments": [{"id": "cornet", "gm_program": 56}, {"id": "piano", "gm_program": 0}],
            "ensemble_demo": {"notes": [[i * 250, i * 250 + 230, 60 + i % 12, "cornet"] for i in range(40)] + [[i * 500, i * 500 + 450, 55 + i % 5, "piano"] for i in range(20)]}}
    ens = I.ensemble_from_spec(spec)
    assert len(ens) == 60 and ens[0][3:] == ("cornet", "56")
    c = I.ensemble_calibration(waves, calib, ens)
    assert set(c["by_id"]) == {"cornet", "piano"} and c["full"]["gain_db"] is not None
    g = 10 ** (c["full"]["gain_db"] / 20)
    parts = [synth.mix_notes(waves[p], [(a, b, k) for a, b, k, i, pp in ens if pp == p], I.ENSEMBLE_NOTE_GAIN * calib[p]["master"]) for p in ("56", "0")]
    x = np.zeros(max(map(len, parts)), np.float32)
    for y in parts:
        x[:len(y)] += y
    m = synth.measure_loudness(np.stack([x * g, x * g], 1).reshape(-1).astype(np.float32).tobytes())
    assert abs(m["lufs"] - synth.TARGET_LUFS) <= 1.0, (m, c)


def test_modules_kit_ships_and_the_demo_builds_aids_from_the_guides(tmp_path):
    from studio import modules as MO
    pkg = MO.package(tmp_path)
    js = (pkg / "modules.js").read_text()
    for name in ("class Strip", "class FormBlocks", "class Timeline", "class ABToggle", "class Ensemble", "class SpotIt", "class Hotspots", "clockFor", "sound/2", "playClip", "S.output"):
        assert name in js, name
    g = {"schema": "listening-guide/1", "id": "rag", "title": "Rag", "composed": "1899", "recorded": "1916", "audio": {"src": "a.mp3", "duration_ms": 9000},
         "annotations": [{"t_ms": 0, "end_ms": 3000, "kind": "section", "form": "A", "label": "A"}, {"t_ms": 3000, "end_ms": 6000, "kind": "section", "form": "A", "label": "A again"},
                         {"t_ms": 1000, "label": "Listen"}], "quiz": {"targets": [1200, 2400], "prompt_html": "Tap"}}
    aids = MO.kit_from_guides([g])
    mods = [a["module"] for a in aids]
    assert mods == ["Strip", "FormBlocks", "SpotIt", "Timeline"] and all(a["spec"].get("clock") == "rag" for a in aids[:3])
    assert [e["year"] for e in aids[3]["spec"]["events"]] == [1899, 1916]
    assert MO.kit_from_guides([{"schema": "listening-guide/1", "id": "z", "annotations": []}]) == []  # nothing invented


def test_share_alike_label_and_credit_come_from_the_licence_text():
    from studio.atlas import share_alike as f
    assert f("CC BY-SA 2.0+ (Marcus Brinkmann 2007 digital edition)") == {
        "label": "CC BY-SA 2.0 or later", "credit": "Marcus Brinkmann 2007 digital edition", "url": "https://creativecommons.org/licenses/by-sa/2.0/"}
    t = f("Creative Commons Attribution-ShareAlike 3.0 (Unported), CC BY-SA 3.0, https://creativecommons.org/licenses/by-sa/3.0/ : "
          "typeset by Björn Sothmann for the Mutopia Project (Mutopia-2010/05/17-1772).")
    assert t["label"] == "CC BY-SA 3.0" and t["credit"] == "typeset by Björn Sothmann for the Mutopia Project"
    assert f("Public domain song; transcription CC BY-SA 2.0+ (© 2007 Marcus Brinkmann; ABC derivative)")["credit"] == "© 2007 Marcus Brinkmann"
    assert f("CC BY 4.0") is None and f("CC BY-NC-SA 4.0") is None and f(None) is None


def test_atlas_titles_read_as_titles_not_paths():
    from studio.atlas import tidy_title as t
    assert t("Lang, Josephine/2 Lieder, Op.28/1 Traumbild/lc6012375.mxl") == "Traumbild (2 Lieder, Op.28, no. 1)"
    assert t("Lang, Josephine/3 Lieder, Op.23/2 Wenn du w#U00e4rst mein eigen/lc6009759.mxl") == "Wenn du wärst mein eigen (3 Lieder, Op.23, no. 2)"
    assert t("Vieuxtemps, Henri/String Quartet No.1, Op.44/sq13541194.mxl") == "String Quartet No.1, Op.44"
    assert t("Tune 0 &amp; co") == "Tune 0 & co" and t("AC/DC") == "AC/DC"


def test_atlas_note_lists_follow_the_engraving_and_the_keep_rule(tmp_path):
    """Play and a star's hover read note lists made with the page's own Verovio from each published MEI: delta onsets,
    durations, MIDI pitches; published only for kept (open, engraved) pieces; the incipit is the first seconds."""
    import base64 as _b, gzip as _g
    import verovio
    from studio import atlas as A
    tk = verovio.toolkit()
    tk.loadData("X:1\nT:t\nM:4/4\nL:1/4\nQ:1/4=120\nK:C\nCDEF|G4|]\n")
    mei = tk.getMEI()
    i, rec = A._notes_one((0, mei))
    flat = rec["n"]
    assert flat[2::3] == [60, 62, 64, 65, 67] and flat[0] == 0 and all(x > 0 for x in flat[3::3])  # ~500 ms apart
    assert len(rec["b"]) == 2 and rec["b"][0] == 0 and rec["b"][1] > 1500  # two bars, the second two seconds in
    priv = tmp_path / "priv"
    (priv / ".cache" / "mei").mkdir(parents=True)
    (priv / ".cache" / "mei" / "0.js").write_text(A.shard_js("__atlasMei", 0, {"0": mei, "1": mei, "2": mei}))
    A.notes_cache(priv, jobs=1, log=lambda *_: None)
    r = A.pack_notes(priv, tmp_path / "out", keep=lambda i: i != 1)
    unpack = lambda p: json.loads(_g.decompress(_b.b64decode(p.read_text().split('"')[1])))
    assert set(unpack(tmp_path / "out" / "notes" / "0.js")) == {"0", "2"} and r["pieces"] == 2
    inc = unpack(tmp_path / "out" / "incipit" / "0.js")
    assert set(inc) == {"0", "2"} and inc["0"] == flat[:len(inc["0"])] and len(inc["0"]) <= 3 * A.INCIPIT_MAX


# ------------------------------------------------------------------- the home page
def test_home_page_links_relatively_and_marks_pending_pages(tmp_path):
    from studio import home as H
    site = tmp_path / "site"
    (site / "atlas").mkdir(parents=True)
    (site / "atlas" / "index.html").write_text("<html></html>")
    out = H.write(site / "index.html", [site])
    doc = out.read_text()
    hrefs = re.findall(r'href="([^"]+)"', doc) + re.findall(r'src="([^"]+)"', doc)
    assert hrefs and all(not h.startswith(("/", "http:", "https:", "file:")) for h in hrefs), hrefs
    assert not H.FORBIDDEN.search(doc) and "127.0.0.1" not in doc and str(tmp_path) not in doc
    assert 'href="atlas/index.html"' in doc                          # present: a link
    assert 'href="story/index.html"' not in doc and "Pending" in doc  # missing: a pending card, no link
    assert "Preview · fixture data" in doc                            # the v2 fixture is never "Ready"
    assert (site / "home" / "assets").is_dir()
    with pytest.raises(SystemExit):
        H.render({"title": "t", "heading": "h", "lede": "see http://127.0.0.1:8917/x", "doors": []}, [site],
                 site / "home" / "thumbs", out)


# ------------------------------------------------------------------- the public site (release contract)
def test_site_classes_showcase_records_from_their_own_licence():
    from studio import site as S
    assert S.showcase_class({"license": "Public domain (Mutopia)"})[0] == "open"
    assert S.showcase_class({"license": "Public domain work (encoded from the 1884 print); encoding CC0 1.0"})[0] == "open"
    assert S.showcase_class({"license": "Public domain song; transcription CC BY-SA 2.0+ (Brinkmann)"})[0] == "open"
    assert S.showcase_class({"license": "Public domain work; encoding © 2014 Michael Scott Cuthbert, CC BY"})[0] == "open"
    assert S.showcase_class({"license": "encoding CC BY-ND 4.0"})[0] == "research_only"
    assert S.showcase_class({"license": "Public domain work; encoding © 2004 Margaret Greentree, used by permission"})[0] == "permission"
    assert S.showcase_class({"license": "CC BY-NC-SA 4.0; transcription CC BY-SA"})[0] == "research_only"  # NC wins
    for lic in ("Public domain work; encoding from the music21 corpus", "Public domain work; Humdrum encoding by Craig Stuart Sapp",
                "Public domain work; encoding © 2004 Margaret Greentree", ""):
        assert S.showcase_class({"license": lic})[0] == "research_only", lic
    recs = S._records(S.SHOWCASE / "showcase.jsonl")
    assert recs and all(S.showcase_class(r)[0] in ("open", "research_only", "permission") for r in recs)
    pub = S.public_showcase_site(json.loads((S.SHOWCASE / "site.json").read_text()))
    t = pub["story"]["threshold"]
    assert "body_generated" not in t and "not on this public site" in t["body"][1] and "Placeholder" not in t["panel_note"]
    assert "link" not in t and "generated" not in pub["story"]  # no sample, no link to the private pools page
    on = S.public_showcase_site(json.loads((S.SHOWCASE / "site.json").read_text()), None, ["A-1", "A-2"], "../pools/#/arm/A",
                              "../model-samples/phase-one/index.html")
    st = on["story"]; th = st["threshold"]
    assert st["generated"] == ["A-1", "A-2"] and th["panel_label"] == i18n.t("site.showcase.panel_label_made")
    assert "not picked for quality" in th["generated_note"] and "research output" in th["generated_note"].lower()
    assert "step 788" in th["generated_note"] and th["link"]["href"] == "../model-samples/phase-one/index.html"
    assert "../pools/#/arm/A" in th["body_generated"][1]
    assert "not on this public site" not in " ".join(th["body_generated"]) and S.CAVEAT_URL in th["body_generated"][1]
    assert S.CARD_LABEL == "Research output · one of ten · not picked for quality"  # the release's model_output.label


def test_experiment_landing_shows_the_published_samples_in_their_order(tmp_path):
    from studio import experiment as X
    out = tmp_path / "pub"
    (out / "atlas").mkdir(parents=True)
    pts = {"n": 3, "year": [1600, 1899, 1909], "notes": [40, 300, 2000], "lic": [0, 1, 0], "lic_names": ["open", "restricted", "unclear"]}
    (out / "atlas" / "atlas-data.js").write_text("window.__ATLAS=" + json.dumps({"points": pts}) + ";\n")
    pieces = [{"id": "joplin-solace", "meta": {"title": "Solace", "composer": "Scott Joplin", "year": 1909, "kind": "corpus"}, "src": "pieces/0.js", "audio": [{"src": "audio/0-0.ogg"}]},
              {"id": "A-s2", "meta": {"kind": "generated", "label": X.SAMPLE_LABEL}, "src": "pieces/2.js", "audio": [{"src": "audio/2-0.ogg"}]},
              {"id": "A-s1", "meta": {"kind": "generated", "label": X.SAMPLE_LABEL}, "src": "pieces/1.js", "audio": [{"src": "audio/1-0.ogg"}]}]
    idx = {"site": {"story": {"generated": ["A-s1", "A-s2"]}}, "pieces": pieces}
    (out / "showcase").mkdir()
    (out / "showcase" / "index.html").write_text(f'<script type="application/json" id="studio-index">{json.dumps(idx)}</script>')
    page_ = X.write(out, log=lambda *_: None)
    t = page_.read_text()
    d = json.loads(t.split('id="ex-data">')[1].split("</script>")[0])
    assert [x["id"] for x in d["samples"]] == ["A-s1", "A-s2"]  # the showcase's own order (sample_id), never re-ranked
    assert d["real"][0]["id"] == "joplin-solace" and d["corpus"]["n"] == 3 and d["corpus"]["open"] == 2
    assert "Research output · one of ten · not picked for quality" in t and "door-experiment" in t
    idx["site"]["story"]["generated"] = []
    (out / "showcase" / "index.html").write_text(f'<script type="application/json" id="studio-index">{json.dumps(idx)}</script>')
    assert X.write(out, log=lambda *_: None) is None and not page_.exists()  # no samples: no landing


def test_site_public_story_refuses_reports_that_are_not_final(tmp_path):
    """The fixture's reports say "NOT a pre-registered analysis": the public build must not publish that story, and
    every example sample on a story page carries its research-output label."""
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).parent))
    from story_fixture import make
    from studio import site as S
    from studio import story
    reps = make(tmp_path / "rep")
    with pytest.raises(SystemExit, match="not final"):
        S.build_story(tmp_path / "pub", log=lambda *_: None, reports=reps, manifest=None, runs=[])
    assert set(story.SAMPLE_LABEL) == {"unselected", "hindsight"}
    assert all(v.startswith("Research output · ") for v in story.SAMPLE_LABEL.values())
    assert any("not labelled" in m or "not final" in m for m in S.verify_story(tmp_path / "pub", {"ids": []}))


def test_site_phase_one_samples_are_the_reports_list_a_of_arm_a_seed_0(tmp_path):
    from studio import site as S
    from studio.cli import main
    with pytest.raises(SystemExit, match="phase-one arm A seed 0"):
        S.phase_one_records(FIX / "run-demo")
    out = tmp_path / "s" / "index.html"
    assert main(["samples", str(FIX / "run-demo"), "--first", "2", "--out", str(out)]) == 0
    idx = json.loads(out.read_text().split('id="studio-index">')[1].split("</script>")[0])
    ids = sorted(json.loads(x)["sample_id"] for x in (FIX / "run-demo" / "samples" / "index.jsonl").read_text().splitlines() if x.strip())
    assert [p["id"] for p in idx["pieces"]] == ids[:2] and "first 2 by sample_id" in idx["site"]["lede"]
    if S.DEFAULT_SAMPLES_RUN.exists() and (S.STORY_REPORTS["main1909"] / "report.json").exists():
        # the real run: exactly the final report's list (a) for arm A (prereg Amendment 2), in its order, labelled
        recs = S.phase_one_records(S.DEFAULT_SAMPLES_RUN)
        assert [r["title"] for r in recs] == [i18n.t("site.phase_one.sample_title", k=k, n=10) for k in range(1, 11)]
        assert [r["sample_id"] for r in recs] == [sid for sid, _ in S.phase_one_list_a()]
        assert all(r["label"] == S.CARD_LABEL and r["sample_id"].startswith("A-ts0-step788-uncond-") for r in recs)


def test_site_home_withholds_model_output_unless_opted_in(tmp_path):
    from studio import home as H
    site = json.loads(H.SITE.read_text())
    off, on = H.public_site(site, False), H.public_site(site, True)
    pages = lambda s: {p["thumb"]: p for d in s["doors"] for p in d["pages"]}
    assert all(p.get("withheld") for k, p in pages(off).items() if pages(site)[k].get("model_output"))
    assert pages(on)["story"]["href"] == "model-samples/story/index.html" and not pages(on)["story"].get("withheld")
    assert not pages(off)["atlas"].get("withheld") and not pages(off)["showcase"].get("withheld")
    (tmp_path / "atlas").mkdir()
    (tmp_path / "atlas" / "index.html").write_text("x")
    doc = H.write(tmp_path / "index.html", [tmp_path], public=True).read_text()
    assert "Not on the public site" in doc and 'href="story/index.html"' not in doc and 'href="atlas/index.html"' in doc


def test_site_check_tree_flags_big_files_and_absolute_paths(tmp_path):
    from studio import site as S
    (tmp_path / "a.html").write_text(f'<a href="{_HOME}/someone/x">x</a>')
    (tmp_path / "b.bin").write_bytes(b"0" * (S.MAX_FILE + 1))
    (tmp_path / ".cache").mkdir()
    (tmp_path / ".cache" / "c.bin").write_bytes(b"0" * (S.MAX_FILE + 1))  # caches are never published
    bad = S.check_tree(tmp_path)
    assert len(bad) == 2 and any("a.html" in b for b in bad) and any("b.bin" in b for b in bad)


def test_page_data_never_holds_absolute_paths():
    from studio.page import repo_paths
    d = repo_paths({"dir": f"{_HOME}/u/favio/musictheory/.claude/worktrees/lane-x/runs/report", "l": [f"{_TMP}/claude-1000/v2fx/a"],
                    "t": f"see {_HOME}/u/elsewhere/deep/file.txt"})
    assert d == {"dir": "runs/report", "l": ["tmp/a"], "t": "see deep/file.txt"}


@pytest.mark.skipif(not (__import__("studio.atlas").atlas.DEFAULT_EVAL_SRC / "mtselect").exists(),
                    reason="eval's source tree is not on this machine")
def test_site_tree_is_generated_from_public_build_json(tmp_path):
    """The public tree is written from public-build.json, read back, so the two cannot disagree; verify() catches
    a score that the file does not allow."""
    from studio import atlas as A
    from studio import site as S
    train = _atlas_train(tmp_path)
    priv = tmp_path / "atlas"
    A.build_data(train, None, A.DEFAULT_EVAL_SRC, priv, 2, log=lambda *_: None)
    (priv / ".cache" / "mei").mkdir(parents=True, exist_ok=True)
    (priv / ".cache" / "mei" / "0.js").write_text(A.shard_js("__atlasMei", 0, {str(i): f"<mei n='{i}'/>" for i in range(40)}))
    out = tmp_path / "pub"
    # a checkout without the inputs git does not carry (tools/node_modules, the SoundFont, ...) skips, naming them; the
    # build's own guard (site.check_inputs) is what would stop a real build there
    need = S.required_inputs(priv, train, A.DEFAULT_EVAL_SRC, S.DEFAULT_SAMPLES_RUN, showcase=False, thumbs=False, story=False)
    missing = [f"{p} ({why})" for p, why in need if not Path(p).exists()]
    if missing:
        pytest.skip("public build inputs not in this checkout: " + "; ".join(missing))
    r = S.build(out, priv, train=train, showcase=False, log=lambda *_: None, thumbs=False, story=False)
    pb = json.loads((out / "public-build.json").read_text())
    rows = {p["id"]: p for p in pb["pieces"]}
    assert all(set(p) >= {"id", "licence_class", "license", "engraving", "audio"} for p in pb["pieces"])
    assert len(pb["git"]) in (40, 7) or pb["git"] == "unknown"
    assert pb["git_clean"] in (True, False, None)  # the sha is the tree's code only when nothing was uncommitted
    assert S.verify(out) == [] and r["engraved"] == sum(p["engraving"] for p in pb["pieces"])
    ids = json.loads((out / "atlas" / "atlas-data.js").read_text().split("=", 1)[1].rstrip().rstrip(";"))["points"]["id"]
    # the atlas's scores: every engraved piece but the project's own typesetting (own/, played on the home page's line)
    assert {ids[i] for i in A.published(out / "atlas")["mei"]} == {k for k, p in rows.items() if p["engraving"] and not k.startswith("own/")}
    core = A.read_index(out / "atlas")
    sa_pieces = [i for i, x in enumerate(ids) if A.share_alike(rows[x]["license"])]
    assert sa_pieces and all(core["sa"][i] >= 0 and core["sa_labels"][core["sa"][i]]["credit"] for i in sa_pieces)
    ixf = out / "atlas" / "atlas-index.js"; keep_ix = ixf.read_text()  # tamper: drop the labels; verify() must say so
    t = json.loads(keep_ix[keep_ix.index("=") + 1:].rstrip().rstrip(";"))
    core2 = dict(core, sa=[-1] * len(core["sa"]))
    t["core"] = __import__("base64").b64encode(__import__("gzip").compress(json.dumps(core2).encode())).decode()
    ixf.write_text("window.__ATLAS_INDEX=" + json.dumps(t) + ";\n")
    assert any("CC BY-SA render without" in m for m in S.verify(out))
    ixf.write_text(keep_ix)
    play = core["play"]  # the page's ● marks are exactly the published scores
    assert {ids[i] for i, v in enumerate(play) if v} == {k for k, p in rows.items() if p["engraving"] and not k.startswith("own/")} and 0 < sum(play) < 40
    # tamper: publish a restricted piece's score; verify() must say so (and that the page does not mark it)
    bad = next(i for i, x in enumerate(ids) if not rows[x]["engraving"])
    f = sorted((out / "atlas" / "mei").glob("*.js"))[0]
    shard = json.loads(__import__("gzip").decompress(__import__("base64").b64decode(f.read_text().split('"')[1])))
    shard[str(bad)] = "<mei/>"
    f.write_text(A.shard_js("__atlasMei", 0, shard))
    assert any("score published" in m for m in S.verify(out)) and any("not marked playable" in m for m in S.verify(out))


# ------------------------------------------------------------------- shared modules (ListeningGuide)
def test_modules_package_and_demo_from_a_course_chapter(tmp_path):
    from studio import modules as MO
    ch = tmp_path / "chapter"
    (ch / "specs").mkdir(parents=True)
    (ch / "media").mkdir()
    (ch / "media" / "a.mp3").write_bytes(b"ID3")
    g = {"schema": "listening-guide/1", "id": "x", "title": "Test rag", "audio": {"src": "media/a.mp3", "duration_ms": 1000},
         "credit_html": "fixture", "annotations": [{"t_ms": 0, "end_ms": 500, "label": "A", "kind": "section", "form": "A"}]}
    (ch / "specs" / "guide-x.json").write_text(json.dumps(g))
    (ch / "specs" / "index.json").write_text(json.dumps({"guides": ["guide-x.json"]}))
    out = tmp_path / "demo"
    page_ = MO.demo(out, ch)
    html = page_.read_text()
    assert "StudioModules.ListeningGuide" in html and '"Test rag"' in html and (out / "media" / "a.mp3").exists()
    pkg = out / "studio-modules"
    import re as _re
    toks = (pkg / "tokens.css").read_text()
    assert "@font-face" not in toks and "--score-hl" in toks  # faces come from fonts.css, with the files beside it
    for u in _re.findall(r"url\(([^)]+)\)", (pkg / "fonts.css").read_text()):
        assert (pkg / u.strip("'\"")).exists(), u
    for f in ("tokens.css", "modules.css", "modules.js", "fonts.css", "SPEC.md"):
        assert (pkg / f).exists(), f
    assert list((pkg / "fonts").glob("OFL-*.txt")) and list((pkg / "fonts").glob("*.woff2"))
    js = (pkg / "modules.js").read_text()
    assert "window.StudioModules" in js and "listening-guide/1" in js and "import " not in js.split("\n", 3)[3][:2000]
    from studio.home import FORBIDDEN
    assert not FORBIDDEN.search(html + js)  # no host, port or absolute path


def test_instrument_samples_cover_ranges_demos_and_drums(tmp_path):
    from studio import instruments as I
    spec = {"schema": "instrument-explorer/1", "instruments": [
        {"id": "cornet", "gm_program": "56", "range": [60, 64], "demo": [[0, 100, 70]]},
        {"id": "drums", "gm_program": "drums", "demo": [[0, 100, 36]]}],
        "ensemble_demo": {"notes": [[0, 100, 66, "cornet"]]}}
    want = I.keys_from_spec(spec)
    assert want["56"] == {60, 61, 62, 63, 64, 66, 70} and 36 in want["drums"] and want["drums"] >= set(I.DRUM_KEYS)
    if not (__import__("shutil").which("fluidsynth") and _MSG.exists()):
        pytest.skip("fluidsynth or MuseScore_General.sf2 missing")
    meta = I.write(tmp_path / "m", _MSG, {"56": {60, 72}})  # default: real .mp3 files (public builds)
    assert meta["format"] == "mp3" and (tmp_path / "m" / "56" / "60.mp3").stat().st_size > 1000
    assert not list((tmp_path / "m").rglob("56/*.js")) and '"format": "mp3"' in (tmp_path / "m" / "index.js").read_text()
    meta = I.write(tmp_path / "s", _MSG, {"56": {60, 72}}, fmt="js")  # opt-in: pages opened from disk
    assert meta["programs"] == {"56": [60, 72]} and meta["renderer"].startswith("fluidsynth ")
    js = (tmp_path / "s" / "56" / "60.js").read_text()
    assert js.startswith('(window.__studioSamples=window.__studioSamples||{})["56/60"]="data:audio/mpeg;base64,"+[')
    assert not re.search(r"[A-Za-z0-9+/]{13,}", js.split("base64,", 1)[1])  # no token-length run survives
    b64 = "".join(re.findall(r'"([A-Za-z0-9+/=]{1,12})"', js.split("+[", 1)[1]))
    assert __import__("base64").b64decode(b64)[:3] in (b"ID3", b"\xff\xfb"[:3]) or len(b64) > 100
    assert (tmp_path / "s" / "index.js").read_text().startswith("window.__studioSampleIndex=")


def test_a_bar_with_nothing_in_a_staff_is_engraved_with_a_whole_bar_rest():
    """Design QA E4 / S7 (2026-11-25): a model sample's staff had bars with no notes and no rests and read as broken.
    The engraver fills such a bar with a whole-bar rest, in the score and on the card; the sound does not change."""
    from studio.engrave import _toolkit, clean, fill_empty_bars

    mei = ('<mei xmlns="http://www.music-encoding.org/ns/mei" meiversion="5.0"><music><body><mdiv><score><scoreDef><staffGrp>'
           '<staffDef n="1" lines="5" clef.shape="G" clef.line="2" meter.count="4" meter.unit="4"/>'
           '<staffDef n="2" lines="5" clef.shape="F" clef.line="4" meter.count="4" meter.unit="4"/></staffGrp></scoreDef><section>'
           '<measure n="1"><staff n="1"><layer n="1"><note pname="c" oct="5" dur="1"/></layer></staff>'
           '<staff n="2"><layer n="1"><note pname="c" oct="3" dur="1"/></layer></staff></measure>'
           '<measure n="2"><staff n="1"><layer n="1"><note pname="d" oct="5" dur="1"/></layer></staff>'
           '<staff n="2"><layer n="1"><space dur="1"/></layer></staff></measure>'
           '<measure n="3"><staff n="1"><layer n="1"><note pname="e" oct="5" dur="1"/></layer></staff></measure>'
           '</section></score></mdiv></body></music></mei>')
    filled, n = fill_empty_bars(mei)
    assert n == 2  # bar 2 holds only a space; bar 3 has no staff 2 at all
    assert filled.count("mRest") == 2 and fill_empty_bars(filled)[1] == 0
    from studio.load import Source
    before = engrave(Source(mei, "mei", "mei", None))
    assert before.svg.count('data-class="mRest"') == 2  # the engraver fills them on the page
    assert "mRest" in before.incipit  # and on the card
    assert len(before.notes) == 4 and len(before.audio_notes) == 4  # the sound is the four notes, as written
    tk = _toolkit("Leipzig", 2200, 40, 1.0)
    tk.loadData(clean(Source(mei, "mei", "mei", None)).data)
    assert fill_empty_bars(tk.getMEI())[1] == 2  # what Verovio reads back from the file is filled the same way


def test_the_public_build_stops_when_an_input_git_does_not_carry_is_missing(tmp_path, monkeypatch):
    """Director 2026-11-25: an archive build with no sources/ ran to the end without the showcase's downloaded scores.
    Every input git does not carry is checked first; a missing one stops the build with its path and how to get it."""
    from studio import site as S

    root = tmp_path / "studio"
    (root / "showcase").mkdir(parents=True)
    (root / "showcase" / "showcase.jsonl").write_text(json.dumps({"id": "sousa", "path": "../sources/raw/sousa/stars.ly"}) + "\n")
    need = S.required_inputs(tmp_path / "atlas", tmp_path / "train.jsonl", tmp_path / "eval", tmp_path / "run",
                             story=False, thumbs=True, root=root)
    with pytest.raises(SystemExit) as e:
        S.check_inputs(need)
    msg = str(e.value)
    assert "required inputs are missing" in msg and "sources/raw/sousa/stars.ly" in msg and "showcase record sousa" in msg
    assert ".cache/mei" in msg and "train.jsonl" in msg and "npm ci" in msg
    # and the build itself stops before it writes anything
    monkeypatch.setattr(S, "SHOWCASE", root / "showcase")
    out = tmp_path / "out"
    with pytest.raises(SystemExit):
        S.build(out, tmp_path / "atlas", train=tmp_path / "train.jsonl", eval_src=tmp_path / "eval",
                samples_run=tmp_path / "run", story=False)
    assert not out.exists()


def test_a_tree_outside_its_own_repository_stamps_git_unknown_never_a_parents_sha(tmp_path):
    """Director 2026-11-25: an archive build (no .git of its own) inside another repository stamped that repository's
    sha. studio/ must be studio/ of the repository that tracks it; otherwise git is "unknown" and git_clean False."""
    import subprocess

    from studio import site as S

    def git(*a, cwd):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=cwd, check=True, capture_output=True)

    parent = tmp_path / "other"
    (parent / "archive" / "studio" / "src" / "studio").mkdir(parents=True)
    (parent / "archive" / "studio" / "src" / "studio" / "site.py").write_text("# copy\n")
    git("init", "-q", cwd=parent); git("add", "-A", cwd=parent); git("commit", "-qm", "x", cwd=parent)
    stray = parent / "archive" / "studio"  # inside a repository, but not as its studio/
    assert S._git_sha(stray) == "unknown" and S._git_clean(stray) is False
    plain = tmp_path / "plain" / "studio"  # no repository at all
    plain.mkdir(parents=True)
    assert S._git_sha(plain) == "unknown" and S._git_clean(plain) is False
    own = tmp_path / "repo"
    (own / "studio" / "src" / "studio").mkdir(parents=True)
    (own / "studio" / "src" / "studio" / "site.py").write_text("# code\n")
    git("init", "-q", cwd=own); git("add", "-A", cwd=own); git("commit", "-qm", "x", cwd=own)
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=own, capture_output=True, text=True).stdout.strip()
    assert S._git_sha(own / "studio") == sha and S._git_clean(own / "studio") is True


def test_phase_one_samples_follow_the_reports_list_a_and_refuse_a_list_from_another_run(tmp_path):
    """Director 2026-11-25 (prereg Amendment 2): the pages show the final report's list (a), in its order (the run's
    first ten by sample_id included pieces the analysis excludes); a report whose list names other samples is refused."""
    from studio import site as S

    run = tmp_path / "gen-v1.4.2-main1909-A-s0"
    (run / "samples").mkdir(parents=True)
    ids = [f"A-ts0-step788-uncond-t1-k0-p1-m0-s1000{k:02d}" for k in range(20)]
    (run / "samples" / "index.jsonl").write_text("".join(json.dumps({"sample_id": s, "file": f"{s}.abc"}) + "\n" for s in ids))
    pick = [ids[k] for k in (4, 5, 6, 11, 12, 15, 2, 19, 8, 9)]  # the report's order, not sorted
    rep = tmp_path / "report"
    rep.mkdir()
    rows = [{"sample_id": s, "path": str(run / "samples" / f"{s}.abc"), "cooccurrence_count": 3} for s in pick]
    (rep / "report.json").write_text(json.dumps({"examples": {"arms": {"A": {"first_by_id": rows, "top_cooccurrence": []}}}}))
    recs = S.phase_one_records(run / "samples", report=rep)
    assert [r["sample_id"] for r in recs] == pick and recs[0]["title"] == i18n.t("site.phase_one.sample_title", k=1, n=10)
    assert all("cooccurrence_count" not in r for r in recs)  # nothing a detector scored reaches a record
    rows[3] = dict(rows[3], path="/x/gen-v1.4.2-main1909-A-s1/samples/a.abc")
    (rep / "report.json").write_text(json.dumps({"examples": {"arms": {"A": {"first_by_id": rows}}}}))
    with pytest.raises(SystemExit, match="names samples not in"):
        S.phase_one_records(run / "samples", report=rep)
