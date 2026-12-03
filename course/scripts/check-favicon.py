"""Q-FAVICON (design spec 2026-11-30-spec-favicon.md): every built course and Reading music page carries the site's one
favicon: exactly the three links below, each resolving (relative to the page) to a file whose sha256 is the spec's, and
no other icon link.

    python3 -I scripts/check-favicon.py SITE_DIR      (a language's Listen tree: out/, or out-es/)
"""
import hashlib
import re
import sys
from pathlib import Path

SHA = {"favicon.svg": "6226002b6f1d7f1ff57ef12d162e65a249f90856286f06ce24467d189567da75",
       "favicon-32.png": "ca9782267fb2179472567904a9c832f1571485a89a5a0d826cc09bb43c9911f1",
       "apple-touch-icon.png": "30be38e8d77ea00c02fb0a62d6b283eb7942340190dd5392cf6b6f2cde69f000"}
WANT = [('icon', 'favicon.svg', 'type="image/svg+xml"'), ('icon', 'favicon-32.png', 'type="image/png" sizes="32x32"'),
        ('apple-touch-icon', 'apple-touch-icon.png', '')]
root = Path(sys.argv[1])
bad = n = 0
for p in sorted(root.rglob("*.html")):
    s = p.read_text(errors="replace")
    if "<head" not in s:
        continue
    n += 1
    links = re.findall(r'<link rel="(icon|apple-touch-icon|shortcut icon|mask-icon)"[^>]*>', s)
    tags = re.findall(r'<link rel="(?:icon|apple-touch-icon|shortcut icon|mask-icon)"[^>]*>', s)
    probs = []
    if len(tags) != 3:
        probs.append(f"{len(tags)} icon link(s), want 3")
    for (rel, name, extra), tag in zip(WANT, tags + [""] * 3):
        m = re.search(r'href="([^"]+)"', tag)
        if not tag.startswith(f'<link rel="{rel}"') or not m or not m.group(1).endswith(f"assets/{name}") or (extra and extra not in tag):
            probs.append(f"link for {name} missing or wrong: {tag[:90]!r}"); continue
        f = (p.parent / m.group(1)).resolve()
        if not f.is_file():
            probs.append(f"{m.group(1)} does not resolve")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != SHA[name]:
            probs.append(f"{m.group(1)} is not the spec's file")
    if probs:
        bad += 1; print(f"FAIL {p.relative_to(root)}: " + "; ".join(probs))
print(f"Q-FAVICON: {bad} page(s) with findings of {n}" if bad else f"Q-FAVICON: {n} page(s), each with the three favicon links, files as the spec")
sys.exit(1 if bad or not n else 0)
