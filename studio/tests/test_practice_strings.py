"""The reading-practice strings (handoff/plans/practice-interfaces.md section 5): src/studio/i18n/{en,es,context}/
practice.json, the same keys in all three; every level id of the interface (section 2, the deep-link ids of section 6)
with its name and one-line description; the 15 major and 15 minor key names by fifths (-7..7); placeholders and
inline tags kept in Spanish; no empty text; and the namespace loaded into the catalogue the pages read."""
import json
import re

import pytest

from studio import i18n

NS = "practice"
FILES = {lang: i18n.DIR / lang / f"{NS}.json" for lang in ("en", "es", "context")}
# the interface's level ids, written out by hand (practice-interfaces.md section 2); they never change once shipped
LEVEL_IDS = ([f"treble-N{i}" for i in range(1, 6)] + [f"bass-N{i}" for i in range(1, 6)]
             + [f"grand-N{i}" for i in range(1, 4)] + [f"keys-K{i}" for i in range(1, 5)]
             + [f"rhythm-R{i}" for i in range(1, 8)])
MODES = ("notes", "keys", "rhythm")
PH = re.compile(r"\{\w+\}")
# the sign characters the site writes (modules.note.*): never "#" or "b" for sharp and flat
MAJOR = {-7: "C♭", -6: "G♭", -5: "D♭", -4: "A♭", -3: "E♭", -2: "B♭", -1: "F", 0: "C", 1: "G", 2: "D", 3: "A", 4: "E",
         5: "B", 6: "F♯", 7: "C♯"}
MINOR = {-7: "A♭", -6: "E♭", -5: "B♭", -4: "F", -3: "C", -2: "G", -1: "D", 0: "A", 1: "E", 2: "B", 3: "F♯", 4: "C♯",
         5: "G♯", 6: "D♯", 7: "A♯"}
SOLFEGE = {"C": "Do", "D": "Re", "E": "Mi", "F": "Fa", "G": "Sol", "A": "La", "B": "Si"}


def load(lang):
    f = FILES[lang]
    assert f.exists(), f"{f} missing"
    return {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if not k.startswith("_")}


def test_the_three_files_exist_with_the_same_keys():
    en, es, ctx = load("en"), load("es"), load("context")
    assert en, "no English practice strings"
    assert set(en) == set(es), sorted(set(en) ^ set(es))[:10]
    assert set(en) == set(ctx), sorted(set(en) ^ set(ctx))[:10]
    assert all(k.startswith(NS + ".") for k in en), [k for k in en if not k.startswith(NS + ".")][:5]


def test_every_level_has_a_name_and_a_description():
    en = load("en")
    missing = [k for lid in LEVEL_IDS for k in (f"practice.level.{lid}", f"practice.level.{lid}.describe") if k not in en]
    assert not missing, missing


def test_every_mode_has_a_name_and_a_description():
    en = load("en")
    missing = [k for m in MODES for k in (f"practice.mode.{m}", f"practice.mode.{m}.describe") if k not in en]
    assert not missing, missing


def test_all_30_key_names_exist_and_name_the_right_key():
    en, es = load("en"), load("es")
    for fifths in range(-7, 8):
        for mode, table, es_word in (("major", MAJOR, "mayor"), ("minor", MINOR, "menor")):
            k = f"practice.key.{fifths}.{mode}"
            assert k in en and k in es, k
            tonic = table[fifths]
            assert en[k] == f"{tonic} {mode}", (k, en[k])
            assert es[k] == f"{SOLFEGE[tonic[0]]}{tonic[1:]} {es_word}", (k, es[k])


def test_the_buttons_feedback_counts_and_rhythm_lines_the_interface_names_exist():
    en = load("en")
    need = {
        "practice.title": None,
        "practice.btn.next": None, "practice.btn.show_answer": None, "practice.btn.reset": None,
        "practice.btn.midi": None, "practice.btn.hear": None, "practice.btn.start": None, "practice.btn.tap": None,
        "practice.speed.off": None, "practice.speed.secs": {"secs"},
        "practice.fb.right": {"name"}, "practice.fb.wrong": {"right", "yours"}, "practice.fb.mix": set(),
        "practice.count.right": {"right", "n"}, "practice.count.streak": {"n"}, "practice.count.best": {"n"},
        "practice.ready": set(), "practice.count.named.other": {"right", "n"}, "practice.count.named.one": None,
        "practice.hear.mode": None, "practice.hear.describe": None, "practice.staff_aria": set(),
        "practice.rhythm.count_in": None, "practice.rhythm.go": None, "practice.rhythm.on_time": None,
        "practice.rhythm.early": {"ms"}, "practice.rhythm.late": {"ms"}, "practice.rhythm.missed": None,
        "practice.rhythm.extra": None, "practice.latency.prompt": None, "practice.latency.skipped": None,
        "practice.latency.result": {"ms"},
        "practice.names.letters": None, "practice.names.solfege": None, "practice.names.use_letters": None,
        # the answer rows of practice-input.js (interface section 4)
        "practice.answer.letters": set(), "practice.answer.piano": set(), "practice.answer.keys": set(),
        "practice.acc.group": set(), "practice.acc.flat": set(), "practice.acc.natural": set(),
        "practice.acc.sharp": set(),
    }
    missing = [k for k in need if k not in en]
    assert not missing, missing
    wrong_ph = [k for k, ph in need.items() if ph is not None and set(PH.findall(en[k])) != {"{%s}" % p for p in ph}]
    assert not wrong_ph, wrong_ph
    assert en["practice.staff_aria"] == "Note to read"  # the accessible name never gives the answer


def test_placeholders_and_tags_match_and_no_text_is_empty():
    en, es, ctx = load("en"), load("es"), load("context")
    bad = [k for k in en if not i18n.placeholders_agree(k, en[k], es[k])
           or [m.split()[0] for m in i18n._TAG.findall(en[k])] != [m.split()[0] for m in i18n._TAG.findall(es[k])]]
    assert not bad, bad[:10]
    empty = [(lang, k) for lang, d in (("en", en), ("es", es), ("context", ctx)) for k, v in d.items()
             if not isinstance(v, str) or not v.strip()]
    assert not empty, empty[:10]


def test_every_context_line_gives_a_length_limit_or_says_it_is_read_aloud():
    ctx = load("context")
    vague = [k for k, v in ctx.items() if not re.search(r"max ~?\d+|screen reader|screen-reader|aria", v, re.I)]
    assert not vague, vague[:10]


def test_plurals_come_in_pairs():
    en = load("en")
    bases = {k.rsplit(".", 1)[0] for k in en if k.endswith((".one", ".other"))}
    missing = [f"{b}.{f}" for b in bases for f in ("one", "other") if f"{b}.{f}" not in en]
    assert not missing, missing


@pytest.mark.parametrize("lang", ["en", "es"])
def test_the_catalogue_the_pages_read_holds_the_namespace(lang):
    i18n.catalog.cache_clear()
    cat, mine = i18n.catalog(lang), load(lang)
    assert all(cat.get(k) == v for k, v in mine.items())
    assert i18n.tn("practice.count.named", 20, lang, right=18).count("18") == 1
