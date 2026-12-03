"""General modern-token gate for every text source (director ruling, 2026-11-21, after the v1.2 re-audit).

Boilerplate kept turning up one pattern family at a time, so any line that contains a modern token is removed, and a
document is dropped when more than MAX_LINES such lines appear or when one appears in its first or last EDGE
characters (production blocks live there). Every decision is logged (doc id, token, line) for the leakage-auditor.

Tokens: email/e-mail, @-addresses, http(s), www, .htm/.html/.zip/.txt/.pdf, internet, online, website, computer,
digitized/digitised, scanned, OCR, microfilm, Gutenberg, transcriber, ebook/e-book, ASCII, Unicode, ISBN, copyright
19xx/20xx, any year 1910-2029; added for v1.3: PG-19 "<DW" placeholders, library-slip "RECORDINGS", US ZIP codes
after a state abbreviation, and month-day-year stamps 191x-202x (OCR-tolerant last digit, e.g. "OCT 3- 198$").
Changed after v1.3 (director): the ZIP rule needs "City, ST 12345" (a bare "MS. 22601" is a British Museum manuscript
number); PG-style curly-brace notes ("{One page missing from the scanned edition}") are tokens; whitelist rules need
word boundaries and must overlap the token; long lines lose every sentence overlapping a bad token.
Added for v1.4 (model-lane audit C2/C3): "Transcriber" notes with a mojibake or U+02BC apostrophe, bracketed
"[This page missing.]" notes, US phone numbers "(716) 872-4503", and dotted state abbreviations before a ZIP
("Ossining, N.Y. 10562").

Whitelist (only with evidence, each case logged as "kept"): period senses that the auditors found in genuine pre-1910
text: "scanned" as looking ("scanned the horizon"), "computer" as a person who computes, Johann Gutenberg the printer,
and textual-criticism "transcribers of the MS.". Production-note wording never qualifies (see _NEVER).

A line longer than LONG (BL/IA pages can be one long line) loses only the sentence that carries the token.
"""

from __future__ import annotations

import re

MAX_LINES = 3
EDGE = 2000
LONG = 400

_ST = r"(?:A[LKZR]|C[AOT]|DE|DC|FL|GA|HI|I[DLNA]|K[SY]|LA|M[EDAINSOT]|N[EVHJMYCD]|O[HKR]|PA|RI|S[CD]|T[NX]|UT|V[TA]|W[AVIY])"
# US address: "City, ST 12345" (OCR'd caps cities too, and "Glenshaw.PA") or any ZIP+4; a bare "MS. 22601" is a British
# Museum manuscript number and stays.
TOKENS = re.compile(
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
    r"|(?<![\d.,£$])(?:19[1-9]\d|20[0-2]\d)(?![\d]|,\d|\.\d)")
# "on line" as two words is 19th-century English ("on line of march"); only the solid/hyphenated forms count above.

_NEVER = re.compile(r"(?i)project\s+gutenberg|transcriber\S{0,16}\s*notes?\b|gutenberg\s+(?:e-?text|e-?book|literary"
                    r"|license|archive|foundation)|scanned\s+(?:images?|copy|copies|pages?|edition|version|text|book|volume"
                    r"|by\s+(?:the\s+)?(?:google|internet|microsoft|\w+\s+(?:library|university))|from\s+(?:the\s+)?(?:original"
                    r"|microfilm|a\s+copy)|at\s+(?:the\s+)?(?:\w+\s+)?(?:library|university|archive)|and\s+proof)"
                    r"|(?:book|volume|copy|text|file|work|edition)\s+(?:\w+\s+){0,3}(?:was|were|has\s+been|have\s+been)\s+scanned"
                    r"|e-?text|proofread|https?|www\s?\.")

# Period senses are the default for these four words in pre-1910 text; a word is kept unless production or modern
# vocabulary stands within CTX characters of it (word-level context test over the text, not the OCR line). Music and
# prosody books use all four: a line that "scans" or "is scanned", Gutenberg the printer, a "computer" who computes,
# the "transcriber" of a melody or a manuscript.
CTX = 150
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

