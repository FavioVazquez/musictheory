"""Train our own byte-level BPE on exactly the corpus it is given (never a pretrained tokenizer).

Library: Hugging Face `tokenizers` (Hugging Face Inc., US; Apache-2.0), used only as a BPE training/encoding engine.
- Byte fallback: the base alphabet is all 256 bytes (byte-level BPE), so any input round-trips losslessly.
- Identity normalization (none), whitespace kept, digits not split.
- Pre-tokenization splits only at whitespace (a word keeps one leading space), so ABC groups such as `c2e2` or `C,`
  can merge; this is a choice to ablate on held-out bits per byte once the real corpus exists.
- Special tokens: <pad>, <eos> and the mode tokens <text>, <abc>. Corpus text is encoded with special-token
  matching off, so a literal "<abc>" in a document is plain text, never a control token.

- --mix abc=0.5,text=0.5 balances the training sample by characters per mode: each mode gets its share of a budget
  set by the scarcer mode, records kept by a stable hash of their id (deterministic, streaming, two passes).
- --max-record-chars W (default 200,000) limits what one prose record adds to the sample: a longer record contributes
  one window of W characters at a hash-chosen offset, and is kept with probability keep * len / W (capped at 1), so
  each source's expected share of the sample stays its share of the corpus. Without the window one 7.4M-character
  OCR'd repertory took 10% of the main1909 prose sample and ~200 vocabulary entries; a window without the
  length-proportional keep over-weighted short newspaper pages (54% of the sample vs 32% of the corpus)
  (leakage-auditor, 2026-11-21). Scores are never windowed.

CLI: mt-tokenizer --input data/build/v1/train.jsonl [--input text_train.jsonl] --experiment main1909 \
        --vocab-size 16384 --mix abc=0.5,text=0.5 --out runs/tok/tokenizer.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections.abc import Iterable
from pathlib import Path

from tokenizers import Regex, Tokenizer, decoders, models, pre_tokenizers, trainers

from .corpus import (check_path, file_sha256, held_out_record, input_record, iter_records, record_mode_and_body,
                     repo_relative, stable_split)

PAD, EOS = "<pad>", "<eos>"
MODE_TOKENS = {"text": "<text>", "abc": "<abc>"}
SPECIAL_TOKENS = [PAD, EOS, *MODE_TOKENS.values()]
# A run of non-space chars with at most one leading space; a whitespace run leaves its last space to the next word.
PRETOKENIZE_PATTERN = r" ?\S+|\s+?(?= \S)|\s+"


def new_tokenizer() -> Tokenizer:
    tok = Tokenizer(models.BPE())
    tok.normalizer = None
    tok.pre_tokenizer = pre_tokenizers.Sequence(
        [
            pre_tokenizers.Split(Regex(PRETOKENIZE_PATTERN), behavior="isolated"),
            pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=False),
        ]
    )
    tok.decoder = decoders.ByteLevel()
    return tok


def train_tokenizer(texts: Iterable[str], vocab_size: int, min_frequency: int = 2) -> Tokenizer:
    tok = new_tokenizer()
    trainer = trainers.BpeTrainer(
        vocab_size=vocab_size,
        min_frequency=min_frequency,
        special_tokens=SPECIAL_TOKENS,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
        show_progress=False,
    )
    tok.train_from_iterator(texts, trainer=trainer)
    tok.encode_special_tokens = True
    return tok


class MusicTokenizer:
    """Thin wrapper: encode document bodies with special-token matching off; insert control ids ourselves."""

    def __init__(self, tok: Tokenizer, path: str | None = None):
        self.tok = tok
        self.tok.encode_special_tokens = True
        self.path = path
        self.eos_id = tok.token_to_id(EOS)
        self.pad_id = tok.token_to_id(PAD)
        self.mode_ids = {m: tok.token_to_id(t) for m, t in MODE_TOKENS.items()}
        self.special_ids = {tok.token_to_id(t) for t in SPECIAL_TOKENS}
        assert None not in (self.eos_id, self.pad_id, *self.mode_ids.values())

    @classmethod
    def load(cls, path: str | Path) -> MusicTokenizer:
        return cls(Tokenizer.from_file(str(path)), str(path))

    @property
    def vocab_size(self) -> int:
        return self.tok.get_vocab_size()

    def encode(self, text: str) -> list[int]:
        return self.tok.encode(text, add_special_tokens=False).ids

    def encode_doc(self, mode: str, body: str) -> list[int]:
        return [self.mode_ids[mode], *self.encode(body), self.eos_id]

    def decode(self, ids: list[int], skip_special: bool = True) -> str:
        if skip_special:
            ids = [i for i in ids if i not in self.special_ids]
        return self.tok.decode(ids, skip_special_tokens=False)


def mix_keep_prob(char_counts: dict[str, int], mix: dict[str, float]) -> dict[str, float]:
    """Per-mode keep probability so kept characters follow `mix`, using as much of the scarcest mode as possible."""
    present = {m: w for m, w in mix.items() if char_counts.get(m, 0) > 0 and w > 0}
    if not present:
        raise ValueError(f"mix {mix} selects no mode present in {char_counts}")
    total_w = sum(present.values())
    budget = min(char_counts[m] / (w / total_w) for m, w in present.items())  # total chars we can afford
    return {m: (min(1.0, budget * (present[m] / total_w) / char_counts[m]) if m in present else 0.0)
            for m in char_counts}


def record_window(rec_id: str, body: str, max_chars: int) -> str:
    """body, or one max_chars window of it at an offset fixed by the id (starting after a whitespace)."""
    if not max_chars or len(body) <= max_chars:
        return body
    h = int.from_bytes(hashlib.sha256(f"win:{rec_id}".encode()).digest()[:8], "big")
    start = h % (len(body) - max_chars + 1)
    if start:
        m = re.search(r"\s", body[start : start + 1000])
        start += m.end() if m else 0
    return body[start : start + max_chars]


def sample_texts(inputs: list[str], experiment: str, mix: dict[str, float] | None, counts: dict,
                 exclude_val_frac: float = 0.0, max_record_chars: int = 200_000) -> Iterable[str]:
    def body_of(rec: dict) -> tuple[str, str]:
        mode, body = record_mode_and_body(rec)
        if mode != "abc":
            body = record_window(str(rec.get("id")), body, max_record_chars)
        return mode, body

    def boost(mode: str, n: int) -> float:  # a windowed record stands for len/W windows' worth of the corpus
        return n / max_record_chars if (mode != "abc" and max_record_chars and n > max_record_chars) else 1.0

    keep = None
    if mix:
        chars: dict[str, int] = {}
        for rec in iter_records(inputs, experiment, counts.setdefault("empty_records", {})):
            mode, body = record_mode_and_body(rec)
            chars[mode] = chars.get(mode, 0) + len(body)  # expected sampled chars = keep * full length
        keep = mix_keep_prob(chars, mix)
        counts["chars_available"], counts["keep_prob"] = chars, keep
    for rec in iter_records(inputs, experiment, counts.setdefault("empty_records", {})):
        if exclude_val_frac and stable_split(str(rec.get("id")), exclude_val_frac) == "val":
            continue  # held out by mt-prepare's hash split: keep it out of the vocabulary too
        mode, full = record_mode_and_body(rec)
        # stable_split(id, p) == "val" with probability p, deterministic per id
        p = min(1.0, keep.get(mode, 0.0) * boost(mode, len(full))) if keep is not None else 1.0
        if keep is not None and stable_split(f"tok:{rec.get('id')}", p) != "val":
            continue
        mode, body = body_of(rec)
        counts["records"][mode] = counts["records"].get(mode, 0) + 1
        counts["chars_used"][mode] = counts["chars_used"].get(mode, 0) + len(body)
        yield body


def save_tokenizer(tok: Tokenizer, out: str | Path, experiment: str, **info) -> dict:
    """Write tokenizer.json atomically plus tokenizer.meta.json (experiment, sha256, ...); prepare checks both."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tok.save(str(tmp))
    tmp.replace(out)
    meta = {"tokenizer": repo_relative(out), "sha256": file_sha256(out), "vocab_size": tok.get_vocab_size(),
            "special_tokens": SPECIAL_TOKENS, "pretokenize_pattern": PRETOKENIZE_PATTERN, "experiment": experiment,
            **portable_paths(info)}
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    return meta


