"""Q-SHIPPED (director, release dry run 2026-11-27): every media file a built chapter ships has its row in
assets/SOURCES.csv. The dry run found american-roots/samples/58/68.mp3, 69.mp3 and 70.mp3 in a stale out-public (built
2026-11-24, before the tuba's explorer range became 26-67) with no row: check-credits reads SOURCES towards the files,
nothing read the files towards SOURCES.

Walks OUT/<chapter>/ (media/, samples/, img/ and any other folder of the chapter) for audio, image, score and MIDI files
and looks each up as "<chapter>/<path>" in SOURCES.csv's id or web_path columns (the build's derived rows), or as a
source's local_path. The shared studio-modules/ folder (code and fonts, credited in its own licence files) is not media.
Usage: check-shipped.py OUT [slug ...]   (every chapter folder in OUT by default). Exit 1 on any file without a row.
"""
import csv
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
MEDIA = {".mp3", ".ogg", ".oga", ".opus", ".wav", ".flac", ".m4a", ".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif",
         ".svg", ".pdf", ".mid", ".midi", ".mp4", ".webm"}
SKIP = {"studio-modules", "fonts"}


def main():
    out = Path(sys.argv[1])
    with open(COURSE / "assets" / "SOURCES.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    known = set()
    for r in rows:
        for k in ("id", "web_path", "local_path"):
            v = (r.get(k) or "").strip().lstrip("/")
            if v:
                known.add(v)
                known.add(v.removeprefix("out/"))
    slugs = sys.argv[2:] or sorted(p.parent.name for p in out.glob("*/index.html") if not p.parent.name.startswith("zz-"))
    bad = 0
    for slug in slugs:
        files = [p for p in (out / slug).rglob("*") if p.is_file() and p.suffix.lower() in MEDIA
                 and not SKIP & set(p.relative_to(out / slug).parts)]
        miss = [p.relative_to(out).as_posix() for p in files if p.relative_to(out).as_posix() not in known]
        for m in sorted(miss, key=lambda s: [int(x) if x.isdigit() else x for x in s.replace(".", "/").split("/")]):
            print(f"FAIL {m}: shipped, no SOURCES.csv row")
        print(f"{'ok  ' if not miss else 'FAIL'} {slug}: {len(files)} media files, {len(miss)} without a row")
        bad += len(miss)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
