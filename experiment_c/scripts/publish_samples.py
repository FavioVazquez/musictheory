"""Copy Experiment C's model-generated sample pools into results/samples/ for publication with the final report
(owner's "1 yes", via the director, 2026-12-01). Generated pools only, never a corpus-built pool:
c1750-{A,Csel,CN,ckpt10,ckpt30}-s{0,1,2}.

Per pool: check_frozen on the source run first, then every sample file (<sample_id>.abc for each id in the frozen
manifest) copied byte for byte and compared with its source, and
samples/index.jsonl as a path-redacted copy (this machine's experiment_c/ prefix removed, as scripts/redact_frozen.py
does for manifests). results/samples/README.md maps each original index sha256 to the published one;
results/samples/POOLS.json has one row per pool. Refuses on any sha mismatch, any "/home/" left, or a pool that is not
frozen.

Owner's ruling 2026-12-02 (via the director, "Ship minus copies"): a sample is left out when the final analysis's copy
check flagged it (copy_bars >= 4 bars against c_train, is_copy; the analysis already excluded these) or could not parse
it (so it was never copy-checked). The flags come from the final analysis's feature cache, whose ids must equal the
frozen manifest's. The frozen manifests stay as they are: each published pool is its manifest minus the ids listed in
results/samples/REMOVED.tsv.

    vendor/model/.venv/bin/python -I scripts/publish_samples.py   (needs eval's mteval for check_frozen)
"""
import csv
import gzip
import hashlib
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "eval" / "src"))
from mteval.freezing import check_frozen  # noqa: E402
RUNS, FROZEN, RED, OUT = ROOT / "runs", ROOT / "frozen", ROOT / "results" / "frozen", ROOT / "results" / "samples"
CACHE = RUNS / "analysis" / "cache" / "6553d8757a60"  # the final analysis's feature cache (code key of analysis.py etc.)
COPY_BARS = 4.0  # analysis.COPY_BARS (P1 section 6)
POOLS = [(f"c1750-{a}-s{s}", a, d) for a, d in (("A", "gen"), ("Csel", "sel"), ("CN", "sel"), ("ckpt10", "gen"),
                                                ("ckpt30", "gen")) for s in (0, 1, 2)]
ARM = {"A": "A", "Csel": "C", "CN": "C-N (exploratory)", "ckpt10": "A baseline (10% checkpoint)",
       "ckpt30": "A baseline (30% checkpoint)"}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def removals(name: str, ids: set) -> dict:
    """id -> (reason, copy_bars) for the samples the final analysis flagged as copies or could not parse."""
    fs = sorted(CACHE.glob(f"{name}-" + "?" * 16 + ".csv.gz"))
    if len(fs) != 1:
        raise SystemExit(f"{name}: {len(fs)} analysis cache files")
    rows = list(csv.DictReader(gzip.open(fs[0], "rt")))
    if {r["id"] for r in rows} != ids or len(rows) != len(ids):
        raise SystemExit(f"{name}: analysis cache ids differ from the frozen manifest")
    out = {}
    for r in rows:
        if r["error"]:
            out[r["id"]] = ("unparseable (not copy-checked)", "")
        elif r["copy_bars"] not in ("", "nan") and float(r["copy_bars"]) >= COPY_BARS:
            out[r["id"]] = (f"copy of training music (>= {COPY_BARS:g} bars vs c_train)", f"{float(r['copy_bars']):g}")
        elif r["copy_bars"] in ("", "nan"):
            raise SystemExit(f"{name}/{r['id']}: no copy score and no error")
    return out


