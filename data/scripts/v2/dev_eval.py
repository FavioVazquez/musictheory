"""v2 OMR tool tuning: fidelity of one OMR run on the matched dev items against our clean encodings.

  .venv/bin/python -I scripts/v2/dev_eval.py <omr_root> [<omr_root> ...]

For every matched dev item and every exported OMR movement: the best-matching clean movement (kern/MusicXML listed in
dev_sample.csv) by pitch-sequence similarity, then three similarities (difflib ratio, 0-1) on time-ordered notes:
note-level pitch+onset F1 and rhythm-event error rate exactly as FRAME.md amendment A5 defines them (item value over
its OMR movements; no output -> F1 0, rhythm error 1); also the gate readout (sources_omr.omr_gate) for every dev item. Different editions differ a little,
so absolute values are a floor; the comparison between settings on the same items is what counts.
"""
from __future__ import annotations

import csv
import difflib
import json
import os
import sys
from fractions import Fraction

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(DATA, "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mtdata.sources_omr import item_key, omr_gate  # noqa: E402

DEV = os.path.join(DATA, "reports/v2/frame/dev_sample.csv")
_cache: dict[str, list] = {}


def notes(path: str) -> list[tuple[float, int, Fraction]]:
    if path in _cache:
        return _cache[path]
    from music21 import converter
    sc = converter.parse(path, forceSource=True)
    out = []
    for n in sc.flatten().notes:
        if n.duration.isGrace:
            continue
        for p in (n.pitches if n.isChord else [n.pitch]):
            if n.tie is not None and n.tie.type in ("continue", "stop"):
                continue
            out.append((float(n.offset), p.midi, Fraction(n.quarterLength).limit_denominator(48)))
    out.sort()
    _cache[path] = out
    return out


def ratio(a: list, b: list) -> float:
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def compare(o: list, c: list) -> tuple[int, int, int]:
    """FRAME A5: align on MIDI pitch; M = aligned pairs whose onset gap to the previous aligned pair matches;
    rhythm errors = aligned pairs whose duration or relative onset differs. Returns (M, rhythm_errors, aligned)."""
    sm = difflib.SequenceMatcher(None, [x[1] for x in o], [x[1] for x in c], autojunk=False)
    pairs = [(blk.a + k, blk.b + k) for blk in sm.get_matching_blocks() for k in range(blk.size)]
    m = err = 0
    prev = None
    for i, j in pairs:
        onset_ok = prev is None or Fraction(o[i][0] - o[prev[0]][0]).limit_denominator(48) == \
            Fraction(c[j][0] - c[prev[1]][0]).limit_denominator(48)
        m += onset_ok
        err += (not onset_ok) or o[i][2] != c[j][2]
        prev = (i, j)
    return m, err, len(pairs)


def main(roots: list[str]) -> None:
    dev = list(csv.DictReader(open(DEV)))
    report = {}
    for root in roots:
        items, gate = [], {"movements": 0, "pass": 0, "items_with_output": 0, "items": 0}
        for r in dev:
            k = item_key(r["catalogue"], r["item_id"])
            done = os.path.join(root, k, "DONE")
            gate["items"] += 1
            if not os.path.exists(done):
                continue
            st = json.load(open(done))
            mx = [os.path.join(root, k, m) for m in st.get("mxl", [])]
            gate["items_with_output"] += bool(mx)
            for m in mx:
                gate["movements"] += 1
                try:
                    gate["pass"] += omr_gate(m)[0] == ""
                except Exception:  # noqa: BLE001
                    pass
            if r["kind"] != "matched" or not mx:
                if r["kind"] == "matched":
                    items.append({"key": k, "f1": 0.0, "rhythm_err": 1.0, "n": 0})
                continue
            clean = [os.path.join(DATA, p) for p in r["clean"].split(";") if p]
            no, nc, M, err, al = 0, 0, 0, 0, 0
            for m in mx:
                try:
                    o = notes(m)
                except Exception:  # noqa: BLE001
                    continue
                best, bc = -1.0, None
                for c in clean:
                    try:
                        s_ = ratio([x[1] for x in o], [x[1] for x in notes(c)])
                    except Exception:  # noqa: BLE001
                        continue
                    if s_ > best:
                        best, bc = s_, c
                if bc is None:
                    continue
                cn = notes(bc)
                mm, ee, aa = compare(o, cn)
                no, nc, M, err, al = no + len(o), nc + len(cn), M + mm, err + ee, al + aa
            items.append({"key": k, "f1": (2 * M / (no + nc)) if no + nc else 0.0,
                          "rhythm_err": (err / al) if al else 1.0, "n": no})
        mean = {q: round(sum(i[q] for i in items) / len(items), 4) if items else None for q in ("f1", "rhythm_err")}
        report[root] = {"matched_items": len(items), "mean": mean, "gate": gate, "items": items}
        print(os.path.basename(root), json.dumps({"matched": len(items), "mean": mean, "gate": gate}))
    out = os.path.join(DATA, "work/v2/dev_eval.json")
    old = json.load(open(out)) if os.path.exists(out) else {}
    old.update(report)
    json.dump(old, open(out, "w"), indent=1)


def decide(base: str, variants: list[str]) -> None:
    """FRAME A5 adoption rule: mean F1 +2 points AND rhythm error falls vs S0, each with a paired bootstrap CI over
    items (10,000 resamples, seed 20261123), Bonferroni over the variants tested, excluding 0."""
    import random
    rep = json.load(open(os.path.join(DATA, "work/v2/dev_eval.json")))
    b = {i["key"]: i for i in rep[base]["items"]}
    alpha = 0.05 / len(variants)
    out = {}
    for v in variants:
        vi = {i["key"]: i for i in rep[v]["items"]}
        keys = sorted(set(b) & set(vi))
        df = [vi[k]["f1"] - b[k]["f1"] for k in keys]
        dr = [vi[k]["rhythm_err"] - b[k]["rhythm_err"] for k in keys]
        rng = random.Random(20261123)
        bf, br = [], []
        for _ in range(10000):
            idx = [rng.randrange(len(keys)) for _ in keys]
            bf.append(sum(df[i] for i in idx) / len(idx))
            br.append(sum(dr[i] for i in idx) / len(idx))
        bf.sort(), br.sort()
        lo, hi = int(alpha / 2 * 10000), int((1 - alpha / 2) * 10000) - 1
        mf, mr = sum(df) / len(df), sum(dr) / len(dr)
        ok = mf >= 0.02 and bf[lo] > 0 and mr < 0 and br[hi] < 0
        out[v] = {"n": len(keys), "dF1": round(mf, 4), "dF1_ci": [round(bf[lo], 4), round(bf[hi], 4)],
                  "dRhythmErr": round(mr, 4), "dRhythmErr_ci": [round(br[lo], 4), round(br[hi], 4)], "passes": ok}
        print(v, json.dumps(out[v]))
    passing = [v for v in variants if out[v]["passes"]]
    choice = max(passing, key=lambda v: out[v]["dF1"]) if passing else base
    print("ADOPT:", choice)
    json.dump({"base": base, "variants": out, "adopt": choice, "ci_level": 1 - alpha},
              open(os.path.join(DATA, "work/v2/dev_decision.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "--decide":
        decide(sys.argv[2], sys.argv[3:])
    else:
        main(sys.argv[1:])
