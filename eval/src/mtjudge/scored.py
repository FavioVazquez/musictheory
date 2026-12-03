"""S6-auto scored sets of generated and real pieces (v2 pre-registration section 14.4; judge 1 only, since judge 2 failed
the section 14.3 gate).

Per experiment, one analysis pools every scored group into one shuffled series (section 14.1, blindness):
* arms A, B, C (C = the selected run of section 4.3);
* the section 9 comparison pools: arm A's unconditional baselines (n-gram 3/4/5, bar-shuffle, pitch-shuffle,
  uniform-random, ckpt10, ckpt30), arm B's prompt-matched ngram<n>p and real_continuation, arm C's selected null
  pools (the six null kinds plus ckpt10C / ckpt30C);
* the held-out comparator: the 100 seeded `test` pieces of gate_sets.json (`heldout`), as drawn.
B0, the control and phase one are not judged here (section 14: phase one only after arm E's outcomes are frozen).

Within a group, pieces are taken in sample_id order from the analysis population (coherent and not a copy), decided
per piece by detector-free code only (mtcoh with the frozen floors, and the copy check; section 4.1), so no detector
reads a v2 pool here. A piece whose excerpt the transposer refuses is skipped and
counted. Every piece gets the id "<run dir name>/<sample_id>": baseline sample ids repeat across baseline seeds.
Two orders, chosen by the director (`ORDERS`):
* "literal": the first 100 by (sample_id, run dir name) over the group's pooled dirs;
* "per_seed": the first 100/len(dirs) of each dir by sample_id (a single-dir group takes its first 100).
A comparison pool with fewer than 100 analysed pieces is excluded (section 9), except the real-music pools.
Every run dir must be frozen: its manifest committed on main, identical to this checkout's copy, and matching the
files on disk (mteval.freezing.check_frozen). Metadata and scores of the population only: no judge output is read.
"""
from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass, field

import numpy as np

from mteval.io import Item, iter_run

from .s6 import judge_text

N_SCORED = 100
SEEDS = (0, 1, 2, 3, 4)
ORDERS = ("literal", "per_seed")
A_BASE = ("ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random")
A_CKPT = ("ckpt10", "ckpt30")
B_EXTRA = ("ngram3p", "ngram4p", "ngram5p")
C_NULL = A_BASE + ("ckpt10C", "ckpt30C")
REAL = ("real_continuation",)


@dataclass
class Group:
    name: str
    dirs: list[str]
    real: bool = False  # real-music pool: exempt from the 100-piece minimum
    missing: list[str] = field(default_factory=list)


def groups(experiment: str, gen_runs: str, eval_runs: str, seeds=SEEDS) -> list[Group]:
    """The scored groups of one experiment, with their run dirs (model lane's gen-v2-* under gen_runs; eval's base-v2-*
    and sel-v2-* under eval_runs). Names follow mtjudge.s6.s6_section and the report's baseline names
    (scripts/run_reports.sh): "arm:<A|B|C>", "base:<name>"; the held-out comparator is "heldout" (heldout_items)."""
    gen = (lambda arm: [os.path.join(gen_runs, f"gen-v2-{experiment}-{arm}-s{s}") for s in seeds])
    base = (lambda k: [os.path.join(eval_runs, f"base-v2-{experiment}-{k}-s{s}") for s in seeds])
    sel = (lambda k: [os.path.join(eval_runs, f"sel-v2-{experiment}-{k}-s{s}") for s in seeds])
    out = [Group("arm:A", gen("A")), Group("arm:B", gen("B")), Group("arm:C", sel("C"))]
    out += [Group(f"base:{k}", base(k)) for k in A_BASE]
    out += [Group(f"base:{k}", gen(k)) for k in A_CKPT]
    out += [Group(f"base:{k}", base(k)) for k in B_EXTRA]
    out += [Group(f"base:{k}", [os.path.join(eval_runs, f"base-v2-{experiment}-{k}")], real=True) for k in REAL]
    out += [Group(f"base:{k.rstrip('C') if k.startswith('ckpt') else k}_sel", sel(k)) for k in C_NULL]
    return out


def is_arm(group: str) -> bool:
    return group.startswith("arm:")


# ---------------------------------------------------------------------------------------------- frozen check