def main() -> int:
    prefix = (str(ROOT) + "/").encode()
    rows, table, gone = [], [], []
    for name, a, sub in POOLS:
        src = RUNS / sub / name / "samples"
        ok, msg, _ = check_frozen(str(RUNS / sub / name), str(FROZEN))
        if not ok:
            raise SystemExit(f"{name}: not frozen ({msg})")
        man = json.loads((FROZEN / f"{name}.json").read_text())
        red_man = RED / f"{name}.json"
        if not red_man.is_file():
            raise SystemExit(f"{name}: no redacted manifest in results/frozen/")
        idx = (src / "index.jsonl").read_bytes()
        if sha(idx) != man["index_sha256"]:
            raise SystemExit(f"{name}: index.jsonl differs from the frozen manifest")
        dst = OUT / name / "samples"
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        total = 0
        if sorted(f.name for f in src.glob("*.abc")) != sorted(f"{i}.abc" for i in man["samples"]):
            raise SystemExit(f"{name}: sample files differ from the frozen manifest's ids")
        drop = removals(name, set(man["samples"]))
        gone += [(name, i, *drop[i]) for i in sorted(drop)]
        files = sorted(f"{i}.abc" for i in man["samples"] if i not in drop)
        for fn in files:
            b = (src / fn).read_bytes()
            if b"/home/" in b:
                raise SystemExit(f"{name}/{fn}: holds an absolute path; not published")
            (dst / fn).write_bytes(b)
            if (dst / fn).read_bytes() != b:
                raise SystemExit(f"{name}/{fn}: copy differs from its source")
            total += len(b)
        lines = idx.decode().splitlines(keepends=True)
        kept = [ln for ln in lines if json.loads(ln)["sample_id"] not in drop]
        if len(lines) != len(man["samples"]) or len(kept) != len(files):
            raise SystemExit(f"{name}: index rows do not match the manifest")
        ridx = "".join(kept).encode().replace(prefix, b"")
        if b"/home/" in ridx:
            raise SystemExit(f"{name}: an absolute path outside {prefix.decode()} survives in index.jsonl")
        (dst / "index.jsonl").write_bytes(ridx)
        total += len(ridx)
        sums = "".join(f"{sha((dst / fn).read_bytes())}  samples/{fn}\n" for fn in files + ["index.jsonl"])
        (OUT / name / "SHA256SUMS").write_text(sums)  # sha256 of each published file's bytes (sha256sum -c format)
        ck = sorted(json.loads(red_man.read_text())["checkpoints"])
        rows.append({"pool": name, "origin": "generated", "arm": ARM[a], "checkpoint": ck[0] if len(ck) == 1 else ck,
                     "n_samples": len(files), "n_frozen": len(man["samples"]), "n_removed": len(drop),
                     "bytes": total, "manifest": f"results/frozen/{name}.json"})
        table.append((name, sha(idx), sha(ridx)))
    (OUT / "REMOVED.tsv").write_text("pool\tsample_id\treason\tcopied_bars\n" +
                                     "".join(f"{p}\t{i}\t{r}\t{b}\n" for p, i, r, b in gone))
    (OUT / "POOLS.json").write_text(json.dumps(rows, indent=1) + "\n")
    lines = ["# Experiment C sample pools (model-generated only)", "",
             "Every sample file (`<sample_id>.abc`, `%unseen` line included) is byte for byte the file that was frozen",
             "and analysed: `check_frozen` passed on each source pool and each copy was compared with its source before",
             "publishing. `samples/index.jsonl` is a copy with this machine's `experiment_c/` path prefix removed, so",
             "checkpoint paths read relative to `experiment_c/`, and without the rows of removed samples (below);",
             "nothing else changes. `<pool>/SHA256SUMS` lists the",
             "sha256 of every published file's bytes (`cd <pool> && sha256sum -c SHA256SUMS`).", "",
             "The freeze manifests under `results/frozen/` hash something else: per sample, sha256 of",
             "`json.dumps(row, sort_keys=True) + \"\\n\" + text`, where `row` is the sample's original index row and `text` the",
             "file's text. The original row's checkpoint path carried the absolute prefix removed here, so those",
             "per-sample hashes, and `index_sha256`, cannot be recomputed from these files alone; the table below maps",
             "each original index sha256 to the published one (the published index also lacks the removed rows). No corpus-built pool (baselines, nulls, held-out",
             "references) is published. Written by `scripts/publish_samples.py`; `POOLS.json` has one row per pool.", "",
             "| pool | original index.jsonl sha256 | published index.jsonl sha256 |", "|---|---|---|"]
    lines += [f"| {n} | `{o}` | `{p}` |" for n, o, p in table]
    n_copy = sum(1 for g in gone if g[2].startswith("copy"))
    lines += ["", "## Removed samples", "",
              f"{len(gone)} samples are not published (owner's decision, 2026-12-02): {n_copy} that the analysis's copy check",
              f"flagged as copying training music (a span of {COPY_BARS:g} or more bars matching a piece in the training split,",
              "c_train) and " + str(len(gone) - n_copy) + " that could not be parsed, so they could not be copy-checked. The analysis",
              "already excluded copies and unparseable samples, so no result in the report changes. The frozen manifests in",
              "`results/frozen/` are unchanged: each published pool is its manifest minus the ids listed, with the reason",
              "and the copied span in bars, in `REMOVED.tsv`. Csel and CN are both selections from pool C, so a piece removed",
              "from both is listed twice.", "",
              "| pool | frozen | removed: copies | removed: unparseable | published | longest removed copy (bars) |",
              "|---|---|---|---|---|---|"]
    for r in rows:
        g = [x for x in gone if x[0] == r["pool"]]
        c = [float(x[3]) for x in g if x[2].startswith("copy")]
        lines.append(f"| {r['pool']} | {r['n_frozen']} | {len(c)} | {len(g) - len(c)} | {r['n_samples']} | "
                     f"{max(c):g} |" if c else f"| {r['pool']} | {r['n_frozen']} | 0 | {len(g)} | {r['n_samples']} | - |")
    (OUT / "README.md").write_text("\n".join(lines) + "\n")
    print(f"{len(rows)} pools, {sum(r['n_samples'] for r in rows)} samples ({len(gone)} removed), "
          f"{sum(r['bytes'] for r in rows) / 1e6:.1f} MB in {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
