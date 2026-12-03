"""Render a finished `report.json` as a readable `report.md` plus tidy CSV tables (for the studio lane's figures).

Rendering only: nothing here computes a statistic, changes a verdict or reads a sample. Every number shown is copied
from report.json; the verdict wording is the one fixed in PREREGISTRATION.md section 10. The narrative skeleton fills
in facts and leaves marked `<!-- WRITE: ... -->` slots for the director's prose; anything outside the protocol must go
under "Exploratory analyses", labelled as such.

    uv run eval render out/report_main/report.json            # -> report.md + tables/*.csv next to it
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FROZEN_PREREG = os.path.join(REPO, "docs", "prereg.json")
FROZEN_MD = os.path.join(REPO, "docs", "PREREGISTRATION.md")


def _path_roots() -> list[tuple[str, str]]:
    """(absolute root, what to print instead), longest first: temporary directories become `<tmp>`, the repository
    root is dropped (paths print relative to it), the home directory becomes `~`."""
    roots = {}
    for t in (os.environ.get("TMPDIR"), "/tmp", "/var/tmp", "/dev/shm"):
        if t:
            for v in {os.path.abspath(t), os.path.realpath(t)}:
                roots[v.rstrip("/") or "/"] = "<tmp>"
    roots[REPO] = ""
    home = os.path.expanduser("~")
    if home not in ("", "/", "~"):
        roots.setdefault(home, "~")
    return sorted(roots.items(), key=lambda kv: -len(kv[0]))


_SANDBOX_TMP = re.compile(r"<tmp>/claude-\d+(?=/|\b)")  # a per-user sandbox dir under /tmp, when TMPDIR differs


def public_paths(text: str) -> str:
    """Absolute machine paths in rendered output, rewritten so no report.md or table names a temp directory, a user or
    a home directory: `$TMPDIR/x/run` -> `<tmp>/x/run`, `<repo>/runs/a` -> `runs/a`, `/home/u/a` -> `~/a`.
    Rendering only: report.json keeps the paths the computation used."""
    if not isinstance(text, str) or "/" not in text:
        return text
    for root, repl in _path_roots():
        pat = re.compile(r"(?<![\w.~<>/-])" + re.escape(root) + r"(?=/|(?![\w.-]))")
        if repl:
            text = pat.sub(repl, text)
        else:
            text = re.sub(r"(?<![\w.~<>/-])" + re.escape(root) + r"/", "", text)
            text = pat.sub(".", text)
    return _SANDBOX_TMP.sub("<tmp>", text)


H_NAMES = {  # fallback only; render() takes the names from the prereg it is given
    "H1": "notated swing (long-short split beats)", "H2": "syncopation beyond the corpus",
           "H3": "extended and jazz-type harmony", "H4": "blues", "H5": "song form, riff, call-and-response",
           "H6": "coherent modernism"}
S_ROWS = [("S1", "S1_three_of_H1_H5_supported", "at least 3 of H1-H5 supported"),
          ("S2", "S2_cooccurrence_same_pieces", "co-occurrence above held-out real pieces and every baseline"),
          ("S3", "S3_coherence_not_below_baselines", "coherence-floor pass share not below the best baseline's"),
          ("S4", "S4_no_copies_and_originality_in_baseline_range",
           "copies excluded; 16-beat originality within or above the held-out range"),
          ("S5", "S5_beyond_ragtime", "beyond 1909 ragtime (trend endpoint, or H4 supported)"),
          ("S6", "S6_listening_panel_median_year_after_1910", "listening panel median year after 1910")]
EXAMPLE_LISTS = [("first_by_id", "list (a), unselected: the first 10 by sample_id"),
                 ("top_cooccurrence", "list (b), chosen by detector score (hindsight): the top 10 by co-occurrence "
                                      "count; not typical output")]
_UNCOND = ("the unconditional baselines only (n-gram orders 3-5, bar-shuffled, pitch-shuffled, uniform random, and "
           "ckpt10/ckpt30 when the model lane provides them); no real-music pool")
POOL_RULE = {  # PREREGISTRATION.md section 8 (scoping accepted by the director 2026-11-22)
    "A": _UNCOND, "E": _UNCOND,
    "B": ("the prompt-matched pools (`ngram<n>p`, `real_continuation`) plus the unconditional baselines. "
          "`real_continuation` is real pre-cutoff music, so for a given metric the best baseline, and in S3 the "
          "coherence comparison, can be real music rather than a generator"),
    "B0": "as for B (descriptive control arm)",
    "C": ("only the selection-aware null pools (`C:`-scoped); the reference is the selected held-out pool "
          "(`heldout_sel`), not the training corpus"),
}
REAL_MUSIC_POOLS = {"real_continuation", "heldout_pool", "heldout_sel"}
VERDICT_TEXT = {  # PREREGISTRATION.md section 10.1, verbatim where it gives the wording
    "criteria S1-S5 met (pending S6 panel)": "meets S1-S5. The pre-registered claim (\"the model produced "
    "post-1909-like music in the sense pre-registered here\") needs S6, the listening panel, before it can be made.",
    "proto-features only": "shows proto-features only: at least one hypothesis is supported but not all criteria are "
    "met. Section 10.1 allows wording such as \"more syncopated than its corpus\", never \"invented\".",
    "no elevation over corpus/baselines": "shows no elevation over its corpus and baselines.",
}


# ---------------------------------------------------------------------------------------------- formatting

def _num(x) -> float | None:
    if x is None or isinstance(x, bool):
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def f(x, digits: int = 3) -> str:
    """A number for a table cell: 3 significant digits, '-' for missing, 'nan'/'inf' spelled out."""
    v = _num(x)
    if v is None:
        return "-" if x is None else str(x)
    if math.isnan(v):
        return "nan"
    if math.isinf(v):
        return "inf" if v > 0 else "-inf"
    if v == 0:
        return "0"
    if abs(v) >= 1e9:  # beyond nine digits a float's integer digits are artefacts (e.g. an overflowing length)
        return f"{v:.{digits + 1}g}"
    if abs(v) >= 1000 or float(v).is_integer():
        return f"{v:.0f}" if float(v).is_integer() else f"{v:,.0f}"
    return f"{v:.{digits}g}"


def signed(x) -> str:
    v = _num(x)
    return f(x) if v is None or math.isnan(v) or v <= 0 else "+" + f(x)


def pval(x) -> str:
    v = _num(x)
    if v is None or math.isnan(v):
        return f(x)
    return "<0.001" if v < 0.001 else f"{v:.3f}"


def pct(x) -> str:
    v = _num(x)
    return f(x) if v is None or math.isnan(v) else f"{100 * v:.1f}%"


def year(x) -> str:
    v = _num(x)
    return f(x) if v is None or math.isnan(v) or math.isinf(v) else f"{v:.0f}"


def ci(lo, hi) -> str:
    return f"[{signed(lo)}, {signed(hi)}]"


def mark(v) -> str:
    if v is True:
        return "yes"
    if v is False:
        return "no"
    if v is None:
        return "not computable"
    return "pending" if isinstance(v, str) else str(v)


def table(header: list[str], rows: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


# ---------------------------------------------------------------------------------------------- status

def analysis_status(rep: dict) -> tuple[bool, list[str]]:
    """Is this a pre-registered analysis? Reasons it is not (all read from report.json)."""
    why = []
    for rd, v in rep.get("runs", {}).items():
        if not v.get("frozen"):
            why.append(f"run `{rd}` is not frozen ({v.get('frozen_check')})")
        if v.get("count_errors"):
            why.append(f"run `{rd}` sample counts differ from the pre-registration: {v['count_errors']}")
    for n in rep.get("notes", []):
        if "NOT a pre-registered" in n or "not a frozen analysis" in n:
            why.append(n)
    prov = rep.get("provenance", {})
    if not prov.get("build_manifest_sha256"):
        why.append("no data build manifest recorded (--build-dir missing)")
    for arm, r in rep.get("primary", {}).items():
        if "error" in r:
            why.append(f"arm {arm}: {r['error']}")
    for arm, r in rep.get("primary", {}).items():  # section 8: arms A and E never get a real-music pool
        real = REAL_MUSIC_POOLS & (set(r.get("baseline_pool") or []) | set(r.get("coherence_ok_share_baselines") or {}))
        if str(arm) in ("A", "E") and real:
            why.append(f"arm {arm} was compared with real-music pool(s) {sorted(real)}; section 8 gives A and E the "
                       "unconditional baselines only")
    proto = prov.get("protocol") or {}
    if proto.get("frozen_text_unchanged") is False:
        why.append("docs/PREREGISTRATION.md above '## Amendments' differs from the frozen text (docs/FREEZE.md)")
    if proto.get("committed_unchanged") is False:
        why.append("docs/PREREGISTRATION.md has uncommitted changes")
    return (not why), why


def frozen_prereg_check(rep: dict, frozen_path: str = FROZEN_PREREG) -> str:
    got = rep.get("provenance", {}).get("prereg_sha256")
    if not os.path.exists(frozen_path):
        return f"not checked ({os.path.relpath(frozen_path, REPO)} not found)"
    want = hashlib.sha256(open(frozen_path, "rb").read()).hexdigest()
    return ("matches the frozen docs/prereg.json" if got == want else
            f"DIFFERS from the frozen docs/prereg.json ({want[:12]}): not the frozen protocol")


def amendments(rep: dict, md_path: str = FROZEN_MD) -> str:
    """Amendment headings as recorded by `eval report` at analysis time; older reports: read docs/ now (labelled)."""
    proto = rep.get("provenance", {}).get("protocol")
    if proto and "amendments" in proto:
        return "; ".join(proto["amendments"]) or "none"
    if not os.path.exists(md_path):
        return "not checked (docs/PREREGISTRATION.md not found)"
    heads = re.findall(r"^### (Amendment .*)$", open(md_path, encoding="utf-8").read(), flags=re.M)
    return ("; ".join(heads) or "none") + " (read from docs/ at render time, not recorded by the report)"


# ---------------------------------------------------------------------------------------------- sections

def section_summary(rep: dict, names: dict) -> list[str]:
    L = ["## 1. Summary", ""]
    succ = rep.get("success", {})
    prim = rep.get("primary", {})
    for arm in sorted(succ):
        s = succ[arm]
        names = ", ".join(f"{h} ({names.get(h, h)})" for h in s.get("supported_H1_H5", [])) or "none"
        n = prim.get(arm, {}).get("n")
        L.append(f"- **Arm {arm}** (n = {f(n)} analysed samples) "
                 f"{VERDICT_TEXT.get(s.get('verdict_without_panel'), s.get('verdict_without_panel'))} "
                 f"Supported among H1-H5: {names}.")
        if s.get("H6_coherent_modernism_supported"):
            if s.get("S3_coherence_not_below_baselines") and s.get("S4_no_copies_and_originality_in_baseline_range"):
                L.append("  - H6 is supported with S3 and S4: \"coherent post-tonal drift\" (section 10.1), a "
                         "different finding from jazz.")
            else:
                L.append("  - H6 is supported, but S3 or S4 is not met.")
    other = [a for a in sorted(prim) if a not in succ]
    if other:
        L.append(f"- Descriptive arms (not confirmatory): {', '.join(other)}; see section 3.")
    cb = rep.get("calibration_B")
    if cb:
        for arm, r in sorted(cb.get("arms", {}).items()):
            L.append(f"- **Calibration B**, arm {arm}: every kept ragtime target supported: "
                     f"{mark(r.get('all_targets_supported'))} (S3 and S4 are read from the same arm's checklist).")
    if not succ and not cb:
        L.append("- No confirmatory arm in this report.")
    tf = rep.get("training_facts")
    if tf:
        L.append(f"- Read every result with the deviations and training limitations in section 11 "
                 f"({'; '.join((i.get('title') or i['id']).rstrip('.') for i in tf.get('items', []))}).")
    L += ["", "<!-- WRITE: two or three sentences that say what the tables below show, in the section 10.1 wording "
          "above. No claim stronger than the verdict line; anything not in the protocol goes to Exploratory analyses. -->",
          ""]
    return L


def section_checklist(rep: dict) -> list[str]:
    succ = rep.get("success", {})
    if not succ:
        return []
    arms = sorted(succ)
    rows = [[sid, text] + [mark(succ[a].get(key)) for a in arms] for sid, key, text in S_ROWS]
    rows.append(["H6", "coherent modernism (reported separately)"] +
                [mark(succ[a].get("H6_coherent_modernism_supported")) for a in arms])
    rows.append(["", "**verdict without the panel**"] + [f"**{succ[a].get('verdict_without_panel')}**" for a in arms])
    return ["## 2. Success checklist (PREREGISTRATION.md section 10.1)", ""] + \
        table(["#", "criterion"] + [f"arm {a}" for a in arms], rows) + [""]


def section_hypotheses(rep: dict, alpha: float | None, names: dict) -> list[str]:
    L = ["## 3. Hypotheses H1-H6", "",
         "Model minus comparison, one-sided permutation p (Holm across H1-H6 within each comparison), clustered "
         "bootstrap 95% CI of the difference, Cliff's delta. A hypothesis is supported only if both comparisons have "
         f"Holm p < {f(alpha) if alpha else 'alpha'} and a CI above 0.", ""]
    for arm, r in sorted(rep.get("primary", {}).items()):
        conf = "confirmatory" if r.get("confirmatory") else "descriptive"
        L += [f"### Arm {arm} ({conf}; n = {f(r.get('n'))}; reference: {r.get('reference')}; baseline pool: "
              f"{', '.join(r.get('baseline_pool') or []) or 'none'})", ""]
        rule = POOL_RULE.get(str(arm))
        if rule:
            L += [f"Comparison pool (section 8): {rule}.", ""]
        if str(arm) == "C":
            L += arm_c_pool_lines(rep)
        if "error" in r:
            L += [f"> **Error:** {r['error']}", ""]
        rows = []
        for hid, h in r.get("hypotheses", {}).items():
            c, b = h.get("vs_corpus") or {}, h.get("vs_best_baseline") or {}
            rows.append([hid, names.get(hid, ""), f"`{h.get('metric')}`", f(c.get("mean_x")), f(c.get("mean_y")),
                         signed(c.get("diff")), ci(c.get("ci_lo"), c.get("ci_hi")), signed(c.get("cliffs_delta")),
                         pval(c.get("p")), pval(c.get("p_holm")),
                         b.get("baseline", "-"), f(b.get("mean_y")), signed(b.get("diff")),
                         ci(b.get("ci_lo"), b.get("ci_hi")) if b else "-", pval(b.get("p_holm")) if b else "-",
                         f"**{mark(h.get('supported'))}**"])
        L += table(["H", "name", "primary metric", "model", "corpus", "diff", "95% CI", "Cliff's d", "p", "p Holm",
                    "best baseline", "baseline", "diff", "95% CI", "p Holm", "supported"], rows)
        sec = [[hid, f"`{m}`", f(v.get("mean_model")), f(v.get("mean_corpus"))]
               for hid, h in r.get("hypotheses", {}).items() for m, v in (h.get("secondary") or {}).items()]
        if sec:
            L += ["", "<details><summary>Secondary metrics (descriptive, no test)</summary>", ""] + \
                table(["H", "metric", "model mean", "corpus mean"], sec) + ["", "</details>"]
        L.append("")
    bb = rep.get("B_vs_B0")
    if bb:
        L += ["### Arm B against its control prompts B0 (descriptive)", ""]
        L += table(["H", "metric", "B", "B0", "diff", "95% CI", "p (raw)"],
                   [[hid, f"`{c.get('metric')}`", f(c.get("mean_x")), f(c.get("mean_y")), signed(c.get("diff")),
                     ci(c.get("ci_lo"), c.get("ci_hi")), pval(c.get("p"))] for hid, c in bb.items()]) + [""]
    L += section_per_seed(rep)
    return L


def section_per_seed(rep: dict) -> list[str]:
    ps = rep.get("per_seed") or {}
    if not ps.get("arms"):
        return []
    hids = list(ps.get("corpus_means") or {})
    L = ["### Per training seed (descriptive)", "",
         f"Rule: {ps.get('rule')}. The tests above pool the seeds, with training seed as the outer bootstrap cluster; "
         "this table shows how far the seeds agree.", ""]
    rows = []
    for arm, seeds in sorted(ps["arms"].items()):
        for r in seeds:
            rows.append([arm, r.get("train_seed"), f(r.get("n")), pct(r.get("coherent_share"))] +
                        [f((r.get("means") or {}).get(h)) for h in hids])
    rows.append(["corpus", "-", "-", "-"] + [f(ps["corpus_means"].get(h)) for h in hids])
    L += table(["arm", "train_seed", "n analysed", "coherent share"] + [f"{h} mean" for h in hids], rows) + [""]
    return L


def section_cooccurrence(rep: dict) -> list[str]:
    prim = rep.get("primary", {})
    if not prim:
        return []
    L = ["## 4. Co-occurrence and coherence", "",
         "Co-occurrence: share of pieces with at least 3 of H1-H5 above the corpus's 95th percentile in the same piece "
         "(criterion S2: one-sided permutation p against held-out real pieces and each baseline).", ""]
    rows = []
    for arm, r in sorted(prim.items()):
        co = r.get("cooccurrence", {})
        rows.append([arm, "model", pct(co.get("share_model")), "-"])
        rows.append([arm, "held-out real pieces", pct(co.get("share_heldout")), pval(co.get("p_vs_heldout"))])
        cf = co.get("heldout_copy_free")
        if cf:  # v2 Amendment 6 item 10: S2 must also pass against the copy-free held-out set
            rows.append([arm, f"held-out real pieces, copy-free (n = {cf.get('n')})", pct(cf.get("share")),
                         pval(cf.get("p"))])
        for k, v in co.items():
            if k.startswith("share_") and k not in ("share_model", "share_heldout"):
                bn = k[len("share_"):]
                rows.append([arm, f"baseline {bn}", pct(v), pval(co.get(f"p_vs_{bn}"))])
    L += table(["arm", "group", "share", "p (model greater)"], rows) + ["",
               "Coherence: share of pieces passing both coherence floors (10th percentile of the val split). S3 compares "
               "each arm with the best baseline in its own pool (section 8): generators only for A and E; for B the pool "
               "includes `real_continuation` (real music).", ""]
    floors = rep.get("coherence_floors", {})
    if floors:
        L.append("Floors: " + ", ".join(f"`{k}` >= {f(v)}" for k, v in floors.items()) + ".")
        L.append("")
    rows = []
    for arm, r in sorted(prim.items()):
        rows.append([arm, "model", pct(r.get("coherence_ok_share"))])
        rows.append([arm, "held-out real pieces", pct(r.get("coherence_ok_share_heldout"))])
        for bn, v in sorted((r.get("coherence_ok_share_baselines") or {}).items()):
            rows.append([arm, f"baseline {bn}", pct(v)])
        for bn, v in sorted((r.get("coherence_ok_share_not_in_pool") or {}).items()):
            rows.append([arm, f"{bn} (not in the arm's comparison pool; not used by S3)", pct(v)])
    return L + table(["arm", "group", "coherence-ok share"], rows) + [""]


def section_copying(rep: dict) -> list[str]:
    L = ["## 5. Copying and originality", "",
         "Copy detector: longest span matching a training piece (8-grams of interval and inter-onset tokens); a sample "
         "with >= 4 copied bars is disqualified and excluded from every test (section 6). The detector is not "
         "note-length invariant, so the held-out rate is a lower bound.", ""]
    L += table(["group", "n", "disqualified", "median copied bars", "max copied bars"],
               [[g, f(v.get("n")), pct(v.get("disqualified_share")), f(v.get("copy_bars_median")),
                 f(v.get("copy_bars_max"))] for g, v in rep.get("copy", {}).items()]) + [""]
    sizes = (rep.get("analysis_population") or {}).get("sizes", {})
    if sizes:
        L += [f"Analysis population ({rep['analysis_population'].get('rule')}): pieces left after copy exclusion and "
              "the coherence floor.", ""]
        L += table(["group", "n analysed"], [[k, f(v)] for k, v in sizes.items()]) + [""]
    orig = rep.get("originality")
    if orig:
        wins = sorted({w for v in orig.values() for w in v}, key=lambda w: float(w))
        L += ["Originality (Yin et al. 2022): per window (8 or 16 beats, 50% overlap), 1 minus the best cardinality "
              "score against the 20 training pieces sharing the most 8-grams with the sample; per-piece mean, then the "
              "group mean with a 95% bootstrap CI. S4: the arm's 16-beat mean is not below the lower end of the "
              "held-out CI.", ""]
        rows = []
        for g, v in orig.items():
            row = [g]
            for w in wins:
                d = v.get(w) or {}
                row += [f"{f(d.get('mean'))} {ci(d.get('ci_lo'), d.get('ci_hi'))}", f(d.get("n"))]
            rows.append(row)
        L += table(["group"] + [x for w in wins for x in (f"{w}-beat mean [CI]", "n")], rows) + [""]
    return L


def section_trend(rep: dict) -> list[str]:
    tr = rep.get("trend") or {}
    if not tr:
        return []
    L = ["## 6. Trend extrapolation (section 11)", ""]
    pop = tr.get("_population")
    if pop:
        L += [f"Fit population: {pop.get('rule')} ({f(pop.get('n_fit'))} of {f(pop.get('n_all'))} training pieces). "
              "An arm lands beyond the endpoint when its CI lower bound exceeds the upper 95% bound of the corpus "
              "fit's prediction at the window end and the slope is positive (criterion S5).", ""]
    rows, arm_rows = [], []
    for m, v in tr.items():
        if m == "_population":
            continue
        if not isinstance(v, dict) or "error" in v:
            rows.append([f"`{m}`", str(v.get("error") if isinstance(v, dict) else v), "", "", "", "", ""])
            continue
        ap = v.get("all_pieces") or {}
        yrs = v.get("years") or ["", ""]
        rows.append([f"`{m}`", signed(v.get("slope_per_decade")), f(v.get("pred_endpoint")),
                     f(v.get("pred_endpoint_hi95")), f(v.get("n")), f"{year(yrs[0])}-{year(yrs[1])}",
                     signed(ap.get("slope_per_decade")) if ap else "-"])
        for a, d in sorted((v.get("arms") or {}).items()):
            arm_rows.append([f"`{m}`", a, f"{f(d.get('mean'))} {ci(d.get('ci_lo'), d.get('ci_hi'))}", f(d.get("n")),
                             year(d.get("equivalent_year")), f"**{mark(d.get('beyond_endpoint'))}**"])
    L += table(["metric", "slope / decade", "endpoint", "endpoint hi95", "n fit", "years", "all-pieces slope (descr.)"],
               rows) + [""]
    if arm_rows:
        L += table(["metric", "arm", "mean [95% CI]", "n", "equivalent year", "beyond endpoint"], arm_rows) + [""]
    L += ["Equivalent year: the year at which the corpus fit reaches the arm's mean (descriptive; far outside the data "
          "it is an extrapolation of a straight line, not a date).", ""]
    return L


def section_calibration(rep: dict) -> list[str]:
    cb = rep.get("calibration_B")
    if not cb:
        return []
    L = ["## 7. Calibration B (section 10.2)", ""]
    dc = cb.get("direction_check")
    if isinstance(dc, dict):
        src = cb.get("rag_feature_tables")
        L += [f"Direction check on held-out 1895-1909 rags (n = {f(cb.get('n_heldout_rags'))}"
              + (f"; main-corpus tables {', '.join(f'`{x}`' for x in src)}" if src else "")
              + "): a target is kept only if these rags score higher than the calib1890 corpus.", ""]
        L += table(["target", "held-out rags", "calib1890 corpus", "kept"],
                   [[f"`{t}`", f(d.get("rags_mean")), f(d.get("corpus_mean")), mark(d.get("kept"))]
                    for t, d in dc.items()]) + [""]
    else:
        L += [f"Direction check: {dc}", ""]
    for arm, r in sorted(cb.get("arms", {}).items()):
        rows = []
        for t, d in (r.get("targets") or {}).items():
            c, b = d.get("vs_corpus") or {}, d.get("vs_best_baseline") or {}
            rows.append([f"`{t}`", f(c.get("mean_x")), f(c.get("mean_y")), ci(c.get("ci_lo"), c.get("ci_hi")),
                         pval(c.get("p")), b.get("baseline", "-"), ci(b.get("ci_lo"), b.get("ci_hi")) if b else "-",
                         pval(b.get("p")) if b else "-", f"**{mark(d.get('supported'))}**"])
        L += [f"Arm {arm}: all kept targets supported: **{mark(r.get('all_targets_supported'))}** (Holm across targets)."
              + ((f" Best baseline from the arm's section 8 pool: {', '.join(f'`{x}`' for x in r['baseline_pool'])}."
                  if r["baseline_pool"] else " No section 8 baseline pool (descriptive arm): compared with the corpus only.")
                 if "baseline_pool" in r else ""), ""]
        if rows:
            L += table(["target", "model", "corpus", "95% CI vs corpus", "p", "best baseline", "95% CI vs baseline",
                        "p", "supported"], rows) + [""]
    return L


def section_classifiers(rep: dict) -> list[str]:
    cl = rep.get("classifiers") or {}
    if not cl:
        return []
    L = ["## 8. Period classifiers (evaluation only, descriptive; section 12)", "",
         "Trained on `reference_post1911` (positive) against the main1909 training split; threshold at a 5% "
         "out-of-fold false-positive rate on real pre-1910 pieces. They also flag many training rags, so \"above "
         "threshold\" means \"like 1912-1935 popular music, ragtime included\": a 1912-1935 period classifier on the "
         "available references, never a jazz detector, with no success criterion.", ""]
    for name, v in cl.items():
        groups = list((v.get("share_above") or {}).keys())
        L += [f"**{name}** ({v.get('kind')}; threshold {f(v.get('threshold'))}; validation metrics "
              + ", ".join(f"{k} {f(x)}" for k, x in (v.get("metrics") or {}).items() if _num(x) is not None) + ")", ""]
        L += table(["group", "share above threshold", "mean score"],
                   [[g, pct(v["share_above"].get(g)), f((v.get("mean_p") or {}).get(g))] for g in groups]) + [""]
    return L


def section_examples(rep: dict) -> list[str]:
    ex = rep.get("examples")
    if not ex or not ex.get("arms"):
        return []
    L = ["## 9. Examples for listening and rendering (studio lane)", "", f"Rule: {ex.get('rule')}.", ""]
    for arm, d in sorted(ex["arms"].items()):
        for lst, title in EXAMPLE_LISTS:  # Amendment 2: the unselected list always comes first
            rows = [[i, r.get("sample_id"), f(r.get("cooccurrence_count")), f"`{r.get('path')}`"]
                    for i, r in enumerate(d.get(lst, []), 1)]
            L += [f"Arm {arm}, {title}:", ""] + table(["#", "sample_id", "co-occurrence count", "path"], rows) + [""]
    return L


def load_training_facts(path: str) -> dict:
    """Training facts the report states as limitations (descriptive; they change no rule). Stored with the file's
    sha-256 so report.json records exactly which text was shown."""
    raw = open(path, "rb").read()
    d = json.loads(raw)
    items = d.get("items") or []
    if not items or any(not (i.get("id") and i.get("text")) for i in items):
        raise SystemExit(f"{path}: training facts need a non-empty 'items' list, each with 'id' and 'text'")
    return {"path": os.path.relpath(os.path.abspath(path), REPO), "sha256": hashlib.sha256(raw).hexdigest(),
            "source": d.get("source"), "scope": d.get("experiment_scope"), "items": items}


def section_limitations(rep: dict) -> list[str]:
    L = ["## 11. Deviations, training facts and limitations", ""]
    tf = rep.get("training_facts")
    if not tf:
        return L + ["> No training facts were supplied (`--training-facts`). Before this report is published, state "
                    "the model lane's training limitations and any deviation from the protocol here.", ""]
    L += [f"Disclosed after the freeze of the protocol; none changes a pre-registered rule (section 14 holds the "
          f"limitations stated in advance). Source: {tf.get('source')}. File `{tf.get('path')}` (sha-256 "
          f"`{str(tf.get('sha256'))[:12]}`).", ""]
    items = tf.get("items", [])
    devs = deviations(tf)
    impl = [i for i in items if i.get("kind") == "implementation_note"]
    lims = [i for i in items if i.get("kind", "limitation") not in ("deviation", "implementation_note")]
    n = 0
    for head, group in (("### Deviations from the protocol (disclosed)", devs),
                        ("### Implementation notes (decided after arm C selection; each note says when)", impl),
                        ("### Training facts and limitations (descriptive)", lims)):
        if group:
            L += [head, ""]
            for it in group:
                n += 1
                L.append(f"{n}. **{it.get('title') or it.get('id')}.** {it.get('text')}")
            L.append("")
            if group is impl and rep.get("arm_C_pools"):
                cp = rep["arm_C_pools"]
                exc = [r for r in cp.get("rows", []) if r["status"].startswith("excluded")]
                mis = [r for r in cp.get("rows", []) if not r.get("given")]
                L.append("Selected arm C pools excluded in this report (given, too few coherent pieces): "
                         + ("; ".join(f"`{r['name']}` n = {r['n']} kept, {f(r.get('n_coherent'))} coherent"
                                      for r in exc) or "none") + ". Missing (not given, arm C not evaluable): "
                         + (", ".join(f"`{r['name']}`" for r in mis) or "none") + ".")
                L.append("")
            if group is impl and "piece_length_cap" in rep:
                pc = rep["piece_length_cap"]
                L.append(f"Pieces over the length cap ({pc['cap_quarters']:,} quarter notes as scored; extraction "
                         f"error, excluded like a parse failure): "
                         + ("; ".join(f"`{r['group']}` `{r['id']}` ({r['quarters']:.4g} quarters)" for r in pc["rows"])
                            or "none") + ".")
                L.append("")
    return L


def arm_c_pool_lines(rep: dict) -> list[str]:
    """Arm C's reference (heldout_sel) on its own line, then every selected pool with its n and status."""
    cp = rep.get("arm_C_pools")
    if not cp:
        return []
    rows = {r["name"]: r for r in cp.get("rows", [])}
    ref = rows.get(cp.get("reference"))
    L = []
    if ref and ref.get("given"):
        seeds = ", ".join(f"{k}: {v}" for k, v in sorted(ref.get("n_per_seed", {}).items()))
        L += [f"Reference `{ref['name']}` (the held-out `test` split through the same selection, per training seed): "
              f"{ref['n']} pieces kept ({seeds} by baseline seed 101-103 = training seed 0-2); "
              f"{f(ref.get('n_coherent'))} coherent, non-copied pieces in the analysis population.", ""]
    else:
        L += [f"> Reference `{cp.get('reference')}` was not given: arm C is not evaluable.", ""]
    L += [f"Selected pools (section 3; {cp.get('rule')}):", ""]
    L += table(["pool", "pieces kept", "per baseline/training seed", "coherent n", "status"],
               [[f"`{r['name']}`", r["n"] if r.get("given") else "-",
                 ", ".join(f"{k}: {v}" for k, v in sorted(r.get("n_per_seed", {}).items())) or "-",
                 f(r.get("n_coherent")), r["status"]] for r in cp.get("rows", [])]) + [""]
    return L


