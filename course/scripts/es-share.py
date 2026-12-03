"""The Spanish tree shares the English tree's files (release 04602ab: course/out-public is mounted at /listen/,
course/out-public-es at /es/listen/; director 2026-11-28: no second copy of the media).

A Spanish chapter keeps only what its language changes: index.html, data.js and specs/*.json (the hub: index.html).
Every other file it was built with (media, samples, studio-modules, course.css, course.js, the site assets) must be
byte-identical to the English twin at the same path; it is deleted, and every reference to it in the kept files is
rewritten to the English copy:
  from /es/listen/<slug>/   media/x, samples/x, studio-modules/x, course.css, course.js -> ../../../listen/<slug>/...
                            ../assets/x                                                -> ../../../listen/assets/x
                            ../<other>/media/x (a borrowed record)                      -> ../../../listen/<other>/media/x
  from /es/listen/          assets/x, studio-modules/x                                 -> ../../listen/...
A page one level deeper (/es/listen/reading/basics/) is its own unit, with one more ../ on each rewritten path; a
lesson's plates.js is shared like course.js.
A stylesheet keeps resolving its own urls against the English copy it now is. Then every relative src, href, url() and
path string in the kept files must resolve, in the site's layout, to a file of either tree (links to pages included).
Usage: es-share.py OUT_EN OUT_ES      Exit 1 on a shared file that differs from its English twin or a broken reference.
"""
import hashlib
import os
import posixpath
import re
import sys
from pathlib import Path

KEEP = re.compile(r"^(index\.html|data\.js|specs/[^/]+\.json|build-manifest\.json)$")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rewrite(text, slug):
    """the kept file's references to shared files, pointed at the English tree"""
    if slug:   # a page at /es/listen/<slug>/ (a chapter, or a page one level deeper: reading/basics)
        up = "../" * (slug.count("/") + 1)          # this page -> /es/listen/
        top = "../" * (slug.count("/") + 3)         # this page -> the site root
        en = f"{top}listen/{slug}/"
        text = re.sub(r'''(?<=["'(=])(\./)?((?:media|samples|studio-modules)/|(?:course\.(?:css|js)|plates\.js)(?=["')?#]))''',
                      lambda m: en + m.group(2), text)
        u = re.escape(up)
        text = re.sub(rf'''(?<=["'(=]){u}assets/''', f"{top}listen/assets/", text)
        text = re.sub(rf'''(?<=["'(=]){u}studio-modules/''', f"{top}listen/studio-modules/", text)   # the hub's (the glossary page)
        text = re.sub(rf'''(?<=["'(=]){u}([a-z0-9-]+)/((?:media|samples)/)''', rf"{top}listen/\1/\2", text)
    else:      # the hub at /es/listen/
        text = re.sub(r'''(?<=["'(=])(\./)?(assets|studio-modules)/''', r"../../listen/\2/", text)
    return text


REF = re.compile(r'''(?:\b(?:src|href|data-src|poster)=["']|url\(["']?|["'])((?:\.\./|\./)?[\w./-]+?\.(?:mp3|ogg|wav|jpg|jpeg|png|webp|svg|js|css|json|woff2|html))(?=["')?#])''')


BARE = re.compile(r'''\b(?:src|href)=["']([\w.-]+\.(?:js|css))["']''')


def check_refs(page, es_root, en_root, prefix):
    """every relative reference in page resolves to a file in the site's layout"""
    site = {"listen": en_root, "es/listen": es_root}
    rel_page = page.relative_to(es_root).as_posix()
    if "/specs/" in "/" + rel_page:   # a spec's paths are resolved by the page that loads it (the chapter's index.html)
        rel_page = rel_page.split("specs/")[0] + "index.html"
    here = posixpath.join(prefix, rel_page)
    bad = []
    text = page.read_text(errors="replace")
    bare = set(BARE.findall(text)) if page.suffix == ".html" else set()   # <script src="plates.js">: a file beside the page
    for ref in set(REF.findall(text)) | bare:
        if re.match(r"^[a-z]+:", ref) or ref.startswith("/") or ("/" not in ref and ref not in bare):   # a bare name (a guide spec's id) is not a path
            continue
        tgt = posixpath.normpath(posixpath.join(posixpath.dirname(here), ref))
        hit = next((k for k in ("es/listen", "listen") if tgt.startswith(k + "/")), None)   # the longer prefix first
        if hit is None:    # outside the course (/es/, /explore/ ...): the release's link checker resolves those
            continue
        root, rel = site[hit], tgt[len(hit) + 1:]
        if not (root / rel).is_file() and not (root / (rel + ".js")).is_file():   # a score's key: its file is <svg>.js
            bad.append(f"{here}: {ref} -> /{tgt} (missing)")
    return bad


def main(en_root, es_root):
    en_root, es_root = Path(en_root), Path(es_root)
    bad, dropped, kept = [], 0, 0
    pages = sorted({f.parent for f in es_root.rglob("index.html")} - {es_root})   # chapters, and reading/basics one deeper
    units = [(es_root, None)] + [(d, d.relative_to(es_root).as_posix()) for d in pages]
    for d, slug in units:
        if slug:      # its own files, not those of a page folder inside it (reading/ holds reading/basics/)
            inner = [q for q in pages if q != d and d in q.parents]
            files = [f for f in d.rglob("*") if f.is_file() and not any(q in f.parents for q in inner)]
        else:    # the hub: its own files and the site assets, not the chapters' folders
            files = [f for f in d.iterdir() if f.is_file()] + [f for sub in ("assets", "studio-modules") if (d / sub).is_dir()
                                                                for f in (d / sub).rglob("*") if f.is_file()]
        for f in files:
            rel = f.relative_to(d).as_posix()
            if KEEP.match(rel):
                continue
            twin = (en_root / slug / rel) if slug else (en_root / rel)
            if not twin.is_file() or sha(twin) != sha(f):
                bad.append(f"{f.relative_to(es_root)}: not byte-identical to the English {twin.relative_to(en_root) if twin.is_file() else 'file (missing)'}")
                continue
            f.unlink()
            dropped += 1
        for f in [d / "index.html", d / "data.js"] + sorted((d / "specs").glob("*.json")):
            if f.is_file():
                tmp = f.with_name(f.name + ".tmp")   # a new file, then a rename: a hardlinked copy keeps its own text
                tmp.write_text(rewrite(f.read_text(), slug))
                os.replace(tmp, f)
                kept += 1
        for sub in sorted((p for p in d.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
            if sub.is_dir() and not any(sub.iterdir()):
                sub.rmdir()
    for d, slug in units:
        for f in [d / "index.html", d / "data.js"] + sorted((d / "specs").glob("*.json")):
            if f.is_file():
                bad += check_refs(f, es_root, en_root, "es/listen")
    for b in bad[:60]:
        print("FAIL", b)
    print(f"{'ok  ' if not bad else 'FAIL'} es-share: {kept} Spanish files kept, {dropped} shared files dropped for their English twins, {len(bad)} problem(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(*sys.argv[1:3])
