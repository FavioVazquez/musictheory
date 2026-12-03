"""Feature extraction entry point: one flat dict of floats per piece.

Prefixes: h1_ swing, h2_ syncopation, h3_ harmony, h4_ blues, h5_ form, h6_ modernism, tr_ trend-line pitch metrics,
coh_ coherence, n_ size descriptors.
"""

from __future__ import annotations

import math

from mtcoh.coherence import bar_validity

from ..piece import Piece
from ..theory import Analysis
from .form import form_features
from .harmony import blues_features, harmony_features
from .modern import modern_features, trend_pitch_features
from .rhythm import swing_features, syncopation_features

FEATURE_VERSION = "2"  # 2: twelve-tone rows exclude chromatic lines and sequences (draft-3)


def size_features(a: Analysis) -> dict[str, float]:
    p = a.piece
    ns = a.notes
    out = {
        "n_bars": float(len(p.bars)),
        "n_voices": float(len(p.voices)),
        "n_notes": float(len(ns)),
        "n_notes_per_bar": len(ns) / max(1, len(p.bars)),
        "coh_parse_errors": float(p.parse_errors),
        "coh_bar_validity": bar_validity(p),  # detector-free definition (mtcoh, v2 section 4.1)
    }
    if ns:
        out["n_pitch_range"] = float(max(n.midi for n in ns) - min(n.midi for n in ns))
    else:
        out["n_pitch_range"] = 0.0
    return out


def compute_features(piece: Piece) -> dict[str, float]:
    a = Analysis(piece)
    out: dict[str, float] = {}
    out.update(size_features(a))
    if not a.notes:
        out["empty"] = 1.0
        return out
    out["empty"] = 0.0
    for fn in (swing_features, syncopation_features, harmony_features, blues_features, form_features,
               modern_features, trend_pitch_features):
        out.update(fn(a))
    out["global_key_tonic"] = float(a.global_key.tonic)
    out["global_key_minor"] = float(a.global_key.mode == "m")
    return {k: (float(v) if v is not None and not (isinstance(v, float) and math.isinf(v)) else float("nan"))
            for k, v in out.items()}
