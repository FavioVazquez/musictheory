"""Modern-token canary for text records (defense in depth; director 2026-11-21, after the v1.2 audit).

The data lane removes modern boilerplate with its gate (data/src/mtdata/modern_gate.py). This module copies that gate's
tokens, never-list and context whitelist (data lane commit a211c38, 2026-11-21) so a build that still carries modern
text stops here, loudly, instead of reaching a tokenizer. Anything flagged here, the data lane's residual check also
flags, so a release that passes their gate passes this canary. Differences, all narrowings asked for by the director:
- bare years 1910-2029 do not count (their gate's last token); years count only in copyright or stamp context here,
  and the per-experiment year canary below handles dates;
- added on our side and kept: Roman-numeral years MCMX-MMXXIX after copyright/renewed or alone on a line (title-page
  imprints; auditor on v1.3.1: a 1922 translation and a 1910 Ditson edition got through as "MCMXXII" / "Copyright,
  MCMX.").

Tokens: email/e-mail, @-addresses, http(s), www only as a URL ("www."; a bare "WwW" is OCR of "London, W."),
.htm/.html/.zip/.txt/.pdf, internet, online, website, computer, digitized, scanned, OCR, microfilm, Gutenberg,
transcriber, ebook, ASCII, Unicode, ISBN, copyright 1910-2029, PG-19 "<DW", library-slip RECORDINGS, US addresses
("City, ST 12345", ZIP+4, "Ossining, N.Y. 10562"; a bare "MS. 22601" is a British Museum manuscript number), US phone
numbers, curly-brace and bracketed page-missing/transcriber notes, transcriber's notes, month-day-year stamps 191x-202x.
Period senses (their whitelist): scanned (looking; metre), Gutenberg the printer, computer (a person), transcriber (of
music or a manuscript) are kept unless production wording (_NEVER) stands within 200 chars or modern vocabulary within
150 chars of the word, judged over the whole text, not the OCR line.
"""

from __future__ import annotations

import re

# 1910-1999: MCM + tens X..XC (at least X) + units; 2000-2029: MM + up to XX + units
_ROMAN_1910_1999 = r"MCM(?:XC|XL|LX{0,3}|X{1,3})(?:IX|IV|V?I{0,3})"
_ROMAN_1910_2029 = r"(?:" + _ROMAN_1910_1999 + r"|MMX{0,2}(?:IX|IV|V?I{0,3}))"

