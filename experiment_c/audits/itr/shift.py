"""Read-only, decisive test: for every kern spine with a nonzero, non-octave *ITr in the c1750-v1 build, the share of
its notes in the scale of the piece's main key signature (taken from the other spines) (a) as stored and (b) after
applying the *ITr chromatic shift (that is, if the stored data were written pitch). If the data is sounding pitch,
(a) is high and (b) drops. Octave-only *ITr (c = +-12) cannot be judged by pitch class; those are reported separately."""
import collections, json, re, statistics, sys
from pathlib import Path
build, raw = Path(sys.argv[1]), Path(sys.argv[2])
files = {"c_train": "c1750/train.jsonl", "c_val": "c1750/val.jsonl", "c_test": "c1750/test.jsonl",
         "target": "eval_only/target_1760_1800.jsonl"}
ITR = re.compile(r"^\*ITrd(-?\d+)c(-?\d+)$"); KEY = re.compile(r"^\*k\[([^\]]*)\]$")
PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
def scale(sig):
    s = dict(PC)
    for l, a in re.findall(r"([a-g])([#\-])", sig): s[l] = (PC[l] + (1 if a == "#" else -1)) % 12
    return set(s.values())
def pc(tok):
    if "r" in tok: return None
    m = re.search(r"([a-gA-G])\1*(#+|-+)?", tok)
    if not m: return None
    a = m.group(2) or ""; return (PC[m.group(1).lower()] + (len(a) if a.startswith("#") else -len(a))) % 12
summary = {}
for split, rel in files.items():
    out = {"spines": 0, "rows": set(), "as_stored": [], "if_applied": [], "octave_only_spines": 0, "short": 0}
    for line in open(build / rel):
        r = json.loads(line); sp = r.get("source_path") or ""
        if not sp.endswith(".krn"): continue
        kern, itr, keys, notes = set(), {}, {}, collections.defaultdict(list)
        for l in (raw.parent / sp).read_text(errors="replace").splitlines():
            t = l.split("\t"); w = len(t)
            if l.startswith("**"): kern = {(w, j) for j, x in enumerate(t) if x == "**kern"}
            if l.startswith("*"):
                for j, x in enumerate(t):
                    m = ITR.match(x)
                    if m and int(m.group(2)) != 0: itr[(w, j)] = int(m.group(2))
                    m = KEY.match(x)
                    if m: keys.setdefault((w, j), m.group(1))
            elif l and not l.startswith(("!", "=")):
                for j, x in enumerate(t):
                    if (w, j) in kern:
                        for tok in x.split(" "):
                            v = pc(tok)
                            if v is not None: notes[(w, j)].append(v)
        if not itr: continue
        ref = collections.Counter(v for k, v in keys.items() if k not in itr)
        sc = scale(ref.most_common(1)[0][0]) if ref else None
        for k, c in itr.items():
            out["rows"].add(r["id"])
            if c % 12 == 0: out["octave_only_spines"] += 1; continue
            ns = notes.get(k, [])
            if len(ns) < 20 or sc is None: out["short"] += 1; continue
            out["spines"] += 1
            out["as_stored"].append(sum(n in sc for n in ns) / len(ns))
            out["if_applied"].append(sum(((n + c) % 12) in sc for n in ns) / len(ns))
    f = lambda v: {"median": round(statistics.median(v), 3), "min": round(min(v), 3), "max": round(max(v), 3)} if v else None
    summary[split] = {"rows_with_ITr": len(out["rows"]), "pitch_class_spines": out["spines"],
                      "octave_only_spines": out["octave_only_spines"], "spines_under_20_notes": out["short"],
                      "in_key_as_stored": f(out["as_stored"]), "in_key_if_ITr_applied": f(out["if_applied"]),
                      "spines_where_applying_fits_better": sum(b > a for a, b in zip(out["as_stored"], out["if_applied"]))}
print(json.dumps(summary, indent=1))
