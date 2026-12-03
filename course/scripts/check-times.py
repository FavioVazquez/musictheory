"""Q-TIMES (design CH7-A, gate on f4a176e, 2026-11-27): every m:ss time the text gives for a recorded track is a time the
chapter measured on THAT recording. Ch 7's "How many silences?" answer kept the times of the recording the track used before
(Fulda: 0:44, 1:26, 1:33) after the swap to Mandeal; nothing tied a sentence's times to the recording it describes.

For each chapter: a time (m:ss or m:ss.s) in a text block is bound to the track of the nearest {{hear/visual/ask/clip}} tag
naming one (same block first, then the next tag, then the one before, within the scene). Its anchors are
  - every time in the track's own block of MEASURE.md: the block whose heading, or bold "Used since" line, names the track's
    source id, to the next heading or block naming another source (seconds as written, and less the track's start for a
    track cut from later in its file);
  - the track's structured times in chapter.json (start/end, section bounds, cue times, quiz targets) and the clip and
    visual bounds the text itself gives for that track.
The same anchors check every time in a recorded track's own words in chapter.json (lede, cue titles and texts, section
labels, quiz). A time more than TOL seconds from every anchor is reported: re-measure it on the track's recording and log
it in that recording's MEASURE.md block (a time derived from a bar grid is logged with the grid). Tracks whose source is not a recording (rec-...) are skipped:
a render's times are its notes.json, checked by the build.
Usage: check-times.py [slug ...]   (all chapters with a MEASURE.md by default). Exit 1 on any finding.
"""
import json
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
TOL = 1.0
TIME = re.compile(r"(?<![\d:.])(\d{1,2}):([0-5]\d(?:\.\d+)?)(?![\d:])")
TAG = re.compile(r"\{\{(?:hear|clip)\s+([a-z0-9_:/-]+)(?:\s+([\d.]+)-([\d.]+))?|\{\{visual\s+[a-z]+\s+([a-z0-9_:/-]+)(?:\s+([\d.]+)-([\d.]+))?")
NUM = re.compile(r"(?<![\w.])(-?)(\d{1,4}(?:\.\d+)?)(?![\w:])|(?<![\d:.])(\d{1,2}):([0-5]\d(?:\.\d+)?)")   # "-40.6 dB" is a level (dropped); "240.79-246.55" keeps both ends
SRC = re.compile(r"\brec-[a-z0-9-]+")


def secs(m, s):
    return int(m) * 60 + float(s)


def measure_blocks(text):
    """source id -> anchor seconds, from the heading or bold line that names it to the next one naming another source.
    A "## " heading naming no source ends the block; a "### " heading continues it (a sub-section of the same record); a
    list item naming a source starts that source's block."""
    out, cur = {}, None
    for line in text.splitlines():
        head = line.startswith("#") or line.startswith("**")
        ids = SRC.findall(line)
        if line.startswith("#"):
            cur = ids[0] if ids else (cur if line.startswith("###") else None)
        elif (head or line.startswith("- ")) and ids:      # a list item that names its record ("- Crazy Blues (rec-...)")
            cur = ids[0]
        if cur:
            bag = out.setdefault(cur, set())
            for sg, a, m, s in NUM.findall(line):
                if m:
                    bag.add(secs(m, s))
                elif not sg:
                    bag.add(float(a))
    return out


def blocks(text):
    """(scene index, line number, block text) for each blank-line-separated block."""
    out, buf, start, scene = [], [], 0, 0
    for i, line in enumerate(text.splitlines() + [""], 1):
        if line.startswith("## ") or line.startswith("@@"):
            if buf:
                out.append((scene, start, "\n".join(buf)))
                buf = []
            scene += 1
            continue
        if line.strip():
            if not buf:
                start = i
            buf.append(line)
        elif buf:
            out.append((scene, start, "\n".join(buf)))
            buf = []
    return out


