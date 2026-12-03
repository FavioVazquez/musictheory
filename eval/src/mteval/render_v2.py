"""Render a v2 `report.json` (eval/v2/REPORT_SCHEMA.md) as the eval lane's own `report.md`, for human review.

Rendering only: nothing here computes a statistic or changes a verdict; every number is copied from report.json. The
phase-one section renderers in render.py are reused for the shared shape (checklist, hypotheses, co-occurrence,
copying, trend, calibration B, examples); the v2 sections (provenance of the v2 protocol, report facts,
coherence floor rule, arm C pools, S6-auto, sensitivities, arm E, changes, replication, phase one beside v2) are
rendered here. Every section tolerates missing keys: control and sensitivity reports lack many of them. All text goes
through public_paths, so no machine path reaches report.md.

Period classifier tables (the primary `classifiers` section and the v1.4.2-reference tables inside the sensitivity
entry) are rendered with render.py's section_classifiers: numbers only. tests/test_protocol_guards.py gives this module
render.py's formatting-only exemption and limits its imports to render.py and the standard library.

    from mteval.render_v2 import render_v2_files; render_v2_files("out/report_v2_main/report.json")
"""

from __future__ import annotations

import json
import os

from .render import (H_NAMES, _num, ci, f, mark, pct, public_paths, pval, section_calibration, section_checklist,
                     section_classifiers, section_cooccurrence, section_copying, section_examples,
                     section_hypotheses, section_trend, signed, table)

EVAL_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V2_PREREG = os.path.join(EVAL_DIR, "v2", "prereg.json")
NOT_PRESENT = "Not present in this report."
COPY_FREE_GROUP = "heldout_pre1910 copy-free (baseline)"
FULL_HELDOUT_GROUP = "heldout_pre1910 (baseline)"
SPLIT_COLS = ["policy", "new_train", "new_val", "new_test", "new_excluded", "cross_split_new_new_links",
              "cross_split_new_v142_links", "new_train_linked_to_v142_heldout"]


# ---------------------------------------------------------------------------------------------- helpers

def _retitle(lines: list[str], title: str) -> list[str]:
    """A reused phase-one section under the v2 title (its fixed phase-one number dropped; numbered at the end)."""
    if lines and lines[0].startswith("## "):
        return [f"## {title}"] + lines[1:]
    return lines


def _absent(title: str, what: str = NOT_PRESENT) -> list[str]:
    return [f"## {title}", "", what, ""]


def _d(x) -> dict:
    return x if isinstance(x, dict) else {}


def _l(x) -> list:
    return x if isinstance(x, list) else []


def _score(x, unit: str | None) -> str:
    """A judge score: years with one decimal (3 significant digits would print 1,904), else as f()."""
    v = _num(x)
    if unit == "year" and v is not None:
        return f"{v:.1f}"
    return f(x)


def _score_ci(v, lo, hi, unit) -> str:
    return f"{_score(v, unit)} [{_score(lo, unit)}, {_score(hi, unit)}]"


def _number_sections(lines: list[str]) -> list[str]:
    out, n = [], 0
    for ln in lines:
        if ln.startswith("## "):
            n += 1
            ln = f"## {n}. {ln[3:]}"
        out.append(ln)
    return out


def _load_prereg(path: str = V2_PREREG) -> dict:
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------------------------------------- v2 sections

def section_title(rep: dict) -> list[str]:
    arms = _d(rep.get("primary"))
    if arms and all(str(a).endswith("scores_only") for a in arms):  # the score-only control (section 16)
        L = [f"# v2 evaluation report: score-only control, scored against experiment "
             f"`{rep.get('experiment', 'not present')}` (phase {rep.get('phase', 'not present')}; descriptive)", ""]
    else:
        L = [f"# v2 evaluation report: experiment `{rep.get('experiment', 'not present')}` "
             f"(phase {rep.get('phase', 'not present')})", ""]
    sens = rep.get("sensitivity")
    if sens:
        L += [f"> **SENSITIVITY: {sens} (exploratory)**. A pre-registered sensitivity analysis (protocol section 16), "
              "not the confirmatory report; no verdict below is the study's verdict.", ""]
    L += [f"Created {rep.get('created') or '(date not present)'} by `eval report-v2`; rendered by `render_v2` from "
          "report.json (every number below is copied from it).", ""]
    return L


