"""Check a per-experiment drop patch (mtdata.drop_patch exp_drop): every file byte-identical to the base except the
expected ones, and each text file equals the base minus exactly the expected ids (order kept, no other line changed):
calib1890 files lose every listed id, main1909 files lose the ids listed with experiment main1909.

    python3 -I scripts/verify_calib_patch.py --base v1.4 --new v1.4.1 --ids patches/v1.4.1_calib1890_loc_stamps.jsonl
"""
import argparse, hashlib, json, os, sys

DATA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPECTED_CHANGED = {"calib1890/text_train.jsonl", "calib1890/text_val.jsonl", "audit_logs/doc_actions.jsonl",
                    "text_stats.json", "patch_report.json", "finalize_report.json", "manifest.json", "DATA_REPORT.md"}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()


def files(d):
    out = set()
    for root, _, fs in os.walk(d):
        out |= {os.path.relpath(os.path.join(root, f), d) for f in fs}
    return out


ap = argparse.ArgumentParser()
ap.add_argument("--base"); ap.add_argument("--new"); ap.add_argument("--ids")
a = ap.parse_args()
b, n = (os.path.join(DATA, "build", v) for v in (a.base, a.new))
listed = [json.loads(l) for l in open(os.path.join(DATA, a.ids))]
ids = {r["id"] for r in listed}
main_ids = {r["id"] for r in listed if r.get("experiment", "calib1890") == "main1909"}
expected_changed = set(EXPECTED_CHANGED) | ({"text_train.jsonl", "text_val.jsonl", "text_docs.parquet"} if main_ids else set())
fb, fn = files(b) - {"LEAKAGE_AUDIT.md"}, files(n) - {"LEAKAGE_AUDIT.md"}
rep = {"only_in_base": sorted(fb - fn), "only_in_new": sorted(fn - fb), "identical": [], "differ": []}
for f in sorted(fb & fn):
    (rep["identical"] if sha(os.path.join(b, f)) == sha(os.path.join(n, f)) else rep["differ"]).append(f)
rep["unexpected_differ"] = sorted(set(rep["differ"]) - expected_changed)
extra = 0
rep["removed"] = {}
good = True
for f, want in (("calib1890/text_train.jsonl", ids), ("calib1890/text_val.jsonl", ids),
                ("text_train.jsonl", main_ids), ("text_val.jsonl", main_ids)):
    removed = []
    with open(os.path.join(b, f)) as fb_, open(os.path.join(n, f)) as fn_:
        nl = fn_.readline()
        for bl in fb_:
            if bl == nl:
                nl = fn_.readline()
                continue
            removed.append(bl[8:bl.index('"', 8)])
        if nl:
            extra += 1
    rep["removed"][f] = len(removed)
    good &= set(removed) <= want and len(set(removed)) == len(removed)
    rep.setdefault("_got", set()).update((f.startswith("calib1890/"), x) for x in removed)
got = rep.pop("_got")
good &= {x for c, x in got if c} == ids and {x for c, x in got if not c} == main_ids
rep["removed_equals_list"] = good
rep["new_lines_not_in_base"] = extra
ok = not (rep["only_in_base"] or rep["only_in_new"] or rep["unexpected_differ"]) and rep["removed_equals_list"] and not extra
rep["ok"] = ok
rep["identical_count"] = len(rep.pop("identical"))
print(json.dumps(rep, indent=1))
sys.exit(0 if ok else 1)