def on_main(run_dir: str, frozen_dir: str, main_ref: str = "main") -> tuple[bool, str]:
    """The run's manifest on main equals this checkout's copy, and check_frozen passes (manifest vs files)."""
    from mteval.freezing import check_frozen

    name = os.path.basename(os.path.normpath(run_dir))
    local = os.path.join(frozen_dir, f"{name}.json")
    if not os.path.exists(local):
        return False, f"no manifest {local}"
    rel = subprocess.run(["git", "-C", frozen_dir, "ls-files", "--full-name", f"{name}.json"], capture_output=True,
                         text=True).stdout.strip()
    if not rel:
        return False, f"{name}.json is not tracked"
    got = subprocess.run(["git", "-C", frozen_dir, "show", f"{main_ref}:{rel}"], capture_output=True)
    if got.returncode != 0:
        return False, f"{name}.json is not on {main_ref}"
    if got.stdout != open(local, "rb").read():
        return False, f"{name}.json differs from {main_ref}"
    ok, msg, _ = check_frozen(run_dir, frozen_dir)
    return ok, msg


# ---------------------------------------------------------------------------------------------- analysis population


class Population:
    """Per-piece analysis-population membership, detector-free (section 4.1): the piece as scored (prompt bars removed,
    length cap applied) passes both frozen coherence floors and is not empty (mtcoh, the code arm C selection and the
    pilot gate use), and its longest copied span is under the disqualifying length (the copy check). No detector,
    feature extractor or report module is loaded (tests/test_s6_scored.py guard). As in the report, a copy-check
    error leaves the piece in; an unparsable piece or one over the cap is out."""

    def __init__(self, floors: dict[str, float], index, dq_bars: int, chunk: int = 64):
        if index is None:
            raise SystemExit("the copy index is required (section 7: copies are outside the analysis population)")
        self.floors, self.index, self.dq, self.chunk = floors, index, dq_bars, chunk
        self.memo: dict[tuple[str, str], bool] = {}
        self.computed = 0

    def _one(self, it: Item) -> bool:
        from mtcoh.coherence import measures, passes, scored
        from mteval.copying import longest_copy

        try:
            piece = scored(it.abc or "", it.meta)
            if not passes(measures(piece), self.floors):
                return False
        except Exception:  # noqa: BLE001 - unparsable or over the length cap: not coherent
            return False
        try:
            return longest_copy(piece, self.index).longest_bars < self.dq
        except Exception:  # noqa: BLE001 - the report keeps a piece whose copy check failed (copy_bars NaN -> 0)
            return True

    def flags(self, items: list[tuple[str, Item]]) -> None:
        for rd, it in items:
            if (rd, it.id) not in self.memo:
                self.memo[(rd, it.id)] = self._one(it)
                self.computed += 1

    def member(self, rd: str, it: Item) -> bool:
        return self.memo[(rd, it.id)]


def _prompt_bars(it: Item) -> int:
    v = it.meta.get("prompt_bars")
    return int(v) if v not in (None, "") else 0


def _ordered(dirs: list[str], order: str, n: int) -> list[list[tuple[str, Item]]]:
    """Candidate streams: one stream for "literal" (pooled, by (sample_id, dir name)); one per dir for "per_seed"."""
    per_dir = {rd: sorted(iter_run(rd), key=lambda x: x.id) for rd in dirs}
    if order == "literal":
        pooled = [(rd, it) for rd, its in per_dir.items() for it in its]
        pooled.sort(key=lambda p: (p[1].id, os.path.basename(os.path.normpath(p[0]))))
        return [pooled]
    if order == "per_seed":
        return [[(rd, it) for it in per_dir[rd]] for rd in dirs]
    raise SystemExit(f"order must be one of {ORDERS}")


