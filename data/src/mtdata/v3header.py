"""v3 mechanical header (docs/v3/PREREGISTRATION.md section 2.2, frozen at F1 2026-12-03; F1.md item M2).

One ABC comment line, inserted as line 2 (directly after ``X:``):

    %v3h voices=<1|2|3|4|5+> bars=b<1-5> metre=<n/d|none>

* voices: the sounding-voice count from ``mtcoh.coherence.voice_count`` (the eval lane's detector-free module,
  imported, not copied), on the record's canonical ABC read by ``mteval.piece.parse_abc``; binned {1, 2, 3, 4, 5+}.
* bars: the notated bar count, ``len(parse_abc(abc).bars)`` (no repeat expansion), binned b1-b5 at edges equal to the
  25th/50th/75th/90th percentiles (numpy's default "linear" method) of bar count over the stage's training split.
  A count equal to an edge falls in the lower bucket: b1 <= p25 < b2 <= p50 < b3 <= p75 < b4 <= p90 < b5.
  The edges are fitted on the training split only (``fit_bar_edges`` refuses any eval_only path) and recorded in the
  build manifest. They are not redesigned.
* metre: the first ``M:`` field as written, with ``C`` -> ``4/4`` and ``C|`` -> ``2/2``; ``none`` if absent.

The header is a function of the notes and the notated metre alone: never a genre, tag, title, composer, date, key
or source. Its grammar is read from the frozen twin ``docs/v3/prereg.json`` (sha256 checked against FREEZE-F1). The build
also requires the model lane's M1 guard constant ``mtmodel.corpus.V3H_GRAMMAR`` and refuses to run unless the two
are identical, so the writer and the guard cannot drift apart.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
_EVAL_SRC = REPO / "eval" / "src"
if str(_EVAL_SRC) not in sys.path:
    sys.path.insert(0, str(_EVAL_SRC))

from mtcoh.coherence import voice_count  # noqa: E402  (the module the protocol names)
from mteval.piece import parse_abc  # noqa: E402

PREREG_JSON = REPO / "docs" / "v3" / "prereg.json"
PREREG_JSON_SHA256 = "a83cadbfd26b523f59d0cb6fa3a715963f74f726040bf11048141ff233beaac3"  # docs/v3/FREEZE-F1.md
VOICE_BINS = ("1", "2", "3", "4", "5+")
PERCENTILES = (25, 50, 75, 90)
PREFIX = "%v3h "
METRE_ALIASES = {"C": "4/4", "C|": "2/2"}
# Code whose behaviour the header depends on; the build manifest records each file's sha256.
DEPENDENCIES = ("data/src/mtdata/v3header.py", "eval/src/mtcoh/__init__.py", "eval/src/mtcoh/coherence.py",
                "eval/src/mteval/__init__.py", "eval/src/mteval/piece.py", "eval/src/mteval/io.py",
                "eval/src/mteval/halves.py", "model/src/mtmodel/corpus.py")


class HeaderError(ValueError):
    pass


def grammar() -> re.Pattern:
    raw = PREREG_JSON.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PREREG_JSON_SHA256:
        raise HeaderError(f"{PREREG_JSON} is not the frozen F1 twin (sha256 {PREREG_JSON_SHA256[:12]}...)")
    return re.compile(json.loads(raw)["header"]["grammar_fullmatch"])


GRAMMAR = grammar()


def model_grammar() -> str | None:
    """The model lane's M1 guard constant (mtmodel.corpus.V3H_GRAMMAR), or None while M1 is not on this checkout."""
    src = str(REPO / "model" / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    try:
        from mtmodel import corpus
    except ImportError:
        return None
    g = getattr(corpus, "V3H_GRAMMAR", None)
    return g if isinstance(g, str) else getattr(g, "pattern", None)


def is_eval_only(path: str | os.PathLike) -> bool:
    """Name check (symlinks resolved, case-insensitive). fit_bar_edges also refuses by content hash."""
    p = Path(path).resolve()
    parts = [x.lower() for x in p.parts]
    name = p.name.lower()
    return (any(x in ("eval_only", "eval-only") for x in parts)
            or name.startswith(("reference_post", "target_", "buffer")))


def content_hash(abc: str) -> str:
    """The eval lane's body hash (mteval.halves.content_hash): header fields and comment lines removed."""
    from mteval.halves import content_hash as _ch

    return _ch(abc)


def eval_only_hashes(paths) -> tuple[set[str], list[dict]]:
    """Content hashes of every record in the given eval_only files, and a manifest entry per file."""
    hs, files = set(), []
    for p in paths:
        p = Path(p)
        n = 0
        with open(p, encoding="utf-8") as fh:
            for ln in fh:
                if ln.strip():
                    hs.add(content_hash(json.loads(ln)["abc"]))
                    n += 1
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        files.append({"file": str(p.relative_to(REPO)) if p.resolve().is_relative_to(REPO) else p.name,
                      "sha256": h, "records": n})
    return hs, files


def voices_bin(n: int) -> str:
    if n < 1:
        raise HeaderError(f"no sounding voice (voice_count {n}): no header can be written")
    return str(n) if n <= 4 else "5+"


def bars_bin(n: int, edges: list[float]) -> str:
    if len(edges) != 4 or list(edges) != sorted(edges):
        raise HeaderError(f"bar edges must be 4 ascending values, got {edges}")
    return "b" + str(1 + sum(1 for e in edges if n > e))


def metre(abc: str) -> str:
    for ln in abc.split("\n"):
        ln = ln.strip()
        if ln.startswith("M:"):
            v = ln[2:].strip()
            v = METRE_ALIASES.get(v, v)
            if not re.fullmatch(r"\d{1,2}/\d{1,2}|none", v):
                raise HeaderError(f"metre {ln!r} is outside the header grammar")
            return v
    return "none"


def measure(abc: str) -> tuple[int, int]:
    """(sounding voices, notated bars) of one record's canonical ABC."""
    if PREFIX.strip() in abc:
        raise HeaderError("record already carries a %v3h line")
    p = parse_abc(abc)
    return voice_count(p), len(p.bars)


def header_line(abc: str, edges: list[float]) -> str:
    v, b = measure(abc)
    line = f"{PREFIX}voices={voices_bin(v)} bars={bars_bin(b, edges)} metre={metre(abc)}"
    if not GRAMMAR.fullmatch(line):
        raise HeaderError(f"header {line!r} fails the frozen grammar")
    return line


def add_header(abc: str, edges: list[float]) -> str:
    """The record's ABC with the header as line 2. Everything else is byte-identical."""
    first, sep, rest = abc.partition("\n")
    if not first.startswith("X:") or not sep:
        raise HeaderError(f"line 1 must be X: followed by more lines, got {first[:20]!r}")
    return f"{first}\n{header_line(abc, edges)}\n{rest}"


def fit_bar_edges(train_path: str | os.PathLike, deny_hashes: set[str] | None = None) -> tuple[list[float], dict]:
    """p25/p50/p75/p90 of notated bar count over one training split file. Refuses eval_only paths by name, and any
    file holding a record whose content hash is in deny_hashes (the eval_only sets), so a renamed copy is refused."""
    import numpy as np

    if is_eval_only(train_path):
        raise HeaderError(f"refusing to fit bar edges on an eval_only path: {train_path}")
    counts = []
    with open(train_path, encoding="utf-8") as fh:
        for ln in fh:
            if ln.strip():
                abc = json.loads(ln)["abc"]
                if deny_hashes and content_hash(abc) in deny_hashes:
                    raise HeaderError(f"refusing to fit bar edges: {train_path} holds an eval_only record")
                counts.append(measure(abc)[1])
    edges = [float(x) for x in np.percentile(np.array(counts, dtype=float), PERCENTILES)]
    info = {"percentiles": list(PERCENTILES), "method": "numpy.percentile, method='linear' (default)",
            "records": len(counts), "min": min(counts), "max": max(counts),
            "rule": "b1 <= p25 < b2 <= p50 < b3 <= p75 < b4 <= p90 < b5"}
    return edges, info