def section_provenance_v2(rep: dict) -> list[str]:
    prov = _d(rep.get("provenance"))
    if not prov and not rep.get("created"):
        return _absent("Provenance")
    proto = _d(prov.get("protocol"))
    rows = [["protocol commit", f"`{proto.get('commit', 'not present')}`"],
            ["protocol verified", mark(proto.get("verified")) if "verified" in proto else "not present"]]
    for k, label in (("freeze_commit", "freeze commit"), ("main_ref", "main ref"),
                     ("prereg_sha256", "docs/v2/prereg.json sha256"), ("amendments_sha256", "amendments.json sha256"),
                     ("preregistration_sha256", "PREREGISTRATION.md sha256"), ("sha256_frozen", "sha256 frozen"),
                     ("path", "protocol path")):
        if proto.get(k):
            rows.append([label, f"`{proto[k]}`"])
    ids = proto.get("amendment_ids") or proto.get("amendments")
    if ids:
        rows.append(["amendments", ", ".join(str(i) for i in ids)])
    builds = _l(prov.get("data_builds"))
    if builds:
        rows.append(["data builds pinned", "; ".join(f"{b.get('name')}: `{b.get('manifest_sha256')}`"
                                                    for b in builds if isinstance(b, dict))])
    rows.append(["data build manifest sha256", f"`{prov.get('build_manifest_sha256', 'not present')}`"])
    if prov.get("build_manifest"):
        rows.append(["data build manifest", f"`{prov['build_manifest']}`"])
    if prov.get("code_sha"):
        rows.append(["eval code commit", f"`{prov['code_sha']}`"])
    if "eval_tree_clean" in prov:
        rows.append(["eval/ clean", mark(prov.get("eval_tree_clean"))])
    if rep.get("prereg_version"):
        rows.append(["prereg version", rep["prereg_version"]])
    rows.append(["report created", rep.get("created", "not present")])
    checked = _l(rep.get("arm_C_rule_checked"))
    if "arm_C_rule_checked" in rep:
        rules = sorted({str(c.get("rule")) for c in checked if isinstance(c, dict)})
        rows.append(["arm C selection rule checked", f"{len(checked)} run(s)" + (f": {'; '.join(rules)}" if rules
                                                                                  else "")])
    L = ["## Provenance", ""] + table(["item", "value"], rows) + [""]
    runs = _d(rep.get("runs"))
    if runs:
        L += table(["run", "frozen", "manifest commit", "samples per arm|train_seed"],
                   [[f"`{rd}`", mark(_d(v).get("frozen")), _d(v).get("committed", "-"),
                     ", ".join(f"{k}: {n}" for k, n in _d(_d(v).get("counts")).items())]
                    for rd, v in runs.items()]) + [""]
    return L


def _fact_line(i: int, it: dict) -> str:
    rev = f"; revised {it['revised']}" if it.get("revised") else ""
    return f"{i}. **{it.get('id')}** ({it.get('kind', '-')}, {it.get('date', '-')}{rev}): {it.get('text', '')}"


def _own_section(it: dict) -> bool:
    """Facts rendered in their own section, not in the report-facts list: operations (the operations log) and items
    with a "section" key (e.g. "s6_auto")."""
    return it.get("kind") == "operation" or bool(it.get("section"))


def section_operations_log(rep: dict) -> list[str]:
    ops = [_d(it) for it in _l(rep.get("report_facts")) if _d(it).get("kind") == "operation"]
    if not ops:
        return []
    L = ["## Operations log", "",
         "Operational events while the reports were computed (eval/v2/report_facts.json, kind `operation`). None "
         "changes a rule, an input or a result.", ""]
    return L + [_fact_line(i, it) for i, it in enumerate(ops, 1)] + [""]


def section_report_facts(rep: dict) -> list[str]:
    facts = [it for it in _l(rep.get("report_facts"))
             if not _own_section(_d(it)) or (_d(it).get("section") and not rep.get(_d(it)["section"]))]
    if not facts:
        return _absent("Report facts (deviations first)")
    L = ["## Report facts (deviations first)", "",
         "Disclosed facts from eval/v2/report_facts.json, in the order the report holds them (deviations first).", ""]
    for i, it in enumerate(facts, 1):
        L.append(_fact_line(i, _d(it)))
    elsewhere = [_d(it) for it in _l(rep.get("report_facts")) if _d(it) not in [_d(x) for x in facts]
                 and (not _d(it).get("requires_arm") or _d(it)["requires_arm"] in _d(rep.get("primary")))]
    if elsewhere:
        where = {"operation": "Operations log", "s6_auto": "S6-auto", "success": "Success checklist",
                 "changes": "Changes from phase one"}
        L += ["", "Also in this report, shown in the section they concern: " + "; ".join(
            f"**{it.get('id')}** ({it.get('kind')}, {where.get(it.get('section') or it.get('kind'), 'see below')})"
            for it in sorted(elsewhere, key=lambda x: x.get("kind") != "deviation")) + "."]
    return L + [""]


def section_headline(rep: dict) -> list[str]:
    h = rep.get("headline")
    return ["## Headline", "", str(h), ""] if h else []


