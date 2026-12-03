"""Write course/assets/SOURCES.csv from the download lists (scripts/images.tsv, scripts/recordings.tsv) and the files in
assets/raw/, with the sha256 of each downloaded original, and make web-sized copies of images in work/img/.

    uv run --project course python -m course.sources
"""
from __future__ import annotations

import csv
import json
import hashlib
import re
from datetime import date
from pathlib import Path

from PIL import Image

COURSE = Path(__file__).resolve().parents[2]
FIELDS = ["id", "kind", "title", "creator", "date", "licence", "licence_class", "source_url", "file_url", "local_path", "sha256",
          "web_path", "retrieved", "source"]


def licence_class(lic):
    """PD, PDM, CC0, CC-BY, CC-BY-SA are publishable; anything else is OTHER and the build refuses it."""
    l = lic.lower()
    if re.search(r"non-?commercial|no ?deriv|\bcc[ -]by-n[cd]|\bnc\b|\bnd\b", l):     # NC / ND variants are never publishable
        return "OTHER"
    if "cc0" in l:
        return "CC0"
    if "public domain mark" in l:
        return "PDM"
    if "cc by-sa" in l or "attribution-share alike" in l or "attribution-sharealike" in l:
        return "CC-BY-SA"
    if "cc by " in l or l.startswith("cc by") or "cc-by" in l or re.search(r"creative commons attribution\b|attribution \d\.\d", l):   # "Creative Commons Attribution 3.0", "CC-BY"
        return "CC-BY"
    if "open audio license" in l:   # EFF OAL 1.0: attribution and share-alike, no NC/ND (director ruling 2026-11-26)
        return "OAL"
    if "public domain" in l:
        return "PD"
    return "OTHER"


def sha256(p):
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


