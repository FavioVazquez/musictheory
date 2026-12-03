"""Read-only: which rows of the frozen c1750-v1 build come from kern files with *ITr (written-pitch) spines."""
import collections, json, re, sys
from pathlib import Path
build, raw = Path(sys.argv[1]), Path(sys.argv[2])
files = {"c_train": "c1750/train.jsonl", "c_val": "c1750/val.jsonl", "c_test": "c1750/test.jsonl",
         "target": "eval_only/target_1760_1800.jsonl"}
ITR = re.compile(r"^\*ITr(d-?\d+c-?\d+)$")
NAMES = {"d-1c-2": "M2 down (B-flat)", "d-2c-3": "m3 down (A)", "d-4c-7": "P5 down (F)", "d-7c-12": "octave down",
         "d-5c-9": "M6 down (E-flat)", "d-3c-5": "P4 down (G)", "d1c2": "M2 up (D)", "d-6c-10": "m7 down (D, low)",
         "d-6c-11": "M7 down", "d2c3": "m3 up (E-flat)", "d-5c-8": "m6 down (E)", "d0c0": "unison", "d-8c-14": "M9 down"}
out = {"by_split": {}, "by_interval": {}, "by_source": {}, "examples": {}, "kern_rows": {}, "missing_raw": 0}
for split, rel in files.items():
    rows = aff = 0; kern = 0
    ints = collections.Counter(); srcs = collections.Counter(); comps = collections.Counter(); ex = []
    notes_aff = 0
    for line in open(build / rel):
        r = json.loads(line); rows += 1
        sp = r.get("source_path") or ""
        if not sp.endswith((".krn", ".kern")):
            continue
        kern += 1
        p = raw.parent / sp if sp.startswith("raw/") else raw / sp
        if not p.exists():
            out["missing_raw"] += 1; continue
        found = set()
        for l in p.read_text(errors="replace").splitlines():
            if l.startswith("*"):
                for tok in l.split("\t"):
                    m = ITR.match(tok)
                    if m and m.group(1) != "d0c0":
                        found.add(m.group(1))
        if found:
            aff += 1; notes_aff += r.get("notes") or 0
            for f in found: ints[f] += 1
            srcs[r["source"]] += 1; comps[r.get("composer") or "?"] += 1
            if len(ex) < 4: ex.append(r["id"])
    out["by_split"][split] = {"rows": rows, "kern_rows": kern, "affected_rows": aff, "affected_notes": notes_aff}
    out["by_interval"][split] = {f"{k} ({NAMES.get(k, '?')})": v for k, v in ints.most_common()}
    out["by_source"][split] = dict(srcs.most_common()); out["examples"][split] = ex
    out.setdefault("by_composer", {})[split] = dict(comps.most_common(8))
print(json.dumps(out, indent=1))
