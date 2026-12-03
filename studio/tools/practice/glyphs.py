"""The reading-practice tool's glyphs (spec: handoff/plans/reading-practice-tool-spec.md, 3.2): the SMuFL glyphs a
single note on a staff needs, taken from the Leipzig font Verovio ships and our engravings use (verovio/data/Leipzig/
<code>.xml, the same paths Verovio writes into our scores' SVG), with each glyph's advance and box from Leipzig.xml.
Writes src/studio/web/modules/practice-glyphs.json.

    .venv/bin/python -I tools/practice/glyphs.py
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import verovio

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/studio/web/modules/practice-glyphs.json"
# clefs, noteheads, accidentals, the brace (spec 1.1)
CODES = {"E050": "gClef", "E062": "fClef", "E05C": "cClef", "E0A2": "noteheadWhole", "E0A3": "noteheadHalf",
         "E0A4": "noteheadBlack", "E262": "accidentalSharp", "E260": "accidentalFlat", "E261": "accidentalNatural",
         "E263": "accidentalDoubleSharp", "E264": "accidentalDoubleFlat", "E000": "brace"}


def main() -> int:
    data = Path(verovio.__file__).parent / "data"
    meta = ET.parse(data / "Leipzig.xml").getroot()
    upm = int(meta.get("units-per-em"))
    box = {g.get("c"): g for g in meta.iter("g")}
    glyphs = {}
    for code, name in CODES.items():
        g = ET.parse(data / "Leipzig" / f"{code}.xml").getroot()
        path = g.find("{http://www.w3.org/2000/svg}path") or g.find("path")
        d = re.sub(r"\s+", " ", path.get("d")).strip()
        assert path.get("transform", "").replace(" ", "") == "scale(1,-1)", (code, path.get("transform"))  # the y flip the composer applies
        b = box[code]
        assert b.get("n") == name, (code, b.get("n"))
        glyphs[code] = {"name": name, "d": d, "w": float(b.get("h-a-x") or b.get("w")), "x": float(b.get("x")), "y": float(b.get("y")),
                        "bw": float(b.get("w")), "bh": float(b.get("h"))}
    out = {"font": "Leipzig", "units_per_em": upm, "verovio": verovio.toolkit().getVersion(),
           "source": "verovio/data/Leipzig (the font our engravings use); paths in font units, y up (flip when drawing)",
           "glyphs": glyphs}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(glyphs)} glyphs, {OUT.stat().st_size} bytes, Verovio {out['verovio']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
