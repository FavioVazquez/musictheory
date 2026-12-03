"""Degeneracy guard and the detector-free import rule for expc.coherence (used by arm C selection)."""
import ast
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from expc.coherence import degeneracy, passes  # noqa: E402
from expc.targets import parse_abc  # noqa: E402

HDR = "X:1\nM:4/4\nL:1/8\nK:C\nV:1 clef=treble\n"


def test_identical_bar_run_and_distinct_share():
    abc = HDR + "".join("[V:1]C D E F G A B c|\n" for _ in range(6)) + "[V:1]c B A G F E D C|\n"
    run, distinct = degeneracy(parse_abc(abc))
    assert run == 6
    assert abs(distinct - 2 / 7) < 1e-9


def test_varied_piece_passes_guard():
    bars = ["C D E F G A B c", "c B A G F E D C", "E F G A B c d e", "G2 A2 B2 c2", "c8"]
    p = parse_abc(HDR + "".join(f"[V:1]{b}|\n" for b in bars))
    assert passes(p, {"bar_validity_floor": 0.6, "guard_maxrun": 4, "guard_distinct": 0.2})


def test_loop_fails_guard():
    p = parse_abc(HDR + "".join("[V:1]C D E F G A B c|\n" for _ in range(12)))
    assert not passes(p, {"bar_validity_floor": 0.6, "guard_maxrun": 4, "guard_distinct": 0.2})


def test_coherence_module_is_detector_free():
    tree = ast.parse((SRC / "expc" / "coherence.py").read_text())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods |= {a.name for a in n.names}
        elif isinstance(n, ast.ImportFrom):
            mods.add(n.module or "")
    forbidden = ("expc.targets", "mteval.features", "mteval.theory", "mteval.stats", "mteval.report",
                 "mteval.classifier", "mteval.copying")
    assert not any(m.startswith(f) for m in mods for f in forbidden), mods


def test_groove_consistency_matches_eval_on_c_val():
    import json
    import pytest
    from expc.coherence import groove_consistency
    from mteval.features.form import _groove_consistency
    from mteval.theory import Analysis

    p = Path(__file__).resolve().parents[1] / "data/build/c1750-v1/c1750/val.jsonl"
    if not p.exists():
        pytest.skip("derived build not written")
    for line in open(p):
        piece = parse_abc(json.loads(line)["abc"])
        assert groove_consistency(piece) == _groove_consistency(Analysis(piece))
