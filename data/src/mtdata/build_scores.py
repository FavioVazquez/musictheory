"""Build the score part of a corpus version: works registry, canonical ABC, dedup, splits.

    uv run python -m mtdata.build_scores --version v1 [--limit N] [--workers 30]

Inputs: data/raw/github/* (kern repos), data/raw/music21 (ABC tunebooks, see mtdata.sources_abc).
Outputs (data/build/<version>/): works.parquet (every work seen, with the decision and reason), train.jsonl,
val.jsonl, reference_post1911.jsonl (evaluation only), scores_stats.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import signal
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed

from . import dates
from .sources_abc import abc_rows
from .sources_lily import slave_song_rows
from .sources_pdmx import pdmx_reference_rows, pdmx_rows
from .tags import VOCAB, excludes_calib1890, tag
from .sources_mxl import mxl_note_count, mxl_rows
from .kern import KERN_SOURCES, date_kern, editorial_signifiers, first, iter_kern_files, kern_note_count, \
    read_refs, strip_editorial_accidentals

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE_VERSION = "canon-4"  # bump when abc.py output changes (invalidates the cache)
VAL_FRACTION = 0.05


# ------------------------------------------------------------------------------------------ stage 1: registry


def kern_rows(raw_github: str, limit: int | None = None) -> list[dict]:
    files = list(iter_kern_files(raw_github))
    if limit:
        files = files[:limit]
    parsed = []
    composer_table: dict[str, tuple[int | None, int | None]] = {}
    for src, rel, full in files:
        refs, comments = read_refs(full)
        parsed.append((src, rel, full, refs, comments))
        com = first(refs, "COM")
        b, d = dates.parse_cdt(first(refs, "CDT"))
        if com and d:
            composer_table.setdefault(com, (b, d))
    rows = []
    for src, rel, full, refs, comments in parsed:
        dt = date_kern(src, rel, refs, comments, composer_table)
        title = first(refs, "OTL", "OTL@@DE", "OTL@EN", "OTP") or (comments[0] if comments else "")
        ain = (first(refs, "AIN") or "").lower()
        art_song = src.repo == "humdrum-tools__schubert-songs" or (
            src.repo == "pl-wnifc__humdrum-polish-scores" and "vox" in ain and ("piano" in ain or "pf" in ain)
            and bool(dt.composer) and not re.match(r"(?i)anon", dt.composer or ""))
        texts = [title] + [v for k in ("OTL", "OTL@@DE", "OTL@EN", "OTP", "OMD", "AGN", "OPR", "GCO") for v in refs.get(k, [])]
        texts += comments[:2] if src.repo in ("humdrum-tools__foster-songs", "humdrum-tools__gershwin-songs") else []
        tags = sorted(set(dt.tags) | set(tag(texts, source=src.repo, art_song=art_song,
                                                              composer=dt.composer)))
        yem = first(refs, "YEM")
        rows.append({
            "id": f"{src.repo}:{os.path.splitext(rel)[0]}",
            "source": src.repo.replace("__", "/"),
            "source_path": os.path.relpath(full, DATA),
            "format": "kern",
            "title": title,
            "composer": dt.composer,
            "composer_birth": dt.birth,
            "composer_death": dt.death,
            "year": dt.year,
            "year_source": dt.year_source,
            "first_pub_year": dt.first_pub_year,
            "edition": dt.edition,
            "edition_year": dt.edition_year,
            "license": f"{src.license}" + (f"; file: {yem}" if yem else ""),
            "license_class": src.license_class,
            "role": src.role,
            "tags": sorted(set(tags)),
            "date_reason": dt.reason,
            "editorial_sigs": editorial_signifiers(refs),
        })
    return rows


def decide(row: dict) -> tuple[str, list[str], str]:
    """-> (set, experiments, reason). set in train | reference | buffer | excluded."""
    y = row["year"]
    if row["role"] == "exclude":
        return "excluded", [], "source excluded: " + (KERN_SOURCES.get(row["source"].replace("/", "__")).note
                                                       if row["source"].replace("/", "__") in KERN_SOURCES
                                                       else row.get("date_reason", ""))
    if y is None:
        return "excluded", [], row["date_reason"] or "undated"
    fp = row.get("first_pub_year")
    # availability rule (INTENT.md, 2026-11-21): what counts is when musicians could know the work, so a known first
    # publication after composition moves the work later (published 1912 -> not before 1910, even if composed 1905)
    if fp is not None and fp > y:
        y = fp
    if fp is not None and fp < y:
        # e.g. composed "1820-1830" (latest year counts) but first published 1825: the model lane's loader requires
        # first_pub_year >= year, and we never resolve conflicting dates by guessing
        return "excluded", [], f"inconsistent dates (first_pub_year {fp} < year {y})"
    upper_bound_only = row["year_source"] == "composer_death_upper_bound"
    # director 2026-11-21: near a cutoff a death-year bound is too weak (the work may have appeared later)
    if upper_bound_only and 1895 <= y <= 1909:
        return "excluded", [], "dated only by composer death within 1895-1909 (needs a composition/publication date)"
    if upper_bound_only and POSTHUMOUS.search(row.get("composer") or ""):
        return "excluded", [], "composer whose works were mostly first published long after death (availability rule)"
    if dates.BUFFER[0] <= y <= dates.BUFFER[1]:
        return "buffer", [], "1910-1911 buffer"
    if dates.is_reference(y):
        if upper_bound_only:
            return "excluded", [], "only an upper bound in the reference window (not dated)"
        return "reference", [], ""
    if y > dates.REFERENCE[1]:
        return "excluded", [], f"after {dates.REFERENCE[1]}" if not upper_bound_only else "composer died after 1935, undated"
    if row["role"] == "reference_only":
        return "excluded", [], "reference-only source dated before the reference window"
    exps = dates.experiments_for(y, ragtime=excludes_calib1890(row["tags"]))
    if upper_bound_only and 1885 <= y <= 1890 and "calib1890" in exps:
        exps = [e for e in exps if e != "calib1890"]  # too close to the calibration cutoff for a death bound
    return "train", exps, ""


# ------------------------------------------------------------------------------------------ stage 2: canonicalize


def _worker_init():
    import resource
    cap = 12 * 1024 ** 3  # one pathological score must not take the run down
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))


class _Timeout(Exception):
    pass


def _alarm(_sig, _frm):
    raise _Timeout()


def canon_one(job: tuple[str, str, list[str], str]) -> dict:
    """Worker: kern path -> canonical ABC + stats (cached by content hash)."""
    row_id, path, sigs, cache_dir, fmt = job
    is_kern = fmt == "kern"
    if is_kern:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    elif fmt == "abc":
        from .sources_abc import load_tune
        text = load_tune(path)
    else:
        with open(path, "rb") as fh:
            text = hashlib.sha1(fh.read()).hexdigest()
    h = hashlib.sha1((CODE_VERSION + "\0" + "|".join(sigs) + "\0" + text).encode()).hexdigest()
    cpath = os.path.join(cache_dir, h[:2], h + ".json")
    if os.path.exists(cpath):
        try:
            with open(cpath) as fh:
                res = json.load(fh)
            # chord symbols were mis-read as zero-length chords before 2026-11-21; only files with chord symbols could
            # fail this way (any chord symbol raised), so recomputing exactly these cached failures is sufficient
            if not str(res.get("error", "")).startswith("canon: non-positive duration 0"):
                res["id"] = row_id
                return res
        except json.JSONDecodeError:
            pass  # corrupt cache entry: recompute
    from music21 import converter  # imported in the worker

    from .abc import CanonError, roundtrip_ok, score_to_abc
    res = {"id": row_id, "ok": False}
    t0 = time.time()
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(240)
    try:
        if is_kern:
            text2, n_ed = strip_editorial_accidentals(text, sigs)
            res["editorial_accidentals_stripped"] = n_ed
            # metadata is read separately (mtdata.kern); keep only RDF records for the parser
            text2 = "\n".join(ln for ln in text2.split("\n")
                               if not (ln.startswith("!!") and not ln.startswith("!!!RDF")))
            score = converter.parseData(text2, format="humdrum")
        elif fmt == "abc":
            score = converter.parseData(text, format="abc")
        else:
            score = converter.parse(path, forceSource=True)
        abc_text, st = score_to_abc(score)
        ok, why = roundtrip_ok(score, abc_text)
        res.update(abc=abc_text, notes=st.notes, bars=st.bars, voices=st.voices, dropped_grace=st.dropped_grace,
                   dropped_chord_symbols=st.dropped_chord_symbols, roundtrip=ok, roundtrip_reason=why, ok=ok,
                   error="" if ok else "roundtrip: " + why)
    except _Timeout:
        res["error"] = "timeout"
    except MemoryError:
        res["error"] = "memory cap (12 GB) exceeded"
    except CanonError as exc:
        res["error"] = f"canon: {exc}"
    except Exception as exc:  # noqa: BLE001  (music21 parse errors are many and varied)
        res["error"] = f"parse: {type(exc).__name__}: {str(exc)[:200]}"
    finally:
        signal.alarm(0)
    res["seconds"] = round(time.time() - t0, 2)
    os.makedirs(os.path.dirname(cpath), exist_ok=True)
    tmp = f"{cpath}.{os.getpid()}.tmp"
    with open(tmp, "w") as fh:
        json.dump({k: v for k, v in res.items() if k != "id"}, fh)
    os.replace(tmp, cpath)  # atomic: concurrent runs never leave a half-written cache file
    return res


# ------------------------------------------------------------------------------------------ stage 3: dedup + split

_NOTE_RE = re.compile(r"(\^\^|\^|__|_|=)?([A-Ga-g])([,']*)")


def melody_fingerprint(abc_text: str, n: int = 120) -> str:
    """Transposition-invariant fingerprint: interval sequence of the first n notes of voice 1 (rhythm ignored)."""
    from .abc import decode_events
    ev = decode_events(abc_text)
    v1 = ev[min(ev)]
    tops = [max(m) for (_t, m, _d, tie) in v1 if m]
    # merge tied repeats
    seq = []
    prev_tie = False
    for (_t, m, _d, tie) in v1:
        if not m:
            prev_tie = False
            continue
        if not prev_tie:
            seq.append(max(m))
        prev_tie = tie
    seq = seq[:n] if seq else tops[:n]
    iv = [b - a for a, b in zip(seq, seq[1:])]
    return hashlib.sha1((",".join(map(str, iv)) + f"|{len(ev)}").encode()).hexdigest()[:16]


def melody_windows(abc_text: str, w: int = 24) -> set[int]:
    """Hashes of every w-note window of voice-1 intervals (ties merged): near-duplicate detection across encodings."""
    from .abc import decode_events
    ev = decode_events(abc_text)
    seq, prev_tie = [], False
    for (_t, m, _d, tie) in ev[min(ev)]:
        if not m:
            prev_tie = False
            continue
        if not prev_tie:
            seq.append(max(m))
        prev_tie = tie
    iv = tuple(b - a for a, b in zip(seq, seq[1:]))
    return {hash(iv[i:i + w]) for i in range(0, max(0, len(iv) - w + 1))}


def bar_spans(abc_text: str, k: int = 4) -> set[int]:
    """Transposition-invariant hashes of every k-bar span of the top and bottom voices (intervals + durations).
    Trivial spans (fewer than 6 notes or fewer than 3 distinct pitches) are skipped."""
    from .abc import decode_events
    ev = decode_events(abc_text)
    voices = sorted(ev)
    out: set[int] = set()
    for v in {voices[0], voices[-1]}:
        bars: list[list] = [[]]
        # rebuild bar segmentation from the canonical text: one line = one bar
        per_bar = []
        for ln in abc_text.split("\n"):
            if not ln.startswith("[V:"):
                continue
            seg = [x for x in ln.split("[V:") if x.startswith(f"{v}]")]
            per_bar.append(seg[0] if seg else "")
        t_ev = ev[v]
        # assign events to bars by cumulative duration of each bar segment
        from .abc import _parse_len, UNIT  # noqa: F401
        idx = 0
        bars = []
        for seg in per_bar:
            body = "X:1\nK:C\n[V:1]" + seg.split("]", 1)[1] if "]" in seg else ""
            n = sum(1 for _ in decode_events(body).get(1, [])) if body else 0
            bars.append(t_ev[idx: idx + n])
            idx += n
        prev = None
        enc = []
        for b in bars:
            toks, pitches = [], []
            for (_t, m, d, _tie) in b:
                if m:
                    p = max(m)
                    toks.append((0 if prev is None else p - prev, d))
                    pitches.append(p)
                    prev = p
                else:
                    toks.append(("r", d))
            enc.append((tuple(toks), pitches))
        for i in range(0, len(enc) - k + 1):
            span = enc[i:i + k]
            pitches = [p for _, ps in span for p in ps]
            if len(pitches) < 6 or len(set(pitches)) < 3:
                continue
            toks = [t for tk, _ in span for t in tk]
            first = next((j for j, t in enumerate(toks) if t[0] != "r"), None)
            if first is not None:
                toks[first] = (0, toks[first][1])  # entry interval depends on the preceding bar: neutralize
            out.add(hash(tuple(toks)))
    return out


def near_duplicates(rows: list[dict], rank) -> int:
    """Union works sharing >= 50% of the smaller one's 24-note windows; keep the best-ranked one. Returns removed."""
    from collections import Counter as _C
    cand = [r for r in rows if r["set"] in ("train", "reference") and r.get("_abc")]
    wins = {}
    for r in cand:
        try:
            wins[r["id"]] = melody_windows(r["_abc"])
        except Exception:  # noqa: BLE001
            wins[r["id"]] = set()
    index: dict[int, list[str]] = defaultdict(list)
    for rid, ws in wins.items():
        for h in ws:
            index[h].append(rid)
    parent = {r["id"]: r["id"] for r in cand}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for rid, ws in wins.items():
        if len(ws) < 4:
            continue
        co = _C()
        for h in ws:
            lst = index[h]
            if len(lst) > 50:
                continue
            for other in lst:
                if other != rid:
                    co[other] += 1
        for other, n in co.items():
            if n >= 0.5 * min(len(ws), len(wins[other])):
                parent[find(rid)] = find(other)
    by_id = {r["id"]: r for r in cand}
    groups = defaultdict(list)
    for rid in parent:
        groups[find(rid)].append(by_id[rid])
    removed = 0
    for grp in groups.values():
        if len(grp) < 2:
            continue
        grp.sort(key=rank)
        keep = grp[0]
        for r in grp[1:]:
            r["set"], r["experiments"] = "excluded", []
            r["reason"] = f"near-duplicate of {keep['id']}"
            r["dedup_hash"] = keep["dedup_hash"]
            removed += 1
    return removed


