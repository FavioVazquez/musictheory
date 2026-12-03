"""The codes app.js names in the page's words (its CODES table: prompt categories, classifier kinds, a sample's detail
fields, reverbs; design's gate on d9b2a59 found "Clasificador Sequence" and raw kind chips on the Spanish pages): every
listed code has a text in every language, and every catalogue key under those groups is listed (a key no code reaches
would never show)."""
import json
import re
from pathlib import Path

from studio import i18n

APP = Path(i18n.__file__).resolve().parent / "web" / "app.js"


def codes() -> dict[str, list[str]]:
    src = APP.read_text(encoding="utf-8")
    block = re.search(r"const CODES = \{(.*?)\n\};", src, re.S)
    assert block, "app.js has no CODES table"
    out = {}
    for m in re.finditer(r"'([a-z_.]+)':\s*\[([^\]]*)\]", block.group(1)):
        out[m.group(1)] = re.findall(r"'([^']+)'", m.group(2))
    assert out, "CODES is empty"
    return out


def test_every_listed_code_has_a_text_in_every_language():
    missing = [f"{lang}: {g}.{c}" for lang in i18n.LANGS for g, cs in codes().items() for c in cs
               if f"{g}.{c}" not in i18n.catalog(lang)]
    assert not missing, missing


def test_every_key_under_a_code_group_is_listed():
    groups = codes()
    listed = {f"{g}.{c}" for g, cs in groups.items() for c in cs}
    stray = [k for k in i18n.catalog("en") for g in groups if k.startswith(g + ".") and k not in listed
             and not any(k.startswith(o + ".") for o in groups if o != g and o.startswith(g + "."))]
    assert not stray, stray


def test_english_shows_what_the_page_showed_before_the_codes_were_named():
    # English keeps the record's own words (a detail field, a boolean, a reverb, a classifier kind) or, for the
    # story's prompt categories, the code with " / " for "_" as the chips showed it
    en = i18n.catalog("en")
    for g, cs in codes().items():
        for c in cs:
            want = c.replace("_", " / ") if g == "app.story.category" else c
            assert en[f"{g}.{c}"] == want, (g, c, en[f"{g}.{c}"])


def test_the_context_notes_cover_the_new_keys():
    notes = json.loads((Path(i18n.__file__).resolve().parent / "i18n" / "context" / "app.json").read_text(encoding="utf-8"))
    missing = [f"{g}.{c}" for g, cs in codes().items() for c in cs if f"{g}.{c}" not in notes]
    assert not missing, missing
