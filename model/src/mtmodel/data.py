"""Token streams and a weighted mixture with step-deterministic batches.

The batch for (seed, step, micro) is a pure function of those numbers, so a resumed run sees exactly the batches an
uninterrupted run would have seen, without saving loader state.

Mixture: each row of a micro-batch picks a stream by weight (scores `abc`, `music_prose`, `general`, ...), then a
random window of that stream. A stream with several variants (transposed score epochs) uses variant
`epoch % n_variants`, where `epoch` = tokens drawn from that stream so far (expected value, from the step number)
divided by the variant length: a fresh random key for every piece in every epoch.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
import torch

from .corpus import check_path

log = logging.getLogger("mtmodel.train")


NOTE_Q = 0.5  # v3 prereg 2.3: share of note-weighted windows that start at a work's first token (fixed, not tuned)


def starts_path(stream_file: str | Path) -> Path:
    """<file>.starts.npy next to an abc stream file (mt-prepare): (n_works, 2) int64 rows of (token offset of the
    work's first chunk, the record's notes count, 0 if unknown), in stream order (v3 M4)."""
    p = Path(stream_file)
    return p.with_name(p.stem + ".starts.npy")


class TokenStream:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.data = np.memmap(self.path, dtype=np.uint16, mode="r")
        self.starts: tuple[np.ndarray, np.ndarray] | None = None  # (work offsets, cumulative note weights)

    def load_starts(self) -> None:
        """Read this file's work-start index (v3 M4 note-weighted starts); refuses one without note counts."""
        idx = np.load(check_path(starts_path(self.path)))
        if idx.ndim != 2 or idx.shape[1] != 2 or not len(idx):
            raise ValueError(f"{starts_path(self.path)}: not a start index")
        offs, w = idx[:, 0], idx[:, 1].astype(np.float64)
        if (w <= 0).any():
            raise ValueError(f"{starts_path(self.path)}: {int((w <= 0).sum())} works without a notes count; "
                             "note-weighted starts need every record's notes")
        if offs.min() < 0 or offs.max() >= len(self) or (np.diff(offs) <= 0).any():
            raise ValueError(f"{starts_path(self.path)}: offsets out of order or outside the stream")
        self.starts = (offs, np.cumsum(w) / w.sum())

    def __len__(self) -> int:
        return int(self.data.shape[0])

    def windows(self, rng: np.random.Generator, n: int, block_size: int,
                q: float = 0.0) -> tuple[np.ndarray, np.ndarray]:
        """n random windows. q = 0 (v2, work-weighted): starts uniform over tokens, drawn exactly as before. q > 0
        (v3 note-weighted): the same uniform draw, then with probability q a start at a work drawn by notes."""
        hi = len(self) - block_size - 1
        if hi < 1:
            raise ValueError(f"{self.path} has {len(self)} tokens, fewer than block_size+2={block_size + 2}")
        ix = rng.integers(0, hi, size=n)
        if q > 0:  # note-weighted (v3 2.3): with probability q, the first token of a work drawn by notes
            if self.starts is None:
                raise ValueError(f"{self.path}: note-weighted windows need load_starts() first")
            offs, cdf = self.starts
            at_work = rng.random(n) < q
            j = np.minimum(np.searchsorted(cdf, rng.random(n), side="right"), len(offs) - 1)
            ix = np.where(at_work, np.minimum(offs[j], hi), ix)  # a work in the last window starts it at the edge
        x = np.stack([self.data[i : i + block_size] for i in ix]).astype(np.int64)
        y = np.stack([self.data[i + 1 : i + 1 + block_size] for i in ix]).astype(np.int64)
        return x, y


def to_device(x: np.ndarray, y: np.ndarray, device: str | torch.device):
    x, y = torch.from_numpy(x), torch.from_numpy(y)
    if str(device).startswith("cuda"):
        return x.pin_memory().to(device, non_blocking=True), y.pin_memory().to(device, non_blocking=True)
    return x.to(device), y.to(device)


def parse_mix(spec: str) -> dict[str, float] | None:
    """'abc=0.3,music_prose=0.2,general=0.5' -> weights; 'natural' -> None (proportional to stream size)."""
    if spec.strip() in ("", "natural"):
        return None
    out = {}
    for part in spec.split(","):
        name, w = part.split("=")
        out[name.strip()] = float(w)
    return out