LICENSE_RANK = {"open": 0, "nc": 1, "research_only": 2}
OVERLAP: dict = {}
# composers whose music was largely first printed long after death (so a death-year bound says nothing about
# availability before 1910): Fanny Hensel (most works first published in the 20th century, many after 1980).
POSTHUMOUS = re.compile(r"(?i)hensel|fanny mendelssohn|mendelssohn,? fanny|mendelssohn-hensel")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--extra-rows", action="append", default=[],
                    help="jsonl of pre-canonicalized rows from other source adapters (mtdata.sources_*)")
    args = ap.parse_args(argv)
    out_dir = os.path.join(DATA, "build", args.version)
    os.makedirs(out_dir, exist_ok=True)
    cache_dir = os.path.join(DATA, "work", "canon_cache")

    t0 = time.time()
    rows = kern_rows(os.path.join(DATA, "raw", "github"), args.limit)
    if not args.limit:
        rows += mxl_rows() + abc_rows() + slave_song_rows() + pdmx_rows() + pdmx_reference_rows()
    print(f"registry: {len(rows)} works scanned in {time.time() - t0:.0f}s", file=sys.stderr)
    for r in rows:
        if r["format"] == "musicxml":
            r["tags"] = sorted(set(r["tags"]) | set(tag([r["title"]], source=r["source"],
                                                        art_song=r["source"] == "OpenScore/Lieder")))
        elif r["format"] == "abc":
            r["rhythm"] = r.pop("_rhythm", "")
            r["tags"] = sorted(set(r["tags"]) | set(tag([r["title"]], source=r["source"], rhythm=r["rhythm"])))
        if r.get("first_pub_year") is None and r.get("year") is not None:
            r["tags"] = sorted(set(r["tags"]) | {"first_pub_unknown"})
        r["set"], r["experiments"], r["reason"] = decide(r)
        if r.get("_conv_error"):
            r["set"], r["experiments"], r["reason"] = "excluded", [], "conversion failed: " + r["_conv_error"]
    jobs = [(r["id"], r["source_path"] if r["format"] == "abc" else os.path.join(DATA, r["source_path"]),
             r["editorial_sigs"], cache_dir, r["format"])
            for r in rows if r["set"] in ("train", "reference")]
    print(f"canonicalizing {len(jobs)} works with {args.workers} workers", file=sys.stderr)
    results = {}
    # no max_tasks_per_child: worker replacement deadlocked at exactly workers*N tasks (Python 3.12.12, 2026-11-21)
    with ProcessPoolExecutor(args.workers, initializer=_worker_init) as ex:
        futs = [ex.submit(canon_one, j) for j in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            res = f.result()
            results[res["id"]] = res
            if i % 1000 == 0:
                print(f"  {i}/{len(jobs)} ({time.time() - t0:.0f}s)", file=sys.stderr)

    for extra in args.extra_rows:
        with open(extra) as fh:
            for ln in fh:
                r = json.loads(ln)
                res = r.pop("_canon")
                r["set"], r["experiments"], r["reason"] = decide(r)
                rows.append(r)
                results[r["id"]] = res

    by_id = {r["id"]: r for r in rows}
    for rid, res in results.items():
        r = by_id[rid]
        r["notes"] = res.get("notes")
        r["bars"] = res.get("bars")
        r["voices"] = res.get("voices")
        r["canon_error"] = res.get("error", "")
        if res.get("ok") and r.get("format") in ("kern", "musicxml"):
            if r["format"] == "kern":
                with open(os.path.join(DATA, r["source_path"]), encoding="utf-8", errors="replace") as fh:
                    kn, _kg = kern_note_count(fh.read())
            elif "_ly_notes" in r:
                kn = r["_ly_notes"]  # counted in the LilyPond source, independent of the python-ly conversion
            else:
                kn = mxl_note_count(os.path.join(DATA, r["source_path"]))
            r["src_notes"] = kn
            if abs(kn - (res.get("notes") or 0)) > max(2, 0.005 * kn):
                res["ok"] = False
                res["error"] = f"source parse lossy: source has {kn} notes, parsed {res.get('notes')}"
        if res.get("ok") and re.search(r"M:\d+/(?:32|64|128)\b", res["abc"]):
            res["ok"] = False
            res["error"] = "implausible meter (parse artifact)"
        if res.get("ok") and re.search(r"\(\d\d", res["abc"]):
            # the canonical grammar (model lane guard, model/src/mtmodel/corpus.py) allows tuplet numbers 2-9 only
            res["ok"] = False
            res["error"] = "tuplet of 10 or more notes (outside the canonical ABC grammar)"
        if not res.get("ok"):
            r["reason"] = "canonicalization failed: " + res.get("error", "")
            r["set"] = "excluded" if r["set"] != "reference" else "excluded"
            r["experiments"] = []
        else:
            r["_abc"] = res["abc"]
            try:
                r["dedup_hash"] = melody_fingerprint(res["abc"])
            except Exception as exc:  # noqa: BLE001
                r["dedup_hash"] = None
                r["set"], r["experiments"], r["reason"] = "excluded", [], f"fingerprint failed: {exc}"

    # evaluation-only jazz solo references (Weimar Jazz Database), canonicalized in-process with an event-count gate
    from .abc import decode_events as _dec, score_to_abc as _s2a, roundtrip_ok as _rt
    from .sources_eval import wjd_scores
    for row, sc, n_ev in wjd_scores():
        row["set"], row["experiments"], row["reason"] = decide(row)
        row["notes"] = row["bars"] = row["voices"] = None
        try:
            abc_text, st = _s2a(sc)
            ok, why = _rt(sc, abc_text)
            heads, prev_tie = 0, False
            for (_t, m, _d, tie) in _dec(abc_text)[1]:
                if m and not prev_tie:
                    heads += 1
                prev_tie = bool(m) and tie
            if not ok or heads != n_ev or re.search(r"\(\d\d", abc_text):
                raise ValueError(why or f"{heads} notes vs {n_ev} events or tuplet >= 10")
            row.update(_abc=abc_text, notes=st.notes, bars=st.bars, voices=st.voices, canon_error="",
                       dedup_hash=melody_fingerprint(abc_text), src_notes=n_ev)
        except Exception as exc:  # noqa: BLE001
            row.update(set="excluded", experiments=[], reason=f"canonicalization failed: {exc}", canon_error=str(exc))
        rows.append(row)

    # (c) a genre tag taken from a title must agree with metre and dance rhythm (a 6/8 jig called "...Rags" is not
    # a rag); curated sources (Joplin repo, PDMX whitelist) are exempt. Re-decide affected rows (calib1890 gate).
    curated = ("craigsapp/joplin", "pdmx-v9 (zenodo 15571083)")
    for r in rows:
        if r["set"] != "train" or not r.get("_abc") or r["source"] in curated:
            continue
        hit = {"rag", "cakewalk", "coon_song"} & set(r["tags"])
        if not hit:
            continue
        meters = set(re.findall(r"M:([^\]\n]+)", r["_abc"]))
        duple = meters and meters <= {"2/4", "4/4", "2/2", "C", "C|", "4/8", "2/8"}
        dance = re.search(r"(?i)jig|slide|hornpipe|strathspey|reel|polka|waltz|mazurka|march", r.get("rhythm") or "")
        if not duple or dance:
            r["tags"] = sorted((set(r["tags"]) - {"rag", "cakewalk", "coon_song"}) | {"title_genre_tag_rejected"})
            r["set"], r["experiments"], r["reason"] = decide(r)

    # dedup: within each fingerprint keep one work, preferring reference (so it never also trains), then
    # the most open licence, then the earliest year, then id. Duplicates of a reference work are removed from training.
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        if r.get("dedup_hash") and r["set"] in ("train", "reference"):
            groups[r["dedup_hash"]].append(r)
    n_dup = 0
    for h, grp in groups.items():
        if len(grp) < 2:
            continue
        grp.sort(key=lambda r: (r["set"] != "reference", LICENSE_RANK.get(r["license_class"], 3), r["year"] or 9999,
                                r["id"]))
        keep = grp[0]
        for r in grp[1:]:
            r["set"], r["experiments"] = "excluded", []
            r["reason"] = f"duplicate of {keep['id']}"
            n_dup += 1

    n_near = near_duplicates(rows, lambda r: (r["set"] != "reference", LICENSE_RANK.get(r["license_class"], 3),
                                              r["year"] or 9999, r["id"]))
    print(f"near-duplicates removed: {n_near}", file=sys.stderr)
    n_dup += n_near

    # (b) split by work cluster: works that share any non-trivial, non-formulaic 4-bar span (any transposition) are
    # one cluster and always land in the same split, so held-out works do not share 4 bars with training
    train_rows = [r for r in rows if r["set"] == "train"]
    spans = {}
    for r in train_rows:
        try:
            spans[r["id"]] = bar_spans(r["_abc"])
        except Exception:  # noqa: BLE001
            spans[r["id"]] = set()
    sidx: dict[int, list[str]] = defaultdict(list)
    for rid, ss in spans.items():
        for h in ss:
            sidx[h].append(rid)
    parent = {rid: rid for rid in spans}

    def _find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    formulaic = 0
    for h, lst in sidx.items():
        if len(lst) > 25:  # cadential and scale formulas shared by many unrelated works: not identity evidence
            formulaic += 1
            continue
        for other in lst[1:]:
            parent[_find(other)] = _find(lst[0])
    # also one cluster per (composer surname, normalized title): re-arranged versions of the same work do not share
    # exact 4-bar spans (audit 2026-11-21: Oh! Susanna, Angeline the Baker across splits)
    def _wkey(r):
        comp = (r.get("composer") or "").split(",")[0].strip().lower()
        title = r.get("title") or ""
        quoted = re.findall(r'"([^"]+)"', title)   # 'Stephen C. Foster, "Nelly Bly"' -> 'Nelly Bly' (audit 2026-11-21)
        if quoted:
            title = quoted[0]
        t = re.sub(r"\(.*?\)|\bthe\b|\bde\b|[^a-z0-9 ]", " ", title.lower())
        t = re.sub(r"\b(?:stephen|foster|scott|joplin|composer|version|piano|solo)\b", " ", t)
        t = " ".join(w for w in t.split() if len(w) > 1)
        return (comp, t) if comp and len(t) >= 6 else None
    first_by_key = {}
    for r in train_rows:
        k = _wkey(r)
        if k is None:
            continue
        if k in first_by_key:
            parent[_find(r["id"])] = _find(first_by_key[k])
        else:
            first_by_key[k] = r["id"]
    by_id = {r["id"]: r for r in train_rows}
    clusters = defaultdict(list)
    for rid in parent:
        clusters[_find(rid)].append(rid)
    for root, members in clusters.items():
        key = min(by_id[m]["dedup_hash"] for m in members)
        for m in members:
            by_id[m]["cluster"] = key
    sizes = sorted((len(m) for m in clusters.values()), reverse=True)
    print(f"work clusters: {len(clusters)}; largest {sizes[:5]}; formulaic spans ignored {formulaic}", file=sys.stderr)

    # split by cluster (deterministic): val 5% (loss), test 5% (held-out works for prompts and evaluation)
    def hval(r, salt="split"):
        return int(hashlib.sha1((salt + "\0" + r.get("cluster", r["dedup_hash"])).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    for r in rows:
        if r["set"] == "train":
            hv = hval(r)
            r["split"] = "val" if hv < VAL_FRACTION else ("test" if hv < 2 * VAL_FRACTION else "train")
        elif r["set"] == "reference":
            r["split"] = "reference_post1911"
        else:
            r["split"] = None
    # top-up: every vocabulary tag gets min(20, 25% of its works) in test (the eval lane draws seeded prompts from
    # held-out works); moved works come from train in a fixed hash order
    for t in VOCAB:
        grp = [r for r in rows if r["set"] == "train" and t in r["tags"]]
        want = min(20, len(grp) // 4)
        have = sum(1 for r in grp if r["split"] == "test")
        for r in sorted((r for r in grp if r["split"] == "train"), key=lambda r: hval(r, "topup")):
            if have >= want:
                break
            if r["split"] != "train":
                continue
            mates = [m for m in train_rows if m.get("cluster") == r.get("cluster")]
            if len(mates) > 30:
                continue  # never move a big cluster into test just to fill a tag
            for m in mates:
                m["split"] = "test"
            have += sum(1 for m in mates if t in m["tags"])

    # held-out vs train overlap with the eval lane's metric: share >= 1 four-bar span (formulaic spans included)
    train_spans = set()
    for r in train_rows:
        if r["split"] == "train":
            train_spans |= spans.get(r["id"], set())
    held = [r for r in train_rows if r["split"] in ("val", "test")]
    overlap = sum(1 for r in held if spans.get(r["id"], set()) & train_spans)
    overlap_strict = sum(1 for r in held if any(len(sidx[h]) <= 25 for h in spans.get(r["id"], set()) & train_spans))
    OVERLAP.update(heldout=len(held), share_any_4bar_span=overlap, share_nonformulaic_4bar_span=overlap_strict)
    print(f"held-out sharing a 4-bar span with train: {overlap}/{len(held)} (non-formulaic: {overlap_strict})",
          file=sys.stderr)

    write_outputs(rows, out_dir, n_dup, time.time() - t0)


def record(r: dict) -> dict:
    return {
        "id": r["id"], "source": r["source"], "source_path": r["source_path"], "composer": r["composer"],
        "composer_birth": r["composer_birth"], "composer_death": r["composer_death"], "year": r["year"],
        "year_source": r["year_source"], "first_pub_year": r["first_pub_year"], "license": r["license"],
        "license_class": r["license_class"], "tags": r["tags"], "experiments": r["experiments"],
        "notes": r["notes"], "abc": r["_abc"],
    }


def write_outputs(rows: list[dict], out_dir: str, n_dup: int, secs: float) -> None:
    import pandas as pd
    files = {"train": "train.jsonl", "val": "val.jsonl", "test": "test.jsonl",
             "reference_post1911": os.path.join("eval_only", "reference_post1911.jsonl")}
    os.makedirs(os.path.join(out_dir, "eval_only"), exist_ok=True)
    stale = os.path.join(out_dir, "reference_post1911.jsonl")
    if os.path.exists(stale):
        os.remove(stale)  # older layout: references now live only under eval_only/
    fhs = {k: open(os.path.join(out_dir, v), "w") for k, v in files.items()}
    counts = Counter()
    notes = Counter()
    for r in sorted(rows, key=lambda r: r["id"]):
        sp = r.get("split")
        if sp in fhs:
            fhs[sp].write(json.dumps(record(r), ensure_ascii=False) + "\n")
            counts[sp] += 1
            notes[sp] += r["notes"] or 0
            for e in r["experiments"]:
                counts[f"{sp}:{e}"] += 1
                notes[f"{sp}:{e}"] += r["notes"] or 0
    for fh in fhs.values():
        fh.close()
    reg = pd.DataFrame([{k: v for k, v in r.items() if not k.startswith("_")} for r in rows])
    for col in ("tags", "experiments", "editorial_sigs"):
        if col in reg:
            reg[col] = reg[col].apply(lambda x: ",".join(x) if isinstance(x, list) else (x or ""))
    reg.to_parquet(os.path.join(out_dir, "works.parquet"), index=False)
    reasons = Counter(r["reason"].split(":")[0] if r.get("reason") else r["set"] for r in rows)
    stats = {"works_scanned": len(rows), "duplicates_removed": n_dup, "heldout_train_overlap": OVERLAP,
             "records": dict(counts),
             "notes": dict(notes), "set_counts": dict(Counter(r["set"] for r in rows)),
             "reasons": dict(reasons.most_common()), "seconds": round(secs)}
    with open(os.path.join(out_dir, "scores_stats.json"), "w") as fh:
        json.dump(stats, fh, indent=1)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