def section_checklist_v2(rep: dict) -> list[str]:
    L = section_checklist(rep)
    if not L:
        return _absent("Success checklist")
    L = _retitle(L, "Success checklist (v2 protocol; S2 and S4 combine the full and copy-free held-out sets)")
    succ = rep.get("success", {})
    arms = sorted(succ)
    if any("S6_auto" in _d(succ[a]) for a in arms):
        row = "| " + " | ".join(["S6-auto", "automated listening panel (section 14)"] +
                                [str(_d(succ[a]).get("S6_auto", "-")) for a in arms]) + " |"
        at = next((i for i, ln in enumerate(L) if ln.startswith("| S6 |")), None)
        if at is not None:  # v2 has no human panel: S6 is S6-auto (owner decision 2026-11-23, section 14)
            L[at] = "| " + " | ".join(["S6", "listening panel (replaced in v2)"] +
                                      ["replaced by S6-auto" for _ in arms]) + " |"
        L.insert(at + 1 if at is not None else len(L) - 1, row)
        if any(_d(succ[a]).get("verdict") for a in arms):
            vrow = "| " + " | ".join(["verdict", "section 10.1 wording, S6 = S6-auto"] +
                                     [str(_d(succ[a]).get("verdict", "-")) for a in arms]) + " |"
            L.insert((at + 2) if at is not None else len(L) - 1, vrow)
    for it in _l(rep.get("report_facts")):  # a dated fact can replace one checklist cell (e.g. a deviation)
        c = _d(_d(it).get("cell"))
        if c.get("row") and c.get("arm") in arms:
            at = next((i for i, ln in enumerate(L) if ln.startswith(f"| {c['row']} |")), None)
            if at is not None:
                cells = L[at].split("|")
                cells[3 + arms.index(c["arm"])] = f" {c.get('text')} "
                L[at] = "|".join(cells)
    notes = [_d(it) for it in _l(rep.get("report_facts")) if _d(it).get("section") == "success"]
    if notes:
        L += ["", "Notes on this checklist (report facts):", ""] + [_fact_line(i, it) for i, it in enumerate(notes, 1)]
    return L


def section_hypotheses_v2(rep: dict, alpha, names: dict) -> list[str]:
    if not rep.get("primary"):
        return _absent("Hypotheses H1-H6")
    lean = {k: v for k, v in rep.items() if k != "arm_C_pools"}  # the pools get their own section below
    return _retitle(section_hypotheses(lean, alpha, names), "Hypotheses H1-H6 per arm")


def section_floors(rep: dict) -> list[str]:
    floors, rule = rep.get("coherence_floors"), _d(rep.get("coherence_floor_rule"))
    filt, cap = _d(rep.get("population_filters")), _d(rep.get("piece_length_cap"))
    if not (floors or rule or filt or cap):
        return _absent("Coherence floors and population filters")
    L = ["## Coherence floors and population filters", ""]
    if rule:
        exc = rule.get("sources_excluded") or []
        L += [f"Rule: percentile {f(rule.get('percentile'))} of the val split; sources excluded from the floors: "
              + (", ".join(f"`{s}`" for s in exc) or "none") + ".", ""]
    if isinstance(floors, dict) and floors:
        L += table(["floor", "value"], [[f"`{k}`", f(v)] for k, v in floors.items()]) + [""]
    elif floors is None:
        L += ["Floors: not present.", ""]
    if filt:
        excl = filt.get("exclude_sources") or []
        L += ["Population filters: sources excluded from every real-music table: "
              + (", ".join(f"`{s}`" for s in excl) or "none") + ".", ""]
        removed = _d(filt.get("removed"))
        if removed:
            L += table(["table", "records removed"], [[k, f(v)] for k, v in removed.items()]) + [""]
        if "s6_omr_ids_dropped" in filt:
            L += [f"S6-auto: {f(filt['s6_omr_ids_dropped'])} OMR piece ids dropped from every scored group.", ""]
    if cap:
        rows = _l(cap.get("rows"))
        L += [f"Piece length cap: {f(cap.get('cap_quarters'))} quarter notes as scored; {len(rows)} piece(s) over it "
              "(extraction error, excluded like a parse failure)" + (":" if rows else "."), ""]
        if rows:
            L += table(["group", "id", "quarters"], [[_d(r).get("group"), f"`{_d(r).get('id')}`",
                                                       f(_d(r).get("quarters"))] for r in rows]) + [""]
    return L


def section_arm_c_pools(rep: dict) -> list[str]:
    cp = _d(rep.get("arm_C_pools"))
    if not cp:
        return []
    L = ["## Arm C pools", ""]
    if cp.get("rule"):
        L += [f"Rule: {cp['rule']}.", ""]
    L += [f"Reference: `{cp.get('reference', 'not present')}`."
          + (f" Missing (not given): {', '.join(f'`{m}`' for m in cp['missing'])}." if cp.get("missing") else ""), ""]
    L += table(["pool", "given", "n kept", "n coherent", "status"],
               [[f"`{_d(r).get('name')}`", mark(_d(r).get("given")), f(_d(r).get("n")), f(_d(r).get("n_coherent")),
                 _d(r).get("status", "-")] for r in _l(cp.get("rows"))]) + [""]
    return L


