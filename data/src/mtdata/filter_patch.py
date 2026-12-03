"""Filter patch of a released build (director ruling 2026-11-21, v1.4 from v1.3.1).

    uv run python -I -m mtdata.filter_patch --base v1.3.1 --new v1.4 [--workers 14]

PG-19 dates a record by the original work while the text transcribes a later edition (The Studio 1914 dated 1733,
O. Henry 1909 dated 1861, Everyman's Library introductions), so:
  0. every PG-19 record is removed from both experiments;
then on every remaining text record, per experiment (cutoff 1909 for main1909, 1890 for calib1890):
  1. the current modern-token gate is re-run (rules added after v1.3: curly and bracket transcriber notes, mojibake
     "Transcriber" notes, phone numbers, US addresses; whitelist fixes);
  2. in-text year check: any year after the cutoff, up to 2029, in a date context (Arabic: "in 1907", month names,
     "copyright", "published", day-month-year stamps, an imprint line in the first 3,000 chars) or as a Roman numeral
     year (MDCCCXCI-MMXXIX, any context; "MM" alone is "Messieurs", not 2000). A failing record leaves that
     experiment (main1909 failure = dropped entirely);
  3. edition markers in the first 3,000 chars (EVERYMAN'S LIBRARY, WITH AN INTRODUCTION BY, The Studio, edited with
     notes, new edition, reprinted) need an edition year within the cutoff in those 3,000 chars, else the record leaves
     that experiment. HMD newspapers are exempt and only counted: a newspaper page is the issue it was scanned from, and
     its record date is that issue's date (the edition date);
  4. the 5% per-title cap is re-applied per experiment (removing PG-19 raises every other title's share): a capped
     title keeps its documents in ascending sha1("cap\\0"+id) order up to the cap, the same order as v1.2-v1.3, and val
     uses the train cut-off hash.
Every decision is logged: audit_logs/doc_actions.jsonl (base lines + this patch's), audit_logs/date_checks.jsonl,
audit_logs/modern_gate.jsonl (base lines + this patch's re-run, marked "patch"). Score files are copied unchanged.
Phase A is sharded and resumable (work/patch/<new>/<file>@<sha12>.c<CODE_HASH>/NNNN.*).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

from . import modern_gate
from .modern_gate import gate
from . import patch_release as _pr  # used at call time (patch_release imports this module)

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CUTOFF = {"main1909": 1909, "calib1890": 1890}
HEAD = 3000
CODE_HASH = hashlib.sha1(b"".join(open(m, "rb").read() for m in (modern_gate.__file__, __file__))).hexdigest()[:10]
TEXT = ("text_train.jsonl", "text_val.jsonl")
SRC = {"ia": "ia_music", "pg19": "pg19", "loc": "loc", "blbooks": "blbooks", "hmd": "hmd"}
MUSIC_PROSE_MIN_TOKENS = 30_000_000

_MONTH = (r"jan(?:uary|\.)?|feb(?:ruary|\.)?|mar(?:ch|\.)?|apr(?:il|\.)?|may|june?|july?|aug(?:ust|\.)?"
          r"|sept?(?:ember|\.)?|oct(?:ober|\.)?|nov(?:ember|\.)?|dec(?:ember|\.)?")
_STRONG = (r"\b(?:year|anno|a\.\s?d\.|copyright(?:ed)?|published|printed|issued|dated|written|edition)\.?|©|\b(?:" + _MONTH +
           r")\.?(?:\s*\d{1,2}(?:st|nd|rd|th)?\W{0,3})?")
_WEAK = r"\b(?:in|since|until|till|by|of|from|during|after|before|circa|about|summer|winter|spring|autumn|ed\.)"
# Arabic years only up to 1999: the gate already removes every line with 2000-2029, and in these texts a "20xx" after
# "of"/"in" is OCR'd money ("2001." = 200l.). Ambiguous money/year numbers lean towards dropping (director): for
# calib1890 every "in/of/by/since 1891-1909" counts as a year; above 1909 a number after a weak context word is read
# as money only when the currency is explicit ("l." or "l" right after the digits, or "s." / "d." amounts next to it).
DATE_YEAR = re.compile(r"(?i)(?:(" + _STRONG + r")|" + _WEAK + r"),?\s*(1[89]\d\d)(?!\d|,\d|\.\d)")
_CURRENCY_AFTER = re.compile(r"l\b|/\s*[-\d]|\.?\s*\d{1,2}\s*s\.|[.,]?\s*(?:\d{1,2}\s*)?s\.\s*\d{0,2}\s*d\.")
IMPRINT_YEAR = re.compile(r"(?m)^[^\n]{0,80}?(?<![\d£$.,])(1[89]\d\d)\.?\s*$")
_QUANTITY_AFTER = re.compile(
    r"\s*(?:miles?|pounds?|lbs?|feet|ft\.?|yards?|acres?|tons?|men|women|persons|people|souls|inhabitants|dollars|"
    r"francs|marks|florins|rupees|l\.|s\.|d\.(?!\s*of\s*[DO]\b)|head|cattle|sheep|horses|copies|pages|volumes|members|square|cubic|"
    r"bushels|gallons|quarters|inches|metres|meters|times|years|lines|verses|houses|guns|ships|children|votes|soldiers|"
    r"troops|killed|wounded|prisoners|per\s+cent|infantry|cavalry|foot|bayonets|sabres|seamen|sailors|hands|sacks|"
    r"bales|hogsheads|casks|barrels|chests|packages|tickets|subscribers|applicants|cases|deaths|births|paupers|"
    r"emigrants|passengers|labourers|workmen|hours|days|weeks|months|shares|guineas|sovereigns|crowns|shillings)\b"
    r"|\s*(?:and|or|to)\s+\d", re.I)
ANY_YEAR = re.compile(r"(?<![\d£$#.,])(1[4-9]\d\d)(?![\d]|,\d|\.\d)")


def _roman(n: int) -> str:
    out = ""
    for v, s in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
                 (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out, n = out + s, n - v
    return out


ROMAN_VALUE = {_roman(y): y for y in range(1400, 2030) if _roman(y) != "MM"}
ROMAN_YEAR = re.compile(r"(?<![A-Za-z])(" + "|".join(sorted(ROMAN_VALUE, key=len, reverse=True)) + r")(?![A-Za-z])")
_UNITS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
_TEENS = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_NUM = {**{w: i + 1 for i, w in enumerate(_UNITS)}, **{w: i + 10 for i, w in enumerate(_TEENS)},
        **{w: (i + 2) * 10 for i, w in enumerate(_TENS)}}
_N99 = (r"(?:(?:" + "|".join(_TENS) + r")(?:[\s-]+(?:" + "|".join(_UNITS) + r"))?|" + "|".join(_TEENS) + "|"
        + "|".join(_UNITS) + ")")
# worded years in a date context only (month name, "dated", "copyright", A.D., "year of our Lord"); worded quantities
# and forward references ("by the year nineteen hundred") are not dates of the text (director)
WORDED_YEAR = re.compile(
    r"(?i)(?:\b(?:dated|copyright(?:ed)?|anno\s+domini|year\s+of\s+our\s+lord|" + _MONTH + r")\b|\ba\.\s?d\.)"
    r"\W+(?:[\w,]+\W+){0,6}?((?:eighteen|nineteen)\s+hundred|one\s+thousand\s+(?:eight|nine)\s+hundred)"
    r"(?:\s+and)?(?:[\s-]+(" + _N99 + r"))?\b")


def _worded_value(century: str, rest: str | None) -> int:
    c = re.sub(r"\s+", " ", century.lower())  # v2 fix: "eight\n hundred" was read as 1900 (v1.4 audit)
    y = 1800 if ("eighteen" in c or "eight hundred" in c) else 1900
    if rest:
        parts = re.split(r"[\s-]+", rest.lower())
        y += sum(_NUM.get(p, 0) for p in parts)
    return y


# v2 additions (model lane canary cff884c and audits of v1.4/v1.4.1, 2026-11-21)
_ROMAN_CTX = re.compile(r"(?i)(?:copyright(?:ed)?|©|published|printed|anno(?:\s+domini)?|a\.\s?d\.|london|new\s+york"
                        r"|boston|philadelphia|edinburgh|paris|leipzig|company|&\s*co\.?|press|publishers?)\W{0,12}$")
# copyright / reprint clauses that run through initials ("Copyrighted b^y H. B. Philbrook, 1894", "[RE-PRINTED, N, Y.,
# 1899.]"): any year within 80 chars on the same line
COPYRIGHT_CLAUSE = re.compile(r"(?i)\b(?:copy-?right(?:ed)?|re-?printed|entered\s+according\s+to\s+act)\b[^\n]{0,80}?"
                              r"(?<![\d£$])(1[89]\d\d)(?!\d)")
# title-page imprint: a place or publisher word, then within 120 chars a year ending the line (OCR noise allowed)
IMPRINT_PLACE = re.compile(
    r"(?m)(?:\b(?:LONDON|London|NEW\s+YORK|New\s+York|N\.?,?\s*Y\.|BOSTON|Boston|PHILADELPHIA|Philadelphia|CHICAGO"
    r"|EDINBURGH|Edinburgh|DUBLIN|GLASGOW|PARIS|LEIPZIG|OXFORD|CAMBRIDGE|PRESS|Press|PUBLISHERS?|SONS?|Sons?)\b|&\s*(?:CO|Co)\b\.?"
    r"|\bW\.\s?C\.|\bE\.\s?C\.)[^\n]{0,120}?(?<![\d£$.,])(1[89]\d\d)\.?[\s\])}.'\"]*(?:\[[^\]\n]{0,40}\]?)?\s*$")
RIGHTS_RESERVED = re.compile(r"(?i)(?<!\d)(1[89]\d\d)\.?\s*\[?\s*a[lu]l?\s+rights\s+reserved"
                             r"|a[lu]l?\s+rights\s+reserved\.?\]?\s*(1[89]\d\d)(?!\d)")
# Library of Congress / catalog card call numbers (ML/MT classes); any later year within 200 chars is the card's
LC_CALL = re.compile(r"\bM[LT]\s?\d{1,4}\s?\.\s?[A-Z]\s?\d{1,4}\b")
_YEAR4 = re.compile(r"(?<![\d£$])(1[89]\d\d)(?!\d)")
# newspaper mastheads and gazette datelines with OCR'd months ("LONDON, WEDNESDAY, Jcrxr 92, 1896.")
MASTHEAD = re.compile(r"(?i)\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|gazette)\b[^\n]{0,30}?"
                      r"(?<![\d£$])(1[89]\d\d)(?!\d)")
# "(Oxford, 1894)": a place or name with a year in parentheses
PLACE_YEAR_PAREN = re.compile(r"\(\s*[A-Z][a-z]+(?:[\s-][A-Z][a-z]+)?,\s*(1[89]\d\d)\s*\)")
# LoC receipt stamps anywhere in the record, OCR'd month tokens ("IAN 19 1905", "FLB 27 1899", "IKAY 29 1907") and
# day-first forms ("15 Ap 1907", "5 Je1907", "3 OCT 1905 / D.ofO") (v1.4.1 audit)
LOC_STAMP_OCR = re.compile(r"(?<![\w,])(?:[A-Z][A-Za-z0-9?]{1,3}\.?\s{0,3}[0-9IiSOolLBZf?|]{1,2}|[0-9]{1,2}\s{0,3}"
                           r"[A-Z][A-Za-z]{1,3}\.?)[,.]?\s{0,3}(189\d|190\d)(?!\d)")
# a month name followed by an OCR'd day ("October 2 1 St, 1892")
MONTH_OCR_DAY = re.compile(r"(?i)\b(?:" + _MONTH + r")\.?\s+[\dIlO][\dIlO ]{0,3}\s*(?:st|nd|rd|th)?\W{0,3}(1[89]\d\d)(?!\d)")
LOC_TAIL = 1500  # LoC deposit copies end with receipt stamps and binding marks; any later year there is one


EDITION = re.compile(r"(?i)everyman'?s\s+library|with\s+an?\s+introduction\s+by|edited,?\s+with\s+(?:\w+\s+){0,4}notes"
                     r"|\bnew\s+edition\b|\breprinted\b|(?-i:\bTHE\s+STUDIO\b|\bThe\s+Studio\b)")


def years_after(text: str, cutoff: int, head: bool = True, src: str | None = None,
                v2: bool = False) -> list[tuple[int, str, str]]:
    """(year, kind, context) for every date-context year after `cutoff` (Arabic up to 1999, Roman up to 2029).
    head=False skips the imprint-line rule (for single lines taken from the gate log). v2=True adds the v2 rules
    (copyright clauses, place/publisher imprints, rights reserved, LC call numbers, mastheads, place-year
    parentheses, the LoC tail) and requires a copyright/imprint context for Roman years from 2000 on."""
    out = []
    if v2:
        def ctx(m):
            return text[max(0, m.start() - 80):m.end() + 80]
        for rx, kind in ((COPYRIGHT_CLAUSE, "copyright_clause"), (RIGHTS_RESERVED, "rights_reserved"),
                         (MASTHEAD, "masthead"), (PLACE_YEAR_PAREN, "place_year_paren")):
            for m in rx.finditer(text):
                y = int(next(g for g in m.groups() if g))
                if cutoff < y <= 1999:
                    out.append((y, kind, ctx(m)))
        for m in IMPRINT_PLACE.finditer(text, 0, max(HEAD, 5000) if head else len(text)):
            y = int(m.group(1))
            if cutoff < y <= 1999:
                out.append((y, "imprint_place", m.group(0)[-200:]))
        for m in LC_CALL.finditer(text):
            for ym in _YEAR4.finditer(text, m.end(), m.end() + 200):
                if cutoff < int(ym.group(1)) <= 1999:
                    out.append((int(ym.group(1)), "lc_call_number", text[m.start():ym.end() + 20]))
        for m in MONTH_OCR_DAY.finditer(text):
            y = int(m.group(1))
            if cutoff < y <= 1999 and not _QUANTITY_AFTER.match(text, m.end()):
                out.append((y, "month_ocr_day", ctx(m)))
        if src == "loc":
            for m in LOC_STAMP_OCR.finditer(text):
                y = int(m.group(1))
                if cutoff < y <= 1909 and not _QUANTITY_AFTER.match(text, m.end()):
                    out.append((y, "loc_stamp_ocr", ctx(m)))
            t0 = max(0, len(text) - LOC_TAIL)
            for ym in _YEAR4.finditer(text, t0):
                if cutoff < int(ym.group(1)) <= 1999:
                    out.append((int(ym.group(1)), "loc_tail_mark", text[max(t0, ym.start() - 60):ym.end() + 20]))
    for m in DATE_YEAR.finditer(text):
        y = int(m.group(2))
        if not cutoff < y <= 1999 or _QUANTITY_AFTER.match(text, m.end()):
            continue
        if m.group(1) is None and y > CUTOFF["main1909"] and _CURRENCY_AFTER.match(text, m.end()):
            continue
        out.append((y, "date_context", text[max(0, m.start() - 80):m.end() + 80]))
    for m in IMPRINT_YEAR.finditer(text, 0, HEAD if head else 0):
        y = int(m.group(1))
        if cutoff < y <= 1999:
            out.append((y, "imprint_line", m.group(0)[-160:]))
    for m in ROMAN_YEAR.finditer(text):
        y = ROMAN_VALUE[m.group(1)]
        if v2 and y >= 2000 and not _ROMAN_CTX.search(text, max(0, m.start() - 60), m.start()):
            continue  # OCR "MMI" / "MMV" fragments (v1.4 audit: 223 of 228 Roman first-hits)
        if cutoff < y:
            out.append((y, "roman", text[max(0, m.start() - 80):m.end() + 80]))
    for m in WORDED_YEAR.finditer(text):
        y = _worded_value(m.group(1), m.group(2))
        if cutoff < y <= 2029:
            out.append((y, "worded", text[max(0, m.start() - 80):m.end() + 80]))
    return out


LOC_STAMP = re.compile(r"(?-i:\b(?:JAN|FEB|MAR|APR|MAY|JUNE?|JULY?|AUG|SEPT?|OCT|NOV|DEC)\b)\.?\s*\d{1,2},?\s*(1[89]\d\d)\b")


def loc_roman_ocr(text: str, rid: str, log: list | None) -> str:
    """LoC copyright-deposit scans: when a receipt stamp ("APR 22 1901") proves the copy existed by 1909, a Roman
    imprint after 1909 ("MCML" for MCMI) is OCR damage: its line is removed (logged) and the record is kept
    (director, loc:01031805). Stamps after the experiment cutoff still count in the year check."""
    stamps = [int(m.group(1)) for m in LOC_STAMP.finditer(text) if int(m.group(1)) <= CUTOFF["main1909"]]
    if not stamps or not ROMAN_YEAR.search(text):
        return text
    out = []
    for line in text.split("\n"):
        late = [m for m in ROMAN_YEAR.finditer(line) if ROMAN_VALUE[m.group(1)] > CUTOFF["main1909"]]
        if late:
            if log is not None:
                log.append({"id": rid, "experiment": "main1909", "check": "roman_year_ocr_line_removed",
                            "stamp_year": min(stamps), "roman": late[0].group(1), "ctx": line[:200]})
            continue
        out.append(line)
    return "\n".join(out)


def edition_check(text: str, cutoff: int) -> tuple[str, str] | None:
    """(marker, context) if the head has an edition marker but no edition year within the cutoff."""
    head = text[:HEAD]
    m = EDITION.search(head)
    if not m:
        return None
    ok = any(1450 <= int(y.group(1)) <= cutoff and not _QUANTITY_AFTER.match(head, y.end())
             for y in ANY_YEAR.finditer(head)) or any(ROMAN_VALUE[r.group(1)] <= cutoff and len(r.group(1)) >= 6
                                                      for r in ROMAN_YEAR.finditer(head))  # not "MD", "MDC"
    return None if ok else (m.group(0), head[max(0, m.start() - 100):m.end() + 100])


def _init(titles_path: str, gate_years_path: str | None = None) -> None:
    global _TITLES, _GATE_YEARS
    with open(titles_path) as fh:
        _TITLES = json.load(fh)
    if gate_years_path:
        with open(gate_years_path) as fh:
            _GATE_YEARS = json.load(fh)


def gate_log_years(gate_log_path: str) -> dict[str, list]:
    """Date-context years after 1890 in the lines an earlier gate pass removed, per record id: the year check must see
    the text as it was before any gate removed a line ("Published in 1912" drops the record, not just the line)."""
    out: dict[str, list] = defaultdict(list)
    with open(gate_log_path) as fh:
        for ln in fh:
            g = json.loads(ln)
            if g["action"] == "kept_whitelist" or g["id"].startswith("pg19:"):
                continue
            for y, kind, ctx in years_after(g["line"], CUTOFF["calib1890"], head=False):
                out[g["id"]].append([y, "earlier_gate_removed_line", ctx])
    return dict(out)


def check_record(r: dict, gate_log: list, date_log: list) -> tuple[dict | None, str | None]:
    """Return (record or None, main1909 drop reason). The record's text/experiments are updated in place.
    Year check on the text before this gate pass plus the lines earlier passes removed; edition check on the head."""
    rid, src = r["id"], r["id"].split(":", 1)[0]
    if src == "pg19":
        return None, "PG-19 removed (records dated by the original work, text from later editions)"
    exps = list(r["experiments"])
    earlier = [tuple(x) for x in _GATE_YEARS.get(rid, [])]
    for exp in ("main1909", "calib1890"):
        if exp not in exps:
            continue
        late = years_after(r["text"], CUTOFF[exp]) + [x for x in earlier if x[0] > CUTOFF[exp]]
        if late:
            date_log.append({"id": rid, "experiment": exp, "check": "year_after_cutoff", "n": len(late),
                             "first": {"year": late[0][0], "kind": late[0][1], "ctx": late[0][2]}})
            if exp == "main1909":
                return None, f"in-text year after 1909 ({late[0][1]})"
            exps.remove(exp)
    text, why = gate(r["text"], rid, gate_log)
    if why:
        return None, why.replace("modern-token gate", "modern-token gate re-run")
    r["text"] = text
    for exp in ("main1909", "calib1890"):
        if exp not in exps:
            continue
        ed = edition_check(text, CUTOFF[exp])
        if ed:
            date_log.append({"id": rid, "experiment": exp, "check": "edition_marker_without_date",
                             "marker": ed[0], "ctx": ed[1], "applied": src != "hmd"})
            if src == "hmd":
                continue
            if exp == "main1909":
                return None, "edition marker without an edition year <= 1909"
            exps.remove(exp)
    r["experiments"] = exps
    return r, None


def phase_a_shard(job: dict) -> str:
    out = job["out"]
    rec_f, meta_f = open(out + ".jsonl.part", "w"), open(out + ".meta.jsonl.part", "w")
    gate_f, date_f = open(out + ".gate.jsonl.part", "w"), open(out + ".date.jsonl.part", "w")
    with open(job["path"], "rb") as fh:
        fh.seek(job["range"][0])
        while fh.tell() < job["range"][1]:
            ln = fh.readline()
            if not ln:
                break
            r = json.loads(ln)
            exps0 = list(r["experiments"])
            gl, dl = [], []
            r2, why = check_record(r, gl, dl)
            for g in gl:
                gate_f.write(json.dumps({**g, "patch": job["new"]}, ensure_ascii=False) + "\n")
            for d in dl:
                date_f.write(json.dumps(d, ensure_ascii=False) + "\n")
            meta = {"id": r["id"], "kind": r["kind"], "exps0": exps0, "chars0": len(ln)}
            if r2 is None:
                meta["drop"] = why
            else:
                meta.update(exps=r2["experiments"], chars=len(r2["text"]), title=_pr.norm_title(_TITLES.get(r["id"], "")))
                rec_f.write(json.dumps(r2, ensure_ascii=False) + "\n")
            meta_f.write(json.dumps(meta, ensure_ascii=False) + "\n")
    for f in (rec_f, meta_f, gate_f, date_f):
        f.close()
    for suf in (".jsonl", ".meta.jsonl", ".gate.jsonl", ".date.jsonl"):
        os.replace(out + suf + ".part", out + suf)
    with open(out + ".done", "w") as fh:
        fh.write("ok\n")
    return out


def phase_a(base: str, new: str, workers: int) -> tuple[dict[str, list[str]], str]:
    import pandas as pd
    bdir = os.path.join(DATA, "build", base)
    wdir = os.path.join(DATA, "work", "patch", new)
    os.makedirs(wdir, exist_ok=True)
    titles_path = os.path.join(wdir, "titles.json")
    if not os.path.exists(titles_path):
        d = pd.read_parquet(os.path.join(bdir, "text_docs.parquet"), columns=["id", "title", "decision"])
        d = d[d.decision == "accept"]
        with open(titles_path + ".part", "w") as fh:
            json.dump(dict(zip(d.id, d.title.fillna(""))), fh)
        os.replace(titles_path + ".part", titles_path)
    with open(os.path.join(bdir, "manifest.json")) as fh:
        man = json.load(fh)["files"]
    shards, jobs = {}, []
    for f in TEXT:
        path = os.path.join(bdir, f)
        d = os.path.join(wdir, f"{f}@{man[f]['sha256'][:12]}.c{CODE_HASH}")
        os.makedirs(d, exist_ok=True)
        rf = os.path.join(d, "ranges.json")
        if not os.path.exists(rf):
            with open(rf + ".part", "w") as fh:
                json.dump(_pr.shard_ranges(path), fh)
            os.replace(rf + ".part", rf)
        with open(rf) as fh:
            ranges = json.load(fh)
        shards[f] = [os.path.join(d, f"{i:04d}") for i in range(len(ranges))]
        jobs += [{"path": path, "range": rg, "out": o, "new": new} for rg, o in zip(ranges, shards[f])]
    gy_path = os.path.join(wdir, f"gate_years.c{CODE_HASH}.json")
    if not os.path.exists(gy_path):
        with open(gy_path + ".part", "w") as fh:
            json.dump(gate_log_years(os.path.join(bdir, "audit_logs", "modern_gate.jsonl")), fh)
        os.replace(gy_path + ".part", gy_path)
    todo = [j for j in jobs if not os.path.exists(j["out"] + ".done")]
    print(f"phase A: {len(jobs)} shards, {len(todo)} to do", file=sys.stderr, flush=True)
    with Pool(workers, initializer=_init, initargs=(titles_path, gy_path)) as pool:
        for k, _ in enumerate(pool.imap_unordered(phase_a_shard, todo), 1):
            if k % 10 == 0 or k == len(todo):
                print(f"  {k}/{len(todo)}", file=sys.stderr, flush=True)
    return shards, titles_path


def _metas(shards: list[str]):
    for s in shards:
        with open(s + ".meta.jsonl") as fh:
            for ln in fh:
                yield json.loads(ln)


def cap_cut(train_metas: list[dict], exp: str, excluded: set[str]) -> tuple[dict[str, float], dict, set[str]]:
    """Per-title hash cut-offs for `exp` (general train text): keep a capped title's docs in ascending cap_hash order
    up to its share. Returns ({title: cut-off hash}, report, ids removed from exp)."""
    docs = [m for m in train_metas if "drop" not in m and exp in m["exps"] and m["kind"] == "general"
            and m["id"] not in excluded]
    by_title = Counter()
    for m in docs:
        by_title[m["title"] or m["id"]] += m["chars"]
    fr = _pr.cap_fractions(dict(by_title))
    total = sum(by_title.values())
    cuts, removed = {}, set()
    for t, f in fr.items():
        tdocs = sorted((_pr.cap_hash(m["id"]), m["id"], m["chars"]) for m in docs if (m["title"] or m["id"]) == t)
        target, cum, cut = f * by_title[t], 0, 0.0
        for h, rid, c in tdocs:
            if cum + c > target:
                cut = h
                break
            cum += c
        else:
            cut = 1.0
        cuts[t] = cut
        removed |= {rid for h, rid, c in tdocs if h >= cut}
    top = sorted(by_title.items(), key=lambda x: -x[1])[:8]
    rep = {"general_chars_before": total, "keep_fraction": {t: round(f, 4) for t, f in fr.items()},
           "hash_cutoff": {t: round(c, 6) for t, c in cuts.items()},
           "top_titles_before": [{"title": t, "share": round(c / total, 4)} for t, c in top]}
    return cuts, rep, removed


def phase_b(base: str, new: str, shards: dict[str, list[str]]) -> dict:
    import pandas as pd
    bdir, ndir = (os.path.join(DATA, "build", v) for v in (base, new))
    os.makedirs(os.path.join(ndir, "audit_logs"), exist_ok=True)
    os.makedirs(os.path.join(ndir, "eval_only"), exist_ok=True)
    # unchanged files: scores, references, works, score stats, scrub log
    for f in ("train.jsonl", "val.jsonl", "test.jsonl", "works.parquet", "scores_stats.json",
              "eval_only/reference_post1911.jsonl", "audit_logs/removed_spans.jsonl"):
        shutil.copy2(os.path.join(bdir, f), os.path.join(ndir, f))
    train_metas = list(_metas(shards["text_train.jsonl"]))
    val_metas = list(_metas(shards["text_val.jsonl"]))
    # per-title cap, main1909 first; calib1890 on what main keeps
    cuts, caprep, removed = {}, {}, {}
    cuts["main1909"], caprep["main1909"], removed["main1909"] = cap_cut(train_metas, "main1909", set())
    cuts["calib1890"], caprep["calib1890"], removed["calib1890"] = cap_cut(train_metas, "calib1890",
                                                                           removed["main1909"])
    rep = {"kind": "filter_patch", "base": base, "new": new, "cap": 0.05, "cap_target": 0.049,
           "cap_unit": "characters of kind=general text per experiment", "cap_detail": caprep,
           "doc_drops": Counter(), "calib_removals": Counter(), "cap_actions": Counter(),
           "date_checks": Counter(), "pg19_removed": Counter(), "modern_gate_rerun": Counter()}
    stats, chars, final = Counter(), Counter(), defaultdict(Counter)
    actions_path = os.path.join(ndir, "audit_logs", "doc_actions.jsonl")
    shutil.copy2(os.path.join(bdir, "audit_logs", "doc_actions.jsonl"), actions_path)
    gate_path = os.path.join(ndir, "audit_logs", "modern_gate.jsonl")
    shutil.copy2(os.path.join(bdir, "audit_logs", "modern_gate.jsonl"), gate_path)
    drop_reason = {}
    with open(actions_path, "a") as actions, open(gate_path, "a") as gatelog, \
            open(os.path.join(ndir, "audit_logs", "date_checks.jsonl"), "w") as datelog:
        for f in TEXT:
            sp = "val" if f == "text_val.jsonl" else "train"
            with open(os.path.join(ndir, f) + ".part", "w") as out:
                for s in shards[f]:
                    with open(s + ".gate.jsonl") as fh:
                        for gl in fh:
                            g = json.loads(gl)
                            gatelog.write(gl)
                            key = g.get("rule") or g["token"].lower()
                            if re.fullmatch(r"(?:19|20)\d\d", key):
                                key = "year 1910-2029"
                            rep["modern_gate_rerun"][f"{g['action']}|{SRC[g['id'].split(':', 1)[0]]}|{key}"] += 1
                    with open(s + ".date.jsonl") as fh:
                        for dl in fh:
                            datelog.write(dl)
                            d = json.loads(dl)
                            rep["date_checks"][f"{d['experiment']}|{d['check']}|{SRC[d['id'].split(':', 1)[0]]}"
                                               f"{'' if d.get('applied', True) else '|counted_only'}"] += 1
                    for m in _metas([s]):
                        src = SRC[m["id"].split(":", 1)[0]]
                        if "drop" in m:
                            drop_reason[m["id"]] = m["drop"]
                            actions.write(json.dumps({"id": m["id"], "action": "drop", "reason": m["drop"],
                                                      "patch": new}) + "\n")
                            key = "PG-19 removed" if src == "pg19" else m["drop"]
                            rep["doc_drops"][f"{sp}|{key}"] += 1
                            if src == "pg19":
                                for e in m["exps0"]:
                                    rep["pg19_removed"][f"{sp}:{m['kind']}:{e}:docs"] += 1
                            stats[f"{sp}:dropped_docs"] += 1
                            continue
                        if "calib1890" in m["exps0"] and "calib1890" not in m["exps"]:
                            rep["calib_removals"][f"{sp}|{src}"] += 1
                            actions.write(json.dumps({"id": m["id"], "action": "remove_calib1890",
                                                      "reason": "in-text year or edition check", "patch": new}) + "\n")
                    with open(s + ".jsonl") as fh:
                        for ln in fh:
                            r = json.loads(ln)
                            rid, t = r["id"], None
                            exps = r["experiments"]
                            if r["kind"] == "general":
                                t = _pr.norm_title(_TITLES.get(rid, "")) or rid
                                for e in ("main1909", "calib1890"):
                                    if e in exps and t in cuts[e] and _pr.cap_hash(rid) >= cuts[e][t]:
                                        if e == "main1909":
                                            exps = []
                                        else:
                                            exps = [x for x in exps if x != e]
                                        act = "cap_drop" if e == "main1909" else "cap_remove_calib1890"
                                        actions.write(json.dumps({"id": rid, "action": act, "title": t,
                                                                  "patch": new}) + "\n")
                                        rep["cap_actions"][f"{sp}|{act}"] += 1
                                        if not exps:
                                            break
                            if "main1909" not in exps:
                                stats[f"{sp}:cap_drop"] += 1
                                continue
                            if exps != r["experiments"]:
                                r["experiments"] = exps
                                ln = json.dumps(r, ensure_ascii=False) + "\n"
                            out.write(ln)
                            stats[f"{sp}:{r['kind']}"] += 1
                            for e in exps:
                                chars[f"{sp}:{r['kind']}:{e}"] += len(r["text"])
                                if sp == "train" and r["kind"] == "general":
                                    final[e][t] += len(r["text"])
            os.replace(os.path.join(ndir, f) + ".part", os.path.join(ndir, f))
    rep["final_shares"] = {}
    for e, c in final.items():
        tot = sum(c.values())
        top = c.most_common(8)
        rep["final_shares"][e] = {"general_chars": tot, "max_share": round(top[0][1] / tot, 4),
                                  "top": [{"title": t, "share": round(v / tot, 4)} for t, v in top]}
    rep["text_records"], rep["text_chars"] = dict(stats), dict(chars)
    rep["remaining_tokens_chars_div_4"] = {f"{k.split(':')[1]}:{k.split(':')[2]}": v // 4 for k, v in chars.items()
                                           if k.startswith("train:")}
    rep["music_prose_flag"] = {e: (chars.get(f"train:music_prose:{e}", 0) // 4) < MUSIC_PROSE_MIN_TOKENS
                               for e in CUTOFF}
    with open(os.path.join(bdir, "manifest.json")) as fh:
        bman = json.load(fh)["files"]
    rep["scores_identical_to_base"] = {
        f: _sha(os.path.join(ndir, f)) == bman[f]["sha256"]
        for f in ("train.jsonl", "val.jsonl", "test.jsonl", "eval_only/reference_post1911.jsonl")}
    for k in ("doc_drops", "calib_removals", "cap_actions", "date_checks", "pg19_removed", "modern_gate_rerun"):
        rep[k] = dict(rep[k])
    # text stats (manifest reads the patch block), text_docs.parquet marks
    with open(os.path.join(bdir, "text_stats.json")) as fh:
        ts = json.load(fh)
    ts["v1_2_patch"] = {"base": base, "new": new, "text_records": rep["text_records"], "text_chars": rep["text_chars"]}
    ts.setdefault("filter_patches", []).append({"base": base, "new": new})
    with open(os.path.join(ndir, "text_stats.json"), "w") as fh:
        json.dump(ts, fh, indent=1, default=str)
    d = pd.read_parquet(os.path.join(bdir, "text_docs.parquet"))
    hit = d.id.isin(drop_reason.keys()) & (d.decision == "accept")
    d.loc[hit, "decision"] = "reject"
    d.loc[hit, "reason"] = d.loc[hit, "id"].map(drop_reason)
    d.to_parquet(os.path.join(ndir, "text_docs.parquet"), index=False)
    with open(os.path.join(ndir, "patch_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)
    return rep


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    global _TITLES
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--workers", type=int, default=14)
    a = ap.parse_args()
    shards, titles_path = phase_a(a.base, a.new, a.workers)
    with open(titles_path) as fh:
        _TITLES = json.load(fh)
    rep = phase_b(a.base, a.new, shards)
    print(json.dumps({k: rep[k] for k in ("doc_drops", "calib_removals", "cap_actions", "text_records",
                                          "remaining_tokens_chars_div_4", "music_prose_flag",
                                          "scores_identical_to_base")}, indent=1))


_TITLES: dict = {}
_GATE_YEARS: dict = {}

if __name__ == "__main__":
    main()
