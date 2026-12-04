"""Read corpus records (docs/ARCHITECTURE.md formats) with leakage guards, and split long ABC at bar lines.

Guards (defense in depth; the data lane owns filtering):
- refuse anything under an `eval_only/` directory or named like "reference_post*" (evaluation-only references,
  1912-1935), and refuse `test` splits as tokenizer/training input (they are the held-out comparator);
- an experiment is always required, and every record (score or text) must list it in `experiments`;
- every record needs an integer `year` and/or `first_pub_year` (first_pub_year never before year), and every known
  date on or before the experiment's cutoff: composed by then AND, if published, first published by then (INTENT's
  availability rule; the latest known date decides), else hard error, never a silent skip;
- score text must be canonical ABC (docs/ARCHITECTURE.md): header fields X M L Q K V only, and a body of voices,
  inline M/K/L/Q fields, bars, notes, rests, durations, ties, tuplets and chords. No quoted strings (chord symbols,
  annotations), decorations, comments, lyrics or titles: words never reach the model through scores. The one
  exception is v3's mechanical header (docs/v3/PREREGISTRATION.md 2.2): a line matching V3H_GRAMMAR in full, as
  line 2 directly after the X: line, exactly once; every other `%` line is refused;
- a score record whose content hash (content_hash: the body without header or comment lines) is in its data build's
  held-out set (held_out_files: its own eval_only/ and test splits, plus every reference_post* file and every
  reference-only build's eval_only/ under the same data/build/) is refused, so a renamed or copied evaluation-only,
  reference or test piece never trains (v3 2.5, S7);
- experiments in OWN_SUBSET read data-build inputs from their own subset directory only; experiments in
  STRICT_SOURCE (c1750) read nothing from outside data/build/;
- text must pass the modern-token canary (modern_canary.py: email, URLs, file extensions, digitization and library-slip
  wording, PG-19 <DW##> placeholders, copyright/stamp years 1910-2029, ...); a file fails with its first 20 hits.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable, Iterator
from pathlib import Path

CUTOFFS = {"main1909": 1909, "calib1890": 1890, "c1750": 1750}  # c1750: ported from experiment_c/vendor (v3 M14)
FORBIDDEN_NAME_PARTS = ("reference_post",)
EVAL_ONLY_DIR = "eval_only"
ABC_HEADER_FIELDS = ("X:", "M:", "L:", "Q:", "K:", "V:")  # never "%": the v3 header line is admitted by grammar only
# v3 mechanical header (docs/v3/PREREGISTRATION.md 2.2, S1): exactly this grammar, in full, as line 2 of a score, once.
# The data lane's header writer checks its lines against this constant (it must equal the frozen twin's grammar); the
# guard re-checks every record, so any drift fails closed. Compiled re.ASCII: \d is 0-9 only, never other Unicode digits.
V3H_GRAMMAR = r"%v3h voices=(1|2|3|4|5\+) bars=b[1-5] metre=(\d{1,2}/\d{1,2}|none)"
V3H_LINE = re.compile(V3H_GRAMMAR, re.ASCII)
_X_LINE = re.compile(r"X:\d+", re.ASCII)


class LeakageError(ValueError):
    """A record or file that must never reach the tokenizer or trainer."""


_KEY_VALUE = r"(?:none|[A-G][#b]?(?:m|maj|min|ion|dor|phr|lyd|mix|aeo|loc)?)(?: clef=[a-z0-9+-]+)?"
_FIELD_VALUE = {
    "X": r"\d+", "M": r"(?:\d+/\d+|C\|?|none)", "L": r"1/\d+", "Q": r"(?:\d+/\d+=)?\d+", "K": _KEY_VALUE,
    "V": r"\d+(?: clef=[a-z0-9+-]+)?",  # voice ids are numbers: a name could carry words (audit note 6, 2026-12-03)
}
# re.ASCII (leakage audit of the v3 guards, 2026-12-03): \d and \w match ASCII only, so no other script's digits or
# letters pass as canonical ABC.
_HEADER_LINE = re.compile("|".join(f"{k}:{v}" for k, v in _FIELD_VALUE.items()), re.ASCII)
_BODY_TOKEN = re.compile(
    r"\[V:\d+\]"
    r"|\[(?:" + "|".join(f"{k}:{_FIELD_VALUE[k]}" for k in "MKLQ") + r")\]"
    r"|\|\]|\|\||:\|\d?|\|:|::|\[\d|\|\d?"
    r"|\(\d(?::\d*(?::\d*)?)?"
    r"|(?:\^\^|\^|__|_|=)?[A-Ga-g][,']*"
    r"|[zxZ]|[\d/<>\-\[\] ]",
    re.ASCII,
)


def v3h_line(voices: str, bars: str, metre: str) -> str:
    """The v3 header line for these values (voices 1-4 or 5+, bars b1-b5, metre like 3/4 or none); ValueError if the
    result does not match V3H_GRAMMAR in full."""
    line = f"%v3h voices={voices} bars={bars} metre={metre}"
    if not V3H_LINE.fullmatch(line):
        raise ValueError(f"not a v3 header line: {line!r}")
    return line


def is_v3h_at(lines: list[str], i: int) -> bool:
    """True if lines[i] is the v3 header line in its only allowed place: index 1, directly after an X: line."""
    return i == 1 and len(lines) > 1 and bool(_X_LINE.fullmatch(lines[0])) and bool(V3H_LINE.fullmatch(lines[1]))


def check_canonical_abc(abc: str, where: str) -> None:
    """Raise LeakageError unless `abc` stays inside the canonical subset (see module docstring)."""
    lines = abc.split("\n")
    for lineno, line in enumerate(lines, 1):
        if not line or _HEADER_LINE.fullmatch(line):
            continue
        if is_v3h_at(lines, lineno - 1):
            continue
        if line.startswith("%"):
            what = "a v3 header line outside line 2" if line.startswith("%v3h") and V3H_LINE.fullmatch(line) else \
                "a comment line (only the v3 header grammar, at line 2, is allowed)"
            raise LeakageError(f"{where}: ABC line {lineno} is {what}: {line[:40]!r}")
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
    latest = max(y for y in (year, pub) if y is not None)  # composed AND first published by the cutoff (INTENT)
    if latest > cutoff:
        raise LeakageError(f"{where}: record {rid!r} dated {latest} is after the {experiment} cutoff {cutoff}")


def is_empty_record(rec: dict) -> bool:
    """A record whose only body is an empty string (`"text": ""` or `"abc": ""`): it has no content to train on.
    A record with neither key is still an error (record_mode_and_body)."""
    return ("text" in rec or "abc" in rec) and not rec.get("abc") and not rec.get("text")


# Experiments whose data-build inputs must come from their own subset directory, never from the shared files filtered
# by `experiments` (director 2026-11-21: v1.4.1 removed 92 records from calib1890/ only, and the shared main1909 files
# still list "calib1890" on them).
OWN_SUBSET = ("calib1890", "c1750")  # c1750: ported from experiment_c/vendor (v3 M14)
STRICT_SOURCE = ("c1750",)  # inputs outside data/build/ are refused, not just unchecked (ported, v3 M14)


# v3 stage 1, design B (director's ruling 2026-12-04): the only inputs outside data/build/ a c1750 prepare may read are
# the two files of one stamped btune window, each proven record by record to be a byte-identical copy of the pinned
# build's c_train (mtmodel.prepare.check_btune_inputs). Exact resolved paths -> their build dir; set only inside
# stamped_split_inputs(), empty otherwise.
_STAMPED_SPLIT_INPUTS: dict[str, Path] = {}


class stamped_split_inputs:
    """Context: the exact files mtmodel.prepare.check_btune_inputs has proven, each mapped to its pinned build dir
    (so the build's held-out sets apply to them too). Every other path is checked as always."""

    def __init__(self, mapping: dict[str, Path]):
        self.mapping = {str(Path(k).resolve()): Path(v) for k, v in mapping.items()}

    def __enter__(self):
        if _STAMPED_SPLIT_INPUTS:
            raise LeakageError("stamped split inputs are already set")
        _STAMPED_SPLIT_INPUTS.update(self.mapping)
        return self

    def __exit__(self, *exc):
        _STAMPED_SPLIT_INPUTS.clear()
        return False


def check_experiment_source(path: str | Path, experiment: str) -> None:
    """For experiments in OWN_SUBSET, an input from a data build (a path under data/build/) must sit in
    data/build/<version>/<experiment>/; otherwise LeakageError. Checked on the given and the resolved path. The one
    exception: a file of a stamped btune window proven by mtmodel.prepare.check_btune_inputs (exact resolved path)."""
    if experiment not in OWN_SUBSET:
        return
    if experiment == "c1750" and str(Path(path).resolve()) in _STAMPED_SPLIT_INPUTS:
        return
    p = Path(path)
    for q in {p.absolute(), p.resolve()}:
        parts = q.parts
        found = False
        for k in range(len(parts) - 1):
            if parts[k] == "data" and parts[k + 1] == "build":
                found = True
                rest = parts[k + 2:]  # (<version>, [<experiment>,] file)
                if len(rest) != 3 or rest[1] != experiment:
                    raise LeakageError(f"refusing {p} for {experiment}: its data-build inputs must come from "
                                       f"data/build/<version>/{experiment}/, never from the shared files")
                break
        if not found and experiment in STRICT_SOURCE:  # fail closed outside data/build
            raise LeakageError(f"refusing {p} for {experiment}: every input must come from "
                               f"data/build/<version>/{experiment}/ (a copy elsewhere would skip the freeze gate)")


_HEADER_OR_COMMENT = re.compile(r"^(?:[A-Za-z]:|%)")


def content_hash(abc: str) -> str:
    """SHA-256 of the ABC body: header-field lines (X:, M:, K:, ...) and comment lines (%...) removed, trailing
    whitespace stripped, blank lines dropped. A re-implementation of mteval.halves.content_hash (frozen with v3 F1),
    so the model package never imports eval code; tests/test_corpus_tokenizer.py cross-checks the two."""
    body = [ln.rstrip() for ln in abc.replace("\r", "").split("\n")]
    body = [ln for ln in body if ln and not _HEADER_OR_COMMENT.match(ln)]
    return hashlib.sha256("\n".join(body).encode("utf-8")).hexdigest()


def build_dirs_of(path: str | Path) -> list[Path]:
    """data/build/<version> above `path`, from its given (absolute) and its resolved path, as check_experiment_source
    checks both: a symlink inside one build that points elsewhere gets both builds' held-out sets. Empty outside any
    data build."""
    out: list[Path] = []
    stamped = _STAMPED_SPLIT_INPUTS.get(str(Path(path).resolve()))
    if stamped is not None:   # a proven btune window file: its pinned build's held-out sets apply
        out.append(stamped)
    for q in (Path(path).absolute(), Path(path).resolve()):
        parts = q.parts
        for k in range(len(parts) - 2):
            if parts[k] == "data" and parts[k + 1] == "build":
                b = Path(*parts[: k + 3])
                if b not in out:
                    out.append(b)
                break
    return out


_EVAL_ONLY_CACHE: dict[tuple, dict[str, str]] = {}


def _is_test(f: Path) -> bool:
    return _norm(f.name).startswith(("test", "text_test"))


TRAINING_SPLITS = ("train.jsonl", "val.jsonl", "text_train.jsonl", "text_val.jsonl")  # exact split names
REFERENCE_AFTER = max(v for k, v in CUTOFFS.items())  # a record dated after every cutoff is no experiment's data


def _in_eval_only(f: Path, b: Path) -> bool:
    return any(_norm(x) == EVAL_ONLY_DIR for x in f.relative_to(b).parts[:-1])


def _is_reference(f: Path) -> bool:
    return "reference" in _norm(f.name)


def _latest_year(rec: dict) -> int | None:
    ys = [y for y in (rec.get("year"), rec.get("first_pub_year")) if isinstance(y, int) and not isinstance(y, bool)]
    return max(ys) if ys else None


def held_out_sources(build: str | Path) -> list[tuple[Path, str]]:
    """(file, rule) for every source of held-out content for `build` (v3 2.5 / S7, director 2026-12-03; leakage audit
    of 4bb20da). Data-driven, from the files on disk:
    - "all": the build's own eval_only/ (any depth) and test splits; in every sibling build under the same
      data/build/, every reference* file wherever it sits, and every jsonl of a build with no training split
      (TRAINING_SPLITS names; a reference-only build such as v3refs), except its audit_logs/;
    - "late": the eval_only/ files of the other training builds, of which only records dated after every cutoff
      (REFERENCE_AFTER) or undated are held, so a misnamed 1912-1935 reference is caught while c1750's 1760-1800
      targets, which are main1909 and calib1890 training works, stay legal there.
    A reference* file in the build's own tree outside eval_only/ is refused (LeakageError): a misfiled reference must
    never sit beside training splits."""
    b = Path(build)
    out: dict[Path, str] = {}
    for f in b.rglob("*.jsonl"):
        inside = _in_eval_only(f, b)
        if _is_reference(f) and not inside:
            raise LeakageError(f"{f}: a reference file outside {EVAL_ONLY_DIR}/ in a training build; refusing to read "
                               "the build until it is filed under eval_only/")
        if inside or _is_test(f):
            out[f] = "all"
    root = b.parent
    for s in sorted(root.iterdir()) if root.is_dir() else []:
        if not s.is_dir() or s.resolve() == b.resolve():
            continue
        files = list(s.rglob("*.jsonl"))
        training = any(f.name in TRAINING_SPLITS and not _in_eval_only(f, s) for f in files)
        for f in files:
            logs = "audit_logs" in f.relative_to(s).parts[:-1]
            if _is_reference(f) or (not training and not logs):  # a reference-only build: every data file is held
                out[f] = "all"
            elif _in_eval_only(f, s):
                out.setdefault(f, "late")
    return sorted(out.items())


def held_out_files(build: str | Path) -> list[Path]:
    return [f for f, _ in held_out_sources(build)]


def held_out_index(build: str | Path) -> dict[str, str]:
    """content_hash -> the held-out file (relative to data/build/) it first appears in, over held_out_sources(build)
    ("late" files: only their records dated after REFERENCE_AFTER or undated). Read only to hash: nothing from these
    files is ever yielded. Cached per build and file state."""
    srcs = held_out_sources(build)
    key = (str(Path(build).resolve()), tuple((str(f), r, f.stat().st_size, f.stat().st_mtime_ns) for f, r in srcs))
    if key not in _EVAL_ONLY_CACHE:
        idx: dict[str, str] = {}
        root = Path(build).parent
        for f, rule in srcs:
            with open(f, encoding="utf-8") as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    abc = rec.get("abc")
                    if not abc:
                        continue
                    if rule == "late" and (y := _latest_year(rec)) is not None and y <= REFERENCE_AFTER:
                        continue
                    idx.setdefault(content_hash(abc), f.relative_to(root).as_posix())
        _EVAL_ONLY_CACHE[key] = idx
    return _EVAL_ONLY_CACHE[key]


def held_out_hashes(build: str | Path) -> frozenset[str]:
    return frozenset(held_out_index(build))


def held_out_record(paths: list[str | Path]) -> list[dict]:
    """What the held-out guard checked for these inputs, for metadata: each held-out file (repo-relative), its rule
    ("all" or "late", held_out_sources), sha256 and number of score records hashed."""
    out, seen = [], set()
    for p in paths:
        for b in build_dirs_of(p):
            for f, rule in held_out_sources(b):
                if f in seen:
                    continue
                seen.add(f)
                n = 0
                for line in open(f, encoding="utf-8"):
                    if line.strip() and (rec := json.loads(line)).get("abc"):
                        y = _latest_year(rec)
                        n += rule == "all" or y is None or y > REFERENCE_AFTER
                out.append({"path": repo_relative(f), "rule": rule, "sha256": file_sha256(f), "score_records": n})
    return out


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
        builds = build_dirs_of(p)
        held: dict[str, str] = {}
        for bd in builds:
            held.update(held_out_index(bd))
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
                if held and rec.get("abc") and (hit := held.get(content_hash(rec["abc"]))):
                    raise LeakageError(f"{p}:{lineno}: record {rec.get('id', '?')!r} has the content (content hash) of a "
                                       f"held-out record in {hit} ({EVAL_ONLY_DIR}/, a reference file or a test "
                                       "split); evaluation-only and test pieces never train")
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
    """Header = leading lines that start with an allowed header field, plus the v3 header line at line 2
    (is_v3h_at), so chunk_abc repeats it in every chunk; body = the rest (one bar per line)."""
    lines = abc.rstrip("\n").split("\n")
    i = 0
    while i < len(lines) and (lines[i].startswith(ABC_HEADER_FIELDS) or is_v3h_at(lines, i)):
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
