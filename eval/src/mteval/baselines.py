"""Baseline generators. Each writes a run directory in the generations format of docs/ARCHITECTURE.md
(samples/<sample_id>.abc + samples/index.jsonl), so the report treats baselines and model arms identically.

* ngram<n>: token n-gram over canonical-ABC tokens, trained on the same training split; sampled with backoff to the
  longest seen context (Brants et al. 2007 "stupid backoff" order rule), temperature 1. No smoothing beyond backoff:
  an n-gram that copies is a baseline that copies, and the copy detector reports it.
* shuffle_bars: a training piece with its bars (all voices together) randomly permuted.
* shuffle_pitches: a training piece with the attacked pitches of each voice permuted (rhythm kept).
* random: uniform-random notes filling valid bars (metres and lengths drawn from the training corpus).
"""

from __future__ import annotations

import json
import os
import random
import re
from collections import Counter
from fractions import Fraction

import numpy as np

from .piece import Event, Piece, parse_abc

# ---------------------------------------------------------------------------------------------- ABC writer

_LETTERS = {0: ("C", 0), 1: ("C", 1), 2: ("D", 0), 3: ("E", -1), 4: ("E", 0), 5: ("F", 0), 6: ("F", 1), 7: ("G", 0),
            8: ("A", -1), 9: ("A", 0), 10: ("B", -1), 11: ("B", 0)}
_ACC = {-2: "__", -1: "_", 0: "=", 1: "^", 2: "^^"}


def pitch_text(midi: int, spell: tuple[str, int] | None = None) -> str:
    from .piece import STEP_SEMI

    if spell is None:
        spell = _LETTERS[midi % 12]
    letter, alter = spell
    octave = (midi - alter - STEP_SEMI[letter]) // 12 - 1
    if octave >= 5:
        name = letter.lower() + "'" * (octave - 5)
    else:
        name = letter + "," * (4 - octave)
    return _ACC[alter] + name


def length_text(units: Fraction) -> tuple[str, str]:
    """(tuplet prefix, length suffix) for a duration in L:1/8 units."""
    prefix = ""
    den = units.denominator
    odd = den
    while odd % 2 == 0:
        odd //= 2
    if odd > 1:
        q = 1
        while q * 2 < odd:
            q *= 2
        prefix = f"({odd}:{q}:1"
        units = units * odd / q
    if units == 1:
        return prefix, ""
    if units.denominator == 1:
        return prefix, str(units.numerator)
    num = "" if units.numerator == 1 else str(units.numerator)
    return prefix, f"{num}/{units.denominator}"


def write_abc(piece: Piece) -> str:
    """Piece -> canonical-style interleaved ABC (K:C, every accidental explicit, L:1/8)."""
    first_ts = next((b.ts for b in piece.bars if b.ts), (4, 4))
    head = ["X:1", f"M:{first_ts[0]}/{first_ts[1]}", "L:1/8", "K:C"]
    vids = sorted(piece.voices)
    for i, _ in enumerate(vids, 1):
        head.append(f"V:{i}")
    by_bar: dict[tuple[int, int], list[Event]] = {}
    for vi, v in enumerate(vids, 1):
        for e in piece.voices[v]:
            by_bar.setdefault((vi, piece.bar_index_at(e.onset)), []).append(e)
    lines = []
    cur_ts = first_ts
    for bi, b in enumerate(piece.bars):
        segs = []
        for vi in range(1, len(vids) + 1):
            evs = by_bar.get((vi, bi), [])
            toks = []
            if b.ts and b.ts != cur_ts and vi == 1:
                toks.append(f"[M:{b.ts[0]}/{b.ts[1]}]")
            if not evs:
                pre, ln = length_text(b.length * 2)
                toks.append(pre + "z" + ln)
            for e in evs:
                pre, ln = length_text(e.dur * 2)
                if not e.midis:
                    body = "z"
                elif len(e.midis) == 1:
                    body = pitch_text(e.midis[0], e.spells[0] if e.spells else None)
                else:
                    sp = list(e.spells) if len(e.spells) == len(e.midis) else [None] * len(e.midis)
                    body = "[" + "".join(pitch_text(m, s) for m, s in zip(e.midis, sp)) + "]"
                toks.append(pre + body + ln + ("-" if e.tie_out and e.midis else ""))
            segs.append(f"[V:{vi}]" + " ".join(toks) + "|")
        if b.ts:
            cur_ts = b.ts
        lines.append("".join(segs))
    return "\n".join(head + lines) + "\n"


# ---------------------------------------------------------------------------------------------- shuffles


def shuffle_bars(abc_text: str, rng: random.Random) -> str:
    lines = abc_text.strip("\n").split("\n")
    head = [ln for ln in lines if re.match(r"^[A-Za-z]:", ln)]
    body = [ln for ln in lines if not re.match(r"^[A-Za-z]:", ln)]
    rng.shuffle(body)
    return "\n".join(head + body) + "\n"


