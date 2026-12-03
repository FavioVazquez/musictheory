import numpy as np
import pytest

from mteval.stats import bootstrap_diff_ci, bootstrap_mean_ci, cliffs_delta, fit_trend, holm, perm_test_greater


def test_perm_test_detects_shift_and_not_null():
    rng = np.random.default_rng(0)
    x = rng.normal(0.5, 1, 200)
    y = rng.normal(0.0, 1, 200)
    assert perm_test_greater(x, y, 2000) < 0.01
    assert perm_test_greater(y, x, 2000) > 0.9
    z = rng.normal(0, 1, 200)
    # null calibration: about 5% of null tests below 0.05
    ps = [perm_test_greater(rng.normal(0, 1, 50), rng.normal(0, 1, 50), 500, seed=s) for s in range(200)]
    assert 0.01 < np.mean(np.array(ps) < 0.05) < 0.11
    _ = z


def test_holm():
    adj = holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": float("nan")})
    assert adj["a"] == pytest.approx(0.03) and adj["c"] == pytest.approx(0.06) and adj["b"] == pytest.approx(0.06)
    assert adj["d"] != adj["d"]


def test_cliffs_delta():
    assert cliffs_delta(np.array([3, 4, 5]), np.array([0, 1, 2])) == 1.0
    assert cliffs_delta(np.array([1, 2]), np.array([1, 2])) == 0.0


def test_clustered_ci_is_wider_than_naive():
    rng = np.random.default_rng(1)
    seeds = np.repeat([0, 1, 2], 100)
    x = rng.normal(0, 1, 300) + np.array([-1.0, 0.0, 1.0])[seeds]  # strong seed effect
    y = rng.normal(0, 1, 300)
    _, lo_n, hi_n = bootstrap_diff_ci(x, y, n_boot=500)
    _, lo_c, hi_c = bootstrap_diff_ci(x, y, x_clusters=[seeds], n_boot=500)
    assert (hi_c - lo_c) > 1.5 * (hi_n - lo_n)
    m, lo, hi = bootstrap_mean_ci(y, n_boot=500)
    assert lo < m < hi


def test_trend_fit_and_equivalent_year():
    rng = np.random.default_rng(2)
    yrs = rng.integers(1800, 1910, 500)
    vals = 0.001 * (yrs - 1800) + rng.normal(0, 0.01, 500)
    t = fit_trend(yrs, vals, 1800, 1909, n_boot=300)
    assert t.slope == pytest.approx(0.001, rel=0.1)
    assert t.pred_end_hi > t.pred_end
    assert t.equivalent_year(0.15) == pytest.approx(1950, abs=10)


