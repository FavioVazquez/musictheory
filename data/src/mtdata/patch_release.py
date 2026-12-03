"""Incremental release: derive build/<new> from an audited build/<base> without re-running the pipeline.

Director, 2026-11-21 (v1.1 -> v1.2): stream the base text through the assembly scrub (logging every removed span),
drop whole documents that are later reprints or anthology-dated, cap any single periodical/title at 5% of each
experiment's general-English stream, drop named score records (a work straddling val/train), re-split nothing.

Phase A (sharded, resumable; work/patch/<new>/<file>@<sha12>/NNNN.*):
  scrubbed records (.jsonl), removed spans (.removed.jsonl), per-document metadata and flags (.meta.jsonl), .done.
Phase B: decide document drops and the cap from the metadata, then write build/<new>/text_train.jsonl, text_val.jsonl,
  copies of the score files minus dropped ids, works.parquet, scores_stats.json, text_stats.json, text_docs.parquet,
  patch_report.json and audit_logs/{removed_spans,doc_actions}.jsonl (never read by the loader: not in finalize FILES).
Then run finalize and manifest as usual.

  uv run python -I -m mtdata.patch_release --base v1.1 --new v1.2 [--workers 14]
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

from . import build_text, modern_gate, textfilter
from .modern_gate import gate
from .build_text import scrub
from .textfilter import _US_POP

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHARD_BYTES = 256 << 20
SRC = {"ia": "ia_music", "pg19": "pg19", "loc": "loc", "blbooks": "blbooks", "hmd": "hmd"}
CAP = 0.05
CAP_TARGET = 0.049   # aim a little under the cap: hash subsampling is only approximately proportional
# phase-A results depend on the scrub, the filters and this file: a code change gets a fresh shard directory
from . import filter_patch  # noqa: E402  (v1.4 rules: year and edition checks)

# The model lane's canary (model/src/mtmodel/modern_canary.py on main, copied read-only by scripts/release.sh like the
# loader): v1.4's year check is the union of filter_patch.years_after and the canary's year_hits, and lines the canary
# still flags after the gate are removed, so the canary passes on the release (director 2026-11-21).
CANARY_PATH = os.path.join(DATA, "work", "loader", "modern_canary.py")


def _load_canary():
    if not os.path.exists(CANARY_PATH):
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location("mt_modern_canary", CANARY_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CANARY = _load_canary()
CODE_HASH = hashlib.sha1(b"".join(open(m.__file__, "rb").read() for m in (build_text, textfilter, modern_gate,
                                                                          filter_patch))
                         + (open(CANARY_PATH, "rb").read() if CANARY else b"")
                         + open(os.path.abspath(__file__), "rb").read()).hexdigest()[:8]
_ARABIC_20XX = re.compile(r"(?<!\d)20[0-2]\d(?!\d)")


def canary_years(text: str, cutoff: int) -> list[tuple[int, str, str]]:
    """The canary's date-context hits as (year, kind, context); Arabic 2000-2029 is left to the gate (it removes every
    such line; in these texts "of 2001." is OCR'd money), Roman hits always count."""
    out = []
    for tok, ctx in CANARY.year_hits(text, cutoff, limit=10 ** 6):
        if "(=" in tok:
            out.append((int(tok.split("(=")[1].strip(" )")), "canary_roman", ctx))
            continue
        m = re.search(r"(?<!\d)(1[89]\d\d|20[0-2]\d)(?!\d)", tok)
        if m and not _ARABIC_20XX.fullmatch(m.group(1)):
            out.append((int(m.group(1)), "canary_date_context", ctx))
    return out


def _canary_whitelisted(text: str, a: int, line: str, m: re.Match):
    """The canary's whitelist under either signature: (text, start, end, line) from main 7e25599 on (judged over the
    whole text, like the gate), (line, match) before."""
    import inspect
    if len(inspect.signature(CANARY._whitelisted).parameters) >= 3:
        return CANARY._whitelisted(text, a + m.start(), a + m.end(), line)
    return CANARY._whitelisted(line, m)


