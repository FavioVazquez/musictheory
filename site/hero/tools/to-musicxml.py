"""MusicXML for pieces the atlas does not carry as open MEI, converted with the studio's own loaders (read-only
import of studio/src; nothing in studio/ is written).

  <studio venv python> -I tools/to-musicxml.py --studio-src <studio/src> --solace-mid <mutopia solace.mid> \
      --model-showcase <studio out/showcase> --model-id A-ts0-step788-uncond-t1-k0-p1-m0-s100004 --out .work/xml

Solace: Mutopia no. 482, public domain. Preferred: --solace-xml, the studio's engraving from Mutopia's LilyPond source
(studio/src/studio/lily.py, studio commit f70cfe8), which keeps Joplin's spelling (A-flats, not the MIDI's guessed
G-sharps) and his keys (C, the trio in F). Fallback: --solace-mid, the MIDI through music21 (spelling guessed).
Model: a phase-one sample only (arm A, best checkpoint step 788), from the studio's showcase; v2 and Experiment C
outputs are refused by name.
"""
import argparse
import base64
import gzip
import json
import re
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--studio-src", type=Path, required=True)
ap.add_argument("--solace-mid", type=Path)
ap.add_argument("--solace-xml", type=Path, help="the studio's LilyPond-derived MusicXML (preferred)")
ap.add_argument("--model-showcase", type=Path, required=True)
ap.add_argument("--model-id", required=True)
ap.add_argument("--out", type=Path, required=True)
ap.add_argument("--all-samples", action="store_true", help="every phase-one arm A sample in the showcase")
a = ap.parse_args()
if not re.fullmatch(r"A-ts0-step788-[\w-]+", a.model_id) or re.search(r"v2|expc|experiment_c", a.model_id, re.I):
    raise SystemExit("to-musicxml: only phase-one arm A samples are allowed")
sys.path.insert(0, str(a.studio_src))
from studio.load import load_text, midi_to_musicxml  # noqa: E402

a.out.mkdir(parents=True, exist_ok=True)
if a.solace_xml:
    import hashlib
    x = a.solace_xml.read_text(encoding="utf-8")
    if "<score-partwise" not in x:
        raise SystemExit("to-musicxml: --solace-xml is not MusicXML")
    (a.out / "joplin-solace.musicxml").write_text(x, encoding="utf-8")
    print("solace from", a.solace_xml.name, hashlib.sha256(x.encode()).hexdigest()[:16])
elif a.solace_mid:
    (a.out / "joplin-solace.musicxml").write_text(midi_to_musicxml(a.solace_mid), encoding="utf-8")
else:
    raise SystemExit("to-musicxml: give --solace-xml or --solace-mid")

s = (a.model_showcase / "index.html").read_text(encoding="utf-8")
i = s.find('"pieces":') + len('"pieces":')
arr, _ = json.JSONDecoder().raw_decode(s[i:])
# engraving only: the sample's ABC writes every note apart, which printed as rows of single flags. With no metre to
# group by (the page claims none the model did not write), each run of consecutive eighths is beamed in twos, a run of
# odd length ending in a three. Pitches, durations and bar lines are unchanged. (A 4/4 context for makeBeams left the
# off-beat and over-long bars flagged: design lane's gate on a7c7b05.)
import music21  # noqa: E402




def beam_runs(m):
    run = []
    def flush():
        n = len(run)
        if n >= 2:
            sizes = [2] * (n // 2)
            if n % 2:
                sizes[-1] = 3
            i = 0
            for k in sizes:
                grp = run[i:i + k]; i += k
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


def write_sample(mid):
    if not re.fullmatch(r"A-ts0-step788-[\w-]+", mid) or re.search(r"v2|expc|experiment_c", mid, re.I):
        raise SystemExit("to-musicxml: only phase-one arm A samples are allowed")
    e = next(x for x in arr if x["id"] == mid)
    if e["meta"].get("kind") != "generated" or e["meta"].get("arm") != "A":
        raise SystemExit("to-musicxml: not a phase-one arm A sample")
    src = (a.model_showcase / e["src"]).read_text(encoding="utf-8")
    d = json.loads(gzip.decompress(base64.b64decode(re.search(r'"([A-Za-z0-9+/=]{100,})"', src).group(1))))
    if not d.get("abc"):
        raise SystemExit("to-musicxml: sample has no ABC")
    if not e.get("n_notes"):
        # the studio could not read this sample as music either (its showcase has no notes, no bars, no score): record
        # it as unreadable, with the opening of the model's own text, rather than spend music21 on it for an hour
        (a.out / f"{mid}.unreadable.json").write_text(json.dumps({"id": mid, "abc_head": d["abc"][:420], "abc_chars": len(d["abc"]), "voices": d["abc"].count("\nV:")}), encoding="utf-8")
        return
    xml = load_text(d["abc"], ".abc", tolerant=True).data
    sc = music21.converter.parseData(xml, format="musicxml")
    for part in sc.parts:
        for m in part.getElementsByClass("Measure"):
            for x in m.notesAndRests:
                if isinstance(x, music21.note.NotRest):
                    x.beams = music21.beam.Beams()
            beam_runs(m)
    xml = music21.musicxml.m21ToXml.GeneralObjectExporter(sc).parse().decode("utf-8")
    (a.out / f"{mid}.musicxml").write_text(xml, encoding="utf-8")
    (a.out / f"{mid}.meta.json").write_text(json.dumps({"id": mid, "details": e["meta"].get("details")}), encoding="utf-8")


# the line shows one sample at a time; --all-samples writes every phase-one arm A sample of the showcase (ten), so the
# page can step through them all without picking (owner, 2026-11-24)
ids = [a.model_id]
if a.all_samples:
    ids = sorted(x["id"] for x in arr if x.get("meta", {}).get("kind") == "generated" and x.get("meta", {}).get("arm") == "A" and re.fullmatch(r"A-ts0-step788-[\w-]+", x["id"]))
for mid in ids:
    if a.all_samples and (a.out / f"{mid}.musicxml").exists():
        continue   # already written (they do not change)
    write_sample(mid)
print("wrote", sorted(p.name for p in a.out.iterdir()))