def section_cooccurrence_v2(rep: dict) -> list[str]:
    L = section_cooccurrence(rep)
    return _retitle(L, "Co-occurrence and coherence") if L else _absent("Co-occurrence and coherence")


def section_copying_v2(rep: dict) -> list[str]:
    if not (rep.get("copy") or rep.get("originality") or rep.get("analysis_population")
            or rep.get("heldout_copy_free")):
        return _absent("Copying and originality")
    L = _retitle(section_copying(rep), "Copying and originality")
    cf = _d(rep.get("heldout_copy_free"))
    if not cf:
        return L
    L += ["### Held-out set: full and copy-free side by side (Amendment 6 item 10)", "",
          f"Pinned copy-free list `{cf.get('path')}` (sha256 `{cf.get('sha256')}`), {f(cf.get('n_copy_free'))} pieces; "
          f"rule: {cf.get('rule')}. S2 and S4 must pass against both versions.", ""]
    orig = _d(rep.get("originality"))
    full, free = _d(orig.get(FULL_HELDOUT_GROUP)), _d(orig.get(COPY_FREE_GROUP))
    wins = sorted(set(full) | set(free), key=lambda w: float(w) if _num(w) is not None else 0.0)
    if wins:
        rows = []
        for w in wins:
            a, b = _d(full.get(w)), _d(free.get(w))
            rows.append([f"{w}-beat", f"{f(a.get('mean'))} {ci(a.get('ci_lo'), a.get('ci_hi'))}", f(a.get("n")),
                         f"{f(b.get('mean'))} {ci(b.get('ci_lo'), b.get('ci_hi'))}", f(b.get("n"))])
        L += ["Originality of the held-out baseline (S4's range):", ""]
        L += table(["window", "full mean [CI]", "full n", "copy-free mean [CI]", "copy-free n"], rows) + [""]
    co_rows = []
    for arm, r in sorted(_d(rep.get("primary")).items()):
        co = _d(_d(r).get("cooccurrence"))
        c2 = _d(co.get("heldout_copy_free"))
        if co or c2:
            co_rows.append([arm, pct(co.get("share_heldout")), pval(co.get("p_vs_heldout")), f(c2.get("n")),
                            pct(c2.get("share")), pval(c2.get("p"))])
    if co_rows:
        L += ["Co-occurrence against the held-out set (S2):", ""]
        L += table(["arm", "full share", "full p", "copy-free n", "copy-free share", "copy-free p"], co_rows) + [""]
    return L


def section_trend_v2(rep: dict) -> list[str]:
    return _retitle(section_trend(rep), "Trend extrapolation")


def section_calibration_v2(rep: dict) -> list[str]:
    return _retitle(section_calibration(rep), "Calibration B (calib1890)")


def section_classifiers_v2(rep: dict) -> list[str]:
    return _retitle(section_classifiers(rep), "Period classifiers (evaluation only, descriptive; section 15)")


def _judge_arm_tests(a: dict) -> dict[str, dict]:
    """The arm row's comparisons in the schema shape ({"vs_heldout": {diff, ci, p, p_holm}, ...}) or in s6_section's
    ({"p": {...}, "p_holm": {...}, "tests": {...}, "best_baseline"}); numbers copied, never derived."""
    p, ph, tests = _d(a.get("p")), _d(a.get("p_holm")), _d(a.get("tests"))
    out = {}
    for key, alt in (("vs_heldout", "vs_heldout"), ("vs_baseline", "vs_best_baseline"), ("vs_E0", "vs_E0"),
                     ("vs_ngram", "vs_ngram")):
        d = dict(_d(a.get(key)) or _d(a.get(alt)) or _d(tests.get(key)))
        if "p" not in d and alt in p:
            d["p"] = p[alt]
        if "p_holm" not in d and alt in ph:
            d["p_holm"] = ph[alt]
        if key == "vs_baseline" and "baseline" not in d and a.get("best_baseline"):
            d["baseline"] = a["best_baseline"]
        if d:
            out[key] = d
    return out


def _gate_sets(g: dict) -> list[tuple[str, dict]]:
    sets = g.get("sets")
    if isinstance(sets, dict):
        return [(k, _d(v)) for k, v in sets.items()]
    if isinstance(sets, list):
        return [(k, _d(g.get(k))) for k in sets]
    return []