def check(slug):
    d = COURSE / "content" / slug
    cj = json.loads((d / "chapter.json").read_text())
    meas = measure_blocks((d / "MEASURE.md").read_text()) if (d / "MEASURE.md").exists() else {}
    text = (d / "text.md").read_text()
    # a processed recording (scripts/processed.tsv) keeps its original's measured times: no method shifts the timing
    # (zero-phase low-pass; a peaking biquad; the denoiser's output is sample-aligned)
    proc = {}
    pl = d.parent.parent / "scripts" / "processed.tsv"
    for line in (pl.read_text(encoding="utf-8").splitlines() if pl.exists() else []):
        if line.strip() and not line.startswith("#"):
            proc[line.split("\t")[0]] = line.split("\t")[1]
    tracks = {t["id"]: dict(t, source=proc.get(t.get("source", ""), t.get("source", ""))) for t in cj.get("tracks", [])}
    anchors = {}
    for tid, t in tracks.items():
        a = {0.0, float(t.get("end") or 0) - float(t.get("start") or 0)}
        for s in t.get("sections", []):
            a |= {float(s["t0"]), float(s["t1"])}
        a |= {float(c["t"]) for c in t.get("cues", [])}
        a |= {x / 1000 for x in (t.get("quiz") or {}).get("targets", [])}
        st = float(t.get("start") or 0)
        for x in meas.get(t.get("source", ""), ()):
            a |= {x, x - st}
        anchors[tid] = a
    bl = blocks(text)
    tagged = []
    for n, (sc, ln, b) in enumerate(bl):
        ids = []
        for m in TAG.finditer(b):
            tid = m.group(1) or m.group(4)
            lo, hi = (m.group(2), m.group(3)) if m.group(1) else (m.group(5), m.group(6))
            if tid.startswith("ch:"):
                ids.append("ch:")       # another chapter's track: the block's times are about that one, not checked here
            elif tid in tracks:
                ids.append(tid)
                if lo:
                    anchors[tid] |= {float(lo), float(hi)}
        tagged.append(ids)
    bad, seen = [], 0
    for n, (sc, ln, b) in enumerate(bl):
        times = TIME.findall(re.sub(r"\[\[[^\]]*\]\]", "", b))
        if not times:
            continue
        tid = tagged[n][0] if tagged[n] else None
        for k in [n + 1, n - 1, n + 2, n - 2, n + 3]:
            if tid or not (0 <= k < len(bl)) or bl[k][0] != sc:
                continue
            tid = tagged[k][0] if tagged[k] else None
        if not tid or tid == "ch:" or not tracks[tid].get("source", "").startswith("rec-"):
            continue
        if tracks[tid]["source"] not in meas:
            bad.append(f"{slug}:{ln} track {tid}: MEASURE.md has no block for {tracks[tid]['source']}")
            continue
        for m, s in times:
            seen += 1
            t = secs(m, s)
            near = min(anchors[tid], key=lambda a: abs(a - t))
            if abs(near - t) > TOL:
                bad.append(f"{slug}:{ln} track {tid} ({tracks[tid]['source']}): {m}:{s} = {t:g} s, nearest measured {near:g} s")
    for tid, t in tracks.items():     # the guide's own words for the track: cues, lede, section labels, the quiz
        if not t.get("source", "").startswith("rec-") or t["source"] not in meas:
            continue
        strs = [("lede", t.get("lede", ""))] + [(f"cue {c['t']:g}", c.get("title", "") + " " + c.get("text", "")) for c in t.get("cues", [])]
        strs += [(f"section {s['t0']:g}", s.get("label", "")) for s in t.get("sections", [])]
        strs += [("quiz", json.dumps(t.get("quiz") or {}))]
        for where, s in strs:
            for m, x in TIME.findall(re.sub(r"\[\[[^\]]*\]\]", "", s)):
                seen += 1
                v = secs(m, x)
                near = min(anchors[tid], key=lambda a: abs(a - v))
                if abs(near - v) > TOL:
                    bad.append(f"{slug} chapter.json track {tid} {where} ({t['source']}): {m}:{x} = {v:g} s, nearest measured {near:g} s")
    return bad, seen


def main():
    slugs = sys.argv[1:] or sorted(p.parent.name for p in (COURSE / "content").glob("*/MEASURE.md") if not p.parent.name.startswith("zz-"))
    allbad = 0
    for slug in slugs:
        bad, seen = check(slug)
        for b in bad:
            print("FAIL", b)
        print(f"{'ok  ' if not bad else 'FAIL'} {slug}: {seen} track times, {len(bad)} not measured on the track's recording")
        allbad += len(bad)
    sys.exit(1 if allbad else 0)


if __name__ == "__main__":
    main()
