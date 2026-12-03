"""MusicXML for the model's samples shown on the line: exactly the final report's list (a) (director's ruling,
2026-11-25; docs/PREREGISTRATION.md Amendment 2: "every report and page shows list (a) first"). The ids are READ from
the report (examples.arms.A.first_by_id), never recomputed; each sample's ABC is read from the generation run named
there, converted with the studio's own loader (read-only import of studio/src), and beamed as tools/to-musicxml.py does.

  <studio venv python> -I tools/list-a-xml.py --studio-src <studio/src> --report <writeup/sources/phase1/main1909/report.json> \
      --runs-root <dir holding runs/> --out .work/xml
  then: tools/reduce-samples.py .work/xml, and tools/build-line.mjs (it reads <out>/list-a.json for the ids and order)

Writes <out>/<id>.musicxml (or <id>.unreadable.json when the loader finds no notes), <out>/list-a.json (the ids in
the report's order, the report's sha256, the rule's text) and nothing else. Phase one, arm A only: v2 and Experiment C
ids are refused by name.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--studio-src", type=Path, required=True)
ap.add_argument("--report", type=Path, required=True)
ap.add_argument("--runs-root", type=Path, required=True, help="the folder the report's runs/... paths are relative to")
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()

raw = a.report.read_bytes()
rep = json.loads(raw)
first = rep["examples"]["arms"]["A"]["first_by_id"]
ids = [e["sample_id"] for e in first]
if len(ids) != 10 or len(set(ids)) != 10:
    raise SystemExit(f"list-a-xml: the report's list (a) has {len(ids)} ids, expected 10 distinct")
for i in ids:
    if not re.fullmatch(r"A-ts0-step788-[\w-]+", i) or re.search(r"v2|expc|experiment_c", i, re.I):
        raise SystemExit(f"list-a-xml: {i} is not a phase-one arm A sample")

sys.path.insert(0, str(a.studio_src))
from studio.load import load_text  # noqa: E402
import music21  # noqa: E402


def beam_runs(m):
    """Each run of consecutive eighths beamed in twos, an odd run ending in a three (as tools/to-musicxml.py)."""
    run = []

    def flush():
        n = len(run)
        if n >= 2:
            sizes = [2] * (n // 2)
            if n % 2:
                sizes[-1] = 3
            k0 = 0
            for k in sizes:
                grp = run[k0:k0 + k]; k0 += k
                for j, x in enumerate(grp):
                    x.beams = music21.beam.Beams()
                    x.beams.append("start" if j == 0 else "stop" if j == k - 1 else "continue")
        run.clear()
    for x in m.notesAndRests:
        if isinstance(x, music21.note.NotRest) and abs(x.duration.quarterLength - 0.5) < 1e-6 and not x.duration.tuplets:
            run.append(x)
        else:
            flush()
    flush()


a.out.mkdir(parents=True, exist_ok=True)
for e in first:
    sid, src = e["sample_id"], a.runs_root / e["path"]
    abc = src.read_text(encoding="utf-8")
    try:
        xml = load_text(abc, ".abc", tolerant=True).data
        sc = music21.converter.parseData(xml, format="musicxml")
        n_notes = len(sc.recurse().notes)
    except Exception as ex:   # the loader could not read it as music: it stays in the count, as text
        n_notes, sc, err = 0, None, f"{type(ex).__name__}: {str(ex)[:160]}"
    if not n_notes:
        (a.out / f"{sid}.unreadable.json").write_text(json.dumps({"id": sid, "abc_head": abc[:420], "abc_chars": len(abc), "voices": abc.count("\nV:")}), encoding="utf-8")
        print(sid, "unreadable"); continue
    for part in sc.parts:
        for m in part.getElementsByClass("Measure"):
            for x in m.notesAndRests:
                if isinstance(x, music21.note.NotRest):
                    x.beams = music21.beam.Beams()
            beam_runs(m)
    out = music21.musicxml.m21ToXml.GeneralObjectExporter(sc).parse().decode("utf-8")
    (a.out / f"{sid}.musicxml").write_text(out, encoding="utf-8")
    full = a.out / "full" / f"{sid}.musicxml"   # a fresh conversion replaces any earlier original of this id
    if full.exists():
        full.unlink()
    print(sid, len(sc.parts), "parts", n_notes, "notes")
(a.out / "list-a.json").write_text(json.dumps({
    "ids": ids, "report": "writeup/sources/phase1/main1909/report.json", "report_sha256": hashlib.sha256(raw).hexdigest(),
    "rule": rep["examples"]["rule"], "label": "the first ten coherent pieces, unselected"}, indent=1), encoding="utf-8")
print("list (a):", ", ".join(i[-7:] for i in ids))
