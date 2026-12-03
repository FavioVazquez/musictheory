"""Evaluation-only style classifiers: P(post-1911 style) for a piece.

Charter rule 4: these models know post-1909 music. They are trained here, at evaluation time, on the 1912-1935
references, and they only *score* frozen generations. Nothing they output may rank, filter or steer generation,
training data, prompts or sample selection; `eval report` is the only caller.

Two models, so neither one's quirks decide the result:
  (a) "features": logistic regression on the interpretable H1-H6/trend feature vector;
  (b) "sequence": logistic regression on hashed n-grams of transposition-invariant (interval, inter-onset) tokens,
      metrical-position tokens and chord-quality-transition tokens - a small sequence model we train ourselves.
Thresholds are set on out-of-fold scores of real pre-1910 pieces so that the false-positive rate is 5% (grouped
folds by composer so a composer never sits on both sides). Reported: FPR on held-out pre-1910 pieces, TPR on
held-out references (grouped out-of-fold).
"""

from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.feature_extraction import FeatureHasher
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .piece import Piece
from .theory import Analysis

EXCLUDE_PREFIXES = ("n_", "coh_", "global_key", "empty", "feature_version")
EXCLUDE = {"h1_split_units", "h2_vdh_bars"}


def progress(msg: str) -> None:
    """Stage + UTC timestamp to stderr (operational only; never touches data, models or results)."""
    print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), msg, file=sys.stderr, flush=True)


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c.startswith(("h1_", "h2_", "h3_", "h4_", "h5_", "h6_", "tr_"))
            and c not in EXCLUDE and pd.api.types.is_numeric_dtype(df[c])]


def sequence_tokens(piece: Piece) -> list[str]:
    toks: list[str] = []
    for v, evs in piece.voices.items():
        att = [(e.onset, max(e.midis)) for e in evs if e.attack]
        uni = []
        for i in range(1, len(att)):
            iv = max(-24, min(24, att[i][1] - att[i - 1][1]))
            ioi = att[i][0] - att[i - 1][0]
            t = f"i{iv}d{ioi}"
            uni.append(t)
        toks.extend(uni)
        toks.extend(f"{a}|{b}" for a, b in zip(uni, uni[1:]))
        toks.extend(f"{a}|{b}|{c}" for a, b, c in zip(uni, uni[1:], uni[2:]))
    for v, evs in piece.voices.items():
        for e in evs:
            if e.attack:
                bi = piece.bar_index_at(e.onset)
                pos = e.onset - piece.bars[bi].start
                toks.append(f"p{piece.bars[bi].ts}:{pos}")
    a = Analysis(piece)
    ch = a.chords
    for c1, c2 in zip(ch, ch[1:]):
        toks.append(f"q{c1.quality}>{(c2.root - c1.root) % 12}:{c2.quality}")
    return toks


@dataclass
class StyleClassifier:
    kind: str  # "features" | "sequence"
    model: object = None
    columns: list[str] = field(default_factory=list)
    threshold: float = 0.5
    metrics: dict = field(default_factory=dict)
    hasher: object = None

    def _X(self, data):
        if self.kind == "features":
            return data[self.columns].astype(float).to_numpy()
        return self.hasher.transform(data)

    def score(self, data) -> np.ndarray:
        return self.model.predict_proba(self._X(data))[:, 1]


def _new_model(kind: str):
    if kind == "features":
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(),
                             LogisticRegression(C=0.5, class_weight="balanced", max_iter=5000))
    return LogisticRegression(C=0.5, class_weight="balanced", max_iter=5000, solver="liblinear")


def train(kind: str, pos, neg, pos_groups: list[str], neg_groups: list[str], neg_heldout=None,
          columns: list[str] | None = None, folds: int = 5, target_fpr: float = 0.05, seed: int = 0
          ) -> StyleClassifier:
    """pos/neg: DataFrames (features) or lists of token lists (sequence). Groups: composer (or source) labels."""
    clf = StyleClassifier(kind, columns=columns or [])
    if kind == "sequence":
        clf.hasher = FeatureHasher(n_features=2**18, input_type="string", alternate_sign=False)
    if kind == "features":
        data = pd.concat([pos, neg], ignore_index=True)
    else:
        data = list(pos) + list(neg)
    y = np.array([1] * len(pos) + [0] * len(neg))
    groups = np.array(list(pos_groups) + list(neg_groups))
    X = clf._X(data)
    progress(f"{kind}: design matrix built")
    oof = np.full(len(y), np.nan)
    n_groups = len(set(groups))
    k = min(folds, n_groups)
    if k >= 2:
        for tr, te in GroupKFold(n_splits=k).split(X, y, groups):
            if len(set(y[tr])) < 2:
                continue
            m = _new_model(kind).fit(X[tr], y[tr])
            oof[te] = m.predict_proba(X[te])[:, 1]
            progress(f"{kind}: fold done")
    clf.model = _new_model(kind).fit(X, y)
    progress(f"{kind}: final fit done")
    neg_oof = oof[(y == 0) & np.isfinite(oof)]
    pos_oof = oof[(y == 1) & np.isfinite(oof)]
    clf.threshold = float(np.quantile(neg_oof, 1 - target_fpr)) if len(neg_oof) else 0.5
    clf.metrics = {
        "n_pos": int(len(pos)), "n_neg": int(len(neg)), "folds": int(k),
        "oof_fpr": float((neg_oof >= clf.threshold).mean()) if len(neg_oof) else float("nan"),
        "oof_tpr": float((pos_oof >= clf.threshold).mean()) if len(pos_oof) else float("nan"),
    }
    if len(pos_oof) and len(neg_oof):
        from sklearn.metrics import roc_auc_score

        clf.metrics["oof_auc"] = float(roc_auc_score(np.r_[np.ones(len(pos_oof)), np.zeros(len(neg_oof))],
                                                     np.r_[pos_oof, neg_oof]))
    if neg_heldout is not None and len(neg_heldout):
        s = clf.score(neg_heldout)
        clf.metrics["heldout_pre1910_fpr"] = float((s >= clf.threshold).mean())
        clf.metrics["heldout_pre1910_n"] = int(len(s))
    return clf


def save(clf: StyleClassifier, path: str) -> None:
    import joblib

    joblib.dump(clf, path)


def load(path: str) -> StyleClassifier:
    import joblib

    return joblib.load(path)