# ---- copied from data/src/mtdata/modern_gate.py at a211c38 (TOKENS minus its bare-year alternative) ----------------
_ST = r"(?:A[LKZR]|C[AOT]|DE|DC|FL|GA|HI|I[DLNA]|K[SY]|LA|M[EDAINSOT]|N[EVHJMYCD]|O[HKR]|PA|RI|S[CD]|T[NX]|UT|V[TA]|W[AVIY])"
HARD = re.compile(
    r"(?i)\be-?mail\b|[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b|\bhttps?\b|\bwww\s?\.\s?\w|\.(?:html?|zip|txt|pdf)\b"
    r"|\binternet\b|\bon-?line\b|\bweb\s?sites?\b|\bcomputers?\b|\bdigiti[sz]ed\b|\bscann(?:ed|ing)\b|\bOCR\b"
    r"|\bmicro-?film\w*|\bgutenberg\b|\btranscribers?\b|\be-?books?\b|\bascii\b|\bunicode\b|\bisbn\b"
    r"|copyright[,.]?\s*(?:©\s*)?(?:19[1-9]\d|20[0-2]\d)|<DW"
    r"|(?-i:\bRECORDINGS?\b)|recordings?\s+must\s+be\s+returned"
    r"|(?-i:\b[A-Za-z][A-Za-z.'-]+(?:\s[A-Za-z][A-Za-z.'-]+){0,2}(?:,\s*|\.(?=[A-Z]{2}\b))" + _ST + r"\.?\s+\d{5}"
    r"(?:-\d{4})?\b|\b" + _ST + r"\.?,?\s+\d{5}-\d{4}\b)|\bzip(?:\s+code)?\s*:?\s*\d{5}\b"
    r"|\{[^{}\n]{0,300}?(?:scann|page\s+missing|missing\s+page|pages?\s+(?:is|are)\s+missing|illegible|transcriber"
    r"|original\s+edition)[^{}\n]{0,300}?\}"
    r"|\[[^\[\]\n]{0,120}?(?:pages?|leaf|leaves)\s+(?:is\s+|are\s+)?missing[^\[\]\n]{0,120}?\]"
    r"|transcriber\S{0,16}\s*notes?\b|\(\d{3}\)\s?\d{3}-\d{4}\b"
    r"|(?-i:\b(?:N\.\s?[YJHC]|S\.\s?C|D\.\s?C|R\.\s?I|Mass|Penn|Pa|Conn|Calif|Cal|Mich|Ill|Wis|Minn|Md|Va|Ind|Mo|Tex|Fla"
    r"|Ga|Colo|Ore|Wash)\.,?\s+\d{5}(?:-\d{4})?\b)"
    r"|(?-i:\b(?:JAN|FEB|MAR|APR|MAY|JUNE?|JULY?|AUG|SEPT?|OCT|NOV|DEC)\b)\W{0,3}\d{1,2}\W{0,3}(?:19[1-9]|20[0-2])\S?"
    # ---- model-lane additions: Roman-numeral years after copyright/renewed, or 1910-1999 alone on a line ----
    r"|(?:copyright(?:ed)?|renewed)[,.]?\s*(?:©\s*)?(?-i:" + _ROMAN_1910_2029 + r")\b"
    r"|^\W{0,3}(?-i:" + _ROMAN_1910_1999 + r")\W{0,3}$"
    # ---- model-lane addition (v1.4.1 audit N2): British Library conservation bookplate ----
    r"|\badopt\s+a\s+book\s+appeal\b")

_NEVER = re.compile(r"(?i)project\s+gutenberg|transcriber\S{0,16}\s*notes?\b|gutenberg\s+(?:e-?text|e-?book|literary"
                    r"|license|archive|foundation)|scanned\s+(?:images?|copy|copies|pages?|edition|version|text|book|volume"
                    r"|by\s+(?:the\s+)?(?:google|internet|microsoft|\w+\s+(?:library|university))|from\s+(?:the\s+)?(?:original"
                    r"|microfilm|a\s+copy)|at\s+(?:the\s+)?(?:\w+\s+)?(?:library|university|archive)|and\s+proof)"
                    r"|(?:book|volume|copy|text|file|work|edition)\s+(?:\w+\s+){0,3}(?:was|were|has\s+been|have\s+been)\s+scanned"
                    r"|e-?text|proofread|https?|www\s?\.")
CTX = 150
WIN = 200
_WHITELIST = [
    ("scanned_period_sense", "scann", re.compile(
        r"(?i)google|digiti[sz]|internet|archive\s?\.\s?org|micro-?film|librar(?:y|ies)|\bimages?\b|\bpdf\b|\bocr\b"
        r"|\bfiles?\b|e-?texts?|e-?books?|proofread|transcrib|book\s+search|scanner|\bdpi\b|resolution")),
    ("gutenberg_the_printer", "gutenberg", re.compile(
        r"(?i)project|e-?texts?|e-?books?|licen[cs]e|on-?line|www|https?|\bfiles?\b|volunteer|proofread|distributed"
        r"|release\s+date|posting|donat|foundation|literary\s+archive|\.org|ascii|transcrib")),
    ("computer_as_person", "computer", re.compile(
        r"(?i)program|software|hardware|screen|keyboard|digital|electronic|\bfiles?\b|internet|on-?line|\bdisk|\bdata\b"
        r"|\bchips?\b|printer|laptop|generated|scann|\bocr\b|e-?mail")),
    ("transcriber_period_sense", "transcriber", re.compile(
        r"(?i)notes?\b|e-?texts?|e-?books?|project|proofread|html|typographical|spelling|punctuation|inconsisten"
        r"|hyphenat|footnotes?\s+(?:have|has)\s+been|been\s+(?:corrected|retained|silently|normali[sz]ed|moved)"
        r"|errata|original\s+(?:text|book|edition|spelling)|\bpg\b|gutenberg")),
]
_KEYS = ("scann", "gutenberg", "computer", "transcriber")
_LINE_START_LABEL = re.compile(r"(?i)^\W{0,6}transcriber\S{0,16}\s*:")


