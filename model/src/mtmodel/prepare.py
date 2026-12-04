"""Tokenize corpus jsonl into named uint16 token streams for the trainer.

Each document becomes  <mode> body <eos>  (mode = abc | text). Documents go to one stream per kind:
`abc` (scores), and for text records their `kind` (`music_prose`, `general`; `text` if absent). The trainer mixes
streams by weight (train.py --mix), so the score / music-prose / general-text ratio is a training choice, not baked in.

- ABC pieces longer than the context are split at bar lines with the header repeated (corpus.chunk_abc).
- --augment-epochs E > 0 writes E variants of the training score stream, train_abc_e{k}.bin; in variant k every
  piece is transposed by its own deterministic random shift in -5..+6 semitones (transpose.epoch_shift), i.e. a fresh
  random key per epoch. Validation scores stay in their original keys. Text is never transposed.
- Val comes from --val files, or else from a stable hash of the record id (--val-frac).
- --cap general=2e9 limits a text stream's training tokens: a first pass measures the stream's characters and
  characters per token, then records are kept by a stable hash of their id with the matching probability (an
  unbiased, deterministic subset), with the cap as a hard stop. Val text streams are capped by --val-cap (default 20M
  tokens). Scores are never capped. Text is tokenized in chunks, so tens of GB never sit in memory at once.

meta.json lists inputs with sha256, the tokenizer sha256, and per stream and split: files, tokens, UTF-8 bytes of the
document bodies (for bits per byte), records and chunks. Its own sha256 is the data manifest hash in every run.

CLI: mt-prepare --train data/build/v1/train.jsonl --train data/build/v1/text_train.jsonl \
        --val data/build/v1/val.jsonl --val data/build/v1/text_val.jsonl --experiment main1909 \
        --tokenizer runs/tok/tokenizer.json --block-size 2048 --augment-epochs 8 --out runs/data/v1-main1909
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np

from .corpus import (LeakageError, check_path, chunk_abc, file_sha256, held_out_record, input_record, is_v3h_at,
                     iter_records, record_mode_and_body, stable_split)
from .tokenizer import MusicTokenizer
from .transpose import SHIFTS, TransposeError, epoch_shift, transpose_abc
from .data import starts_path


def strip_v3h_line(abc: str) -> tuple[str, bool]:
    """(the score without its %v3h line, whether it had one): what mt-prepare --strip-v3h trains the no-header runs
    on. Only a line at its one allowed place (corpus.is_v3h_at) is removed; nothing else changes."""
    lines = abc.split("\n")
    if is_v3h_at(lines, 1):
        return "\n".join(lines[:1] + lines[2:]), True
    return abc, False


def stream_of(rec: dict, mode: str) -> str:
    return "abc" if mode == "abc" else (rec.get("kind") or "text")


def encode_docs(tok: MusicTokenizer, mode: str, bodies: list[str], budget: int,
                firsts: list[int] | None = None) -> tuple[list[list[int]], int, int]:
    """Encode bodies as documents (ABC chunked to fit). Returns (docs, utf8 bytes, chunks). `firsts`, when given,
    receives each body's first document index in `docs` (v3 M4: where a work starts in the stream)."""
    docs, nbytes = [], 0
    # encode_batch_fast skips offsets (same ids, much less memory per token)
    encs = tok.tok.encode_batch_fast(bodies, add_special_tokens=False) if bodies else []
    for body, enc in zip(bodies, encs, strict=True):
        if firsts is not None:
            firsts.append(len(docs))
        if mode == "abc" and len(enc.ids) > budget:
            pieces = chunk_abc(body, lambda s: len(tok.encode(s)), budget)
            for piece in pieces:
                docs.append(tok.encode_doc(mode, piece))
        else:
            docs.append([tok.mode_ids[mode], *enc.ids, tok.eos_id])
        nbytes += len(body.encode("utf-8"))
    return docs, nbytes, len(docs)


def write_starts(stream_file: Path, index: np.ndarray) -> dict:
    path = starts_path(stream_file)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        np.save(f, index)
    tmp.replace(path)
    return {"file": path.name, "works": int(index.shape[0]), "notes": int(index[:, 1].sum()),
            "works_without_notes": int((index[:, 1] <= 0).sum()), "sha256": file_sha256(path)}


