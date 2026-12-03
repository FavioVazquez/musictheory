"""Try the course-wide glossary page: writes $TMPDIR/gl-try/{en,es}/glossary/index.html, prints the counts, and checks
every id is unique and present in both languages.
Usage (from course/): .venv/bin/python -I scripts/try-glossary.py
"""
import os
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(COURSE / "src"))

from course import glossary  # noqa: E402

root = Path(os.environ.get("TMPDIR") or "/tmp") / "gl-try"
ids = {}
for lang in ("en", "es"):
    ts = glossary.terms(lang)
    ids[lang] = [e["id"] for e in ts]
    assert len(ids[lang]) == len(set(ids[lang])), f"{lang}: duplicate ids"
    assert all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", i) for i in ids[lang]), f"{lang}: an id is not an ASCII slug"
    p = glossary.write_page(root / lang, lang)
    page = p.read_text()
    on_page = re.findall(r'<dt id="([^"]+)"', page)
    assert on_page == ids[lang], f"{lang}: the page's <dt> ids differ from terms()"
    assert "{{" not in page, f"{lang}: unfilled template field"
    n_ch = sum(1 for e in ts if e["source"] == "chapter")
    n_add = len(ts) - n_ch
    idx, clashes = glossary.index_with_collisions(lang)
    print(f"{lang}: {len(ts)} terms ({n_ch} from chapters, {n_add} additions), dfn_index {len(idx)} keys -> {p}")
    missing = [e["term"] for e in ts if e["untranslated"]]
    if lang != "en":
        print(f"  {lang}: {len(missing)} terms still in English: {missing}")
    for k, kept, dropped in clashes:
        print(f"  {lang}: dfn_index key {k!r} claimed by {kept} and {dropped}; kept {kept}")
assert set(ids["en"]) == set(ids["es"]), f"ids differ: {set(ids['en']) ^ set(ids['es'])}"
print("ok: every id unique and in both languages")