def portable_paths(info: dict) -> dict:
    """Input paths in the metadata as repo-relative paths (corpus.repo_relative): inputs[*].path and .manifest, and
    the keys of sample.empty_records. The sha256, bytes and manifest_* fields that the gates check are unchanged."""
    info = dict(info)
    if isinstance(info.get("inputs"), list):
        info["inputs"] = [{**r, **{k: repo_relative(r[k]) for k in ("path", "manifest") if r.get(k)}}
                          if isinstance(r, dict) else r for r in info["inputs"]]
    sample = info.get("sample")
    if isinstance(sample, dict) and isinstance(sample.get("empty_records"), dict):
        info["sample"] = {**sample, "empty_records": {repo_relative(k): v for k, v in sample["empty_records"].items()}}
    return info


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", action="append", required=True, help="corpus jsonl (repeatable); train split only")
    ap.add_argument("--experiment", choices=["main1909", "calib1890", "c1750"], required=True)
    ap.add_argument("--vocab-size", type=int, default=16384)
    ap.add_argument("--min-frequency", type=int, default=2)
    ap.add_argument("--mix", default="", help="e.g. abc=0.5,text=0.5 (by characters); default: everything")
    ap.add_argument("--exclude-val-frac", type=float, default=0.0,
                    help="leave out records mt-prepare --val-frac would put in val (use when there are no val files)")
    ap.add_argument("--max-record-chars", type=int, default=200_000,
                    help="longest window one prose record adds to the sample (0 = whole records)")
    ap.add_argument("--out", required=True, help="output tokenizer.json path")
    args = ap.parse_args(argv)
    mix = {k: float(v) for k, v in (p.split("=") for p in args.mix.split(","))} if args.mix else None
    for p in args.input:
        check_path(p)
    inputs = [input_record(p) for p in args.input]  # checked against the data-build manifest before training
    counts: dict = {"records": {}, "chars_used": {}}
    tok = train_tokenizer(sample_texts(args.input, args.experiment, mix, counts, args.exclude_val_frac,
                                       args.max_record_chars),
                          args.vocab_size, args.min_frequency)
    meta = save_tokenizer(tok, args.out, args.experiment, requested_vocab_size=args.vocab_size,
                          inputs=inputs, mix=mix,
                          exclude_val_frac=args.exclude_val_frac,
                          max_record_chars=args.max_record_chars, sample=counts,
                          held_out=held_out_record(args.input))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
