"""S6-auto: the procedures of v2 pre-registration section 14 (numbers pinned in eval/v2/prereg.json `s6_auto`).

Judge 1 (score readers, the frozen `music-judge` agent):
  excerpt   = header reduced to X/M/L/K/V + the first 16 bars of the scored piece (arm B and prompt-matched pools: the
              first 16 bars after `prompt_bars`), transposed by a seeded shift in -5..+6 with the training
              augmentation's transposer (mtjudge.transpose, vendored from the model lane);
  batches   = 12 scored excerpts + 4 real anchors (2 held-out pre-1909, 2 of 1912-1935), seeded order, random
              4-letter codes; 5 independent judge runs per batch file;
  score     = median of the 5 year estimates per excerpt; "recognised" = at least 3 of the 5 runs say so.
Judge 2 (audio): score = max sigmoid activation over the jazz-family labels of the pinned label list.
Gate (real pieces only, before any generated piece is judged): AUC of the score for post-1911 vs pre-1910 pieces with
a 95% bootstrap CI (resampling within each class); V1 needs AUC >= 0.85 and lower bound >= 0.75; V2 needs AUC >= 0.70
and lower bound > 0.50. A judge counts only if it passes both.
Criterion per arm and per passing judge: judge 1 also needs the arm's median judged year above the experiment's
threshold (main1909 1910, calib1890 1895); both judges need the arm's scores above the held-out set and above the
arm's best baseline (one-sided permutation tests, 10,000 permutations, Holm across the two comparisons).
Imports nothing that scores H1-H6 (only the statistics helpers).
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import string

import numpy as np

from mteval.stats import holm, perm_test_greater

from .transpose import SHIFTS, TransposeError, transpose_abc

SEED = 20261121
PREREG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "v2", "prereg.json")
INVOCATION = "Batch file: {path}"  # the exact message each judge-1 agent run receives (prereg.json s6_auto.judge1)


def _prereg() -> dict:
    return json.load(open(PREREG))


def development_ids() -> set[str]:
    return set(_prereg()["s6_auto"]["gate"]["development_set"]["ids"])


def code_blocklist() -> set[str]:
    return set(_prereg()["s6_auto"]["judge1"]["blindness"]["code_blocklist"])
N_BARS = 16
BATCH_SCORED, BATCH_PRE, BATCH_POST = 12, 2, 2
RUNS = 5
JUDGE1_AGENT = "music-judge"
MODEL_ALIASES = {"opus", "sonnet", "haiku", "fable", "inherit", "default", "none", ""}
HEADER_KEEP = ("X", "M", "L", "K", "V")


# ---------------------------------------------------------------------------------------------- excerpts


def excerpt(abc: str, prompt_bars: int = 0, n_bars: int = N_BARS) -> str:
    """Header reduced to X/M/L/K/V plus the first n_bars body lines after the prompt (canonical ABC: one bar per
    line, voices interleaved). Raises ValueError for a piece with no body."""
    lines = (abc or "").strip("\n").split("\n")
    n_head = 0
    while n_head < len(lines) and re.match(r"^[A-Za-z]:", lines[n_head]):
        n_head += 1
    head = [ln for ln in lines[:n_head] if ln[0] in HEADER_KEEP]
    # body: drop text field lines (T:, C:, w:, Q: ...) and % comments; keep musical changes (K:, M:, L:, V:); strip
    # quoted annotations ("..."), which could carry words
    body = [re.sub(r'"[^"\n]*"', "", ln) for ln in lines[n_head:]
            if ln.strip() and not (re.match(r"^[A-Za-z]:", ln) and ln[0] not in "KMLV")
            and not ln.lstrip().startswith("%")]
    body = [ln for ln in body if ln.strip()]
    body = body[int(prompt_bars or 0):][:n_bars]
    if not body:
        raise ValueError("no bars to excerpt")
    return "\n".join(head + body) + "\n"


def shift_for(key: str) -> int:
    return random.Random(f"{SEED}|s6|shift|{key}").choice(SHIFTS)


def judge_text(abc: str, key: str, prompt_bars: int = 0) -> tuple[str, int]:
    """The excerpt as judge 1 sees it, and its shift. Raises ValueError/TransposeError when it cannot be built."""
    s = shift_for(key)
    return transpose_abc(excerpt(abc, prompt_bars), s), s


def scored_set(items: list[dict], analysed_ids: set[str], n: int = 100) -> tuple[list[dict], list[dict]]:
    """First n items by sample_id within the analysis population whose excerpt can be built; returns (set, skipped).
    items: [{"id", "abc", "prompt_bars", ...}]."""
    out, skipped = [], []
    for it in sorted(items, key=lambda x: x["id"]):
        if it["id"] not in analysed_ids:
            continue
        try:
            judge_text(it["abc"], it.get("key", it["id"]), it.get("prompt_bars", 0))
        except (ValueError, TransposeError) as e:
            skipped.append({"id": it["id"], "reason": f"{type(e).__name__}: {e}"[:200]})
            continue
        out.append(it)
        if len(out) == n:
            break
    return out, skipped


# ---------------------------------------------------------------------------------------------- batches


def codes(n: int, tag: str, blocklist: set[str] | None = None) -> list[str]:
    rng = random.Random(f"{SEED}|s6|codes|{tag}")
    seen: set[str] = set(blocklist if blocklist is not None else code_blocklist())
    out = []
    while len(out) < n:
        c = "".join(rng.choice(string.ascii_uppercase) for _ in range(4))
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out


def batch_dir_name(tag: str) -> str:
    import hashlib

    return "b-" + hashlib.sha256(tag.encode()).hexdigest()[:16]


def build_batches(scored: list[dict], anchors_pre: list[dict], anchors_post: list[dict], tag: str,
                  out_dir: str, keys_dir: str) -> dict:
    """Write batch_<k>.txt files (16 excerpts each: 12 scored + 2 pre-1909 + 2 post-1911 anchors) and key.json.

    scored / anchors: [{"id", "group", "abc", "prompt_bars"?}]; `group` names the scored set (e.g. "v2:main1909:A").
    The scored list is shuffled by a seeded order; anchors cycle through their own seeded orders. The last batch may
    hold fewer than 12 scored excerpts. key.json maps every code to its item, group, shift and batch."""
    if not anchors_pre or not anchors_post:
        raise SystemExit("anchors are required (2 pre-1909 and 2 post-1911 per batch)")
    dev = development_ids()
    bad = [x["id"] for x in scored + anchors_pre + anchors_post if x["id"] in dev]
    if bad:
        raise SystemExit(f"development-set pieces are excluded everywhere (v2 section 14.3): {bad[:3]}")
    unseen = [x["id"] for x in scored if (x.get("meta") or {}).get("unseen") is True or x.get("unseen") is True]
    if unseen:
        raise SystemExit(f"samples marked unseen cannot be judged: {unseen[:3]}")
    # blindness: batch files alone in a directory named by a hash of the tag; keys in a separate directory
    out_dir = os.path.join(out_dir, batch_dir_name(tag))
    if os.path.commonpath([os.path.abspath(keys_dir), os.path.abspath(out_dir)]) == os.path.abspath(out_dir):
        raise SystemExit("keys must not be inside the batch directory")
    rng = random.Random(f"{SEED}|s6|order|{tag}")
    items = sorted(scored, key=lambda x: (x["group"], x["id"]))
    rng.shuffle(items)
    pre = sorted(anchors_pre, key=lambda x: x["id"])
    post = sorted(anchors_post, key=lambda x: x["id"])
    random.Random(f"{SEED}|s6|anchors-pre|{tag}").shuffle(pre)
    random.Random(f"{SEED}|s6|anchors-post|{tag}").shuffle(post)
    nb = (len(items) + BATCH_SCORED - 1) // BATCH_SCORED
    cs = codes(nb * (BATCH_SCORED + BATCH_PRE + BATCH_POST), tag)
    os.makedirs(out_dir, exist_ok=True)
    key, ci = {}, 0
    for b in range(nb):
        chunk = [dict(x, role="scored") for x in items[b * BATCH_SCORED:(b + 1) * BATCH_SCORED]]
        chunk += [dict(pre[(BATCH_PRE * b + i) % len(pre)], role="anchor_pre", group="anchor_pre")
                  for i in range(BATCH_PRE)]
        chunk += [dict(post[(BATCH_POST * b + i) % len(post)], role="anchor_post", group="anchor_post")
                  for i in range(BATCH_POST)]
        random.Random(f"{SEED}|s6|batch|{tag}|{b}").shuffle(chunk)
        name = f"batch_{b:04d}"
        parts = [f"# {len(chunk)} excerpts. Each starts with its code line; estimate each on its own.\n"]
        for x in chunk:
            text, s = judge_text(x["abc"], f"{x['group']}|{x['id']}", x.get("prompt_bars", 0))
            code = cs[ci]
            ci += 1
            parts.append(f"## {code}\n{text}")
            key[code] = {"id": x["id"], "group": x["group"], "role": x["role"], "shift": s, "batch": name,
                         "year": x.get("year")}
        with open(os.path.join(out_dir, f"{name}.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(parts))
    os.makedirs(keys_dir, exist_ok=True)
    with open(os.path.join(keys_dir, f"{batch_dir_name(tag)}.key.json"), "w", encoding="utf-8") as fh:
        json.dump({"tag": tag, "batch_dir": out_dir, "n_batches": nb, "runs_per_batch": RUNS,
                   "invocation": INVOCATION, "codes": key}, fh, indent=1)
    return {"n_batches": nb, "n_codes": len(key), "batch_dir": out_dir, "keys_dir": keys_dir}


# ---------------------------------------------------------------------------------------------- judge 1 outputs


def _yes(v) -> bool:
    return v is True or (isinstance(v, str) and v.strip().lower().startswith("yes"))


def parse_run(text: str, expected: list[str]) -> dict:
    """One judge run's answer for one batch: a JSON list with one object per excerpt. Strict on codes and years."""
    m = re.search(r"\[.*\]", text, re.S)
    if not m:
        raise ValueError("no JSON list in the judge output")
    rows = json.loads(m.group(0))
    got = {}
    for r in rows:
        c = str(r.get("code", "")).strip().upper()
        y = r.get("year")
        if c not in expected or not isinstance(y, (int, float)) or c in got:
            raise ValueError(f"bad row {r!r:.120}")
        got[c] = {"year": float(y), "lo": r.get("lo"), "hi": r.get("hi"), "style": r.get("style"),
                  "recognised": _yes(r.get("recognised")), "recognised_text": r.get("recognised")}
    missing = sorted(set(expected) - set(got))
    if missing:
        raise ValueError(f"codes missing from the judge output: {missing[:5]}")
    return got


