"""Q-EXSTR (course lane, 2026-12-01; i18n-es b2372e0, director): the score-in-place excerpt's words fit the bars it
names, in English and Spanish: one bar ("bar 16", "Play this bar" / "compás 16", "Reproducir este compás"), a range
("bars 5–8" / "compases 5–8"), a pickup counted from bar 1 ("bars 0–8" reads "bars 1–8"), and no bars known (no bar part at all: never "bars , scrolls" / "compases , se").
Every ES Play button says "Reproducir" ("Escuchar" is the site's door name).

    .venv/bin/python -I scripts/check-excerpt.py      (from course/)      exit 1 on a finding
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from course import excerpt  # noqa: E402

CASES = [
    ("en", (16, 16), {"play": "Play this bar", "aria": "Score excerpt, bar 16, scrolls sideways",
                      "label": "Score excerpt, bar 16", "more": "Bar 16 · more in the full score below ↓"}),
    ("en", (5, 8), {"play": "Play these bars", "aria": "Score excerpt, bars 5–8, scrolls sideways",
                    "label": "Score excerpt, bars 5–8", "more": "Bars 5–8 · more in the full score below ↓"}),
    ("en", None, {"play": "Play these bars", "aria": "Score excerpt, scrolls sideways", "label": "Score excerpt",
                  "more": "More in the full score below ↓"}),
    ("es", (16, 16), {"play": "Reproducir este compás", "aria": "Fragmento de la partitura, compás 16, se desplaza a los lados",
                      "label": "Fragmento de la partitura, compás 16", "more": "Compás 16 · más en la partitura completa, abajo ↓"}),
    ("es", (5, 8), {"play": "Reproducir estos compases",
                    "aria": "Fragmento de la partitura, compases 5–8, se desplaza a los lados",
                    "label": "Fragmento de la partitura, compases 5–8",
                    "more": "Compases 5–8 · más en la partitura completa, abajo ↓"}),
    ("es", None, {"play": "Reproducir estos compases", "aria": "Fragmento de la partitura, se desplaza a los lados",
                  "label": "Fragmento de la partitura", "more": "Más en la partitura completa, abajo ↓"}),
]
CASES += [      # a pickup (bar 0): the words count from bar 1
    ("en", (0, 8), {"more": "Bars 1–8 · more in the full score below ↓", "label": "Score excerpt, bars 1–8"}),
    ("es", (0, 8), {"more": "Compases 1–8 · más en la partitura completa, abajo ↓", "label": "Fragmento de la partitura, compases 1–8"}),
    ("en", (0, 0), {"play": "Play this bar", "label": "Score excerpt, bar 1"}),
    ("es", (0, 1), {"play": "Reproducir este compás", "label": "Fragmento de la partitura, compás 1"}),
]
bad = n = 0
for lang, bars, want in CASES:
    got = excerpt.strings(bars, lang)
    for k, v in want.items():
        n += 1
        if got.get(k) != v:
            bad += 1
            print(f"FAIL {lang} {bars} {k}: {got.get(k)!r}, not {v!r}")
    for k, v in got.items():      # no empty bar part, no stray placeholder
        if " , " in v or "{" in v:
            bad += 1
            print(f"FAIL {lang} {bars} {k}: {v!r} has an empty part or a placeholder")
# at:N and at:A-B (week 1, design SHIP P2-1: L6 v16's "the long wedges ... under bars 10 to 16" kept only bar 10's system,
# the diminuendo in bars 14-16 outside the box): a sign target shows the system holding bar N, or every system holding bars
# A to B (within the cap); the token reads both forms
def _sys(y0, ms, kinds=()):
    return {"y0": y0, "y1": y0 + 200, "measures": ms, "notes": set(), "kinds": set(kinds), "kind_y": {}}
INFO = {"w": 880, "h": 2000, "suffix": "", "jumps": {},
        "systems": [_sys(0, ["m1", "m2", "m3"], ["hairpin"]), _sys(220, ["m4", "m5", "m6"], ["hairpin"]), _sys(440, ["m7", "m8"], ["hairpin"])]}
LAB = {f"m{i}": str(i) for i in range(1, 9)}
for at, keep in (("2", [0]), ("5", [1]), ("2-5", [0, 1]), ("4-6", [1]), ("2-8", [0, 1])):
    n += 1
    got = (excerpt.choose(INFO, "hairpin", LAB, at) or {}).get("keep")
    if got != keep:
        bad += 1
        print(f"FAIL choose at:{at}: keeps systems {got}, not {keep}")
for tok, want in (("at:10", ("10", None)), ("at:10-16", ("10", "16")), ("at:x", None), ("at:10-", None)):
    n += 1
    m = excerpt.AT_RE.match(tok) if hasattr(excerpt, "AT_RE") else None
    got = (m.group(1), m.group(2)) if m else None
    if got != want:
        bad += 1
        print(f"FAIL token {tok}: read as {got}, not {want}")
print(f"{'ok  ' if not bad else 'FAIL'} Q-EXSTR: {n} string(s) and case(s), {bad} finding(s)")
sys.exit(1 if bad else 0)