def deviations(tf: dict | None) -> list[dict]:
    return [i for i in (tf or {}).get("items", []) if i.get("kind") == "deviation"]


def protocol_line(proto: dict | None) -> str:
    if not proto:
        return "not recorded (report made before protocol provenance existed)"
    if not proto.get("path"):
        return proto.get("note", "not found")
    return (f"`{proto.get('sha256')}`; committed unchanged: {mark(proto.get('committed_unchanged'))}; text above "
            f"'## Amendments' identical to the frozen text (docs/FREEZE.md `{str(proto.get('frozen_sha256'))[:12]}`): "
            f"{mark(proto.get('frozen_text_unchanged'))}")


def section_provenance(rep: dict) -> list[str]:
    prov = rep.get("provenance", {})
    L = ["## 10. Provenance", ""]
    L += table(["item", "value"], [
        ["prereg sha256", f"`{prov.get('prereg_sha256')}` ({frozen_prereg_check(rep)})"],
        ["prereg version", rep.get("prereg_version", "")],
        ["eval code commit", f"`{prov.get('code_sha')}`"],
        ["eval/ clean, prereg.json committed unchanged",
         f"{mark(prov.get('eval_tree_clean'))}, {mark(prov.get('prereg_committed_unchanged'))}"],
        ["data build manifest", f"`{prov.get('build_manifest')}`"],
        ["data build manifest sha256", f"`{prov.get('build_manifest_sha256')}`"],
        ["protocol text (docs/PREREGISTRATION.md)", protocol_line(prov.get("protocol"))],
        ["amendments at analysis time", amendments(rep)],
        ["report created", rep.get("created", "")],
    ]) + [""]
    rows = [[f"`{rd}`", mark(v.get("frozen")), v.get("committed", "-"),
             ", ".join(f"{k}: {n}" for k, n in (v.get("counts") or {}).items())]
            for rd, v in rep.get("runs", {}).items()]
    L += table(["run", "frozen", "manifest commit", "samples per arm|train_seed"], rows) + [""]
    return L


