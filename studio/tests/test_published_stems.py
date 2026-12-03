"""No engraving on a built studio site draws two voices' stems crossed (director 2026-11-29, after the BWV 846 fix:
sweep studio's own pages). Every piece a built tree ships (pieces/*.js: the showcase, the story, the model samples, in
each language) is decoded and read with engrave.stem_problems. eae0329's published tree fails: showcase pieces 5
(Stars and Stripes, 104 of 264 stems) and 8 (Solace, 826 of 1,130), English and Spanish. The tree is $MT_PUBLIC
(default studio/out-public); skipped when there is none."""
import base64
import gzip
import json
import os
import re
from pathlib import Path

import pytest

from studio.engrave import stem_problems

ROOT = Path(__file__).resolve().parents[1]
TREE = Path(os.environ.get("MT_PUBLIC", ROOT / "out-public"))


@pytest.mark.skipif(not any(TREE.rglob("pieces/*.js")) if TREE.exists() else True, reason="needs a built site tree ($MT_PUBLIC)")
def test_no_crossed_stems_on_the_built_site():
    bad, seen = [], 0
    for p in sorted(TREE.rglob("pieces/*.js")):
        m = re.search(r'__studioPiece\((\d+),"([^"]+)"', p.read_text(encoding="utf-8"))
        if not m:
            continue
        svg = json.loads(gzip.decompress(base64.b64decode(m.group(2)))).get("svg") or ""
        if "measure" not in svg:
            continue
        r = stem_problems(svg)
        seen += r["two_voice_staves"] > 0
        if r["layer1_down"] or r["layer2_up"]:
            bad.append((str(p.relative_to(TREE)), r["layer1_down"] + r["layer2_up"], r["layer1_up"] + r["layer2_down"], r["where"][:2]))
    assert seen, "no two-voice engraving found: the scan read nothing"
    assert not bad, "\n".join(map(str, bad))