class _Cursor:
    """One candidate stream read in order; next_piece() returns the next analysed, buildable piece or None."""

    def __init__(self, group: str, stream: list[tuple[str, Item]], pop: Population, info: dict):
        self.group, self.stream, self.pop, self.info, self.i = group, stream, pop, info, 0

    def next_piece(self) -> dict | None:
        while self.i < len(self.stream):
            if (self.stream[self.i][0], self.stream[self.i][1].id) not in self.pop.memo:
                self.pop.flags(self.stream[self.i:self.i + self.pop.chunk])
            rd, it = self.stream[self.i]
            self.i += 1
            if not self.pop.member(rd, it):
                self.info["not_analysed"] += 1
                continue
            uid = f"{os.path.basename(os.path.normpath(rd))}/{it.id}"
            pb = _prompt_bars(it)
            try:
                judge_text(it.abc or "", f"{self.group}|{uid}", pb)
            except Exception as e:  # noqa: BLE001 - the transposer's refusal (TransposeError, ValueError)
                self.info["unbuildable"].append({"id": uid, "reason": f"{type(e).__name__}"})
                continue
            return {"id": uid, "group": self.group, "abc": it.abc, "prompt_bars": pb}
        return None


def take(group: str, dirs: list[str], pop: Population, order: str, n: int = N_SCORED) -> tuple[list[dict], dict]:
    """The group's scored pieces and counts {not_analysed, unbuildable, per_stream, topped_up}.

    per_seed: each of the k dirs (seeds, in the given order) first takes its share of n (n // k, the remainder to the
    lowest seeds) in sample_id order. A seed short of its share leaves a shortfall; shortfalls are then filled seed by
    seed in that order, each from the following seeds in cyclic order (s+1, s+2, ... mod k), each giving its next
    analysed pieces after those already taken. per_stream counts pieces taken from each dir."""
    streams = _ordered(dirs, order, n)
    info = {"not_analysed": 0, "unbuildable": [], "per_stream": [], "topped_up": 0}
    cur = [_Cursor(group, st, pop, info) for st in streams]
    quota = [n] if order == "literal" else _quotas(n, len(streams))
    got: list[list[dict]] = [[] for _ in cur]
    for k, c in enumerate(cur):
        while len(got[k]) < quota[k]:
            x = c.next_piece()
            if x is None:
                break
            got[k].append(x)
    if order == "per_seed":
        for k in range(len(cur)):
            short = quota[k] - min(len(got[k]), quota[k])
            for step in range(1, len(cur)):
                if short == 0:
                    break
                j = (k + step) % len(cur)
                while short:
                    x = cur[j].next_piece()
                    if x is None:
                        break
                    got[j].append(x)
                    short -= 1
                    info["topped_up"] += 1
    info["per_stream"] = [len(g) for g in got]
    return [x for g in got for x in g], info


def _quotas(n: int, k: int) -> list[int]:
    base, extra = divmod(n, k)
    return [base + (1 if i < extra else 0) for i in range(k)]


# ---------------------------------------------------------------------------------------------- held-out, anchors


def heldout_items(gate_sets: dict, experiment: str, build: str) -> tuple[list[dict], list[str]]:
    """The held-out comparator as drawn in gate_sets.json (100 non-OMR `test` ids); unbuildable ones are listed."""
    from .sets import _records

    want = gate_sets["heldout"][experiment]
    recs = {r["id"]: r for r in _records(build, "test", experiment)}
    missing = [i for i in want if i not in recs]
    if missing:
        raise SystemExit(f"{len(missing)} held-out ids not in the build's test split (e.g. {missing[0]})")
    g = "heldout"
    ok, bad = [], []
    for i in want:
        try:
            judge_text(recs[i]["abc"], f"{g}|{i}", 0)
            ok.append({"id": i, "group": g, "abc": recs[i]["abc"], "prompt_bars": 0})
        except Exception:  # noqa: BLE001
            bad.append(i)
    return ok, bad


def anchors(gate_sets: dict, experiment: str, build: str) -> tuple[list[dict], list[dict], list[int]]:
    """The gate's anchor pools rebuilt from the build and checked against gate_sets.json's ids."""
    from .sets import build_sets, buildable

    s = build_sets(build)
    pre_ids = [r["id"] for r in s["anchors_pre"][experiment]]
    post_ids = [r["id"] for r in s["anchors_post"]]
    if pre_ids != gate_sets["anchors_pre"][experiment] or post_ids != gate_sets["anchors_post"]:
        raise SystemExit("anchor pools rebuilt from the build differ from gate_sets.json")
    pre, bad_pre = buildable(s["anchors_pre"][experiment], "anchor_pre")
    post, bad_post = buildable(s["anchors_post"], "anchor_post")
    return pre, post, [len(bad_pre), len(bad_post)]


# ---------------------------------------------------------------------------------------------- one analysis