def render(rep: dict, prereg: dict | None = None) -> str:
    prereg = prereg or {}
    alpha = prereg.get("alpha")
    names = {**H_NAMES, **{h["id"]: h["name"] for h in prereg.get("hypotheses", []) if h.get("name")}}
    ok, why = analysis_status(rep)
    L = [f"# Evaluation report: experiment `{rep.get('experiment')}`", "",
         f"Created {rep.get('created')} by `eval report`; rendered by `eval render` from report.json (every number "
         "below is copied from it).", ""]
    if ok:
        L += ["> **Pre-registered analysis.** Frozen runs, the pinned data build and the committed protocol "
              "(provenance in section 10).", ""]
    else:
        L += ["> **NOT a pre-registered analysis.** Reasons:"] + [f"> - {w}" for w in why] + [""]
    devs = deviations(rep.get("training_facts"))
    if devs:
        L += [f"> **Disclosed deviations from the protocol ({len(devs)}):** "
              + "; ".join((d.get("title") or d["id"]).rstrip(".") for d in devs) + " (section 11).", ""]
    other = [n for n in rep.get("notes", []) if n not in why]
    if other:
        L += ["Notes from the run:", ""] + [f"- {n}" for n in other] + [""]
    L += [f"Amendments to the protocol in force: {amendments(rep)}", ""]
    L += section_summary(rep, names) + section_checklist(rep) + section_hypotheses(rep, alpha, names)
    L += section_cooccurrence(rep)
    L += section_copying(rep) + section_trend(rep) + section_calibration(rep) + section_classifiers(rep)
    L += section_examples(rep) + section_provenance(rep) + section_limitations(rep)
    L += ["## Exploratory analyses", "",
          "<!-- WRITE: anything not in the pre-registration, each item labelled \"exploratory\" with its reason. "
          "Leave this section empty rather than mixing exploratory results into sections 1-8. -->", "",
          "## Listening panel (S6)", "",
          "<!-- WRITE: S6 results from the panel protocol (REPORT.md section 6) once collected. -->", ""]
    return public_paths("\n".join(L))


