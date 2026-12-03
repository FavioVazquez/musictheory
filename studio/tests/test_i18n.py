"""The catalogue (owner 2026-11-28: every published page in English and Spanish): it loads, every key a page's code asks
for exists in English, the content namespaces match the content files they come from, and the pseudo-language marks
every run of text."""
import json
import re
from pathlib import Path

from studio import i18n

SRC = Path(i18n.__file__).resolve().parent
CODE = sorted([*SRC.glob("*.py"), *(SRC / "web").glob("*.js"), *(SRC / "web" / "modules").glob("*.js")])
USE = re.compile(r"""(?<![\w.])(?:T|t|MT_I18N\.t)\(\s*(['"])([a-z_]+\.[A-Za-z0-9_.\-]+)\1""")


def test_the_catalogue_loads_with_one_namespace_per_file():
    cat = i18n.catalog("en")
    assert cat, "no English catalogue"
    for k in cat:
        assert re.fullmatch(r"[a-z_]+\.[A-Za-z0-9_.\-]+", k), k


def test_every_key_the_code_asks_for_has_english_text():
    cat = i18n.catalog("en")
    missing = sorted({f"{f.name}: {m.group(2)}" for f in CODE for m in USE.finditer(f.read_text(encoding="utf-8"))
                      if m.group(2) not in cat})
    assert not missing, missing[:20]


def test_content_namespaces_match_their_files():
    for ns in i18n.CONTENT:
        f = i18n.DIR / "en" / f"{ns}.json"
        assert f.exists(), f"{f.name} missing: run tools/i18n_bundle.py content"
        assert json.loads(f.read_text(encoding="utf-8")) == i18n.content_keys(ns), f"{f.name} drifted from {i18n.CONTENT[ns][0]}: run tools/i18n_bundle.py content"


def test_localize_in_english_is_the_data_itself_and_puts_every_text_back():
    for ns in i18n.CONTENT:
        recs = i18n._records(ns)
        data = recs if i18n.CONTENT[ns][2] else recs[0]
        assert i18n.localize(ns, data, "en") is data
        xx = i18n.localize(ns, data, "xx")
        keys = i18n.content_keys(ns, xx)
        assert keys and all(v.startswith("⟦") or v.startswith("<") for v in keys.values()), ns


def test_placeholders_are_well_formed():
    for k, v in i18n.catalog("en").items():
        assert v.count("{") == v.count("}"), k


def test_pseudo_marks_every_run_of_text():
    assert i18n.pseudo("Score <em>not</em> shown: {n} bars") == "⟦Score ⟧<em>⟦not⟧</em>⟦ shown: {n} bars⟧"
    assert i18n.t("c_home.heading", "xx").startswith("⟦")


def test_quoted_namespaces_match_the_files_they_quote():
    import pytest
    from studio.site import STORY_REPORTS
    # q_story quotes the phase-one evaluation reports, which live only on the build box (site.STORY_REPORTS); without
    # them the quoted texts are a subset and the file would read as drifted (the public repository, director 2026-12-03)
    if not all((d / "report.json").exists() for d in STORY_REPORTS.values()):
        pytest.skip("q_story needs the box-only evaluation reports (site.STORY_REPORTS)")
    for ns in i18n.QUOTED:
        f = i18n.DIR / "en" / f"{ns}.json"
        assert f.exists(), f"{f.name} missing: run tools/i18n_bundle.py content"
        assert json.loads(f.read_text(encoding="utf-8")) == i18n.quoted_keys(ns), f"{f.name} drifted: run tools/i18n_bundle.py content"


def test_a_quote_is_the_source_in_english_and_a_changed_source_fails_in_another_language():
    import pytest
    assert i18n.quote("c_home.heading", "anything", "en") == "anything"
    assert i18n.quote("c_home.heading", i18n.t("c_home.heading"), "xx").startswith("⟦")
    with pytest.raises(i18n.StaleQuote):
        i18n.quote("c_home.heading", "a changed source", "xx")


TN = re.compile(r"""(?<![\w.])(?:MT_I18N\.tn|tn)\(\s*(['"])([a-z_]+\.[A-Za-z0-9_.\-]+)\1""")
# counts followed by a plural noun that are never 1, reviewed 2026-11-28 (director: "1 composers" on phase-one): the
# corpus and its collections (thousands, hundreds), tags, pool totals, a year error in decimals
ALWAYS_PLURAL = {
    "atlas.bar.question", "atlas.head.count", "atlas.map.canvas_aria", "atlas.facet.all_tags", "atlas.lean.chorales",
    "atlas.lean.chorales_by", "atlas.lean.rags", "atlas.lean.rags_by", "atlas.lean.ryan", "atlas.lean.tasso",
    "experiment.q.stars_aria", "app.story.c5.note_baseline", "app.story.c5.note_pools", "app.story.c5.title_n",
    "app.story.judge.mae", "app.story.lin.w", "app.story.c3.hist_cut", "app.story.c2.categories",
    "app.results.f2.caption", "atlas.timeline.lede", "experiment.foot.sources", "experiment.wrote.licence_note",
}
COUNT_NOUN = re.compile(r"\{(?:n|count|ready|pending|total|k|b)\} (?!of\b|more\b|in\b|by\b|not\b|min\b|h\b|k\b|set\b|chosen\b)[a-z]+s\b")


def test_every_plural_the_code_picks_has_both_forms():
    cat = i18n.catalog("en")
    uses = {(f.name, m.group(2)) for f in CODE for m in TN.finditer(f.read_text(encoding="utf-8"))}
    assert uses, "no tn() use found"
    missing = sorted(f"{f}: {k}.{form}" for f, k in uses for form in ("one", "other") if f"{k}.{form}" not in cat)
    assert not missing, missing
    for k in {k for _, k in uses}:
        assert "{n}" not in cat[k + ".one"] or i18n.tn(k, 1, "en", decade=1900, run="r").count("1") >= 1


def test_no_count_is_followed_by_a_fixed_plural_unless_it_is_never_one():
    cat = i18n.catalog("en")
    bad = sorted(k for k, v in cat.items() if COUNT_NOUN.search(v) and not k.endswith((".one", ".other"))
                 and k not in ALWAYS_PLURAL and not k.startswith(("c_", "q_")))
    assert not bad, bad


def test_a_singular_reads_singular():
    assert i18n.tn("home.footer.ready", 1) == "1 page ready" and i18n.tn("home.footer.ready", 2) == "2 pages ready"
    assert i18n.tn("app.gallery.stat.composers", 1) == "composer" and i18n.tn("app.gallery.stat.composers", 0) == "composers"


def test_every_language_has_every_key_with_the_same_placeholders_and_tags():
    """Q-I18N (keys): the Spanish catalogue holds every English key, none extra, each with the English text's
    placeholders and inline tags (a page in Spanish never falls back to English for want of a key)."""
    en = i18n.catalog("en")
    for lang in i18n.LANGS:
        if lang == "en":
            continue
        cat = i18n.catalog(lang)
        assert set(cat) == set(en), (lang, sorted(set(en) ^ set(cat))[:10])
        ph = re.compile(r"\{\w+\}")
        bad = [k for k in en if not i18n.placeholders_agree(k, en[k], cat[k])
               or [m.split()[0] for m in i18n._TAG.findall(en[k])] != [m.split()[0] for m in i18n._TAG.findall(cat[k])]]
        assert not bad, (lang, bad[:10])
