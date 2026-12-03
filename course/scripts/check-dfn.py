"""Q-DFN (course lane, 2026-12-01; director: a unit test for the score-word links): the first-use patterns in
src/course/dfn.py (A_PATTERNS) link a score word only in its musical sense, in English and Spanish, and a chapter's own
glossary term wins the lookup on its page (glossary.own_index).

- Each pattern runs through dfn.apply on a one-paragraph page, with an index that holds the word's key, so the test
  goes through the same code a chapter does: every MUSICAL string gets one link (data-gl=ID), every TRAP string none.
  The Spanish traps are i18n-es's (i18n/course/dfn-es-patterns-2026-12-01.md); the English ones are the survey's.
- own_index: in Spanish, ch 0's "clave" resolves to the clef (its own term) and ch 13's "Clave" to the Cuban rhythm.

    .venv/bin/python -I scripts/check-dfn.py      (from course/)      exit 1 on a finding
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # runs with python -I too
from course import dfn, glossary  # noqa: E402

EN = {  # index key: ([musical uses], [everyday uses that must stay plain])
    "staff": (["the lower staff, the left hand", "a piano score has two staves"], ["Lully beat time with a long staff"]),
    "clef": (["each starts with a clef"], ["The Clef Club and Carnegie Hall"]),
    "bar line": (["the accent falls across the bar line"], []),
    "time signature": (["the time signature says"], []),
    "key signature": (["one more flat in the key signature"], []),
    "sharp": (["the same top note, G sharp", "differ by one sharp", "two sharps"], ["a sharp attack"]),
    "flat": (["from E-flat to A-flat", "one more flat in", "changes to five flats"],
             ["recorded on a flat disc", "flat discs soon replaced", "adds the flat seventh"]),
    "dot": (["its dotted rhythm come back", "a dotted eighth note"], ["a dotted line"]),
    "triplet": (["closer to a triplet", "octave G's in triplets"], []),
    "tie": (["sixteenth notes tied across the beat", "The tresillo ties the sixteenth"],
            ["a short theme tied to a character", "the thread that ties the places together", "black bow tie"]),
    "slur": (["a slur over the notes"], []),
}
ES = {
    "pentagrama": (["el pentagrama de abajo"], []),
    "id:clef": (["la clave de sol arriba", "una clave de fa"], ["obras clave", "la clave cubana", "las claves"]),
    "barra de compás": (["cerrado por una barra de compás"], ["una barra"]),
    "indicación de compás": (["la indicación de compás dice"], ["una indicación"]),
    "armadura": (["una armadura de dos sostenidos"], []),
    "sostenido": (["la misma nota aguda, sol sostenido", "dos sostenidos"], ["acordes sostenidos"]),
    "bemol": (["en la bemol mayor", "cinco bemoles"], ["tiene sus bemoles"]),
    "puntillo": (["una corchea con puntillo"], []),
    "tres notas en el tiempo de dos": (["en tresillos desde el primer compás", "más cerca de un tresillo"],
                                       ["el tresillo 3+3+2", "el tresillo cubano"]),
    "ligadura de prolongación": (["semicorcheas ligadas a través del pulso"], ["ligado a un personaje", "Muy suave y ligado"]),
    "ligadura de expresión": (["una ligadura de expresión"], []),
}

bad = n = 0


def page(text):
    return f"<html><body><main><p>{text}</p></main></body></html>"


def check(lang, table):
    global bad, n
    pats = dict(dfn.A_PATTERNS[lang])
    for key, (good, traps) in table.items():
        if key not in pats:
            print(f"FAIL {lang} {key}: no pattern"); bad += 1; continue
        gid = key[3:] if key.startswith("id:") else key.replace(" ", "-")
        index = {key: (gid, "definition")} if not key.startswith("id:") else {"x": (gid, "definition")}
        for s in good + traps:
            n += 1
            out = dfn.apply(page(s), index, "../glossary/", lang)[0]
            hit = f'data-gl="{gid}"' in out
            want = s in good
            if hit != want:
                bad += 1
                print(f"FAIL {lang} {key}: {'no link on' if want else 'a link on'} {s!r}")
    # a pattern from another language never runs: only this language's list is applied (dfn.apply's lang)


check("en", EN)
check("es", ES)

# an id with no key of its own (ES: "clave" is the Cuban rhythm's): "clave de sol" still links the clef, from the glossary
for lang, text, gid in [("es", "una melodía en clave de sol", "clef")]:
    n += 1
    out = dfn.apply(page(text), {}, "../glossary/", lang)[0]
    if f'data-gl="{gid}"' not in out:
        bad += 1
        print(f"FAIL {lang} id:{gid} with no key in the index: no link on {text!r}")

# own_index: the chapter's own term first (Spanish "clave": the clef in ch 0, the Cuban rhythm in ch 13)
for lang, slug, word, want in [("es", "how-to-listen", "clave", "clef"), ("es", "what-came-after", "clave", "clave"),
                               ("en", "how-to-listen", "clef", "clef")]:
    n += 1
    idx = glossary.dfn_index(lang, None)
    merged = {**idx, **glossary.own_index(lang, slug, idx)}
    got = (merged.get(word) or ("",))[0]
    if got != want:
        bad += 1
        print(f"FAIL own_index {lang} {slug}: {word!r} -> {got!r}, not {want!r} (site index alone: {(idx.get(word) or ('',))[0]!r})")

print(f"{'ok  ' if not bad else 'FAIL'} Q-DFN: {n} case(s), {bad} finding(s)")
sys.exit(1 if bad else 0)