def _whitelisted(text: str, s: int, e: int, line: str = "") -> str | None:
    """Whitelist rule name if the token text[s:e] is a period sense (data lane's rule, a211c38)."""
    tok = text[s:e].lower()
    key = next((k for k in _KEYS if k in tok), None)
    if key is None or "note" in tok:
        return None
    if _NEVER.search(text, max(0, s - WIN), e + WIN):
        return None
    if key == "transcriber" and _LINE_START_LABEL.match(line):
        return None
    name, rx = next((n, r) for n, k, r in _WHITELIST if k == key)
    for m in rx.finditer(text, max(0, s - CTX), e + CTX):
        if not (m.start() >= s and m.end() <= e):  # the token itself does not count as context
            return None
    return name
# ---- end of copy ------------------------------------------------------------------------------------------------------

# Candidate finders (fast, C-level str.find): every HARD alternative contains one of _LITERALS (in the lower-cased
# text), an upper-case month or Roman-year prefix, five digits (ZIP) or a phone pattern; only the lines they touch go
# through HARD and the whitelist.
_LITERALS = ("mail", "@", "http", "www", ".htm", ".zip", ".txt", ".pdf", "internet", "online", "on-line", "website",
             "web site", "digiti", "ocr", "microfilm", "micro-film", "gutenberg", "transcrib", "ebook", "e-book", "ascii",
             "unicode", "isbn", "copyright", "<dw", "recording", "scann", "computer", "zip", "missing", "illegible",
             "original edition", "renewed", "adopt a book")
_UPPER = ("MCM", "MM")
_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
_DIGITS5 = re.compile(r"\d{5}|\(\d{3}\)")


def _candidate_line_starts(text: str) -> set[int]:
    starts: set[int] = set()

    def add_all(hay: str, needle: str) -> None:
        i = hay.find(needle)
        while i >= 0:
            starts.add(text.rfind("\n", 0, i) + 1)
            j = text.find("\n", i)
            if j < 0:
                return
            i = hay.find(needle, j)  # one candidate per line is enough

    low = text.lower()
    for lit in _LITERALS:
        add_all(low, lit)
    for mon in _MONTHS + _UPPER:
        add_all(text, mon)
    for m in _DIGITS5.finditer(text):
        starts.add(text.rfind("\n", 0, m.start()) + 1)
    return starts


def modern_hits(text: str, limit: int = 20) -> list[tuple[str, str]]:
    """Non-whitelisted modern tokens in `text` as (token, context), at most `limit`, in text order."""
    out: list[tuple[str, str]] = []
    for a in sorted(_candidate_line_starts(text)):
        b = text.find("\n", a)
        line = text[a:] if b < 0 else text[a:b]
        for m in HARD.finditer(line):
            if not _whitelisted(text, a + m.start(), a + m.end(), line):
                out.append((m.group(0), line[max(0, m.start() - 60):m.end() + 60]))
                if len(out) >= limit:
                    return out
    return out


# ---- per-experiment year canary (director 2026-11-21, after the v1.3 audits) ----------------------------------------
# A text record must not mention a year after its experiment's cutoff (up to 2029) in a DATE context; bare numbers
# ("1913 wounded"), quantities ("of 1913 men") and years in words pass. Date contexts: in/since/until/till/during/
# before/after/from + year; "year/summer/.../end of" + year, or "of" + year before punctuation; capitalized month names
# next to the year; copyright/edition/published/printed/reprinted/revised/renewed/imprint within the same clause; and
# canonical Roman-numeral years after the cutoff up to MCMXXIX (not after "Sec."/"No.").
# the only capturing groups in _DATE_CTX; a year glued to more figures ("2011,000", "1921.493", "17,1911") or after a
# currency sign is an OCR'd amount, not a date (most hits in newspaper tables on v1.3.1)
_Y = r"(?<![\d,.£$])(?<![£$] )(1[89]\d\d|20[0-2]\d)(?![.,]?\d)"
_MONTH = (r"(?-i:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?"
          r"|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)")
