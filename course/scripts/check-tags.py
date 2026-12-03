"""Tag check (director ruling 2026-11-26, EFF Open Audio License): for every MP3 the build cuts from a source whose
licence class asks for attribution in the file (build.py TAGGED: OAL), track or explorer clip, the shipped ID3 tags
equal the source file's own tags, nothing added and nothing dropped (keys compared case-insensitively, values exactly).
Prints each compared tag; exits 1 on any difference or a missing file.

    .venv/bin/python scripts/check-tags.py [OUT_DIR] [slug ...]       (default OUT_DIR: $COURSE_OUT or out)
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
TAGGED = {"OAL"}   # as build.py


def tags(path: Path, stream: bool) -> dict:
    """The file's tags: container tags (ID3) or, for an Ogg source, the audio stream's Vorbis comments as well."""
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags:stream_tags", "-of", "json", str(path)],
                       capture_output=True, text=True, errors="replace", check=True)
    j = json.loads(r.stdout)
    out = dict(j.get("format", {}).get("tags", {}))
    if stream:
        for s in j.get("streams", []):
            out.update(s.get("tags", {}))
    return {k.lower(): v for k, v in out.items()}


def main():
    args = sys.argv[1:]
    out = Path(args.pop(0)) if args and Path(args[0]).is_dir() else Path(os.environ.get("COURSE_OUT") or COURSE / "out")
    slugs = args or sorted(p.name for p in out.iterdir() if (p / "index.html").exists())
    srcs = {r["id"]: r for r in csv.DictReader(open(COURSE / "assets" / "SOURCES.csv", newline="", encoding="utf-8"))}
    bad, n = [], 0
    for slug in slugs:
        cj = COURSE / "content" / slug / "chapter.json"
        if not cj.exists():
            continue
        data = json.loads(cj.read_text())
        cut = [(t["id"], t["source"]) for t in data.get("tracks", []) if not t.get("render")]
        cut += [(f"real-{i['id']}", i["real"]["source"]) for i in (data.get("band") or {}).get("instruments", []) if i.get("real")]
        for name, sid in cut:
            if srcs[sid].get("licence_class") not in TAGGED:
                continue
            n += 1
            shipped = out / slug / "media" / f"{name}.mp3"
            src = COURSE / srcs[sid]["local_path"]
            if not shipped.exists():
                bad.append(f"{slug}/{name}: no built file")
                continue
            a, b = tags(src, True), tags(shipped, False)
            for k in sorted(set(a) | set(b)):
                same = a.get(k) == b.get(k)
                print(f"{'ok  ' if same else 'DIFF'}  {slug}/{name}  {k}: source {a.get(k)!r} / shipped {b.get(k)!r}")
                if not same:
                    bad.append(f"{slug}/{name} {k}")
    print(f"check-tags: {n} file(s) cut from a source that keeps its tags; {len(bad)} difference(s)" + (": " + "; ".join(bad[:6]) if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
