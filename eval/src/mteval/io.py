"""Readers for corpus builds, generation runs and the music21 bundled corpus (all read-only)."""

from __future__ import annotations

import json
import os
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass
class Item:
    id: str
    abc: str | None  # canonical ABC text, or None when `path` must be parsed with music21
    meta: dict
    path: str | None = None


def iter_jsonl(path: str, experiment: str | None = None, limit: int | None = None) -> Iterator[Item]:
    """Corpus records (docs/ARCHITECTURE.md format). `experiment` filters on the record's `experiments` list."""
    n = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if experiment and experiment not in r.get("experiments", []):
                continue
            abc = r.pop("abc", None)
            yield Item(str(r.get("id")), abc, r)
            n += 1
            if limit and n >= limit:
                return


# v3 confirm-half isolation (docs/v3/PREREGISTRATION.md 6.2 step 4; leakage audit of 7d528f0): a run under a directory
# holding this marker file is a confirm-half pool. iter_run refuses it unless its confirm directory has been opened by
# mtgate.isolation.begin_confirm_run, the only code that adds to _CONFIRM_OPEN (a test scans the sources). Hashing a
# pool for its frozen manifest (mteval.freezing.hash_manifest sets `_for_manifest`) is allowed: it yields digests
# only, and a test checks that no other caller passes it.
CONFIRM_MARK = ".confirm-half"
_CONFIRM_OPEN: set[str] = set()


class ConfirmPoolRefused(SystemExit):
    pass


def confirm_root_of(path: str) -> str | None:
    """The confirm directory holding `path`, resolved through symlinks (realpath), else None."""
    p = os.path.realpath(path)
    while True:
        if os.path.isfile(os.path.join(p, CONFIRM_MARK)):
            return p
        up = os.path.dirname(p)
        if up == p:
            return None
        p = up