def scored_analysis(experiment: str, gen_runs: str, eval_runs: str, frozen_dir: str, build: str, gate_sets_path: str,
                    order: str, floors: dict, index, dq_bars: int, dry_run: bool = False,
                    main_ref: str = "main") -> dict:
    """Every scored item of one experiment's analysis plus counts. Refuses (unless dry_run) when any dir is missing
    or not frozen on main; a dry run lists them and continues with what is frozen."""
    if order not in ORDERS:
        raise SystemExit(f"order must be one of {ORDERS}")
    gate_sets = json.load(open(gate_sets_path))
    pop = Population(floors, index, dq_bars)
    items, counts, problems = [], {}, []
    for gr in groups(experiment, gen_runs, eval_runs):
        ready = []
        for rd in gr.dirs:
            ok, msg = (on_main(rd, frozen_dir, main_ref) if os.path.isdir(rd) else (False, "no dir"))
            if ok:
                ready.append(rd)
            else:
                gr.missing.append(rd)
                problems.append({"group": gr.name, "dir": os.path.basename(rd), "why": msg})
        if gr.missing and not dry_run:
            continue
        got, info = take(gr.name, ready, pop, order) if ready else ([], {"not_analysed": 0, "unbuildable": [],
                                                                       "per_stream": []})
        excluded = (len(got) < N_SCORED and not gr.real and not is_arm(gr.name))
        counts[gr.name] = {"dirs": len(gr.dirs), "dirs_frozen": len(ready), "scored": len(got),
                           "not_analysed_skipped": info["not_analysed"], "unbuildable": len(info["unbuildable"]),
                           "per_dir": info["per_stream"], "excluded_lt_100": excluded}
        if not excluded:
            items += got
    if problems and not dry_run:
        raise SystemExit(f"{len(problems)} run dir(s) not frozen on {main_ref} (e.g. {problems[0]}): every judged "
                         "pool is frozen and merged before any batch is built")
    ho, ho_bad = heldout_items(gate_sets, experiment, build)
    counts["heldout"] = {"scored": len(ho), "unbuildable": len(ho_bad)}
    items += ho
    pre, post, bad_anchor = anchors(gate_sets, experiment, build)
    ids = [x["id"] for x in items]
    if len(ids) != len(set(ids)):
        raise SystemExit("scored ids are not unique within the analysis")
    return {"experiment": experiment, "order": order, "items": items, "anchors_pre": pre, "anchors_post": post,
            "counts": counts, "problems": problems, "anchors_unbuildable": bad_anchor,
            "population_computed": pop.computed, "n_scored": len(items),
            "n_batches": int(np.ceil(len(items) / 12)) if items else 0}


# ---------------------------------------------------------------------------------------------- report time


def extraction_errors(judge_groups: dict[str, dict[str, float]], run_dirs: list[str]) -> dict:
    """Report time only (Amendment 7): how many scored pieces the report's own feature extraction marks as an error.

    The driver decides the population without detectors, so it cannot see a detector failing on a piece; the report
    drops such a piece. They stay scored; this counts them. Reads the report's cached features (mteval.report,
    imported here lazily: the driver never loads it). judge_groups = {group: {piece id: score}}; ids
    "<run dir name>/<sample_id>" are looked up in the run dir of that name; held-out ids are real records (skipped)."""
    from mteval.report import run_features

    by_name = {os.path.basename(os.path.normpath(rd)): rd for rd in run_dirs}
    errs, cache, unresolved = {}, {}, 0
    for g, scores in judge_groups.items():
        if not (g.startswith("arm:") or g.startswith("base:")):
            continue
        for uid in scores:
            run, _, sid = uid.partition("/")
            rd = by_name.get(run)
            if rd is None or not sid:
                unresolved += 1
                continue
            if rd not in cache:
                df = run_features(rd)
                cache[rd] = set(df.loc[df["error"].astype(str) != "", "id"].astype(str)) if "error" in df else set()
            if sid in cache[rd]:
                errs.setdefault(g, []).append(uid)
    return {"n": sum(len(v) for v in errs.values()), "per_group": {g: len(v) for g, v in sorted(errs.items())},
            "ids": {g: sorted(v) for g, v in sorted(errs.items())}, "unresolved_ids": unresolved}
