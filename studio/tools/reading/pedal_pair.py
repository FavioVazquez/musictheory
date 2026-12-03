"""H2 of the Reading music spec: the waltz's opening rendered twice, with the sustain pedal as printed (Ped. ... *) and
without it, at the same tempo and loudness (TEACHING rule 6), for lesson 6.

    uv run python -I tools/reading/pedal_pair.py WALTZ.musicxml FIRST LAST OUTDIR

The pedal's times come from Verovio's own MIDI of the same excerpt (its sustain-pedal controller, CC64, from the
score's pedal marks); the notes are the engraving's (studio.engrave), rendered by FluidSynth (studio.synth) once with
those CC64 events and once without; encode() brings each to the same loudness. Writes OUTDIR/with-pedal.mp3,
without-pedal.mp3, score.svg, notes.json and pedal.json (the CC64 events in ms, the bar starts, the check that
Verovio's MIDI and the engraving agree on the notes' times)."""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import excerpt  # noqa: E402


def midi_events(data: bytes):
    """(ms, status, data1, data2) for every channel event of a standard MIDI file, ticks turned to ms with its tempo map."""
    assert data[:4] == b"MThd"
    div = int.from_bytes(data[12:14], "big")
    pos, tracks = 14, []
    while pos < len(data):
        ln = int.from_bytes(data[pos + 4:pos + 8], "big")
        tracks.append(data[pos + 8:pos + 8 + ln])
        pos += 8 + ln
    raw, tempos = [], [(0, 500000)]
    for trk in tracks:
        i, tick, run = 0, 0, None
        while i < len(trk):
            v = 0
            while True:
                b = trk[i]; i += 1
                v = (v << 7) | (b & 0x7F)
                if b < 0x80:
                    break
            tick += v
            st = trk[i]
            if st == 0xFF:
                typ, i = trk[i + 1], i + 2
                ln = 0
                while True:
                    b = trk[i]; i += 1
                    ln = (ln << 7) | (b & 0x7F)
                    if b < 0x80:
                        break
                if typ == 0x51:
                    tempos.append((tick, int.from_bytes(trk[i:i + 3], "big")))
                i += ln
                continue
            if st in (0xF0, 0xF7):
                i += 1
                ln = 0
                while True:
                    b = trk[i]; i += 1
                    ln = (ln << 7) | (b & 0x7F)
                    if b < 0x80:
                        break
                i += ln
                continue
            if st & 0x80:
                run = st; i += 1
            n = 1 if (run & 0xF0) in (0xC0, 0xD0) else 2
            raw.append((tick, run, trk[i], trk[i + 1] if n == 2 else 0))
            i += n
    tempos.sort()

    def ms(tick):
        t, last_tick, us = 0.0, 0, tempos[0][1]
        for tk, tp in tempos[1:]:
            if tk >= tick:
                break
            t += (tk - last_tick) * us / div
            last_tick, us = tk, tp
        return (t + (tick - last_tick) * us / div) / 1000
    return [(ms(t), s, a, b) for t, s, a, b in raw]


def main(mx: Path, first: int, last: int, out: Path) -> None:
    from studio import synth  # noqa: PLC0415
    from studio.engrave import _toolkit, clean, engrave  # noqa: PLC0415
    from studio.load import load_text  # noqa: PLC0415

    assert synth.engine_name() == "fluidsynth", "the pedal pair needs FluidSynth (tinysoundfont ignores CC64)"
    xml = excerpt(mx.read_text(encoding="utf-8"), first, last)
    out.mkdir(parents=True, exist_ok=True)
    src = load_text(xml, ".musicxml", False)
    eng = engrave(src)
    tk = _toolkit("Leipzig", 2200, 40, 1.0)
    assert tk.loadData(clean(src).data)
    ev = midi_events(base64.b64decode(tk.renderToMIDI()))
    cc64 = [(round(t), b) for t, s, a, b in ev if (s & 0xF0) == 0xB0 and a == 64]
    first_on = min(t for t, s, a, b in ev if (s & 0xF0) == 0x90 and b > 0)
    eng_first = min(n[1] for n in eng.audio_notes)
    assert abs(first_on - eng_first) < 10, (first_on, eng_first)
    progs = {st: 0 for st in {n[4] for n in eng.audio_notes}}
    for name, cc in (("with-pedal", cc64), ("without-pedal", None)):
        synth.render_audio(eng.audio_notes, progs, eng.duration_ms, out / f"{name}.mp3", fmt="mp3", cc64=cc)
    (out / "score.svg").write_text(eng.svg, encoding="utf-8")
    (out / "notes.json").write_text(json.dumps({"notes": eng.notes, "measures": eng.measures}), encoding="utf-8")
    (out / "pedal.json").write_text(json.dumps({"bars": [first, last], "cc64_ms": cc64, "pedal_downs": sum(1 for _, v in cc64 if v >= 64),
                                                 "measures": eng.measures, "verovio_vs_engraving_first_onset_ms": [round(first_on), eng_first],
                                                 "duration_ms": eng.duration_ms}, indent=1), encoding="utf-8")
    print(f"{out}: {sum(1 for _, v in cc64 if v >= 64)} pedal downs, {len(eng.audio_notes)} notes, {eng.duration_ms} ms")


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]))
