"""Read-only: unmarked (no *ITr) horn/trumpet/clarinet spines in the c1750-v1 build. Fit to key as stored vs the best
fit under the usual written-to-sounding shifts; a part stored at written pitch would fit much better shifted."""
import collections, json, re, statistics, sys
from pathlib import Path
build, raw = Path(sys.argv[1]), Path(sys.argv[2])
files = {"c_train": "c1750/train.jsonl", "c_val": "c1750/val.jsonl", "c_test": "c1750/test.jsonl",
         "target": "eval_only/target_1760_1800.jsonl"}
TI = re.compile(r"(?i)(corn|^cor|clarin|clars|^cl\b|clno|clrno|tromp|trump|horn|tromba|lituus|lituo)")
KEY = re.compile(r"^\*k\[([^\]]*)\]$"); PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
SHIFTS = (-9, -8, -7, -5, -4, -3, -2, -1, 1, 2, 3, 5, 7)
def scale(sig):
    s = dict(PC)
    for l, a in re.findall(r"([a-g])([#\-])", sig): s[l] = (PC[l] + (1 if a == "#" else -1)) % 12
    return set(s.values())
def pc(tok):
    if "r" in tok: return None
    m = re.search(r"([a-gA-G])\1*(#+|-+)?", tok)
    if not m: return None
    a = m.group(2) or ""; return (PC[m.group(1).lower()] + (len(a) if a.startswith("#") else -len(a))) % 12
for split, rel in files.items():
    rows = []
    for line in open(build / rel):
        r = json.loads(line); sp = r.get("source_path") or ""
        if not sp.endswith(".krn"): continue
        T = (raw.parent / sp).read_text(errors="replace")
        if re.search(r"\*ITrd-?\d+c-?[1-9]", T): continue
        kern, inst, keys, notes = set(), {}, {}, collections.defaultdict(list)
        for l in T.splitlines():
            t = l.split("\t"); w = len(t)
            if l.startswith("**"): kern = {(w, j) for j, x in enumerate(t) if x == "**kern"}
            if l.startswith("*"):
                for j, x in enumerate(t):
                    if x.startswith("*I") and not x.startswith(("*IC", "*IG", "*ITr")): inst.setdefault((w, j), x[2:].strip('"'))
                    m = KEY.match(x)
                    if m: keys.setdefault((w, j), m.group(1))
            elif l and not l.startswith(("!", "=")):
                for j, x in enumerate(t):
                    if (w, j) in kern:
                        for tok in x.split(" "):
                            v = pc(tok)
                            if v is not None: notes[(w, j)].append(v)
        tr = [k for k, n in inst.items() if TI.search(n) and len(notes.get(k, [])) >= 20]
        ref = collections.Counter(v for k, v in keys.items() if k not in tr and k in kern)
        if not tr or not ref: continue
        sc = scale(ref.most_common(1)[0][0])
        for k in tr:
            ns = notes[k]; a = sum(n in sc for n in ns) / len(ns)
            b, s = max((sum(((n + s) % 12) in sc for n in ns) / len(ns), s) for s in SHIFTS)
            rows.append((Path(sp).name, inst[k], round(a, 3), round(b, 3), s))
    better = [x for x in rows if x[3] > x[2] + 0.05]
    print(split, "unmarked transposing spines:", len(rows), "| a shift fits >0.05 better:", len(better))
    for x in better[:12]: print("   ", x)