def canary_align(text: str, rid: str, log: list) -> str:
    """Remove the lines the canary's modern-token check still flags after the gate (its whitelist is narrower than the
    gate's word-level context tests). Line removals only: they never count toward the gate's document-drop rules."""
    hits = CANARY.modern_hits(text, limit=10 ** 6)
    if not hits:
        return text
    out = []
    pos = 0
    for line in text.split("\n"):
        a, pos = pos, pos + len(line) + 1
        bad = [m for m in CANARY.HARD.finditer(line) if not _canary_whitelisted(text, a, line, m)] if line else []
        if bad:
            log.append({"id": rid, "action": "removed_line_canary_alignment", "token": bad[0].group(0),
                        "line": line[:600]})
            continue
        out.append(line)
    return "\n".join(out)

# ---- decisions, cumulative from v1.2 (director 2026-11-21) -------------------------------------------------------------------------
DROP_TEXT_IDS = {  # Moses (ed.), Representative Plays by American Dramatists (1918): 1918 editor's introductions
    "pg19:29224": "Representative Plays by American Dramatists (1918) transcription; dated from a title range",
    "pg19:29225": "Representative Plays by American Dramatists (1918) transcription; dated from a title range",
    "pg19:29227": "Representative Plays by American Dramatists (1918) transcription; dated from a title range",
    "pg19:29231": "Representative Plays by American Dramatists (1918) transcription; dated from a title range",
    # v1.3 (re-audit of v1.2): Cambridge English Classics edition, 10 vols 1905-12 (vol. 7 = 1909, pg19:47156)
    "pg19:45781": "Beaumont & Fletcher's Works vols 6-10 of the 1905-12 Cambridge edition (vols 8-10 after 1909)",
}
DROP_SOURCES_V14 = {"pg19"}  # director 2026-11-21: PG-19 dates records by the original work, not the edition
RULES = "v1.3"
DROP_SCORE_IDS = {  # same work as pdmx:QmWLHK8r... (train, dated 1850 by first publication); keep the train copy
    "humdrum-tools__foster-songs:kern/fostr17":
        "Nelly Bly: same work as pdmx:QmWLHK8r2ELKgatkv7Ugwtx8BBT5PwDdVUJbPfCSQQT7ev in train (val/train straddle); "
        "the kern copy is dated only by the composer's death",
    # v1.3 (re-audit of v1.2): >= 50% shared 24-note windows with a train work; keep the train copy
    "music21-corpus:oneills1850/1276-1375#71":
        "Jenny Picking Cockles: same tune as Ryan's 'Maggie Picking Cockles' in train (test/train straddle)",
    "pl-wnifc__humdrum-polish-scores:pl-gd/kern/pl-gd--ee-1638--006-029_marenzio-luca--il-quinto-libro-de-madrigalia"
    "-a-cinque-voci-o-fera-voglia":
        "Marenzio 'O fera voglia' shares 98% of its 24-note windows with 006-028 'S' io visci cieco' in train",
}
REPRINT_MARKERS = re.compile(r"(?i)representative\s+plays\s+by\s+american\s+dramatists|\bthe\s+present\s+editor\b")
LEADING_TN = re.compile(r"(?i)^\W{0,10}transcriber'?s?'?\s+notes?\b")
RANGE = re.compile(r"(?<!\d)(1[5-9]\d\d)\s*[-–—]\s*(1[5-9]\d\d|\d\d)(?!\d)")


def range_end_years(s: str) -> set[int]:
    out = set()
    for a, b in RANGE.findall(s or ""):
        end = int(b) if len(b) == 4 else int(a[:2] + b)
        if end > int(a):
            out.add(end)
    return out


