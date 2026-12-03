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
print(f"{'ok  ' if not bad else 'FAIL'} Q-EXSTR: {n} string(s), {bad} finding(s)")
sys.exit(1 if bad else 0)
