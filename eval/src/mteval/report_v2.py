"""v2 report (docs/v2/PREREGISTRATION.md, frozen on main 4f61394, with its amendments): the phase-one analysis of
arms A, B, C (unchanged statistics) plus the v2 gates and sections.

Gates (each refuses; none can be switched off for a confirmatory v2 report):
  * protocol: docs/v2/prereg.json and docs/v2/amendments.json are read with `git show` at a commit that is an ancestor
    of main; eval/v2/prereg.json must be byte-identical to the frozen file; the analysis runs on their overlay
    (mtselect.protocol); docs/v2/PREREGISTRATION.md at that commit must start with the frozen text (byte prefix);
  * data: the build's manifest.json must be the one `data_builds` pins for the named build (v2 null = refused);
  * arm C: every confirmatory arm C run and every C-scoped selected null pool carries selection.json with the v2 rule
    (coherence floor + voice bound before the NLL floor); the phase-one rule is only for the sensitivity report;
  * arm E: every outcome sample named in the arm E spec is frozen (committed manifest) and not marked unseen.
Sections added: phase, protocol provenance, report_facts (deviations first), changes (section 17), replication
(main1909 A H3), phase_one (verdicts beside v2; S6 not run), arm_E (section 12), s6_auto (section 14) when results are
given. Schema: eval/v2/REPORT_SCHEMA.md.
"""

from __future__ import annotations

import json
import os
import subprocess
from types import SimpleNamespace

import numpy as np
import pandas as pd

from mtselect.protocol import overlay

from . import stats
from .copying import CopyIndex
from .extract import load
from .freezing import check_frozen
from .io import iter_run
from .report import (add_derived, build_report, coherence_floors, load_copy_free, originality_section,
                     parse_baseline_spec, run_copies, run_features, select_experiment, trend_section)

EVAL_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FREEZE_COMMIT = "4f61394"
FROZEN_SHA256 = {"PREREGISTRATION.md": "a8ab4d211fc63b1323a2a571b33c5dd199d585a397dc6ded9275a4b777204bae",
                 "prereg.json": "dbae70004caad11dc94416ab882fc0a7fc3a6d9bdcff253cf651133451f465ba"}


# ---------------------------------------------------------------------------------------------- gates


