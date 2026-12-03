"""Chopin, Waltz in C-sharp minor, Op. 64 No. 2, for Reading music H: PDMX's CC0 MusicXML (file cLD5, MuseScore 3.6.2)
corrected against the first edition (Paris: Brandus, [1847], plate B. et Cie. 4743; BnF via IMSLP #400822,
sha256 13977584...1296b), as read bar by bar in handoff/lanes/studio-reading/chopin-edition-check.{md,json}
(2026-11-29). Every change is asserted against the note it replaces, so a fix that misses its note stops the script.

    uv run python -I tools/reading/fix_waltz.py OUT.musicxml

- notes: the 44 fixes (wrong pitches; the C-flats of the Più lento that file cLD5 wrote under six flats; three chords
  the transcription dropped); the key at bar 65 is five flats (D-flat major), as printed;
- spelling: the 23 spellings the edition prints (F-double-sharp, C-double-sharp, B and E naturals, F-flat) checked;
- dynamics: only pp at bars 49, 114 and 178, as printed (the transcription's mp/p at 0, 65, 98 and 130 are not in it);
- tempo words: the edition's six ("Tempo giusto." ... "Più mosso." at 162), none at bar 33;
- pedal: "Ped." and its release as printed, bar by bar (the transcription's "(ped. simile)" texts removed);
- accidentals: drawn as a print draws them (a sign where the alteration changes within the bar, or differs from the key;
  none on a tied continuation);
- title and dedication as printed ("Valse", "à Madame la Baronne Nathaniel de Rothschild").
Removed: the transcriber's fingerings and the part name MuseScore writes ("Grand Piano").
- the key changes draw the cancelling naturals (bars 65 and 98) and bars 39, 104 and 168 carry their accent on the second
  note, G-sharp 3, as printed; hairpins follow the edition's list (from the first beat of the first bar to the last beat
  of the last; the reading lane's lesson 6 found the transcription's at 5-6 and 19-20 not printed and 130-161 missing).
Kept from the transcription: slurs,
ottavas (the edition's six spans), staccatos, bar 190's A4 and bar 94's G naturals (the Breitkopf Gesamtausgabe's
readings, the edition check's recommendation).
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "sources/raw/pdmx/picked/mxl/2/30/QmcLD5nSpk46FHRpSgh3cnPnKGWqJnARZ9si9ZHMUSrkvT.mxl"
SRC_SHA = "22055648451f9a5ccb0e51c0dc8e00178df978258b32669be688208522611a72"
CHECK = ROOT.parent / "handoff/lanes/studio-reading/chopin-edition-check.json"
STEP = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ACC = {-2: "flat-flat", -1: "flat", 0: "natural", 1: "sharp", 2: "double-sharp"}


def parse_pitch(s: str):
    import re
    m = re.fullmatch(r"([A-G])(##|#|bb|b)?(-?\d)", s)
    alter = {"##": 2, "#": 1, "bb": -2, "b": -1, None: 0}[m.group(2)]
    return m.group(1), alter, int(m.group(3))


def midi_of(n):
    p = n.find("pitch")
    if p is None:
        return None
    return 12 * (int(p.findtext("octave")) + 1) + STEP[p.findtext("step")] + int(float(p.findtext("alter") or 0))


def set_pitch(n, step, alter, octave):
    p = n.find("pitch")
    if p is None:  # a rest becomes a note
        r = n.find("rest")
        idx = list(n).index(r)
        n.remove(r)
        p = ET.Element("pitch")
        n.insert(idx, p)
    for c in list(p):
        p.remove(c)
    ET.SubElement(p, "step").text = step
    if alter:
        ET.SubElement(p, "alter").text = str(alter)
    ET.SubElement(p, "octave").text = str(octave)


def walk(meas):
    """(element, staff, onset in divisions, is_chord_member, is_grace) for each note, in document order."""
    pos, last = 0, 0
    for e in list(meas):
        if e.tag == "backup":
            pos -= int(e.findtext("duration"))
        elif e.tag == "forward":
            pos += int(e.findtext("duration"))
        elif e.tag == "note":
            ch, gr = e.find("chord") is not None, e.find("grace") is not None
            on = last if ch else pos
            if not ch:
                last = pos
            yield e, e.findtext("staff") or "1", on, ch, gr
            if not ch and not gr:
                pos += int(e.findtext("duration") or 0)


def position_index(meas, target, staff=None):
    """The child index before which an element at `target` divisions belongs: the first note (not a chord member,
    not grace) starting there, in the given staff when it has one."""
    pos = 0
    for i, e in enumerate(list(meas)):
        if e.tag == "backup":
            pos -= int(e.findtext("duration"))
        elif e.tag == "forward":
            pos += int(e.findtext("duration"))
        elif e.tag == "note":
            ch, gr = e.find("chord") is not None, e.find("grace") is not None
            if not ch and not gr and pos == target and (staff is None or (e.findtext("staff") or "1") == staff):
                return i
            if not ch and not gr:
                pos += int(e.findtext("duration") or 0)
    if staff is not None:
        return position_index(meas, target, None)
    return None


def place(meas, el, target, staff=None):
    """Insert a direction at `target` divisions: before the note that starts there, or after the last note that
    starts before it, with a MusicXML <offset> for the rest (a held note under a pedal release, bar 64)."""
    i = position_index(meas, target, staff)
    if i is not None:
        meas.insert(i, el)
        return 0
    pos, best = 0, None
    for k, e in enumerate(list(meas)):
        if e.tag == "backup":
            pos -= int(e.findtext("duration"))
        elif e.tag == "forward":
            pos += int(e.findtext("duration"))
        elif e.tag == "note":
            ch, gr = e.find("chord") is not None, e.find("grace") is not None
            if not ch and not gr:
                if pos <= target and (best is None or pos >= best[1]):
                    best = (k, pos)
                pos += int(e.findtext("duration") or 0)
    assert best is not None, (meas.get("number"), target)
    off = ET.SubElement(el, "offset")
    off.text = str(target - best[1])
    meas.insert(best[0], el)
    return target - best[1]


def direction(kind: str, staff: str, placement: str, **kw):
    d = ET.Element("direction", placement=placement)
    dt = ET.SubElement(d, "direction-type")
    if kind == "dynamics":
        ET.SubElement(ET.SubElement(dt, "dynamics"), kw["mark"])
    elif kind == "words":
        w = ET.SubElement(dt, "words", {"font-weight": "bold"} if kw.get("bold") else {})
        w.text = kw["text"]
    elif kind == "pedal":
        ET.SubElement(dt, "pedal", type=kw["type"], line="no", sign="yes")
    ET.SubElement(d, "staff").text = staff
    return d


def fix(out: Path) -> dict:
    got = hashlib.sha256(SRC.read_bytes()).hexdigest()
    assert got == SRC_SHA, got
    ck = json.loads(CHECK.read_text(encoding="utf-8"))
    z = zipfile.ZipFile(SRC)
    name = next(n for n in z.namelist() if n.endswith(".xml") and not n.startswith("META"))
    root = ET.fromstring(z.read(name))
    part = root.find("part")
    M = {int(m.get("number")): m for m in part.findall("measure")}
    log = []

    # ---- notes
    for f in ck["fixes"]:
        m = M[f["bar"]]
        st, on, (step, alter, octave) = str(f["staff"]), f["onset_div"], parse_pitch(f["to"])
        notes = list(walk(m))
        if f["from_midi"] is not None:
            hits = [e for e, s, o, ch, gr in notes if s == st and o == on and midi_of(e) == f["from_midi"] and (gr == (f["dur_div"] == 0))]
            assert hits, (f, [(s, o, midi_of(e)) for e, s, o, ch, gr in notes if s == st])
            set_pitch(hits[0], step, alter, octave)
            log.append(f"bar {f['bar']}: {f['from_midi']} -> {f['to']}")
            continue
        heads = [(e, ch) for e, s, o, ch, gr in notes if s == st and o == on and not gr]
        assert heads, f
        lead = heads[0][0]
        if lead.find("rest") is not None:  # a rest the edition fills with a chord: the rest becomes its first note
            set_pitch(lead, step, alter, octave)
            log.append(f"bar {f['bar']}: rest -> {f['to']}")
            continue
        new = copy.deepcopy(lead)
        for tag in ("notations", "lyric", "tie", "beam", "stem"):
            for c in new.findall(tag):
                new.remove(c)
        if new.find("chord") is None:
            new.insert(0, ET.Element("chord"))
        set_pitch(new, step, alter, octave)
        last = heads[-1][0]
        m.insert(list(m).index(last) + 1, new)
        log.append(f"bar {f['bar']}: + {f['to']} to the chord")

    # ---- keys
    for k in ck["keys"]:
        ks = list(M[k["bar"]].iter("key"))
        if k["bar"] == 0:
            assert ks and all(int(x.findtext("fifths")) == k["fifths"] for x in ks), k
            continue
        assert ks, k
        for x in ks:
            x.find("fifths").text = str(k["fifths"])
        log.append(f"bar {k['bar']}: key fifths {k['fifths']}")

    # ---- the key changes show the old signature cancelled, as the 1847 print draws them (naturals at bars 65 and 98)
    prev = None
    for num in sorted(M):
        for kx in M[num].iter("key"):
            f = int(kx.findtext("fifths"))
            if prev is not None and f != prev and kx.find("cancel") is None:
                c = ET.Element("cancel")
                c.text = str(prev)
                kx.insert(0, c)
                log.append(f"bar {num}: key change cancels {prev}")
            prev = f

    # ---- the accent the edition prints on the second note of bars 39, 104 and 168 (G-sharp 3), not the first (G-sharp 4)
    for b in (39, 104, 168):
        notes = [(e, o) for e, s, o, ch, gr in walk(M[b]) if s == "1" and not gr]
        src = next(e for e, o in notes if o == 0 and midi_of(e) == 68)
        dst = next(e for e, o in notes if o == 12 and midi_of(e) == 56)
        arts = src.find("notations/articulations")
        acc = arts.find("accent")
        assert acc is not None, b
        arts.remove(acc)
        if not len(arts):
            src.find("notations").remove(arts)
        if not len(src.find("notations")):
            src.remove(src.find("notations"))
        nt = dst.find("notations")
        if nt is None:
            nt = ET.SubElement(dst, "notations")
        ar = nt.find("articulations")
        if ar is None:
            ar = ET.SubElement(nt, "articulations")
        ET.SubElement(ar, "accent", placement="below")
        log.append(f"bar {b}: accent moved to G#3")

    # ---- directions: dynamics, words and pedal as the edition prints them; hairpins as its list (bars); ottavas kept
    for m in M.values():
        for d in list(m.findall("direction")):
            kinds = {c.tag for dt in d.findall("direction-type") for c in dt}
            if kinds & {"dynamics", "words", "pedal", "metronome", "wedge"}:
                m.remove(d)
    for dy in ck["dynamics"]:
        m = M[dy["bar"]]
        place(m, direction("dynamics", str(dy["staff"]), "below", mark=dy["mark"]), (dy["beat"] - 1) * 24, str(dy["staff"]))
    for w in ck["tempo_words"]:
        m = M[w["bar"]]
        place(m, direction("words", "1", "above", text=w["text"], bold=True), 0, "1")
    for hp in ck["hairpins"]:  # each from the first beat of its first bar to the end of its last, under the right hand
        a, z = M[hp["from_bar"]], M[hp["to_bar"]]
        wt = "crescendo" if hp["type"] == "cresc" else "diminuendo"
        d = ET.Element("direction", placement="below")
        ET.SubElement(ET.SubElement(d, "direction-type"), "wedge", type=wt)
        ET.SubElement(d, "staff").text = "1"
        place(a, d, 0, "1")
        e = ET.Element("direction", placement="below")
        ET.SubElement(ET.SubElement(e, "direction-type"), "wedge", type="stop")
        ET.SubElement(e, "staff").text = "1"
        place(z, e, 66)
    log.append(f"{len(ck['hairpins'])} hairpins as the edition prints them")
    for p in ck["pedal"]:
        m = M[p["bar"]]
        if place(m, direction("pedal", "2", "below", type=p["type"]), (p["beat"] - 1) * 24):
            log.append(f"bar {p['bar']}: pedal {p['type']} placed by offset")

    # ---- spelling as printed (checked, after the fixes)
    for sp in ck["spelling"]:
        step, alter, octave = parse_pitch(sp["spell"])
        hits = [e for e, s, o, ch, gr in walk(M[sp["bar"]]) if o == sp["onset_div"] and midi_of(e) == sp["midi"]]
        assert hits, sp
        for e in hits:
            p = e.find("pitch")
            assert (p.findtext("step"), int(float(p.findtext("alter") or 0)), int(p.findtext("octave"))) == (step, alter, octave), (sp, ET.tostring(p))

    # ---- accidentals drawn as printed
    key_alt: dict[str, int] = {}
    order = "FCGDAEB"
    for num in sorted(M):
        m = M[num]
        for k in m.iter("key"):
            fifths = int(k.findtext("fifths"))
            key_alt = {s: (1 if fifths > 0 else -1) for s in (order[:fifths] if fifths > 0 else order[::-1][:-fifths])}
        state: dict[tuple[str, str, int], int] = {}
        for e, s, o, ch, gr in sorted(walk(m), key=lambda t: t[2]):
            p = e.find("pitch")
            for a in e.findall("accidental"):
                e.remove(a)
            if p is None:
                continue
            step, alt, octv = p.findtext("step"), int(float(p.findtext("alter") or 0)), int(p.findtext("octave"))
            tied_on = any(t.get("type") == "stop" for t in e.findall("tie"))
            want = state.get((s, step, octv), key_alt.get(step, 0))
            if not tied_on and alt != want:
                acc = ET.Element("accidental")
                acc.text = ACC[alt]
                kids = list(e)
                after = max((kids.index(c) for c in kids if c.tag in ("pitch", "duration", "tie", "voice", "type", "dot")), default=0)
                e.insert(after + 1, acc)
            if not tied_on:
                state[(s, step, octv)] = alt

    # ---- what MuseScore added: the part's name ("Grand Piano", "Pno.") and the transcriber's fingerings, which a
    # solo-piano print of 1847 does not carry and which crowd a score a newcomer reads
    for sp in root.iter("score-part"):
        for tag in ("part-name", "part-abbreviation"):
            for e in sp.findall(tag):
                e.set("print-object", "no")
                e.text = ""
        for e in list(sp.findall("part-name-display")) + list(sp.findall("part-abbreviation-display")):
            sp.remove(e)
    nfing = 0
    for tech in root.iter("technical"):
        for f in tech.findall("fingering"):
            tech.remove(f)
            nfing += 1
    log.append(f"{nfing} fingerings removed")

    # ---- title and dedication as printed
    words = [c for c in root.iter("credit-words")]
    for c in words:
        if c.text and "Rothschild" in c.text:
            c.text = "à Madame la Baronne Nathaniel de Rothschild"
    root.find("work/work-title") is not None and setattr(root.find("work/work-title"), "text", "Valse")
    out.write_text(ET.tostring(root, encoding="unicode"), encoding="utf-8")
    return {"changes": log, "notes": sum(1 for _ in root.iter("note")), "pedal": sum(1 for _ in root.iter("pedal")),
            "dynamics": sum(1 for _ in root.iter("dynamics")), "words": [w.text for w in root.iter("words")],
            "accidentals": sum(1 for _ in root.iter("accidental"))}


if __name__ == "__main__":
    res = fix(Path(sys.argv[1]))
    print(json.dumps({k: (v if k != "changes" else len(v)) for k, v in res.items()}, ensure_ascii=False))