def section_judge(j: dict) -> list[str]:
    unit = j.get("unit") or ("year" if j.get("measure") == "judged_year" or j.get("id") == "judge1" else None)
    model = _d(j.get("model"))
    L = [f"### Judge `{j.get('id')}`" + (f": {j['label']}" if j.get("label") else ""), ""]
    bits = [f"measure `{j.get('measure', '-')}`", f"unit {unit or '-'}"]
    if j.get("input"):
        bits.append(f"input {j['input']}")
    if model:
        bits.append("model " + ", ".join(f"{k} `{v}`" for k, v in model.items()))
    th = _d(j.get("threshold"))
    if th:
        bits.append(f"threshold {th.get('label') or th.get('value')}")
    L += ["; ".join(bits) + ".", ""]
    g = _d(j.get("validation_gate"))
    if g:
        L += [f"Validation gate: passed **{mark(g.get('passed'))}**" + (f". {g['text']}" if g.get("text") else "")
              + (f". Year MAE (descriptive): {f(g['year_mae'])}" if g.get("year_mae") is not None else "") + ".", ""]
        sets = _gate_sets(g)
        if sets:
            L += table(["set", "AUC", "95% CI", "n pos", "n neg", "recognised excluded", "passed"],
                       [[k, f(v.get("auc")), f"[{f(v.get('ci_lo'))}, {f(v.get('ci_hi'))}]", f(v.get("n_pos")),
                         f(v.get("n_neg")), f(v.get("n_recognised_excluded")), mark(v.get("passed"))]
                        for k, v in sets]) + [""]
    else:
        L += ["Validation gate: not present.", ""]
    arms = [_d(a) for a in _l(j.get("arms"))]
    if arms:
        rows, extra = [], []
        for a in arms:
            t = _judge_arm_tests(a)
            h, b = t.get("vs_heldout", {}), t.get("vs_baseline", {})
            rows.append([a.get("arm"), a.get("unit_of_test", "-"), f(a.get("n")),
                         _score_ci(a.get("median"), a.get("median_ci_lo"), a.get("median_ci_hi"), unit),
                         _score_ci(a.get("value", a.get("mean")), a.get("ci_lo"), a.get("ci_hi"), unit),
                         signed(h.get("diff")), ci(h.get("ci_lo"), h.get("ci_hi")) if "ci_lo" in h else "-",
                         pval(h.get("p_holm")), b.get("baseline", "-"), signed(b.get("diff")),
                         ci(b.get("ci_lo"), b.get("ci_hi")) if "ci_lo" in b else "-", pval(b.get("p_holm")),
                         mark(a["median_above_threshold"]) if "median_above_threshold" in a else "-",
                         f"**{mark(a.get('met'))}**", f(a.get("n_recognised"))])
            for key in ("vs_E0", "vs_ngram"):
                if key in t:
                    d = t[key]
                    extra.append([a.get("arm"), key, signed(d.get("diff")),
                                  ci(d.get("ci_lo"), d.get("ci_hi")) if "ci_lo" in d else "-", pval(d.get("p")),
                                  pval(d.get("p_holm"))])
        L += table(["arm", "unit of test", "n", "median [95% CI]", "mean [95% CI]", "vs held-out diff", "95% CI",
                    "p Holm", "best baseline", "vs baseline diff", "95% CI", "p Holm", "median > threshold", "met",
                    "n recognised"], rows) + [""]
        if extra:
            L += table(["arm", "comparison", "diff", "95% CI", "p", "p Holm"], extra) + [""]
    refs = [_d(r) for r in _l(j.get("references"))]
    if refs:
        L += ["References (descriptive):", ""]
        L += table(["group", "n", "mean [95% CI]", "median [95% CI]"],
                   [[r.get("label") or r.get("group"), f(r.get("n")),
                     _score_ci(r.get("value"), r.get("ci_lo"), r.get("ci_hi"), unit),
                     _score_ci(r.get("median"), r.get("median_ci_lo"), r.get("median_ci_hi"), unit)]
                    for r in refs]) + [""]
    sl = _d(j.get("style_labels"))
    if sl:
        L += ["Style labels (descriptive):", ""]
        L += table(["group", "labels (share)"],
                   [[g, ", ".join(f"{_d(x).get('label')} ({pct(_d(x).get('share'))})" for x in _l(v))]
                    for g, v in sl.items()]) + [""]
    rr = _d(j.get("ragtime_reported"))
    if rr:
        L += ["Ragtime score reported (descriptive):", ""]
        L += table(["group", "ragtime"], [[g, f(v)] for g, v in rr.items()]) + [""]
    return L


