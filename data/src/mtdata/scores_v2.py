"""Build v2 scores: v1.4.2's score records unchanged in content and split, plus the works new in v2
(PREREGISTRATION v2 section 2; reports/v2/FRAME.md). Runs in the release chain after the v2 patch step:

  python -m mtdata.scores_v2 --version v2 [--base-dir build/v1.4.2] [--out build/v2] [--workers 14]

New works (each adapter applies its source's own rules and screens):
  * Mutopia (FRAME a2, A7): mtdata.sources_mutopia, pre-canonicalized by the A7 gates;
  * OMR sample (FRAME section 2): mtdata.sources_omr, minus movements that failed the hand check
    (reports/v2/omr/handcheck.csv, fail == yes);
  * PDMX frame and A4 (FRAME a1, A4): mtdata.sources_pdmx_v2;
  * v2-only kern repositories and kern A4 (FRAME a3, A4): mtdata.kern_v2.
Then, for new works only: the v1.4.2 gates (canonical ABC and round trip, independent note count except Mutopia,
implausible metre, tuplet grammar), build_scores.decide(), the v2 rules (mtdata.v2_rules), the title-genre check of
v1.4.2, exact and near-duplicate dedup against everything (a v1.4.2 record always wins and is never removed), work
clusters with v1.4.2 (a new work in a cluster with v1.4.2 works takes their split; held-out wins a conflict), the
seeded split rule (build_scores.hval) for the rest, the test top-up (new works only, at most half of a category's new
works), and flags on every record: `omr` (and `omr_engine`), `proto_blues` (mtdata.tags.proto_blues).
Writes <out>/{train,val,test}.jsonl, <out>/eval_only/reference_post1911.jsonl, works.parquet, scores_stats.json and
audit_logs/scores_v2.json.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed

from . import build_scores as B
from . import v2_rules
from .tags import VOCAB, proto_blues, tag

DATA = B.DATA
SPLIT_FILES = {"train": "train.jsonl", "val": "val.jsonl", "test": "test.jsonl",
               "reference_post1911": os.path.join("eval_only", "reference_post1911.jsonl")}
HANDCHECK = os.path.join(DATA, "reports", "v2", "omr", "handcheck.csv")
FOUND_DATES = os.path.join(DATA, "reports", "v2", "found_dates.csv")
FOUND_ARR = os.path.join(DATA, "reports", "v2", "found_arrangements.csv")
CUTOFF = {"main1909": 1909, "calib1890": 1890}
SPLIT_PRIORITY = {"test": 0, "val": 1, "train": 2}


def load_base(base_dir: str) -> tuple[list[dict], dict]:
    """v1.4.2 score records (with their split) and works.parquet rows by id."""
    import pandas as pd
    recs = []
    for sp, f in SPLIT_FILES.items():
        with open(os.path.join(base_dir, f), encoding="utf-8") as fh:
            for ln in fh:
                r = json.loads(ln)
                r["_split"] = sp
                recs.append(r)
    w = pd.read_parquet(os.path.join(base_dir, "works.parquet"))
    return recs, {r["id"]: r for r in w.to_dict("records")}


def new_rows(workers: int) -> tuple[list[dict], dict]:
    from .kern_v2 import kern_rows_v2
    from .sources_mutopia import mutopia_rows
    from .sources_omr import omr_rows
    from .sources_pdmx_v2 import pdmx_rows_v2
    log: dict = {}
    rows = []
    mut = mutopia_rows()
    log["mutopia"] = len(mut)
    omr = omr_rows()
    fails, printed = set(), {}
    if os.path.exists(HANDCHECK):
        for h in csv.DictReader(open(HANDCHECK, encoding="utf-8")):
            if h.get("fail") == "yes":
                fails.add(h["id"])
            if re.fullmatch(r"1\d\d\d", (h.get("imprint_year_printed") or "").strip()):
                printed[h["id"]] = int(h["imprint_year_printed"])
    n_imprint = 0
    for r in omr:
        if r["id"] in fails and r["role"] == "train":
            r["role"], r["date_reason"] = "exclude", "failed the OMR hand check (reports/v2/omr/handcheck.csv)"
        # registered imprint rule (FRAME section 2; director 2026-11-24): the scanned edition's own printed imprint
        # beats a catalogue year that contradicts it; exclusion-only, so only a later printed year moves the record
        p = printed.get(r["id"])
        if p is not None and r.get("year") is not None and p > r["year"]:
            r["year_catalogue"] = r["year"]
            r["year"] = r["first_pub_year"] = r["edition_year"] = p
            r["year_source"] += f"; printed imprint {p} on the scan (hand check) beats the catalogue year"
            n_imprint += 1
    pub = _imslp_pubinfo()
    for r in omr:
        # FRAME section 2: tags from mtdata.tags on the catalogue title after admission
        r["tags"] = sorted(set(r["tags"]) | set(tag([r["title"]], source=r["source"])))
        r["_date_text"] = pub.get(r.get("omr_item"), "")
    for r in mut:
        r["_date_text"] = r.get("mutopia_date_field", "")
    log["omr"], log["omr_handcheck_failed"], log["omr_imprint_moved_later"] = len(omr), len(fails), n_imprint
    pd2 = pdmx_rows_v2()
    log["pdmx"] = len(pd2)
    kv2 = kern_rows_v2()
    log["kern_v2"] = len(kv2)
    rows = mut + omr + pd2 + kv2
    log["found_later_date"] = apply_found_dates(rows)
    # director 2026-11-24 ~21:55: a found arrangement (modern material found in the notes, credited or not) is treated
    # like a found later date: excluded. Exclusion-only; reports/v2/found_arrangements.csv gives the evidence per id.
    found_arr = {r["id"]: r for r in csv.DictReader(open(FOUND_ARR, encoding="utf-8"))} if os.path.exists(FOUND_ARR) else {}
    n_arr = 0
    for r in rows:
        f = found_arr.get(r["id"])
        if f and r.get("role") == "train":
            r["role"] = "exclude"
            r["date_reason"] = f"found arrangement: {f['what_was_realised']} ({f['editor']})"
            n_arr += 1
    log["found_arrangement"] = n_arr
    return rows, log


def load_found_dates() -> dict[str, dict]:
    if not os.path.exists(FOUND_DATES):
        return {}
    return {r["id"]: r for r in csv.DictReader(open(FOUND_DATES, encoding="utf-8"))}


def apply_found_dates(rows: list[dict]) -> int:
    """FRAME: a per-work fact-check may only exclude (a found later date). reports/v2/found_dates.csv gives, per new
    record, the underlying work's availability year = max(composition, first publication) from cited sources
    (director 2026-11-24: audit B2 and Q4). Only a year later than the record's moves it; decide() then drops the
    experiments whose cutoff it passes, and finish_found_dates() excludes any record found after 1909 outright (it is
    not made an evaluation reference)."""
    found = load_found_dates()
    # re-audit run 2: a found date belongs to the WORK, so every new copy of it moves (other arrangements of the same
    # work, which dedup would otherwise keep once the listed copy is gone): composer and title patterns, matched
    # against the record's composer field or title (case-insensitive)
    works = [(re.compile(f["work_composer"], re.I), re.compile(f["work_title"], re.I), f)
             for f in found.values() if f.get("work_composer") and f.get("work_title")]

    def match(r):
        if r["id"] in found:
            return found[r["id"]]
        hay = f"{r.get('composer') or ''} {r.get('title') or ''}"
        for c, t, f in works:
            if c.search(hay) and t.search(r.get("title") or ""):
                return f
        return None
    n = 0
    for r in rows:
        f = match(r)
        if not f:
            continue
        y = int(f["availability_year"])
        if r.get("year") is None or y > r["year"]:
            r["year_catalogue"] = r.get("year")
            r["year"] = y
            if r.get("first_pub_year") is None or r["first_pub_year"] < y:
                r["first_pub_year"] = y
            r["year_source"] = f"found later date (fact-check): {f['evidence']}"
            r["_found_later"] = y
            n += 1
    return n


def finish_found_dates(rows: list[dict]) -> None:
    for r in rows:
        y = r.pop("_found_later", None)
        if y is None:
            continue
        if y > CUTOFF["main1909"]:
            r["set"], r["experiments"], r["split"] = "excluded", [], None
            r["reason"] = f"found later date: availability {y} after the main1909 cutoff (fact-check)"
        elif y > CUTOFF["calib1890"] and "calib1890" in (r.get("experiments") or []):
            r["experiments"] = [e for e in r["experiments"] if e != "calib1890"]


def _imslp_pubinfo() -> dict[str, str]:
    """IMSLP item id -> Publisher Information (the raw text the imprint year was read from)."""
    import gzip
    csv.field_size_limit(10 ** 8)
    path = os.path.join(DATA, "reports", "v2", "frame", "imslp_walk.imslp-ia.csv.gz")
    out = {}
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r.get("drawn") == "1":
                out[r["item_id"]] = r["pubinfo"]
    return out


def canonicalize(rows: list[dict], workers: int) -> None:
    """The v1.4.2 gates, as build_scores.main applies them, for rows without a precomputed `_canon`."""
    cache_dir = os.path.join(DATA, "work", "canon_cache")
    for r in rows:
        if r.get("first_pub_year") is None and r.get("year") is not None:
            r["tags"] = sorted(set(r["tags"]) | {"first_pub_unknown"})
        r["set"], r["experiments"], r["reason"] = B.decide(r)
    jobs = [(r["id"], os.path.join(DATA, r["source_path"]), r["editorial_sigs"], cache_dir, r["format"])
            for r in rows if r["set"] in ("train", "reference", "buffer") and "_canon" not in r]
    results = {}
    with ProcessPoolExecutor(workers, initializer=B._worker_init) as ex:
        futs = [ex.submit(B.canon_one, j) for j in jobs]
        for f in as_completed(futs):
            res = f.result()
            results[res["id"]] = res
    for r in rows:
        if "_canon" in r:
            results[r["id"]] = r.pop("_canon")
    for r in rows:
        res = results.get(r["id"])
        if res is None:
            continue
        r["notes"], r["bars"], r["voices"] = res.get("notes"), res.get("bars"), res.get("voices")
        r["canon_error"] = res.get("error", "")
        if res.get("ok") and r["format"] in ("kern", "musicxml"):
            if r["format"] == "kern":
                with open(os.path.join(DATA, r["source_path"]), encoding="utf-8", errors="replace") as fh:
                    kn, _ = B.kern_note_count(fh.read())
            else:
                kn = B.mxl_note_count(os.path.join(DATA, r["source_path"]))
            r["src_notes"] = kn
            if abs(kn - (res.get("notes") or 0)) > max(2, 0.005 * kn):
                res["ok"], res["error"] = False, f"source parse lossy: source has {kn} notes, parsed {res.get('notes')}"
        if res.get("ok") and re.search(r"M:\d+/(?:32|64|128)\b", res["abc"]):
            res["ok"], res["error"] = False, "implausible meter (parse artifact)"
        if res.get("ok") and re.search(r"\(\d\d", res["abc"]):
            res["ok"], res["error"] = False, "tuplet of 10 or more notes (outside the canonical ABC grammar)"
        if not res.get("ok"):
            r["set"], r["experiments"] = "excluded", []
            r["reason"] = "canonicalization failed: " + res.get("error", "")
        else:
            r["_abc"] = res["abc"]
            try:
                r["dedup_hash"] = B.melody_fingerprint(res["abc"])
            except Exception as exc:  # noqa: BLE001
                r["dedup_hash"] = None
                r["set"], r["experiments"], r["reason"] = "excluded", [], f"fingerprint failed: {exc}"
    for r in rows:
        if r["set"] in ("train", "reference", "buffer"):
            v2_rules.apply(r, r.get("_date_text"))
            if r.pop("_redecide", False):
                r["set"], r["experiments"], r["reason"] = B.decide(r)
                v2_rules.apply(r, None)


def title_genre_check(rows: list[dict]) -> int:
    """v1.4.2's check: a rag/cakewalk/coon-song title tag on a piece that is not in duple metre, or is a named
    folk-dance type, is dropped (the title is not the genre)."""
    n = 0
    for r in rows:
        if r["set"] != "train" or not r.get("_abc"):
            continue
        if not {"rag", "cakewalk", "coon_song"} & set(r["tags"]):
            continue
        meters = set(re.findall(r"M:([^\]\n]+)", r["_abc"]))
        duple = meters and meters <= {"2/4", "4/4", "2/2", "C", "C|", "4/8", "2/8"}
        dance = re.search(r"(?i)jig|slide|hornpipe|strathspey|reel|polka|waltz|mazurka|march", r.get("rhythm") or "")
        if not duple or dance:
            r["tags"] = sorted((set(r["tags"]) - {"rag", "cakewalk", "coon_song"}) | {"title_genre_tag_rejected"})
            r["set"], r["experiments"], r["reason"] = B.decide(r)
            n += 1
    return n


def dedup(base: list[dict], new: list[dict]) -> dict:
    """Exact fingerprint and near-duplicate dedup. v1.4.2 records always win and are never removed."""
    base_hash = {r["dedup_hash"]: r["id"] for r in base if r.get("dedup_hash")}
    n_exact_base = n_exact_new = 0
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in new:
        if r["set"] not in ("train", "reference") or not r.get("dedup_hash"):
            continue
        if r["dedup_hash"] in base_hash:
            r["set"], r["experiments"], r["reason"] = "excluded", [], f"duplicate of {base_hash[r['dedup_hash']]} (v1.4.2)"
            n_exact_base += 1
        else:
            groups[r["dedup_hash"]].append(r)
    for grp in groups.values():
        if len(grp) < 2:
            continue
        grp.sort(key=lambda r: (r["set"] != "reference", B.LICENSE_RANK.get(r["license_class"], 3), r["year"] or 9999,
                                r["id"]))
        for r in grp[1:]:
            r["set"], r["experiments"], r["reason"] = "excluded", [], f"duplicate of {grp[0]['id']}"
            n_exact_new += 1
    pool = [dict(r, _is_base=True) for r in base] + new
    snapshot = {r["id"]: (r["set"], r["experiments"], r.get("reason", "")) for r in pool if r.get("_is_base")}
    n_near = B.near_duplicates(pool, lambda r: (not r.get("_is_base"), r["set"] != "reference",
                                                B.LICENSE_RANK.get(r["license_class"], 3), r["year"] or 9999, r["id"]))
    restored = 0
    for r in pool:
        if r.get("_is_base") and r["set"] != snapshot[r["id"]][0]:
            restored += 1   # a new work bridged two v1.4.2 near-duplicates: v1.4.2 records are never removed
    near_new = sum(1 for r in new if str(r.get("reason", "")).startswith("near-duplicate"))
    return {"exact_dup_of_v142": n_exact_base, "exact_dup_among_new": n_exact_new, "near_dup_new_removed": near_new,
            "near_dup_v142_restored": restored, "near_dup_total_marked": n_near}


def clusters_and_split(base: list[dict], new: list[dict], base_split: dict[str, str],
                       policy: str = "amendment5") -> dict:
    """Work clusters over v1.4.2 + new training works (build_scores rule: shared non-formulaic 4-bar span, or same
    composer surname + normalised title). New works in a cluster with v1.4.2 works take their split (held-out wins);
    the rest are split by build_scores.hval on the cluster key."""
    train_new = [r for r in new if r["set"] == "train"]
    train_base = [r for r in base if r["_split"] in ("train", "val", "test")]
    rows = train_base + train_new
    spans: dict[str, set] = {}
    for r in rows:
        try:
            spans[r["id"]] = B.bar_spans(r["_abc"])
        except Exception:  # noqa: BLE001
            spans[r["id"]] = set()
    sidx: dict[int, list[str]] = defaultdict(list)
    for rid, ss in spans.items():
        for h in ss:
            sidx[h].append(rid)
    parent = {rid: rid for rid in spans}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    direct: dict[str, set] = defaultdict(set)   # new work id -> splits of v1.4.2 works it links to directly
    nn: set = set()                              # new-new links (pairs of ids)
    nb: set = set()                              # new-v1.4.2 links (new id, v1.4.2 id)

    def link_group(lst):
        news_ = [x for x in lst if x not in base_split]
        bases_ = [x for x in lst if x in base_split]
        for x in news_:
            for b in bases_:
                nb.add((x, b))
                direct[x].add(base_split[b])
        for ii in range(len(news_)):
            for jj in range(ii + 1, len(news_)):
                nn.add((news_[ii], news_[jj]) if news_[ii] < news_[jj] else (news_[jj], news_[ii]))
    for h, lst in sidx.items():
        if len(lst) > 25:
            continue
        for other in lst[1:]:
            parent[find(other)] = find(lst[0])
        if len(lst) > 1:
            link_group(lst)
    first_by_key: dict = {}
    keyed: dict = defaultdict(list)
    for r in rows:
        for k in _wkeys(r):
            keyed[k].append(r["id"])
            if k in first_by_key:
                parent[find(r["id"])] = find(first_by_key[k])
            else:
                first_by_key[k] = r["id"]
    for k, ids in keyed.items():
        if len(ids) > 1:
            link_group(ids)
    comp: dict[str, list[str]] = defaultdict(list)
    for rid in parent:
        comp[find(rid)].append(rid)
    by_id = {r["id"]: r for r in rows}

    # option D: components over new works only (new-new links, never chained through v1.4.2 works)
    pn = {r["id"]: r["id"] for r in train_new}

    def findn(x):
        while pn[x] != x:
            pn[x] = pn[pn[x]]
            x = pn[x]
        return x
    for a_, b_ in nn:
        pn[findn(a_)] = findn(b_)
    ncomp: dict[str, list[str]] = defaultdict(list)
    for rid in pn:
        ncomp[findn(rid)].append(rid)

    def seeded_of(key):
        hv = int(hashlib.sha1(("split\0" + key).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        return "val" if hv < B.VAL_FRACTION else ("test" if hv < 2 * B.VAL_FRACTION else "train")

    stats = Counter()
    choice: dict[str, dict[str, str]] = {p_: {} for p_ in ("component-heldout", "direct-heldout", "seeded",
                                                          "new-components", "amendment5")}
    cluster_key: dict[str, dict[str, str]] = {"full": {}, "new": {}}
    has_base: dict[str, dict[str, bool]] = {"full": {}, "new": {}}
    for root, members in comp.items():
        bsplits = {base_split[m] for m in members if m in base_split}
        news = [m for m in members if m not in base_split]
        if not news:
            continue
        key = min(by_id[m].get("dedup_hash") or m for m in members)
        sd = seeded_of(key)
        if bsplits:
            stats["new_in_v142_cluster"] += len(news)
            if len(bsplits) > 1:
                stats["new_in_mixed_split_cluster"] += len(news)
        for m in news:
            cluster_key["full"][m], has_base["full"][m] = key, bool(bsplits)
            d = direct.get(m, set())
            choice["component-heldout"][m] = min(bsplits, key=SPLIT_PRIORITY.get) if bsplits else sd
            choice["direct-heldout"][m] = min(d, key=SPLIT_PRIORITY.get) if d else sd
            choice["seeded"][m] = sd
            stats[f"direct_base_splits:{len(d)}"] += 1
    for root, members in ncomp.items():
        key = min(by_id[m].get("dedup_hash") or m for m in members)
        d = set().union(*(direct.get(m, set()) for m in members))
        if d & {"val", "test"}:
            sp_ = "test" if "test" in d else "val"
        elif "train" in d:
            sp_ = "train"
        else:
            sp_ = seeded_of(key)
        # v2 Amendment 5 (docs/v2/PREREGISTRATION.md, main cf65319; amendments.json A5 data_v2.splits):
        # links only to v1.4.2 val/test -> test if any to test else val; only train -> train; none -> seeded;
        # links to v1.4.2 train AND to val or test -> excluded (split integrity)
        a5 = "excluded" if ("train" in d and d & {"val", "test"}) else sp_
        if len(d) > 1:
            stats["new_components_touching_two_v142_splits"] += 1
            stats["new_works_in_components_touching_two_v142_splits"] += len(members)
            kind_ = "excluded_train_and_heldout" if a5 == "excluded" else "val_and_test_only_to_test"
            stats[f"a5_multi_split_components:{kind_}"] += 1
            stats[f"a5_multi_split_works:{kind_}"] += len(members)
        for m in members:
            choice["new-components"][m] = sp_            # sensitivity row "(c) as held-out"
            choice["amendment5"][m] = a5                 # primary
            cluster_key["new"][m], has_base["new"][m] = key, bool(d)
    for pol, ch in choice.items():
        for m, sp_ in ch.items():
            stats[f"policy:{pol}:{sp_}"] += 1
        ex = "excluded"
        stats[f"policy:{pol}:cross_split_new_new_links"] = sum(ch[a_] != ch[b_] and ex not in (ch[a_], ch[b_])
                                                               for a_, b_ in nn)
        stats[f"policy:{pol}:cross_split_new_v142_links"] = sum(ch[x] != base_split[b] and ch[x] != ex
                                                                for x, b in nb)
        stats[f"policy:{pol}:new_train_linked_to_v142_heldout"] = sum(
            ch[x] == "train" and base_split[b] in ("val", "test") for x, b in nb)
        stats[f"policy:{pol}:new_heldout_linked_to_v142_train"] = sum(
            ch[x] in ("val", "test") and base_split[b] == "train" for x, b in nb)
    stats["links_new_new"], stats["links_new_v142"] = len(nn), len(nb)
    kind = "new" if policy in ("new-components", "amendment5") else "full"
    for r in train_new:
        r["cluster"] = cluster_key[kind][r["id"]]
        r["_cluster_has_base"] = has_base[kind][r["id"]]
        sp_ = choice[policy][r["id"]]
        if sp_ == "excluded":
            r["set"], r["experiments"], r["split"] = "excluded", [], None
            r["reason"] = ("split integrity: would share material across a fixed v1.4.2 split boundary (component "
                           "linked to v1.4.2 train and to val or test; v2 Amendment 5)")
        else:
            r["split"] = sp_
        stats[f"split:{sp_}"] += 1
    for r in new:
        if r["set"] == "reference":
            r["split"] = "reference_post1911"
        elif r["set"] != "train":
            r["split"] = None
    return dict(stats)


_PARTICLES = {"van", "von", "de", "da", "di", "del", "della", "der", "den", "du", "la", "le", "y", "zu", "ten", "ter"}


def _surname_tokens(composer: str | None) -> tuple[list[str], bool]:
    import unicodedata
    c = unicodedata.normalize("NFKD", composer or "").encode("ascii", "ignore").decode().lower()
    c = re.sub(r"\(.*?\)|\[.*?\]|\b\d{3,4}\b|\u2013", " ", c)
    comma = "," in c
    part = c.split(",")[0] if comma else c
    toks = [re.sub(r"[^a-z-]", "", t).strip("-") for t in re.split(r"[\s.]+", part)]
    toks = [t for t in toks if len(t.replace("-", "")) > 1]
    toks = [t for t in toks if t not in _PARTICLES] or toks
    return toks, comma


def _surnames(composer: str | None) -> set[str]:
    """All surname keys of a composer string for the A5 title key, so that both name orders meet, compound surnames
    included (director 2026-11-24 rulings on the eval post-draw audit and on build-10 note 1): "Last, First" gives the
    whole surname part joined as one token plus each of its parts ("Saint-Saens, Camille" -> saintsaens, saint, saens;
    "Mendelssohn Bartholdy, Felix" -> mendelssohnbartholdy, mendelssohn, bartholdy); "First Last" gives the last token
    joined and its hyphen parts, plus the last two tokens joined ("Ralph Vaughan Williams" -> williams,
    vaughanwilliams). Accents stripped, dates and particles dropped, one-letter tokens (initials) skipped."""
    toks, comma = _surname_tokens(composer)
    if not toks:
        return set()
    out: set[str] = set()
    if comma:
        out.add("".join(t.replace("-", "") for t in toks))
        for t in toks:
            out |= {p for p in t.split("-") if len(p) > 1}
    else:
        last = toks[-1]
        out.add(last.replace("-", ""))
        out |= {p for p in last.split("-") if len(p) > 1}
        if len(toks) >= 2:
            out.add((toks[-2] + toks[-1]).replace("-", ""))
    return {k for k in out if k}


def _surname(composer: str | None) -> str:
    """Primary surname (first-listed form for "Last, First", last token for "First Last"), hyphens removed."""
    toks, comma = _surname_tokens(composer)
    if not toks:
        return ""
    return (toks[0] if comma else toks[-1]).replace("-", "")


def _wkeys(r) -> list:
    """A5 title keys: (surname, normalised title) for every surname form of the composer."""
    comps = _surnames(r.get("composer"))
    title = r.get("title") or r.get("_title") or ""
    quoted = re.findall(r'"([^"]+)"', title)
    if quoted:
        title = quoted[0]
    t = re.sub(r"\(.*?\)|\bthe\b|\bde\b|[^a-z0-9 ]", " ", title.lower())
    t = re.sub(r"\b(?:stephen|foster|scott|joplin|composer|version|piano|solo)\b", " ", t)
    t = " ".join(w for w in t.split() if len(w) > 1)
    return sorted((c, t) for c in comps) if comps and len(t) >= 6 else []


def topup(base: list[dict], new: list[dict]) -> dict:
    """Seeded tag-only top-up of test to >= 20 held-out works per category where they exist; moves new works only,
    whole clusters only (never a cluster with v1.4.2 members), at most half of a category's new works."""
    moved = {}
    for t in VOCAB:
        have = sum(1 for r in base if r["_split"] == "test" and t in r["tags"]) + \
            sum(1 for r in new if r.get("split") == "test" and t in r["tags"])
        cand_all = [r for r in new if r["set"] == "train" and t in r["tags"]]
        limit = len(cand_all) // 2
        n_moved = 0
        for r in sorted((r for r in cand_all if r.get("split") == "train"),
                        key=lambda r: int(hashlib.sha256(f"20261123:topup:{r['id']}".encode()).hexdigest(), 16)):
            if have >= 20 or n_moved >= limit:
                break
            if r.get("split") != "train" or r.get("_cluster_has_base"):
                continue
            mates = [m for m in new if m.get("cluster") == r.get("cluster") and m.get("split") == "train"]
            if len(mates) > 30 or n_moved + sum(t in m["tags"] for m in mates) > limit:
                continue
            for m in mates:
                m["split"] = "test"
                m["topup"] = t
            have += sum(1 for m in mates if t in m["tags"])
            n_moved += sum(1 for m in mates if t in m["tags"])
        moved[t] = {"held_out_test": have, "moved_new": n_moved, "new_in_category": len(cand_all)}
    return moved