WIN = 200  # _NEVER wording within this many chars of a token cancels any whitelist

# Wrappers added by the scanning project, not printed in the book: removed as blocks (logged), never counted as hits.
_GOOGLE = re.compile(
    r"(?is)(?:this\s+is\s+a\s+digital\s+copy\s+of\s+a\s+book\s+that\s+was\s+preserved.{0,600}?)?"
    r"to\s+make\s+the\s+world.s\s+books\s+discoverable\s+online\..{0,7000}?"
    r"(?:full\s+text\s+of\s+this\s+book\s+on\s+the\s+web(?:[^\n]{0,10}\n?\s*at\s*\|?\s*h\s*t\s*t\s*p[^\n]*)?"
    r"|books\s*\.\s*[gq][o0][o0][gq]le\s*\.\s*com\s*/?\s*\|?)")
_DIGITIZED_FOOTER = re.compile(r"(?i)^\W{0,6}digiti[sz]ed\b.{0,45}$")


# Library due slips (director 2026-11-21: a library artefact, not part of the work): a contiguous block at either end of
# the book made of slip wording, modern tokens (ZIP, phone, due-date stamps) and short OCR debris. The block is removed
# (logged with its text) and the book kept; a block that cannot be isolated stays, and the edge rule then decides.
SLIP_EDGE = 4000
_SLIP_WORD = re.compile(
    r"(?i)\b(?:due|return(?:ed|ing)?|borrow\w*|libra\w*|renew\w*|recall\w*|recharg\w*|circulation|stamped|overdue"
    r"|interlibrary|loans?|fines?|charged|form\s*[a-z]{0,2}\d+\w*|hil[gq]ard|hiigard|regional|facility|fadlmr|b[il1]dg"
    r"|desk|university|nrlf|srlf|days|calling|telephone|phone|richmond\s+field|field\s+station)\b")
_SLIP_STRONG = re.compile(
    r"(?i)\b(?:due|return(?:ed)?\s+(?:this|to|on)|borrow\w*|renew\w*|recall\w*|recharg\w*|circulation|overdue"
    r"|interlibrary|loans?|hil[gq]ard|hiigard|b[il1]dg|nrlf|srlf|richmond\s+field|regional\s+library|date\s+stamped)\b")
# v1.4 precision fix (2026-11-21): single words (due, loan, renewal, circulation) also fill newspaper finance columns
# and ordinary book pages, so a block also needs one slip phrase or modern token, slip lines must be short, and the
# block must be small next to the book.
_SLIP_PHRASE = re.compile(
    r"(?i)(?:\breturn(?:ed)?\s+(?:this|the)\s+(?:book|material|item|volume)|\b(?:date|dates)\s+(?:last\s+)?stamped"
    r"|stamped\s+below|\bdue\s+(?:as\s+stamped|on\s+(?:or\s+before\s+)?the\s+(?:last\s+)?date)|\bdate\s+due|\bdue\s+date"
    r"|\bdue\s+card|renewed\s+books|\bmay\s+be\s+(?:renewed|recalled|kept)|\bsubject\s+to\s+(?:immediate\s+)?(?:recall|fines?)"
    r"|recall\s+notice|interlibrary\s+loan|\bhil[gq]ard|hiigard|\bnrlf\b|\bsrlf\b|richmond\s+field|from\s+which\s+(?:it\s+was\s+)?"
    r"borrowed|library\s+(?:items|materials)|overdue\s+books|more\s+than\s+\w+\s+days\s+overdue|\brecharges?\b|return\s+or\s+renew"
    r"|borrower'?s\s+(?:card|household)|names\s+of\s+borrowers|circulation\s+dep|not\s+renewable"
    r"|(?:remove|cards)\s+(?:cards\s+)?from\s+this\s+pocket|kept\s+(?:out\s+)?(?:one|two|three|four|\d+)\s+(?:days?|weeks?|months?))")
SLIP_LINE_MAX = 90       # a longer line is a slip line only with slip-strong wording, and never past SLIP_LONG_MAX
SLIP_LONG_MAX = 220
SLIP_BLOCK_MAX = 2500


