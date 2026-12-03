"""Where did main1909 music_prose go between v1.1/v1.2 and v1.3(.1)? (director question, 2026-11-21)"""
import json, sys, collections, re
B = "build/"
def load(v):
    out = {}
    with open(B + v + "/text_train.jsonl") as fh:
        for ln in fh:
            if '"kind": "music_prose"' not in ln:
                continue
            r = json.loads(ln)
            if r["kind"] != "music_prose":
                continue
            out[r["id"]] = (len(r["text"]), r["experiments"], r.get("year"))
    return out
V = {v: load(v) for v in ("v1.1", "v1.2", "v1.3.1")}
src = lambda i: i.split(":", 1)[0]
for v, d in V.items():
    c = collections.Counter()
    for i, (n, e, y) in d.items():
        c[src(i)] += n
    print(v, "docs", len(d), "chars", sum(c.values()), "tokens~", sum(c.values()) // 4, dict(c))
reason = {}
with open(B + "v1.3.1/audit_logs/doc_actions.jsonl") as fh:
    for ln in fh:
        a = json.loads(ln)
        if a["action"] == "drop" and a["id"] in V["v1.1"]:
            reason[a["id"]] = a["reason"]
lost = {i: V["v1.1"][i][0] for i in V["v1.1"] if i not in V["v1.3.1"]}
lr = collections.Counter(); lrs = collections.Counter()
for i, n in lost.items():
    k = reason.get(i, "?not in doc_actions")
    k = k if not k.startswith("modern-token gate: '") else "gate edge"
    lr[k] += n; lrs[(src(i), k[:40])] += n
print("\nlost music_prose docs v1.1->v1.3.1:", len(lost), "chars", sum(lost.values()))
for k, v in lr.most_common(12): print("  ", k[:90], v)
for k, v in lrs.most_common(12): print("  ", k, v)
shrink = collections.Counter()
for i, (n, e, y) in V["v1.3.1"].items():
    if i in V["v1.1"]:
        shrink[src(i)] += V["v1.1"][i][0] - n
print("\nshrink of kept docs v1.1->v1.3.1 by source:", dict(shrink), "total", sum(shrink.values()))
# gate tokens in music_prose docs (v1.3 gate log)
music = set(V["v1.1"])
tok_lost = collections.Counter(); tok_lines = collections.Counter(); ex = collections.defaultdict(list)
edge_tok = {}
for i, r in reason.items():
    if r.startswith("modern-token gate: '"):
        edge_tok[i] = r.split("'")[1]
for i, t in edge_tok.items():
    k = t.lower()
    import re
    if re.fullmatch(r"(?:19|20)\d\d", k): k = "year 1910-2029"
    tok_lost[k] += lost.get(i, 0)
with open(B + "v1.3.1/audit_logs/modern_gate.jsonl") as fh:
    for ln in fh:
        g = json.loads(ln)
        if g["id"] not in music or g["action"] == "kept_whitelist":
            continue
        k = g["token"].lower()
        if re.fullmatch(r"(?:19|20)\d\d", k): k = "year 1910-2029"
        tok_lines[k] += 1
        if len(ex[k]) < 8: ex[k].append((g["id"], g["line"][:150]))
lost_tok = collections.Counter(); lost_tok_docs = collections.Counter()
with open(B + "v1.3.1/audit_logs/modern_gate.jsonl") as fh:
    seen = collections.defaultdict(set)
    for ln in fh:
        g = json.loads(ln)
        if g["id"] in lost and g["action"] != "kept_whitelist":
            k = g["token"].lower()
            if re.fullmatch(r"(?:19|20)\d\d", k): k = "year 1910-2029"
            seen[g["id"]].add(k)
for i, ks in seen.items():
    for k in ks:
        lost_tok[k] += lost[i]; lost_tok_docs[k] += 1
print("\nlost music_prose docs: tokens present in their gate-removed lines (chars of docs, docs):")
for k, v in lost_tok.most_common(20): print("  ", k, v, lost_tok_docs[k])
print("\nchars of music_prose docs dropped by the edge rule, by edge token:")
for k, v in tok_lost.most_common(15): print("  ", k, v)
print("\nremoved lines in music_prose docs by token:")
for k, v in tok_lines.most_common(15): print("  ", k, v)
json.dump({"examples": ex, "edge_tok": edge_tok, "lost": lost}, open("work/investigate/music_loss.json", "w"))
# biggest lost books
print("\nlargest lost music_prose docs:")
for i, n in sorted(lost.items(), key=lambda x: -x[1])[:15]: print("  ", i, n, reason.get(i, "?")[:80])
