"""Detector-free pieces of the v3 selection floor (docs/v3/PREREGISTRATION.md 6.3 "Selection floor"), for the
mechanism filter (12.2 step 2) and B's coherence condition (12.3).

Selection code may not import a feature detector (mteval.theory is one: tests/test_protocol_guards.py). The gate's
top-voice stepwise share (mtgate.floors.top_stepwise) reads `mteval.theory.Analysis.melody`. This module
reimplements both from the score reader alone, and a test checks equality with mtgate.floors piece for piece.

  melody(piece)        the top line: at each onset, the highest attacked note of voice 1 (the lowest voice id, the top
                       staff in canonical ABC), tie chains merged (`Piece.notes()`), sorted by onset
  top_stepwise(piece)  the share of consecutive melody intervals of <= 2 semitones (repeated notes included); NaN with
                       fewer than 2 melody notes (the floor then does not apply: gate ruling (a), 2026-12-03)
"""

from __future__ import annotations

import math

from mteval.piece import Note, Piece


def melody(piece: Piece) -> list[Note]:
    if not piece.voices:
        return []
    v1 = min(piece.voices)
    top: dict = {}
    for n in piece.notes():
        if n.voice != v1:
            continue
        if n.onset not in top or n.midi > top[n.onset].midi:
            top[n.onset] = n
    return [top[k] for k in sorted(top)]


def top_stepwise(piece: Piece) -> float:
    mel = melody(piece)
    if len(mel) < 2:
        return math.nan
    iv = [abs(mel[i + 1].midi - mel[i].midi) for i in range(len(mel) - 1)]
    return sum(x <= 2 for x in iv) / len(iv)