def base_tag_fix(base_works: dict) -> dict[str, list[str]]:
    """Director 2026-11-24 (eval pre-draw tag check findings 3-4, applied to the whole build): a v1.4.2 record keeps
    its content and split, but a `chorale` or `danza` tag that the corrected rules (mtdata.tags: English "choral"
    adjective, collection-level AGN, danza only as the genre name) no longer support is removed. The evidence is
    re-read the way v1.4.2 tagged it (kern reference records, else the title). Removal only. -> {id: removed tags}."""
    from .build_scores import first, read_refs
    out: dict[str, list[str]] = {}
    for rid, w in base_works.items():
        tags = set((w.get("tags") or "").split(",")) if isinstance(w.get("tags"), str) else set(w.get("tags") or [])
        cand = tags & {"chorale", "danza"}
        if not cand:
            continue
        src = w.get("source") or ""
        if w.get("format") == "kern" and w.get("source_path"):
            refs, comments = read_refs(os.path.join(DATA, w["source_path"]))
            title = first(refs, "OTL", "OTL@@DE", "OTL@EN", "OTP") or (comments[0] if comments else "")
            texts = [title] + [v for k in ("OTL", "OTL@@DE", "OTL@EN", "OTP", "OMD", "AGN", "OPR", "GCO")
                               for v in refs.get(k, [])]
            src_key = src.replace("/", "__")
        else:
            texts, src_key = [w.get("title") or ""], src
        now = set(tag(texts, source=src_key, art_song=src == "OpenScore/Lieder"))
        gone = sorted(c for c in cand if c not in now)
        if gone:
            out[rid] = gone
    return out