class Mixture:
    def __init__(self, data_dir: str | Path, meta: dict, split: str, mix: str = "natural", block_size: int = 0,
                 starts: str = "work", note_q: float = NOTE_Q):
        if starts not in ("work", "note"):
            raise ValueError(f"starts must be work or note, not {starts!r}")
        self.split = split
        self.q = {"abc": note_q} if starts == "note" else {}
        self.streams: dict[str, list[TokenStream]] = {}
        for name, info in meta["streams"].items():
            e = info.get(split)
            if not e or not e["tokens"][0]:
                continue
            if min(e["tokens"]) < block_size + 2:
                log.warning(f"{split} stream {name!r} has {min(e['tokens'])} tokens, fewer than one window "
                            f"({block_size + 2}); left out")
                continue
            self.streams[name] = [TokenStream(check_path(Path(data_dir) / f)) for f in e["files"]]
        if not self.streams:
            raise ValueError(f"no {split} streams in {data_dir}")
        for name in self.q:
            if name not in self.streams:
                raise ValueError(f"note-weighted starts need an {name!r} {split} stream in {data_dir}")
            for s in self.streams[name]:
                s.load_starts()
        wanted = parse_mix(mix)
        if wanted is None:
            raw = {n: float(len(v[0])) for n, v in self.streams.items()}
        else:
            missing = [n for n in wanted if n not in self.streams and wanted[n] > 0]
            if missing:
                log.warning(f"mix {mix!r}: streams {missing} absent from {split} data; renormalizing over the rest")
            raw = {n: w for n, w in wanted.items() if n in self.streams and w > 0}
            if not raw:
                raise ValueError(f"mix {mix!r} selects no stream present in {sorted(self.streams)}")
        total = sum(raw.values())
        self.weights = {n: w / total for n, w in raw.items()}
        self.names = list(self.weights)
        self.p = np.array([self.weights[n] for n in self.names])

    def tokens(self, name: str) -> int:
        return len(self.streams[name][0])

    def variant(self, name: str, tokens_drawn: float) -> TokenStream:
        vs = self.streams[name]
        return vs[int(tokens_drawn // len(vs[0])) % len(vs)]

    def epochs_at(self, name: str, total_tokens: float) -> float:
        return total_tokens * self.weights[name] / self.tokens(name)

    def batch(self, rng: np.random.Generator, batch_size: int, block_size: int, device, total_tokens: float):
        """`total_tokens` = training tokens seen before this batch (picks the transposition variant)."""
        choice = rng.choice(len(self.names), size=batch_size, p=self.p)
        xs = np.empty((batch_size, block_size), dtype=np.int64)
        ys = np.empty((batch_size, block_size), dtype=np.int64)
        for j, name in enumerate(self.names):
            rows = np.flatnonzero(choice == j)
            if rows.size:
                stream = self.variant(name, total_tokens * self.weights[name])
                xs[rows], ys[rows] = stream.windows(rng, rows.size, block_size, self.q.get(name, 0.0))
        return to_device(xs, ys, device)

    def stream_batch(self, name: str, rng: np.random.Generator, batch_size: int, block_size: int, device):
        x, y = self.streams[name][0].windows(rng, batch_size, block_size)
        return to_device(x, y, device)


def train_rng(seed: int, step: int, micro: int) -> np.random.Generator:
    return np.random.default_rng([seed, 0, step, micro])


def val_rng(seed: int, i: int, stream: int = 0) -> np.random.Generator:
    return np.random.default_rng([seed, 1, stream, i])


def load_meta(data_dir: str | Path) -> dict:
    meta = json.loads((Path(data_dir) / "meta.json").read_text())
    if meta.get("format") != 2:
        raise SystemExit(f"{data_dir}/meta.json is an old data format; rebuild it with mt-prepare")
    return meta


def bytes_per_token(meta: dict, name: str, split: str = "val") -> float | None:
    e = meta["streams"].get(name, {}).get(split)
    if not e or not e["tokens"][0]:
        return None
    return e["bytes"][0] / e["tokens"][0]