def aggregate_judge1(key: dict, runs: list[dict]) -> dict:
    """runs: list of {code: parsed row} merged over batches, one dict per run index (RUNS of them).
    Returns per code: median year of the runs, recognised (>= 3 of 5), years, styles."""
    if len(runs) != RUNS:
        raise SystemExit(f"judge 1 needs {RUNS} runs per batch, got {len(runs)}")
    out = {}
    for code, meta in key["codes"].items():
        rows = [r[code] for r in runs]
        years = [r["year"] for r in rows]
        out[code] = {**meta, "score": float(np.median(years)), "years": years,
                     "recognised": sum(r["recognised"] for r in rows) >= 3,
                     "styles": [r["style"] for r in rows]}
    return out


# ---------------------------------------------------------------------------------------------- judge 2 outputs


def family_labels(id2label: dict, experiment: str) -> list[str]:
    """main1909: every Jazz---* and Blues---* label except Jazz---Ragtime (reported separately); calib1890: the
    ragtime label alone (director's ruling 2026-11-23)."""
    labels = list(id2label.values())
    if experiment == "calib1890":
        return ["Jazz---Ragtime"]
    return [x for x in labels if x.startswith(("Jazz---", "Blues---")) and x != "Jazz---Ragtime"]


def jazz_family_score(activations: dict[str, float], family: list[str]) -> float:
    """Max sigmoid activation over the family labels (labels as in the model's id2label)."""
    missing = [lab for lab in family if lab not in activations]
    if missing:
        raise ValueError(f"labels missing from the activations: {missing[:3]}")
    return float(max(activations[lab] for lab in family))


