"""Two-staff reductions of the model's many-voice samples, for the line (owner, 2026-11-25: samples 8 and 9 showed a
blank strip). Six of the ten phase-one samples are written in 25 to 32 voices; fitted to the line's one strip, their
engraving shrank to a smudge. Here every voice of such a sample is gathered onto two staves (pitches from middle C up
on the treble staff, below it on the bass), keeping every pitch, onset, duration and bar line, so what is drawn is
still all the model wrote, and the roll and the sound (built from the same notes) are unchanged apart from unisons
between voices sounding once. Samples of one or two voices are left as they are.

  <studio venv python> -I tools/reduce-samples.py .work/xml        (writes <id>.musicxml, keeps the original in full/)

The page labels a reduced sample as a reduction of its N voices (tools/build-line.mjs reads <id>.reduced.json).
"""
import copy
import json
import sys
from pathlib import Path

import music21
from music21 import chord, clef, layout, note, stream

MIDDLE_C = 60


def beam_runs(m):
    """Each run of consecutive eighths beamed in twos, an odd run ending in a three (as tools/to-musicxml.py)."""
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


def half(el, hi):
    """The part of a chordified event on one staff: a chord, a note, or a rest of the same length."""
    ps = []
    if isinstance(el, chord.Chord):
        seen = set()
        for p in el.pitches:
            if (p.midi >= MIDDLE_C) == hi and p.midi not in seen:
                seen.add(p.midi); ps.append(p)
    d = copy.deepcopy(el.duration)
    if not ps:
        r = note.Rest(); r.duration = d; return r
    x = note.Note(ps[0]) if len(ps) == 1 else chord.Chord(sorted(ps, key=lambda p: p.midi))
    x.duration = d
    # no ties carried over: a chordified chord's tie belongs to some of its voices only, and left open it was drawn as a
    # straight line to the strip's end (design QA HM2); only the reduction's own splits are tied (split())
    return x


SIMPLE = [4.0, 3.0, 2.0, 1.5, 1.0, 0.75, 0.5, 0.375, 0.25, 0.1875, 0.125, 0.0625]


def split(x):
    """An event no single note can write (the model's over-long bars hold rests of 17 or 20 beats) as tied pieces."""
    if x.duration.type not in ("complex", "inexpressible") and x.duration.quarterLength <= 4.0:
        return [x]
    ql, parts = x.duration.quarterLength, []
    while ql > 1e-6:
        q = next((v for v in SIMPLE if v <= ql + 1e-6), None)
        if q is None:
            break
        parts.append(q); ql -= q
    out = []
    for k, q in enumerate(parts):
        y = copy.deepcopy(x); y.duration = music21.duration.Duration(q)
        if not isinstance(y, note.Rest) and len(parts) > 1:
            y.tie = music21.tie.Tie("start" if k == 0 else "stop" if k == len(parts) - 1 else "continue")
        out.append(y)
    return out


def reduce(sc):
    ch = sc.chordify()
    up, lo = stream.PartStaff(), stream.PartStaff()
    for k, m in enumerate(ch.getElementsByClass(stream.Measure)):
        mu, ml = stream.Measure(number=m.number), stream.Measure(number=m.number)
        if k == 0:
            mu.insert(0, clef.TrebleClef()); ml.insert(0, clef.BassClef())
        for ts in m.getElementsByClass(music21.meter.TimeSignature):
            mu.insert(ts.offset, copy.deepcopy(ts)); ml.insert(ts.offset, copy.deepcopy(ts))
        for ks in m.getElementsByClass(music21.key.KeySignature):
            mu.insert(ks.offset, copy.deepcopy(ks)); ml.insert(ks.offset, copy.deepcopy(ks))
        for el in m.notesAndRests:
            for hi, mm in ((True, mu), (False, ml)):
                off = el.offset
                for x in split(half(el, hi)):
                    mm.insert(off, x); off += x.duration.quarterLength
        if m.rightBarline is not None:
            mu.rightBarline = copy.deepcopy(m.rightBarline); ml.rightBarline = copy.deepcopy(m.rightBarline)
        for mm in (mu, ml):
            beam_runs(mm)
        up.append(mu); lo.append(ml)
    out = stream.Score()
    out.insert(0, up); out.insert(0, lo)
    out.insert(0, layout.StaffGroup([up, lo], symbol="brace", barTogether=True))
    return out


def main():
    d = Path(sys.argv[1])
    for f in sorted(d.glob("A-ts0-step788-*.musicxml")):
        full = d / "full" / f.name   # the sample as first written, all its parts (the line build does not read full/)
        src = full if full.exists() else f
        sc = music21.converter.parse(str(src))
        n = len(sc.parts)
        if n <= 2:
            print(f.name, n, "voices: kept"); continue
        if not full.exists():
            full.parent.mkdir(exist_ok=True)
            full.write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
        red = reduce(sc)
        for sp in list(red.recurse().getElementsByClass(music21.spanner.Spanner)):   # slurs and the like: none in a reduction
            red.remove(sp, recurse=True)
        ex = music21.musicxml.m21ToXml.GeneralObjectExporter(red)
        ex.makeNotation = False   # the model's over-long bars stay as written (re-barring them failed in makeTies)
        xml = ex.parse().decode("utf-8")
        f.write_text(xml, encoding="utf-8")
        f.with_name(f.name.replace(".musicxml", ".reduced.json")).write_text(json.dumps({"voices": n, "staves": 2}), encoding="utf-8")
        print(f.name, n, "voices -> 2 staves")


if __name__ == "__main__":
    main()