_QUANTITY_AFTER = r"(?!\s+(?:cases|instances|men|women|persons|people|years|days|hours|feet|miles|pounds|dollars|copies)\b)"
_DATE_CTX = re.compile(
    r"(?i)\b(?:in|since|until|till|during|before|after|from)\s+(?:the\s+(?:year|summer|spring|autumn|winter)\s+)?"
    + _Y + r"\b" + _QUANTITY_AFTER
    + r"|\b(?:year|summer|spring|autumn|fall|winter|end|beginning|close|middle|course)\s+of\s+" + _Y + r"\b"
    + r"|\bof\s+" + _Y + r"\s*[.,;:)]"
    + r"|\b" + _MONTH + r"\.?,?\s+(?:\d{1,2}(?:st|nd|rd|th)?\.?,?\s+)?" + _Y + r"\b"
    + r"|\b(?:edition|published|printed|revised|renewed|imprint)\b[^.\n]{0,60}?\b" + _Y + r"\b"
    # v1.4.1 audit N2: a copyright clause may run through initials ("Copyrighted b^y H. B. Philbrook, 1894")
    + r"|\b(?:copyright(?:ed)?|re-?printed)\b[^\n]{0,60}?\b" + _Y + r"\b"
    + r"|\b" + _Y + r"\W{0,5}a[lu]l?\s+rights\s+reserved|\ba[lu]l?\s+rights\s+reserved\W{0,20}" + _Y + r"\b")
# v1.4.1 audit N2: a title-page imprint (a capitalized place or publisher word, then within 120 chars a year ending the
# line; OCR noise in between is allowed), e.g. "LONDON W. H. ALLEN & CO. 1891"; and a library catalog card (LC call number ML/MT ...) followed within 200 chars by a
# year, e.g. "Music ML 1700 . E38 1881 ... Edwards, H. Sutherland 1828\n1906."
_IMPRINT = re.compile(r"(?-i:\b(?:LONDON|NEW\s?YORK|N\.\s?Y|BOSTON|PHILADELPHIA|CHICAGO|EDINBURGH|GLASGOW|DUBLIN|OXFORD"
                      r"|CAMBRIDGE|PARIS|LEIPZIG|CO\.|SONS?|PRESS|PUBLISHERS?|PRINTERS?)\b)[^\n]{0,120}?\b"
                      + _Y + r"\W{0,3}$")
_CALLNO = re.compile(r"\bM[LT]\s?\d{1,4}\s?\.\s?[A-Z]\d{1,4}")
_ROMAN = re.compile(r"(?<!Sec\. )(?<!No\. )(?<!§ )\b(?P<r>M{1,2}[MDCLXVI]{2,})\b")
_ROMAN_OK = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
_ROMAN_VAL = {"M": 1000, "D": 500, "C": 100, "L": 50, "X": 10, "V": 5, "I": 1}
_YEAR4 = re.compile(r"\b(?:1[89]\d\d|20[0-2]\d)\b")


def roman_value(s: str) -> int | None:
    if not _ROMAN_OK.match(s):
        return None
    total = 0
    for a, b in zip(s, s[1:] + " "):
        v = _ROMAN_VAL[a]
        total += -v if b != " " and _ROMAN_VAL[b] > v else v
    return total


