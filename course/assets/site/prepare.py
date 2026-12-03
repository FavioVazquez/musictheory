"""Prepare the Listen pages' shared site assets (course/assets/site/) from the design lane's files. Run once, or when
the design lane updates a font, a paper or the home page's line; the outputs are committed, and page.py copies them
to course/out/assets/ at build time (provenance rows: course/content/_assets/ASSETS.tsv).

    python3 -I course/assets/site/prepare.py <design worktree>/design

- fonts/: the woff2 files the pages use, each family's SIL OFL licence beside it (OFL-<family>.txt);
- papers/: era papers cut from open-access scans (design/out/materials, provenance in design/art/SOURCES.csv),
  down-sized to 512 px JPEG for the page budget;
- openings/<n>.json: each world's opening piece from the home page's line (notes, measures, key, licence), without
  its engraving; glyphs.json: the SMuFL glyph outlines (Leipzig font via Verovio, SIL OFL) the index engraves with.
"""
import json
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
D = Path(sys.argv[1])
FONTS = {   # family dir -> files
    "newsreader": ["newsreader-latin-opsz-normal.woff2"],
    "ibm-plex-mono": ["ibm-plex-mono-latin-400-normal.woff2"],
    "federant": ["federant-latin-400-normal.woff2"],
    "bigelow-rules": ["bigelow-rules-latin-400-normal.woff2"],
    "eb-garamond": ["eb-garamond-latin-wght-normal.woff2"],
    "im-fell-english": ["im-fell-english-latin-400-normal.woff2"],
    "bodoni-moda": ["bodoni-moda-latin-opsz-normal.woff2"],
    "abril-fatface": ["abril-fatface-latin-400-normal.woff2"],
}
# the italic Newsreader is not in design/fonts/newsreader; the mocks carry it (same family, same OFL)
ITALIC = D / "out" / "inner" / "listen-chapter" / "fonts" / "newsreader-latin-opsz-italic.woff2"
PAPERS = {   # out name -> material pack
    "wove-paper": "3/wove-paper", "laid-paper": "1/laid-paper", "plate-paper": "2/plate-paper",
    "tint-stone": "4/tint-stone-edge", "cover-paper": "5/cover-paper", "roll-paper": "pbr/roll-paper",
}
LINE = D / "out" / "_b_c9bd54f" / "site" / "hero" / "public" / "data" / "line"
WORLD_PIECES = [0, 3, 7, 9, 14]   # design/out/inner/listen-index/_build/index2.py WORLD_PIECES
OPEN = ("cc0", "cc by", "public domain", "pdm")
GLYPHS = ["E050", "E260", "E261", "E262", "E0A2", "E0A3", "E0A4", "E4E3", "E4E4", "E4E5", "E240", "E241", "E242", "E243"]


def main():
    fd = HERE / "fonts"
    fd.mkdir(exist_ok=True)
    for fam, files in FONTS.items():
        for f in files:
            shutil.copy(D / "fonts" / fam / f, fd / f)
        shutil.copy(D / "fonts" / fam / "OFL.txt", fd / f"OFL-{fam}.txt")
    shutil.copy(ITALIC, fd / ITALIC.name)
    pd = HERE / "papers"
    pd.mkdir(exist_ok=True)
    for name, pack in PAPERS.items():
        im = Image.open(D / "out" / "materials" / pack / "albedo.jpg").convert("RGB")
        im = im.resize((512, 512), Image.LANCZOS)
        im.save(pd / f"{name}.jpg", quality=72, optimize=True, progressive=True)
    od = HERE / "openings"
    od.mkdir(exist_ok=True)
    glyphs = {}
    for f in sorted(LINE.glob("*.json")):   # glyph outlines only (no music) from every engraving on the line
        for k, dd in re.findall(r'<g id="(E[0-9A-F]{3})-[^"]*">\s*<path transform="scale\(1,-1\)" d="([^"]+)"',
                                json.loads(f.read_text()).get("svg", "")):
            glyphs.setdefault(k, dd)
    for n in WORLD_PIECES:
        p = json.loads((LINE / f"{n}.json").read_text())
        if not any(k in p["licence"].lower() for k in OPEN):
            raise SystemExit(f"line piece {n}: licence {p['licence']!r} is not open")
        keep = {k: v for k, v in p.items() if k != "svg"}
        (od / f"{n}.json").write_text(json.dumps(keep, ensure_ascii=False, separators=(",", ":")))
    missing = [g for g in GLYPHS if g not in glyphs]
    if missing:
        raise SystemExit(f"glyphs not found in the line's engravings: {missing}")
    (od / "glyphs.json").write_text(json.dumps({g: glyphs[g] for g in GLYPHS}, separators=(",", ":")))
    print("site assets written to", HERE)


if __name__ == "__main__":
    main()
