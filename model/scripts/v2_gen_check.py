"""Metadata check of one finished v2 generation set (model/scripts/v2_gen_pools.sh check).

    model/.venv/bin/python -I model/scripts/v2_gen_check.py --runs runs --state runs/v2-gen --exp main1909 --seed 0

Reads only these index.jsonl fields: sample_id, arm, temperature, seed, train_seed, min_p, top_k, top_p,
max_total_tokens, checkpoint_sha256, prompt_id, unseen. It never opens a sample file and never prints a loss, a token
count or any other output statistic ("no one looks at outputs", director 2026-11-29). Per dir it checks the plan's
count, unique sample_ids, the arm, the train seed, the decoding settings, the exact sampling-seed set, no "unseen"
marker, every row's checkpoint_sha256 equal to the checkpoint file's sha256, and for B/B0 that every prompt id is in
the committed list. When every dir of the set passes it writes <state>/<exp>-s<seed>.ready (JSON: dirs with row count,
index sha256 and checkpoint sha256) for eval's freeze; otherwise it prints what is missing and exits 1.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ("sample_id", "arm", "temperature", "seed", "train_seed", "min_p", "top_k", "top_p", "max_total_tokens",
          "checkpoint_sha256", "prompt_id", "unseen")
TEMPS = (0.8, 1.0, 1.2, 1.5)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def plan(exp: str, s: int) -> list[dict]:
    """The set's dirs: name, checkpoint file, arm, [(temperature, min_p, base seed, n)], prompt list or None."""
    off = s * 1_000_000 + (10_000_000 if exp == "calib1890" else 0)
    if exp == "control":
        return [dict(dir=f"pools-v2-control-{{size}}-s{s}-armA", ck="best", arm="A_scores_only",
                     parts=[(1.0, 0.0, 800000 + off, 2000)], prompts=None)]
    g = f"gen-v2-{exp}"
    c = lambda base: [(t, 0.05, base + k * 10000 + off, 2500) for k, t in enumerate(TEMPS)]  # noqa: E731
    return [
        dict(dir=f"{g}-A-s{s}", ck="best", arm="A", parts=[(1.0, 0.0, 100000 + off, 2000)], prompts=None),
        dict(dir=f"{g}-B-s{s}", ck="best", arm="B", parts=[(1.0, 0.0, 200000 + off, 2000)], prompts=f"B_{exp}"),
        dict(dir=f"{g}-B0-s{s}", ck="best", arm="B0", parts=[(1.0, 0.0, 300000 + off, 2000)], prompts=f"B0_{exp}"),
        dict(dir=f"{g}-C-s{s}", ck="best", arm="C", parts=c(410000), prompts=None),
        dict(dir=f"{g}-ckpt10-s{s}", ck="frac_0.10", arm="ckpt10", parts=[(1.0, 0.0, 510000 + off, 2000)], prompts=None),
        dict(dir=f"{g}-ckpt30-s{s}", ck="frac_0.30", arm="ckpt30", parts=[(1.0, 0.0, 520000 + off, 2000)], prompts=None),
        dict(dir=f"{g}-ckpt10C-s{s}", ck="frac_0.10", arm="ckpt10", parts=c(610000), prompts=None),
        dict(dir=f"{g}-ckpt30C-s{s}", ck="frac_0.30", arm="ckpt30", parts=c(710000), prompts=None),
    ]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--exp", required=True, choices=["main1909", "calib1890", "control"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--size", default="100m")
    ap.add_argument("--tag", default="v2r1x")
    a = ap.parse_args(argv)
    runs, state = Path(a.runs), Path(a.state)
    model = {"main1909": "main1909", "calib1890": "calib1890", "control": "main1909-scores"}[a.exp]
    ckdir = runs / f"main-v2-{model}-{a.size}-{a.tag}-s{a.seed}" / "ckpt"
    label = f"{a.exp} s{a.seed}"
    bad: list[str] = []
    out: list[dict] = []
    ck_sha: dict[str, str] = {}
    for d in plan(a.exp, a.seed):
        name = d["dir"].format(size=a.size)
        index = runs / name / "samples" / "index.jsonl"
        if not index.exists():
            bad.append(f"{name}: no index.jsonl")
            continue
        ck = ckdir / f"{d['ck']}.pt"
        if d["ck"] not in ck_sha:
            ck_sha[d["ck"]] = sha256(ck) if ck.exists() else "missing"
        rows = [{k: r.get(k) for k in FIELDS} for r in map(json.loads, index.read_text().splitlines()) if r]
        want_n = sum(p[3] for p in d["parts"])
        want_seeds = {(p[0], p[2] + i) for p in d["parts"] for i in range(p[3])}
        got_seeds = {(r["temperature"], r["seed"]) for r in rows}
        allowed = None
        if d["prompts"]:
            pl = state / "prompts" / f"{d['prompts']}.jsonl"
            allowed = {json.loads(x).get("prompt_id", json.loads(x).get("id")) for x in pl.read_text().splitlines()
                       if x.strip()} if pl.exists() else set()
        problems = []
        if len(rows) != want_n:
            problems.append(f"{len(rows)} rows, plan {want_n}")
        if len({r["sample_id"] for r in rows}) != len(rows):
            problems.append("duplicate sample_ids")
        if got_seeds != want_seeds:
            problems.append(f"sampling seeds differ from the plan ({len(want_seeds - got_seeds)} missing, "
                            f"{len(got_seeds - want_seeds)} extra)")
        for r in rows:
            mp = {t: m for t, m, _, _ in d["parts"]}.get(r["temperature"])
            if (r["arm"] != d["arm"] or r["train_seed"] != a.seed or mp is None
                    or not math.isclose(float(r["min_p"] or 0), mp) or (r["top_k"] or 0) != 0
                    or float(r["top_p"] if r["top_p"] is not None else 1.0) != 1.0 or r["max_total_tokens"] != 2048
                    or r.get("unseen") or r["checkpoint_sha256"] != ck_sha[d["ck"]]
                    or (allowed is not None and r["prompt_id"] not in allowed)
                    or (allowed is None and r["prompt_id"] not in (None, ""))):
                problems.append(f"row {r['sample_id']} differs from the plan (arm/train seed/decoding/checkpoint/"
                                "prompt/unseen)")
                break
        if problems:
            bad.append(f"{name}: " + "; ".join(problems))
        out.append({"dir": f"runs/{name}", "rows": len(rows), "index_sha256": sha256(index),
                    "checkpoint": f"runs/{ckdir.parent.name}/ckpt/{d['ck']}.pt", "checkpoint_sha256": ck_sha[d["ck"]]})
    if bad:
        print(f"v2-gen check {label}: NOT READY")
        for b in bad:
            print(f"  {b}")
        return 1
    state.mkdir(parents=True, exist_ok=True)
    ready = {"set": label, "checked_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "dirs": out}
    (state / f"{a.exp}-s{a.seed}.ready").write_text(json.dumps(ready, indent=1) + "\n")
    print(f"v2-gen check {label}: READY ({len(out)} dirs, {sum(o['rows'] for o in out):,} rows) -> "
          f"{state.name}/{a.exp}-s{a.seed}.ready")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