def year_hits(text: str, cutoff: int, limit: int = 20) -> list[tuple[str, str]]:
    """Years after `cutoff` (up to 2029) in a date context, as (match, context), at most `limit`, in text order."""
    starts: set[int] = set()
    for m in _YEAR4.finditer(text):
        if cutoff < int(m.group(0)) <= 2029:
            starts.add(text.rfind("\n", 0, m.start()) + 1)
    for lit in ("MDCCCXC", "MCM"):
        i = text.find(lit)
        while i >= 0:
            starts.add(text.rfind("\n", 0, i) + 1)
            j = text.find("\n", i)
            if j < 0:
                break
            i = text.find(lit, j)
    out: list[tuple[str, str]] = []
    for a in sorted(starts):
        b = text.find("\n", a)
        line = text[a:] if b < 0 else text[a:b]
        found = []
        for m in _DATE_CTX.finditer(line):
            y = int(next(g for g in m.groups() if g))
            if cutoff < y <= 2029:
                found.append((m.start(), m.group(0)))
        for m in _ROMAN.finditer(line):
            v = roman_value(m.group("r"))
            if v is not None and cutoff < v <= 1929:
                found.append((m.start(), f"{m.group('r')} (= {v})"))
        m = _IMPRINT.search(line)
        if m and cutoff < int(next(g for g in m.groups() if g)) <= 2029:
            found.append((m.start(), m.group(0).strip()))
        for pos, tok in sorted(found):
            out.append((tok, line[max(0, pos - 60):pos + len(tok) + 60]))
            if len(out) >= limit:
                return out
    if "M" in text:  # catalog cards span lines: years within 200 chars after an LC music call number
        for m in _CALLNO.finditer(text):
            win = text[m.start():m.end() + 200]
            late = [y for y in _YEAR4.finditer(win) if cutoff < int(y.group(0)) <= 2029]
            if late:
                out.append((f"{m.group(0)} ... {late[0].group(0)}", win.replace("\n", " ")[:200]))
                if len(out) >= limit:
                    return out
    return out


# ---- whole-file scans with a clean-file marker -------------------------------------------------------------------
# A file that scanned clean gets a marker keyed by (resolved path, sha256 of the bytes that were scanned, the canary
# patterns, the cutoff), so the tokenizer's and prepare's later passes skip the scan. Never keyed on size or mtime
# (director 2026-11-24): a file rewritten in place with the same size and mtime has a new sha256, so it is scanned
# again. Scans hash the bytes they read, so a file that changes during a scan is never marked under its new content.
# Markers live in runs/.canary (override: MTMODEL_CANARY_CACHE).
import hashlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

MAX_REPORT = 20


def _cache_dir() -> Path:
    return Path(os.environ.get("MTMODEL_CANARY_CACHE") or Path(__file__).resolve().parents[3] / "runs" / ".canary")