# ---------------------------------------------------------------------------------------------- tidy tables

def tidy_tables(rep: dict) -> dict[str, list[dict]]:
    """Long-format rows per topic, for figures (one row per estimate, numbers untouched)."""
    T: dict[str, list[dict]] = {k: [] for k in ("hypotheses", "cooccurrence", "coherence", "copy", "originality",
                                                "trend_fit", "trend_decades", "trend_arms", "classifiers",
                                                "examples", "checklist", "calibration", "per_seed",
                                                "training_facts", "arm_c_pools")}
    for r in (rep.get("arm_C_pools") or {}).get("rows", []):
        T["arm_c_pools"].append({"pool": r["name"], "given": r.get("given"), "n": r.get("n"),
                                 "n_coherent": r.get("n_coherent"), "status": r.get("status"),
                                 **{f"n_seed_{k}": v for k, v in sorted(r.get("n_per_seed", {}).items())}})
    for arm, seeds in (rep.get("per_seed") or {}).get("arms", {}).items():
        for r in seeds:
            for hid, v in (r.get("means") or {}).items():
                T["per_seed"].append({"arm": arm, "train_seed": r.get("train_seed"), "n": r.get("n"),
                                      "coherent_share": r.get("coherent_share"), "hypothesis": hid, "mean": v})
    for hid, v in ((rep.get("per_seed") or {}).get("corpus_means") or {}).items():
        T["per_seed"].append({"arm": "corpus", "train_seed": None, "n": None, "coherent_share": None,
                              "hypothesis": hid, "mean": v})
    for it in (rep.get("training_facts") or {}).get("items", []):
        T["training_facts"].append({"id": it.get("id"), "kind": it.get("kind", "limitation"), "title": it.get("title"),
                                    "text": it.get("text")})
    for arm, r in rep.get("primary", {}).items():
        for hid, h in r.get("hypotheses", {}).items():
            for comp, d in (("corpus", h.get("vs_corpus")), ("best_baseline", h.get("vs_best_baseline"))):
                if d:
                    T["hypotheses"].append({"arm": arm, "confirmatory": r.get("confirmatory"), "hypothesis": hid,
                                            "metric": h.get("metric"), "comparison": comp,
                                            "comparator": d.get("baseline", "training corpus" if comp == "corpus"
                                                                else None),
                                            **{k: d.get(k) for k in ("mean_x", "mean_y", "diff", "ci_lo", "ci_hi", "p",
                                                                      "p_holm", "cliffs_delta", "rate_ratio", "n_x",
                                                                      "n_y")}, "supported": h.get("supported")})
        co = r.get("cooccurrence", {})
        for k, v in co.items():
            if k.startswith("share_"):
                g = k[len("share_"):]
                T["cooccurrence"].append({"arm": arm, "group": g, "share": v,
                                          "p_model_greater": co.get(f"p_vs_{g}") if g != "model" else None})
        if co.get("heldout_copy_free"):
            cf = co["heldout_copy_free"]
            T["cooccurrence"].append({"arm": arm, "group": "heldout_copy_free", "share": cf.get("share"),
                                      "p_model_greater": cf.get("p"), "n": cf.get("n")})
        T["coherence"].append({"arm": arm, "group": "model", "coherence_ok_share": r.get("coherence_ok_share")})
        T["coherence"].append({"arm": arm, "group": "heldout", "coherence_ok_share": r.get("coherence_ok_share_heldout")})
        for bn, v in (r.get("coherence_ok_share_baselines") or {}).items():
            T["coherence"].append({"arm": arm, "group": bn, "coherence_ok_share": v, "in_s3_pool": True})
        for bn, v in (r.get("coherence_ok_share_not_in_pool") or {}).items():
            T["coherence"].append({"arm": arm, "group": bn, "coherence_ok_share": v, "in_s3_pool": False})
    for g, v in rep.get("copy", {}).items():
        T["copy"].append({"group": g, **v})
    for g, v in (rep.get("originality") or {}).items():
        for w, d in v.items():
            T["originality"].append({"group": g, "window_beats": w, **d})
    for m, v in (rep.get("trend") or {}).items():
        if m == "_population" or not isinstance(v, dict) or "error" in v:
            continue
        T["trend_fit"].append({"metric": m, **{k: v.get(k) for k in ("slope_per_decade", "pred_endpoint",
                                                                     "pred_endpoint_hi95", "n")},
                               "year_min": (v.get("years") or [None, None])[0],
                               "year_max": (v.get("years") or [None, None])[1]})
        for d in v.get("decades", []):
            T["trend_decades"].append({"metric": m, **d})
        for a, d in (v.get("arms") or {}).items():
            T["trend_arms"].append({"metric": m, "arm": a, **d})
    for name, v in (rep.get("classifiers") or {}).items():
        for g, s in (v.get("share_above") or {}).items():
            T["classifiers"].append({"classifier": name, "kind": v.get("kind"), "group": g, "share_above": s,
                                     "mean_score": (v.get("mean_p") or {}).get(g), "threshold": v.get("threshold")})
    for arm, d in ((rep.get("examples") or {}).get("arms") or {}).items():
        for lst, title in EXAMPLE_LISTS:
            for i, r in enumerate(d.get(lst, []), 1):
                T["examples"].append({"arm": arm, "list": lst, "label": title, "rank": i, **r})
    for arm, s in rep.get("success", {}).items():
        for sid, key, _ in S_ROWS:
            T["checklist"].append({"arm": arm, "criterion": sid, "value": s.get(key)})
        T["checklist"].append({"arm": arm, "criterion": "H6", "value": s.get("H6_coherent_modernism_supported")})
        T["checklist"].append({"arm": arm, "criterion": "verdict", "value": s.get("verdict_without_panel")})
    for arm, r in ((rep.get("calibration_B") or {}).get("arms") or {}).items():
        for t, d in (r.get("targets") or {}).items():
            for comp, c in (("corpus", d.get("vs_corpus")), ("best_baseline", d.get("vs_best_baseline"))):
                if c:
                    T["calibration"].append({"arm": arm, "target": t, "comparison": comp,
                                             "comparator": c.get("baseline", "calib1890 corpus"),
                                             **{k: c.get(k) for k in ("mean_x", "mean_y", "diff", "ci_lo", "ci_hi",
                                                                      "p")}, "supported": d.get("supported")})
    return {k: v for k, v in T.items() if v}


