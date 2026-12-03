"""Resumable, sharded leakage scan of a build's text files (input for the leakage-auditor).

Each jsonl file is cut into byte ranges of ~SHARD_BYTES aligned to line starts. Each shard's result is written
atomically to work/audit/<version>/<file>/<shard>.json, so a crash or reboot only costs the shards in flight; a rerun
skips finished shards. Results are tied to the file's manifest sha256 (a different file -> a fresh directory).

Per record: experiments field present and consistent with the file; year vs the experiment cutoff; raw 1910-2029
numbers in the text (independent of textfilter's quantity-word rule, with context examples); pattern families taken
from earlier audits (later-printing ads and series, post-cutoff terms, preservation/library stamps, PG production
notes, reprint/copyright lines, ragtime/cakewalk/coon-song in calib1890); exact text duplicates of val in train.

  uv run python -I -m mtdata.audit_scan --version v1.1 [--workers 24]
  uv run python -I -m mtdata.audit_scan --version v1.1 --summary   # merge finished shards
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool

from .modern_gate import residual_hits

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHARD_BYTES = 256 << 20
MAX_EX = 15          # examples per category per shard
FILES = ["text_val.jsonl", "text_train.jsonl", "calib1890/text_val.jsonl", "calib1890/text_train.jsonl"]
CUTOFF = {"main1909": 1909, "calib1890": 1890}

# pattern families (lowercased text; \n in the decoded text is a real newline)
FAMILIES = {
    "series_ads": r"khaki boys|boy allies|radio boys|aeroplane boys|airplane boys|motor boys|moving picture boys"
                  r"|mary pickford|motion picture actress|film star|movie star|liberty bonds?|u-boats?|\bboche\b",
    "post_cutoff_terms": r"\bjazz\w*|\bjass\b|fox[- ]?trot|\bshimmy\b|world war|great war|\bhitler|bolshevi\w*"
                         r"|\bsoviet|\bnazi\b|\bairplanes?\b|\bmovies?\b|\btalkies?\b|\bradio\b|wireless telephon"
                         r"|television|\bcharleston\b|\bblues\b|tin pan alley|\bragtime\b|\bcake[- ]?walk"
                         r"|twelve[- ]tone|\batonal\w*|gershwin|stravinsk\w*|doughboys?|\barmistice day|hindenburg line"
                         r"|irving berlin|dixieland|be-?bop|swing band|talking pictures?|first world war|league of nations",
    "stamps": r"preservationtechnolog|preserv\w*\s*techn|cranberry township|cranb\w*\s*(?:tw|town)|thomson\s*p[a-z]{1,3}\b"
              r"|1\s*1\s*1\s+thomson|deacidif|keeper\s+proce|bookkeeper process|trealmen|treatment\s*date"
              r"|world leader in paper|paper preserv|digitized by|google|this book is due|date due|due as stamped"
              r"|renewals and recharges|berkeley librar|u\.\s*c\.\s*berkeley|books may be recalled|richmond field"
              r"|shelf\s*m\s*ark|book has been microf|microfilm no|l'in\w*\s+a\s+microfilm|filmed at the reduction"
              r"|brittle books|microreproduction",
    "pg_notes": r"project gutenberg|gutenberg (?:etext|ebook|literary)|produced from (?:scanned )?images"
                r"|generously made available|typographical errors (?:have been|were|corrected|fixed|maintained)"
                r"|corrected without note|transcriber'?s? notes?|distributed proofread|\bpgdp\b|\be-?texts?\b"
                r"|\be-?books?\b|spellings? (?:have|has) been retained|hyphenation has been|file which includes the original illustrations|microreproduction"
                r"|\[tn-?\d*\]|digital library|internet archive|transcribed from the .{0,60}?edition by"
                r"|images of the original pages|text (?:enclosed|surrounded) (?:by|in|between)"
                r"|(?:denoted|indicated|represented|shown|marked) (?:by|with|in) _?underscores|italic text"
                r"|corrections in the errata|errata (?:section|list) (?:below|above)|\[tn\]",
    "modern_tokens": r"\be-?mail\b|[\w.-]+@[\w-]+\.[a-z]{2,}\b|-h\.htm|\.(?:htm|html|zip|pdf)\b|\bhtml\b|https?://"
                     r"|\bwww\.|\bweb\s?site\b|\bpdf\b|\bonline\b|\binternet\b|\bdigiti[sz]ed\b|\bscanned\b",
    "reprint": r"copyright[,.]?\s*(?:©\s*)?(?:19[1-9]\d|20\d\d)|reprinted\s+(?:in\s+)?(?:19[1-9]\d|20\d\d)"
               r"|(?:edition|printing|impression),?\s+(?:19[1-9]\d|20\d\d)|first published\s+(?:in\s+)?19[1-9]\d",
    "date_in_context": r"(?:january|february|march|april|may|june|july|august|september|october|november|december"
                       r"|jan\.|feb\.|aug\.|sept?\.|oct\.|nov\.|dec\.|\bin|copyright|a\.\s*d\.|anno|year)"
                       r",?\s+(?:19[1-9]\d|20[0-2]\d)(?![\d,]|\.\d)",
    "pg_curly_notes": r"\{[^{}]{0,300}?(?:scann|page\s+missing|missing\s+page|pages?\s+(?:is|are)\s+missing|illegible"
                      r"|transcriber|original\s+edition)[^{}]{0,300}?\}",
    "calib_us_popular": r"\bragtime\b|\brag-?time\b|\bcake[- ]?walk|coon[- ]songs?|two[- ]step\b",
}
FAM_RX = {k: re.compile(v) for k, v in FAMILIES.items()}
SCAN_HASH = hashlib.sha1(open(os.path.abspath(__file__), "rb").read() + open(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "modern_gate.py"), "rb").read()).hexdigest()[:8]  # code change -> new results
LATE = re.compile(r"(?<![\d.,/])(19[1-9]\d|20[0-2]\d)(?![\d,]|\.\d)")


def shard_ranges(path: str) -> list[tuple[int, int]]:
    size = os.path.getsize(path)
    cuts = [0]
    with open(path, "rb") as fh:
        pos = SHARD_BYTES
        while pos < size:
            fh.seek(pos)
            fh.readline()
            nxt = fh.tell()
            if nxt >= size:
                break
            cuts.append(nxt)
            pos = nxt + SHARD_BYTES
    cuts.append(size)
    return list(zip(cuts[:-1], cuts[1:]))


def _ctx(text: str, m: re.Match, w: int = 90) -> str:
    return text[max(0, m.start() - w):m.end() + w].replace("\n", " ")


def scan_shard(job: dict) -> str:
    out = job["out"]
    if os.path.exists(out):
        return out
    experiment = "calib1890" if job["file"].startswith("calib1890/") else "main1909"
    val_hashes = set(job["val_hashes"])
    res = {"file": job["file"], "range": job["range"], "records": 0, "by_source": Counter(),
           "violations": Counter(), "hits_docs": defaultdict(Counter), "late_docs": defaultdict(Counter),
           "examples": defaultdict(list), "match_docs": defaultdict(Counter), "hashes": [] if job["keep_hashes"] else None, "val_dup": []}
    with open(job["path"], "rb") as fh:
        fh.seek(job["range"][0])
        while fh.tell() < job["range"][1]:
            line = fh.readline()
            if not line.strip():
                continue
            r = json.loads(line)
            res["records"] += 1
            src = r["id"].split(":", 1)[0]
            res["by_source"][src] += 1
            exps = r.get("experiments")
            if not exps or experiment not in exps:
                res["violations"]["not_marked_for_" + experiment] += 1
            y = r.get("year")
            if not isinstance(y, int) or y > CUTOFF[experiment]:
                res["violations"][f"year_after_{experiment}_cutoff_or_missing"] += 1
                if len(res["examples"]["violation"]) < MAX_EX:
                    res["examples"]["violation"].append({"id": r["id"], "year": y})
            if experiment == "calib1890" and "us_popular_1890s" in (r.get("tags") or []):
                res["violations"]["us_popular_1890s_in_calib1890"] += 1
            text = r.get("text") or ""
            h = hashlib.md5(text.encode()).hexdigest()
            if res["hashes"] is not None:
                res["hashes"].append(h)
            elif h in val_hashes:
                res["val_dup"].append(r["id"])
            low = text.lower()
            for fam, rx in FAM_RX.items():
                if fam == "calib_us_popular" and experiment != "calib1890":
                    continue
                ms = list(rx.finditer(low))
                if not ms:
                    continue
                res["hits_docs"][fam][src] += 1
                for mm in {m.group(0) for m in ms}:
                    res["match_docs"][fam][f"{src}|{mm}"] += 1
                for m in ms[:2]:
                    if len(res["examples"][fam]) < MAX_EX * 4:
                        res["examples"][fam].append({"id": r["id"], "year": y, "match": m.group(0),
                                                     "ctx": _ctx(text, m)})
            gh = residual_hits(text)
            if gh:
                res["violations"]["modern_gate_residual_docs"] += 1
                res["hits_docs"]["modern_gate_residual"][src] += 1
                for tok, ctx in gh[:2]:
                    res["match_docs"]["modern_gate_residual"][f"{src}|{tok.lower()}"] += 1
                    if len(res["examples"]["modern_gate_residual"]) < MAX_EX * 4:
                        res["examples"]["modern_gate_residual"].append({"id": r["id"], "year": y, "match": tok,
                                                                        "ctx": ctx.replace("\n", " ")})
            late = list(LATE.finditer(text))
            n = len(late)
            bucket = "0" if n == 0 else "1" if n == 1 else "2" if n == 2 else "3+"
            res["late_docs"][bucket][src] += 1
            if n and len(res["examples"]["late_years"]) < MAX_EX * 4:
                m = late[0]
                res["examples"]["late_years"].append({"id": r["id"], "year": y, "n": n, "match": m.group(0),
                                                      "ctx": _ctx(text, m, 70)})
    tmp = out + ".part"
    with open(tmp, "w") as fh:
        json.dump(res, fh)
    os.replace(tmp, out)
    return out


def manifest_sha(version: str, f: str) -> str:
    with open(os.path.join(DATA, "build", version, "manifest.json")) as fh:
        return json.load(fh)["files"][f]["sha256"]


def jobs_for(version: str, f: str, val_hashes: list[str], keep_hashes: bool) -> list[dict]:
    path = os.path.join(DATA, "build", version, f)
    sha = manifest_sha(version, f)
    d = os.path.join(DATA, "work", "audit", version, f.replace("/", "__") + "@" + sha[:12] + ".s" + SCAN_HASH)
    os.makedirs(d, exist_ok=True)
    rng_file = os.path.join(d, "ranges.json")
    if os.path.exists(rng_file):
        with open(rng_file) as fh:
            ranges = [tuple(x) for x in json.load(fh)]
    else:
        ranges = shard_ranges(path)
        with open(rng_file + ".part", "w") as fh:
            json.dump(ranges, fh)
        os.replace(rng_file + ".part", rng_file)
    return [{"file": f, "path": path, "range": rg, "out": os.path.join(d, f"{i:04d}.json"),
             "val_hashes": val_hashes, "keep_hashes": keep_hashes} for i, rg in enumerate(ranges)]


def run(version: str, workers: int) -> None:
    for exp_prefix in ("", "calib1890/"):
        vjobs = jobs_for(version, exp_prefix + "text_val.jsonl", [], True)
        for j in vjobs:
            scan_shard(j)
        val_hashes = []
        for j in vjobs:
            with open(j["out"]) as fh:
                val_hashes += json.load(fh)["hashes"]
        tjobs = jobs_for(version, exp_prefix + "text_train.jsonl", val_hashes, False)
        todo = [j for j in tjobs if not os.path.exists(j["out"])]
        print(f"{exp_prefix}text_train.jsonl: {len(tjobs)} shards, {len(todo)} to do", file=sys.stderr, flush=True)
        with Pool(workers) as pool:
            for k, _ in enumerate(pool.imap_unordered(scan_shard, todo), 1):
                if k % 10 == 0 or k == len(todo):
                    print(f"  {k}/{len(todo)}", file=sys.stderr, flush=True)


def summary(version: str) -> dict:
    root = os.path.join(DATA, "work", "audit", version)
    out = {}
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if not os.path.isdir(p) or not d.endswith(".s" + SCAN_HASH):
            continue
        with open(os.path.join(p, "ranges.json")) as fh:
            n_shards = len(json.load(fh))
        parts = sorted(x for x in os.listdir(p) if x[0].isdigit() and x.endswith(".json"))
        agg = {"shards_done": f"{len(parts)}/{n_shards}", "records": 0, "by_source": Counter(),
               "violations": Counter(), "hits_docs": defaultdict(Counter), "late_docs": defaultdict(Counter),
               "val_dup": [], "examples": defaultdict(list), "match_docs": defaultdict(Counter)}
        for x in parts:
            with open(os.path.join(p, x)) as fh:
                r = json.load(fh)
            agg["records"] += r["records"]
            agg["by_source"].update(r["by_source"])
            agg["violations"].update(r["violations"])
            for k, c in r["hits_docs"].items():
                agg["hits_docs"][k].update(c)
            for k, c in r["late_docs"].items():
                agg["late_docs"][k].update(c)
            agg["val_dup"] += r["val_dup"]
            for k, c in r.get("match_docs", {}).items():
                agg["match_docs"][k].update(c)
            for k, ex in r["examples"].items():
                if len(agg["examples"][k]) < 200:
                    agg["examples"][k] += ex[:200 - len(agg["examples"][k])]
        agg["match_docs"] = {k: dict(c.most_common(300)) for k, c in agg["match_docs"].items()}
        out[d] = agg
    with open(os.path.join(root, "summary.json"), "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True)
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    if not a.summary:
        run(a.version, a.workers)
    s = summary(a.version)
    for d, agg in s.items():
        print(d, agg["shards_done"], "records", agg["records"], "violations", dict(agg["violations"]),
              "val_dup", len(agg["val_dup"]))
        for fam, c in agg["hits_docs"].items():
            print("  ", fam, sum(c.values()), dict(c.most_common(6)))
        print("   late-year docs", {b: sum(c.values()) for b, c in sorted(agg["late_docs"].items())})


if __name__ == "__main__":
    main()
