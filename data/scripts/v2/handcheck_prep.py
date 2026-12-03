"""Prepare the OMR hand-check packets (reports/v2/omr/HANDCHECK.md): for every admitted OMR movement, in hash order
(salt `handcheck`), the scan pages Audiveris names in `source-sheet-N` (PNG, 110 dpi), the title page (page 1), and a
bar-by-bar listing of the first 9 bars of every staff of the exported MusicXML as music21 reads it.

  .venv/bin/python -I scripts/v2/handcheck_prep.py [--out work/v2/handcheck]
Writes <out>/order.csv and <out>/<n>_<id-safe>/{page-*.png, title.png, omr_bars.txt}. Reads only; edits nothing.
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import subprocess
import sys
import zipfile

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402
from mtdata.sources_omr import omr_rows  # noqa: E402

DUR = {4.0: "w", 3.0: "h.", 2.0: "h", 1.5: "q.", 1.0: "q", 0.75: "e.", 0.5: "e", 0.375: "s.", 0.25: "s",
       0.125: "t", 6.0: "w.", 0.1875: "t."}


def sheets(xml: bytes) -> list[int]:
    return sorted({int(n) for n in re.findall(rb'name="source-sheet-(\d+)"', xml)})


def listing(path: str, bars: int = 9) -> str:
    from music21 import converter
    s = converter.parse(path, forceSource=True)
    out = []
    for pi, part in enumerate(s.parts, 1):
        ms = list(part.getElementsByClass("Measure"))[:bars]
        for m in ms:
            hdr = []
            for c in m.getElementsByClass("Clef"):
                hdr.append(f"clef {c.sign}{c.line}")
            for k in m.getElementsByClass("KeySignature"):
                hdr.append(f"key {k.sharps:+d} sharps")
            for t in m.getElementsByClass("TimeSignature"):
                hdr.append(f"time {t.ratioString}")
            evs = []
            for v in (m.voices or [m]):
                vs = []
                for n in v.notesAndRests:
                    if n.duration.isGrace:
                        continue
                    q = float(n.duration.quarterLength)
                    d = DUR.get(q, f"{n.duration.quarterLength}q")
                    if n.duration.tuplets:
                        d += f"(tuplet {n.duration.tuplets[0].numberNotesActual}:{n.duration.tuplets[0].numberNotesNormal})"
                    tie = f" tie-{n.tie.type}" if n.tie else ""
                    if n.isRest:
                        vs.append(f"rest {d}")
                    else:
                        vs.append("+".join(p.nameWithOctave for p in n.pitches) + f" {d}{tie}")
                evs.append(" | voice: " + ", ".join(vs) if len(m.voices) > 1 else ", ".join(vs))
            out.append(f"part {pi} bar {m.number} (len {float(m.duration.quarterLength)} q)"
                       + (f" [{'; '.join(hdr)}]" if hdr else "") + ": " + " ".join(evs))
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DATA, "work", "v2", "handcheck"))
    a = ap.parse_args()
    rows = [r for r in omr_rows() if r["role"] == "train"]
    adm = {m["id"] for m in csv.DictReader(open(os.path.join(DATA, "reports/v2/omr/movements.csv")))
           if m["set"] == "train"}
    rows = sorted((r for r in rows if r["id"] in adm), key=lambda r: F.order("handcheck", r["id"]))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "order.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "id", "dir", "catalogue_year", "title", "sheets"])
        for n, r in enumerate(rows, 1):
            p = os.path.join(DATA, r["source_path"])
            with zipfile.ZipFile(p) as z:
                xml = b"".join(z.read(x) for x in z.namelist() if x.endswith(".xml") and "META" not in x)
            sh = sheets(xml)
            d = os.path.join(a.out, f"{n:02d}_" + re.sub(r"[^A-Za-z0-9]+", "_", r["id"])[:60])
            os.makedirs(d, exist_ok=True)
            key = r["id"].split(":")[1]
            pdf = os.path.join(DATA, "raw", "scans", "loc" if key.startswith("loc") else "imslp-ia", key + ".pdf")
            for s in ([1] + sh[:2]):
                name = "title" if s == 1 and s not in sh[:2] else f"page-{s}"
                subprocess.run(["pdftoppm", "-r", "110", "-gray", "-png", "-f", str(s), "-l", str(s), "-singlefile",
                                pdf, os.path.join(d, name)], check=True, capture_output=True)
            sysinfo = re.findall(rb'name="source-sheet-(\d+)">([^<]*)<', xml)
            open(os.path.join(d, "systems.txt"), "w").write(
                "movement starts on page/sheet:system(s) as Audiveris numbers them (systems counted from the top):\n"
                + "\n".join(f"page {a.decode()}: systems {b.decode()}" for a, b in sysinfo) + "\n")
            open(os.path.join(d, "omr_bars.txt"), "w").write(listing(p))
            w.writerow([n, r["id"], os.path.relpath(d, DATA), r["year"], r["title"], " ".join(map(str, sh))])
            print(n, r["id"], sh)


if __name__ == "__main__":
    main()