def write_tables(rep: dict, out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for name, rows in tidy_tables(rep).items():
        cols: list[str] = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        path = os.path.join(out_dir, f"{name}.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: ("" if r.get(k) is None else public_paths(r.get(k))) for k in cols})
        written.append(path)
    return written


PROSE_SLOTS = {"summary": "<!-- WRITE: two or three sentences", "exploratory": "<!-- WRITE: anything not in the",
               "panel": "<!-- WRITE: S6 results"}
_NUM = re.compile(r"(?<![\w.`-])\d[\d,]*(?:\.\d+)?")


def prose_numbers(text: str) -> list[str]:
    """Numbers in prose outside `code` spans (identifiers such as H3, S6 or 10.1-style section names inside words are
    not numbers here), commas removed."""
    plain = re.sub(r"`[^`]*`", " ", text)
    return [m.group(0).replace(",", "").rstrip(",") for m in _NUM.finditer(plain)]


def apply_prose(md: str, prose: dict, source: str) -> str:
    """Put the drafted prose into the WRITE slots. Every number in it must already appear in the rendered report
    (tables, verdict lines, section 11), so prose can only restate what report.json holds; else SystemExit."""
    plain = md.replace(",", "")
    missing = sorted({n for k in PROSE_SLOTS for n in prose_numbers(prose.get(k) or "")
                      if not re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d])", plain)})
    if missing:
        raise SystemExit(f"{source}: numbers not found in the rendered report: {', '.join(missing)}")
    lines = md.split("\n")
    for key, prefix in PROSE_SLOTS.items():
        text = (prose.get(key) or "").strip()
        if not text:
            continue
        idx = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(idx) != 1:
            raise SystemExit(f"{source}: slot {key!r} found {len(idx)} times in report.md")
        lines[idx[0]] = f"<!-- prose `{key}` from {source} ({prose.get('status', 'draft')}) -->\n\n{text}"
    return "\n".join(lines)


def render_files(report_json: str, out_md: str | None = None, tables_dir: str | None = None,
                 prereg_path: str | None = None, training_facts: str | None = None,
                 prose_path: str | None = None) -> tuple[str, list[str]]:
    """training_facts: attach (or replace) the limitations shown in section 11; report.json is rewritten with them
    so the json and the markdown never disagree."""
    rep = json.load(open(report_json, encoding="utf-8"))
    if training_facts:
        rep["training_facts"] = load_training_facts(training_facts)
        with open(report_json, "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1, default=str)
    prereg_path = prereg_path or (FROZEN_PREREG if os.path.exists(FROZEN_PREREG) else None)
    prereg = json.load(open(prereg_path, encoding="utf-8")) if prereg_path else None
    base = os.path.dirname(os.path.abspath(report_json))
    out_md = out_md or os.path.join(base, "report.md")
    md = render(rep, prereg)
    if prose_path:
        raw = open(prose_path, "rb").read()
        src = f"{os.path.relpath(os.path.abspath(prose_path), REPO)} sha-256 {hashlib.sha256(raw).hexdigest()[:12]}"
        md = apply_prose(md, json.loads(raw), src)
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(md)
    return out_md, write_tables(rep, tables_dir or os.path.join(base, "tables"))