def _slip_class(line: str) -> str:
    st = line.strip()
    if not st:
        return "blank"
    if len(st) > SLIP_LONG_MAX or (len(st) > SLIP_LINE_MAX and not (_SLIP_STRONG.search(st)
                                                                     or _SLIP_PHRASE.search(st))):
        return "other"
    if _SLIP_WORD.search(st) or TOKENS.search(st):
        return "slip"
    if len(st) <= 15 or not re.search(r"[a-z]{4,}", st):
        return "noise"
    return "other"


def _slip_block(lines: list[str], idx: list[int]) -> tuple[int, int] | None:
    """Earliest k such that lines idx[k:] form a slip block (index range into idx), or None."""
    cls = [_slip_class(lines[i]) for i in idx]
    best = None
    for k in range(len(idx)):
        if cls[k] != "slip":
            continue
        part = [(c, lines[i]) for c, i in zip(cls[k:], idx[k:])]
        other = [ln for c, ln in part if c == "other"]
        nonblank = sum(1 for c, _ in part if c != "blank")
        strong = sum(1 for c, ln in part if c == "slip" and _SLIP_STRONG.search(ln))
        phrase = any(c == "slip" and _SLIP_PHRASE.search(ln) for c, ln in part)
        size = sum(len(ln) + 1 for _, ln in part)
        if (strong >= 2 and phrase and size <= SLIP_BLOCK_MAX and len(other) <= max(2, nonblank // 5)
                and all(len(ln.strip()) < 80 for ln in other)):
            best = k
            break
    return None if best is None else (best, len(idx))


def strip_library_slips(text: str, rid: str = "", log: list | None = None) -> str:
    lines = text.split("\n")
    offs, p = [], 0
    for ln in lines:
        offs.append(p)
        p += len(ln) + 1
    n = len(text)
    drop = set()
    tail = [i for i in range(len(lines)) if offs[i] >= n - SLIP_EDGE]
    blk = _slip_block(lines, tail) if tail else None
    if blk:
        k = blk[0]
        # a few very short lines just above the block belong to it ("or to the")
        while k > 0 and len(lines[tail[k] - 1].strip()) <= 12 and tail[k] - 1 in tail and k > blk[0] - 3:
            k -= 1
        drop |= set(tail[k:])
    head = [i for i in range(len(lines)) if offs[i] + len(lines[i]) <= SLIP_EDGE]
    hb = _slip_block(list(reversed([lines[i] for i in head])), list(range(len(head)))) if head else None
    if hb:
        drop |= set(head[:len(head) - hb[0]])
    if not drop or sum(len(lines[i]) + 1 for i in drop) > n // 2:
        return text
    if log is not None:
        removed = "\n".join(lines[i] for i in sorted(drop))
        log.append({"id": rid, "action": "removed_wrapper", "rule": "library_slip", "token": "library slip",
                    "line": removed[:3000], "chars": len(removed)})
    return "\n".join(ln for i, ln in enumerate(lines) if i not in drop)


# British Library conservation bookplate (v2; model lane canary cff884c): "Conserved under the Adopt a Book Appeal"
# plus up to 6 short donor lines (modern names and dates, "In Memory of William Bradley (1902-84)")
_ADOPT = re.compile(r"(?i)(?:con\S{0,3}e\S{0,3}d\s+under\s+the\s+(?:a\b[^\n]{0,6})?\s*)?adopt\s+a\s+book\s+appeal[^\n]{0,200}"
                    r"(?:\n(?![ \t]*\n)[^\n]{0,120}){0,6}")


def strip_wrappers(text: str, rid: str = "", log: list | None = None) -> str:
    """Remove the Google Books preamble remnant, 'Digitized by Google' page footers (OCR-garbled), British Library
    'Adopt a Book Appeal' bookplates and library due slips at either end of the book."""
    def _a(m):
        if log is not None:
            log.append({"id": rid, "action": "removed_wrapper", "rule": "adopt_a_book_bookplate",
                        "token": "adopt a book appeal", "line": m.group(0)[:400]})
        return ""
    if "dopt" in text:
        text = _ADOPT.sub(_a, text)

    def _g(m):
        if log is not None:
            log.append({"id": rid, "action": "removed_wrapper", "rule": "google_books_preamble",
                        "token": "google preamble", "line": m.group(0)[:200] + " ... " + m.group(0)[-120:]})
        return ""
    text = _GOOGLE.sub(_g, text)
    if "igiti" in text:
        out = []
        for line in text.split("\n"):
            if len(line) <= 60 and _DIGITIZED_FOOTER.match(line):
                if log is not None:
                    log.append({"id": rid, "action": "removed_wrapper", "rule": "digitized_by_footer",
                                "token": "digitized footer", "line": line})
                continue
            out.append(line)
        text = "\n".join(out)
    if _SLIP_WORD.search(text[:SLIP_EDGE]) or _SLIP_WORD.search(text[-SLIP_EDGE:]):
        text = strip_library_slips(text, rid, log)
    return text


def _whitelisted(text: str, s: int, e: int, line: str = "") -> str | None:
    """Whitelist rule name if the token text[s:e] is a period sense: one of the four words, with no production
    wording (_NEVER) within WIN chars and no modern vocabulary within CTX chars (other than the token itself)."""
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


def gate(text: str, rid: str = "", log: list | None = None) -> tuple[str, str | None]:
    """Return (text without modern-token lines, drop reason or None). Appends log entries
    {"id", "action": removed_line|removed_sentence|kept_whitelist, "token", "line", "rule"?}."""
    text = strip_wrappers(text, rid, log)
    out, hits, edge_hit = [], 0, None
    pos = 0
    n = len(text)
    for line in text.split("\n"):
        start, pos = pos, pos + len(line) + 1
        ms = [m for m in TOKENS.finditer(line)]
        if not ms:
            out.append(line)
            continue
        bad = []
        for m in ms:
            w = _whitelisted(text, start + m.start(), start + m.end(), line)
            if w:
                if log is not None:
                    log.append({"id": rid, "action": "kept_whitelist", "rule": w, "token": m.group(0),
                                "line": line[max(0, m.start() - 150):m.end() + 150]})
            else:
                bad.append(m)
        if not bad:
            out.append(line)
            continue
        hits += 1
        tok_pos = start + bad[0].start()
        if edge_hit is None and (tok_pos < EDGE or tok_pos > n - EDGE):
            edge_hit = bad[0].group(0)
        if len(line) <= LONG:
            if log is not None:
                log.append({"id": rid, "action": "removed_line", "token": bad[0].group(0), "line": line[:600]})
            continue
        # long line: drop every sentence that overlaps a bad token, judged on the whole line (v1.3 re-checked each
        # sentence alone, so a token split by the sentence splitter, e.g. "Add. MS. 22601", survived)
        kept = []
        for sm in re.finditer(r"[^.!?]*(?:[.!?]+|$)\s*", line):
            if not sm.group(0):
                continue
            hit = next((m for m in bad if m.start() < sm.end() and sm.start() < m.end()), None)
            if hit is None:
                kept.append(sm.group(0).strip())
            elif log is not None:
                log.append({"id": rid, "action": "removed_sentence", "token": hit.group(0),
                            "line": sm.group(0)[:600]})
        out.append(" ".join(k for k in kept if k))
    if hits > MAX_LINES:
        return "\n".join(out), f"modern-token gate: {hits} lines with modern tokens (> {MAX_LINES})"
    if edge_hit is not None:
        return "\n".join(out), f"modern-token gate: '{edge_hit}' within {EDGE} chars of the document edge"
    return "\n".join(out), None


def residual_hits(text: str) -> list[tuple[str, str]]:
    """Hard-gate check for the audit scan: non-whitelisted token hits left in a text (must be none)."""
    res = []
    pos = 0
    for line in text.split("\n"):
        start, pos = pos, pos + len(line) + 1
        for m in TOKENS.finditer(line):
            if not _whitelisted(text, start + m.start(), start + m.end(), line):
                res.append((m.group(0), line[max(0, m.start() - 100):m.end() + 100]))
    return res
