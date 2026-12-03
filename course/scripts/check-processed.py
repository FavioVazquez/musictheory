"""Q-PROCESSED (director 2026-11-27): every processed recording names its method with every parameter and has its original
beside it.

A SOURCES.csv row is processed when its local_path lies under assets/processed/ or its private "source" column starts
"processed:". Each must:
  - carry "processed: <method>, owner pick YYYY-MM-DD ...; original <id> (<path>, sha256 <hex>)" in "source" ("owner rule"
    for a recording processed under a rule the owner approved, director 2026-11-28: the B++A default, spot-checked);
  - have a method whose every step fits scripts/process-audio.py's grammar (each parameter named, with a value);
  - name an original that is a SOURCES row of its own, whose file is under assets/raw and still matches both its row's
    sha256 and the sha256 recorded in the processed row (the original is kept, untouched);
  - have its own file present and matching its sha256;
  - be listed in scripts/processed.tsv with the same method.
Every file under assets/processed/ needs such a row, and every rendered processed.tsv row must be in SOURCES.
Usage: check-processed.py [SOURCES.csv]   |   check-processed.py --selftest  (broken rows must fail)
Exit 1 on any finding.
"""
import csv
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

COURSE = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pa", COURSE / "scripts" / "process-audio.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)

SRC = re.compile(r"^processed: (?P<method>.+?), (?P<pick>owner (?:pick|rule) \d{4}-\d{2}-\d{2}[^;]*); "
                 r"original (?P<of>[\w-]+) \((?P<path>[^,()]+), sha256 (?P<sha>[0-9a-f]{64})\)$")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def findings(rows, listed, files):
    by = {r["id"]: r for r in rows}
    out = []
    proc = [r for r in rows if r.get("local_path", "").startswith("assets/processed/") or r.get("source", "").startswith("processed:")]
    for r in proc:
        pid = r["id"]
        m = SRC.match(r.get("source", ""))
        if not m:
            out.append(f"{pid}: source column is not 'processed: <method>, owner pick|rule <date>; original <id> (<path>, sha256 <hex>)'")
            continue
        try:
            pa.parse(m["method"])
        except SystemExit as e:
            out.append(f"{pid}: {e}")
        o = by.get(m["of"])
        if o is None:
            out.append(f"{pid}: original {m['of']} has no SOURCES row")
        else:
            op = COURSE / o["local_path"]
            if not o["local_path"].startswith("assets/raw/") or o["local_path"] != m["path"]:
                out.append(f"{pid}: original file {o['local_path']} is not the one recorded ({m['path']}) under assets/raw")
            elif not op.exists():
                out.append(f"{pid}: original file {op} is missing")
            elif sha256(op) != o["sha256"] or o["sha256"] != m["sha"]:
                out.append(f"{pid}: original file {op} changed (sha256 differs from its row or from the recorded one)")
        f = COURSE / r.get("local_path", "")
        if not r.get("local_path", "").startswith("assets/processed/") or not f.is_file():
            out.append(f"{pid}: processed file {r.get('local_path')} missing or not under assets/processed/")
        elif sha256(f) != r.get("sha256"):
            out.append(f"{pid}: processed file {f} does not match its sha256")
        if pid not in listed:
            out.append(f"{pid}: not in scripts/processed.tsv")
        elif listed[pid]["method"] != m["method"]:
            out.append(f"{pid}: method differs from scripts/processed.tsv ({listed[pid]['method']!r})")
    known = {r["local_path"] for r in proc}
    for f in files:
        if f not in known:
            out.append(f"{f}: a processed file with no SOURCES row")
    for pid in listed:
        if (COURSE / "assets" / "processed" / f"{pid}.flac").exists() and pid not in by:
            out.append(f"{pid}: rendered but not in SOURCES.csv (run course.sources)")
    return out, len(proc)


def main(argv):
    listed = {r["id"]: r for r in pa.rows()}
    files = sorted(str(p.relative_to(COURSE)) for p in (COURSE / "assets" / "processed").glob("*") if p.is_file()) \
        if (COURSE / "assets" / "processed").is_dir() else []
    path = Path(argv[0]) if argv and argv[0] != "--selftest" else COURSE / "assets" / "SOURCES.csv"
    rows = list(csv.DictReader(open(path, newline="", encoding="utf-8")))
    if argv and argv[0] == "--selftest":
        proc = [r for r in rows if r.get("source", "").startswith("processed:")]
        if not proc:
            sys.exit("selftest: no processed row to break")
        good = proc[0]
        cases = {
            "parameter missing": dict(good, source=re.sub(r" fc=\d+", "", good["source"]) if " fc=" in good["source"]
                                      else good["source"].replace(" mix=0.6", "")),
            "no pick": dict(good, source=re.sub(r", owner (?:pick|rule) [^;]*;", ";", good["source"])),
            "original gone": dict(good, source=re.sub(r"original [\w-]+ ", "original rec-no-such-id ", good["source"])),
            "original changed": dict(good, source=re.sub(r"sha256 [0-9a-f]{64}", "sha256 " + "0" * 64, good["source"])),
            "file changed": dict(good, sha256="0" * 64),
        }
        bad = 0
        for name, row in cases.items():
            f, _ = findings([row if r is good else r for r in rows], listed, files)
            ok = any(x.startswith(good["id"]) for x in f)
            print(f"{'ok  ' if ok else 'FAIL'} selftest: {name} -> {'caught' if ok else 'missed'}")
            bad += not ok
        sys.exit(1 if bad else 0)
    out, n = findings(rows, listed, files)
    for x in out:
        print("FAIL", x)
    print(f"{'ok  ' if not out else 'FAIL'} check-processed: {n} processed recording(s), {len(out)} finding(s)")
    sys.exit(1 if out else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