class StreamWriter:
    """Appends uint16 documents to <name>.tmp; close() renames it into place (atomic per file)."""

    def __init__(self, path: Path):
        self.path, self.tmp = path, path.with_suffix(".tmp")
        self.f = open(self.tmp, "wb")
        self.tokens = self.bytes = self.chunks = self.records = 0

    def write(self, docs: list[list[int]], nbytes: int, nrecords: int) -> None:
        n = sum(len(d) for d in docs)
        np.fromiter((t for d in docs for t in d), dtype=np.uint16, count=n).tofile(self.f)
        self.tokens += n
        self.bytes += nbytes
        self.chunks += len(docs)
        self.records += nrecords

    def close(self) -> None:
        self.f.close()
        self.tmp.replace(self.path)


def _transpose_one(args: tuple[str, int]) -> tuple[str, int, bool]:
    body, s = args
    try:
        return transpose_abc(body, s), s, True
    except TransposeError:
        return body, s, False


def _transpose_all(bodies: list[str], shifts: list[int], workers: int) -> list[tuple[str, int, bool]]:
    """Transpose in a process pool (pure function, order kept: same output as serial)."""
    jobs = list(zip(bodies, shifts, strict=True))
    if workers <= 1 or len(jobs) < 2000:
        return [_transpose_one(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        return pool.map(_transpose_one, jobs, chunksize=64)


def parse_caps(spec: str) -> dict[str, int]:
    """'general=2e9,music_prose=5e8' -> {stream: max training tokens}."""
    return {k.strip(): int(float(v)) for k, v in (p.split("=") for p in spec.split(",") if p.strip())} if spec else {}


BEGIN_RECORD = "model/results/v3-stage1-begin.json"


def check_btune_inputs(train: list[str], val: list[str], split: str, stamp: str, window: int, build: str,
                       btune_config: str, repo: str) -> dict:
    """The proof that lets mt-prepare read one stamped btune window's g0_train / g0_val outside data/build/
    (director's ruling 2026-12-04, v3 stage 1 design B):
      - the begin record is on main and names this build's manifest; the build is one the v3 twin pins and its
        c1750/train.jsonl matches the manifest;
      - the stamp is committed on main and names this splits.json (btune.check_stamp), and the split re-derives from
        the build (btune.verify_split);
      - --train / --val are exactly <split>/t<window>/g0_train.jsonl and g0_val.jsonl (resolved paths), with the
        sha256s the stamped splits.json names;
      - every record (line) of both is byte-identical to the build's c_train line with the same id; the first one
        that is not refuses.
    Returns what goes into meta["btune"]."""
    from . import btune
    from .protocol import effective
    repo_p, build_p, split_p = btune.check_repo(Path(repo)), Path(build), Path(split)   # the code's own repository
    begin = json.loads(btune.committed_on_main_file(repo_p / BEGIN_RECORD, repo_p, "the stage 1 begin record").read_text())
    man = file_sha256(build_p / "manifest.json")
    if man != (begin.get("build") or {}).get("manifest_sha256"):
        raise LeakageError(f"{build}: not the build the begin record names")
    twin = effective(repo_p)
    btune.check_pin(man, twin)
    btune.check_stamp(split_p, Path(stamp), repo_p)
    btune.verify_split(split_p, Path(btune_config), twin, build_p)
    row = json.loads((split_p / "splits.json").read_text())["transitions"][int(window)]
    want = {"train": split_p / f"t{int(window)}" / "g0_train.jsonl", "val": split_p / f"t{int(window)}" / "g0_val.jsonl"}
    for name, given in (("train", train), ("val", val)):
        if [str(Path(x).resolve()) for x in given] != [str(want[name].resolve())]:
            raise LeakageError(f"--{name} must be exactly {want[name]} for a stamped btune window")
        if file_sha256(want[name]) != row[f"g0_{name}_sha256"]:
            raise LeakageError(f"{want[name]} is not the file the stamped splits.json names")
    ctrain = build_p / "c1750" / "train.jsonl"
    if file_sha256(ctrain) != btune.manifest_file_sha(build_p, "c1750/train.jsonl"):
        raise LeakageError(f"{ctrain} does not match the build manifest")
    by_id = {}
    for raw in open(ctrain, "rb"):
        if raw.strip():
            line = raw.rstrip(b"\n")
            rid = json.loads(line)["id"]
            if rid in by_id:   # the proof must not depend on line order (audit E3)
                raise LeakageError(f"{ctrain}: duplicate record id {rid!r}")
            by_id[rid] = line
    n = 0
    for name in ("train", "val"):
        for lineno, raw in enumerate(open(want[name], "rb"), 1):
            if not raw.strip():
                continue
            line = raw.rstrip(b"\n")
            rid = json.loads(line).get("id")
            if by_id.get(rid) != line:
                raise LeakageError(f"{want[name]}:{lineno}: record {rid!r} is not byte-identical to a c_train record of "
                                   f"the pinned build")
            n += 1
    return {"split_sha256": file_sha256(split_p / "splits.json"), "stamp_sha256": file_sha256(Path(stamp)),
            "window": int(window), "t": row["t"], "build_manifest_sha256": man,
            "g0_train_sha256": row["g0_train_sha256"], "g0_val_sha256": row["g0_val_sha256"],
            "records_proven": n, "build_dir": build_p}


def prepare(train: list[str], val: list[str], experiment: str, tokenizer: str, block_size: int, out: str,
            val_frac: float = 0.02, augment_epochs: int = 0, seed: int = 1909, caps: dict[str, int] | None = None,
            val_cap: int = 20_000_000, chunk_records: int = 20_000, workers: int = 0,
            chunk_chars: int = 64_000_000, scores_only: bool = False, strip_v3h: bool = False,
            btune: dict | None = None) -> dict:
    """btune: {split, stamp, window, build, btune_config, repo} when train / val are a stamped btune window's files
    (design B). prepare itself runs check_btune_inputs on them before the allow-list is entered (audit E2)."""
    if btune is not None:
        if experiment != "c1750":
            raise LeakageError("a stamped btune window is c1750 data only")
        from .corpus import stamped_split_inputs
        args = dict(btune)
        btune = check_btune_inputs(train, val, **btune)
        build_dir = btune["build_dir"]
        with stamped_split_inputs({str(train[0]): build_dir, str(val[0]): build_dir}):
            meta = prepare(train, val, experiment, tokenizer, block_size, out, val_frac, augment_epochs, seed, caps,
                           val_cap, chunk_records, workers, chunk_chars, scores_only, strip_v3h)
        # the proof's result, and its arguments so mt-train re-proves the same files on every run (never committed)
        from .data import starts_path
        files = sorted({f for info in meta["streams"].values() for split in ("train", "val")
                        for f in (info.get(split) or {}).get("files", [])})
        files += sorted(starts_path(f).name for f in files if (Path(out) / starts_path(f).name).exists())
        meta["btune"] = {**{k: v for k, v in btune.items() if k != "build_dir"},
                         "stream_files_sha256": {f: file_sha256(Path(out) / f) for f in files},   # audit T-a
                         "args": {k: (int(v) if k == "window" else str(Path(v).resolve()))
                                  for k, v in args.items()}}
        tmp = Path(out) / "meta.json.tmp"
        tmp.write_text(json.dumps(meta, indent=2) + "\n")
        tmp.replace(Path(out) / "meta.json")
        return meta
    workers = workers or min(16, os.cpu_count() or 1)
    tok_meta_path = Path(tokenizer).with_suffix(".meta.json")
    if not tok_meta_path.exists():
        raise LeakageError(f"{tok_meta_path} missing: build tokenizers with mt-tokenizer so their experiment is known")
    tok_meta = json.loads(tok_meta_path.read_text())
    if tok_meta.get("experiment") != experiment:
        raise LeakageError(f"tokenizer {tokenizer} was trained for {tok_meta.get('experiment')!r}, not {experiment!r}")
    if tok_meta.get("sha256") != file_sha256(tokenizer):
        raise LeakageError(f"tokenizer {tokenizer} does not match the sha256 in {tok_meta_path}")
    if not val and (tok_meta.get("exclude_val_frac") or 0.0) != val_frac and tok_meta.get("inputs"):
        print(f"note: tokenizer exclude_val_frac={tok_meta.get('exclude_val_frac')} differs from val_frac={val_frac}; "
              "held-out records may have shaped the vocabulary")
    for p in [*train, *val]:
        check_path(p)
    # verify every input against its data-build manifest (when one lists it) before any work; recorded in meta.json
    inputs = {"train": [input_record(p) for p in train], "val": [input_record(p) for p in val]}
    from .protocol import check_v3_tokenizer
    check_v3_tokenizer([*inputs["train"], *inputs["val"]], file_sha256(tokenizer))  # docs/v3 data: A1's tokenizer only
    tok_builds = {r.get("manifest_sha256") for r in tok_meta.get("inputs") or [] if isinstance(r, dict)} - {None}
    our_builds = {r.get("manifest_sha256") for rs in inputs.values() for r in rs} - {None}
    if tok_builds and our_builds and tok_builds != our_builds:
        raise LeakageError(f"tokenizer {tokenizer} was trained on another data build (manifest sha256 differs)")
    tok = MusicTokenizer.load(tokenizer)
    assert tok.vocab_size <= 65536, "uint16 streams need vocab <= 65536"
    out_dir = Path(out)
    out_dir.mkdir(parents=True, exist_ok=True)
    budget = block_size - 2  # room for <mode> and <eos>
    caps = caps or {}

    skipped_text = {"train": 0, "val": 0}  # score-only control: prose records never reach a stream
    empty_records: dict[str, int] = {}  # per input file: records with an empty body (no tokens), not yielded

    stripped_v3h: dict[str, set] = {"train": set(), "val": set()}  # v3 no-header runs: ids whose %v3h was dropped

    def body_of(rec: dict, split: str) -> tuple[str, str]:
        mode, body = record_mode_and_body(rec)
        if strip_v3h and mode == "abc":  # v3 grid "no headers" (prereg 3.2): the same records without line 2
            body, had = strip_v3h_line(body)
            if had:
                stripped_v3h[split].add(str(rec.get("id")))  # a set: records() runs once per pass
        return mode, body

    def records():  # (split, stream, mode, id, body) for every guarded record
        for rec in iter_records(train, experiment, empty_records):
            split = stable_split(str(rec.get("id")), val_frac) if not val else "train"
            mode, body = body_of(rec, split)
            if scores_only and mode != "abc":
                skipped_text[split] += 1
                continue
            yield split, stream_of(rec, mode), mode, str(rec.get("id")), body, rec.get("notes")
        for rec in iter_records(val, experiment, empty_records):
            mode, body = body_of(rec, "val")
            if scores_only and mode != "abc":
                skipped_text["val"] += 1
                continue
            yield "val", stream_of(rec, mode), mode, str(rec.get("id")), body, rec.get("notes")

    def cap_of(split: str, name: str) -> int | None:
        if name == "abc":
            return None  # scores are scarce: never capped
        return caps.get(name) if split == "train" else val_cap

    # Pass 1 (only when some text stream may be capped): characters available and characters per token, so a stable
    # hash of the record id can keep an unbiased share close to the cap; the cap is also a hard stop in pass 2.
    keep: dict[tuple[str, str], float] = {}
    avail: dict[tuple[str, str], int] = {}
    if caps or val_cap:
        probe: dict[tuple[str, str], list[str]] = {}
        probe_chars: dict[tuple[str, str], int] = {}
        for split, name, mode, rid, body, _ in records():
            if cap_of(split, name) is None:
                continue
            key = (split, name)
            avail[key] = avail.get(key, 0) + len(body)
            # chars/token probe: 1 record in 500 by id hash, spread over the file (which is ordered by source), each cut
            # to 50k chars, at most 60M chars; the first 5 records always enter so small streams get a probe
            ps = probe.setdefault(key, [])
            if probe_chars.get(key, 0) < 60_000_000 and (len(ps) < 5 or stable_split(f"probe:{rid}", 0.002) == "val"):
                ps.append(body[:50_000])
                probe_chars[key] = probe_chars.get(key, 0) + len(ps[-1])
        for key, chars in avail.items():
            sample = probe[key]
            ntok = sum(len(e.ids) for e in tok.tok.encode_batch_fast(sample, add_special_tokens=False)) + 2 * len(sample)
            cpt = sum(len(b) for b in sample) / max(1, ntok)
            # aim slightly under the cap so the hard stop below rarely truncates (which would favour file order)
            keep[key] = min(1.0, 0.98 * cap_of(*key) * cpt / max(1, chars))

    writers: dict[str, StreamWriter] = {}
    streams: dict[str, dict] = {}

    def writer(split: str, name: str, mode: str, k: int | None = None) -> StreamWriter:
        fname = f"{split}_{name}.bin" if k is None else f"{split}_{name}_e{k}.bin"
        if fname not in writers:
            writers[fname] = StreamWriter(out_dir / fname)
            info = streams.setdefault(name, {"mode": mode})
            if info["mode"] != mode:
                raise ValueError(f"stream {name!r} mixes modes")
            info.setdefault(split, {"files": []})["files"].append(fname)
        return writers[fname]

    # Pass 2: scores are collected (small, and augmentation needs them all); text streams in chunks.
    abc: dict[str, list[str]] = {}
    buffers: dict[tuple[str, str], list[str]] = {}
    buffered_chars: dict[tuple[str, str], int] = {}
    dropped: dict[tuple[str, str], int] = {}

    def flush(key: tuple[str, str]) -> None:
        bodies = buffers.pop(key, [])
        buffered_chars.pop(key, None)
        if not bodies:
            return
        docs, _, _ = encode_docs(tok, "text", bodies, budget)
        w = writer(key[0], key[1], "text")
        cap = cap_of(*key)
        if cap:  # hard stop: keep whole documents up to the cap
            room, n = cap - w.tokens, 0
            while n < len(docs) and len(docs[n]) <= room:
                room -= len(docs[n])
                n += 1
            dropped[key] = dropped.get(key, 0) + len(docs) - n
            docs, bodies = docs[:n], bodies[:n]
        if docs:
            w.write(docs, sum(len(b.encode("utf-8")) for b in bodies), len(bodies))

    skipped_text.update(train=0, val=0)  # records() runs once per pass: count pass 2 only
    abc_notes: dict[str, list] = {}
    for split, name, mode, rid, body, notes in records():
        if mode == "abc":
            if name != "abc":
                raise ValueError(f"score record {rid!r} in stream {name!r}")
            abc.setdefault(split, []).append(body)
            abc_notes.setdefault(split, []).append(notes)
            continue
        key = (split, name)
        p = keep.get(key, 1.0)
        cap = cap_of(split, name)
        w = writers.get(f"{split}_{name}.bin")
        if (p < 1.0 and stable_split(f"cap:{rid}", p) != "val") or (cap and w is not None and w.tokens >= cap):
            dropped[key] = dropped.get(key, 0) + 1
            continue
        buffers.setdefault(key, []).append(body)
        buffered_chars[key] = buffered_chars.get(key, 0) + len(body)
        # flush by records or characters: books come first in text_train, and encoding costs ~65 bytes per char
        if len(buffers[key]) >= chunk_records or buffered_chars[key] >= chunk_chars:
            flush(key)
    for key in list(buffers):
        flush(key)

    failed = 0
    shift_counts = {s: 0 for s in SHIFTS}
    start_files: dict[str, dict] = {}
    for split, bodies in sorted(abc.items()):
        variants = range(augment_epochs) if (split == "train" and augment_epochs > 0) else [None]
        for k in variants:
            moved = bodies
            if k is not None:
                shifts = [epoch_shift(seed, i, k) for i in range(len(bodies))]
                moved = []
                for body, s, ok in _transpose_all(bodies, shifts, workers):
                    moved.append(body)  # a failure keeps the original key, counted
                    shift_counts[s] += ok
                    failed += not ok
            w = writer(split, "abc", "abc", k)
            starts: list[int] = []  # v3 M4: token offset of each work's first chunk in this file
            for b in range(0, len(moved), chunk_records):
                part = moved[b : b + chunk_records]
                firsts: list[int] = []
                docs, nbytes, _ = encode_docs(tok, "abc", part, budget, firsts)
                offs = np.cumsum([0] + [len(d) for d in docs])
                starts += [w.tokens + int(offs[i]) for i in firsts]
                w.write(docs, nbytes, len(part))
            notes = abc_notes[split]
            index = np.array([[s, n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else 0]
                              for s, n in zip(starts, notes, strict=True)], dtype=np.int64).reshape(-1, 2)
            start_files[w.path.name] = write_starts(w.path, index)

    for w in writers.values():
        w.close()
    for name, info in streams.items():
        for split, e in info.items():
            if split == "mode":
                continue
            ws = [writers[f] for f in e["files"]]
            e.update({"records": ws[0].records, "tokens": [w.tokens for w in ws], "bytes": [w.bytes for w in ws],
                      "chunks": [w.chunks for w in ws], "shifts": None, "cap": cap_of(split, name),
                      "keep_prob": keep.get((split, name), 1.0), "chars_available": avail.get((split, name)),
                      "records_dropped": dropped.get((split, name), 0)})
            if name == "abc" and split == "train" and augment_epochs > 0:
                e["shifts"] = shift_counts
            if name == "abc":
                e["starts"] = [start_files[f] for f in e["files"]]

    meta = {
        "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "format": 2,
        "experiment": experiment,
        "block_size": block_size,
        "tokenizer": {"path": str(Path(tokenizer).resolve()), "sha256": file_sha256(tokenizer),
                      "vocab_size": tok.vocab_size, "eos_id": tok.eos_id, "meta": tok_meta},
        "inputs": inputs,
        "held_out": held_out_record([*train, *val]),  # what the content-hash guard checked (v3 S7), with sha256s
        "val_frac": None if val else val_frac,
        "scores_only": scores_only,
        "v3h": {"stripped": {k: len(v) for k, v in stripped_v3h.items()}} if strip_v3h else None,
        "skipped_text_records": skipped_text if scores_only else None,
        "empty_records": empty_records,
        "caps": {"train": caps, "val_text": val_cap},
        "augment": {"epochs": augment_epochs, "shifts": list(SHIFTS), "seed": seed, "transpose_failed": failed},
        "dtype": "uint16",
        "streams": streams,
    }
    tmp = out_dir / "meta.json.tmp"
    tmp.write_text(json.dumps(meta, indent=2) + "\n")
    tmp.replace(out_dir / "meta.json")
    return meta


def summary(meta: dict) -> dict:
    return {name: {split: {"files": len(e["files"]), "tokens_per_file": e["tokens"][0], "records": e["records"]}
                   for split, e in info.items() if split != "mode"}
            for name, info in meta["streams"].items()}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", action="append", required=True)
    ap.add_argument("--val", action="append", default=[])
    ap.add_argument("--experiment", choices=["main1909", "calib1890", "c1750"], required=True)
    ap.add_argument("--tokenizer", required=True)
    ap.add_argument("--block-size", type=int, default=2048)
    ap.add_argument("--val-frac", type=float, default=0.02)
    ap.add_argument("--augment-epochs", type=int, default=0, help="transposed variants of the training scores")
    ap.add_argument("--seed", type=int, default=1909)
    ap.add_argument("--cap", default="", help="max training tokens per text stream, e.g. general=2e9 (hash-sampled)")
    ap.add_argument("--val-cap", type=float, default=2e7, help="max tokens per text stream in val (0 = no cap)")
    ap.add_argument("--scores-only", action="store_true", help="score-only control: skip prose records (counted)")
    ap.add_argument("--strip-v3h", action="store_true",
                    help="v3 no-header runs: drop each score's %%v3h line (line 2) before chunking (counted in meta)")
    ap.add_argument("--workers", type=int, default=0, help="transposition processes (0 = min(16, cpus))")
    ap.add_argument("--out", required=True)
    ap.add_argument("--btune-split", help="v3 design B: the stamped btune split dir whose window files --train / --val are")
    ap.add_argument("--btune-stamp", help="v3 design B: the split's stamp, committed on main")
    ap.add_argument("--btune-window", type=int, help="v3 design B: the window index t")
    ap.add_argument("--btune-config", help="v3 design B: the btune config the split was written under")
    ap.add_argument("--build", help="v3 design B: the pinned build the split was derived from")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(argv)
    bt = None
    if any(x is not None for x in (a.btune_split, a.btune_stamp, a.btune_window, a.btune_config, a.build)):
        if any(x is None for x in (a.btune_split, a.btune_stamp, a.btune_window, a.btune_config, a.build)):
            raise SystemExit("a stamped btune window needs --btune-split, --btune-stamp, --btune-window, "
                             "--btune-config and --build")
        from .btune import check_repo
        check_repo(Path(a.repo))
        bt = {"split": a.btune_split, "stamp": a.btune_stamp, "window": a.btune_window, "build": a.build,
              "btune_config": a.btune_config, "repo": a.repo}
    meta = prepare(a.train, a.val, a.experiment, a.tokenizer, a.block_size, a.out, a.val_frac, a.augment_epochs,
                   a.seed, parse_caps(a.cap), int(a.val_cap), workers=a.workers,
                   scores_only=a.scores_only, strip_v3h=a.strip_v3h, btune=bt)
    print(json.dumps({"streams": summary(meta), "augment": meta["augment"]}, indent=2))


if __name__ == "__main__":
    main()
