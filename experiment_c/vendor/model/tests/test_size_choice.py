import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("size_choice", Path(__file__).parents[1] / "scripts" / "size_choice.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)


def r(bpb):
    return {"val_bpb": {"abc": bpb}}


def test_amendment1_lowest_wins_unless_gain_below_1pct():
    assert sc.choose([r(1.30), r(1.20), r(1.10)]) == 2
    assert sc.choose([r(1.30), r(1.295), r(1.29)]) == 0       # each step < 1% relative: stay at the smallest
    assert sc.choose([r(1.30), r(1.20), r(1.195)]) == 1       # 250m gains 0.4% on 100m: 100m
    assert sc.choose([r(1.30), r(1.35), r(1.20)]) == 2        # compared with the current pick, not the failed rung
    assert sc.choose([r(1.30), r(1.2871), r(1.0)]) == 2
    assert sc.choose([r(1.30), r(1.287), r(1.40)]) == 1       # exactly 1% gain is not "less than 1%": it wins


def test_boundary_exactly_one_percent_wins():
    assert sc.choose([r(1.0), r(0.99)]) == 1
    assert sc.choose([r(1.0), r(0.9901)]) == 0