def section_s6_auto(rep: dict) -> list[str]:
    title = "S6-auto (automated listening panel, section 14)"
    s6 = _d(rep.get("s6_auto"))
    arms = _d(rep.get("primary"))
    if not s6 and arms and all(str(a).endswith("scores_only") for a in arms):
        return _absent(title, "Not scored by S6-auto: the panel scored the main1909 and calib1890 sets only; the S6 "
                              "report facts listed above concern those reports.")
    if not s6:
        return _absent(title)
    L = [f"## {title}", "", f"Rule: {s6.get('rule', 'not present')}." +
         (f" Verdict: **{s6['verdict']}**." if s6.get("verdict") else
          " Status per arm: " + ", ".join(f"arm {a} **{v}**" for a, v in sorted(_d(s6.get("status")).items())) + "."),
         ""]
    if "judges_passed" in s6:
        L += [f"Judges passing their validation gate for this experiment: "
              f"{', '.join(f'`{j}`' for j in _l(s6.get('judges_passed'))) or 'none'}.", ""]
    status = _d(s6.get("status"))
    if status:
        L += table(["arm", "S6-auto status"], [[a, f"**{v}**"] for a, v in sorted(status.items())]) + [""]
    for j in _l(s6.get("judges")):
        L += section_judge(_d(j))
    ee = _d(s6.get("extraction_error_pieces"))
    if ee:
        L += ["### Scored pieces the report's extraction marks as errors (Amendment 7)", "",
              f"{f(ee.get('n'))} piece(s); ids not resolved to a run: {f(ee.get('unresolved_ids'))}. They stay scored; "
              "this counts them.", ""]
        pg = _d(ee.get("per_group"))
        if pg:
            L += table(["group", "pieces"], [[g, f(n)] for g, n in pg.items()]) + [""]
    runs = [_d(it) for it in _l(rep.get("report_facts")) if _d(it).get("section") == "s6_auto"]
    if runs:
        L += ["### Report facts for this section", ""] + [_fact_line(i, it) for i, it in enumerate(runs, 1)] + [""]
    if rep.get("s6_published_dir"):
        L += [f"The scored sets (generated pieces only) are published at `{rep['s6_published_dir']}/` "
              "(README.md there).", ""]
    return L


def _rerun_table(hyps: dict) -> list[str]:
    rows = []
    for arm, hs in sorted(_d(hyps).items()):
        for hid, h in _d(hs).items():
            h = _d(h)
            c, b = _d(h.get("vs_corpus")), _d(h.get("vs_best_baseline"))
            rows.append([arm, hid, f"`{h.get('metric', '-')}`", signed(c.get("diff")),
                         ci(c.get("ci_lo"), c.get("ci_hi")) if c else "-", pval(c.get("p_holm")),
                         b.get("baseline", "-"), pval(b.get("p_holm")), f"**{mark(h.get('supported'))}**"])
    if not rows:
        return []
    return table(["arm", "H", "metric", "diff vs corpus", "95% CI", "p Holm", "best baseline", "p Holm",
                  "supported"], rows) + [""]


def section_sensitivity_entry(name: str, e: dict) -> list[str]:
    L = [f"### `{name}`" + (" (exploratory)" if e.get("exploratory") else
                            " (descriptive)" if e.get("descriptive") else
                            " (counts only)" if e.get("counts_only") else ""), ""]
    if e.get("text"):
        L += [str(e["text"]), ""]
    if "n_excluded" in e:
        L += [f"Records excluded: {f(e['n_excluded'])}.", ""]
    if e.get("source"):
        L += [f"Source: {e['source']}" + (f" (sha256 `{e['sha256']}`)" if e.get("sha256") else "") + ".", ""]
    n = _d(e.get("n"))
    if n:
        L += ["n analysed: " + ", ".join(f"arm {a} {f(v)}" for a, v in sorted(n.items())) + ".", ""]
    sizes = _d(_d(e.get("analysis_population")).get("sizes"))
    if sizes:
        L += ["Analysis population: " + ", ".join(f"{k} {f(v)}" for k, v in sizes.items()) + ".", ""]
    fl = e.get("coherence_floors")
    if isinstance(fl, dict) and fl:
        L += ["Floors: " + ", ".join(f"`{k}` >= {f(v)}" for k, v in fl.items()) + ".", ""]
    pf = _d(e.get("population_filters"))
    if pf:
        L += ["Population filters: sources excluded "
              + (", ".join(f"`{s}`" for s in pf.get("exclude_sources") or []) or "none")
              + "; removed " + (", ".join(f"{k} {f(v)}" for k, v in _d(pf.get("removed")).items()) or "none") + ".", ""]
    L += _rerun_table(e.get("hypotheses"))
    if isinstance(e.get("classifiers"), dict) and e["classifiers"]:
        L += [x if not x.startswith("## ") else "#### " + x[3:]
              for x in section_classifiers({"classifiers": e["classifiers"]})[2:]]
    succ = _d(e.get("success"))
    if succ:
        L += ["Verdict without the panel: " + "; ".join(f"arm {a}: {_d(s).get('verdict_without_panel')}"
                                                         for a, s in sorted(succ.items())) + ".", ""]
    s6 = _d(e.get("s6_auto"))
    if s6:
        L += ["S6-auto status: " + (", ".join(f"arm {a} {v}" for a, v in sorted(_d(s6.get("status")).items()))
                                    or "none") + ".", ""]
    rows = [_d(r) for r in _l(e.get("rows"))]
    if rows:
        cols = SPLIT_COLS + [k for r in rows for k in r if k not in SPLIT_COLS]
        cols = list(dict.fromkeys(cols))
        L += table(cols, [[f(r.get(c)) if c != "policy" else r.get(c, "-") for c in cols] for r in rows]) + [""]
    return L


