"""Per-experiment files + validation against the model lane's loader.

    uv run python -m mtdata.finalize --version v1 [--loader /path/to/model/src/mtmodel/corpus.py]

The model lane's loader (model/src/mtmodel/corpus.py) raises on any record not marked for the experiment it loads,
so each experiment gets its own files:
  data/build/<v>/{train,val,test,text_train,text_val}.jsonl            main1909 (every record qualifies)
  data/build/<v>/calib1890/{train,val,test,text_train,text_val}.jsonl  the calib1890 subset
Then every record of every file is checked with the loader's own ``check_record`` for that experiment, plus the
canonical-ABC header whitelist. eval_only/reference_post1911.jsonl is never read here except to confirm the loader refuses it.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = ["train.jsonl", "val.jsonl", "test.jsonl", "text_train.jsonl", "text_val.jsonl"]
ABC_ALLOWED_LINE = re.compile(r"^(?:[XMLK]:.*|V:\d+ clef=[\w-]+|\[V:\d+\].*)$")
ABC_FORBIDDEN = re.compile(r'"|![^|]*!|%|\[r:|\[[TRWwNZ]:|^\s*[TRWwNZCSOBHAGPI]:', re.M)


def load_loader(path: str):
    spec = importlib.util.spec_from_file_location("mt_corpus", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1")
    ap.add_argument("--loader", required=True, help="path to model/src/mtmodel/corpus.py (e.g. from git show main:...)")
    args = ap.parse_args(argv)
    bdir = os.path.join(DATA, "build", args.version)
    cdir = os.path.join(bdir, "calib1890")
    os.makedirs(cdir, exist_ok=True)
    loader = load_loader(args.loader)
    report = {}
    # pass 1: run the loader's own guard over every record of every file and list ALL violations before writing
    violations = []
    for f in FILES:
        src = os.path.join(bdir, f)
        with open(src) as fin:
            for i, ln in enumerate(fin, 1):
                r = json.loads(ln)
                for exp in ["main1909"] + (["calib1890"] if "calib1890" in r.get("experiments", []) else []):
                    try:
                        loader.check_record(r, exp, f"{f}:{i}")
                    except Exception as exc:  # noqa: BLE001
                        violations.append(f"{exp}: {exc}")
                if "abc" in r:
                    bad = [ln2 for ln2 in r["abc"].rstrip("\n").split("\n") if not ABC_ALLOWED_LINE.match(ln2)]
                    if bad or ABC_FORBIDDEN.search(r["abc"]):
                        violations.append(f"{f}:{i}: {r['id']}: non-canonical ABC line {bad[:1]}")
        print(f"checked {f}: {len(violations)} violations so far", file=sys.stderr)
    if violations:
        with open(os.path.join(bdir, "finalize_violations.txt"), "w") as fh:
            fh.write("\n".join(violations) + "\n")
        raise SystemExit(f"{len(violations)} violations; see finalize_violations.txt")
    for f in FILES:
        src = os.path.join(bdir, f)
        n_main = n_cal = 0
        with open(src) as fin, open(os.path.join(cdir, f) + ".part", "w") as fout:
            for i, ln in enumerate(fin, 1):
                r = json.loads(ln)
                loader.check_record(r, "main1909", f"{src}:{i}")
                if "abc" in r:
                    for line in r["abc"].rstrip("\n").split("\n"):
                        if not ABC_ALLOWED_LINE.match(line):
                            raise SystemExit(f"{src}:{i}: non-canonical ABC line {line[:60]!r}")
                    if ABC_FORBIDDEN.search(r["abc"]):
                        raise SystemExit(f"{src}:{i}: forbidden ABC construct")
                n_main += 1
                if "calib1890" in r["experiments"]:
                    loader.check_record(r, "calib1890", f"{src}:{i}")
                    fout.write(ln)
                    n_cal += 1
        os.replace(os.path.join(cdir, f) + ".part", os.path.join(cdir, f))
        report[f] = {"main1909": n_main, "calib1890": n_cal}
        print(f, report[f], file=sys.stderr)
    # the loader must refuse the reference file by name
    try:
        loader.check_path(os.path.join(bdir, "eval_only", "reference_post1911.jsonl"))
        raise SystemExit("loader did not refuse reference_post1911.jsonl")
    except loader.LeakageError:
        report["reference_post1911_refused_by_loader"] = True
    with open(os.path.join(bdir, "finalize_report.json"), "w") as fh:
        json.dump(report, fh, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
