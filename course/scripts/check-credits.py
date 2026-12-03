"""Credit check (director ruling 2026-11-26): a recording from Musopen's Kickstarter sessions is credited to the performer
its own file names. For every track and explorer clip whose source file's tags carry ALBUM "Musopen Kickstarter
Project", the file's ARTIST tag must appear in the track's "performer" and "rec" lines (a clip: its label), and in the
source's SOURCES creator. Prints each credit compared; exits 1 on any that leaves the tagged performer out.

    .venv/bin/python scripts/check-credits.py [--content DIR] [slug ...]      (default: course/content, every chapter)
"""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]


def tags(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", str(path)],
                       capture_output=True, text=True, errors="replace", check=True)
    j = json.loads(r.stdout)
    out = dict(j.get("format", {}).get("tags", {}))
    for s in j.get("streams", []):
        out.update(s.get("tags", {}))
    return {k.lower(): v for k, v in out.items()}


PUBLISHABLE = {"PD", "PDM", "CC0", "CC-BY", "CC-BY-SA", "OAL"}   # as course.build


def main():
    args = sys.argv[1:]
    content = COURSE / "content"
    if "--content" in args:
        i = args.index("--content"); content = Path(args[i + 1]); del args[i:i + 2]
    slugs = args or sorted(p.name for p in content.iterdir() if (p / "chapter.json").exists() and not p.name.startswith(("_", "zz-")))
    srcs = {r["id"]: r for r in csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    cache, bad, n = {}, [], 0
    for slug in slugs:
        cj = content / slug / "chapter.json"
        if not cj.exists():
            continue
        data = json.loads(cj.read_text())
        items = [(t["id"], t["source"], [t.get("performer", ""), t.get("rec", "")]) for t in data.get("tracks", []) if not t.get("render")]
        items += [(f"real-{i['id']}", i["real"]["source"], [i["real"].get("label", "")])
                  for i in (data.get("band") or {}).get("instruments", []) if i.get("real")]
        for name, sid, texts in items:
            row = srcs.get(sid)
            if not row or not row.get("local_path"):
                continue
            path = COURSE / row["local_path"]
            if not path.exists():
                continue
            if sid not in cache:
                cache[sid] = tags(path)
            tg = cache[sid]
            if "musopen kickstarter" not in tg.get("album", "").lower():
                continue
            artist = tg.get("artist", "").strip()
            n += 1
            for label, text in [("credit", t) for t in texts] + [("SOURCES creator", row.get("creator", ""))]:
                ok = artist.lower() in text.lower()
                print(f"{'ok  ' if ok else 'MISS'}  {slug}/{name}  {label} names {artist!r}: {text[:90]!r}")
                if not ok:
                    bad.append(f"{slug}/{name} {label}")
    # every Meanwhile clip has a licence and a credit: a clip from a declared source (meanwhile[].real) needs a SOURCES row
    # with a publishable licence and a creator, and a label; a clip from a track (meanwhile[].hear) plays a track whose
    # own row and credit lines are checked with the tracks
    for slug in slugs:
        cj = content / slug / "chapter.json"
        if not cj.exists():
            continue
        for m in json.loads(cj.read_text()).get("meanwhile", []):
            r = m.get("real")
            if not r:
                continue
            row = srcs.get(r.get("source"), {})
            miss = [w for w, ok in (("SOURCES row", bool(row)), ("licence", row.get("licence_class") in PUBLISHABLE
                                    and bool(row.get("licence", "").strip())), ("credit (creator)", bool(row.get("creator", "").strip())),
                                    ("label", bool(str(r.get("label", "")).strip()))) if not ok]
            print(f"{'MISS' if miss else 'ok  '}  {slug}/meanwhile {m.get('id')}: clip from {r.get('source')}"
                  + (f" without {', '.join(miss)}" if miss else ""))
            if miss:
                bad.append(f"{slug}/meanwhile {m.get('id')} clip: no {', '.join(miss)}")
    print(f"check-credits: {n} Musopen-session item(s); {len(set(bad))} credit(s) without the tagged performer or licence"
          + (": " + "; ".join(sorted(set(bad))[:8]) if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