def file_sha256(path: str | Path, chunk: int = 8 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(chunk):
            h.update(b)
    return h.hexdigest()


def _marker(path: str | Path, cutoff: int | None, sha256: str) -> Path:
    p = Path(path).resolve()
    key = hashlib.sha1(f"{p}|sha256={sha256}|{HARD.pattern}|{cutoff}|{_DATE_CTX.pattern}|{_ROMAN.pattern}"
                       .encode()).hexdigest()
    return _cache_dir() / f"{key}.json"


def is_marked_clean(path: str | Path, cutoff: int | None = None, sha256: str | None = None) -> bool:
    """True if this file's current content (sha256, hashed now unless given) scanned clean before at this cutoff."""
    return _marker(path, cutoff, sha256 or file_sha256(path)).exists()


def mark_clean(path: str | Path, cutoff: int | None = None, *, sha256: str, **info) -> None:
    """Mark the content with this sha256 clean. sha256 must be the hash of the bytes that were scanned (required, so a
    caller can never mark a file by hashing it again after the scan)."""
    m = _marker(path, cutoff, sha256)
    m.parent.mkdir(parents=True, exist_ok=True)
    tmp = m.with_suffix(".tmp")
    tmp.write_text(json.dumps({"path": str(Path(path).resolve()), "sha256": sha256, "clean": True,
                               "year_cutoff": cutoff, "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **info}) + "\n")
    tmp.replace(m)


def format_hits(path: str | Path, hits: list[tuple[str, str, str]], more: bool) -> str:
    lines = [f"modern-token canary: {path} has modern text ({len(hits)}{'+' if more else ''} hits; first "
             f"{min(len(hits), MAX_REPORT)} below). The data lane's gate must remove these before any build:"]
    lines += [f"  {rid} | {tok!r} | ...{ctx!r}..." for rid, tok, ctx in hits[:MAX_REPORT]]
    return "\n".join(lines)


def record_hits(rec: dict, limit: int = MAX_REPORT, cutoff: int | None = None) -> list[tuple[str, str, str]]:
    """Modern-token hits, then (with a cutoff) post-cutoff dates, for one record's text."""
    text = rec.get("text")
    if not isinstance(text, str):
        return []
    hits = modern_hits(text, limit)
    if cutoff is not None and len(hits) < limit:
        hits += [(f"year>{cutoff}: {tok}", ctx) for tok, ctx in year_hits(text, cutoff, limit - len(hits))]
    return [(str(rec.get("id")), tok, ctx) for tok, ctx in hits]


def _scan_batch(lines: list[str], cutoff: int | None = None) -> tuple[list[tuple[str, str, str]], int, int]:
    hits, n, chars = [], 0, 0
    for line in lines:
        if not line.strip():
            continue
        rec = json.loads(line)
        n += 1
        chars += len(rec.get("text") or "")
        hits += record_hits(rec, MAX_REPORT - len(hits), cutoff)
        if len(hits) >= MAX_REPORT:
            break
    return hits, n, chars


def scan_file(path: str | Path, workers: int = 8, batch_bytes: int = 32 << 20,
              cutoff: int | None = None, hasher=None) -> tuple[list, int, int]:
    """Scan one jsonl file in parallel (bounded in-flight batches). Returns (first hits, records, text chars).
    With `hasher` (a hashlib object), every byte read is fed to it, so after a full scan its digest is the sha256 of
    exactly the content that was scanned."""
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
    import multiprocessing as mp

    def batches():
        buf, size = [], 0
        with open(path, "rb") as f:
            for raw in f:
                if hasher is not None:
                    hasher.update(raw)
                line = raw.decode("utf-8")
                buf.append(line)
                size += len(raw)
                if size >= batch_bytes:
                    yield buf
                    buf, size = [], 0
        if buf:
            yield buf

    hits: list = []
    n = chars = 0
    if workers <= 1:
        for b in batches():
            h, k, c = _scan_batch(b, cutoff)
            hits += h
            n += k
            chars += c
            if len(hits) >= MAX_REPORT:
                break
        return hits, n, chars
    with ProcessPoolExecutor(workers, mp_context=mp.get_context("spawn")) as ex:
        pending = set()
        it = batches()
        done_reading = False
        while True:
            while not done_reading and len(pending) < 2 * workers and len(hits) < MAX_REPORT:
                b = next(it, None)
                if b is None:
                    done_reading = True
                else:
                    pending.add(ex.submit(_scan_batch, b, cutoff))
            if not pending:
                break
            finished, pending = wait(pending, return_when=FIRST_COMPLETED)
            for fu in finished:
                h, k, c = fu.result()
                hits += h
                n += k
                chars += c
            if len(hits) >= MAX_REPORT:
                for fu in pending:
                    fu.cancel()
                break
    return hits, n, chars


def main(argv: list[str] | None = None) -> None:
    """mt-canary FILE... : scan text jsonl files, mark clean ones, exit 1 with the first 20 hits otherwise."""
    import argparse
    import sys
    ap = argparse.ArgumentParser(description=main.__doc__)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--experiment", choices=["main1909", "calib1890", "c1750"],
                    help="also refuse years after this experiment's cutoff in a date context")
    a = ap.parse_args(argv)
    from .corpus import CUTOFFS, check_path
    cutoff = CUTOFFS[a.experiment] if a.experiment else None
    bad = False
    for f in a.files:
        check_path(f)
        if is_marked_clean(f, cutoff):
            print(f"canary: {f} already scanned clean (sha256 marker)")
            continue
        t = time.time()
        h = hashlib.sha256()
        hits, n, chars = scan_file(f, a.workers, cutoff=cutoff, hasher=h)
        dt = time.time() - t
        if hits:
            print(format_hits(f, hits, len(hits) >= MAX_REPORT), file=sys.stderr)
            bad = True
        else:
            mark_clean(f, cutoff, sha256=h.hexdigest(), records=n, text_chars=chars, seconds=round(dt, 1))
            print(f"canary: {f} clean ({n} records, {chars / 1e9:.2f}G chars, {dt:.0f} s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
