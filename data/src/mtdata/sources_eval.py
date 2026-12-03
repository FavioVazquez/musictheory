"""Evaluation-only references 1912-1935 (never training): Weimar Jazz Database solos (jazzomat, ODbL/DbCL).

Each solo recorded 1912-1935 becomes one record in eval_only/reference_post1911.jsonl. Rhythm is written on the
transcription's own metrical grid (bar, beat, tatum, division per beat: onset = beat-1 + (tatum-1)/division), so no
re-quantisation is invented; a note lasts until the next onset or its transcribed duration rounded to the tatum
grid, whichever is shorter; gaps become rests. Pitch spelling is music21's default for the MIDI number.
Gate: the canonical ABC must contain exactly one sounding note (tie chains count once) per transcribed event.
"""

from __future__ import annotations

import os
import re
import sqlite3
from fractions import Fraction

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WJD = os.path.join(DATA, "raw", "jazzomat", "wjazzd.db")


def _year(d: str | None) -> int | None:
    ys = [int(y) for y in re.findall(r"(?<!\d)(19\d\d)(?!\d)", d or "")]
    return max(ys) if ys else None


def wjd_scores():
    """Yield (row, music21 Score, n_events) for solos recorded 1912-1935 (4/4 or 3/4 only)."""
    from music21 import meter, note, stream
    con = sqlite3.connect(f"file:{WJD}?mode=ro", uri=True)
    q = ("select s.melid, s.performer, s.title, s.instrument, s.signature, t.recordingdate, c.composer "
         "from solo_info s join track_info t on s.trackid=t.trackid left join composition_info c on s.compid=c.compid")
    for melid, performer, title, instr, sig, recdate, composer in con.execute(q).fetchall():
        y = _year(recdate)
        if y is None or not (1912 <= y <= 1935) or sig not in ("4/4", "3/4"):
            continue
        num = int(sig.split("/")[0])
        ev = con.execute("select bar, beat, tatum, division, duration, beatdur, pitch from melody where melid=? "
                         "order by onset", (melid,)).fetchall()
        if not ev:
            continue
        b0 = min(e[0] for e in ev)
        pos = []
        for bar, beat, tatum, div, dur, bdur, pitch in ev:
            div = max(1, int(div or 1))
            p = Fraction(bar - b0) * num + (beat - 1) + Fraction(tatum - 1, div)
            dq = Fraction(round((dur or 0) / (bdur or 0.5) * div) or 1, div)
            pos.append((p, dq, int(round(pitch)), div))
        part = stream.Part()
        part.append(meter.TimeSignature(sig))
        t = Fraction(0)
        n_ok = True
        for i, (p, dq, midi, div) in enumerate(pos):
            if p < t:
                n_ok = False
                break
            if p > t:
                part.append(note.Rest(quarterLength=p - t))
            nxt = pos[i + 1][0] if i + 1 < len(pos) else p + dq
            d = min(dq, nxt - p) if nxt > p else dq
            if d <= 0:
                n_ok = False
                break
            n = note.Note(midi)
            n.quarterLength = d
            part.append(n)
            t = p + d
        if not n_ok:
            continue
        s = stream.Score()
        s.insert(0, part.makeNotation())
        row = {
            "id": f"wjazzd:{melid}", "source": "jazzomat/wjazzd (Weimar Jazz Database 2.1)",
            "source_path": f"raw/jazzomat/wjazzd.db#melid={melid}", "format": "wjd",
            "title": f"{title} ({performer}, {instr} solo)", "composer": composer, "composer_birth": None,
            "composer_death": None, "year": y, "year_source": "recording date (track_info.recordingdate)",
            "first_pub_year": y, "edition": "Jazzomat transcription", "edition_year": None,
            "license": "ODbL 1.0 / DbCL 1.0 (Weimar Jazz Database)", "license_class": "open",
            "role": "reference_only", "tags": ["jazz_solo_transcription", "eval_only"], "date_reason": "",
            "editorial_sigs": [],
        }
        yield row, s, len(ev)
