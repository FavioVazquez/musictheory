"""Each drawn note's spelling, from the source score, keyed by the note ids of an engraving already built.

The guide strip's spelling check (qa-regress.mjs CZ2, with QA_SPELL=<this file's output>) needs the letter and octave
the score gives each note, read from the score and not from the drawing. Engravings made since the source spellings
went into the SVG (engrave.BASE_OPTIONS svgAdditionalAttribute) carry them on every note; for one built before, this
re-engraves the source with the studio's engraver, takes each note's pname/oct/accidental from Verovio's MEI, and
carries them to the built engraving's ids by note order (the same source engraved the same way draws the same notes in
the same order; ids are random per run). It refuses unless the two have the same number of notes and every pitch the
built one knows (its notes file) equals the re-engraved note's.

    uv run python tools/source-spellings.py SCORE BUILT_SVG BUILT_NOTES_JSON -o spell.json [--merge spell.json]

BUILT_SVG: the engraving (.svg, or a course's .svg.js); BUILT_NOTES_JSON: its notes ({"notes": [[id, on, off, pitch,
staff], ...]}, or a guide spec, whose score.notes rows are the same). Output: {id: [pname, oct, alter]}.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from studio.engrave import engrave, mei_spellings
from studio.load import load_path

NOTE_ID = re.compile(r'data-id="([^"]+)" data-class="note"')


def built_svg(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    if path.suffix == ".js":  # (window.__score=...)["media/x.svg"]="<svg ...>";
        t, _ = json.JSONDecoder().raw_decode(t[t.index('="<svg') + 1:])
    return t


def built_pitches(path: Path) -> dict[str, int]:
    d = json.loads(path.read_text(encoding="utf-8"))
    rows = d.get("notes") or (d.get("score") or {}).get("notes") or []
    return {r[0]: int(r[3]) for r in rows}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("score", type=Path)
    ap.add_argument("svg", type=Path)
    ap.add_argument("notes", type=Path)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--merge", type=Path, help="add to this map (several engravings in one file)")
    a = ap.parse_args(argv)
    eng = engrave(load_path(a.score))
    mine = NOTE_ID.findall(eng.svg)
    ref = NOTE_ID.findall(built_svg(a.svg))
    if len(mine) != len(ref):
        print(f"refused: the source engraves {len(mine)} notes, the built engraving has {len(ref)}", file=sys.stderr)
        return 1
    sp = mei_spellings(eng.mei)
    my_pitch = {n[0]: n[3] for n in eng.notes}
    ref_pitch = built_pitches(a.notes)
    checked, bad = 0, []
    for m, r in zip(mine, ref):
        if m in my_pitch and r in ref_pitch:
            checked += 1
            if my_pitch[m] != ref_pitch[r]:
                bad.append((r, ref_pitch[r], my_pitch[m]))
    if bad or not checked:
        print(f"refused: {len(bad)} of {checked} pitches differ, e.g. {bad[:3]}", file=sys.stderr)
        return 1
    out = json.loads(a.merge.read_text()) if a.merge and a.merge.exists() else {}
    n = 0
    for m, r in zip(mine, ref):
        if m in sp:
            out[r] = sp[m]; n += 1
    a.out.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"{n} spellings for {len(ref)} notes ({checked} pitches checked, all equal) -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