# director 2026-11-24 (eval's run-8 tag check): v2's PDMX arranger-creator screen applied to every v1.4.2-origin record
# in train/val/test (one registered rule applied uniformly; no other v2 screen is extended to v1.4.2 records).
# BASE_ARRANGER_EXEMPT_ENCODER: whether a field that only credits transcribing/encoding a cited source scan (OpenScore's
# "Transcribed from IMSLP #..." in <creator type="arranger">) counts as an edition credit (exempt) or not.
BASE_ARRANGER_EXEMPT_ENCODER = True
# director 2026-11-24 (refined ruling 1): a transcription/encoding note (the encoder transcribed, encoded or edited a
# cited source: "Transcribed from IMSLP #...", "Transcribed by X from the IMSLP file(s)...", "Originally transcribed by
# ..., then edited by ...", "This score is a part of the OpenScore ... Corpus") is an edition credit and is kept; a
# bare name, or any arrangement, realisation or version wording, excludes
_ENCODER_NOTE = re.compile(r"(?i)^\s*(?:originally\s+)?(?:transcri\w*|encoded|typeset|engraved|entered|input|edited)\b|"
                           r"part of the openscore")
_ARR_WORDING = re.compile(r"(?i)arrang|arranj|\barr\.|adapt|reali[sz]|harmoni[sz]|orchestrat|simplif|\bversion|bearb|"
                          r"reduc|continuo|\bbc\b|b\.c\.")