def iter_run(run_dir: str, _for_manifest: bool = False) -> Iterator[Item]:
    """Generation run: runs/<run>/samples/index.jsonl + <sample_id>.abc (ARCHITECTURE.md "Generations")."""
    root = confirm_root_of(run_dir)
    if root is not None and not _for_manifest and os.path.realpath(root) not in _CONFIRM_OPEN:
        raise ConfirmPoolRefused(f"{run_dir} is a confirm-half pool; only the v3 confirm run reads it "
                                 "(PREREGISTRATION.md 6.2 step 4)")
    sdir = os.path.join(run_dir, "samples") if os.path.isdir(os.path.join(run_dir, "samples")) else run_dir
    idx = os.path.join(sdir, "index.jsonl")
    if os.path.exists(idx):
        with open(idx, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                r = json.loads(line)
                p = os.path.join(sdir, f"{r['sample_id']}.abc")
                text = open(p, encoding="utf-8", errors="replace").read() if os.path.exists(p) else ""
                yield Item(str(r["sample_id"]), text, r, p)
        return
    for f in sorted(os.listdir(sdir)):
        if f.endswith(".abc"):
            p = os.path.join(sdir, f)
            yield Item(f[:-4], open(p, encoding="utf-8", errors="replace").read(), {"sample_id": f[:-4]}, p)


def iter_any(src: str, experiment: str | None = None, limit: int | None = None) -> Iterator[Item]:
    if src.endswith(".jsonl"):
        yield from iter_jsonl(src, experiment, limit)
    elif os.path.isdir(src):
        yield from iter_run(src)
    elif src.endswith(".abc"):
        yield Item(os.path.basename(src)[:-4], open(src, encoding="utf-8").read(), {}, src)
    else:
        yield Item(os.path.basename(src), None, {}, src)


# Dated pieces in music21's bundled corpus used to validate detectors before the real corpus exists.
# year = composition/first publication when well established, else the composer's death year as an upper bound
# (same convention as the data lane). "bucket": pre1910 / buffer (1910-1911) / post1911.
MUSIC21_DATED: list[dict] = [
    {"path": "joplin/maple_leaf_rag.mxl", "year": 1899, "year_source": "copyright 1899", "bucket": "pre1910",
     "tags": ["ragtime"]},
    {"path": "johnson_j_r/lift_every_voice.mxl", "year": 1900, "year_source": "composed 1900", "bucket": "pre1910",
     "tags": ["song"]},
    {"path": "liliuokalani/aloha_oe.mxl", "year": 1878, "year_source": "composed 1877-78", "bucket": "pre1910",
     "tags": ["song"]},
    {"path": "leadSheet/fosterBrownHair.mxl", "year": 1854, "year_source": "published 1854", "bucket": "pre1910",
     "tags": ["song"]},
    {"path": "verdi/laDonnaEMobile.mxl", "year": 1851, "year_source": "Rigoletto 1851", "bucket": "pre1910",
     "tags": ["opera"]},
    {"path": "schubert/Lindenbaum.xml", "year": 1827, "year_source": "Winterreise 1827", "bucket": "pre1910",
     "tags": ["lied"]},
    {"path": "leadSheet/berlinAlexandersRagtime.mxl", "year": 1911, "year_source": "published 1911",
     "bucket": "buffer", "tags": ["ragtime_song"]},
    {"path": "schoenberg/opus19", "year": 1911, "year_source": "composed 1911", "bucket": "buffer",
     "tags": ["atonal"]},
    {"path": "webern/webern_dormi_jesu_op_16_no_2.mxl", "year": 1924, "year_source": "Op. 16, 1923-24",
     "bucket": "post1911", "tags": ["atonal"]},
]
# Whole collections, dated by publication (upper bound for every tune in them)
MUSIC21_COLLECTIONS: list[dict] = [
    {"glob": "ryansMammoth/*.abc", "year": 1883, "year_source": "Ryan's Mammoth Collection, 1883",
     "bucket": "pre1910", "tags": ["fiddle_tune"]},
    {"glob": "oneills1850/*.abc", "year": 1903, "year_source": "O'Neill's Music of Ireland, 1903",
     "bucket": "pre1910", "tags": ["fiddle_tune"]},
    {"glob": "bach/bwv*.mxl", "year": 1750, "year_source": "composer death (upper bound)", "bucket": "pre1910",
     "tags": ["chorale"]},
]


def music21_corpus_dir() -> str:
    import music21

    return os.path.join(os.path.dirname(music21.__file__), "corpus")


def iter_music21_dated(limit_per_collection: int | None = None) -> Iterator[Item]:
    """Dated music21 corpus items. Multi-tune ABC files are split into one item per tune."""
    import glob

    root = music21_corpus_dir()
    for d in MUSIC21_DATED:
        p = os.path.join(root, d["path"])
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.endswith((".mxl", ".xml", ".musicxml", ".krn")):
                    yield Item(f"music21:{d['path']}/{f}", None, dict(d, source="music21"), os.path.join(p, f))
        else:
            yield Item(f"music21:{d['path']}", None, dict(d, source="music21"), p)
    for c in MUSIC21_COLLECTIONS:
        files = sorted(glob.glob(os.path.join(root, c["glob"])))
        n = 0
        for f in files:
            rel = os.path.relpath(f, root)
            meta = {k: v for k, v in c.items() if k != "glob"}
            meta["source"] = "music21"
            if f.endswith(".abc"):
                for num, tune in split_abc_tunes(open(f, encoding="utf-8", errors="replace").read()):
                    yield Item(f"music21:{rel}#{num}", tune, dict(meta, path=rel), f)
                    n += 1
                    if limit_per_collection and n >= limit_per_collection:
                        break
            else:
                yield Item(f"music21:{rel}", None, dict(meta, path=rel), f)
                n += 1
            if limit_per_collection and n >= limit_per_collection:
                break


def split_abc_tunes(text: str) -> list[tuple[str, str]]:
    tunes: list[tuple[str, str]] = []
    cur: list[str] = []
    num = ""
    for line in text.splitlines():
        if line.startswith("X:"):
            if cur:
                tunes.append((num, "\n".join(cur)))
            cur = [line]
            num = line[2:].strip()
        elif cur:
            cur.append(line)
    if cur:
        tunes.append((num, "\n".join(cur)))
    return tunes


DEFAULT_WORKERS = 4  # CLAUDE.md "Heavy jobs" (2026-11-21): eval's budget is 4 cores / 32G per heavy job


def default_workers(workers: int | None = None) -> int:
    """Worker processes for a pool: the explicit value, else $MT_WORKERS, else 4 (never more than the CPUs)."""
    import os

    n = workers or int(os.environ.get("MT_WORKERS") or DEFAULT_WORKERS)
    return max(1, min(n, os.cpu_count() or 1))
