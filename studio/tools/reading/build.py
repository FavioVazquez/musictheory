"""Engravings for the Reading music track (reading lane spec, handoff/plans/reading-music-STUDIO-SPEC.md, 2026-11-29):
each piece's excerpt as MusicXML, then `studio render --assets` (score.svg, notes.json, the render's audio) into
out/reading/<id>/. Run from studio/: `uv run python -I tools/reading/build.py [ids...]` (inside a scope: scoped.sh).

Sources (sha256 checked before use):
- fur-elise: Mutopia 931 (Beethoven, WoO 59; Breitkopf & Härtel 1888; public domain), from the pickup through bar 24
  (both repeats with their endings, drawn as signs; the render plays the repeats).
- sym5-opening: Mutopia 941 (Beethoven, Symphony No. 5, I; Breitkopf & Härtel 1862-65; public domain), bars 1-24,
  all twelve staves. Two staff labels are the source's slips, corrected here: staff 6 is printed "Corni in Es." (the
  trumpets' file repeats the horns' label; Beethoven writes Trombe in C) and staff 12 "Basoo." (Basso).
- Pieces whose LilyPond the reading lane writes (k265-theme, ode-theme) are taken from its worktree when present.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "sources" / "raw"
OUT = ROOT / "out" / "reading"
WORK = ROOT / "out" / "reading" / "_work"
READING = Path("<repo>/course/content/reading/scores")

PIECES = {
    "fur-elise": {"src": RAW / "mutopia/931/fur_Elise_WoO59.ly", "sha256": "828a7bd1b42e441fe1b0eb0389ba46f1502dab28bbe488389e635fb446ba7a67",
                  "bars": (0, 24), "tempo": True, "instrument": "piano"},
    "sym5-opening": {"src": RAW / "mutopia/941/lys/Symphony5_1-lys/Symphony5_1.ly", "zip": RAW / "mutopia/941/Symphony5_1-lys.zip",
                     "sha256": "a0165591776ac4f277ff4331b075774d739639726f26f162aad57761554abf80", "bars": (1, 24), "tempo": True,
                     "instrument": "flute,oboe,clarinet,bassoon,horn,trumpet,timpani,violin,violin,viola,cello,contrabass",
                     "labels": {6: "Trombe in C.", 12: "Basso."}},
    "k265-theme": {"src": READING / "k265-theme.ly", "bars": None, "tempo": False, "tempo_bpm": 92, "instrument": "piano"},  # no tempo in either source: quarter = 92 (reading lane: 88-96)
    "ode-theme": {"src": READING / "ode-theme.ly", "bars": None, "tempo": True, "instrument": "piano"},  # its own \tempo 2 = 80
    # chapter 0's Prelude engraved again (stems by voice, the last chord's fermata and roll, accidentals as printed) from
    # the course's render input and settings; its verified sync is carried onto the new ids (tools/remap_sync.py)
    "bwv846": {"src": ROOT / "sources/raw/course/bwv846-wtk1-prelude1.ly", "sha256": "224ce02b478668fc6771060993d86c9c41fe6ea94682b1839350ff296c156131",
               "bars": None, "tempo": False, "repeats": "written", "soundfont": "soundfonts/MuseScore_General.sf2", "reverb": "dry",
               "remap": Path("<repo>/course/work/how-to-listen/bwv846")},
}


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def excerpt(xml: str, first: int, last: int, labels: dict | None = None) -> str:
    """Keep the measures numbered first..last in every part (MusicXML numbers: a pickup is 0), relabel parts by their
    1-based position, and end on a plain bar line."""
    ET.register_namespace("", "")
    root = ET.fromstring(xml)
    for k, sp in enumerate(root.iter("score-part"), start=1):
        if labels and k in labels:
            sp.find("part-name").text = labels[k]
    for part in root.findall("part"):
        ms = part.findall("measure")
        keep = [m for m in ms if first <= int(m.get("number")) <= last]
        if not keep:
            raise SystemExit(f"no measures {first}-{last}")
        for m in ms:
            if m not in keep:
                part.remove(m)
        # the first kept measure must carry the attributes (clef, key, time, divisions) in force there
        if keep[0] is not ms[0]:
            raise SystemExit("an excerpt that does not start at the first measure needs its attributes carried; not needed yet")
        lastm = keep[-1]
        for b in lastm.findall("barline"):
            if b.get("location") == "right" and b.find("repeat") is None and b.find("ending") is None:
                lastm.remove(b)
    return ET.tostring(root, encoding="unicode")


def build(pid: str) -> Path:
    from studio.lily import ly_to_musicxml  # noqa: PLC0415

    P = PIECES[pid]
    src: Path = P["src"]
    if not src.exists():
        raise SystemExit(f"{pid}: {src} not there yet")
    if P.get("sha256"):
        got = sha256(P.get("zip") or src)
        if got != P["sha256"]:
            raise SystemExit(f"{pid}: sha256 {got} is not the recorded {P['sha256']}")
    xml = ly_to_musicxml(src, tempo=P["tempo"], repeats=P.get("repeats", "signs"))
    if P.get("bars") or P.get("labels"):
        a, b = P.get("bars") or (0, 10**6)
        xml = excerpt(xml, a, b, P.get("labels"))
    WORK.mkdir(parents=True, exist_ok=True)
    mx = WORK / f"{pid}.musicxml"
    mx.write_text(xml, encoding="utf-8")
    out = OUT / pid
    out.mkdir(parents=True, exist_ok=True)
    cmd = ["studio", "render", str(mx), "--id", pid, "--assets", "--audio", "opus", "--out", str(out / "index.html"), "--jobs", "1",
           "--reverb", P.get("reverb", "room")]  # opus: index/audio-0.ogg, what the course's build reads for a render track
    if P.get("instrument"):
        cmd += ["--instrument", P["instrument"]]
    if P.get("tempo_bpm"):
        cmd += ["--tempo-bpm", str(P["tempo_bpm"])]
    if P.get("soundfont"):
        cmd += ["--soundfont", str(ROOT / P["soundfont"])]
    subprocess.run(cmd, check=True)
    if P.get("remap"):
        old = P["remap"]
        subprocess.run([sys.executable, str(ROOT / "tools/remap_sync.py"), str(old / "index/notes.json"), str(old / "sync.json"),
                        str(out / "index/notes.json"), str(out / "sync.json")], check=True)
    from studio.engrave import stem_problems  # noqa: PLC0415
    sp = stem_problems((out / "index/score.svg").read_text(encoding="utf-8"))
    assert sp["layer1_down"] == 0 and sp["layer2_up"] == 0, (pid, sp)
    meta = {"id": pid, "studio_sha": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
            "stems": {k: v for k, v in sp.items() if k != "where"}, "source": str(src.relative_to(ROOT)) if src.is_relative_to(ROOT) else str(src), "source_sha256": sha256(P.get("zip") or src),
            "musicxml_sha256": sha256(mx), "bars": P.get("bars"), "labels_corrected": P.get("labels")}
    (out / "build.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    for pid in sys.argv[1:] or [k for k in PIECES if PIECES[k]["src"].exists()]:
        print(pid, "->", build(pid))