def is_encoder_note(v: str) -> bool:
    return bool(_ENCODER_NOTE.search(v)) and not _ARR_WORDING.search(v)


def base_arranger_hits(base: list[dict]) -> dict[str, str]:
    """-> {id: arranger text} for v1.4.2 records in train/val/test whose MusicXML has a non-empty arranger creator."""
    import zipfile
    out: dict[str, str] = {}
    for r in base:
        if r["_split"] not in ("train", "val", "test"):
            continue
        p = os.path.join(DATA, r.get("source_path") or "")
        if not p.endswith((".mxl", ".musicxml", ".xml")) or not os.path.exists(p):
            continue
        if p.endswith(".mxl"):
            with zipfile.ZipFile(p) as z:
                data = b"".join(z.read(n) for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                                and not n.startswith("META-INF"))
        else:
            data = open(p, "rb").read()
        vals = [v.decode("utf-8", "replace").strip()
                for v in re.findall(rb'<creator[^>]*type="arranger"[^>]*>([^<]*)<', data)]
        vals = [v for v in vals if v and not (BASE_ARRANGER_EXEMPT_ENCODER and is_encoder_note(v))]
        if vals:
            out[r["id"]] = vals[0][:80]
    return out

def main(argv=None) -> None:
    import pandas as pd
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v2")
    ap.add_argument("--base-dir", default=None, help="build dir holding the v1.4.2 score records (default: the patched build)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--mixed-policy", default="amendment5", choices=["amendment5", "component-heldout", "direct-heldout", "seeded",
                             "new-components"],
                    help="split of a new work clustered with v1.4.2 works (all three are reported)")
    a = ap.parse_args(argv)
    out = a.out or os.path.join(DATA, "build", a.version)
    base_dir = a.base_dir or out
    t0 = time.time()
    base, base_works = load_base(base_dir)
    base_ids = {r["id"] for r in base} | set(base_works)
    arr_hits = base_arranger_hits(base)
    base_excluded = {}
    for r in base:
        if r["id"] in arr_hits:
            base_excluded[r["id"]] = r["_split"]
            bw = base_works.setdefault(r["id"], {"id": r["id"]})
            bw["set"], bw["experiments"], bw["split"] = "excluded", "", None
            bw["reason"] = f"arrangement credit (creator arranger, v2 screen on v1.4.2 records): {arr_hits[r['id']]}"
    base = [r for r in base if r["id"] not in base_excluded]
    base_split = {r["id"]: r["_split"] for r in base if r["_split"] in ("train", "val", "test")}
    for r in base:
        r["_abc"] = r["abc"]
        r["dedup_hash"] = base_works.get(r["id"], {}).get("dedup_hash")
        r["_title"] = base_works.get(r["id"], {}).get("title")
        r["set"] = "reference" if r["_split"] == "reference_post1911" else "train"
        r["license_class"] = r.get("license_class") or base_works.get(r["id"], {}).get("license_class")
    rows, log = new_rows(a.workers)
    already = [r for r in rows if r["id"] in base_ids]
    rows = [r for r in rows if r["id"] not in base_ids]
    log["already_in_v142_by_id"] = len(already)
    canonicalize(rows, a.workers)
    finish_found_dates(rows)
    log["title_genre_rejected"] = title_genre_check(rows)
    log["dedup"] = dedup(base, rows)
    log["split"] = clusters_and_split(base, rows, base_split, a.mixed_policy)
    log["mixed_policy"] = a.mixed_policy
    log["topup"] = topup(base, rows)

    os.makedirs(os.path.join(out, "eval_only"), exist_ok=True)
    os.makedirs(os.path.join(out, "audit_logs"), exist_ok=True)
    fhs = {k: open(os.path.join(out, v) + ".tmp", "w", encoding="utf-8") for k, v in SPLIT_FILES.items()}
    counts, notes = Counter(), Counter()
    recs = []
    tag_fix = base_tag_fix(base_works)
    log["v142_tags_removed"] = {rid: g for rid, g in sorted(tag_fix.items())}
    for rid, gone in tag_fix.items():
        bw = base_works[rid]
        cur = bw["tags"].split(",") if isinstance(bw.get("tags"), str) else list(bw.get("tags") or [])
        bw["tags"] = ",".join(t for t in cur if t not in gone)
    for r in base:
        rec = {k: v for k, v in r.items() if not k.startswith("_") and k not in ("set", "dedup_hash")}
        if r["id"] in tag_fix:
            rec["tags"] = [t for t in rec.get("tags", []) if t not in tag_fix[r["id"]]]
        rec["omr"] = False
        rec["proto_blues"] = proto_blues(rec.get("title") or base_works.get(r["id"], {}).get("title"), rec.get("year"))
        recs.append((r["_split"], rec))
    for r in rows:
        if r.get("split") not in fhs:
            continue
        rec = B.record(r)
        rec["omr"] = bool(r.get("omr"))
        if rec["omr"]:
            rec["omr_engine"] = r.get("omr_engine")
        rec["proto_blues"] = proto_blues(r.get("title"), r.get("year"))
        recs.append((r["split"], rec))
    for sp, rec in sorted(recs, key=lambda x: x[1]["id"]):
        fhs[sp].write(json.dumps(rec, ensure_ascii=False) + "\n")
        counts[sp] += 1
        notes[sp] += rec.get("notes") or 0
        for e in rec.get("experiments", []):
            counts[f"{sp}:{e}"] += 1
            notes[f"{sp}:{e}"] += rec.get("notes") or 0
    for k, fh in fhs.items():
        fh.close()
        os.replace(os.path.join(out, SPLIT_FILES[k]) + ".tmp", os.path.join(out, SPLIT_FILES[k]))

    # check: no v1.4.2 record changes split (read back from the written files)
    log["v142_excluded_arranger"] = {i: sp for i, sp in sorted(base_excluded.items())}
    orig = {r["id"]: r["_split"] for r in base}
    moved_base = 0
    seen = 0
    for sp, f in SPLIT_FILES.items():
        for ln in open(os.path.join(out, f), encoding="utf-8"):
            rid = json.loads(ln)["id"]
            if rid in orig:
                seen += 1
                moved_base += orig[rid] != sp
    log["v142_records_written"], log["v142_records_in_input"] = seen, len(orig)
    log["v142_records_changed_split"] = moved_base
    if moved_base or seen != len(orig):
        raise SystemExit(f"v1.4.2 records changed: moved {moved_base}, written {seen} of {len(orig)}")

    def flat(r):
        d = {k: v for k, v in r.items() if not k.startswith("_")}
        for col in ("tags", "experiments", "editorial_sigs"):
            if isinstance(d.get(col), list):
                d[col] = ",".join(d[col])
        return d
    new_df = pd.DataFrame([dict(flat(r), v2_new=True, omr=bool(r.get("omr")),
                                proto_blues=proto_blues(r.get("title"), r.get("year"))) for r in rows])
    base_df = pd.DataFrame([dict(w, v2_new=False, omr=False) for w in base_works.values()])
    allw = pd.concat([base_df, new_df], ignore_index=True)
    for c in allw.columns:
        if allw[c].dtype == object:
            allw[c] = allw[c].map(lambda x: x if x is None or isinstance(x, (str, bytes)) else
                                  (json.dumps(x) if isinstance(x, (list, dict)) else str(x)))
    allw.to_parquet(os.path.join(out, "works.parquet"), index=False)
    by_src = Counter((r["source"].split(":")[0] if r["source"].startswith("omr:") else r["source"], r.get("split"))
                     for r in rows if r.get("split"))
    stats = {"base": os.path.relpath(base_dir, DATA), "records": dict(counts), "notes": dict(notes),
             "new_works_scanned": len(rows), "new_set_counts": dict(Counter(r["set"] for r in rows)),
             "new_by_source_split": {f"{s} {sp}": n for (s, sp), n in sorted(by_src.items())},
             "new_reasons": dict(Counter((r.get("reason") or r["set"]).split(":")[0][:60] for r in rows).most_common(40)),
             "log": log, "proto_blues_ids": sorted(rec["id"] for _, rec in recs if rec["proto_blues"]),
             "seconds": round(time.time() - t0)}
    json.dump(stats, open(os.path.join(out, "scores_stats.json"), "w"), indent=1)
    json.dump(stats, open(os.path.join(out, "audit_logs", "scores_v2.json"), "w"), indent=1)
    print(json.dumps({k: stats[k] for k in ("records", "new_set_counts", "log")}, indent=1))


if __name__ == "__main__":
    main()
