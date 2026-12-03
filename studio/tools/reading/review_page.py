"""A review page for design's gate on the Reading music work (2026-11-29): every Reading piece as a listening guide
with the features the reading lane's spec gives it, in English and Spanish, from the engravings in out/reading/.

    uv run python -I tools/reading/review_page.py        # writes out/reading/review/{en,es}/index.html

The texts here are placeholders for the review (the lessons are the reading lane's); the highlight buttons are the
page buttons a lesson carries (data-sm-highlight="ID TYPE")."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from studio import modules as MO

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "out" / "reading"
OUT = R / "review"
COURSE = Path("<repo>/course/out/how-to-listen/media/bach-prelude.mp3")
GUREVICH = ROOT / "sources/raw/reading/gurevich-op64-2.flac"

PIECES = [  # id, title, composer, audio ("render" or a recording), reading, quiz, highlight buttons
    ("k265-theme", "Ah vous dirai-je, Maman, K. 265: theme", "W. A. Mozart", "render", {"names": True, "tap": "render"}, None, ["staff:1", "bars:1-4", "clef", "repeat"]),
    ("ode-theme", "Ode to Joy (Symphony No. 9, finale): theme", "L. van Beethoven", "render", {"names": True, "tap": "render"}, None, ["clef", "bars:1-4", "timesig"]),
    ("bwv846", "Prelude in C, BWV 846", "J. S. Bach", "record", {"names": True, "tap": "record", "slow": True},
     {"kind": "tap_along", "staff": 2, "bars": [1, 4]}, ["staff:2", "clef", "fermata", "bars:1-4"]),
    ("sym5-opening", "Symphony No. 5, I: bars 1-24", "L. van Beethoven", "render", {"tap": "render"},
     {"kind": "tap_along", "staff": 8, "bars": [1, 5]}, ["rest", "tie", "fermata", "timesig", "keysig", "staff:8"]),
    ("fur-elise", "Für Elise, WoO 59: to bar 24", "L. van Beethoven", "render", {"names": True, "tap": "render", "slow": True}, None, ["accidental", "keysig", "timesig", "repeat"]),
    ("waltz-op64-2", "Waltz in C-sharp minor, Op. 64 No. 2", "F. Chopin", "record", {"names": True, "tap": "record", "slow": True},
     {"kind": "tap_along", "staff": 2, "bars": [1, 4]}, ["keysig", "accidental", "dynamic", "hairpin", "slur", "pedal", "tempo", "staff:1", "bars:65-72"]),
]


def build(lang: str) -> Path:
    ch = OUT / f"_ch-{lang}"
    shutil.rmtree(ch, ignore_errors=True)
    (ch / "specs").mkdir(parents=True)
    media = ch / "media"
    media.mkdir()
    guides = []
    for pid, title, composer, audio, reading, quiz, hl in PIECES:
        d = R / pid
        notes = json.loads((d / "index/notes.json").read_text(encoding="utf-8"))
        shutil.copy(d / "index/score.svg", media / f"{pid}.svg")
        if audio == "record":
            sy = json.loads((d / "sync.json").read_text(encoding="utf-8"))
            ms = lambda t: int(round(t * 1000)) if isinstance(t, float) and t < 10000 else int(t)  # noqa: E731
            sc_notes = [[n[0], ms(n[1]), ms(n[2]), n[3], n[4]] for n in sy["notes"]]
            sc_meas = [[m[0], m[1], ms(m[2])] for m in sy["measures"]]
            if pid == "bwv846":
                shutil.copy(COURSE, media / f"{pid}.mp3")
            else:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(GUREVICH), "-b:a", "128k", str(media / f"{pid}.mp3")], check=True)
            src, credit = f"media/{pid}.mp3", "Recording (review copy)."
        else:
            sc_notes, sc_meas = notes["notes"], notes["measures"]
            shutil.copy(d / "index/audio-0.ogg", media / f"{pid}.ogg")
            src, credit = f"media/{pid}.ogg", "Score played by computer."
        dur = max(n[2] for n in sc_notes) + 1500
        btns = " ".join(f'<button type="button" data-sm-highlight="{pid} {t}">{t}</button>' for t in hl)
        g = {"schema": "listening-guide/1", "id": pid, "title": title, "composer": composer, "audio": {"src": src, "duration_ms": dur},
             "credit_html": credit, "annotations": [], "lede_html": f"Highlight: {btns}",
             "score": {"svg": f"media/{pid}.svg", "notes": sc_notes, "measures": sc_meas, "window_ms": [0, dur]},
             "score_kind": "ensemble" if pid == "sym5-opening" else "piano",
             "reading": reading, "legend_more": {"href": "#reading"}}
        if quiz:
            g["quiz"] = [quiz]
        (ch / "specs" / f"guide-{pid}.json").write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
        guides.append(pid)
    (ch / "specs" / "index.json").write_text(json.dumps({"guides": guides}), encoding="utf-8")
    out = OUT / lang
    shutil.rmtree(out, ignore_errors=True)
    MO.demo(out, ch, samples=False, lang=lang)
    shutil.rmtree(ch)
    return out / "index.html"


if __name__ == "__main__":
    for lang in ("en", "es"):
        print(build(lang))