def top_labels(activations: dict[str, float], k: int = 5) -> list[tuple[str, float]]:
    return sorted(activations.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


# ---------------------------------------------------------------------------------------------- gate


def auc(pos: np.ndarray, neg: np.ndarray) -> float:
    """P(score of a post-1911 piece > score of a pre-1910 piece), ties count one half."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))


def auc_ci(pos, neg, n_boot: int = 2000, seed: int = SEED) -> tuple[float, float, float]:
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    rng = np.random.default_rng(seed)
    boots = [auc(rng.choice(pos, len(pos)), rng.choice(neg, len(neg))) for _ in range(n_boot)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return auc(pos, neg), float(lo), float(hi)


GATE = {"V1": {"auc_min": 0.85, "lo_min": 0.75, "lo_strict": False},
        "V2": {"auc_min": 0.70, "lo_min": 0.50, "lo_strict": True},
        "Vcalib": {"auc_min": 0.70, "lo_min": 0.50, "lo_strict": True}}

# which validation sets a judge must pass for an experiment (director's ruling 2026-11-23): each judge is tested on
# the score it is used with; judge 2's calib1890 score is the ragtime label alone, so it is tested on V-calib only
GATE_SETS = {("judge1", "main1909"): ("V1", "V2"), ("judge1", "calib1890"): ("V1", "V2", "Vcalib"),
             ("judge2", "main1909"): ("V1", "V2"), ("judge2", "calib1890"): ("Vcalib",)}


def gate(scores: dict[str, dict], sets: dict[str, dict[str, list[str]]], recognised: set[str],
         n_boot: int = 2000, judge: str = "judge1", experiment: str = "main1909") -> dict:
    """scores: id -> score; sets: {"V1": {"pos": ids, "neg": ids}, ...}; recognised: ids judge 1 recognised
    (excluded from every set, counted). A judge passes for an experiment when every set of GATE_SETS passes; a judge
    can pass for one experiment and fail for the other."""
    res = {"judge": judge, "experiment": experiment, "sets": list(GATE_SETS[(judge, experiment)])}
    for name in GATE_SETS[(judge, experiment)]:
        rule = GATE[name]
        pos = [i for i in sets[name]["pos"] if i not in recognised]
        neg = [i for i in sets[name]["neg"] if i not in recognised]
        a, lo, hi = auc_ci([scores[i] for i in pos], [scores[i] for i in neg], n_boot)
        ok_lo = lo > rule["lo_min"] if rule["lo_strict"] else lo >= rule["lo_min"]
        res[name] = {"auc": a, "ci_lo": lo, "ci_hi": hi, "n_pos": len(pos), "n_neg": len(neg),
                     "n_recognised_excluded": len(sets[name]["pos"]) + len(sets[name]["neg"]) - len(pos) - len(neg),
                     "passed": bool(a >= rule["auc_min"] and ok_lo), "rule": rule}
    res["passed"] = bool(all(res[n]["passed"] for n in res["sets"]))
    return res


# ---------------------------------------------------------------------------------------------- criterion


THRESHOLD_YEAR = {"main1909": 1910, "calib1890": 1895}


def describe(x: np.ndarray, n_boot: int = 2000, seed: int = SEED) -> dict:
    """value = mean with its 95% bootstrap CI (ci_lo/ci_hi); median with its own (median_ci_lo/median_ci_hi).
    Resampling unit = the elements of x (excerpts, or lineage medians for arm E)."""
    x = np.asarray(x, float)
    if not len(x):
        return {"n": 0, "value": None, "ci_lo": None, "ci_hi": None, "median": None, "median_ci_lo": None,
                "median_ci_hi": None}
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    means, meds = x[idx].mean(1), np.median(x[idx], 1)
    return {"n": int(len(x)), "value": float(x.mean()), "ci_lo": float(np.percentile(means, 2.5)),
            "ci_hi": float(np.percentile(means, 97.5)), "median": float(np.median(x)),
            "median_ci_lo": float(np.percentile(meds, 2.5)), "median_ci_hi": float(np.percentile(meds, 97.5))}


def criterion(arm: np.ndarray, heldout: np.ndarray, baselines: dict[str, np.ndarray], judge: str,
              experiment: str, alpha: float = 0.05, n_perm: int = 10_000, seed: int = SEED) -> dict:
    """One arm, one passing judge. Best baseline = the arm's scored baseline pool with the highest mean score."""
    arm, heldout = np.asarray(arm, float), np.asarray(heldout, float)
    best = max(baselines, key=lambda k: (float(np.mean(baselines[k])), k)) if baselines else None
    p = {"vs_heldout": perm_test_greater(arm, heldout, n_perm, seed)}
    if best is not None:
        p["vs_best_baseline"] = perm_test_greater(arm, np.asarray(baselines[best], float), n_perm, seed)
    ph = holm(p)
    out = {"judge": judge, **describe(arm), "mean": float(np.mean(arm)),
           "heldout_mean": float(np.mean(heldout)), "best_baseline": best,
           "best_baseline_mean": float(np.mean(baselines[best])) if best else None, "p": p, "p_holm": ph}
    beats = best is not None and all(v < alpha for v in ph.values())
    if judge == "judge1":
        out["threshold_year"] = THRESHOLD_YEAR[experiment]
        out["median_above_threshold"] = bool(out["median"] > THRESHOLD_YEAR[experiment])
        out["met"] = bool(out["median_above_threshold"] and beats)
    else:
        out["met"] = bool(beats)
    return out


def s6_auto(gates: dict[str, dict], per_judge: dict[str, dict]) -> dict:
    """gates: judge -> gate result; per_judge: judge -> criterion result for this arm."""
    passed = [j for j, g in gates.items() if g["passed"]]
    if not passed:
        return {"status": "not evaluable", "judges_passed": [], "met": None}
    met = all(per_judge[j]["met"] for j in passed)
    return {"status": "met" if met else "not met", "judges_passed": passed, "met": met}


def scored_set_lineages(items_by_lineage: dict[int, list[dict]], analysed_ids: set[str], per_lineage: int = 10):
    """Arm E / E0 / n-gram lineages: the first 10 analysed pieces by sample_id of each lineage's outcome sample."""
    out, skipped = {}, []
    for s, items in sorted(items_by_lineage.items()):
        got, sk = scored_set(items, analysed_ids, per_lineage)
        out[s] = got
        skipped += sk
    return out, skipped


def criterion_lineages(e: dict[int, np.ndarray], e0: dict[int, np.ndarray], ngram: dict[int, np.ndarray],
                       heldout: np.ndarray, judge: str, experiment: str, alpha: float = 0.05) -> dict:
    """Arm E on the 10 lineage medians (director's ruling 2026-11-23): E vs E0 and vs the n-gram lineages by the exact
    one-sided Wilcoxon signed-rank test paired by seed; vs held-out by the one-sample exact Wilcoxon of the lineage
    medians against the held-out median; Holm across the three. Judge 1 also needs the median of the lineage medians
    above the experiment's threshold year."""
    from mteval.stats import wilcoxon_greater

    med = {c: {int(k): float(np.median(v)) for k, v in d.items()} for c, d in (("E", e), ("E0", e0), ("ngram", ngram))}
    seeds = sorted(med["E"])
    if sorted(med["E0"]) != seeds or sorted(med["ngram"]) != seeds:
        raise SystemExit("arm E S6-auto: E, E0 and n-gram lineages must have the same seeds")
    held_med = float(np.median(heldout))
    tests = {"vs_E0": wilcoxon_greater(np.array([med["E"][k] - med["E0"][k] for k in seeds])),
             "vs_ngram": wilcoxon_greater(np.array([med["E"][k] - med["ngram"][k] for k in seeds])),
             "vs_heldout": wilcoxon_greater(np.array([med["E"][k] - held_med for k in seeds]))}
    ph = holm({k: v["p"] for k, v in tests.items()})
    out = {"judge": judge, "unit": "lineage median", "lineage_medians": med, "heldout_median": held_med,
           **describe(np.array([med["E"][k] for k in seeds])),
           "tests": tests, "p_holm": ph, "median_of_medians": float(np.median([med["E"][k] for k in seeds]))}
    beats = all(v < alpha for v in ph.values())
    if judge == "judge1":
        out["threshold_year"] = THRESHOLD_YEAR[experiment]
        out["median_above_threshold"] = bool(out["median_of_medians"] > THRESHOLD_YEAR[experiment])
        out["met"] = bool(out["median_above_threshold"] and beats)
    else:
        out["met"] = bool(beats)
    return out


# ---------------------------------------------------------------------------------------------- report section


def s6_section(scores: dict[str, dict[str, dict[str, float]]], recognised: set[str], experiment: str,
               arm_pools: dict[str, list[str]], meta: dict | None = None, n_boot: int = 2000) -> dict:
    """Section 14.3-14.5 from per-judge scores (v2 report.json `s6_auto`, eval/v2/REPORT_SCHEMA.md).

    scores[judge][group] = {id: score}. Groups: "arm:<A|B|C>", "base:<name>", "heldout", "E:<seed>", "E0:<seed>",
    "ngram:<seed>", and the gate sets "V1:pos", "V1:neg", "V2:pos", "V2:neg", "Vcalib:pos", "Vcalib:neg".
    recognised: ids judge 1 recognised (excluded from the gate sets, reported for the arms). arm_pools: the arm's
    section 8 comparison pool names (each scored as "base:<name>")."""
    meta = meta or {}
    out = {"rule": "v2 section 14", "experiment": experiment, "judges": [], "status": {}, "judges_passed": []}
    crit: dict[str, dict] = {}
    for judge, groups in scores.items():
        sets = {}
        for name in GATE_SETS[(judge, experiment)]:
            sets[name] = {"pos": list(groups.get(f"{name}:pos", {})), "neg": list(groups.get(f"{name}:neg", {}))}
        flat = {i: v for g in groups.values() for i, v in g.items()}
        g = gate(flat, sets, recognised, n_boot, judge, experiment)
        if g["passed"]:
            out["judges_passed"].append(judge)
        held = np.array(list(groups.get("heldout", {}).values()), float)
        arms = []
        for arm, pool in arm_pools.items():
            x = groups.get(f"arm:{arm}")
            if not x:
                continue
            bases = {b: np.array(list(groups[f"base:{b}"].values()), float) for b in pool if f"base:{b}" in groups}
            c = criterion(np.array(list(x.values()), float), held, bases, judge, experiment)
            c.update(arm=arm, unit_of_test="excerpt", n_recognised=sum(i in recognised for i in x))
            arms.append(c)
            crit.setdefault(arm, {})[judge] = c
        lin = {c: {int(k.split(":")[1]): np.array(list(v.values()), float) for k, v in groups.items()
                   if k.startswith(c + ":")} for c in ("E", "E0", "ngram")}
        if lin["E"]:
            c = criterion_lineages(lin["E"], lin["E0"], lin["ngram"], held, judge, experiment)
            c.update(arm="E", unit_of_test="lineage median")
            arms.append(c)
            crit.setdefault("E", {})[judge] = c
        refs = [{"group": grp, "label": grp, **describe(np.array(list(v.values()), float))}
                for grp, v in groups.items() if grp == "heldout" or grp.startswith("base:")]
        entry = {"id": judge, **meta.get(judge, {}), "validation_gate": g, "arms": arms, "references": refs,
                 "interval_note": "ci_lo/ci_hi: 95% bootstrap CI of value (the mean); median_ci_lo/median_ci_hi: "
                                  "of the median; resampling unit = excerpts (arm E: lineage medians)"}
        if judge == "judge1":
            entry["threshold"] = {"value": THRESHOLD_YEAR[experiment], "label": f"judged year > {THRESHOLD_YEAR[experiment]}"}
        out["judges"].append(entry)
    gates = {j["id"]: j["validation_gate"] for j in out["judges"]}
    for arm, per in crit.items():
        out["status"][arm] = s6_auto(gates, per)["status"]
    return out


# ---------------------------------------------------------------------------------------------- collect


def full_model_id(mid) -> str:
    """A resolved model id (section 14.1, Amendment 4): a string like 'claude-opus-5-5', never an alias or blank."""
    if not isinstance(mid, str) or mid.strip().lower() in MODEL_ALIASES or not mid.startswith("claude-"):
        raise SystemExit(f"judge-1 model id {mid!r} is not a resolved model id (alias, blank or missing)")
    return mid


def model_id_from_transcript(transcript: str, meta: str) -> str:
    """The judge run's model id from its own harness metadata (Amendment 4): the agent's meta file must name the
    music-judge agent, and every assistant message of its transcript must carry the same resolved model id
    (synthetic harness messages, model '<synthetic>', are ignored)."""
    m = json.load(open(meta))
    if m.get("agentType") != JUDGE1_AGENT:
        raise SystemExit(f"{meta}: agentType {m.get('agentType')!r}, not {JUDGE1_AGENT!r}")
    ids = set()
    for line in open(transcript, encoding="utf-8"):
        if line.strip():
            d = json.loads(line)
            if d.get("type") == "assistant":
                mid = (d.get("message") or {}).get("model")
                if mid != "<synthetic>":
                    ids.add(mid)
    if len(ids) != 1:
        raise SystemExit(f"{transcript}: {len(ids)} model ids {sorted(map(str, ids))} in one run (needs exactly 1)")
    return full_model_id(ids.pop())


def _run_model_id(record: dict, record_path: str) -> str:
    """Check a run record's model id against its kept transcript (paths relative to the record's directory)."""
    for k in ("model_id", "transcript", "transcript_sha256", "meta"):
        if k not in record:
            raise SystemExit(f"{record_path}: run record lacks {k!r} (Amendment 4: id from the run's own metadata)")
    d = os.path.dirname(record_path)
    tp, mp = os.path.join(d, record["transcript"]), os.path.join(d, record["meta"])
    if hashlib.sha256(open(tp, "rb").read()).hexdigest() != record["transcript_sha256"]:
        raise SystemExit(f"{record_path}: transcript sha256 differs from the record")
    mid = model_id_from_transcript(tp, mp)
    if full_model_id(record["model_id"]) != mid:
        raise SystemExit(f"{record_path}: model_id {record['model_id']!r} but the transcript says {mid!r}")
    return mid


def collect_judge1(key_files: list[str], runs_dir: str) -> tuple[dict, set, dict]:
    """Judge-1 scores per group from batch keys and the run records runs_dir/run<r>/<batch>.json (r = 1..RUNS):
    {model_id, transcript, transcript_sha256, meta, output}, the transcript and meta kept beside the record.
    One analysis = all its key files (the gate's and the scored sets'). Every run must report the same resolved
    model id, checked against its transcript; otherwise every judge-1 run of the analysis is repeated (section 14.1,
    Amendment 4), never analysed per id. Returns (scores {group: {id: median year}}, recognised ids, info)."""
    scores: dict[str, dict[str, float]] = {}
    recognised: set[str] = set()
    model_ids: set[str] = set()
    for kf in key_files:
        key = json.load(open(kf))
        by_batch: dict[str, list[str]] = {}
        for code, m in key["codes"].items():
            by_batch.setdefault(m["batch"], []).append(code)
        runs = [{} for _ in range(RUNS)]
        for b, codes_ in by_batch.items():
            for r in range(RUNS):
                p = os.path.join(runs_dir, f"run{r + 1}", f"{b}.json")
                rec = json.load(open(p))
                model_ids.add(_run_model_id(rec, p))
                runs[r].update(parse_run(rec["output"], codes_))
        agg = aggregate_judge1(key, runs)
        for code, a in agg.items():
            if a["role"] != "scored":
                continue
            scores.setdefault(a["group"], {})[a["id"]] = a["score"]
            if a["recognised"]:
                recognised.add(a["id"])
    if len(model_ids) != 1:
        raise SystemExit(f"judge-1 runs report {len(model_ids)} model ids {sorted(model_ids)}: one id per analysis "
                         "(repeat every judge-1 run of this analysis on one id; section 14.1, Amendment 4)")
    return scores, recognised, {"model_ids": sorted(model_ids)}


def collect_judge1_analysis(gate: list[tuple[str, str]], scored: list[tuple[str, str]]) -> tuple[dict, set, dict]:
    """One judge-1 analysis (section 14.1, Amendment 4) from the gate's keys and the scored sets' keys, each pair
    (key file, its runs folder) collected by collect_judge1; the gate and scored runs live in separate folders because
    their batch names collide. Gate groups "gate:<set>:<side>" become "<set>:<side>" with ids prefixed "<set>:", as
    scripts/s6_gate_score.py scores them (a piece can sit in two sets under different shifts), so s6_section rebuilds
    the gate the published gate record holds. Recognised ids are kept raw and set-prefixed. One model id over all."""
    scores: dict[str, dict[str, float]] = {}
    recognised: set[str] = set()
    model_ids: set[str] = set()
    for kind, pairs in (("gate", gate), ("scored", scored)):
        for key_file, runs_dir in pairs:
            sc, rec, info = collect_judge1([key_file], runs_dir)
            model_ids.update(info["model_ids"])
            for g, vals in sc.items():
                if kind == "gate" and g.startswith("gate:"):
                    name = g[len("gate:"):]
                    st = name.split(":")[0]
                    # sorted ids, as s6_gate_score.py orders them: the gate's bootstrap draws follow this order
                    scores.setdefault(name, {}).update({f"{st}:{i}": vals[i] for i in sorted(vals)})
                    recognised.update(f"{st}:{i}" for i in rec if i in vals)
                else:
                    scores.setdefault(g, {}).update(vals)
            recognised.update(rec)
    if len(model_ids) != 1:
        raise SystemExit(f"judge-1 runs report {len(model_ids)} model ids {sorted(model_ids)}: one id per analysis "
                         "(section 14.1, Amendment 4)")
    return scores, recognised, {"model_ids": sorted(model_ids)}


def collect_judge2(activations: str, items: list[dict], family: list[str]) -> dict:
    """Judge-2 scores per group: items [{"key", "group", "id"}] map render keys to groups."""
    act = {json.loads(x)["key"]: json.loads(x)["activations"] for x in open(activations) if x.strip()}
    scores: dict[str, dict[str, float]] = {}
    for it in items:
        if it["key"] not in act:
            raise SystemExit(f"no activations for {it['key']}")
        scores.setdefault(it["group"], {})[it["id"]] = jazz_family_score(act[it["key"]], family)
    return scores
