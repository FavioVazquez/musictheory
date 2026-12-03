"""Diagnostic (read-only, director 2026-11-27): score rows whose Humdrum source carries a non-zero *ITr, and whether
the encoded notes of those parts are at sounding or at written pitch.

The kern->ABC converter (mtdata.build_scores, music21 10.5.2) ignores *ITr: music21's humdrum spineParser keeps it as
a MiscTandem ("TODO: DO SOMETHING WITH TRANSPOSING INSTRUMENTS"). So the ABC carries each part at its encoded pitch.
Whether that is wrong depends on the encoding. *ITr records the instrument's transposition; the encoded notes may be at
sounding pitch (nothing to do) or at written pitch (the ABC is off by the interval). This script tests every *ITr part:

  * harmony (non-octave intervals): share of the part's note attacks whose pitch class sounds in another, non-*ITr
    **kern spine on the same line, as encoded, shifted by +ITr, and shifted by -ITr. The best fit by >= 0.15 with at
    least 20 attacks decides: "sounding", "written (+ITr)" or "written (-ITr)"; otherwise "unclear"/"too few".
  * register (octave intervals, |c| = 12, where pitch class cannot tell): a part notated an octave above sounding
    (d > 0: tenor in treble clef, double bass) is "sounding" when its mean encoded MIDI pitch is <= 67; a part notated
    an octave below (d < 0: piccolo) when it is >= 79; else "unclear (register)".
  * key signature (tie-break only): when harmony gives "unclear" or "too few", a part whose *k[] equals the concert key
    moved by the interval (written key = concert key - fifths(ITr)) is "written (+ITr, key signature)", and one whose
    *k[] equals the concert key is "sounding (key signature)".

A file is "written" when any of its parts is written, "sounding" when all are sounding, else "untested". Never writes
to a build.

  .venv/bin/python -I scripts/v2/itr_count.py --out reports/v2/itr [--expc <c1750-v1 build dir>]

A row counts in itr_declared_rows when its file declares a non-zero *ITr on a **kern spine, and in itr_rows when
such a part also has notes. Writes <out>/itr_rows.csv (itr_rows row x split, with the file verdict), <out>/itr_parts.csv (one line per *ITr part
of each affected file) and <out>/itr_summary.json.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
from collections import Counter, defaultdict

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ITR = re.compile(r"^\*ITrd(-?\d+)c(-?\d+)$")
NAME = re.compile(r'^\*I"(.*)$')
KEY = re.compile(r"^\*k\[([a-gA-G#\-n]*)\]$")
NOTE = re.compile(r"([a-gA-G])(\1*)([#\-n]*)")
PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
MARGIN, MIN_N, OCT_UP_MAX, OCT_DOWN_MIN = 0.15, 20, 67, 79
_REF = [0, 2, 4, 5, 7, 9, 11]
_NUM = ["unison", "2nd", "3rd", "4th", "5th", "6th", "7th", "octave", "9th", "10th", "11th", "12th", "13th"]


def interval_name(d: int, c: int) -> str:
    """Humdrum d<diatonic>c<chromatic> -> e.g. 'up perfect octave', 'down major 2nd'."""
    if d == 0 and c == 0:
        return "none"
    sign = -1 if (d < 0 or (d == 0 and c < 0)) else 1
    ad, ac = abs(d), sign * c
    octs, simple = divmod(ad, 7)
    diff = ac - 12 * octs - _REF[simple]
    if simple in (0, 3, 4):
        q = {0: "perfect", -1: "diminished", 1: "augmented"}.get(diff, f"odd({diff:+d})")
    else:
        q = {0: "major", -1: "minor", -2: "diminished", 1: "augmented"}.get(diff, f"odd({diff:+d})")
    return f"{'up' if sign > 0 else 'down'} {q} {_NUM[ad] if ad < len(_NUM) else f'{ad + 1}th'}"


def midis(tok: str) -> list[int]:
    out = []
    for sub in tok.split(" "):
        if "r" in sub or sub in (".", ""):
            continue
        m = NOTE.search(sub)
        if m:
            letter, n = m.group(1), 1 + len(m.group(2))
            octave = 3 + n if letter.islower() else 4 - n
            out.append(12 * (octave + 1) + PC[letter.lower()] + m.group(3).count("#") - m.group(3).count("-"))
    return out


def fifths(d: int, c: int) -> int:
    """Line-of-fifths size of an interval (P5 = 1, M2 = 2, m3 = -3, P8 = 0)."""
    return 7 * c - 12 * d


def key_evidence(d: int, c: int, key: int | None, concert: int | None) -> str:
    """'written' when the part's key signature is the concert key moved by the *ITr interval (sounding = written +
    ITr, so written key = concert - fifths), 'sounding' when it equals the concert key, else ''."""
    f = fifths(d, c)
    if key is None or concert is None or f == 0:
        return ""
    return "written" if key == concert - f else "sounding" if key == concert else ""


def classify(d: int, c: int, n: int, a: int, up: int, down: int, mean: float | None, key_ev: str = "") -> str:
    """Harmony first; when it cannot decide, a key signature that matches the written transposition decides."""
    cl = _classify(d, c, n, a, up, down, mean)
    if cl in ("unclear", "too few") and key_ev == "written":
        return "written (+ITr, key signature)"
    if cl in ("unclear", "too few") and key_ev == "sounding":
        return "sounding (key signature)"
    return cl


def _classify(d: int, c: int, n: int, a: int, up: int, down: int, mean: float | None) -> str:
    if abs(c) == 12:
        if mean is None:
            return "too few"
        if d > 0:
            return "sounding" if mean <= OCT_UP_MAX else "unclear (register)"
        return "sounding" if mean >= OCT_DOWN_MIN else "unclear (register)"
    if n < MIN_N:
        return "too few"
    a, up, down = a / n, up / n, down / n
    if a >= max(up, down) + MARGIN:
        return "sounding"
    if up >= max(a, down) + MARGIN:
        return "written (+ITr)"
    if down >= max(a, up) + MARGIN:
        return "written (-ITr)"
    return "unclear"


_cache: dict[str, dict] = {}


def analyse(path: str) -> dict:
    """Spine-tracked pass over one Humdrum file. "declared": non-zero *ITr values on **kern spines; "itr": those of
    parts that have at least one note (a tacet part with an *ITr changes nothing); "parts"; "verdict"."""
    if path in _cache:
        return _cache[path]
    types: list[str] = []
    state: list[tuple | None] = []        # per column: (part_id, d, c) of the active non-zero *ITr, or None
    names: list[str] = []
    keys: list[int | None] = []          # per column: key signature in fifths (+sharps, -flats), None before *k[]
    parts: dict[tuple, dict] = {}
    declared: set[tuple[int, int]] = set()
    for ln_no, ln in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        ln = ln.rstrip("\n")
        if not ln or ln.startswith("!"):
            continue
        toks = ln.split("\t")
        if ln.startswith("**") and not types:
            types, state, names, keys = toks[:], [None] * len(toks), [""] * len(toks), [None] * len(toks)
            continue
        if len(toks) != len(types):
            continue  # malformed line: skip rather than guess
        if ln.startswith("*"):
            nt, ns, nn, nk, i = [], [], [], [], 0
            while i < len(toks):
                t = toks[i]
                if t == "*^":
                    nt += [types[i]] * 2; ns += [state[i]] * 2; nn += [names[i]] * 2; nk += [keys[i]] * 2
                elif t == "*v":
                    j = i
                    while j + 1 < len(toks) and toks[j + 1] == "*v":
                        j += 1
                    nt.append(types[i]); ns.append(state[i]); nn.append(names[i]); nk.append(keys[i])
                    i = j
                elif t == "*-":
                    pass
                elif t.startswith("**"):
                    nt.append(t); ns.append(None); nn.append(""); nk.append(None)
                else:
                    m, mn, mk = ITR.match(t), NAME.match(t), KEY.match(t)
                    s = state[i]
                    if m and types[i] == "**kern":
                        d, c = int(m.group(1)), int(m.group(2))
                        s = None if (d, c) == (0, 0) else ((ln_no, i), d, c)
                        if s:
                            declared.add((d, c))
                    nt.append(types[i]); ns.append(s); nn.append(mn.group(1) if mn and not names[i] else names[i])
                    nk.append(mk.group(1).count("#") - mk.group(1).count("-") if mk else keys[i])
                    if t == "*+":
                        nt.append("*"); ns.append(None); nn.append(""); nk.append(None)  # type from the next ** line
                i += 1
            types, state, names, keys = nt, ns, nn, nk
            continue
        if ln.startswith("="):
            continue
        cols = {i: midis(t) for i, t in enumerate(toks) if types[i] == "**kern" and t != "."}
        ref = {p % 12 for i, v in cols.items() if state[i] is None for p in v}
        for i, v in cols.items():
            if state[i] is None or not v:
                continue
            pid, d, c = state[i]
            if pid not in parts:
                ck = Counter(keys[j] for j in range(len(types))
                             if types[j] == "**kern" and state[j] is None and keys[j] is not None).most_common(1)
                parts[pid] = {"d": d, "c": c, "name": names[i], "n": 0, "a": 0, "up": 0, "down": 0, "sum": 0,
                              "cnt": 0, "key": keys[i], "concert_key": ck[0][0] if ck else None}
            q = parts[pid]
            q["sum"] += sum(v); q["cnt"] += len(v)
            if ref:
                for p in v:
                    q["n"] += 1; q["a"] += p % 12 in ref
                    q["up"] += (p + c) % 12 in ref; q["down"] += (p - c) % 12 in ref
    out_parts = []
    for pid, q in parts.items():
        mean = q["sum"] / q["cnt"] if q["cnt"] else None
        kev = key_evidence(q["d"], q["c"], q["key"], q["concert_key"])
        cl = classify(q["d"], q["c"], q["n"], q["a"], q["up"], q["down"], mean, kev)
        out_parts.append({"line": pid[0], "name": q["name"], "itr": f"d{q['d']}c{q['c']}", "attacks": q["n"],
                          "as_encoded": round(q["a"] / q["n"], 3) if q["n"] else "",
                          "plus_itr": round(q["up"] / q["n"], 3) if q["n"] else "",
                          "minus_itr": round(q["down"] / q["n"], 3) if q["n"] else "",
                          "mean_midi": round(mean, 1) if mean is not None else "", "key": q["key"],
                          "concert_key": q["concert_key"], "key_evidence": kev, "class": cl})
    cls = {p["class"] for p in out_parts}
    verdict = ("written" if any(x.startswith("written") for x in cls) else
               "sounding" if all(x.startswith("sounding") for x in cls) else "untested" if out_parts else "none")
    res = {"itr": [(p["d"], p["c"]) for p in parts.values()], "declared": sorted(declared), "parts": out_parts,
           "verdict": verdict}
    _cache[path] = res
    return res


def source_file(row: dict) -> str | None:
    p = (row.get("source_path") or "").split("#", 1)[0]
    if not p.endswith((".krn", ".kern")):
        return None
    f = os.path.join(DATA, p)
    return f if os.path.exists(f) else "MISSING:" + p


def count(label: str, path: str, writer, missing: list, files: dict) -> dict:
    rows = kern = declared = aff = notes_all = notes_aff = octave_any = octave_only = 0
    by_iv, by_src, by_verdict = Counter(), Counter(), Counter()
    for ln in open(path, encoding="utf-8"):
        r = json.loads(ln)
        rows += 1
        notes_all += r.get("notes") or 0
        f = source_file(r)
        if f is None:
            continue
        kern += 1
        if f.startswith("MISSING:"):
            missing.append((label, r["id"], f[8:]))
            continue
        res = analyse(f)
        declared += bool(res["declared"])
        if not res["itr"]:
            continue
        files[os.path.relpath(f, DATA)] = res
        aff += 1
        notes_aff += r.get("notes") or 0
        by_src[r.get("source", "?")] += 1
        by_verdict[res["verdict"]] += 1
        names = sorted({f"d{d}c{c}" for d, c in res["itr"]})
        for k in names:
            by_iv[k] += 1
        octs = [abs(c) == 12 for _, c in res["itr"]]
        octave_any += any(octs)
        octave_only += all(octs)
        writer.writerow([label, r["id"], r.get("source", ""), r.get("year", ""), r.get("notes", ""), " ".join(names),
                         "yes" if all(octs) else "no", res["verdict"]])
    return {"rows": rows, "kern_rows": kern, "itr_declared_rows": declared, "itr_rows": aff, "notes_all_rows": notes_all,
            "notes_itr_rows": notes_aff, "itr_rows_by_verdict": dict(by_verdict), "itr_octave_only": octave_only,
            "itr_with_an_octave_part": octave_any, "itr_by_source": dict(by_src.most_common()),
            "itr_rows_by_interval": {k: [v, interval_name(*map(int, re.findall(r"-?\d+", k)))]
                                     for k, v in by_iv.most_common()}}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DATA, "reports", "v2", "itr"))
    ap.add_argument("--expc", default="", help="Experiment C build dir (c1750-v1), read-only")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    B2, B1 = os.path.join(DATA, "build", "v2"), os.path.join(DATA, "build", "v1.4.2")
    std = [(f"main1909/{s}", f"{s}.jsonl") for s in ("train", "val", "test")] + \
          [(f"calib1890/{s}", f"calib1890/{s}.jsonl") for s in ("train", "val", "test")] + \
          [("eval_only/reference_post1911", "eval_only/reference_post1911.jsonl")]
    targets = {"v2 build 10": [(s, os.path.join(B2, p)) for s, p in std],
               "v1.4.2": [(s, os.path.join(B1, p)) for s, p in std]}
    if a.expc:
        targets["Experiment C c1750-v1"] = [(f"c1750/{s}", os.path.join(a.expc, "c1750", f"{s}.jsonl"))
                                            for s in ("train", "val", "test")] + \
            [("eval_only/target_1760_1800", os.path.join(a.expc, "eval_only", "target_1760_1800.jsonl"))]
    summ, missing, files = {}, [], {}
    with open(os.path.join(a.out, "itr_rows.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["build_split", "id", "source", "year", "notes", "itr", "octave_only", "file_verdict"])
        for b, splits in targets.items():
            summ[b] = {s: count(f"{b}:{s}", p, w, missing, files) for s, p in splits if os.path.exists(p)}
    part_cls = Counter()
    with open(os.path.join(a.out, "itr_parts.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        cols = ["line", "name", "itr", "attacks", "as_encoded", "plus_itr", "minus_itr", "mean_midi", "key",
                "concert_key", "key_evidence", "class"]
        w.writerow(["file", "file_verdict"] + cols)
        for f in sorted(files):
            for p in files[f]["parts"]:
                part_cls[p["class"]] += 1
                w.writerow([f, files[f]["verdict"]] + [p[k] for k in cols])
    summ["files"] = {"itr_files": len(files), "by_verdict": dict(Counter(r["verdict"] for r in files.values())),
                     "parts_by_class": dict(part_cls)}
    summ["method"] = {"margin": MARGIN, "min_attacks": MIN_N, "octave_up_sounding_if_mean_midi_le": OCT_UP_MAX,
                      "octave_down_sounding_if_mean_midi_ge": OCT_DOWN_MIN}
    summ["missing_source_files"] = len(missing)
    json.dump(summ, open(os.path.join(a.out, "itr_summary.json"), "w"), indent=1)
    for b in targets:
        for s, v in summ[b].items():
            print(f"{b:22s} {s:30s} rows {v['rows']:6d} kern {v['kern_rows']:6d} declared {v["itr_declared_rows"]:5d} with notes {v["itr_rows"]:5d} "
                  f"octave-only {v['itr_octave_only']:3d} {v['itr_rows_by_verdict']}")
    print("files:", summ["files"])
    print("missing source files:", len(missing))


if __name__ == "__main__":
    main()
