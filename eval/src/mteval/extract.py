"""Parallel feature extraction over corpus records, runs or the music21 corpus -> pandas DataFrame."""

from __future__ import annotations

import multiprocessing as mp
import os
import sys
import traceback

import pandas as pd

# per-piece length cap: defined in the detector-free module (mtcoh.coherence, v2 section 6), same value and rule
from mtcoh.coherence import MAX_PIECE_QUARTERS, PieceTooLong, check_length  # noqa: F401

from .features import FEATURE_VERSION, compute_features
from .io import Item, default_workers
from .piece import from_music21, parse_abc

META_KEYS = ("source", "composer", "year", "year_source", "first_pub_year", "license_class", "experiments", "tags",
             "arm", "checkpoint", "prompt_id", "temperature", "seed", "train_seed", "bucket", "split", "path", "nll",
             "prompt_bars", "prompt_category", "prompt_source_id", "selection", "novelty")


def load_piece(item: Item):
    if item.abc is not None:
        return parse_abc(item.abc, item.meta)
    from music21 import converter

    return from_music21(converter.parse(item.path), item.meta)


def scored_piece(item: Item):
    """The piece as scored: prompt bars (index field `prompt_bars`, arm B and prompt-matched comparators) removed,
    so a continuation is never credited with its prompt."""
    piece = load_piece(item)
    k = int(item.meta.get("prompt_bars") or 0)
    return piece.drop_bars(k) if k > 0 else piece


def _work(item: Item) -> dict:
    row: dict = {"id": item.id}
    for k in META_KEYS:
        if k in item.meta:
            v = item.meta[k]
            row[k] = ",".join(map(str, v)) if isinstance(v, list) else v
    try:
        piece = scored_piece(item)
        check_length(piece)
        row.update(compute_features(piece))
        row["error"] = ""
    except Exception as e:  # noqa: BLE001 - one bad file must not stop a corpus pass; recorded per row
        row["error"] = f"{type(e).__name__}: {e}"[:300]
        if os.environ.get("MTEVAL_DEBUG"):
            traceback.print_exc(file=sys.stderr)
    row["feature_version"] = FEATURE_VERSION
    return row


class UnseenPool(SystemExit):
    pass


def refuse_unseen(items) -> None:
    """v2 section 0.6: pilot pools and arm E intermediate generations carry "unseen": true in every index row; no
    detector may read them until every v2 report they could inform is final. There is no override in code."""
    bad = [it.id for it in items if it.meta.get("unseen") is True]
    if bad:
        raise UnseenPool(f"{len(bad)} sample(s) marked unseen (e.g. {bad[0]}): pilot or arm E intermediate pool; "
                         "detectors may not read it (v2 pre-registration section 0.6)")


def extract(items, workers: int | None = None, chunksize: int = 8, split: str | None = None) -> pd.DataFrame:
    items = list(items)
    refuse_unseen(items)
    if split:
        for it in items:
            it.meta = dict(it.meta, split=split)
    workers = default_workers(workers)
    if workers == 1 or len(items) < 16:
        rows = [_work(it) for it in items]
    else:
        ctx = mp.get_context("fork")
        with ctx.Pool(workers, maxtasksperchild=500) as pool:
            rows = list(pool.imap(_work, items, chunksize=chunksize))
    return pd.DataFrame(rows)


def save(df: pd.DataFrame, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    if path.endswith(".parquet"):
        df.to_parquet(path, index=False)
    elif path.endswith(".csv"):
        df.to_csv(path, index=False)
    else:
        df.to_json(path, orient="records", lines=True)


def load(path: str) -> pd.DataFrame:
    if path.endswith(".parquet"):
        return pd.read_parquet(path)
    if path.endswith(".csv"):
        return pd.read_csv(path)
    return pd.read_json(path, lines=True)
