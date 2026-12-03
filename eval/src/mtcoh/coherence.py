"""Coherence measures with no detector behind them (v2 pre-registration section 4.1).

Bar validity, groove consistency and the sounding-voice count, plus the floor and voice-bound rules built on them.
The pilot gate, arm C selection and arm E selection use only this module, the copy check (mteval.copying) and NLLs.
It imports the score reader (mteval.piece) and nothing that can score jazz features; a test enforces it.

The phase-one feature tables compute `coh_bar_validity` and `coh_groove_consistency` through these functions
(mteval.features.size_features / form_features call them), so the values are the same by construction; a test also
checks them against the stored phase-one feature tables.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

import numpy as np

from mteval.io import iter_jsonl
from mteval.piece import Note, Piece, parse_abc

METRICS = ("coh_bar_validity", "coh_groove_consistency")
GROOVE_GRID = 12  # attacks per quarter note: resolves 16ths and triplet 8ths


# Per-piece length cap (phase-one implementation note `piece_length_cap`, decided 2026-11-22 after a malformed
# generated piece with a ~2.9e9-quarter bar stalled feature extraction for hours; v2 section 6). A piece longer than
# this, as scored, is an extraction error: excluded from every analysed population, never coherent. Set far above
# every real piece in the build (scripts/length_scan.py: longest 6,165 quarters). Not a pre-registered threshold.
MAX_PIECE_QUARTERS = 100_000


class PieceTooLong(ValueError):
    pass


def check_length(piece: Piece) -> None:
    if piece.end > MAX_PIECE_QUARTERS:
        raise PieceTooLong(f"{float(piece.end):.4g} quarter notes > cap {MAX_PIECE_QUARTERS} (piece_length_cap)")


def scored(abc: str, meta: dict | None = None) -> Piece:
    """The piece as scored: prompt bars (index field `prompt_bars`) removed, length cap applied (raises)."""
    meta = meta or {}
    piece = parse_abc(abc or "", meta)
    k = int(meta.get("prompt_bars") or 0)
    piece = piece.drop_bars(k) if k > 0 else piece
    check_length(piece)
    return piece


def bar_validity(piece: Piece) -> float:
    """Share of (voice, bar) cells whose written length matches the metre (the parser counts the errors)."""
    return 1.0 - piece.bar_errors / piece.voice_bars if piece.voice_bars else 1.0


def groove_consistency(piece: Piece, notes: Sequence[Note] | None = None) -> float:
    """MusPy-style groove consistency: 1 - mean Hamming distance between onset grids of consecutive bars.

    Grid: 1/12 quarter. All voices' attacks count (tie chains merged: `Piece.notes()`).
    """
    bars = piece.bars
    if len(bars) < 2:
        return 1.0
    ns = piece.notes() if notes is None else notes
    grids: list[set[int]] = [set() for _ in bars]
    for n in ns:
        bi = piece.bar_index_at(n.onset)
        grids[bi].add(int((n.onset - bars[bi].start) * GROOVE_GRID))
    dists = []
    for i in range(1, len(bars)):
        length = int(max(bars[i].length, bars[i - 1].length) * GROOVE_GRID) or 1
        dists.append(len(grids[i] ^ grids[i - 1]) / length)
    return 1.0 - sum(dists) / len(dists)


def voice_count(piece: Piece) -> int:
    """Voices with at least one attacked note in the (scored) piece."""
    return sum(1 for evs in piece.voices.values() if any(e.attack and e.midis for e in evs))


def measures(piece: Piece) -> dict[str, float]:
    """The coherence measures of one scored piece. `empty` = no sounding note (never coherent)."""
    ns = piece.notes()
    out = {"coh_bar_validity": bar_validity(piece), "n_voices_sounding": float(voice_count(piece)),
           "empty": float(not ns)}
    out["coh_groove_consistency"] = groove_consistency(piece, ns) if ns else float("nan")
    return out


def floors(rows: Iterable[dict], percentile: float = 10) -> dict[str, float]:
    """Floors = the given percentile of each metric over real pieces (the experiment's non-OMR val split).

    Same quantile rule as phase one's report (pandas' linear interpolation, NaN skipped)."""
    rows = list(rows)
    out = {}
    for m in METRICS:
        v = np.array([r[m] for r in rows if r.get(m) is not None and not np.isnan(r[m])], dtype=float)
        out[m] = float(np.quantile(v, percentile / 100)) if len(v) else float("nan")
    return out


def passes(m: dict, fl: dict[str, float]) -> bool:
    """Coherence floor: both metrics at or above their floors and the piece not empty (phase-one rule)."""
    if m.get("empty"):
        return False
    for k, f in fl.items():
        v = m.get(k)
        if v is None or np.isnan(v) or v < f:
            return False
    return True


def voice_bounds(counts: Iterable[int], lo: float = 1, hi: float = 99) -> tuple[float, float]:
    """1st-99th percentile (inclusive) of the sounding-voice count over the experiment's training split."""
    c = np.array(list(counts), dtype=float)
    return float(np.percentile(c, lo)), float(np.percentile(c, hi))


def within(n_voices: float, bounds: tuple[float, float]) -> bool:
    return bounds[0] <= n_voices <= bounds[1]


def is_omr(meta: dict) -> bool:
    """An OMR-sourced record (excluded from the floors). FRAME.md amendment A3 (d91650e): every v2 record carries
    `source` (OMR: "omr:<catalogue>") and a boolean `omr`. A `transcription` field, if present, must agree too. A
    record without `source` is refused, and so are indicators that disagree."""
    if "source" not in meta:
        raise ValueError(f"record {meta.get('id', '?')} has no `source` (v2 section 2)")
    marks = [str(meta["source"]).lower().startswith("omr")]
    if "transcription" in meta:
        marks.append(str(meta["transcription"]).lower() == "omr")
    if "omr" in meta:
        if not isinstance(meta["omr"], bool):
            raise ValueError(f"record {meta.get('id', '?')}: `omr` must be boolean")
        marks.append(meta["omr"])
    if len(set(marks)) != 1:
        raise ValueError(f"record {meta.get('id', '?')}: OMR indicators disagree ({marks})")
    return marks[0]


def experiment_floors(val_jsonl: str, experiment: str, percentile: float = 10) -> dict:
    """Floors from the experiment's val split, OMR records excluded (v2 section 8). Returns floors + counts."""
    rows, n_omr, n_err = [], 0, 0
    for it in iter_jsonl(val_jsonl, experiment):
        if is_omr(it.meta):
            n_omr += 1
            continue
        try:
            rows.append(measures(scored(it.abc or "", it.meta)))
        except Exception:  # noqa: BLE001 - an unparsable record has no value, as a NaN row in phase one
            n_err += 1
    return {"floors": floors(rows, percentile), "percentile": percentile, "n": len(rows), "n_omr_excluded": n_omr,
            "n_errors": n_err, "source": val_jsonl}


def coherent_item(abc: str, meta: dict, fl: dict[str, float], bounds: tuple[float, float] | None = None) -> dict:
    """One sample through the coherence floor and (optionally) the voice bound. Never raises."""
    try:
        m = measures(scored(abc, meta))
    except Exception as e:  # noqa: BLE001 - unparsable or over the cap: not coherent
        return {"ok": False, "reason": f"error: {type(e).__name__}"}
    if not passes(m, fl):
        return {"ok": False, "reason": "coherence floor", **m}
    if bounds is not None and not within(m["n_voices_sounding"], bounds):
        return {"ok": False, "reason": "voice bound", **m}
    return {"ok": True, "reason": "", **m}
