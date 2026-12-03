"""Statistics for the pre-registered comparisons.

* one-sided permutation test of a difference in means (unit = piece);
* clustered bootstrap CI of the difference (model samples resampled by training seed, then prompt, then piece;
  reference groups resampled by piece, or by composer when given);
* Holm-Bonferroni adjustment across the pre-registered family;
* Cliff's delta and rate ratio effect sizes;
* the selection-aware null for arm C lives in the separate `mtselect` package (it must not see detectors);
* trend extrapolation: OLS of a per-piece metric on year inside the training window, prediction at the endpoint.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def perm_test_greater(x: np.ndarray, y: np.ndarray, n_perm: int = 10_000, seed: int = 0) -> float:
    """P(mean(x) - mean(y) >= observed) under exchangeability; one-sided, with the +1 correction."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    x = x[np.isfinite(x)]
    y = y[np.isfinite(y)]
    if len(x) == 0 or len(y) == 0:
        return float("nan")
    obs = x.mean() - y.mean()
    pooled = np.concatenate([x, y])
    rng = np.random.default_rng(seed)
    nx = len(x)
    count = 0
    # vectorised in blocks
    block = 1000
    done = 0
    while done < n_perm:
        b = min(block, n_perm - done)
        idx = np.argsort(rng.random((b, len(pooled))), axis=1)
        px = pooled[idx[:, :nx]].mean(1)
        py = pooled[idx[:, nx:]].mean(1)
        count += int((px - py >= obs - 1e-12).sum())
        done += b
    return (count + 1) / (n_perm + 1)


def _cluster_resample_mean(values: np.ndarray, clusters: list[np.ndarray] | None, rng: np.random.Generator) -> float:
    """One bootstrap replicate of the mean. clusters: list of hierarchical label arrays (outermost first)."""
    if not clusters:
        return float(values[rng.integers(0, len(values), len(values))].mean())
    # hierarchical: resample outer clusters, then within each the next level, then pieces
    def rec(idx: np.ndarray, level: int) -> list[np.ndarray]:
        if level == len(clusters):
            return [idx[rng.integers(0, len(idx), len(idx))]]
        labs = clusters[level][idx]
        uniq = np.unique(labs)
        chosen = uniq[rng.integers(0, len(uniq), len(uniq))]
        out = []
        for c in chosen:
            out.extend(rec(idx[labs == c], level + 1))
        return out

    parts = rec(np.arange(len(values)), 0)
    allidx = np.concatenate(parts)
    return float(values[allidx].mean())


def bootstrap_diff_ci(x: np.ndarray, y: np.ndarray, x_clusters: list[np.ndarray] | None = None,
                      y_clusters: list[np.ndarray] | None = None, n_boot: int = 2000, seed: int = 0,
                      level: float = 0.95) -> tuple[float, float, float]:
    """(estimate, lo, hi) for mean(x) - mean(y) with (optionally hierarchical) cluster bootstrap."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    mx = np.isfinite(x)
    my = np.isfinite(y)
    xc = [c[mx] for c in x_clusters] if x_clusters else None
    yc = [c[my] for c in y_clusters] if y_clusters else None
    x, y = x[mx], y[my]
    if len(x) == 0 or len(y) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    reps = np.array([_cluster_resample_mean(x, xc, rng) - _cluster_resample_mean(y, yc, rng) for _ in range(n_boot)])
    a = (1 - level) / 2
    return float(x.mean() - y.mean()), float(np.quantile(reps, a)), float(np.quantile(reps, 1 - a))


def bootstrap_mean_ci(x: np.ndarray, clusters: list[np.ndarray] | None = None, n_boot: int = 2000, seed: int = 0,
                      level: float = 0.95) -> tuple[float, float, float]:
    x = np.asarray(x, float)
    m = np.isfinite(x)
    cl = [c[m] for c in clusters] if clusters else None
    x = x[m]
    if len(x) == 0:
        return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    reps = np.array([_cluster_resample_mean(x, cl, rng) for _ in range(n_boot)])
    a = (1 - level) / 2
    return float(x.mean()), float(np.quantile(reps, a)), float(np.quantile(reps, 1 - a))


def holm(pvals: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni adjusted p-values (monotone), NaNs passed through."""
    items = [(k, p) for k, p in pvals.items() if p == p]
    items.sort(key=lambda kv: kv[1])
    m = len(items)
    out: dict[str, float] = {k: float("nan") for k in pvals}
    running = 0.0
    for i, (k, p) in enumerate(items):
        adj = min(1.0, (m - i) * p)
        running = max(running, adj)
        out[k] = running
    return out


def cliffs_delta(x: np.ndarray, y: np.ndarray) -> float:
    """P(X > Y) - P(X < Y), computed by sorting (O(n log n))."""
    x = np.sort(np.asarray(x, float)[np.isfinite(x)])
    y = np.sort(np.asarray(y, float)[np.isfinite(y)])
    if len(x) == 0 or len(y) == 0:
        return float("nan")
    lt = np.searchsorted(y, x, side="left")  # y < x
    le = np.searchsorted(y, x, side="right")
    gt = len(y) - le  # y > x
    return float((lt.sum() - gt.sum()) / (len(x) * len(y)))