def main():
    rows = []
    lists = [COURSE / "scripts" / n for n in ("images.tsv", "recordings.tsv", "scores.tsv")]
    lists += sorted((COURSE / "scripts" / "media").glob("*.tsv"))   # one list per chapter (content/SCHEMA.md)
    seen = {}
    for lst in lists:
        for line in lst.read_text().splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            sid, kind, title, creator, dt, lic, page, url = line.split("\t")
            if sid in seen:   # the same id may be listed by several chapters only for the same file
                if seen[sid] != url:
                    raise SystemExit(f"{lst.name}: id {sid!r} already used for another file ({seen[sid]})")
                continue
            seen[sid] = url
            host = re.match(r"https?://([^/]+)/", url).group(1)
            ext = re.sub(r"\?.*", "", url).rsplit(".", 1)[-1].lower()
            raw = COURSE / "assets" / "raw" / host / f"{sid}.{ext}"
            if not raw.exists():   # a copy saved by hand in another format (st-claves: WebP from the Commons page)
                alt = sorted((COURSE / "assets" / "raw" / host).glob(f"{sid}.*"))
                raw = alt[0] if len(alt) == 1 else raw
            if not raw.exists():   # a chapter still being drafted may list files not fetched yet
                print(f"warning: not downloaded, row left out: {lst.name}: {sid}")
                continue
            web = ""
            if kind == "image":
                im = Image.open(raw)
                im = im.convert("RGB")
                im.thumbnail((1000, 1000), Image.LANCZOS)
                outp = COURSE / "work" / "img" / f"{sid}.jpg"
                outp.parent.mkdir(parents=True, exist_ok=True)
                im.save(outp, "JPEG", quality=80, optimize=True, progressive=True)
                web = str(outp.relative_to(COURSE))
            rows.append(dict(id=sid, kind=kind, title=title, creator=creator, date=dt, licence=lic, licence_class=licence_class(lic), source_url=page,
                             file_url=url, local_path=str(raw.relative_to(COURSE)), sha256=sha256(raw), web_path=web,
                             retrieved=date.fromtimestamp(raw.stat().st_mtime).isoformat()))
    # processed recordings (scripts/processed.tsv, rendered by scripts/process-audio.py; director 2026-11-27): the original's
    # row with the processed file, the processing told in the title, and in the private "source" column the method with every
    # parameter, the pick and the original it was made from (scripts/check-processed.py, Q-PROCESSED)
    by = {r["id"]: r for r in rows}
    plist = COURSE / "scripts" / "processed.tsv"
    for line in (plist.read_text(encoding="utf-8").splitlines() if plist.exists() else []):
        if not line.strip() or line.startswith("#"):
            continue
        pid, of, method, note, pick = line.split("\t")
        f = COURSE / "assets" / "processed" / f"{pid}.flac"
        if of not in by:
            raise SystemExit(f"processed.tsv: {pid}: original {of} is not listed")
        if not f.exists():
            print(f"warning: not rendered (scripts/process-audio.py), row left out: {pid}")
            continue
        o = by[of]
        rows.append(dict(o, id=pid, title=f'{o["title"]}; {note}', local_path=str(f.relative_to(COURSE)), sha256=sha256(f),
                         web_path="", retrieved=date.fromtimestamp(f.stat().st_mtime).isoformat(),
                         source=f"processed: {method}, {pick}; original {of} ({o['local_path']}, sha256 {o['sha256']})"))
    # keep the derived rows the build wrote (course.build: one per media file of a built page) and the screenshot rows
    # (--screenshots, run by scripts/shots.sh)
    old = COURSE / "assets" / "SOURCES.csv"
    if old.exists():
        with open(old, newline="") as f:
            rows += [r for r in csv.DictReader(f) if r.get("kind") in ("derived", "screenshot")]
    with open(COURSE / "assets" / "SOURCES.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"SOURCES.csv: {len(rows)} rows")


if __name__ == "__main__" and "--screenshots" not in __import__("sys").argv:
    main()


# What each screenshot of scripts/shots.sh shows: "page" (full page) and "guide" include the listening guide's first
# tab, whose score is on screen; "band" shows only the explorer (our own twelve-bar blues, not a registry piece).
SHOT_VIEWS = {"light": "page", "dark": "page", "mobile": "page", "playing": "guide", "band": "band"}


def shots_manifest(chapter):
    """docs/shots.json for the public export (release/scrub.yaml, screenshots): {"file.jpg": [piece ids shown]}, the
    studio registry ids of the scores visible in each screenshot ([] for none). Entries of other chapters are kept."""
    data = json.loads((COURSE / "content" / chapter / "chapter.json").read_text())
    first = data["tracks"][0].get("score") or {}
    if first and not first.get("piece"):
        raise SystemExit(f"{chapter}: the first track's score has no registry 'piece' id")
    shown = {"page": [first["piece"]] if first else [], "guide": [first["piece"]] if first else [], "band": []}
    path = COURSE / "docs" / "shots.json"
    man = json.loads(path.read_text()) if path.exists() else {}
    man = {k: v for k, v in man.items() if not k.startswith(f"{chapter}-")}
    for p in sorted((COURSE / "docs").glob(f"{chapter}-*.jpg")):
        view = p.stem[len(chapter) + 1:]
        if view not in SHOT_VIEWS:
            raise SystemExit(f"{p.name}: unknown view {view!r}; add it to SHOT_VIEWS")
        man[p.name] = shown[SHOT_VIEWS[view]]
    path.write_text(json.dumps(dict(sorted(man.items())), indent=1) + "\n")
    print(f"docs/shots.json: {sum(1 for k in man if k.startswith(chapter + '-'))} entries for {chapter}")


def screenshot_rows(chapter):
    """Rows for the committed screenshots docs/<chapter>-*.jpg (our own captures of the page: CC0), plus
    docs/shots.json. Run by scripts/shots.sh after it writes them, so the public export keeps them."""
    from datetime import date
    shots_manifest(chapter)
    path = COURSE / "assets" / "SOURCES.csv"
    with open(path, newline="") as f:
        rows = [r for r in csv.DictReader(f) if not (r.get("kind") == "screenshot" and r["id"].startswith(f"{chapter}/docs/"))]
    for p in sorted((COURSE / "docs").glob(f"{chapter}-*.jpg")):
        rows.append({"id": f"{chapter}/docs/{p.name}", "kind": "screenshot", "title": f"Screenshot of the chapter page ({p.stem})",
                     "creator": "musictheory", "date": date.today().isoformat(),
                     "licence": "CC0 1.0 (musictheory screenshot; shows only media listed in this file)", "licence_class": "CC0",
                     "source_url": "", "file_url": "", "local_path": f"docs/{p.name}", "sha256": sha256(p), "web_path": "",
                     "retrieved": date.today().isoformat(), "source": f"{chapter}"})
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"SOURCES.csv: screenshot rows for {chapter}")


if __name__ == "__main__" and len(__import__("sys").argv) > 2 and __import__("sys").argv[1] == "--screenshots":
    screenshot_rows(__import__("sys").argv[2])
