"""v3 sampling prompts (docs/v3/PREREGISTRATION.md 3.2 "Sampling for the gate", 4 A0, 6.2 ckpt pools).

- Header runs: the prompt is `X:1` plus a `%v3h` line drawn from the training split's note-weighted header
  distribution (each work weighted by its notes), seeded per sample: sample i (sampling seed base + i, as mt-sample
  --n-total assigns them) draws with numpy's default_rng([base + i]).
- No-header runs: the prompt is `X:1`.
One prompt per sample, so mt-sample --n-total N (prompt i % N for sample i, seed base + i) pairs prompt i with seed
base + i; run it with --refill (a prompt per row).

    python -m mtmodel.v3prompts --train <build>/c1750/train.jsonl --experiment c1750 --n 1000 --seed-base S \\
        [--no-header] --out prompts.jsonl
The training split is read through the corpus guards; only each record's line 2 and notes count are used.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from .corpus import is_v3h_at, iter_records

UNCOND_TEXT = "X:1\n"


def header_distribution(train: str | Path, experiment: str) -> tuple[list[str], np.ndarray]:
    """(distinct header lines in first-seen order, their note-weighted probabilities) over the training split."""
    weight: dict[str, float] = {}
    for rec in iter_records([train], experiment):
        abc, notes = rec.get("abc"), rec.get("notes")
        if not abc:
            continue
        lines = abc.split("\n")
        if not is_v3h_at(lines, 1):
            raise ValueError(f"{train}: record {rec.get('id')!r} has no %v3h line at line 2")
        if not isinstance(notes, int) or isinstance(notes, bool) or notes <= 0:
            raise ValueError(f"{train}: record {rec.get('id')!r} has no notes count")
        weight[lines[1]] = weight.get(lines[1], 0.0) + notes
    if not weight:
        raise ValueError(f"{train}: no scores")
    heads = list(weight)
    w = np.array([weight[h] for h in heads])
    return heads, w / w.sum()


def distribution_sha256(heads: list[str], p: np.ndarray) -> str:
    return hashlib.sha256(json.dumps([heads, [float(x) for x in p]]).encode("utf-8")).hexdigest()


def draw(seed: int, heads: list[str], p: np.ndarray) -> str:
    """The header a sample with this sampling seed gets: default_rng([seed]) over the note-weighted distribution."""
    return heads[int(np.random.default_rng([seed]).choice(len(heads), p=p))]


def prompts(n: int, seed_base: int, heads: list[str] | None = None, p: np.ndarray | None = None,
            train_sha256: str | None = None) -> list[dict]:
    """n prompt rows; with heads/p, sample i's header is drawn with its own sampling seed (seed_base + i). Header rows
    carry v3h_draw = {seed, distribution_sha256}: mt-sample refuses a %v3h prompt without it, or with a seed that is
    not the sample's (S9: headers are drawn, never chosen)."""
    out = []
    dist = distribution_sha256(heads, p) if heads is not None else None
    for i in range(n):
        row = {"prompt_id": f"v3-{i:05d}", "mode": "abc", "text": UNCOND_TEXT, "prompt_bars": None,
               "category": "uncond", "source_id": None}
        if heads is not None:
            row.update(text=f"X:1\n{draw(seed_base + i, heads, p)}\n", category="v3h",
                       v3h_draw={"seed": seed_base + i, "distribution_sha256": dist, "train_sha256": train_sha256})
        out.append(row)
    return out


def check_prompts(rows: list[dict], train: str | Path, experiment: str) -> int:
    """Re-derive every header row from the training split: the distribution's sha256 and the drawn header for the
    row's seed must both match, else ValueError (a header was chosen, not drawn, or the split changed). Returns the
    number of header rows checked."""
    heads, p = header_distribution(train, experiment)
    dist, n = distribution_sha256(heads, p), 0
    for r in rows:
        lines = r["text"].split("\n")
        if not is_v3h_at(lines, 1):
            if "%v3h" in r["text"]:
                raise ValueError(f"prompt {r.get('prompt_id')!r}: a %v3h line outside line 2")
            continue
        d = r.get("v3h_draw") or {}
        if d.get("distribution_sha256") != dist:
            raise ValueError(f"prompt {r.get('prompt_id')!r}: not drawn from {train}'s note-weighted header "
                             "distribution (sha256 differs or missing)")
        if lines[1] != draw(int(d["seed"]), heads, p):
            raise ValueError(f"prompt {r.get('prompt_id')!r}: header {lines[1]!r} is not the draw for seed {d['seed']}")
        n += 1
    return n


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--train", help="the training split (needed unless --no-header)")
    ap.add_argument("--experiment", default="c1750")
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--seed-base", type=int, required=True, help="the sampling seed mt-sample gets (--seed)")
    ap.add_argument("--no-header", action="store_true")
    ap.add_argument("--out", help="prompts.jsonl to write")
    ap.add_argument("--check", help="re-derive the headers of an existing prompts.jsonl from --train instead")
    a = ap.parse_args(argv)
    if a.check:
        rows = [json.loads(x) for x in Path(a.check).read_text().splitlines() if x.strip()]
        print(f"{check_prompts(rows, a.train, a.experiment)} header prompts re-derived from {a.train}: ok")
        return
    if not a.out:
        ap.error("--out is needed")
    if a.no_header:
        rows = prompts(a.n, a.seed_base)
    else:
        if not a.train:
            ap.error("--train is needed for header prompts")
        from .corpus import file_sha256
        rows = prompts(a.n, a.seed_base, *header_distribution(a.train, a.experiment), file_sha256(a.train))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    tmp.replace(out)
    print(f"{len(rows)} prompts -> {out}")


if __name__ == "__main__":
    main()
