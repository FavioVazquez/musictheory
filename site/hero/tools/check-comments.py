"""A `//` comment followed by code on the same line hides that code: it swallowed a closing brace, a filter and three
capture steps in this lane (2026-11-24/25). This flags any line whose `//` comment (outside strings, URLs and regexes,
roughly) is followed by something that looks like code: `{`, `}`, `;` then a word, or `const`/`let`/`if` after it.

  python3 -I tools/check-comments.py src/*.js src/gl/*.js tools/*.mjs tools/*.js     exit 1 on a hit
"""
import re
import sys

CODE_AFTER = re.compile(r"(\}\s*\)|\{\s*eval:|\};|\bconst\s+\w+\s*=|\blet\s+\w+\s*=|\bif\s*\(|\breturn\b[^.]*;\s*\}|\)\s*;\s*\w+\s*[.(=])")
bad = 0
for f in sys.argv[1:]:
    for n, line in enumerate(open(f, encoding="utf-8"), 1):
        # the first // that is not inside a quote, a template or a URL
        i, q = 0, None
        while i < len(line) - 1:
            c = line[i]
            if q:
                if c == "\\": i += 2; continue
                if c == q: q = None
            elif c in "'\"`": q = c
            elif c == "/" and line[i + 1] == "/" and (i == 0 or line[i - 1] != ":"):
                if not line[:i].strip():
                    break   # a comment line of its own: nothing after it is code
                rest = line[i + 2:]
                if CODE_AFTER.search(rest):
                    print(f"{f}:{n}: code after a // comment: {rest.strip()[:100]}"); bad += 1
                break
            i += 1
sys.exit(1 if bad else 0)
