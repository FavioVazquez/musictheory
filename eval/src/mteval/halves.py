"""Design/confirm halves for the v3 instrument gate (docs/v3/PREREGISTRATION.md section 2.5). Frozen at F1.

Every real-piece set with >= 40 pieces is split into a design half (0) and a confirm half (1), so that the gate can
design on one half and decide on the other. The split must not move a piece when another piece is added, and two
copies of one work must never sit in different halves. So:

1. **Work groups.** Pieces are joined (union-find) when they
   - have the same content hash (`content_hash`: the ABC body without header or comment lines), or
   - share a copied span of >= 4 bars (`mteval.copying.longest_copy`, the v2 section 7 copy rule), or
   - have the same composer key (`composer_key`), so that a composer's works stay together.
2. **Group key.** The smallest composer key in the group. If the group has no named composer, the key is
   "anon:" + the smallest content hash in the group.
3. **Half.** half = int(sha256(SALT + key).hexdigest(), 16) % 2, with SALT = "20261203|v3|halves|".

A piece added later can join two existing groups and so move one of them. The jazz-family reference list is
therefore locked by hash before the first stage 3 design-half run (2.5): no half is used while its set can still
grow. The other gated sets are fixed builds.

Pure function of the inputs: no randomness, no clock, no file access. It reads no feature or criterion.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from .copying import K_DEFAULT, CopyIndex, longest_copy
from .piece import Piece, parse_abc

SALT = "20261203|v3|halves|"
SPAN_BARS = 4.0
_HEADER_OR_COMMENT = re.compile(r"^(?:[A-Za-z]:|%)")
ANONYMOUS = frozenset({"", "anonymous", "anon", "unknown", "traditional", "trad"})
_PUNCT = str.maketrans({",": " ", ".": " ", "'": " "})


def composer_key(name: str | None) -> str | None:
    """NFKD-normalise, drop every non-ASCII character left (combining marks and letters without a decomposition,
    e.g. "ł"), lowercase, turn , . ' into spaces, collapse whitespace.

    "Morton, Jelly Roll" -> "morton jelly roll". A missing or empty name, or one of ANONYMOUS, gives None, so the
    piece is keyed by its work group's content hash instead of sharing one "anonymous" key."""
    if name is None:
        return None
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    s = " ".join(s.lower().translate(_PUNCT).split())
    if s in ANONYMOUS:
        return None
    return s


def content_hash(abc: str) -> str:
    """SHA-256 of the ABC body: header-field lines (X:, M:, K:, ...) and comment lines (%...) removed, trailing
    whitespace stripped, blank lines dropped. Two records that differ only in headers or comments hash alike."""
    body = [ln.rstrip() for ln in abc.replace("\r", "").split("\n")]
    body = [ln for ln in body if ln and not _HEADER_OR_COMMENT.match(ln)]
    return hashlib.sha256("\n".join(body).encode("utf-8")).hexdigest()


def half_of(key: str) -> int:
    """0 = design, 1 = confirm."""
    return int(hashlib.sha256((SALT + key).encode("utf-8")).hexdigest(), 16) % 2


@dataclass(frozen=True)
class Item:
    id: str
    abc: str
    composer: str | None = None
    source: str | None = None


@dataclass(frozen=True)
class Assignment:
    id: str
    half: int
    group_key: str
    group_size: int


class _UF:
    def __init__(self, n: int) -> None:
        self.p = list(range(n))

    def find(self, i: int) -> int:
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def work_links(items: Sequence[Item], pieces: Sequence[Piece] | None = None, k: int = K_DEFAULT,
               span_bars: float = SPAN_BARS) -> list[tuple[int, int, str]]:
    """Pairs (i, j, reason) to join: equal content hash, a >= span_bars copied span, or the same composer key.
    Every piece sharing any k-gram is checked (no top-m cut), so the links do not depend on input order."""
    links: list[tuple[int, int, str]] = []
    first: dict[str, int] = {}
    for i, it in enumerate(items):
        h = content_hash(it.abc)
        if h in first:
            links.append((first[h], i, "content_hash"))
        else:
            first[h] = i
    seen: dict[str, int] = {}
    for i, it in enumerate(items):
        ck = composer_key(it.composer)
        if ck is None:
            continue
        if ck in seen:
            links.append((seen[ck], i, "composer"))
        else:
            seen[ck] = i
    ps = list(pieces) if pieces is not None else [parse_abc(it.abc) for it in items]
    index = CopyIndex.build(((str(i), p) for i, p in enumerate(ps)), k=k)
    for i, p in enumerate(ps):
        cands = [int(c) for c, _ in longest_copy(p, index, top_m=len(ps)).candidates if int(c) != i]
        for j in cands:
            one = CopyIndex.build([(str(j), ps[j])], k=k)
            if longest_copy(p, one).longest_bars >= span_bars:
                links.append((min(i, j), max(i, j), "span"))
    return links


def assign_halves(items: Iterable[Item], pieces: Sequence[Piece] | None = None, k: int = K_DEFAULT,
                  span_bars: float = SPAN_BARS) -> list[Assignment]:
    """One Assignment per item, in input order (section 2.5 rule). Output does not depend on input order."""
    its = list(items)
    ids = [it.id for it in its]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate item ids")
    uf = _UF(len(its))
    for a, b, _ in work_links(its, pieces, k=k, span_bars=span_bars):
        uf.union(a, b)
    members: dict[int, list[int]] = {}
    for i in range(len(its)):
        members.setdefault(uf.find(i), []).append(i)
    out: dict[int, Assignment] = {}
    for idx in members.values():
        names = sorted({c for c in (composer_key(its[i].composer) for i in idx) if c is not None})
        key = names[0] if names else "anon:" + min(content_hash(its[i].abc) for i in idx)
        h = half_of(key)
        for i in idx:
            out[i] = Assignment(its[i].id, h, key, len(idx))
    return [out[i] for i in range(len(its))]


def half_sizes(items: Sequence[Item], assignments: Sequence[Assignment]) -> dict[str, dict[int, int]]:
    """Pieces per half, overall ("*") and per source, for the report (section 2.5)."""
    src = {it.id: (it.source or "") for it in items}
    sizes: dict[str, Counter] = {"*": Counter()}
    for a in assignments:
        sizes["*"][a.half] += 1
        sizes.setdefault(src[a.id], Counter())[a.half] += 1
    return {s: {0: c.get(0, 0), 1: c.get(1, 0)} for s, c in sizes.items()}
