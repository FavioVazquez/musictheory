"""Q-NOREAD (director 2026-11-29: the flag-off fallback pair, built from the same commit as the final pair with
READING=off): with the Reading music track off, nothing of it ships in either tree. No reading/ or reading-*/ folder,
no page, script or spec that links or loads one (href, src, or a path string to reading/ or reading-<n>-), no door to
it in the bar or the Menu (class rd-door), no hub link or card (class rd-link, rd-card; the owner's card near Start here) and no legend
link (legend_more) in a guide spec.
  check-noreading.py TREE [TREE ...]        exit 1 on anything of the track"""
import json, re, sys
from pathlib import Path

REF = re.compile(r'''(?:href|src)\s*=\s*["'][^"']*\breading(?:/|-\d+-)|["'](?:\.\./)+reading(?:/|-\d+-)|"legend_more"|class="[^"]*\brd-(?:door|link|card)\b''')
bad, n = [], 0
for t in map(Path, sys.argv[1:]):
    for d in sorted(t.glob("reading*")):
        bad.append(f"{t.name}/{d.name}: a Reading music folder ships")
    for f in sorted(p for p in t.rglob("*") if p.is_file() and p.suffix in (".html", ".js", ".json") and p.name != "build-manifest.json"):
        if f.name.endswith(".svg.js") or "/samples/" in f.as_posix():
            continue
        n += 1
        s = f.read_text(errors="replace")
        for m in REF.finditer(s):
            bad.append(f"{f.relative_to(t.parent)}: {s[max(0, m.start() - 30):m.end() + 30]!r}"[:200])
            break
print(f"{'ok  ' if not bad else 'FAIL'} Q-NOREAD: {len(sys.argv) - 1} tree(s), {n} files, {len(bad)} trace(s) of the Reading music track")
for b in bad[:40]:
    print("FAIL", b)
sys.exit(1 if bad else 0)
