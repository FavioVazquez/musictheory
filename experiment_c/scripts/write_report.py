"""Render experiment_c/REPORT.md from the final analysis output, so every number in it is copied by code, not by hand.

Reads runs/analysis/final/report.json and report.md (analysis.py --plan runs/analysis/PLAN-final.json, frozen
protocol) and the selection.json of the runs named in the disclosures. Writes path-redacted copies of report.json and report.md to
results/analysis/ (this machine's experiment_c/ prefix removed) and REPORT.md with both sha256s. Computes nothing that
analysis.py does not already report; the only numbers it adds are the kept counts of the disclosed selections, read
from their selection.json at report time.

    python3 -I scripts/write_report.py [--date YYYY-MM-DD]
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "runs" / "analysis" / "final"
OUT = ROOT / "results" / "analysis"
SEL = ROOT / "runs" / "sel"

ARM_TITLE = {"A": "Arm A (blind generation; the headline)",
             "C": "Arm C (novelty selection, population R; reported separately)",
             "CN": "Arm C-N (novelty selection, population N; exploratory, no verdict attaches)"}
REFERENCE = {"A": "c_train", "C": "heldout_sel (selection-aware held-out reference)",
             "CN": "heldout_selN (selection-aware held-out reference, population N)"}
SEEN_KEPT = ["c1750-Csel-s0", "c1750-null-ngram3-sel-s0"]  # RUNLOG 2026-12-01 06:52 UTC
SEEN_EMPTY = ["c1750-null-random-sel-s0", "c1750-null-shuffle_pitches-sel-s0"]  # RUNLOG addendum 07:41Z


def f(x, nd=3) -> str:
    if x is None:
        return "n/a"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int,)) and not isinstance(x, bool):
        return f"{x:,}"
    try:
        v = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(v):
        return "NaN"
    if v != 0 and abs(v) < 10 ** -nd:
        return f"{v:.{nd - 1}e}"
    return f"{v:.{nd}f}"


def crit(v) -> str:
    return {True: "met", False: "not met", None: "not evaluable (null)"}[v]


def kept(run: str) -> int:
    s = json.loads((SEL / run / "selection.json").read_text())
    return int(sum(g["kept"] for g in s["groups"].values()))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def target_table(pr: dict, retained: list[str]) -> list[str]:
    L = ["| target | arm mean | c_train mean | real 1760-1800 mean | vs reference: arm minus reference mean, diff "
         "[95% CI], Holm p | supported | "
         "best baseline: name, diff [95% CI], Holm p | supported | gap closed |",
         "|---|---|---|---|---|---|---|---|---|"]
    m = pr["means"]
    for k in retained:
        r = pr["vs_reference"][k]
        b = pr["vs_best_baseline"].get(k)
        bcell = (f"{b['baseline']}, {f(b['diff'], 4)} [{f(b['ci_lo'], 4)}, {f(b['ci_hi'], 4)}], {f(b['p_holm'])}"
                 if b else "none (no baseline with >= 100 analysed pieces)")
        bsup = f(b["supported"]) if b else "no"
        L.append(f"| {k} | {f(m['arm'][k], 4)} | {f(m['c_train'][k], 4)} | {f(m['targets_real'][k], 4)} | "
                 f"{f(r['diff'], 4)} [{f(r['ci_lo'], 4)}, {f(r['ci_hi'], 4)}], {f(r['p_holm'])} | {f(r['supported'])} | "
                 f"{bcell} | {bsup} | {f(pr['gap_closed'][k])} |")
    return L


def population_block(name: str, pop: str, pr: dict, prereg: dict, orig: dict, dropped: dict) -> list[str]:
    t = prereg["targets"]
    tag = "descriptive only, no verdict attaches: " if name == "CN" else ""
    L = [f"### {name}, population {pop}: {tag}{pr['verdict']}", ""]
    L.append(f"- Pieces analysed (passing population {pop}, copies excluded): {f(pr['n_analysed'])} of "
             f"{f(pr['n_arm'])} in the arm; copies {f(pr['n_copies'])}; extraction errors {f(pr['n_errors'])}; "
             f"reference ({REFERENCE[name].split(' ')[0]}) {f(pr['n_reference'])}.")
    L.append(f"- Supported targets (both references): {', '.join(pr['supported']) or 'none'}.")
    L += ["", "| criterion | result |", "|---|---|"]
    for c in ("S1c", "S2c", "S3c", "S4c", "S5c"):
        L.append(f"| {c} | {crit(pr['criteria'][c])} |")
    L += ["", f"Targets against the reference ({REFERENCE[name]}) and the best baseline per target "
              f"(Holm across the {len(t['retained'])} retained targets; supported = Holm p < 0.05 and CI lower bound > 0)."
              + (" The reference's own mean is not in report.json: the diff is arm minus "
                 f"{REFERENCE[name].split(' ')[0]}, not arm minus c_train. Gap closed uses c_train (section 8)."
                 if name in ("C", "CN") else ""), ""]
    L += target_table(pr, t["retained"])
    s2 = pr["S2c"]
    L += ["", f"- S2c (share elevated on >= 2 targets): arm {f(s2['share_arm'])}, c_train {f(s2['share_c_train'])}, "
              f"real targets {f(s2['share_targets_real'])} (for scale); p vs c_train {f(s2['p_vs_c_train'])}; "
              "p vs baselines " + (", ".join(f"{b} {f(p)}" for b, p in s2["p_vs_baselines"].items()) or "none") + "."]
    s3 = pr["S3c"]
    L.append(f"- S3c (pass share, judged on population {s3['judged_on']}"
             + ("; arm C judged on the unselected pools" if name in ("C", "CN") else "") + "): arm "
             f"{f(s3['arm_pass'])}; baselines " + ", ".join(f"{b} {f(v)}" for b, v in s3["baselines_pass"].items())
             + f". On population {pop} (descriptive): arm {f(s3['this_population_descriptive']['arm'])}.")
    oa, orf = orig.get(f"{name}|{pop}"), orig.get(f"c_test|{pop}")
    if oa and orf:
        L.append(f"- S4c (16-beat originality, copies excluded): arm mean {f(oa['mean'])} (n {f(oa['n'])}); c_test "
                 f"95% CI [{f(orf['ci_lo'])}, {f(orf['ci_hi'])}] (mean {f(orf['mean'])}, n {f(orf['n'])}).")
    late = [k for k, v in pr["vs_late_layer"].items() if v["supported"]]
    L.append(f"- S5c (late layer, 1700-1750 named composers; Holm across the {len(t['late_layer_eligible'])} eligible "
             f"targets): supported {', '.join(late) or 'none'}. Per target diff [CI], Holm p: "
             + "; ".join(f"{k} {f(v['diff'], 4)} [{f(v['ci_lo'], 4)}, {f(v['ci_hi'], 4)}], {f(v['p_holm'])}"
                         for k, v in pr["vs_late_layer"].items()) + ".")
    L.append("- Baselines analysed (population " + pop + "): "
             + ", ".join(f"{b} {f(n)}" for b, n in pr["baselines_analysed_n"].items())
             + "; excluded for fewer than 100 analysed pieces: " + (", ".join(pr["baselines_excluded_lt100"]) or "none")
             + ". The best baseline and S2c are therefore judged against "
             + (", ".join(b for b in pr["baselines_analysed_n"] if b not in pr["baselines_excluded_lt100"]) or "none")
             + " (the frozen 100-piece rule).")
    if dropped:
        L.append("- Left out of the plan as empty in all three seeds (n = 0; director's operational ruling 2026-12-01, "
                 "RUNLOG): " + ", ".join(sorted(dropped)) + ". The frozen rule excludes a baseline with fewer than "
                 "100 analysed pieces from the best baseline and S2c, and S3c for this arm uses the unselected pools, "
                 "so no criterion changes.")
    return L


def exploratory_block(name: str, pr: dict, retained: list[str]) -> list[str]:
    e = pr["exploratory"]
    pd2 = e["print_dated_S2c"]
    L = [f"- Print-dated reference corpus: S2c share arm {f(pd2['share_arm'])} vs print-dated c_train "
         f"{f(pd2['share_print_dated'])} (p {f(pd2['p'])}); targets supported against it: "
         + (", ".join(k for k, v in e["print_dated_vs"].items() if v["supported"]) or "none")
         + "; against its late layer: "
         + (", ".join(k for k, v in e["print_dated_late_vs"].items() if v["supported"]) or "none") + "."]
    tr = e["trend_named_1550_1750"]
    if tr:
        L.append("- Corpus trend (named composers, 1550-1750), arm mean's equivalent year (a year after 1750 is the "
                 "linear trend extrapolated beyond the corpus, not a date): "
                 + "; ".join(f"{k} {f(v['arm_equivalent_year'], 0)} (slope/century {f(v['slope_per_century'], 4)})"
                             for k, v in tr.items()) + ".")
    vs = e["voice_strata"]
    L.append("- Sounding-voice strata, n: " + ", ".join(f"{s} voices {f(v['n'])}" for s, v in vs.items()) + ".")
    L.append(f"- c_period4 (failed validation; descriptive only): arm mean {f(e['c_period4_mean'], 4)}.")
    return L


def s3c_pool_note(rep: dict) -> str:
    """Arm A's S3c in analysis.py takes the maximum over every baseline, including those under 100 analysed pieces;
    Amendment 2 item 6 names the >= 100 pool for S3c too. State whether the maximum differs (computed, not typed)."""
    out = []
    for pop in ("R", "N"):
        pr = rep["arms"]["A"]["populations"][pop]
        bp = pr["S3c"]["baselines_pass"]
        pool = {b: v for b, v in bp.items() if b not in pr["baselines_excluded_lt100"]}
        top_all, top_pool = max(bp, key=bp.get), (max(pool, key=pool.get) if pool else None)
        same = top_pool is not None and bp[top_all] == pool[top_pool]
        out.append(f"population {pop}: maximum over all baselines {top_all} {f(bp[top_all])}, over the >= 100 pool "
                   f"{top_pool} {f(pool[top_pool]) if pool else 'n/a'} ({'same result' if same else 'DIFFERS'})")
    return ("Arm A's S3c in analysis.py (src/ last changed in e53980a, 2026-11-25 02:03 UTC, before any C model was trained) compares the arm's pass share with the maximum over every "
            "baseline, including those with fewer than 100 analysed pieces, whereas Amendment 2 item 6 names the "
            ">= 100 pool for S3c as well (found by the fact-check). Arms C and C-N judge S3c on the unselected pools. "
            "For arm A: " + "; ".join(out) + ". analysis.py was not changed.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True, help="report date from date -u")
    a = ap.parse_args()
    rep = json.loads((FINAL / "report.json").read_text())
    if rep["label"].startswith("DEV"):
        raise SystemExit("report.json is a DEV run; refusing")
    prereg = json.loads((ROOT / "prereg.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    prefix = (str(ROOT) + "/").encode()
    for n in ("report.json", "report.md"):  # published copies: this machine's experiment_c/ prefix removed
        b = (FINAL / n).read_bytes().replace(prefix, b"")
        if b"/home/" in b:
            raise SystemExit(f"{n}: an absolute path outside {prefix.decode()} survives; not published")
        (OUT / n).write_bytes(b)
    osha, rsha = sha(FINAL / "report.json"), sha(OUT / "report.json")
    plan = rep["plan"]
    dropped = plan.get("dropped_empty_baselines", {})
    L = ["# Experiment C: final report (positive control, cutoff 1750)", "",
         f"Date: {a.date}. Status: final. Protocol: `PREREGISTRATION.md`, frozen on main a208dc7, with Amendments 1-2 "
         f"(`amendments.json`, sha256 `{rep['amendments_sha256']}`; prereg sha256 `{rep['prereg_sha256']}`).",
         f"Numbers: `results/analysis/report.json` (sha256 `{rsha}`), written by `src/expc/analysis.py --plan "
         "runs/analysis/PLAN-final.json`; this file is rendered from it by `scripts/write_report.py`. The published "
         "copy has this machine's `experiment_c/` path prefix removed from the run paths in its plan, so they read "
         f"relative to `experiment_c/`; nothing else differs (sha256 of the analysis output itself `{osha}`).", "",
         "C is a calibration: it asks whether this setup, trained only on music available by 1750, moves toward the "
         "held-out 1760-1800 style. It is reported next to the jazz results and never changes their wording "
         "(PREREGISTRATION.md section 0). A null is a valid result and is reported in the same detail.", "",
         "## Verdicts", "",
         "Each wording holds only if it holds under both populations (R and N, section 4.3); the per-population "
         "verdicts are given next to it.", "",
         "| arm | verdict | population R | population N | criteria met (R; N) |", "|---|---|---|---|---|"]
    for name, r in rep["arms"].items():
        h = r["headline"]
        tag, pre = (" (exploratory)", "descriptive only, no verdict attaches: ") if name == "CN" else ("", "")
        met = "; ".join(", ".join(c for c, v in r["populations"][p]["criteria"].items() if v is True) or "none"
                        for p in ("R", "N"))
        L.append(f"| {name}{tag} | {pre}{h['verdict']} | {h['by_population']['R']} | {h['by_population']['N']} | {met} |")
    L += ["", f"S3c is judged on population {rep['S3c_population']}. {rep['S3c_note']}", "",
          "## What was run", "",
          "- Model: the 30M recipe at 1x budget, picked automatically by the v2_choice rule on the C ladder (section 3; "
          "RUNLOG 2026-12-01 03:53 UTC). Three training seeds (0, 1, 2), each trained to step 768.",
          "- Arm A: 2,000 unconditional samples per seed (6,000). Arm C: a 10,000-sample pool per seed, of which the "
          "selection (section 5.2) keeps the 2,000 most novel (6,000). Baselines per section 6; selection-aware nulls "
          "per section 5.2.",
          "- Every analysed run is frozen; analysis.py runs check_frozen on each before reading it.", ""]
    for name, r in rep["arms"].items():
        L += [f"## {ARM_TITLE.get(name, name)}", ""]
        for pop, pr in r["populations"].items():
            L += population_block(name, pop, pr, prereg, rep["originality_16beat"], dropped.get(name, {})) + [""]
        L += [f"Exploratory for arm {name} (section 9; no verdict attaches), population R:", ""]
        L += exploratory_block(name, r["populations"]["R"], prereg["targets"]["retained"]) + [""]
    L += ["## Disclosures", "",
          "Operational facts from the run (details and times in `RUNLOG.md`). None changes the frozen selections or "
          "the analysis code; item 6 removes from the analysis plan a baseline kind with zero selected pieces, which "
          "the frozen rules already exclude from every criterion.", "",
          "1. Scoring used `--batch-tokens 8192` for every seed (the default 32,768 ran out of memory under the 4 GiB "
          "cap). NLLs differ at most by float rounding, by construction (rows are scored independently, padding masked); "
          "this was not measured against a 32,768-token run. The first seed-0 scoring attempt ran out of memory and "
          "kept no output.",
          "2. The selected arm-C run directories are named `c1750-Csel-s<s>` (not `c1750-C-s<s>`), because freeze "
          "manifests are named by the run directory and the generation pool already held that name. Naming only.",
          "3. Selection kept counts seen before any analysis (2026-12-01 06:52:37 UTC, a driver log line; fixed in "
          "6543764): " + "; ".join(f"`{n}` kept {f(kept(n))}" for n in SEEN_KEPT) + ". At 07:41Z the seed-0 freeze "
          "table showed the empty-file sha256 for " + "; ".join(f"`{n}` (kept {f(kept(n))})" for n in SEEN_EMPTY)
          + ". A kept count enters the frozen rules only through the fewer-than-100 exclusion (RUNLOG 06:52); no "
          "decision depended on these counts: selection and analysis ran as frozen, and the plan changed only as item 6 states. The seed-0 driver already "
          "running kept writing kept counts to runs/logs/select.log after 6543764; that log was then read for job "
          "names and exit codes only. From 09:01Z selected-run hashes went to eval in tables this lane never opened. "
          "Selected-run sizes were also within the lane's reach through three channels it did not use for any step "
          "(leakage audit SF1): eval's freeze commit subjects name empty sets (604a068, 07:45Z, \"two empty\", the "
          "07:41Z fact; 8daad25, cherry-picked 11:30:55Z, seven minutes before the ruling, with the cherry-pick output "
          "discarded); runs/logs/precompute.log keeps seconds per run; and that old driver's select.log keeps the "
          "seed-0 R kept counts.",
          "4. Generation and scoring launchers were restarted while waiting for CPU room (owner's core split and a "
          "temporary loan); both resume, and no sample or NLL was lost.",
          "5. Features were precomputed into analysis.py's own cache (`scripts/precompute_features.py`, same code, "
          "keyed by the frozen manifest) so the final run read them.",
          "6. Baseline kinds empty in all three seeds were left out of the plan under the director's operational "
          "ruling (RUNLOG 2026-12-01): "
          + ("; ".join(f"arm {arm}: {', '.join(sorted(v)) or 'none'}" for arm, v in dropped.items()) or "none")
          + ". Each has n = 0; the frozen rules exclude it from every criterion. The ruling (11:38Z) was made after "
          "the 07:41Z sighting that `c1750-null-random-sel-s0` and `c1750-null-shuffle_pitches-sel-s0` were empty; "
          "whether any kind was empty in all three seeds was known to neither the lane nor the director when it was "
          "decided.",
          "7. A partial `c1750-CN-s0` selection started at 07:39:29 UTC under the first seed-0 driver did not finish; "
          "it had no selection.json and was redone from scratch at 10:00:50 UTC, as the driver does for any partial "
          "run (selection is seeded and tie-broken by sample_id, section 5.2).",
          "8. Code changes after the 06:52:37 UTC sighting are driver, helper or plan scripts only: 6543764, d643c43, "
          "f665260, e2e5ec5, 4b2efb1 (make_plan.py), and this renderer (92fd673 and later). `src/`, `configs/`, `prereg.json`, "
          "`amendments.json`, `PREREGISTRATION.md`, `vendor/` and the eval lane's `eval/src` are unchanged. Renderer "
          "edits after the final numbers existed (12:42:47 UTC) change presentation and disclosures only; every result "
          "number comes from report.json (the disclosed kept counts come from selection.json).",
          "9. Arm C-N is exploratory and carries no verdict (section 5.2).",
          "10. " + s3c_pool_note(rep), "",
          "## Limitations", "",
          "As stated in advance in PREREGISTRATION.md section 10: the target set is mostly Mozart keyboard sonatas and "
          "string quartets while `c_train` is mostly vocal polyphony, Bach and Corelli, so texture targets reflect "
          "genre as well as era; the corpus is half pre-1600; the corpus is small and score-only, so a null may "
          "reflect data size; dating relies partly on composer lifespans; `c_half_cadence` is the least reliable "
          "retained target; three seeds give the bootstrap three clusters; data v2 is not used.", "",
          "Labelled as section 4.3 requires: population N's bar-validity-only floor and the degeneracy guard's "
          "thresholds were chosen after seeing their effect on the real 1760-1800 targets, in the direction favouring "
          "a positive result, before any model existed; the verdict rule (both populations) prevents this from raising "
          "a verdict above population R's. Many option-P works reach us through post-1750 editions whose note-level "
          "editorial changes cannot be detected (section 10); the print-dated sensitivity in the exploratory bullets "
          "shows how much the comparison depends on such records. Option P's residual dating risks (Polish `!!!PDT` "
          "dates not checked against RISM; one floruit-like lifespan kept) are listed in section 10. Erk's "
          "*Deutscher Liederschatz* is excluded from every set, which removes the 1760-1800 Lieder from the target "
          "set.", "",
          "## Provenance", "",
          "- Frozen manifests: `frozen/` (checked by `check_frozen` before every read); path-redacted copies in "
          "`results/frozen/` with an original-to-published sha256 table.",
          f"- Plan: {len(set(d for v in plan['arms'].values() for d in v))} arm run dirs; full plan inside report.json.",
          "- Run log: `RUNLOG.md`. Fact-check: `results/analysis/FACTCHECK.md`. Leakage audit: "
          "`results/analysis/LEAKAGE-AUDIT.md`.", ""]
    (ROOT / "REPORT.md").write_text("\n".join(L) + "\n")
    print(f"REPORT.md written; results/analysis/report.json sha256 {rsha} (analysis output {osha})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
