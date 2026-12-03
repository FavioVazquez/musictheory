"""Build the text part of a corpus version (pre-1910 English prose, CC0 / public domain only).

    uv run python -m mtdata.build_text --version v1 [--sources hmd,blbooks,loc,pg19,ia_music] [--workers 28]
    uv run python -m mtdata.build_text --version v1 --assemble     # concatenate shards -> text_*.jsonl

Per input shard a worker writes data/work/text/<version>/<source>/<shard>.jsonl (accepted records) and
<shard>.docs.parquet (every document with its decision). --assemble dedups exactly (normalized-text hash), splits
0.5% to val by id hash, writes data/build/<version>/text_train.jsonl, text_val.jsonl, text_docs.parquet and
text_stats.json.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed

from . import dates
from .textfilter import check, strip_gutenberg

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(DATA, "raw")
VAL_FRACTION = 0.005

LICENSES = {
    "hmd": "CC0 1.0 (biglam/hmd_newspapers)",
    "blbooks": "CC0 / Public Domain Mark (TheBritishLibrary/blbooks)",
    "loc": "CC0 1.0 (storytracer/LoC-PD-Books)",
    "pg19": "Public domain texts (Project Gutenberg via emozilla/pg19, Apache-2.0 packaging)",
    "ia_music": "Public domain (published on or before 1909; Internet Archive OCR)",
}
SOURCE_NAMES = {
    "hmd": "biglam/hmd_newspapers", "blbooks": "TheBritishLibrary/blbooks", "loc": "storytracer/LoC-PD-Books",
    "pg19": "emozilla/pg19", "ia_music": "archive.org/music-books-1700-1909",
}


def shards(source: str) -> list[str]:
    pats = {
        "hmd": "hf/hmd_newspapers/data/*.parquet", "blbooks": "hf/blbooks/1500_1899/*.parquet",
        "loc": "hf/loc_pd_books/data/*.parquet", "pg19": "hf/pg19/data/*.parquet",
    }
    if source == "ia_music":
        files = sorted(glob.glob(os.path.join(RAW, "ia/music/txt/*.txt")))
        return [f"ia_music:{i}" for i in range(0, len(files), 200)]
    return sorted(glob.glob(os.path.join(RAW, pats[source])))


# ------------------------------------------------------------------------------------------ source adapters
# each yields (doc_id, title, year, year_source, text, extra_reject_reason or None)


def iter_hmd(path):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    base = os.path.basename(path).split("-of-")[0]
    for bi, batch in enumerate(pf.iter_batches(batch_size=4096, columns=["title", "date", "ocr_quality_mean",
                                                                         "word_count", "text"])):
        d = batch.to_pydict()
        for i in range(len(d["text"])):
            dt = d["date"][i]
            year = dt.year if dt is not None else None
            ocr = d["ocr_quality_mean"][i]
            rej = "low provider OCR score" if (ocr is not None and ocr < 0.6) else None
            if (d["word_count"][i] or 0) < 60:
                rej = "too short"
            yield (f"hmd:{base}:{bi}:{i}", d["title"][i] or "", year, "hmd:date", d["text"][i] or "", rej)


def iter_blbooks(path):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    cur, pages, meta = None, [], None

    def flush():
        if cur is None:
            return None
        title, raw_date, lang, ocr = meta
        ys = dates.years_in(raw_date)
        year = max(ys) if ys else None
        rej = None
        if lang != "English":
            rej = f"language {lang}"
        elif ocr is not None and ocr < 0.6:
            rej = "low provider OCR score"
        return (f"blbooks:{cur}", title or "", year, "blbooks:raw_date(max year)", "\n\n".join(pages), rej)

    for batch in pf.iter_batches(batch_size=8192, columns=["record_id", "raw_date", "title", "text", "pg",
                                                           "mean_wc_ocr", "Language_1", "empty_pg"]):
        d = batch.to_pydict()
        for i in range(len(d["record_id"])):
            rid = d["record_id"][i]
            if rid != cur:
                out = flush()
                if out:
                    yield out
                cur, pages = rid, []
                meta = [d["title"][i], d["raw_date"][i], d["Language_1"][i], None]
                ocrs = []
            if not d["empty_pg"][i] and d["text"][i]:
                pages.append(d["text"][i])
            if d["mean_wc_ocr"][i] is not None:
                ocrs.append(d["mean_wc_ocr"][i])
                meta[3] = sum(ocrs) / len(ocrs)
    out = flush()
    if out:
        yield out


def lccn_year(lccn: str | None) -> int | None:
    """Year in which the LoC control number was assigned (cataloguing): letters prefix, then 2 (or 4) digit year.
    98/99 without a 'tmp' prefix are 1898/1899; everything else is 19yy, or a 4-digit year (2001+)."""
    m = re.match(r"^\s*([a-z]*)\s*(\d+)", (lccn or "").lower())
    if not m:
        return None
    pre, digits = m.groups()
    if len(digits) >= 10 and digits[:2] == "20":
        return int(digits[:4])
    yy = int(digits[:2])
    if yy >= 98 and pre != "tmp":
        return 1800 + yy
    return 1900 + yy


def iter_loc(path):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=256, columns=["lccn", "title", "year", "filename", "text"]):
        d = batch.to_pydict()
        for i in range(len(d["text"])):
            cy = lccn_year(d["lccn"][i])
            # audit 2026-11-21: half the accepted LoC books were catalogued after 1909 and some were later printings
            # (publisher ads for 1910s-20s series, 1920 events); a card number after 1909 means "possibly a later
            # edition", so it is rejected (text is abundant; a wrongly kept edition is a leak)
            rej = None if (cy is not None and cy <= 1909) else f"LoC catalogued {cy} (after 1909 or unknown)"
            yield (f"loc:{d['lccn'][i] or d['filename'][i]}", d["title"][i] or "", d["year"][i], "loc:year",
                   d["text"][i] or "", rej)


def iter_pg19(path):
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(batch_size=64, columns=["short_book_title", "publication_date", "url", "text"]):
        d = batch.to_pydict()
        for i in range(len(d["text"])):
            url = d["url"][i] or ""
            pgid = url.rstrip("/").split("/")[-1]
            text = strip_gutenberg(d["text"][i] or "")
            text = "\n".join(ln for ln in text.split("\n")
                             if not re.search(r"(?i)gutenberg|etext|e-text|world library|^\s*produced by", ln))
            yield (f"pg19:{pgid}", d["short_book_title"][i] or "", d["publication_date"][i],
                   "pg19:publication_date", text, None)


_ID_YEAR = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-2]\d)(?!\d)")


def iter_ia_music(spec):
    start = int(spec.split(":")[1])
    files = sorted(glob.glob(os.path.join(RAW, "ia/music/txt/*.txt")))[start:start + 200]
    for f in files:
        ident = os.path.basename(f)[:-4]
        mpath = os.path.join(RAW, "ia/music/meta", ident + ".json")
        try:
            with open(mpath) as fh:
                md = json.load(fh).get("metadata", {})
        except Exception:  # noqa: BLE001
            md = {}
        title = md.get("title") or ""
        if isinstance(title, list):
            title = " ".join(title)
        dstr = " ".join(str(md.get(k) or "") for k in ("date", "year"))
        year = dates.latest_year(dstr)
        rej = None
        lang = str(md.get("language") or "").lower()
        if lang and not re.search(r"eng", lang):
            rej = f"language {lang}"
        idy = [int(y) for y in _ID_YEAR.findall(ident)]
        if idy and max(idy) > dates.CUTOFFS["main1909"]:
            rej = "identifier carries a post-1909 year"
        if re.search(r"0000|^isbn_", ident):
            rej = "modern-book identifier pattern"
        with open(f, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
        pubs = " ".join(map(str, md.get("publisher", []) if isinstance(md.get("publisher"), list)
                            else [md.get("publisher") or ""]))
        if re.search(r"(?i)dover|kessinger|forgotten books|nabu|bibliolife|da capo|scholarly press|ams press", pubs):
            rej = "modern reprint publisher"
        if re.search(r"(?i)\[music\]|\bscore\b", title) or re.search(
                r"(?i)schirmer'?s library|library of musical classics|\bpieces for (?:the )?piano|well-tempered clavier"
                r"|\bsonatas? for (?:the )?piano", title + " " + text[:3000]):
            rej = "notated music (score edition), not prose"
        yield (f"ia:{ident}", title, year, "ia:metadata date", text, rej)


ITERS = {"hmd": iter_hmd, "blbooks": iter_blbooks, "loc": iter_loc, "pg19": iter_pg19, "ia_music": iter_ia_music}
MIN_QUALITY = {"ia_music": 0.65}
HEAD_YEAR_SOURCES = {"ia_music", "pg19"}


def run_shard(job: tuple[str, str, str]) -> dict:
    source, spec, out_dir = job
    import pandas as pd
    name = os.path.basename(spec).replace(".parquet", "").replace(":", "_")
    os.makedirs(os.path.join(out_dir, source), exist_ok=True)
    jpath = os.path.join(out_dir, source, name + ".jsonl")
    dpath = os.path.join(out_dir, source, name + ".docs.parquet")
    if os.path.exists(dpath):
        return {"source": source, "shard": name, "cached": True}
    docs, n_ok = [], 0
    with open(jpath + ".part", "w") as out:
        for did, title, year, ysrc, text, rej in ITERS[source](spec):
            info = {}
            reason = rej
            if source in HEAD_YEAR_SOURCES and year:
                # metadata years of these sources are noisy (IA) or give the original work (PG19 translations): a
                # later year (<= 1909) on the title-page area wins, which only ever moves a document later
                head = text[: max(6000, len(text) // 30)]
                later = [y for y in dates.years_in(head) if year < y <= dates.CUTOFFS["main1909"]]
                if later:
                    year, ysrc = max(later), ysrc + "+title-page year"
            if reason is None:
                reason, info = check(text, year=year, title=title, min_quality=MIN_QUALITY.get(source, 0.75),
                                     strict_dates=source != "hmd")
            if reason is None and source == "ia_music" and info["kind"] != "music_prose" and info["music_density"] < 4:
                reason = "not music prose (low music-term density)"
            if reason is None and source == "ia_music":
                info["kind"] = "music_prose"
            docs.append({"id": did, "source": source, "title": title[:300], "year": year, "chars_in": len(text),
                         "decision": "accept" if reason is None else "reject", "reason": reason or "",
                         "chars": len(info.get("text", "")), "kind": info.get("kind"),
                         "tags": ",".join(info.get("tags", [])), "quality": info.get("quality"),
                         "canary": info.get("canary"), "music_density": info.get("music_density")})
            if reason is None:
                n_ok += 1
                out.write(json.dumps({"id": did, "source": SOURCE_NAMES[source], "year": year, "year_source": ysrc,
                                      "license": LICENSES[source], "kind": info["kind"], "tags": info["tags"],
                                      "experiments": info["experiments"], "text": info["text"]},
                                     ensure_ascii=False) + "\n")
    os.replace(jpath + ".part", jpath)
    pd.DataFrame(docs).to_parquet(dpath, index=False)
    return {"source": source, "shard": name, "docs": len(docs), "accepted": n_ok}


def _norm_hash(text: str) -> str:
    t = re.sub(r"[^a-z]+", "", text[:20000].lower())
    return hashlib.sha1(t.encode()).hexdigest()


def source_dir(base: str, source: str) -> str:
    return os.path.join(base, f"{source}@{filter_version(source)}")


# assembly-time scrub (audit 2026-11-21): residue the line filter missed. Deterministic and logged in text_stats;
# kept out of the per-source filter hash so existing shards stay valid.
_SCRUB_LINE = re.compile(
    r"(?i)thomson\s*park\s*dr|cranberry\s*tow|779-?2111|preservation\s*technolog|preservationtechnolog|"
    r"leader\s+in\s+(?:paper|collections)\s+preserv|bookkeeper\s+process|neutraliz\w*\s+agent|magnesium\s+oxide|"
    r"produced\s+from\s+images\s+generously|obvious\s+typographical\s+errors|cover\s+image\s+was\s+created\s+by\s+the"
    r"|placed\s+in\s+the\s+public\s+domain|transcriber'?s?\s+notes?|online\s+distributed\s+proofread")
_SCRUB_BLOCK = re.compile(r"\[\s*transcriber'?s?\s+notes?[^\]]{0,6000}\]", re.I)
# re-audit 2026-11-21: OCR-garbled LoC stamps ("111 Thomson Park Dnve", "Bækkeeper", "TrealmenfDate"), UC Berkeley
# circulation stamps, CIHM microfiche notes. Short lines that match are dropped; in long lines only the match goes.
_SCRUB_LINE2 = re.compile(
    r"(?i)thomson\s*p[a-z]{1,3}\b|thomson\s*f-|1\s*1\s*1\s+thomson|cranb\w*\s*(?:tw|town)|pa\.?\s*1\s*6\s*0\s*6\s*6"
    r"|[(<]\s*7\d\d\s*\)\s*7\d\d|\b77[39]\s*-\s*2[\d\s]{2,5}|deacidi\w*|b\W?\w{0,2}k+\w?e+[ep]\w{0,3}\s*process"
    r"|keeper\s+process|bb\w?k+e+[ep]\w*|trea[a-z]{0,2}m[ae]n\w{0,2}\s*[bd]ate|neutral\w*\s*age|preserv\w*\s*techn"
    r"|\w*technolo[a-z]{0,3}ies|world\s+leader|paper\s+preserv|leader\s+in\s+paper"
    r"|renewals?\s+and\s+recharges|due\s+as\s+stamped|stamped\s+below|u\.?\s*c\.?\s*berkeley|berkeley\s+librar"
    r"|books\s+may\s+be\s+recalled|month\s+loan|richmond\s+field\s+station|music\s+library\s+university\s+of\s+cal"
    r"|library\s+of\s+the\s+university\s+of\s+california|this\s+book\s+is\s+due|date\s+due\b|last\s+date\s+stamped"
    r"|l'in\w*\s+a\s+microfilm|institute\s+has\s+attempted\s+to\s+obtain|filmed\s+at\s+the\s+reduction"
    r"|commentaires\s+suppl|historical\s+microreproduction|microreproductions\s+historiques|ce\s+document\s+est\s+film")
# BL preservation-microfilm stamp, removed as spans (BL pages may be one long line):
# "PRESERVATION SERVICE SHELFMARK ... THIS BOOK HAS BEEN MICROFILMED (199x) ... MICROFILM NO SEE ESTC"
_SCRUB_SPAN = re.compile(
    r"(?i)(?:preserv\w*\s+)?s\w{4,7}\s*-?\S{0,3}\s*shelf\s*m\s*ark\S*"
    r"|this\s+book\s+has\s+been\s+microf\w*\s*[\(\{]?[^\)\}\n]{0,14}[\)\}]?"
    r"|\bmicrof\w{0,6}\s+n[o0]\b\.?\s*\S*(?:\s+see\s+\S+)?|shelf\s*m\s*ark\S*")
# Project Gutenberg production/transcriber notes, removed as paragraphs (pg19 only; they break across lines)
_PG_PARA = re.compile(
    r"(?i)produced\s+from\s+(?:scanned\s+)?images|generously\s+made\s+available|made\s+available\s+by\s+(?:the\s+)?"
    r"(?:internet|google|hathi|bibliot|canadian|university|library|libraries|digital|kentuckiana|state|florida|cornell"
    r"|home|core|gallica|project|american|wright|early|national\s+library)"
    r"|e-?mail|[\w.-]+@[\w-]+\.[a-z]{2,}|-h\.htm|\.(?:htm|html|zip|pdf|txt)\b|\bhtml\b|https?:|www\."
    r"|digital\s+library|historical\s+literature\s+in\s+agriculture|home\s+economics\s+archive|palmm\s+project"
    r"|internet\s+archive|gallica|\bbnf\b|\bpgdp\b|distributed\s+proofread|transcriber'?s?'?\s+notes?"
    r"|transcriber'?s?\s+(?:corrections?|comments?|changes)|(?:created|added|made|supplied|inserted|corrected|placed)"
    r"\s+by\s+the\s+transcriber|the\s+transcriber\s+(?:has|have)\s+(?:added|corrected|made|created|changed|retained"
    r"|inserted|silently|moved|placed|standardi)|transcribed\s+from\s+the\s+.{0,60}?edition\s+by"
    r"|images\s+of\s+the\s+original\s+pages|text\s+(?:enclosed|surrounded)\s+(?:by|in|between)"
    r"|(?:denoted|indicated|represented|shown|marked|enclosed)\s+(?:by|with|in|between)\s+_?(?:underscores|equals|tildes"
    r"|plus\s+signs|asterisks)|italic\s+text|text\s+in\s+italics?\s+(?:is|has)|original\s+illustrations?\b"
    r"|corrections\s+in\s+the\s+errata|errata\s+(?:section|list)\s+(?:below|above)|\[tn\]"
    r"|(?:minor|obvious|several|the\s+following|a\s+number\s+of|a\s+few)\s+(?:\w+\s+){0,3}?typographical\s+errors"
    r"\s+(?:\w+\s+){0,4}?(?:corrected|fixed|maintained|retained|changed|left|preserved|listed|marked)"
    r"|typographical\s+errors\s+(?:corrected|fixed|maintained)|corrected\s+without\s+note"
    r"|spellings?\s+(?:\w+\s+){0,3}?(?:have|has)\s+been\s+(?:retained|preserved|left|kept|maintained)"
    r"|spellings?\s+(?:remain|retained)\s+as|hyphenation\s+(?:has\s+been|was)\s+(?:standardi|made|regulari)"
    r"|original\s+illustrations|carets?\s+\(\^\)|author'?s\s+original\s+intent|original\s+document\s+have\s+been"
    r"|denotes\s+greek\s+transliteration|in\s+this\s+version\s+of\s+(?:this|the)\s+book|this\s+e-?(?:book|text)"
    r"|e-?text\s+(?:was|has)|html\s+version|text\s+file|project\s+gutenberg|gutenberg\s+(?:etext|ebook|literary)"
    r"|typographical\s+errors\s+(?:\S+\s+){0,3}?(?:corrected|fixed|repaired|changed|maintained|silently)"
    r"|(?:hyphenation|punctuation|spelling)\s+(?:\S+\s+){0,2}?(?:has|have)\s+been\s+(?:standardi|made|regulari|repaired"
    r"|normali|retained|silently|harmoni|corrected)|inconsistent\s+hyphenation|printer'?s?\s+errors\s+have\s+been"
    r"|greek\s+transliteration|ambiguous\s+hyphens|uncaptioned|characters\s+that\s+could\s+not\s+be"
    r"|not\s+available\s+in\s+this\s+file|microreproduction|canadian\s+institute\s+for\s+historical|\(chla\)"
    r"|mann\s+library|kentuckiana|state\s+university\s+system|board\s+of\s+education,\s+division")
# a leftover fragment of a PG credit line at the very start (its first half was dropped by the shard filter)
_PG_HEAD_FRAG = re.compile(r"(?i)available|librar|universit|institute|archive|cornell|nationale|board\s+of\s+education")
# modern tokens (any source): e-mail, addresses, file names, URLs (re-audit of v1.2, 2026-11-21)
_MODERN = re.compile(r"(?i)\be-?mail\b|[\w.-]+@[\w-]+\.[a-z]{2,}\b|-h\.htm|\.(?:htm|html|zip|pdf)\b|\bhtml\b|https?://"
                     r"|\bwww\.|\bweb\s?site\b|\bpdf\b")
# British Library conservation form ("Binding Ref No ... Chemical Treatment Fumigation Deacidification Lamination")
_BL_FORM = re.compile(r"(?i)binding\s+re[fs]\.?\s+no\.?|chemical\s+treatment|fumigation|deacidification|lamination"
                      r"|conservation\s+(?:form|record|treatment)")
_PG_CORR = re.compile(r"(?i)changed\s+to|replaced\s+(?:with|by)|should\s+read|\btn-\d|^[\s|+\-=*]*$|page\s+error"
                      r"|^\s*\|?\s*(?:page|p\.)\s*[\dxivlc]+")


_PG_TN_INLINE = re.compile(r"\[TN-?\d+\]")


def _log(log, rule, m_or_text, span):
    if log is not None:
        match = m_or_text.group(0) if hasattr(m_or_text, "group") else m_or_text
        log.append({"rule": rule, "match": match[:120], "span": span[:600]})


def _scrub_pg(text: str, log: list | None = None) -> tuple[str, int]:
    for mm in _PG_TN_INLINE.finditer(text):
        _log(log, "pg_tn_inline_marker", mm, text[max(0, mm.start() - 40):mm.end() + 40])
    text = _PG_TN_INLINE.sub("", text)
    paras = re.split(r"(\n\s*\n)", text)
    out, n, in_tn = [], 0, False
    for i in range(0, len(paras), 2):
        p, sep = paras[i], (paras[i + 1] if i + 1 < len(paras) else "")
        head_frag = (not out and len(p.strip()) < 300 and _PG_HEAD_FRAG.search(p)
                     and (p.strip()[:1].islower() or p.strip().endswith(")")))
        lines = [ln for ln in p.split("\n") if ln.strip()]
        boxed = len(lines) >= 3 and sum(ln.lstrip()[:1] in "|+" for ln in lines) >= 0.8 * len(lines)
        edge = i < 12 or i >= len(paras) - 12
        limit = 30000 if boxed else (8000 if edge else 2000)
        m = None if head_frag else (_PG_PARA.search(p) if len(p) < limit else None)
        if head_frag or m:
            n, in_tn = n + 1, True
            _log(log, "pg_head_fragment" if head_frag else "pg_note_paragraph", m or "", p)
            continue
        if in_tn and p.strip() and all(_PG_CORR.search(ln) for ln in p.split("\n") if ln.strip()):
            n += 1
            _log(log, "pg_corrections_list", "", p)
            continue
        if p.strip():
            in_tn = False
        out.append(p + sep)
    return "".join(out), n


def scrub(text: str, source: str = "", log: list | None = None) -> tuple[str, int]:
    """Remove digitisation residue; returns (text, 1 if anything was removed else 0). With `log`, every removed span
    is appended as {"rule", "match", "span"} (precision/recall review by the leakage-auditor)."""
    t = _scrub_pg(text, log)[0] if source == "pg19" else text
    if log is not None:
        for m in _SCRUB_BLOCK.finditer(t):
            _log(log, "transcriber_block", m, m.group(0))
    t = _SCRUB_BLOCK.sub("", t)
    if source == "blbooks":
        for rx, rule in ((_SCRUB_SPAN, "bl_microfilm_span"), (_BL_FORM, "bl_conservation_form")):
            if log is not None:
                for m in rx.finditer(t):
                    _log(log, rule, m, t[max(0, m.start() - 40):m.end() + 40])
            t = rx.sub("", t)
    line2 = source in ("loc", "ia_music")
    kept = []
    for ln in t.split("\n"):
        m = _SCRUB_LINE.search(ln)
        if m:
            _log(log, "boiler_line", m, ln)
            continue
        m = _MODERN.search(ln)
        if m:
            if len(ln) <= 300:
                _log(log, "modern_token_line", m, ln)
                continue
            for mm in _MODERN.finditer(ln):
                _log(log, "modern_token_in_long_line", mm, ln[max(0, mm.start() - 60):mm.end() + 60])
            ln = _MODERN.sub("", ln)
        m = _SCRUB_LINE2.search(ln) if line2 else None
        if m:
            if len(ln) <= 300:
                _log(log, "stamp_line", m, ln)
                continue
            for mm in _SCRUB_LINE2.finditer(ln):
                _log(log, "stamp_in_long_line", mm, ln[max(0, mm.start() - 60):mm.end() + 60])
            ln = _SCRUB_LINE2.sub("", ln)
        kept.append(ln)
    t = "\n".join(kept)
    return t, int(t != text)


def lccn_late_serial(rec_id: str) -> bool:
    """LoC ids '98xxxxxx'/'99xxxxxx' with a serial >= 100000 are 1998/1999 card numbers, not 1898/1899."""
    m = re.match(r"^loc:(9[89])(\d+)$", rec_id)
    return bool(m) and int(m.group(2)) >= 100000


def assemble(version: str, base: str) -> None:
    dirs = {src: os.path.join(source_dir(base, src), src) for src in SOURCE_NAMES}
    for src, d in dirs.items():
        if not glob.glob(os.path.join(d, "*.docs.parquet")):
            raise SystemExit(f"no shards for {src} at the current filter version ({d}); run the shard step first")
    import pandas as pd
    out_dir = os.path.join(DATA, "build", version)
    os.makedirs(out_dir, exist_ok=True)
    import pandas as pd
    from .textfilter import MUSIC_TITLE
    docs_all = pd.concat([pd.read_parquet(p, columns=["id", "title", "music_density", "decision"])
                          for d in dirs.values() for p in glob.glob(os.path.join(d, "*.docs.parquet"))],
                         ignore_index=True)
    acc_docs = docs_all[docs_all.decision == "accept"]
    # same rule as textfilter.check (title names music and density >= 2), applied here so shards built before the
    # threshold change get the same labels without re-filtering
    music_ids = set(acc_docs[acc_docs.title.fillna("").str.contains(MUSIC_TITLE) &
                             (acc_docs.music_density.fillna(0) >= 2)].id)
    seen: set[str] = set()
    stats = Counter()
    chars = Counter()
    order = ["ia_music", "pg19", "loc", "blbooks", "hmd"]  # earlier sources win exact duplicates
    with open(os.path.join(out_dir, "text_train.jsonl"), "w") as tr, \
            open(os.path.join(out_dir, "text_val.jsonl"), "w") as va:
        for src in order:
            for jp in sorted(glob.glob(os.path.join(dirs[src], "*.jsonl"))):
                with open(jp) as fh:
                    for ln in fh:
                        r = json.loads(ln)
                        if lccn_late_serial(r["id"]):
                            stats["loc:lccn_1998_1999_rejected"] += 1
                            continue
                        changed = False
                        new_text, n_scrub = scrub(r["text"], src)
                        if n_scrub:
                            stats[f"{src}:scrubbed_docs"] += 1
                            r["text"], changed = new_text, True
                        if r["id"] in music_ids and r["kind"] != "music_prose":
                            r["kind"], changed = "music_prose", True
                        if changed:
                            ln = json.dumps(r, ensure_ascii=False) + "\n"
                        h = _norm_hash(r["text"])
                        if h in seen:
                            stats[f"{src}:duplicate"] += 1
                            continue
                        seen.add(h)
                        hv = int(hashlib.sha1(("split\0" + r["id"]).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
                        sp = "val" if hv < VAL_FRACTION else "train"
                        (va if sp == "val" else tr).write(ln)
                        key = f"{sp}:{r['kind']}"
                        stats[key] += 1
                        chars[key] += len(r["text"])
                        for e in r["experiments"]:
                            chars[f"{sp}:{r['kind']}:{e}"] += len(r["text"])
                        chars[f"source:{src}:{r['kind']}"] += len(r["text"])
                        decade = (r["year"] // 10) * 10 if r["year"] else None
                        chars[f"decade:{decade}"] += len(r["text"])
    docs = pd.concat([pd.read_parquet(p) for d in dirs.values() for p in glob.glob(os.path.join(d, "*.docs.parquet"))],
                     ignore_index=True)
    late = docs.id.map(lccn_late_serial) & (docs.decision == "accept")
    docs.loc[late, "decision"] = "reject"
    docs.loc[late, "reason"] = "LCCN 1998/1999 card number (catalogued after 1909): assembly-time reject"
    docs.to_parquet(os.path.join(out_dir, "text_docs.parquet"), index=False)
    rej = docs[docs.decision == "reject"].groupby(["source", "reason"]).size().reset_index(name="n")
    acc = docs[docs.decision == "accept"].groupby(["source", "kind"]).size().reset_index(name="n")
    res = {"filter_versions": {src: filter_version(src) for src in SOURCE_NAMES}, "records": dict(stats),
           "chars": dict(chars),
           "est_tokens_chars_div_4": {k: v // 4 for k, v in chars.items() if k.count(":") == 1 and
                                      k.split(":")[0] in ("train", "val")},
           "accepted_by_source_kind": acc.to_dict("records"),
           "rejected_by_source_reason": rej.sort_values("n", ascending=False).to_dict("records")}
    with open(os.path.join(out_dir, "text_stats.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    print(json.dumps({k: res[k] for k in ("records", "est_tokens_chars_div_4")}, indent=1))


def filter_version(source: str) -> str:
    """Hash of the code that decides a source's documents (shared filters + that source's adapter + the shard
    runner): shards built by other code versions are never mixed into a build."""
    import inspect
    h = hashlib.sha1()
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ("textfilter.py", "dates.py"):
        with open(os.path.join(here, f), "rb") as fh:
            h.update(fh.read())
    for obj in (ITERS[source], run_shard, lccn_year):
        h.update(inspect.getsource(obj).encode())
    h.update(repr((MIN_QUALITY, sorted(HEAD_YEAR_SOURCES), LICENSES[source])).encode())
    return "f-" + h.hexdigest()[:10]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1")
    ap.add_argument("--sources", default="ia_music,pg19,loc,blbooks,hmd")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    ap.add_argument("--limit-shards", type=int)
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--shards-from", help="assemble shards of another version (e.g. v1) into this version's build")
    args = ap.parse_args(argv)
    base = os.path.join(DATA, "work", "text", args.shards_from or args.version)
    if args.assemble:
        assemble(args.version, base)
        return
    jobs = []
    for s in args.sources.split(","):
        sh = shards(s)
        if args.limit_shards:
            sh = sh[: args.limit_shards]
        jobs += [(s, p, source_dir(base, s)) for p in sh]
    print(f"{len(jobs)} shards", file=sys.stderr)
    t0 = time.time()
    with ProcessPoolExecutor(args.workers) as ex:
        futs = [ex.submit(run_shard, j) for j in jobs]
        for f in as_completed(futs):
            print(json.dumps(f.result()), f"{time.time() - t0:.0f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