def section_sensitivities(rep: dict) -> list[str]:
    title = "Sensitivities (exploratory, protocol section 16)"
    sens = _d(rep.get("sensitivities"))
    if not sens:
        return _absent(title)
    L = [f"## {title}", ""]
    for name, e in sens.items():
        L += section_sensitivity_entry(name, _d(e))
    return L


def section_arm_e(rep: dict) -> list[str]:
    e = _d(rep.get("arm_E"))
    if not e:
        return []
    L = ["## Arm E (iterated self-training, section 12)", "",
         f"Verdict: **{e.get('verdict', 'not present')}**." + (f" Rule: {e['rule']}." if e.get("rule") else "")
         + (f" Final generation: {e['final_generation']}." if "final_generation" in e else ""), ""]
    cr = _d(e.get("criteria"))
    if cr:
        rows = [[k, mark(cr[k])] for k in ("S1", "S2", "S3", "S4", "S5", "S6", "H6") if k in cr]
        rows.append(["supported H1-H5", ", ".join(cr.get("supported_H1_H5") or []) or "none"])
        L += table(["criterion", "value"], rows) + [""]
    tests = _d(e.get("tests"))
    if tests:
        rows = []
        for key, t in tests.items():
            t = _d(t)
            for comp in ("E_vs_E0", "E_vs_corpus", "E_vs_ngram"):
                d = _d(t.get(comp))
                if d:
                    rows.append([key, comp, signed(d.get("diff")), ci(d.get("ci_lo"), d.get("ci_hi")),
                                 f(d.get("n_pairs")), pval(d.get("p")), pval(d.get("p_holm")),
                                 mark(t.get("supported"))])
        if rows:
            L += table(["key", "comparison", "HL diff", "95% CI", "pairs", "p", "p Holm", "supported"], rows) + [""]
    return L


def _ladder_text(v, keys) -> str:
    """A recipe field as text: the model lane's extract gives a dict ({size, budget, run|note, rule}), a test a str."""
    if isinstance(v, dict):
        parts = [str(v[k]) for k in keys if v.get(k) not in (None, "")]
        return " ".join(parts[:2]) + (f" ({'; '.join(parts[2:])})" if len(parts) > 2 else "")
    return "" if v is None else str(v)


def section_ladder(rep: dict) -> list[str]:
    """Section 3.3: every ladder rung and the recipe choice (model/results/v2_ladder.json, copied at its sha256)."""
    lad = _d(rep.get("ladder"))
    if not lad:
        return []
    L = ["## Ladder and the chosen recipe (protocol section 3.3)", "",
         f"Source: `{lad.get('path', 'model/results/v2_ladder.json')}` (sha256 `{lad.get('sha256')}`).", ""]
    rows = [_d(r) for r in _l(lad.get("rows") or lad.get("rungs"))]

    def bpb(r, k):
        v = r.get("val_bpb")
        return v.get(k) if isinstance(v, dict) else r.get(f"val_bpb_{k}")

    if rows:
        L += table(["size", "budget", "status", "best step", "abc val BPB", "music_prose val BPB", "general val BPB"],
                   [[r.get("size"), r.get("budget"), r.get("status"), f(r.get("best_step")),
                     f(bpb(r, "abc"), 4), f(bpb(r, "music_prose"), 4), f(bpb(r, "general"), 4)] for r in rows]) + [""]
    bps = _d(lad.get("budget_per_size"))
    if bps:
        L += ["Budget picked per size: " + ", ".join(
            f"{k} {v.get('budget') if isinstance(v, dict) else v}" for k, v in bps.items()) + ".", ""]
    if lad.get("chosen_recipe"):
        L += [f"Chosen recipe: {_ladder_text(lad['chosen_recipe'], ('size', 'budget', 'run', 'rule'))}.", ""]
    n5 = lad.get("needs_500m")
    if n5 is not None:
        yes = (n5.get("answer") == "yes") if isinstance(n5, dict) else bool(n5)
        when = n5.get("decided_utc") if isinstance(n5, dict) else lad.get("needs_500m_stamp_utc")
        basis = n5.get("basis") if isinstance(n5, dict) else None
        L += ["500M rung: " + ("trained (NEEDS_500M)" if yes else
                               "not trained: the pre-registered rule did not call for it (NEEDS_500M = no)")
              + (f", decided {when}" if when else "") + (f"; basis: {basis}" if basis else "") + ".", ""]
    if lad.get("final_recipe"):
        L += [f"Final recipe after the pilot gate: {_ladder_text(lad['final_recipe'], ('size', 'budget', 'note'))}.", ""]
    return L