def norm_title(t: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def cap_hash(rec_id: str) -> float:
    return int(hashlib.sha1(("cap\0" + rec_id).encode()).hexdigest()[:12], 16) / float(1 << 48)


# ---- PG-19 offensive-word placeholders (director 2026-11-21) -------------------------------------------------------
# DeepMind's PG-19 release replaced offensive words with codes like <DW64>. Every sentence that contains one is
# removed (no substitution, no restoration from unfiltered Gutenberg: an owner decision); a record loses all of it when
# more than DW_MAX_FRACTION of its sentences go.
DW_MAX_FRACTION = 0.20
_DW = re.compile(r"<DW\d*>?")
_SENT_SPLIT = re.compile(r"((?<=[.!?])[\"'’”)\]]*\s+)")


def remove_dw_sentences(text: str) -> tuple[str, int, int]:
    parts = _SENT_SPLIT.split(text)          # sentence, separator, sentence, ...
    out, n_dw, n_sent = [], 0, 0
    for i in range(0, len(parts), 2):
        sent, sep = parts[i], (parts[i + 1] if i + 1 < len(parts) else "")
        if not sent.strip():
            out.append(sent + sep)
            continue
        n_sent += 1
        if _DW.search(sent):
            n_dw += 1
            out.append("\n" if "\n" in sep else " " if sep else "")
            continue
        out.append(sent + sep)
    return "".join(out), n_dw, n_sent


# ---- phase A --------------------------------------------------------------------------------------------------------
_TITLES: dict[str, str] = {}


def _init(titles_path: str) -> None:
    global _TITLES
    with open(titles_path) as fh:
        _TITLES = json.load(fh)


def shard_ranges(path: str) -> list[tuple[int, int]]:
    size, cuts = os.path.getsize(path), [0]
    with open(path, "rb") as fh:
        pos = SHARD_BYTES
        while pos < size:
            fh.seek(pos)
            fh.readline()
            if fh.tell() >= size:
                break
            cuts.append(fh.tell())
            pos = fh.tell() + SHARD_BYTES
    cuts.append(size)
    return list(zip(cuts[:-1], cuts[1:]))


def phase_a_shard(job: dict) -> str:
    base = job["out"]
    if os.path.exists(base + ".done"):
        return base
    files = {k: open(base + k + ".part", "w") for k in (".jsonl", ".removed.jsonl", ".meta.jsonl", ".gate.jsonl",
                                                       ".date.jsonl")}
    with open(job["path"], "rb") as fh:
        fh.seek(job["range"][0])
        while fh.tell() < job["range"][1]:
            line = fh.readline()
            if not line.strip():
                continue
            r = json.loads(line)
            src = SRC[r["id"].split(":", 1)[0]]
            rules = job.get("rules", "v1.3")
            dlog: list = []
            if rules in ("v1.4", "v2") and src in DROP_SOURCES_V14:   # not processed: dropped in phase B
                files[".jsonl"].write(json.dumps({"id": r["id"]}) + "\n")
                files[".meta.jsonl"].write(json.dumps({
                    "id": r["id"], "src": src, "title": _TITLES.get(r["id"], ""), "kind": r["kind"],
                    "experiments": r["experiments"], "year": r.get("year"), "chars": len(r["text"]),
                    "scrubbed": False, "flags": ["source_removed:" + src]}) + "\n")
                continue
            log: list = []
            year_flags = []
            if rules in ("v1.4", "v2"):
                # year check on the book as scanned (scanner wrappers removed first), before scrub or gate remove
                # any line: a post-cutoff date in a date context drops the record from that experiment
                glog0: list = []
                pre = modern_gate.strip_wrappers(r["text"], r["id"], glog0)
                if src == "loc":
                    pre = filter_patch.loc_roman_ocr(pre, r["id"], dlog)
                if pre != r["text"]:
                    r["text"] = pre
                for e in glog0:
                    files[".gate.jsonl"].write(json.dumps(e, ensure_ascii=False) + "\n")
                    # a stamp 1891-1909 inside a removed library slip still counts against calib1890 (conservative:
                    # due-date and accession stamps cannot be told apart)
                    if e.get("rule") == "library_slip" and "calib1890" in r["experiments"]:
                        st = [y for y, k, _ in filter_patch.years_after(e["line"], 1890, head=False) if y <= 1909]
                        if st:
                            r["experiments"] = [x for x in r["experiments"] if x != "calib1890"]
                            year_flags.append("calib1890_removed:stamp_in_library_slip")
                            dlog.append({"id": r["id"], "experiment": "calib1890",
                                         "check": "stamp_in_library_slip", "year": st[0], "ctx": e["line"][:300]})
                for exp in ("main1909", "calib1890"):
                    if exp not in r["experiments"]:
                        continue
                    late = filter_patch.years_after(pre, filter_patch.CUTOFF[exp], src=src, v2=rules == "v2")
                    if CANARY is not None:
                        late += canary_years(pre, filter_patch.CUTOFF[exp])
                    if late:
                        dlog.append({"id": r["id"], "experiment": exp, "check": "year_after_cutoff", "n": len(late),
                                     "first": {"year": late[0][0], "kind": late[0][1], "ctx": late[0][2]}})
                        if exp == "main1909":
                            year_flags.append(f"year_after_cutoff:{late[0][1]}")
                        else:
                            r["experiments"] = [x for x in r["experiments"] if x != exp]
                            year_flags.append("calib1890_removed:year_after_cutoff")
            text, changed = scrub(r["text"], src, log)
            for e in log:
                e["id"] = r["id"]
                files[".removed.jsonl"].write(json.dumps(e, ensure_ascii=False) + "\n")
            title = _TITLES.get(r["id"], "")
            flags = []
            if src == "pg19":
                head = text[:3000]
                if REPRINT_MARKERS.search(text):
                    flags.append("reprint_marker:" + REPRINT_MARKERS.search(text).group(0).lower())
                if LEADING_TN.search(r["text"][:300]):
                    flags.append("leading_transcriber_note")
                if r.get("year") in range_end_years(title):
                    flags.append("year_is_range_end_in_title")
                elif r.get("year") in range_end_years(r["text"][:3000]):
                    flags.append("year_is_range_end_in_head")
                del head
            if "calib1890" in r["experiments"] and (_US_POP.search(text.lower()) or _US_POP.search(title.lower())):
                r["experiments"] = [e for e in r["experiments"] if e != "calib1890"]
                r["tags"] = sorted(set(r.get("tags") or []) | {"us_popular_1890s"})
                flags.append("us_popular_recheck_calib1890_removed")
            dw_drop = None
            if "<DW" in text:
                text, n_dw, n_sent = remove_dw_sentences(text)
                changed = True
                flags.append(f"dw_sentences_removed:{n_dw}/{n_sent}")
                if n_sent and n_dw / n_sent > DW_MAX_FRACTION:
                    dw_drop = f"PG-19 <DW> placeholder sentences {n_dw}/{n_sent} > {DW_MAX_FRACTION:.0%}"
                    flags.append("dw_drop:" + dw_drop)
            glog: list = []
            gated, gate_drop = gate(text, r["id"], glog)
            for e in glog:
                files[".gate.jsonl"].write(json.dumps(e, ensure_ascii=False) + "\n")
            if gate_drop:
                flags.append("modern_gate_drop:" + gate_drop)
            if rules in ("v1.4", "v2") and CANARY is not None and not gate_drop:
                gated = canary_align(gated, r["id"], glog)
                for e in glog:
                    if e["action"] == "removed_line_canary_alignment":
                        files[".gate.jsonl"].write(json.dumps(e, ensure_ascii=False) + "\n")
                # the canary's year check on the final text must be clean too (it can only differ if a removal joined
                # text into a new date context)
                for exp in ("main1909", "calib1890"):
                    if exp in r["experiments"] and CANARY.year_hits(gated, filter_patch.CUTOFF[exp], limit=1):
                        hit = CANARY.year_hits(gated, filter_patch.CUTOFF[exp], limit=1)[0]
                        dlog.append({"id": r["id"], "experiment": exp, "check": "canary_year_on_final_text",
                                     "first": {"kind": hit[0], "ctx": hit[1]}})
                        if exp == "main1909":
                            year_flags.append("year_after_cutoff:canary_final_text")
                        else:
                            r["experiments"] = [x for x in r["experiments"] if x != exp]
                            year_flags.append("calib1890_removed:canary_final_text")
            if gated != text:
                text, changed = gated, True
            flags += year_flags
            if rules in ("v1.4", "v2"):
                for exp in ("main1909", "calib1890"):
                    if exp not in r["experiments"] or any(f.startswith("year_after_cutoff") for f in flags):
                        continue
                    ed = filter_patch.edition_check(text, filter_patch.CUTOFF[exp])
                    if ed:
                        dlog.append({"id": r["id"], "experiment": exp, "check": "edition_marker_without_date",
                                     "marker": ed[0], "ctx": ed[1], "applied": src != "hmd"})
                        if src == "hmd":
                            continue
                        if exp == "main1909":
                            flags.append("edition_drop:" + ed[0])
                        else:
                            r["experiments"] = [x for x in r["experiments"] if x != exp]
                            flags.append("calib1890_removed:edition_marker")
            # a record that cleaning emptied (all its lines removed) is dropped, not shipped as "text": "" (model lane,
            # 2026-11-21: 31 such records in v1.4)
            if rules in ("v1.4", "v2") and not gate_drop and not text.strip():
                flags.append("empty_after_cleaning")
            for e in dlog:
                files[".date.jsonl"].write(json.dumps(e, ensure_ascii=False) + "\n")
            if changed:
                r["text"] = text
            files[".jsonl"].write(json.dumps(r, ensure_ascii=False) + "\n")
            files[".meta.jsonl"].write(json.dumps({
                "id": r["id"], "src": src, "title": title, "kind": r["kind"], "experiments": r["experiments"],
                "year": r.get("year"), "chars": len(text), "scrubbed": bool(changed), "flags": flags}) + "\n")
    for k, f in files.items():
        f.close()
        os.replace(base + k + ".part", base + k)
    open(base + ".done", "w").close()
    return base


def phase_a(base: str, new: str, workers: int, rules: str = "v1.3") -> dict[str, list[str]]:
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
    shards = {}
    jobs = []
    for f in ("text_val.jsonl", "text_train.jsonl"):
        path = os.path.join(bdir, f)
        d = os.path.join(wdir, f"{f}@{man[f]['sha256'][:12]}.c{CODE_HASH}" + ("" if rules == "v1.3" else f".r{rules}"))
        os.makedirs(d, exist_ok=True)
        rf = os.path.join(d, "ranges.json")
        if not os.path.exists(rf):
            with open(rf + ".part", "w") as fh:
                json.dump(shard_ranges(path), fh)
            os.replace(rf + ".part", rf)
        with open(rf) as fh:
            ranges = json.load(fh)
        shards[f] = [os.path.join(d, f"{i:04d}") for i in range(len(ranges))]
        jobs += [{"path": path, "range": rg, "out": o, "rules": rules} for rg, o in zip(ranges, shards[f])]
    todo = [j for j in jobs if not os.path.exists(j["out"] + ".done")]
    print(f"phase A: {len(jobs)} shards, {len(todo)} to do", file=sys.stderr, flush=True)
    with Pool(workers, initializer=_init, initargs=(titles_path,)) as pool:
        for k, _ in enumerate(pool.imap_unordered(phase_a_shard, todo), 1):
            if k % 10 == 0 or k == len(todo):
                print(f"  {k}/{len(todo)}", file=sys.stderr, flush=True)
    return shards


# ---- phase B --------------------------------------------------------------------------------------------------------
def doc_drop_reason(m: dict) -> str | None:
    if m["id"] in DROP_TEXT_IDS:
        return DROP_TEXT_IDS[m["id"]]
    for f in m["flags"]:
        if f.startswith("reprint_marker:"):
            return f"modern-reprint marker ({f.split(':', 1)[1]})"
        if f.startswith("dw_drop:"):
            return "PG-19 <DW> placeholder sentences > 20%"
        if f.startswith("source_removed:"):
            return "PG-19 removed (dated by the original work, text from later editions)"
        if f.startswith("year_after_cutoff:"):
            return f"in-text year after 1909 ({f.split(':', 1)[1]})"
        if f.startswith("edition_drop:"):
            return "edition marker without an edition year <= 1909"
        if f == "empty_after_cleaning":
            return "empty after cleaning (every line removed)"
        if f.startswith("modern_gate_drop:"):
            return "modern-token gate" + (" (edge)" if "document edge" in f else " (too many lines)")
        if f in ("leading_transcriber_note", "year_is_range_end_in_title", "year_is_range_end_in_head"):
            return f.replace("_", " ")
    return None


def cap_fractions(chars_by_title: dict[str, int], cap: float = CAP_TARGET) -> dict[str, float]:
    """Keep fraction per title so that no title exceeds `cap` of the capped total (iterated: capping one title
    shrinks the total)."""
    capped: set[str] = set()
    while True:
        uncapped = sum(c for t, c in chars_by_title.items() if t not in capped)
        total = uncapped / (1 - cap * len(capped))
        new = {t for t, c in chars_by_title.items() if t not in capped and c > cap * total}
        if not new:
            break
        capped |= new
    return {t: min(1.0, cap * total / chars_by_title[t]) for t in capped}


def phase_b(base: str, new: str, shards: dict[str, list[str]], rules: str = "v1.3",
            compare_scores: str | None = None) -> dict:
    import pandas as pd
    bdir, ndir = os.path.join(DATA, "build", base), os.path.join(DATA, "build", new)
    os.makedirs(os.path.join(ndir, "audit_logs"), exist_ok=True)
    os.makedirs(os.path.join(ndir, "eval_only"), exist_ok=True)
    rep: dict = {"base": base, "new": new, "cap": CAP, "cap_unit": "characters of kind=general text per experiment",
                 "doc_drops": Counter(), "flags": Counter(), "scrub": {}, "titles": {}}
    # metadata pass
    metas = []
    for f in ("text_train.jsonl", "text_val.jsonl"):
        for s in shards[f]:
            with open(s + ".meta.jsonl") as fh:
                for ln in fh:
                    m = json.loads(ln)
                    m["file"] = f
                    metas.append(m)
    drop = {}
    for m in metas:
        for fl in m["flags"]:
            rep["flags"][f"{m['src']}:{fl.split(':')[0]}"] += 1
        r = doc_drop_reason(m)
        if r:
            drop[m["id"]] = r
            rep["doc_drops"][r] += 1
    # cap: main1909 first on the train split, then calib1890 among what main kept (calib files are a subset)
    keep_exps = {}
    fracs = {}
    for exp in ("main1909", "calib1890"):
        chars = Counter()
        docs = Counter()
        for m in metas:
            if m["file"] != "text_train.jsonl" or m["kind"] != "general" or m["id"] in drop:
                continue
            exps = keep_exps.get(m["id"], m["experiments"])
            if exp in exps:
                chars[norm_title(m["title"]) or m["id"]] += m["chars"]
                docs[norm_title(m["title"]) or m["id"]] += 1
        fr = cap_fractions(dict(chars))
        fracs[exp] = fr
        tot_c, tot_d = sum(chars.values()), sum(docs.values())
        after_c = {t: c * fr.get(t, 1.0) for t, c in chars.items()}
        tot_after = sum(after_c.values())
        top = sorted(chars, key=chars.get, reverse=True)[:15]
        rep["titles"][exp] = {
            "general_chars_before": tot_c, "general_docs_before": tot_d, "general_chars_after_est": int(tot_after),
            "capped": {t: round(f, 4) for t, f in fr.items()},
            "top_titles": [{"title": t, "chars_share_before": round(chars[t] / tot_c, 4),
                            "docs_share_before": round(docs[t] / tot_d, 4),
                            "chars_share_after_est": round(after_c[t] / tot_after, 4),
                            "keep_fraction": round(fr.get(t, 1.0), 4)} for t in top]}
        for m in metas:
            if m["kind"] != "general" or m["id"] in drop:
                continue
            t = norm_title(m["title"]) or m["id"]
            exps = keep_exps.get(m["id"], list(m["experiments"]))
            # thresholds compound: after main1909 keeps hash < f_main, calib1890 keeps hash < f_main * f_calib
            # (bug in v1.2: calib1890 reused the bare fraction, so The Sun was never cut there)
            thr = fr.get(t, 1.0) * (fracs["main1909"].get(t, 1.0) if exp == "calib1890" else 1.0)
            if exp in exps and t in fr and cap_hash(m["id"]) >= thr:
                exps = [e for e in exps if e != exp] if exp == "calib1890" else []
            keep_exps[m["id"]] = exps
    # write text
    actions = open(os.path.join(ndir, "audit_logs", "doc_actions.jsonl"), "w")
    removed = open(os.path.join(ndir, "audit_logs", "removed_spans.jsonl"), "w")
    gatelog = open(os.path.join(ndir, "audit_logs", "modern_gate.jsonl"), "w")
    datelog = open(os.path.join(ndir, "audit_logs", "date_checks.jsonl"), "w") if rules in ("v1.4", "v2") else None
    date_counts = Counter()
    stats = Counter()
    chars = Counter()
    gate_counts = Counter()
    final_chars = defaultdict(Counter)
    for f in ("text_train.jsonl", "text_val.jsonl"):
        with open(os.path.join(ndir, f) + ".part", "w") as out:
            for s in shards[f]:
                with open(s + ".removed.jsonl") as fh:
                    shutil.copyfileobj(fh, removed)
                with open(s + ".gate.jsonl") as fh:
                    for gl in fh:
                        gatelog.write(gl)
                        g = json.loads(gl)
                        key = g.get("rule") or g["token"].lower()
                        if re.fullmatch(r"(?:19|20)\d\d", key):
                            key = "year 1910-2029"
                        gate_counts[f"{g['action']}|{SRC[g['id'].split(':', 1)[0]]}|{key}"] += 1
                if datelog is not None:
                    with open(s + ".date.jsonl") as fh:
                        for dl in fh:
                            datelog.write(dl)
                            d = json.loads(dl)
                            date_counts[f"{d['experiment']}|{d['check']}|{SRC[d['id'].split(':', 1)[0]]}"
                                        f"{'' if d.get('applied', True) else '|counted_only'}"] += 1
                with open(s + ".jsonl") as fh:
                    for ln in fh:
                        rid = ln[8:ln.index('"', 8)] if ln.startswith('{"id": "') else json.loads(ln)["id"]
                        sp = "val" if f == "text_val.jsonl" else "train"
                        if rid in drop:
                            actions.write(json.dumps({"id": rid, "action": "drop", "reason": drop[rid]}) + "\n")
                            stats[f"{sp}:dropped_docs"] += 1
                            continue
                        r = json.loads(ln)
                        exps = keep_exps.get(rid, r["experiments"])
                        if exps != r["experiments"]:
                            act = "cap_drop" if "main1909" not in exps else "cap_remove_calib1890"
                            actions.write(json.dumps({"id": rid, "action": act,
                                                      "title": norm_title(_title_of(metas, rid))}) + "\n")
                            stats[f"{sp}:{act}"] += 1
                            if "main1909" not in exps:
                                continue
                            r["experiments"] = exps
                            ln = json.dumps(r, ensure_ascii=False) + "\n"
                        out.write(ln)
                        if sp == "train" and r["kind"] == "general":
                            tt = norm_title(_title_of(metas, rid)) or rid
                            for e in r["experiments"]:
                                final_chars[e][tt] += len(r["text"])
                        stats[f"{sp}:{r['kind']}"] += 1
                        for e in r["experiments"]:
                            chars[f"{sp}:{r['kind']}:{e}"] += len(r["text"])
        os.replace(os.path.join(ndir, f) + ".part", os.path.join(ndir, f))
    actions.close()
    removed.close()
    gatelog.close()
    if datelog is not None:
        datelog.close()
        rep["rules"] = rules
        rep["date_checks"] = dict(date_counts)
        rep["calib1890_removed"] = dict(Counter(f"{m['src']}|{f.split(':', 1)[1]}" for m in metas for f in m["flags"]
                                                if f.startswith("calib1890_removed:") and m["id"] not in drop))
        rep["remaining_tokens_chars_div_4"] = {f"{k.split(':')[1]}:{k.split(':')[2]}": v // 4 for k, v in chars.items()
                                               if k.startswith("train:")}
        rep["music_prose_flag"] = {e: chars.get(f"train:music_prose:{e}", 0) // 4 < 30_000_000
                                   for e in ("main1909", "calib1890")}
    rep["scrub"] = {"docs_scrubbed": sum(1 for m in metas if m["scrubbed"]),
                    "by_source": dict(Counter(m["src"] for m in metas if m["scrubbed"]))}
    rep["final_shares"] = {}
    for e, c in final_chars.items():   # measured on the written train files (the cap check)
        tot = sum(c.values())
        rep["final_shares"][e] = {"general_chars": tot, "max_share": round(max(c.values()) / tot, 4),
                                  "top": [{"title": t, "share": round(v / tot, 4)} for t, v in c.most_common(10)]}
    dw = [m for m in metas if any(f.startswith("dw_sentences_removed:") for f in m["flags"])]
    rep["dw_placeholders"] = {
        "records_with_codes": len(dw),
        "sentences_removed": sum(int(next(f for f in m["flags"] if f.startswith("dw_sentences_removed:"))
                                     .split(":")[1].split("/")[0]) for m in dw),
        "records_dropped_over_20pct": sum(1 for m in dw if any(f.startswith("dw_drop:") for f in m["flags"]))}
    rep["modern_gate"] = {"max_lines": modern_gate.MAX_LINES, "edge_chars": modern_gate.EDGE,
                          "counts": dict(gate_counts.most_common())}
    rep["text_records"] = dict(stats)
    rep["text_chars"] = dict(chars)
    # scores: copy minus dropped ids
    sc = Counter()
    for f in ("train.jsonl", "val.jsonl", "test.jsonl", "eval_only/reference_post1911.jsonl"):
        with open(os.path.join(bdir, f)) as fin, open(os.path.join(ndir, f) + ".part", "w") as fout:
            for ln in fin:
                rid = json.loads(ln)["id"]
                if rid in DROP_SCORE_IDS:
                    sc[f"{f}:dropped"] += 1
                    continue
                fout.write(ln)
        os.replace(os.path.join(ndir, f) + ".part", os.path.join(ndir, f))
    rep["score_drops"] = {k: v for k, v in DROP_SCORE_IDS.items()}
    if compare_scores:
        with open(os.path.join(DATA, "build", compare_scores, "manifest.json")) as fh:
            cman = json.load(fh)["files"]
        rep["scores_identical_to"] = {"build": compare_scores, "files": {
            f: _sha256(os.path.join(ndir, f)) == cman[f]["sha256"]
            for f in ("train.jsonl", "val.jsonl", "test.jsonl", "eval_only/reference_post1911.jsonl")}}
    rep["score_drop_counts"] = dict(sc)
    w = pd.read_parquet(os.path.join(bdir, "works.parquet"))
    hit = w.id.isin(DROP_SCORE_IDS.keys())
    w.loc[hit, "reason"] = w.loc[hit, "id"].map(DROP_SCORE_IDS)
    w.loc[hit, "set"] = "excluded"
    w.loc[hit, "split"] = None
    w.to_parquet(os.path.join(ndir, "works.parquet"), index=False)
    with open(os.path.join(bdir, "scores_stats.json")) as fh:
        ss = json.load(fh)
    ss["v1_2_patch"] = {"dropped": dict(sc), "reasons": DROP_SCORE_IDS}
    rec, notes = Counter(), Counter()   # recount from the written files
    for split in ("train", "val", "test"):
        with open(os.path.join(ndir, f"{split}.jsonl")) as fh:
            for ln in fh:
                r = json.loads(ln)
                for key in [split] + [f"{split}:{e}" for e in r["experiments"]]:
                    rec[key] += 1
                    notes[key] += r["notes"] or 0
    rec["reference_post1911"] = sum(1 for _ in open(os.path.join(ndir, "eval_only", "reference_post1911.jsonl")))
    notes["reference_post1911"] = ss["notes"].get("reference_post1911", 0)
    ss["records"], ss["notes"] = dict(rec), dict(notes)
    ss["heldout_train_overlap"]["note"] = (f"{base} value; {new} only removes {len(DROP_SCORE_IDS)} straddling "
                                           "record(s), so the overlap cannot rise")
    with open(os.path.join(ndir, "scores_stats.json"), "w") as fh:
        json.dump(ss, fh, indent=1)
    # text side files
    with open(os.path.join(bdir, "text_stats.json")) as fh:
        ts = json.load(fh)
    ts["v1_2_patch"] = {k: (dict(v) if isinstance(v, Counter) else v) for k, v in rep.items()}
    with open(os.path.join(ndir, "text_stats.json"), "w") as fh:
        json.dump(ts, fh, indent=1, default=str)
    d = pd.read_parquet(os.path.join(bdir, "text_docs.parquet"))
    hit = d.id.isin(drop.keys()) & (d.decision == "accept")
    d.loc[hit, "decision"] = "reject"
    d.loc[hit, "reason"] = d.loc[hit, "id"].map(drop)
    d.to_parquet(os.path.join(ndir, "text_docs.parquet"), index=False)
    rep["doc_drops"] = dict(rep["doc_drops"])
    rep["flags"] = dict(rep["flags"])
    with open(os.path.join(ndir, "patch_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1, ensure_ascii=False)
    return rep


_TITLE_CACHE: dict[str, str] = {}


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _title_of(metas: list[dict], rid: str) -> str:
    if not _TITLE_CACHE:
        _TITLE_CACHE.update({m["id"]: m["title"] for m in metas})
    return _TITLE_CACHE.get(rid, "")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--phase-a-only", action="store_true")
    ap.add_argument("--rules", default="v1.3", choices=["v1.3", "v1.4", "v2"],
                    help="v1.4: drop PG-19, per-experiment year and edition checks (director 2026-11-21)")
    ap.add_argument("--compare-scores", help="build whose score files must be byte-identical (reported)")
    a = ap.parse_args()
    shards = phase_a(a.base, a.new, a.workers, a.rules)
    if a.phase_a_only:
        return
    rep = phase_b(a.base, a.new, shards, a.rules, a.compare_scores)
    print(json.dumps({k: rep[k] for k in ("doc_drops", "flags", "scrub", "text_records", "score_drop_counts")},
                     indent=1))


if __name__ == "__main__":
    main()