def shuffle_pitches(piece: Piece, rng: random.Random) -> Piece:
    voices = {}
    for v, evs in piece.voices.items():
        pitched = [i for i, e in enumerate(evs) if e.attack]
        contents = [(evs[i].midis, evs[i].spells) for i in pitched]
        rng.shuffle(contents)
        new = [Event(e.onset, e.dur, e.midis, e.spells, False, False) for e in evs]
        for i, (m, s) in zip(pitched, contents):
            new[i] = Event(new[i].onset, new[i].dur, m, s)
        # tie continuations become fresh attacks of the same (shuffled) pitch as their predecessor
        for i, e in enumerate(evs):
            if e.tie_in and i > 0 and new[i - 1].midis:
                new[i] = Event(e.onset, e.dur, new[i - 1].midis, new[i - 1].spells)
        voices[v] = new
    return Piece(piece.bars, voices, dict(piece.meta))


# ---------------------------------------------------------------------------------------------- random


def random_piece(rng: random.Random, ts: tuple[int, int], n_bars: int, n_voices: int = 2) -> Piece:
    from .piece import Bar

    bar_len = Fraction(4 * ts[0], ts[1])
    bars = [Bar(bar_len * i, bar_len, ts, 0) for i in range(n_bars)]
    choices = [Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(3, 2), Fraction(2)]
    ranges = [(60, 84), (36, 60), (48, 72), (40, 64)]
    voices = {}
    for v in range(1, n_voices + 1):
        lo, hi = ranges[(v - 1) % len(ranges)]
        evs = []
        for b in bars:
            t = Fraction(0)
            while t < bar_len:
                d = min(rng.choice(choices), bar_len - t)
                if rng.random() < 0.1:
                    midis: tuple[int, ...] = ()
                elif v > 1 and rng.random() < 0.3:
                    midis = tuple(sorted(rng.sample(range(lo, hi + 1), rng.choice([2, 3]))))
                else:
                    midis = (rng.randint(lo, hi),)
                evs.append(Event(b.start + t, d, midis))
                t += d
        voices[v] = evs
    return Piece(bars, voices, {})


# ---------------------------------------------------------------------------------------------- n-gram

_NG_TOKEN = re.compile(
    r"\[V:\d+\]|\[[MKL]:[^\]]*\]|:\|\]|\|\]|\|\||::|:\||\|:|\|[1-9]?|\[[1-9]"
    r"|\(\d+(?::\d*(?::\d+)?)?"
    r"|\[(?:(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*)+\]\d*(?:/\d*)?-?"
    r"|(?:\^\^|\^|__|_|=)?[A-Ga-gzx][,']*\d*(?:/\d*)?-?"
    r"|\S"
)


def abc_tokens(text: str) -> list[str]:
    """Header lines become single tokens; body lines are tokenized and end with a newline token."""
    toks: list[str] = []
    for ln in text.strip("\n").split("\n"):
        if re.match(r"^[A-Za-z]:", ln):
            toks.append(ln.strip())
            toks.append("\n")
        else:
            toks.extend(_NG_TOKEN.findall(ln))
            toks.append("\n")
    return toks


def detokenize(toks: list[str]) -> str:
    out = []
    line: list[str] = []
    for t in toks:
        if t == "\n":
            out.append(" ".join(line).replace("] ", "]").replace(" |", "|"))
            line = []
        else:
            line.append(t)
    if line:
        out.append(" ".join(line))
    return "\n".join(out) + "\n"