def _git(repo: str, *a: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", repo, *a], capture_output=True)


def _sha(b: bytes) -> str:
    import hashlib

    return hashlib.sha256(b).hexdigest()


def protocol_v2(repo: str, commit: str, main_ref: str = "main", eval_prereg: str | None = None,
                frozen_sha: dict | None = None) -> tuple[dict, dict]:
    """(effective protocol, provenance). Refuses unless every check passes."""
    frozen_sha = frozen_sha or FROZEN_SHA256
    r = _git(repo, "rev-parse", "--verify", f"{commit}^{{commit}}")
    if r.returncode:
        raise SystemExit(f"protocol commit {commit} not found in {repo}")
    full = r.stdout.decode().strip()
    if _git(repo, "merge-base", "--is-ancestor", full, main_ref).returncode:
        raise SystemExit(f"protocol commit {full} is not an ancestor of {main_ref}")
    files = {}
    for name in ("PREREGISTRATION.md", "prereg.json", "amendments.json"):
        r = _git(repo, "show", f"{full}:docs/v2/{name}")
        if r.returncode:
            raise SystemExit(f"docs/v2/{name} is missing at {full}")
        files[name] = r.stdout
    if _sha(files["prereg.json"]) != frozen_sha["prereg.json"]:
        raise SystemExit("docs/v2/prereg.json differs from the frozen file (amendments go to amendments.json)")
    frozen_text = _git(repo, "show", f"{FREEZE_COMMIT}:docs/v2/PREREGISTRATION.md").stdout if frozen_sha is \
        FROZEN_SHA256 else None
    if frozen_text is not None:
        if _sha(frozen_text) != frozen_sha["PREREGISTRATION.md"] or not files["PREREGISTRATION.md"].startswith(
                frozen_text):
            raise SystemExit("docs/v2/PREREGISTRATION.md does not start with the frozen text")
    eval_prereg = eval_prereg or os.path.join(EVAL_DIR, "v2", "prereg.json")
    if open(eval_prereg, "rb").read() != files["prereg.json"]:
        raise SystemExit(f"{eval_prereg} is not byte-identical to the frozen docs/v2/prereg.json")
    amendments = json.loads(files["amendments.json"])
    protocol = overlay(json.loads(files["prereg.json"]), amendments)
    prov = {"verified": True, "commit": full, "main_ref": main_ref, "freeze_commit": FREEZE_COMMIT,
            "prereg_sha256": _sha(files["prereg.json"]), "amendments_sha256": _sha(files["amendments.json"]),
            "amendment_ids": [a["id"] for a in amendments],
            "preregistration_sha256": _sha(files["PREREGISTRATION.md"]),
            "amendment_headings": [ln[4:] for ln in files["PREREGISTRATION.md"].decode().splitlines()
                                   if ln.startswith("### Amendment ")]}
    return protocol, prov


def effective_prereg(protocol: dict, build: str) -> dict:
    """The overlay, with `data_build` set from `data_builds` so the phase-one pin check applies unchanged."""
    pin = next((b.get("manifest_sha256") for b in protocol.get("data_builds", []) if b.get("name") == build), None)
    if not pin:
        raise SystemExit(f"data build {build!r} is not pinned in data_builds (the manifest amendment comes first)")
    pre = json.loads(json.dumps(protocol))
    pre["data_build"] = {"version": build, "manifest_sha256": pin}
    return pre


def selection_rule(run_dir: str) -> str | None:
    p = os.path.join(run_dir, "selection.json")
    return json.load(open(p)).get("rule") if os.path.exists(p) else None


def arm_c_gate(run_dirs: list[str], baseline_specs: list[str], sensitivity: bool = False) -> list[dict]:
    """Arm C runs and C-scoped selected null pools must carry the v2 selection rule (or, for the sensitivity report,
    the phase-one rule)."""
    want = "phase one" if sensitivity else "v2"
    checked = []
    dirs = [d for d in run_dirs if any(str(it.meta.get("selection")) == "C" for it in iter_run(d))]
    dirs += [parse_baseline_spec(s)[2] for s in baseline_specs if "C" in parse_baseline_spec(s)[0]]
    for d in dirs:
        rule = selection_rule(d)
        if not rule or not rule.startswith(want):
            raise SystemExit(f"{d}: selection rule {rule!r}, the v2 {'sensitivity' if sensitivity else 'report'} "
                             f"needs the {want} rule (section 4.3)")
        checked.append({"dir": d, "rule": rule})
    return checked


def copy_free_gate(pre: dict, path: str | None, experiment: str, data_build: str) -> tuple[set | None, dict | None]:
    """Amendment 6 item 10: when the protocol pins a copy-free held-out list, S2 and S4 need it (refused without it);
    a list the protocol does not pin is refused too. Returns (copy-free ids or None, provenance or None)."""
    entry = (pre.get("heldout") or {}).get("copy_free")
    if entry and not path:
        raise SystemExit("the protocol requires --copy-free-list for S2 and S4 (Amendment 6 item 10)")
    if path and not entry:
        raise SystemExit("--copy-free-list given, but the protocol has no heldout.copy_free entry")
    if not entry:
        return None, None
    pin = next((b.get("manifest_sha256") for b in pre.get("data_builds", []) if b.get("name") == data_build), None)
    ids = load_copy_free(path, experiment, entry, pin)
    return ids, {"path": path, "sha256": _sha(open(path, "rb").read()), "n_copy_free": len(ids),
                 "rule": entry.get("rule")}


def arm_e_gate(spec: dict, frozen_dir: str | None) -> None:
    for cond, by_seed in spec.items():
        for seed, d in by_seed.items():
            ok, msg, _ = check_frozen(d, frozen_dir)
            if not ok:
                raise SystemExit(f"arm E {cond} s{seed}: {d} not frozen ({msg}); every outcome sample is frozen first")
            if any(it.meta.get("unseen") is True for it in iter_run(d)):
                raise SystemExit(f"arm E {cond} s{seed}: {d} is marked unseen; outcome samples never are")


# ---------------------------------------------------------------------------------------------- sections


def changes_table(protocol_md: str) -> list[dict]:
    """Section 17's table, row by row: (observation, consequence)."""
    sec = protocol_md.split("## 17.", 1)[1].split("\n## ", 1)[0]
    rows = []
    for ln in sec.splitlines():
        if ln.startswith("|") and not ln.startswith("|---") and "Phase-one observation" not in ln:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if len(cells) >= 2:
                rows.append({"observation": cells[0], "consequence": cells[1]})
    return rows


def report_facts(path: str | None = None) -> list[dict]:
    path = path or os.path.join(EVAL_DIR, "v2", "report_facts.json")
    items = json.load(open(path))["items"]
    return sorted(items, key=lambda x: x["kind"] != "deviation")  # deviations first, order kept otherwise


def replication(rep: dict, experiment: str) -> dict | None:
    if experiment != "main1909" or "A" not in rep.get("primary", {}):
        return None
    h3 = rep["primary"]["A"]["hypotheses"].get("H3", {})
    sup = bool(h3.get("supported"))
    return {"experiment": "main1909", "arm": "A", "hypothesis": "H3", "supported": sup,
            "text": "Phase one's only supported headline hypothesis (main1909 arm A, H3 extended harmony) is "
                    + ("supported" if sup else "not supported") + " in v2."}


def phase_one(phase_one_report: str | None) -> dict:
    out = {"s6": "not run (owner decision, 2026-11-23)"}
    if phase_one_report:
        p1 = json.load(open(phase_one_report))
        out["verdicts"] = {a: s.get("verdict_without_panel") for a, s in p1.get("success", {}).items()}
        out["source"] = phase_one_report
    return out


def _prep(run_dir: str, label: str, floors: dict, index: CopyIndex | None, index_path: str | None, dq_bars: int,
          workers: int | None) -> pd.DataFrame:
    df = run_features(run_dir, workers)
    if index is not None:
        cp = run_copies(run_dir, index, index_path, workers)
        df = df.merge(cp, on="id", how="left")
        df["copy_disqualified"] = (df["copy_bars"].fillna(0) >= dq_bars).astype(float)
    else:
        df["copy_disqualified"] = np.nan
    df = add_derived(df, floors)
    df["group"] = label
    df["run"] = run_dir
    return df


def arm_e_report(args, pre: dict, rep: dict) -> dict:
    """Section 12.3 on the frozen outcome samples (fresh 2,000 from each lineage's generation-4 model); the
    generation-0 baseline is descriptive. spec = {"E": {seed: dir}, "E0": {...}, "ngram": {...}, "g0": {...}}."""
    from .arm_e import analysed, arm_e_calibration, arm_e_section

    spec = json.load(open(args.arm_e_spec))
    spec = {c: {int(k): v for k, v in d.items()} for c, d in spec.items()}
    arm_e_gate(spec, getattr(args, "frozen_dir", None))
    floors = rep["coherence_floors"]
    index = CopyIndex.load(args.index) if args.index else None
    dq = pre["copy"]["disqualify_bars"]
    tabs = {c: {s: _prep(d, f"E:{c}", floors, index, args.index, dq, args.workers).assign(train_seed=s, arm=c)
                for s, d in by.items()} for c, by in spec.items()}
    corpus = add_derived(select_experiment(load(args.corpus_features), args.experiment), floors)
    heldout = add_derived(select_experiment(load(args.heldout_features), args.experiment), floors)
    # real pieces are never copy-disqualified (phase one compares them on the coherent population only); the explicit
    # column keeps arm_e.analysed fail-closed for the lineage tables, which must carry the copy check
    corpus["copy_disqualified"], heldout["copy_disqualified"] = 0.0, 0.0
    lin = {c: tabs[c] for c in ("E", "E0", "ngram")}
    cf_ids = getattr(args, "copy_free_ids", None)
    held_cf = heldout[heldout["id"].astype(str).isin(cf_ids)] if cf_ids is not None else None
    res = arm_e_section(lin, corpus, heldout, pre, held_cf)
    # S4: copies (against the original corpus) excluded; originality of 200 pooled E pieces vs the held-out range
    e_all = pd.concat([analysed(df) for df in lin["E"].values()], ignore_index=True).assign(arm="E")
    o_args = SimpleNamespace(**{**vars(args), "runs": list(spec["E"].values()), "baseline": []})
    orig = originality_section(e_all, {}, o_args, pre, index) if index is not None else {}
    base = orig.get("heldout_pre1910 (baseline)", {}).get("16", {})
    arm = orig.get("model:E", {}).get("16", {})
    s4 = bool(arm.get("mean") is not None and base.get("ci_lo") is not None and arm["mean"] >= base["ci_lo"]) \
        if orig else None
    if s4 is not None and cf_ids is not None:  # v2 Amendment 6 item 10: both held-out ranges
        cf = orig.get("heldout_pre1910 copy-free (baseline)", {}).get("16", {})
        s4 = bool(s4 and cf.get("ci_lo") is not None and arm["mean"] >= cf["ci_lo"])
    # S5: a trend metric of the pooled E pieces beyond the corpus endpoint (bootstrap by lineage, then piece), or H4
    tr = trend_section(corpus[corpus["coherence_ok"] == 1], e_all, pre, args.experiment)
    beyond = {}
    seeds = e_all["train_seed"].to_numpy()
    for m, entry in tr.items():
        if not isinstance(entry, dict) or "pred_endpoint_hi95" not in entry:
            continue
        mean, lo, hi = stats.bootstrap_mean_ci(e_all[m].to_numpy(float), [seeds], pre["n_boot"], pre["stat_seed"])
        beyond[m] = {"mean": mean, "ci_lo": lo, "ci_hi": hi,
                     "beyond_endpoint": bool(lo > entry["pred_endpoint_hi95"] and entry["slope_per_decade"] > 0)}
    s5 = any(v["beyond_endpoint"] for v in beyond.values()) or res["hypotheses"]["H4"]["supported"]
    crit = res["criteria"]
    out = {"final_generation": pre["arm_E"]["final_generation"], "unit": "lineage", "spec": args.arm_e_spec,
           "section": res, "originality": orig, "trend": beyond,
           "criteria": {"S1": crit["S1_three_of_H1_H5_supported"], "S2": crit["S2_cooccurrence"],
                        "S3": crit["S3_coherence"], "S4": s4, "S5": bool(s5), "S6": None,
                        "supported_H1_H5": crit["supported_H1_H5"], "H6": crit["H6_supported"]}}
    if "g0" in spec:  # generation-0 baseline (descriptive): the same outcome from each generation-0 model
        hyps = {h["id"]: h["primary"] for h in pre["hypotheses"]}
        out["generation0"] = {h: {int(s): float(analysed(df)[m].mean()) for s, df in tabs["g0"].items()}
                              for h, m in hyps.items()}
    if args.experiment == "calib1890":
        cb = rep.get("calibration_B", {})
        dc = cb.get("direction_check")
        kept = [t for t, v in dc.items() if v.get("kept")] if isinstance(dc, dict) else list(cb.get("targets", []))
        out["calibration"] = arm_e_calibration(lin, corpus, kept, pre)
    return out


# ---------------------------------------------------------------------------------------------- report


# ---------------------------------------------------------------------------------------------- sensitivities

SENSITIVITIES = ("strict_coherence", "no_omr", "arm_C_phase_one_rule", "h4_without_proto_blues")
RERUN = ("strict_coherence", "no_omr", "arm_C_phase_one_rule")  # each is a full report on the same frozen runs
FLOOR_TOL = 1e-9


def check_floors(computed: dict, frozen: dict, label: str) -> dict:
    """Section 8: the report's floors (non-OMR val) must equal eval/v2/frozen_numbers.json, metric by metric."""
    bad = {m: (computed.get(m), v) for m, v in frozen.items()
           if computed.get(m) is None or abs(float(computed[m]) - float(v)) > FLOOR_TOL}
    if bad or set(computed) != set(frozen):
        raise SystemExit(f"{label} coherence floors differ from frozen_numbers.json: {bad or sorted(computed)}")
    return {m: float(frozen[m]) for m in frozen}


def sensitivity_settings(name: str | None, pre: dict) -> dict:
    """The report settings of one pre-registered sensitivity (section 16); None = the confirmatory report."""
    coh = pre["coherence"]
    if name is None:
        return {"floor_percentile": None, "frozen_floors_key": "floors", "exclude_sources": [],
                "arm_c_sensitivity": False}
    if name not in RERUN:
        raise SystemExit(f"--sensitivity {name!r}: one of {', '.join(RERUN)} (h4_without_proto_blues is merged from "
                         "the build's flags by report-v2-merge)")
    s = sensitivity_settings(None, pre)
    if name == "strict_coherence":
        s.update(floor_percentile=coh["strict_sensitivity_percentile"], frozen_floors_key="floors_strict_p25")
    elif name == "no_omr":
        s["exclude_sources"] = list(coh.get("floor_sources_excluded") or ["omr"])
    else:
        s["arm_c_sensitivity"] = True
    return s


def proto_blues_ids(build_dir: str) -> set[str]:
    """Records the build flags `proto_blues` (section 2: title rule, set before the build was frozen)."""
    out = set()
    for sp in ("train", "val", "test"):
        p = os.path.join(build_dir, f"{sp}.jsonl")
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r.get("proto_blues") is True:
                    out.add(str(r["id"]))
    return out


S1_S5 = ("S1_three_of_H1_H5_supported", "S2_cooccurrence_same_pieces", "S3_coherence_not_below_baselines",
         "S4_no_copies_and_originality_in_baseline_range", "S5_beyond_ragtime")


def v2_verdict(success: dict, hypotheses: dict, s6_status: str | None) -> str | None:
    """Section 10.1 = P1 section 10.1 wording, with S6 = S6-auto: all six -> "the model produced post-1909-like music in
    the sense pre-registered here"; any supported hypothesis without all six -> "proto-features (<hypotheses>)"; none
    -> "no elevation over its corpus and baselines". None until S6-auto has a status."""
    if s6_status is None:
        return None
    if all(success.get(k) is True for k in S1_S5) and s6_status == "met":
        return "the model produced post-1909-like music in the sense pre-registered here"
    sup = sorted(k for k, v in hypotheses.items() if isinstance(v, dict) and v.get("supported"))
    return f"proto-features ({', '.join(sup)})" if sup else "no elevation over its corpus and baselines"


def calibration_success(rep: dict) -> None:
    """Section 10.2 (= P1 10.2): calibration B succeeds for an arm when every remaining target is supported (against
    the calib1890 corpus and the best baseline of the arm's pool) and S3 and S4 are met. Adds arms[arm].success."""
    cb = rep.get("calibration_B")
    if not cb:
        return
    for arm, a in (cb.get("arms") or {}).items():
        s = (rep.get("success") or {}).get(arm, {})
        a["success"] = bool(a.get("all_targets_supported") is True and s.get("S3_coherence_not_below_baselines") is True
                            and s.get("S4_no_copies_and_originality_in_baseline_range") is True)
    cb["success_rule"] = ("section 10.2: every remaining target supported against the calib1890 corpus and the best "
                          "baseline of the arm's pool (Holm across targets), with S3 and S4 met; arm A decides")


def omr_ids(build_dir: str) -> set[str]:
    """Every OMR record of the build (section 2: `omr` true, source `omr:<engine>`), references included: the no-OMR
    sensitivity drops them from S6-auto's held-out comparator and validation sets too."""
    out = set()
    for sp in ("train", "val", "test", "eval_only/reference_post1911"):
        p = os.path.join(build_dir, f"{sp}.jsonl")
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                if r.get("omr") is True or str(r.get("source", "")).startswith("omr"):
                    out.add(str(r["id"]))
    return out


def drop_score_ids(judges: dict, ids: set) -> dict:
    """S6-auto scores without the given piece ids, in every group (a new dict)."""
    return {j: {g: {i: v for i, v in grp.items() if i not in ids} for g, grp in groups.items()}
            for j, groups in judges.items()}


def ladder_block(path: str, sha256: str) -> dict:
    """Section 3.3 (every rung reported) and the chosen recipe: the model lane's committed, path-free extract
    (model/results/v2_ladder.json), copied unchanged at its pinned sha256 (director 2026-12-01)."""
    b = open(path, "rb").read()
    if _sha(b) != sha256:
        raise SystemExit(f"{path}: sha256 {_sha(b)} differs from the pinned {sha256}")
    text = b.decode("utf-8")
    if any(m in text for m in ("/home/", "/Users/", "/tmp/", "worktrees/")):
        raise SystemExit(f"{path}: holds a machine path; the ladder extract must be path-free")
    return dict(json.loads(text), sha256=sha256, path="model/results/v2_ladder.json")


def split_policies(path: str, sha256: str) -> dict:
    """Amendment 5 (e): the counts-only split-policy rows, copied from the data lane's file at its pinned sha."""
    b = open(path, "rb").read()
    if _sha(b) != sha256:
        raise SystemExit(f"{path}: sha256 {_sha(b)} differs from the pinned {sha256} (Amendment 5)")
    d = json.loads(b)
    return dict(d, sha256=sha256, path=os.path.basename(path))


def _report_arms(rep: dict) -> dict:
    """The confirmatory arms of a report; for a descriptive report with none (the score-only control), every arm."""
    arms = rep.get("primary") or {}
    conf = {a: r for a, r in arms.items() if r.get("confirmatory")}
    return conf or dict(arms)


def merge_sensitivities(primary: dict, variants: dict, proto_blues: dict | None = None,
                        split_policies: dict | None = None, report_facts_path: str | None = None,
                        s6_published_dir: str | None = None) -> dict:
    """The primary report with `sensitivities` filled (REPORT_SCHEMA.md): each rerun's confirmatory hypotheses (every
    arm's, for a descriptive report with no confirmatory arm such as the score-only control) (and
    its S6-auto section when it has one), H4 without proto_blues, and the split-policy rows. Returns a new dict.
    With report_facts_path, `report_facts` is re-read from that file (append-only, dated items, so facts dated after
    the reports were computed reach the merged report; its sha256 is recorded) and an item's text with a
    "sensitivity" key becomes that sensitivity entry's text. s6_published_dir names where the scored S6-auto sets are
    published (repository-relative)."""
    out = json.loads(json.dumps(primary, default=str))
    notes = {}
    notes_cells: list[tuple[str, str, str]] = []
    if report_facts_path:
        out["report_facts"] = report_facts(report_facts_path)
        out["report_facts_source"] = {"path": "eval/v2/report_facts.json",
                                      "sha256": _sha(open(report_facts_path, "rb").read())}
        notes = {it["sensitivity"]: it["text"] for it in out["report_facts"] if it.get("sensitivity")}
        for it in out["report_facts"]:  # a fact that overrides a checklist cell also annotates that success entry
            c = it.get("cell") or {}
            if c.get("row") and c.get("arm"):
                notes_cells.append((c["row"], c["arm"], f"{c.get('text')} (report fact {it['id']})"))
            if c.get("row") and c.get("arm") in (out.get("success") or {}):
                out["success"][c["arm"]][f"{c['row']}_note"] = f"{c.get('text')} (report fact {it['id']})"
    if s6_published_dir:
        out["s6_published_dir"] = s6_published_dir
    sens = dict(out.get("sensitivities") or {})
    for name, v in variants.items():
        if name not in RERUN:
            raise SystemExit(f"unknown sensitivity {name!r}")
        if v.get("experiment") != primary.get("experiment"):
            raise SystemExit(f"{name}: experiment {v.get('experiment')!r}, primary {primary.get('experiment')!r}")
        pc = ((primary.get("provenance") or {}).get("protocol") or {}).get("commit")
        vc = ((v.get("provenance") or {}).get("protocol") or {}).get("commit")
        if pc != vc:
            raise SystemExit(f"{name}: protocol commit {vc!r}, primary {pc!r}")
        conf = _report_arms(v)
        entry = {"exploratory": True, "hypotheses": {a: r.get("hypotheses", {}) for a, r in conf.items()},
                 "n": {a: r.get("n") for a, r in conf.items()}, "coherence_floors": v.get("coherence_floors"),
                 "analysis_population": v.get("analysis_population"), "success": v.get("success")}
        if v.get("population_filters"):
            entry["population_filters"] = v["population_filters"]
        if v.get("s6_auto") is not None:
            entry["s6_auto"] = v["s6_auto"]
        if notes.get(name):
            entry["text"] = notes[name]
        if notes_cells and isinstance(entry.get("success"), dict):  # the same dated cell notes in each rerun
            for row, arm, txt in notes_cells:
                if arm in entry["success"]:
                    entry["success"][arm][f"{row}_note"] = txt
        sens[name] = entry
    if proto_blues is not None:
        n = int(proto_blues.get("n_excluded", 0))
        if n:
            raise SystemExit("proto_blues records exist: H4 without them needs its own rerun, not a copy")
        conf = _report_arms(primary)
        sens["h4_without_proto_blues"] = {
            "exploratory": True, "n_excluded": 0,
            "text": "The v2 build flags no record proto_blues (section 2 title rule), so H4 without them is "
                    "identical to the primary H4, copied here.",
            "hypotheses": {a: {"H4": r["hypotheses"]["H4"]} for a, r in conf.items() if "H4" in r.get("hypotheses", {})}}
    if split_policies is not None:
        sens["split_policies"] = split_policies
    out["sensitivities"] = sens
    return out


def build_report_v2(args) -> dict:
    repo = args.repo or os.path.dirname(EVAL_DIR)
    protocol, prov = protocol_v2(repo, args.protocol_commit, args.main_ref)
    pre = effective_prereg(protocol, args.data_build)
    sens = getattr(args, "sensitivity", None)
    st = sensitivity_settings(sens, pre)
    if getattr(args, "arm_c_sensitivity", False) and sens != "arm_C_phase_one_rule":
        raise SystemExit("--arm-c-sensitivity is set by --sensitivity arm_C_phase_one_rule")
    args.arm_c_sensitivity = st["arm_c_sensitivity"]
    args.floor_percentile, args.exclude_sources = st["floor_percentile"], st["exclude_sources"]
    if args.data_build == "v2":  # section 8: the floors are the frozen numbers (non-OMR val), checked, never refit
        from mtcoh.frozen import numbers

        frozen = numbers()["experiments"][args.experiment][st["frozen_floors_key"]]
        if st["exclude_sources"]:  # no-OMR: OMR records never entered the floors, so they are unchanged
            frozen = numbers()["experiments"][args.experiment]["floors"]
        args.check_floors = lambda fl: check_floors(fl, frozen, sens or "primary")
    os.makedirs(args.out, exist_ok=True)
    eff = os.path.join(args.out, "prereg_effective.json")
    with open(eff, "w", encoding="utf-8") as fh:
        json.dump(pre, fh, indent=1)
    arm_c = arm_c_gate(args.runs, args.baseline or [], sensitivity=getattr(args, "arm_c_sensitivity", False))
    args.copy_free_ids, cf_prov = copy_free_gate(pre, getattr(args, "copy_free_list", None), args.experiment,
                                                 args.data_build)
    args.prereg, args.protocol_v2 = eff, prov
    rep = build_report(args)
    md = _git(repo, "show", f"{prov['commit']}:docs/v2/PREREGISTRATION.md").stdout.decode()
    rep.update(phase="v2", sensitivity=sens, arm_C_rule_checked=arm_c, report_facts=report_facts(getattr(args, "report_facts", None)),
               changes=changes_table(md), replication=replication(rep, args.experiment),
               phase_one=phase_one(getattr(args, "phase_one_report", None)))
    if cf_prov:
        rep["heldout_copy_free"] = cf_prov
    if getattr(args, "ladder", None):
        rep["ladder"] = ladder_block(args.ladder, args.ladder_sha256)
    calibration_success(rep)
    if getattr(args, "arm_e_spec", None):
        rep["arm_E"] = arm_e_report(args, pre, rep)
    if getattr(args, "s6_scores", None):  # section 14: scores collected by `eval s6-collect` from the judges' runs
        apply_s6(rep, args.s6_scores, args.experiment, st["exclude_sources"], args.build_dir, pre["n_boot"],
                 list(args.runs))
    return rep


def s6_refresh_checks(old: dict, new: dict, gate_record: dict) -> list[str]:
    """The checks report-v2-s6-refresh must pass (director 2026-12-02): judge 1's rebuilt gate equals the published gate
    record exactly (auc, ci_lo, ci_hi, n_pos, n_neg, passed per set; overall passed), and report.json outside the S6
    block (s6_auto; success[arm] S6_auto and verdict) is identical (canonical JSON). Returns the failures."""
    def strip(r):
        r = json.loads(json.dumps(r, default=str))
        r.pop("s6_auto", None)
        for v in (r.get("success") or {}).values():
            v.pop("S6_auto", None)
            v.pop("verdict", None)
        return json.dumps(r, sort_keys=True)

    out = []
    if strip(old) != strip(new):
        out.append("report.json differs outside the S6 block")
    pub = gate_record["judge1"]["gate"]
    j1 = [j for j in (new.get("s6_auto") or {}).get("judges", []) if j.get("id") == "judge1"]
    g = j1[0]["validation_gate"] if j1 else {}
    for st in pub["sets"]:
        for k in ("auc", "ci_lo", "ci_hi", "n_pos", "n_neg", "passed"):
            if (g.get(st) or {}).get(k) != pub[st][k]:
                out.append(f"gate {st} {k}: {(g.get(st) or {}).get(k)} != published {pub[st][k]}")
    if g.get("passed") != pub["passed"]:
        out.append("gate overall passed differs from the published record")
    return out


def apply_s6(rep: dict, scores_path: str, experiment: str, exclude_sources, build_dir: str | None, n_boot: int,
             runs: list[str]) -> dict:
    """The report's S6-auto block (section 14) from a scores file written by `eval s6-collect`: rep["s6_auto"], and
    each confirmatory arm's success S6_auto and verdict (and arm E's S6 criterion). Used by report-v2 and by
    report-v2-s6-refresh (the same code, re-applied to a report.json with a corrected scores file)."""
    from mtjudge.s6 import s6_section

    raw = open(scores_path, "rb").read()
    sc = json.loads(raw)
    if exclude_sources:  # section 2: the no-OMR sensitivity covers S6-auto's anchors and validation sets
        gone = omr_ids(build_dir)
        sc["judges"] = drop_score_ids(sc["judges"], gone)
        rep.setdefault("population_filters", {})["s6_omr_ids_dropped"] = len(gone)
    pools = {a: r.get("baseline_pool", []) for a, r in rep.get("primary", {}).items() if r.get("confirmatory")}
    rep["s6_auto"] = s6_section(sc["judges"], set(sc.get("recognised", [])), experiment, pools, sc.get("meta"), n_boot)
    rep["s6_auto"]["scores_sha256"] = _sha(raw)
    from mtjudge.scored import extraction_errors  # Amendment 7: the detector-free population's known difference

    dirs = list(runs) + [d for b in rep.get("baseline_dirs", {}).values() for d in b.get("dirs", [])]
    rep["s6_auto"]["extraction_error_pieces"] = extraction_errors(sc["judges"].get("judge1", {}), dirs)
    for arm, st in rep["s6_auto"]["status"].items():
        if arm in rep.get("success", {}):
            rep["success"][arm]["S6_auto"] = st
            rep["success"][arm]["verdict"] = v2_verdict(rep["success"][arm],
                                                        rep["primary"][arm].get("hypotheses", {}), st)
    if "arm_E" in rep and "E" in rep["s6_auto"]["status"]:
        st = rep["s6_auto"]["status"]["E"]
        rep["arm_E"]["criteria"]["S6"] = None if st == "not evaluable" else st == "met"
    return rep
