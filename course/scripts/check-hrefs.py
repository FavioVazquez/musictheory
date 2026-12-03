"""Q-HREF: every link and media address in a built tree reads as the address it was written from (director 2026-12-03:
build.py and basics.py wrote href={json.dumps(url)}, so a non-ASCII URL shipped as a JSON escape, e.g.
https://www.ecured.cu/Miguel_Fa\\u00edlde, which a browser reads with "/" for the backslash and so opens the wrong page;
live on spanish-tinge and dance-and-the-violin, EN and ES).

Rules, over every *.html under each OUT given:
  1. no href/src/srcset value holds a backslash or a \\uXXXX escape (decoded as the browser decodes the attribute);
  2. every href/src value is quoted in the source HTML (an unquoted value ends at the first space or '>');
  3. each link in a chapter page's source list (li id="src-N") is, as the browser decodes it, a source url exactly as
     content/<slug>/chapter.json gives it (the page at OUT/<slug>/index.html; the page lists only the sources it cites;
     the English and the Spanish tree use the same urls). Run it on a tree built from the working tree's commit.
Usage: check-hrefs.py [OUT ...]     exit 1 on any finding (always runs the unit case: build.src_link on the two live urls)
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
ATTRS = {"href", "src", "srcset"}
UNQUOTED = re.compile(r"""\s(?:href|src)=(?!["'])""")


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs = []          # (tag, name, value)
        self.src_links = []      # hrefs inside <li id="src-N">
        self._in_src = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "li":
            self._in_src = 1 if (d.get("id") or "").startswith("src-") else 0
        for k, v in attrs:
            if k in ATTRS and v is not None:
                self.attrs.append((tag, k, v))
        if tag == "a" and self._in_src and d.get("href"):
            self.src_links.append(d["href"])

    def handle_endtag(self, tag):
        if tag == "li":
            self._in_src = 0


def check_tree(out):
    out = Path(out)
    finds, n_pages, n_src = [], 0, 0
    for f in sorted(out.rglob("*.html")):
        if "studio-modules" in f.parts:
            continue
        raw = f.read_text(encoding="utf-8", errors="replace")
        n_pages += 1
        rel = f.relative_to(out)
        p = Links()
        p.feed(raw)
        for tag, k, v in p.attrs:
            if "\\" in v or re.search(r"\\u[0-9a-fA-F]{4}", v):
                finds.append(f"{rel}: <{tag} {k}> holds an escape: {v[:120]}")
        for m in UNQUOTED.finditer(raw):
            finds.append(f"{rel}: unquoted attribute at {m.start()}: {raw[m.start():m.start() + 80]!r}")
        if f.name == "index.html" and len(rel.parts) == 2:
            cj = COURSE / "content" / rel.parts[0] / "chapter.json"
            if cj.exists():
                urls = {s["url"] for s in json.loads(cj.read_text(encoding="utf-8")).get("sources", []) if s.get("url")}
                n_src += len(p.src_links)
                for h in p.src_links:
                    if h not in urls:
                        finds.append(f"{rel}: source link is no url of chapter.json as written: {h[:140]}")
    return finds, n_pages, n_src


# the two live addresses (spanish-tinge, dance-and-the-violin), as chapter.json gives them
UNIT_URLS = ["https://www.ecured.cu/Miguel_Faílde",
             "https://actingarchives.it/en/catalogue/consultation/scheda/chorégraphie-ou-l'art-de-décrire-la-dance-par-"
             "caracteres-figures-et-signes-démonstratifs.html"]


def unit(link):
    """Each unit url through LINK (url -> ' <a href=...>host</a>') reads back as itself, with no escape (rules 1 and 3)."""
    finds = []
    for u in UNIT_URLS:
        p = Links()
        p.feed(f'<li id="src-1">x{link(u)}</li>')
        got = p.src_links[0] if p.src_links else None
        if got != u or "\\" in (got or ""):
            finds.append(f"unit: {u} reads back as {got}")
    return finds


def main():
    bad = 0
    sys.path.insert(0, str(COURSE / "src"))
    from course.build import src_link   # noqa: E402
    import json as _j
    old = unit(lambda u: f" <a href={_j.dumps(u)}>x</a>")   # the shipped writer: must fail, or the unit proves nothing
    new = unit(src_link)
    for x in new:
        print("FAIL", x)
    print(f"{'ok  ' if not new and len(old) == len(UNIT_URLS) else 'FAIL'} Q-HREF unit: src_link {len(UNIT_URLS) - len(new)}/{len(UNIT_URLS)} "
          f"read back; the json.dumps writer {len(old)}/{len(UNIT_URLS)} wrong (expected all)")
    bad += len(new) + (len(UNIT_URLS) - len(old))
    for out in sys.argv[1:]:
        finds, n_pages, n_src = check_tree(out)
        for x in finds[:40]:
            print("FAIL", x)
        print(f"{'ok  ' if not finds else 'FAIL'} Q-HREF {out}: {n_pages} page(s), {n_src} source link(s), {len(finds)} finding(s)")
        bad += len(finds)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