class NGram:
    BOS, EOS = "<s>", "</s>"

    def __init__(self, order: int):
        self.order = order
        self.vocab: dict[str, int] = {}
        self.inv: list[str] = []
        self.tables: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []

    def _id(self, t: str) -> int:
        if t not in self.vocab:
            self.vocab[t] = len(self.inv)
            self.inv.append(t)
        return self.vocab[t]

    @staticmethod
    def _ctx_hash(ids: np.ndarray, n: int) -> np.ndarray:
        """Hash of the n-1 tokens preceding each position (positions >= n-1)."""
        L = len(ids)
        h = np.zeros(L - (n - 1), dtype=np.uint64)
        P = np.uint64(1_000_003)
        with np.errstate(over="ignore"):
            for j in range(n - 1):
                h = h * P + ids[j:L - (n - 1) + j].astype(np.uint64) + np.uint64(1)
        return h.view(np.int64)

    def fit(self, texts) -> "NGram":
        seqs = []
        for t in texts:
            ids = [self._id(self.BOS)] * (self.order - 1) + [self._id(x) for x in abc_tokens(t)] + [self._id(self.EOS)]
            seqs.append(np.array(ids, dtype=np.int64))
        self.tables = []
        for n in range(1, self.order + 1):
            ctxs, nxts = [], []
            for ids in seqs:
                if n == 1:
                    ctxs.append(np.zeros(len(ids), dtype=np.int64))
                    nxts.append(ids)
                else:
                    ctxs.append(self._ctx_hash(ids, n)[:len(ids) - (n - 1)])
                    nxts.append(ids[n - 1:])
            C = np.concatenate(ctxs)
            N = np.concatenate(nxts)
            order = np.lexsort((N, C))
            C, N = C[order], N[order]
            change = np.ones(len(C), dtype=bool)
            change[1:] = (C[1:] != C[:-1]) | (N[1:] != N[:-1])
            starts = np.nonzero(change)[0]
            counts = np.diff(np.append(starts, len(C)))
            self.tables.append((C[starts], N[starts], counts))
        return self

    def sample(self, rng: np.random.Generator, max_tokens: int = 4000, prefix: str | None = None) -> str:
        """Sample a piece; with `prefix` (header + prompt bars) the n-gram continues the prompt, which stays in
        the output (the report strips `prompt_bars` before scoring)."""
        hist = [self.vocab[self.BOS]] * (self.order - 1)
        out: list[str] = []
        if prefix:
            for t in abc_tokens(prefix):
                hist.append(self.vocab.get(t, self.vocab[self.BOS]))
                out.append(t)
        eos = self.vocab[self.EOS]
        for _ in range(max_tokens):
            nxt = None
            for n in range(self.order, 0, -1):
                C, N, cnt = self.tables[n - 1]
                if n == 1:
                    key = 0
                else:
                    key = int(self._ctx_hash(np.array(hist[-(n - 1):] + [0], dtype=np.int64), n)[0])  # dummy next token
                lo = np.searchsorted(C, key, "left")
                hi = np.searchsorted(C, key, "right")
                if hi > lo:
                    p = cnt[lo:hi] / cnt[lo:hi].sum()
                    nxt = int(N[lo + rng.choice(hi - lo, p=p)])
                    break
            if nxt is None or nxt == eos:
                break
            hist.append(nxt)
            if self.inv[nxt] != self.BOS:
                out.append(self.inv[nxt])
        return detokenize(out)


# ---------------------------------------------------------------------------------------------- run writer


def write_run(out_dir: str, arm: str, samples: list[str], seed: int, extra: dict | None = None,
              rows: list[dict] | None = None) -> None:
    sdir = os.path.join(out_dir, "samples")
    os.makedirs(sdir, exist_ok=True)
    with open(os.path.join(sdir, "index.jsonl"), "w", encoding="utf-8") as idx:
        for i, text in enumerate(samples):
            sid = f"{arm}_{i:05d}"
            with open(os.path.join(sdir, f"{sid}.abc"), "w", encoding="utf-8") as fh:
                fh.write(text)
            row = {"sample_id": sid, "checkpoint": None, "arm": arm, "prompt_id": None, "temperature": 1.0,
                   "seed": seed}
            row.update(extra or {})
            if rows:
                row.update(rows[i])
            idx.write(json.dumps(row) + "\n")


def first_bars(abc_text: str, k: int) -> str:
    """Header plus the first k body lines (canonical ABC: one bar per line)."""
    lines = abc_text.strip("\n").split("\n")
    n_head = 0
    while n_head < len(lines) and re.match(r"^[A-Za-z]:", lines[n_head]):
        n_head += 1
    head, body = lines[:n_head], [ln for ln in lines[n_head:] if ln]
    bad = [ln for ln in head if ln[0] not in "XMLQKV"]
    if bad or any(re.match(r"^[A-Za-z]:", ln) for ln in body[:k]):
        raise ValueError(f"non-canonical field line in a prompt: {(bad or body[:k])[0][:40]!r}")
    return "\n".join(head + body[:k]) + "\n"


def generate(kind: str, train_texts: list[str], n: int, seed: int, order: int = 5,
             prompts: list[str] | None = None) -> list[str]:
    rng = random.Random(seed)
    if kind == "ngram":
        model = NGram(order).fit(train_texts)
        g = np.random.default_rng(seed)
        if prompts:
            return [model.sample(g, prefix=prompts[i % len(prompts)]) for i in range(n)]
        return [model.sample(g) for _ in range(n)]
    if kind == "shuffle_bars":
        return [shuffle_bars(rng.choice(train_texts), rng) for _ in range(n)]
    if kind == "shuffle_pitches":
        return [write_abc(shuffle_pitches(parse_abc(rng.choice(train_texts)), rng)) for _ in range(n)]
    if kind == "random":
        pieces = [parse_abc(rng.choice(train_texts)) for _ in range(min(500, len(train_texts)))]
        meters = Counter(b.ts for p in pieces for b in p.bars[:1] if b.ts)
        lengths = [len(p.bars) for p in pieces if p.bars]
        nvoices = [len(p.voices) for p in pieces if p.voices]
        mlist, mw = zip(*meters.items()) if meters else (((4, 4),), (1,))
        out = []
        for _ in range(n):
            ts = rng.choices(mlist, weights=mw)[0]
            out.append(write_abc(random_piece(rng, ts, max(4, min(64, rng.choice(lengths or [16]))),
                                              min(4, rng.choice(nvoices or [2])))))
        return out
    raise ValueError(kind)