def rate_ratio(x: np.ndarray, y: np.ndarray) -> float:
    mx = np.nanmean(x) if len(x) else float("nan")
    my = np.nanmean(y) if len(y) else float("nan")
    if my == 0:
        return float("inf") if mx > 0 else float("nan")
    return float(mx / my)


# ---------------------------------------------------------------------------------------------- trend


@dataclass
class Trend:
    slope: float
    intercept: float
    endpoint: int
    pred_end: float  # predicted mean at the endpoint
    pred_end_hi: float  # upper 95% bound of the predicted mean at the endpoint
    n: int
    year_min: int
    year_max: int

    def equivalent_year(self, value: float) -> float:
        if self.slope == 0:
            return float("nan")
        return (value - self.intercept) / self.slope


def fit_trend(years: np.ndarray, values: np.ndarray, start: int, endpoint: int, n_boot: int = 2000,
              seed: int = 0) -> Trend | None:
    """OLS of per-piece values on year for start <= year <= endpoint; bootstrap (by piece) the endpoint mean."""
    years = np.asarray(years, float)
    values = np.asarray(values, float)
    m = np.isfinite(years) & np.isfinite(values) & (years >= start) & (years <= endpoint)
    yr, v = years[m], values[m]
    if len(yr) < 10 or np.ptp(yr) == 0:
        return None
    A = np.vstack([yr, np.ones_like(yr)]).T
    slope, intercept = np.linalg.lstsq(A, v, rcond=None)[0]
    rng = np.random.default_rng(seed)
    preds = []
    for _ in range(n_boot):
        i = rng.integers(0, len(yr), len(yr))
        if np.ptp(yr[i]) == 0:
            continue
        s, c = np.linalg.lstsq(A[i], v[i], rcond=None)[0]
        preds.append(s * endpoint + c)
    pred = slope * endpoint + intercept
    hi = float(np.quantile(preds, 0.975)) if preds else float("nan")
    return Trend(float(slope), float(intercept), endpoint, float(pred), hi, int(len(yr)), int(yr.min()),
                 int(yr.max()))


def decade_table(years: np.ndarray, values: np.ndarray) -> list[dict]:
    years = np.asarray(years, float)
    values = np.asarray(values, float)
    out = []
    m = np.isfinite(years) & np.isfinite(values)
    for d in sorted({int(y // 10 * 10) for y in years[m]}):
        sel = m & (years >= d) & (years < d + 10)
        v = values[sel]
        out.append({"decade": d, "n": int(len(v)), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1
                    else float("nan"), "share_nonzero": float((v > 0).mean())})
    return out


# ---------------------------------------------------------------------------------------------- arm E (v2 section 12)


def signed_rank_null(n: int) -> np.ndarray:
    """Exact null distribution of W+ (sum of positive ranks, ranks 1..n, no ties): counts for W+ = 0..n(n+1)/2."""
    counts = np.zeros(n * (n + 1) // 2 + 1, dtype=np.int64)
    counts[0] = 1
    for r in range(1, n + 1):
        counts[r:] = counts[r:] + counts[:-r].copy()
    return counts


def wilcoxon_greater(d: np.ndarray) -> dict:
    """Exact one-sided Wilcoxon signed-rank test of median(d) > 0. Zero differences are dropped (and counted);
    tied |d| get average ranks and the exact p is then taken from the no-ties distribution of the rounded-up
    statistic (conservative). Returns W+, p, n used, zeros dropped."""
    d = np.asarray(d, dtype=float)
    d = d[~np.isnan(d)]
    zeros = int((d == 0).sum())
    d = d[d != 0]
    n = len(d)
    if n == 0:
        return {"w_plus": 0.0, "p": 1.0, "n": 0, "zeros_dropped": zeros}
    from scipy.stats import rankdata

    ranks = rankdata(np.abs(d))
    w = float(ranks[d > 0].sum())
    null = signed_rank_null(n)
    k = int(np.ceil(w - 1e-9))
    p = float(null[k:].sum() / null.sum())
    return {"w_plus": w, "p": p, "n": n, "zeros_dropped": zeros, "ties": bool(len(set(np.abs(d))) < n)}


def hodges_lehmann(d: np.ndarray, conf: float = 0.95) -> dict:
    """Median of Walsh averages, with the exact distribution-free CI from the signed-rank null distribution."""
    d = np.asarray(d, dtype=float)
    d = d[~np.isnan(d)]
    n = len(d)
    if n == 0:
        return {"estimate": float("nan"), "ci_lo": float("nan"), "ci_hi": float("nan"), "conf": None}
    walsh = np.sort([(d[i] + d[j]) / 2 for i in range(n) for j in range(i, n)])
    null = signed_rank_null(n)
    cdf = np.cumsum(null) / null.sum()
    a = (1 - conf) / 2
    c = int(np.searchsorted(cdf, a, side="right"))  # number of Walsh averages cut from each end
    if c == 0 or c >= len(walsh) - c:
        return {"estimate": float(np.median(walsh)), "ci_lo": float(walsh[0]), "ci_hi": float(walsh[-1]),
                "conf": float(1 - 2 * cdf[0]) if n else None}
    actual = float(1 - 2 * cdf[c - 1])
    return {"estimate": float(np.median(walsh)), "ci_lo": float(walsh[c]), "ci_hi": float(walsh[len(walsh) - 1 - c]),
            "conf": actual}
