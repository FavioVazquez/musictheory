"""Experiment C data split (cutoff 1750-12-31; buffer 1751-1759; targets composed 1760-1800).

Reads data build v1.4.2 READ-ONLY (manifest SHA-256 checked) and writes, under experiment_c/:
  results/split/ids_<set>.txt         sorted record ids per set (c_train, c_val, c_test, target)
  results/split/split_summary.json    counts per decade / composer / source, exclusions by reason, input and output hashes
  results/split/SPLIT.md              the same as tables
  data/build/c1750-v1/c1750/{train,val,test}.jsonl   (only with --write-build) records re-marked experiments=["c1750"]
  data/build/c1750-v1/eval_only/target_1760_1800.jsonl  (--write-build) the held-out targets, under eval_only/ so the
                                          trainer's corpus guard refuses them as training input
  data/build/c1750-v1/manifest.json      (--write-build) sha256 + bytes per file: the data pin of prereg.json

Rules (DESIGN.md section 3, PREREGISTRATION.md section 2):
  availability year  A = max(year, first_pub_year), year = the build's date (composition, publication, collection or
                     composer-death upper bound), first_pub_year when recorded. A record with neither is not in the
                     build (the data lane excluded undated items).
  C pool             A <= 1750. Split membership = the record's v1.4.2 split (train/val/test), which keeps the build's
                     dedup clusters on one side.
  buffer             1751 <= A <= 1759: in neither set.
  target             a named composer and a composition interval inside 1760-1800: year in [1760, 1800] and a lower
                     bound L >= 1760, where L = year when the date is a recorded composition date (!!!ODT), else
                     composer_birth + 15 (unknown birth -> no lower bound -> not a target). Anonymous pieces, folk-song
                     and collection-dated records are never targets.
  lifespan           a birth year is used only from a real lifespan (death known, >= 25 years later, not a
                     half-century placeholder such as 1750-1799) and only if birth + 15 <= the recorded date.
  pool dating       a C-pool record dated only by composer death needs a usable lifespan (lifespan_ok), as targets do
  excluded sources  EXCLUDED_SOURCES (Erk's Liederschatz: 19th-century settings dated by their melodies)
  duplicate guard    a target whose dedup_hash equals a C-pool record's is dropped; copied spans of >= 4 bars against
                     C-train are dropped later (validate.py, eval copy check).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

BUILD = Path("<repo>/data/build/v1.4.2")
MANIFEST_SHA256 = "e7d4f99b5807592e565ac52982604237a2c2a6201eb3354b6268646c91f7fa21"
CUTOFF = 1750
BUFFER = (1751, 1759)
TARGET = (1760, 1800)
MIN_AGE = 15  # composer_birth + MIN_AGE = earliest plausible composition year when no composition date is recorded
EXPERIMENT = "c1750"
BUILD_DIR = Path("data/build/c1750-v1")  # under experiment_c/
ROOT = Path(__file__).resolve().parents[2]  # experiment_c/

# composer strings that name no individual composer (folk, anonymous, editorial labels)
_ANON = re.compile(r"^(anon|anonim|anonymous|unknown|traditional|trad\.?|volks|irische volksweise|neue|neuere|neures|"
                   r"ältere|m\.m\.$)", re.I)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_named(composer: str | None) -> bool:
    if not composer or not composer.strip():
        return False
    c = composer.strip()
    return not _ANON.match(c) and "volks" not in c.lower()


def composer_key(composer: str | None, birth: float | None) -> str:
    """Normalised composer label for counts: 'Surname (birth)'; 'Mozart, Wolfgang Amadeus' == 'Wolfgang Amadeus Mozart'."""
    if not is_named(composer):
        return "(anonymous/folk)"
    c = re.sub(r"&[a-z]+;", "", composer.strip())
    surname = c.split(",")[0].strip() if "," in c else c.split()[-1]
    b = "?" if birth is None or pd.isna(birth) else str(int(birth))
    return f"{surname} ({b})"


def lifespan_ok(birth: int, death: int | None) -> bool:
    """A recorded birth year bounds composition only when it is a real lifespan: death known, at least 25 years
    later, and not a half-century placeholder such as 1700-1799 or 1750-1799 (seen in the Polish archive records)."""
    if death is None or death - birth < 25:
        return False
    return not (birth % 50 == 0 and (death + 1) % 50 == 0)


def _int(x):
    return None if x is None or (isinstance(x, float) and pd.isna(x)) else int(x)


# Sources excluded from every set (leakage audit 2026-11-24, B1): their notes are a later editor's arrangements dated
# by the melody, so the date does not describe the notes.
EXCLUDED_SOURCES = {
    "craigsapp/erk-liederschatz": "Erk's piano settings (Peters, c.1859-1872) dated by their melodies (!!!ODT)",
}


def classify(rec: dict) -> tuple[str, str]:
    """(set, reason) for one record: set in {c_pool, buffer, target, excluded}."""
    if rec.get("source") in EXCLUDED_SOURCES:
        return "excluded", "source excluded: " + EXCLUDED_SOURCES[rec["source"]]
    year, fp = _int(rec.get("year")), _int(rec.get("first_pub_year"))
    dates = [y for y in (year, fp) if y is not None]
    if not dates:
        return "excluded", "undated"
    avail = max(dates)
    if avail <= CUTOFF:
        # one date-evidence rule for the pool (leakage audit 2026-11-24, B2): a date that is only a composer's death
        # counts only when the recorded birth/death is a usable lifespan (same lifespan_ok as for targets). The check
        # sees only span length: it removes impossible or too-short spans (e.g. 1716-1733, 1737-1737), but a floruit
        # of >= 25 years passes (Fierszewicz <1702->1734: 2 records, 306 notes, kept and disclosed; audit draft-2 N1).
        if str(rec.get("year_source") or "").startswith("composer_death"):
            b, d = _int(rec.get("composer_birth")), _int(rec.get("composer_death"))
            if b is None or d is None or not lifespan_ok(b, d):
                return "excluded", "dated only by a composer death that is not a usable lifespan"
        return "c_pool", f"available <= {CUTOFF}"
    if BUFFER[0] <= avail <= BUFFER[1]:
        return "buffer", f"available {BUFFER[0]}-{BUFFER[1]}"
    # target candidates: composition interval inside the window
    ys = str(rec.get("year_source") or "")
    if year is None or not (TARGET[0] <= year <= TARGET[1]):
        return "excluded", "date outside 1760-1800" if year is not None else "no composition date"
    if not is_named(rec.get("composer")):
        return "excluded", "target window but anonymous/folk"
    if ys.startswith("collection") or ys.startswith("essen"):
        return "excluded", "target window but dated by a collection"
    if ys.startswith("!!!ODT"):
        lower = year
    else:
        b, d = _int(rec.get("composer_birth")), _int(rec.get("composer_death"))
        if b is None:
            return "excluded", "target window but no lower bound (birth unknown)"
        if not lifespan_ok(b, d):
            return "excluded", "target window but recorded birth/death is not a usable lifespan"
        lower = b + MIN_AGE
        if lower > year:
            return "excluded", "target window but birth + 15 is after the recorded date (inconsistent dates)"
    if lower < TARGET[0]:
        return "excluded", f"target window but may predate {TARGET[0]} (birth+{MIN_AGE} < {TARGET[0]})"
    return "target", "composed 1760-1800"


def load_records(build: Path) -> list[dict]:
    recs = []
    for split in ("train", "val", "test"):
        with open(build / f"{split}.jsonl") as f:
            for line in f:
                r = json.loads(line)
                r["_split"] = split
                recs.append(r)
    return recs


def decade(y: int | None) -> str:
    return "?" if y is None else f"{(y // 10) * 10}s"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", type=Path, default=BUILD)
    ap.add_argument("--write-build", action="store_true", help="also write build/c1750/*.jsonl and the target file")
    args = ap.parse_args(argv)

    got = sha256(args.build / "manifest.json")
    if got != MANIFEST_SHA256:
        print(f"manifest sha256 {got} != pinned {MANIFEST_SHA256}", file=sys.stderr)
        return 2
    manifest = json.loads((args.build / "manifest.json").read_text())
    inputs = {}
    for name in ("train.jsonl", "val.jsonl", "test.jsonl", "works.parquet"):
        h = sha256(args.build / name)
        if h != manifest["files"][name]["sha256"]:
            print(f"{name}: sha256 {h} differs from the manifest", file=sys.stderr)
            return 2
        inputs[name] = h

    works = pd.read_parquet(args.build / "works.parquet", columns=["id", "cluster", "dedup_hash"])
    dedup_of = dict(zip(works["id"], works["dedup_hash"]))
    recs = load_records(args.build)

    sets: dict[str, list[dict]] = defaultdict(list)
    reasons = Counter()
    for r in recs:
        s, why = classify(r)
        r["_set"], r["_why"] = s, why
        r["_avail"] = max(y for y in (_int(r.get("year")), _int(r.get("first_pub_year"))) if y is not None)
        reasons[(s, why)] += 1
        sets[s].append(r)

    # exact-duplicate guard: drop targets whose dedup_hash equals a C-pool record's. (The build's `cluster` field is
    # not used: it is a chained near-duplicate component, one of 2,180 records linking e.g. Beethoven Op. 18 and
    # Corelli Op. 6.) Copied spans of >= 4 bars against C-train are removed later by validate.py (eval copy check).
    pool_hashes = {dedup_of.get(r["id"]) for r in sets["c_pool"]} - {None}
    kept, dropped = [], []
    for r in sets["target"]:
        (dropped if dedup_of.get(r["id"]) in pool_hashes else kept).append(r)
    sets["target"] = kept
    for r in dropped:
        reasons[("target", "composed 1760-1800")] -= 1
        reasons[("excluded", "target is an exact duplicate (dedup_hash) of a C-pool record")] += 1

    named = {
        "c_train": [r for r in sets["c_pool"] if r["_split"] == "train"],
        "c_val": [r for r in sets["c_pool"] if r["_split"] == "val"],
        "c_test": [r for r in sets["c_pool"] if r["_split"] == "test"],
        "target": sets["target"],
        "buffer": sets["buffer"],
    }

    out = ROOT / "results" / "split"
    out.mkdir(parents=True, exist_ok=True)
    id_hashes = {}
    for k, rs in named.items():
        p = out / f"ids_{k}.txt"
        p.write_text("".join(f"{i}\n" for i in sorted(r["id"] for r in rs)))
        id_hashes[k] = sha256(p)

    def summarise(rs: list[dict]) -> dict:
        by_dec = Counter(decade(r["_avail"] if r["_set"] != "target" else _int(r["year"])) for r in rs)
        by_comp = Counter(composer_key(r.get("composer"), r.get("composer_birth")) for r in rs)
        notes_comp = Counter()
        for r in rs:
            notes_comp[composer_key(r.get("composer"), r.get("composer_birth"))] += int(r.get("notes") or 0)
        by_src = Counter(r["source"] for r in rs)
        by_ys = Counter(re.split(r"[:( ]", str(r.get("year_source") or ""))[0] or "(none)" for r in rs)
        strict = sum(1 for r in rs if r.get("first_pub_year") is not None or str(r.get("year_source", "")).startswith(
            ("!!!ODT", "!!!PDT", "collection", "essen")))
        return {
            "records": len(rs),
            "notes": int(sum(int(r.get("notes") or 0) for r in rs)),
            "by_decade": dict(sorted(by_dec.items())),
            "by_composer": dict(by_comp.most_common()),
            "notes_by_composer": dict(notes_comp.most_common()),
            "by_source": dict(by_src.most_common()),
            "by_date_evidence": dict(by_ys.most_common()),
            "dated_by_more_than_composer_death": strict,
            "first_pub_unknown_tag": sum(1 for r in rs if "first_pub_unknown" in (r.get("tags") or [])),
        }

    summary = {
        "experiment": EXPERIMENT,
        "rule": {"cutoff": CUTOFF, "buffer": list(BUFFER), "target_window": list(TARGET), "min_age": MIN_AGE,
                 "availability": "max(year, first_pub_year)"},
        "build": str(args.build), "manifest_sha256": MANIFEST_SHA256, "input_sha256": inputs,
        "ids_sha256": id_hashes,
        "exclusions": {f"{s}: {w}": n for (s, w), n in sorted(reasons.items()) if n},
        "targets_dropped_as_exact_duplicates": sorted(r["id"] for r in dropped),
        "sets": {k: summarise(rs) for k, rs in named.items()},
    }
    (out / "split_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    write_markdown(summary, out / "SPLIT.md")

    if args.write_build:
        # A data build in the model lane's layout (calib1890-style own subset dir), so the vendored trainer's gates
        # apply: inputs verified against manifest.json, freeze gate on main:docs/expc/, data pin = this manifest.
        broot = ROOT / BUILD_DIR
        bdir, edir = broot / EXPERIMENT, broot / "eval_only"
        bdir.mkdir(parents=True, exist_ok=True)
        edir.mkdir(parents=True, exist_ok=True)
        files = {"c_train": f"{EXPERIMENT}/train.jsonl", "c_val": f"{EXPERIMENT}/val.jsonl",
                 "c_test": f"{EXPERIMENT}/test.jsonl", "target": "eval_only/target_1760_1800.jsonl"}
        man_files = {}
        for k, rel in files.items():
            p = broot / rel
            with open(p, "w") as f:
                for r in sorted(named[k], key=lambda r: r["id"]):
                    o = {kk: v for kk, v in r.items() if not kk.startswith("_")}
                    o["experiments"] = [EXPERIMENT] if k != "target" else ["c1750_target_eval_only"]
                    o["expc_availability_year"] = r["_avail"]
                    o["expc_v142_split"] = r["_split"]
                    f.write(json.dumps(o, ensure_ascii=False) + "\n")
            man_files[rel] = {"bytes": p.stat().st_size, "sha256": sha256(p), "records": len(named[k])}
        manifest = {"version": BUILD_DIR.name, "derived_from": {"build": "v1.4.2", "manifest_sha256": MANIFEST_SHA256},
                    "rule": summary["rule"], "excluded_sources": sorted(EXCLUDED_SOURCES), "ids_sha256": id_hashes,
                    "files": man_files}
        (broot / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
        print(f"manifest {broot / 'manifest.json'} sha256 {sha256(broot / 'manifest.json')}")
    for k, rs in named.items():
        print(f"{k:8s} {len(rs):6d} records {sum(int(r.get('notes') or 0) for r in rs):10d} notes")
    return 0


def write_markdown(s: dict, path: Path) -> None:
    L = [f"# Experiment C split (generated by src/expc/split.py; do not edit)", "",
         f"Build v1.4.2, manifest `{s['manifest_sha256']}`. Rule: availability = max(year, first_pub_year); C pool <= "
         f"{s['rule']['cutoff']}; buffer {s['rule']['buffer'][0]}-{s['rule']['buffer'][1]}; targets composed "
         f"{s['rule']['target_window'][0]}-{s['rule']['target_window'][1]} (lower bound: !!!ODT date or birth + "
         f"{s['rule']['min_age']}).", "",
         "| set | records | notes | dated by more than composer death | first_pub_unknown tag |", "|---|---:|---:|---:|---:|"]
    for k, v in s["sets"].items():
        L.append(f"| {k} | {v['records']:,} | {v['notes']:,} | {v['dated_by_more_than_composer_death']:,} | "
                 f"{v['first_pub_unknown_tag']:,} |")
    L += ["", "## Exclusions and assignments (all 16,560 v1.4.2 main1909 train/val/test records)", "",
          "| set: reason | records |", "|---|---:|"]
    L += [f"| {k} | {n:,} |" for k, n in s["exclusions"].items()]
    for k in ("c_train", "c_val", "c_test", "target"):
        v = s["sets"][k]
        L += ["", f"## {k}: per decade", "", "| decade | records |", "|---|---:|"]
        L += [f"| {d} | {n:,} |" for d, n in v["by_decade"].items()]
        L += ["", f"## {k}: per composer (records, notes)", "", "| composer | records | notes |", "|---|---:|---:|"]
        L += [f"| {c} | {n:,} | {v['notes_by_composer'][c]:,} |" for c, n in v["by_composer"].items()]
        L += ["", f"## {k}: per source", "", "| source | records |", "|---|---:|"]
        L += [f"| {c} | {n:,} |" for c, n in v["by_source"].items()]
    path.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
