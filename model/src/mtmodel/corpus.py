"""Read corpus records (docs/ARCHITECTURE.md formats) with leakage guards, and split long ABC at bar lines.

Guards (defense in depth; the data lane owns filtering):
- refuse anything under an `eval_only/` directory or named like "reference_post*" (evaluation-only references,
  1912-1935), and refuse `test` splits as tokenizer/training input (they are the held-out comparator);
- an experiment is always required, and every record (score or text) must list it in `experiments`;
- every record needs an integer `year` and/or `first_pub_year` (first_pub_year never before year), the earliest on or
  before the experiment's cutoff ("composed or first published"), else hard error, never a silent skip;
- score text must be canonical ABC (docs/ARCHITECTURE.md): header fields X M L Q K V only, and a body of voices,
  inline M/K/L/Q fields, bars, notes, rests, durations, ties, tuplets and chords. No quoted strings (chord symbols,
  annotations), decorations, comments, lyrics or titles: words never reach the model through scores;
- text must pass the modern-token canary (modern_canary.py: email, URLs, file extensions, digitization and library-slip
  wording, PG-19 <DW##> placeholders, copyright/stamp years 1910-2029, ...); a file fails with its first 20 hits.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Iterator
from pathlib import Path

CUTOFFS = {"main1909": 1909, "calib1890": 1890}
FORBIDDEN_NAME_PARTS = ("reference_post",)
EVAL_ONLY_DIR = "eval_only"
ABC_HEADER_FIELDS = ("X:", "M:", "L:", "Q:", "K:", "V:")


class LeakageError(ValueError):
    """A record or file that must never reach the tokenizer or trainer."""


_KEY_VALUE = r"(?:none|[A-G][#b]?(?:m|maj|min|ion|dor|phr|lyd|mix|aeo|loc)?)(?: clef=[a-z0-9+-]+)?"
_FIELD_VALUE = {
    "X": r"\d+", "M": r"(?:\d+/\d+|C\|?|none)", "L": r"1/\d+", "Q": r"(?:\d+/\d+=)?\d+", "K": _KEY_VALUE,
    "V": r"\w+(?: clef=[a-z0-9+-]+)?",
}
_HEADER_LINE = re.compile("|".join(f"{k}:{v}" for k, v in _FIELD_VALUE.items()))
_BODY_TOKEN = re.compile(
    r"\[V:\w+\]"
    r"|\[(?:" + "|".join(f"{k}:{_FIELD_VALUE[k]}" for k in "MKLQ") + r")\]"
    r"|\|\]|\|\||:\|\d?|\|:|::|\[\d|\|\d?"
    r"|\(\d(?::\d*(?::\d*)?)?"
    r"|(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*"
    r"|[zxZ]|[\d/<>\-\[\] ]"
)


def check_canonical_abc(abc: str, where: str) -> None:
    """Raise LeakageError unless `abc` stays inside the canonical subset (see module docstring)."""
    for lineno, line in enumerate(abc.split("\n"), 1):
        if not line or _HEADER_LINE.fullmatch(line):
            continue
        if re.match(r"^[A-Za-z]:", line):
            raise LeakageError(f"{where}: ABC line {lineno} is a field outside X/M/L/Q/K/V: {line[:40]!r}")
        pos = 0
        while pos < len(line):
            m = _BODY_TOKEN.match(line, pos)
            if not m:
                raise LeakageError(f"{where}: non-canonical ABC at line {lineno}: {line[pos:pos + 30]!r}")
            pos = m.end()


def _norm(name: str) -> str:
    return name.lower().replace("-", "_").replace(" ", "_")


def check_path(path: str | Path) -> Path:
    """Refuse evaluation-only files: anything under an `eval_only/` directory (docs/ARCHITECTURE.md, main 87c6a85) or
    named like `reference_post*`; case-insensitive, checked on the given path and on its resolved target."""
    p = Path(path)
    for q in {p.absolute(), p.resolve()}:
        if any(_norm(part) == EVAL_ONLY_DIR for part in q.parts[:-1]):
            raise LeakageError(f"refusing to read {p}: it lives under an {EVAL_ONLY_DIR}/ directory")
        for part in FORBIDDEN_NAME_PARTS:
            if part in _norm(q.name):
                raise LeakageError(f"refusing to read evaluation-only file {p} (name contains {part!r})")
    return p


def check_training_path(path: str | Path) -> Path:
    """check_path, plus: a `test` split (held-out comparator for evaluation) never feeds tokenizer or training."""
    p = check_path(path)
    for q in {p, p.resolve()}:
        stem = _norm(q.name)
        if stem.startswith("test") or stem.startswith("text_test"):
            raise LeakageError(f"refusing to train on {p}: test splits are evaluation-only comparators")
    return p


def file_sha256(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_manifest(path: str | Path, max_up: int = 3) -> tuple[Path, str] | None:
    """(manifest.json, key) for the nearest data-build manifest above `path` that lists it, else None."""
    p = Path(path).resolve()
    d = p.parent
    for _ in range(max_up):
        m = d / "manifest.json"
        if m.is_file():
            key = p.relative_to(d).as_posix()
            if key in json.loads(m.read_text()).get("files", {}):
                return m, key
        d = d.parent
    return None


UNSEEN_MARK = "%unseen v2-prereg-0.6"  # v2 prereg 0.6: first line of every sample file of an unseen pool
# Copied as a literal by the studio (pools.UNSEEN_MARK, studio f70f6fb) and the expc vendored sampler: never change
# it without telling the studio lane and the director first.


def unseen_mark_line(run_id: str) -> str:
    """The in-file mark mt-sample --unseen writes as the first line of each sample file, so the mark travels with any
    copy of the file (the studio refuses any file containing UNSEEN_MARK; director 2026-11-25). An ABC comment: the
    eval parser skips it."""
    if not run_id or any(c in run_id for c in "\r\n"):
        raise ValueError(f"bad run id {run_id!r}")
    return f"{UNSEEN_MARK} {run_id}\n"


def strip_unseen_mark(text: str) -> str:
    """The sample without its unseen mark line (for the NLL scorer and arm E's training data); unchanged otherwise."""
    if text.startswith(UNSEEN_MARK + " "):
        nl = text.find("\n")
        return "" if nl < 0 else text[nl + 1 :]
    return text


def repo_relative(path: str | Path) -> str:
    """`path` relative to the root of the git checkout that holds it (the nearest parent with a .git entry), e.g.
    data/build/v2/train.jsonl or runs/data/v2-main1909/tok/tokenizer.json, so committed metadata names no machine,
    user or worktree (director 2026-11-25). A path outside any checkout is returned unchanged."""
    p = Path(path).resolve()
    for d in p.parents:
        if (d / ".git").exists():
            return p.relative_to(d).as_posix()
    return str(path)


def input_record(path: str | Path, require_manifest: bool = False) -> dict:
    """{path, sha256, bytes, manifest...} for one corpus input. When a data-build manifest lists the file, its sha256
    and size must match the manifest (else LeakageError: the file is not the verified build)."""
    sha, size = file_sha256(path), Path(path).stat().st_size
    rec = {"path": str(path), "sha256": sha, "bytes": size}
    found = find_manifest(path)
    if found is None:
        if require_manifest:
            raise LeakageError(f"{path} is not listed in any data-build manifest.json")
        return rec
    m, key = found
    man = json.loads(m.read_text())
    entry = man["files"][key]
    if entry.get("sha256") != sha or entry.get("bytes", size) != size:
        raise LeakageError(f"{path}: sha256/size differ from {m} ({key}): the file changed after the build was verified")
    rec.update({"manifest": str(m), "manifest_sha256": file_sha256(m), "manifest_version": man.get("version"),
                "manifest_git_head": man.get("git_head"), "manifest_key": key})
    return rec


def record_mode_and_body(rec: dict) -> tuple[str, str]:
    if rec.get("abc"):
        return "abc", rec["abc"]
    if rec.get("text"):
        return "text", rec["text"]
    raise ValueError(f"record {rec.get('id')!r} has neither 'abc' nor 'text'")


def _year(rec: dict, key: str, where: str) -> int | None:
    y = rec.get(key)
    if y is None:
        return None
    if isinstance(y, bool) or not isinstance(y, int) or not 1000 <= y <= 2100:
        raise LeakageError(f"{where}: record {rec.get('id', '?')!r} has invalid {key}={y!r} (need an int year)")
    return y


def check_record(rec: dict, experiment: str, where: str) -> None:
    if experiment not in CUTOFFS:
        raise ValueError(f"unknown experiment {experiment!r}; expected one of {sorted(CUTOFFS)}")
    cutoff = CUTOFFS[experiment]
    rid = rec.get("id", "?")
    if "abc" in rec:
        check_canonical_abc(rec["abc"], f"{where}: record {rid!r}")
    # Every record opts in explicitly (docs/ARCHITECTURE.md, text records too since main 8d148c3).
    if experiment not in (rec.get("experiments") or []):
        raise LeakageError(f"{where}: record {rid!r} is not marked for experiment {experiment!r}")
    year, pub = _year(rec, "year", where), _year(rec, "first_pub_year", where)
    if year is None and pub is None:
        raise LeakageError(f"{where}: record {rid!r} has no year; undated items are excluded, not guessed")
    if year is not None and pub is not None and pub < year:
        raise LeakageError(f"{where}: record {rid!r} first_pub_year {pub} precedes year {year}; inconsistent dates")
    earliest = min(y for y in (year, pub) if y is not None)
    if earliest > cutoff:
        raise LeakageError(f"{where}: record {rid!r} dated {earliest} is after the {experiment} cutoff {cutoff}")


def is_empty_record(rec: dict) -> bool:
    """A record whose only body is an empty string (`"text": ""` or `"abc": ""`): it has no content to train on.
    A record with neither key is still an error (record_mode_and_body)."""
    return ("text" in rec or "abc" in rec) and not rec.get("abc") and not rec.get("text")


# Experiments whose data-build inputs must come from their own subset directory, never from the shared files filtered
# by `experiments` (director 2026-11-21: v1.4.1 removed 92 records from calib1890/ only, and the shared main1909 files
# still list "calib1890" on them).
OWN_SUBSET = ("calib1890",)


def check_experiment_source(path: str | Path, experiment: str) -> None:
    """For experiments in OWN_SUBSET, an input from a data build (a path under data/build/) must sit in
    data/build/<version>/<experiment>/; otherwise LeakageError. Checked on the given and the resolved path."""
    if experiment not in OWN_SUBSET:
        return
    p = Path(path)
    for q in {p.absolute(), p.resolve()}:
        parts = q.parts
        for k in range(len(parts) - 1):
            if parts[k] == "data" and parts[k + 1] == "build":
                rest = parts[k + 2:]  # (<version>, [<experiment>,] file)
                if len(rest) != 3 or rest[1] != experiment:
                    raise LeakageError(f"refusing {p} for {experiment}: its data-build inputs must come from "
                                       f"data/build/<version>/{experiment}/, never from the shared files")
                break


def iter_records(paths: list[str | Path], experiment: str, empty: dict[str, int] | None = None) -> Iterator[dict]:
    """Yield records from jsonl files after the guards. Raises on the first violation (a data bug, not a skip).

    Records with an empty body (is_empty_record) pass the guards but are not yielded: they hold no tokens. Their
    count per file is stored in `empty` (set, not added, so repeated passes over a file give the same number)."""
    import hashlib

    from .modern_canary import MAX_REPORT, file_sha256, format_hits, is_marked_clean, mark_clean, record_hits

    for path in paths:
        p = check_training_path(path)
        check_experiment_source(p, experiment)
        cutoff = CUTOFFS.get(experiment)  # unknown experiments are refused by check_record
        # files whose exact content (sha256) scanned clean before (mt-canary or an earlier pass) are not scanned again;
        # the bytes read here are hashed too, so a file that changes while it is read is never skipped or marked
        sha_before = file_sha256(p)
        scan = not is_marked_clean(p, cutoff, sha_before)
        read_sha = hashlib.sha256()
        hits: list = []
        n_empty = 0
        with open(p, "rb") as f:
            for lineno, raw in enumerate(f, 1):
                read_sha.update(raw)
                line = raw.decode("utf-8")
                if not line.strip():
                    continue
                rec = json.loads(line)
                check_record(rec, experiment, f"{p}:{lineno}")
                if is_empty_record(rec):
                    n_empty += 1
                    continue
                if scan:
                    h = record_hits(rec, MAX_REPORT - len(hits), cutoff)
                    if h:
                        hits += h
                        if len(hits) >= MAX_REPORT:
                            raise LeakageError(format_hits(p, hits, True))
                        continue  # never yield a record with modern text; fail at the end of the file
                yield rec
        if empty is not None:
            empty[str(p)] = n_empty
        if hits:
            raise LeakageError(format_hits(p, hits, False))
        if read_sha.hexdigest() != sha_before:
            raise LeakageError(f"{p} changed while it was read (sha256 {sha_before} before, {read_sha.hexdigest()} read); "
                               "refusing it: data files must not change during a build")
        if scan:
            mark_clean(p, cutoff, sha256=read_sha.hexdigest(), via="iter_records")


def split_abc_header(abc: str) -> tuple[list[str], list[str]]:
    """Header = leading lines that start with an allowed header field; body = the rest (one bar per line)."""
    lines = abc.rstrip("\n").split("\n")
    i = 0
    while i < len(lines) and lines[i].startswith(ABC_HEADER_FIELDS):
        i += 1
    return lines[:i], lines[i:]


def chunk_abc(abc: str, n_tokens: Callable[[str], int], max_tokens: int) -> list[str]:
    """Split a long ABC piece at bar lines so each chunk fits `max_tokens`, repeating the header in every chunk.

    A single bar longer than the budget is kept whole (the trainer's random windows still cover it).
    """
    if n_tokens(abc) <= max_tokens:
        return [abc]
    header, bars = split_abc_header(abc)
    head = "\n".join(header) + "\n" if header else ""
    budget = max_tokens - n_tokens(head)
    chunks, cur, cur_len = [], [], 0
    for bar in bars:
        bl = n_tokens(bar + "\n")
        if cur and cur_len + bl > budget:
            chunks.append(head + "\n".join(cur) + "\n")
            cur, cur_len = [], 0
        cur.append(bar)
        cur_len += bl
    if cur:
        chunks.append(head + "\n".join(cur) + "\n")
    return chunks


def stable_split(rec_id: str, val_frac: float) -> str:
    h = int.from_bytes(hashlib.sha256(rec_id.encode()).digest()[:8], "big") / 2**64
    return "val" if h < val_frac else "train"