def section_changes(rep: dict) -> list[str]:
    ch = [_d(c) for c in _l(rep.get("changes"))]
    if not ch:
        return _absent("Changes from phase one (protocol section 17)")
    notes = [_d(it) for it in _l(rep.get("report_facts")) if _d(it).get("section") == "changes"
             and (not _d(it).get("requires_arm") or _d(it)["requires_arm"] in _d(rep.get("primary")))]
    marks = [_d(it.get("changes_rows")) for it in notes if it.get("changes_rows")]

    def cons(c):  # a dated fact can append a note to the rows whose consequence states something not computed here
        t = str(c.get("consequence"))
        for m in marks:
            if any(x in t for x in m.get("match") or []):
                t += f" **{m.get('append')}**"
        return t

    L = ["## Changes from phase one (protocol section 17)", ""] + \
        table(["phase-one observation", "v2 consequence"], [[c.get("observation"), cons(c)] for c in ch]) + [""]
    if notes:
        L += ["Notes (report facts): the table states the protocol; where this report departs from it:", ""] + \
            [_fact_line(i, it) for i, it in enumerate(notes, 1)] + [""]
    return L


def section_replication(rep: dict) -> list[str]:
    r = _d(rep.get("replication"))
    if not r:
        return _absent("Replication", "Not present in this report (main1909 arm A H3 only).")
    return ["## Replication", "",
            f"{r.get('experiment')} arm {r.get('arm')} {r.get('hypothesis')}: supported **{mark(r.get('supported'))}**. "
            f"{r.get('text', '')}", ""]


def section_phase_one(rep: dict) -> list[str]:
    p1 = _d(rep.get("phase_one"))
    if not p1:
        return _absent("Phase one beside v2")
    verd, succ = _d(p1.get("verdicts")), _d(rep.get("success"))
    s6 = _d(_d(rep.get("s6_auto")).get("status"))
    L = ["## Phase one beside v2", "", f"Phase one S6: {p1.get('s6', 'not present')}.", ""]
    arms = sorted(set(verd) | set(succ))
    if arms:
        L += table(["arm", "phase one verdict", "v2 verdict without the panel", "v2 S6-auto"],
                   [[a, verd.get(a, "-"), _d(succ.get(a)).get("verdict_without_panel", "-"), s6.get(a, "-")]
                    for a in arms]) + [""]
    else:
        L += ["Phase one verdicts: not present.", ""]
    return L


def section_notes(rep: dict) -> list[str]:
    notes = _l(rep.get("notes"))
    if not notes:
        return _absent("Notes and limitations", "No notes from the run.")
    return ["## Notes and limitations", ""] + [f"- {n}" for n in notes] + [""]


def section_examples_v2(rep: dict) -> list[str]:
    return _retitle(section_examples(rep), "Examples for listening (studio lane)")


# ---------------------------------------------------------------------------------------------- entry points

def render_v2_markdown(rep: dict, prereg: dict | None = None) -> str:
    """report.md text for one v2 report dict (confirmatory, sensitivity or control). prereg (alpha, hypothesis
    names) defaults to the frozen eval/v2/prereg.json when it is readable."""
    rep = rep if isinstance(rep, dict) else {}
    prereg = prereg if prereg is not None else _load_prereg()
    names = {**H_NAMES, **{h["id"]: h["name"] for h in prereg.get("hypotheses", []) if h.get("name")}}
    alpha = prereg.get("alpha")
    body = (section_provenance_v2(rep) + section_report_facts(rep) + section_replication(rep) + section_headline(rep)
            + section_checklist_v2(rep) + section_hypotheses_v2(rep, alpha, names) + section_floors(rep)
            + section_arm_c_pools(rep) + section_cooccurrence_v2(rep) + section_copying_v2(rep)
            + section_trend_v2(rep) + section_calibration_v2(rep) + section_classifiers_v2(rep)
            + section_s6_auto(rep) + section_sensitivities(rep) + section_arm_e(rep) + section_ladder(rep) + section_changes(rep)
            + section_phase_one(rep) + section_notes(rep) + section_examples_v2(rep)
            + section_operations_log(rep))
    return public_paths("\n".join(section_title(rep) + _number_sections(body)))


def render_v2_files(report_json_path: str, out_md: str | None = None) -> str:
    """Read a v2 report.json, write report.md next to it (or to out_md); returns the path written."""
    with open(report_json_path, encoding="utf-8") as fh:
        rep = json.load(fh)
    out_md = out_md or os.path.join(os.path.dirname(os.path.abspath(report_json_path)), "report.md")
    with open(out_md, "w", encoding="utf-8") as fh:
        fh.write(render_v2_markdown(rep))
    return out_md
