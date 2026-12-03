"""The results story: one page from the charter to the verdict, with a listening room and an honesty panel.

Inputs (all read-only, every one optional except where noted):
- eval reports: ``<dir>/report.json`` + ``report.md`` per experiment (main1909, calib1890) and the descriptive control;
- docs/INTENT.md (the question, the honesty rules, the cutoff), docs/prereg.json (hypothesis and arm names, prompt
  categories);
- eval/frozen/*.json (how many generated pieces were frozen, and when), eval/training_facts.json (deviations, notes,
  limitations, used while no report exists yet);
- the data build manifest (corpus counts) and the model runs' metrics.jsonl (training curves).

A v2 report (key "phase": "v2") also carries "headline", "phase_one", "changes", "replication", "report_facts",
"arm_E", "s6_auto", "sensitivities" and "ablation" (eval's schema: eval/v2/REPORT_SCHEMA.md; fixture in
tests/v2_fixture.py); with --phase1-report the page sets phase one and v2 side by side, and without it the phase-one
column falls back to the v2 report's own "phase_one" verdicts.

Display only. Every number shown is copied from those files; every sentence about a result is the report's own text
(status lines, summary, rule, verdict strings) or prereg's names. The page computes no statistic and picks no piece:
the pieces to hear are the report's pre-registered examples, in the report's order.
"""

from __future__ import annotations

import contextvars
import json
import re
from pathlib import Path

from . import pools as P
from .i18n import quote, t
from .results import _criteria_from_md, _status_from_md

EXPERIMENTS = ["main1909", "calib1890"]


def exp_labels(lang: str = "en") -> dict[str, str]:
    """Each experiment's heading on the story page, by experiment key."""
    return {"main1909": t("story.exp.main1909", lang), "calib1890": t("story.exp.calib1890", lang),
            "control": t("story.exp.control", lang)}


EXP_LABEL = exp_labels("en")


# ---------- quoted texts (the reports', the charter's and prereg's own words, in the page's language) ----------
# Every text the page quotes from another lane's file goes through _q with a key named for its source and role (never
# for its words): in English the text as read, elsewhere its translation (i18n.quote: a source that changed since the
# catalogue was written fails the build). quoted_texts() runs the same readers over the public build's inputs to list
# every key with its English (i18n/en/q_story.json, written by tools/i18n_bundle.py content).
_SINK: contextvars.ContextVar[dict | None] = contextvars.ContextVar("story_quote_sink", default=None)


def _q(key: str, text, lang: str):
    """A quoted text in lang (non-strings and empty strings pass through). Absolute paths are rewritten first, as the
    page's data is (page.repo_paths, which leaves its own output unchanged), so the catalogue names no host path."""
    if not isinstance(text, str) or not text:
        return text
    from .page import repo_paths  # noqa: PLC0415
    en = repo_paths(text)
    sink = _SINK.get()
    if sink is not None:
        if sink.get(key, en) != en:
            raise ValueError(f"quoted key {key!r} reached with two different English texts")
        sink[key] = en
    return quote(key, en, lang)


def _qs(key: str, texts, lang: str) -> list:
    return [_q(f"{key}.{i}", x, lang) for i, x in enumerate(texts or [])]


def _kid(s) -> str:
    """A key segment from an id (H1 -> h1, B0 -> b0)."""
    return re.sub(r"[^a-z0-9_]+", "_", str(s).lower()).strip("_") or "_"


def prereg_texts(prereg: dict, lang: str = "en") -> dict:
    """prereg.json with the texts the page shows in lang: each hypothesis's name, each arm's name and note (the page's
    `prereg` block; report() reads the English file itself)."""
    if not prereg:
        return prereg
    out = dict(prereg)
    out["hypotheses"] = [dict(h, name=_q(f"q_story.prereg.{_kid(h['id'])}.name", h["name"], lang)) if h.get("name") else h
                         for h in prereg.get("hypotheses") or []]
    arms = {}
    for a, x in (prereg.get("arms") or {}).items():
        x = dict(x)
        for f in ("name", "note"):
            if x.get(f):
                x[f] = _q(f"q_story.prereg.arm.{_kid(a)}.{f}", x[f], lang)
        arms[a] = x
    if "arms" in prereg:
        out["arms"] = arms
    return out


def _facts_texts(tf: dict, lang: str) -> dict:
    """Training facts (eval/training_facts.json, also carried by each report) with each item's title and text, and
    the facts' source line, in lang."""
    if not tf:
        return tf
    tf = dict(tf)
    if tf.get("source"):
        tf["source"] = _q("q_story.facts.source", tf["source"], lang)
    items = []
    for it in tf.get("items") or []:
        it = dict(it)
        for f in ("title", "text"):
            if it.get(f):
                it[f] = _q(f"q_story.facts.{_kid(it.get('id'))}.{f}", it[f], lang)
        items.append(it)
    if "items" in tf:
        tf["items"] = items
    return tf


# ---------- markdown helpers (the report's and the charter's own words) ----------

def md_section(md: str, heading: str, raw: bool = False) -> str:
    """Body of the first ``## <heading>...`` section (up to the next ## heading), HTML comments removed."""
    m = re.search(rf"^##\s+{re.escape(heading)}[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m:
        return ""
    return m.group(1).strip() if raw else re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip()


def prose(md: str, heading: str) -> dict:
    """A section split at eval's approved-prose marker (<!-- prose `key` from <file> sha-256 <h> (approved ...) -->):
    the generated lines before it, the approved prose after it, and where the prose comes from."""
    body = md_section(md, heading, raw=True)
    m = re.search(r"<!--\s*prose\s+`([^`]+)`\s+from\s+(\S+)\s+sha-256\s+(\w+)\s*\(([^)]*)\)\s*-->", body)
    if not m:
        return {"generated": paragraphs(re.sub(r"<!--.*?-->", "", body, flags=re.S)), "prose": [], "source": None}
    before, after = body[:m.start()], re.sub(r"<!--.*?-->", "", body[m.end():], flags=re.S)
    return {"generated": paragraphs(before), "prose": paragraphs(after),
            "source": f"{m.group(2)} (sha-256 {m.group(3)}; {m.group(4)})"}


def paragraphs(text: str) -> list[str]:
    """Paragraphs and list items as plain strings (markdown inline marks kept for the page to draw)."""
    out, cur = [], []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            if cur:
                out.append(" ".join(cur))
                cur = []
            continue
        if re.match(r"^([-*]|\d+\.)\s+", s):
            if cur:
                out.append(" ".join(cur))
            cur = [re.sub(r"^([-*]|\d+\.)\s+", "", s)]
            continue
        if s.startswith("|") or s.startswith("#") or s.startswith("<"):
            continue
        cur.append(s)
    if cur:
        out.append(" ".join(cur))
    return out


def intent(path: Path | None, lang: str = "en") -> dict:
    """The charter's title and sections, as the page shows them (in lang; "rules" is carried but not shown, so it
    stays as written)."""
    if not path or not path.exists():
        return {}
    md = path.read_text(encoding="utf-8")
    title = next((ln[2:].strip() for ln in md.splitlines() if ln.startswith("# ")), "")
    return {"title": _q("q_story.intent.title", re.sub(r"^Intent:\s*", "", title), lang),
            "question": _qs("q_story.intent.question", paragraphs(md_section(md, "The question")), lang),
            "honest": _qs("q_story.intent.honest", paragraphs(md_section(md, "The answer must be honest")), lang),
            "cutoff": _qs("q_story.intent.cutoff", paragraphs(md_section(md, "The cutoff")), lang),
            "rules": paragraphs(md_section(md, "No-cheating rules")), "source": "docs/INTENT.md"}


# ---------- one eval report ----------

def clean(o):
    """JSON the browser can parse: NaN becomes null, infinities become the strings "inf" / "-inf"."""
    if isinstance(o, float):
        if o != o:
            return None
        if o in (float("inf"), float("-inf")):
            return "inf" if o > 0 else "-inf"
        return o
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return o


def _hyp_rule(md: str) -> str:
    """The sentence(s) under '## 3. Hypotheses' that say when a hypothesis counts as supported."""
    body = md_section(md, "3. Hypotheses")
    first = body.split("\n\n")[0] if body else ""
    return " ".join(x.strip() for x in first.splitlines() if x.strip() and not x.startswith(("|", "#")))


# what each comparison group is, in docs/PREREGISTRATION.md section 8's words (and the eval report's group names)
def groups(lang: str = "en") -> dict[str, str]:
    return {
        "heldout_pre1910": t("story.group.heldout_pre1910", lang), "random": t("story.group.random", lang),
        "shuffle_bars": t("story.group.shuffle_bars", lang), "shuffle_pitches": t("story.group.shuffle_pitches", lang),
        "ngram3": t("story.group.ngram3", lang), "ngram4": t("story.group.ngram4", lang),
        "ngram5": t("story.group.ngram5", lang), "ckpt10": t("story.group.ckpt10", lang),
        "ckpt30": t("story.group.ckpt30", lang), "real_continuation": t("story.group.real_continuation", lang),
    }


GROUPS = groups("en")


def section11_extra(md: str) -> list[str]:
    """Section 11's own paragraphs that are not numbered notes: its opening, and the lists it prints (pools excluded
    for too few coherent pieces, pieces over the length cap)."""
    body = md_section(md, "11. Deviations")
    out = []
    for para in re.split(r"\n\s*\n", body):
        t = " ".join(x.strip() for x in para.splitlines() if x.strip())
        if not t or t.startswith("#") or re.match(r"^\d+\.\s", t):
            continue
        out.append(t)
    return out


def _prose_texts(pr: dict, key: str, lang: str) -> dict:
    """A prose() result in lang: generated lines and approved prose by index; the source line kept as it is (only
    the summary's is shown, and report() quotes that one)."""
    return {**pr, "generated": _qs(f"{key}.generated", pr["generated"], lang),
            "prose": _qs(f"{key}.prose", pr["prose"], lang)}


def report(d: Path, prereg: dict, lang: str = "en", key: str | None = None) -> dict:
    """Everything the story shows from one eval report directory. key: the experiment's key on the page (main1909,
    calib1890, control; the report's own "experiment" when not given; the control report's is main1909's, so the
    page's builder passes it): the quoted texts' keys are q_story.report.<phase>.<key>.<role>."""
    rep = json.loads((d / "report.json").read_text(encoding="utf-8"))
    md = (d / "report.md").read_text(encoding="utf-8") if (d / "report.md").exists() else ""
    base = f"q_story.report.{_kid(rep.get('phase') or 'phase1')}.{_kid(key or rep.get('experiment'))}"
    names = {h["id"]: h for h in prereg.get("hypotheses", [])}
    arms = []
    for arm, r in (rep.get("primary") or {}).items():
        hyps = []
        for hid, x in (r.get("hypotheses") or {}).items():
            nm = names.get(hid, {}).get("name")
            hyps.append({"id": hid, "name": _q(f"q_story.prereg.{_kid(hid)}.name", nm, lang) if nm else hid,
                         "metric": x.get("metric"),
                         "vs_corpus": x.get("vs_corpus"), "vs_best_baseline": x.get("vs_best_baseline"),
                         "supported": x.get("supported"), "secondary": x.get("secondary")})
        pa = (prereg.get("arms") or {}).get(arm, {})
        succ = (rep.get("success") or {}).get(arm)
        if isinstance(succ, dict) and succ.get("verdict_without_panel"):
            succ = dict(succ, verdict_without_panel=_q(f"{base}.verdict.{_kid(arm)}", succ["verdict_without_panel"], lang))
        arms.append({"arm": arm, "name": _q(f"q_story.prereg.arm.{_kid(arm)}.name", pa.get("name"), lang),
                     "note": _q(f"q_story.prereg.arm.{_kid(arm)}.note", pa.get("note"), lang), "headline": pa.get("headline"),
                     "confirmatory": r.get("confirmatory"), "n": r.get("n"), "reference": r.get("reference"),
                     "baseline_pool": r.get("baseline_pool"), "hypotheses": hyps,
                     "cooccurrence": r.get("cooccurrence"), "coherence_ok_share": r.get("coherence_ok_share"),
                     "coherence_ok_share_baselines": r.get("coherence_ok_share_baselines"),
                     "coherence_ok_share_heldout": r.get("coherence_ok_share_heldout"),
                     "success": succ})
    runs = rep.get("runs") or {}
    summary = prose(md, "1. Summary")
    summary_prose = {**summary, "generated": _qs(f"{base}.summary", summary["generated"], lang),
                     "prose": _qs(f"{base}.summary_prose", summary["prose"], lang),
                     "source": _q(f"{base}.summary_prose.source", summary["source"], lang)}
    examples = rep.get("examples") or {}
    if isinstance(examples, dict) and examples.get("rule"):
        examples = dict(examples, rule=_q(f"{base}.examples.rule", examples["rule"], lang))
    return clean({
        "dir": str(d), "experiment": rep.get("experiment"), "created": rep.get("created"),
        "prereg_version": rep.get("prereg_version"), "status_lines": _qs(f"{base}.status", _status_from_md(md), lang),
        "summary": summary_prose["generated"], "summary_prose": summary_prose,
        "exploratory": _prose_texts(prose(md, "Exploratory analyses"), f"{base}.exploratory", lang),
        "panel": _prose_texts(prose(md, "Listening panel"), f"{base}.panel", lang),
        "rule": _q(f"{base}.rule", _hyp_rule(md), lang),
        "criteria": {c: _q(f"{base}.criteria.{_kid(c)}", v, lang) for c, v in _criteria_from_md(md).items()},
        "notes": _qs(f"{base}.note", rep.get("notes") or [], lang), "arms": arms, "examples": examples,
        "calibration_B": rep.get("calibration_B"), "B_vs_B0": rep.get("B_vs_B0"), "copy": rep.get("copy"),
        "population": rep.get("analysis_population"), "originality": rep.get("originality"),
        "classifiers": rep.get("classifiers"), "trend": rep.get("trend"), "per_seed": rep.get("per_seed"),
        "piece_length_cap": rep.get("piece_length_cap"), "arm_C_pools": rep.get("arm_C_pools"),
        "training_facts": _facts_texts(rep.get("training_facts"), lang),
        "classifier_text": _qs(f"{base}.classifier", paragraphs(md_section(md, "8. Period classifiers"))[:1], lang),
        "section11": _qs(f"{base}.section11", section11_extra(md), lang),
        "experiment_selection": rep.get("experiment_selection"),
        "runs": {"n": len(runs), "frozen": sum(1 for v in runs.values() if v.get("frozen")),
                 "samples": sum(sum((v.get("counts") or {}).values()) for v in runs.values()),
                 "commits": sorted({str(v.get("committed", "")).split(" ")[0][:7] for v in runs.values()
                                    if v.get("committed")})},
        "provenance": {k: (rep.get("provenance") or {}).get(k) for k in
                       ("prereg_sha256", "code_sha", "eval_tree_clean", "prereg_committed_unchanged",
                        "build_manifest_sha256")},
        "amendments": ((rep.get("provenance") or {}).get("protocol") or {}).get("amendments", []),
        "protocol": (rep.get("provenance") or {}).get("protocol"),
        "data_builds": (rep.get("provenance") or {}).get("data_builds"),
        # v2 (a second, separately pre-registered experiment): read only when the report has them
        "phase": rep.get("phase"), "headline": rep.get("headline"), "changes": rep.get("changes"),
        "replication": rep.get("replication"), "arm_E": rep.get("arm_E"), "ablation": rep.get("ablation"),
        "s6_auto": rep.get("s6_auto"), "phase_one_summary": rep.get("phase_one"),
        "report_facts": rep.get("report_facts"), "sensitivities": rep.get("sensitivities"),
    })


def phase_one(d: Path, prereg: dict, lang: str = "en", key: str | None = None) -> dict:
    """What the v2 page shows of a phase-one report beside v2's: per arm its verdict line and, per hypothesis, the
    comparisons and whether it was supported; calibration B per arm. Copied, never recomputed."""
    r = report(d, prereg, lang, key)
    return clean({"dir": str(d), "experiment": r.get("experiment"), "provenance": r.get("provenance"),
                  "arms": {a["arm"]: {"confirmatory": a.get("confirmatory"),
                                      "verdict": (a.get("success") or {}).get("verdict_without_panel"),
                                      "hyps": {x["id"]: {k: x.get(k) for k in ("vs_corpus", "vs_best_baseline",
                                                                                "supported")}
                                               for x in a["hypotheses"]}}
                           for a in r["arms"]},
                  "calibration_B": {k: v.get("all_targets_supported")
                                    for k, v in ((r.get("calibration_B") or {}).get("arms") or {}).items()}})


# ---------- the generated pieces, as frozen ----------

def freeze_commits(report_dirs: list[Path]) -> list[str]:
    """The commits that froze the pools the reports analysed, as the reports cite them (runs.<run>.committed,
    "<sha> <ISO time>"; eval/frozen/README.md): "<sha7> <date>", sorted. They travel with the reports, so a story built
    from an archive or a one-commit release names them too (design's gate on 011cbe7, ST2: git history printed "—"
    there). Only that field is read."""
    out = set()
    for d in report_dirs:
        try:
            runs = json.loads((Path(d) / "report.json").read_text(encoding="utf-8")).get("runs") or {}
        except (OSError, ValueError):
            continue
        for r in runs.values():
            c = str((r or {}).get("committed") or "").split()
            if len(c) >= 2 and re.fullmatch(r"[0-9a-f]{7,40}", c[0]) and re.match(r"\d{4}-\d\d-\d\d", c[1]):
                out.add(f"{c[0][:7]} {c[1][:10]}")
    return sorted(out)


PHASE_ONE = re.compile(r"(?:gen|pools|base|null)-v1\.")  # phase one's freeze manifests: data build v1.x


def frozen(frozen_dir: Path | None, report_dirs: list[Path] | None = None) -> dict:
    """Counts from eval's freeze manifests: model pools (gen-*, pools-*) and baselines (base-*, null-*); the freeze
    commits from the reports (freeze_commits), else from git history (gen-*, pools-*, sel-*), else none."""
    if not frozen_dir or not frozen_dir.is_dir():
        return {}
    pools, base = [], 0
    for f in sorted(frozen_dir.glob("*.json")):
        # phase one's story counts phase one's manifests only (data build v1.x): eval/frozen also holds v2's frozen
        # generation sets and baselines (gen-v2-*, pools-v2-*, base-v2-*, null-v2-*, from 2026-11-30), which would
        # otherwise be filed under main1909/calib1890 as phase one's arms (director 2026-11-30, the final export)
        if not PHASE_ONE.match(f.name):
            continue
        try:
            m = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        n = int(m.get("n") or sum((m.get("counts") or {}).values()))
        if f.name.startswith(("gen-", "pools-")):
            mm = re.match(r"gen-[^-]+(?:\.\d+)*-(\w+?)-(\w+)-s(\d+)\.json$", f.name)
            if f.name.startswith("pools-"):
                exp, arm, seed = "main1909", "control", re.search(r"-s(\d+)-", f.name).group(1)
            elif mm:
                exp, arm, seed = mm.group(1), mm.group(2), mm.group(3)
            else:
                exp, arm, seed = "?", f.stem, "?"
            pools.append({"run": f.stem, "experiment": exp, "arm": arm, "seed": int(seed) if seed.isdigit() else seed,
                          "n": n})
        elif f.name.startswith(("base-", "null-")):
            base += n
    commits, source = freeze_commits(report_dirs or []), "reports"
    if not commits:
        rc, log = P._git(frozen_dir, "log", "--diff-filter=A", "--format=%h %cs", "--", "gen-v1.*.json", "pools-v1.*.json", "sel-v1.*.json")
        commits = sorted({ln.split()[0][:7] + " " + ln.split()[1] for ln in log.splitlines() if ln.strip()}) if rc == 0 else []
        source = "git" if commits else None
    return {"pools": pools, "total": sum(p["n"] for p in pools), "n_pools": len(pools), "baseline_samples": base,
            "commits": commits, "commits_from": source, "dir": "eval/frozen"}


# ---------- the corpus and the training ----------

def corpus(manifest: Path | None) -> dict:
    if not manifest or not manifest.exists():
        return {}
    m = json.loads(manifest.read_text(encoding="utf-8"))
    sc, sb = m.get("scores") or {}, m.get("scores_build") or {}
    return {"version": m.get("version"), "train": {k.split(":", 1)[1]: v for k, v in (sc.get("train") or {}).items()
                                                   if k.startswith("exp:")},
            "works_scanned": sb.get("works_scanned"), "duplicates_removed": sb.get("duplicates_removed"),
            "records": sb.get("records"), "heldout_overlap": sb.get("heldout_train_overlap"),
            "source": str(manifest)}


def decades(reports: dict) -> dict:
    """Training pieces per decade, as the report's trend section counted them (fit population)."""
    for exp in EXPERIMENTS + [k for k in reports if k not in EXPERIMENTS]:
        r = reports.get(exp)
        tr = (r or {}).get("trend") or {}
        for k, v in tr.items():
            if isinstance(v, dict) and v.get("decades"):
                return {"experiment": (r or {}).get("experiment") or exp, "metric": k, "population": (tr.get("_population") or {}).get("rule"),
                        "years": v.get("years"), "decades": [{"decade": x["decade"], "n": x["n"]} for x in v["decades"]]}
    return {}


# ---------- the pieces to hear: the report's examples, nothing else ----------

def _index_rows(run: Path, cache: dict) -> dict:
    if run not in cache:
        try:
            cache[run] = {str(r["sample_id"]): r for r in P.read_index(run)}
        except (OSError, json.JSONDecodeError, KeyError):
            cache[run] = {}
    return cache[run]


def _prompts_near(run: Path, cache: dict) -> dict:
    """Prompt files of the generation that made this run (runs/gen-<version>-prompts/*.jsonl next to it)."""
    key = run.parent
    if key not in cache:
        files = sorted(key.glob("gen-*-prompts/*.jsonl"))
        cache[key] = P.read_prompts(files) if files else {}
    return cache[key]


# Each sample's label, by the list it is first named in (list (a) before list (b)): what it is and how it was chosen.
def sample_labels(lang: str = "en") -> dict[str, str]:
    return {"unselected": t("story.sample_label.unselected", lang),
            "hindsight": t("story.sample_label.hindsight", lang)}


SAMPLE_LABEL = sample_labels("en")


def example_records(reports: dict, extra: dict[str, dict] | None = None,
                    lang: str = "en") -> tuple[list[dict], dict]:
    """Records for the report's examples, list (a) then list (b) per arm, in the report's order, each piece once.
    ``extra``: id -> corpus record for a training piece or reference an example row names (closest_training_id,
    copy_source, reference_id); used only when the report itself names one. Returns (records, rooms)."""
    recs, seen, rooms = [], set(), {}
    idx_cache, pr_cache = {}, {}
    extra = extra or {}
    sample_label = sample_labels(lang)
    for exp, r in reports.items():
        ex = (r or {}).get("examples") or {}
        for arm, lists in (ex.get("arms") or {}).items():
            room = {"rule": ex.get("rule"), "lists": []}
            for key, label in (("first_by_id", "unselected"), ("top_cooccurrence", "hindsight")):
                tag = sample_label[label]
                items = []
                for row in lists.get(key) or []:
                    sid = str(row.get("sample_id"))
                    pid = f"{exp}~{sid}"
                    # the label of the list it is shown in (design 1badd15 wave 2: a sample in both lists carried
                    # list (a)'s label on its list (b) card)
                    item = {"id": pid, "sample_id": sid, "cooccurrence_count": row.get("cooccurrence_count"), "label": tag}
                    for k in ("closest_training_id", "copy_source", "reference_id"):
                        if row.get(k) and str(row[k]) in extra:
                            item[k] = str(row[k])
                    items.append(item)
                    if pid in seen:
                        continue
                    seen.add(pid)
                    path = Path(str(row.get("path") or ""))
                    run = Path(str(row.get("run") or path.parent.parent))
                    meta = dict(_index_rows(run, idx_cache).get(sid, {}))
                    rec = {**meta, "id": pid, "sample_id": sid, "_base": str(path.parent), "story_exp": exp,
                           "story_arm": arm, "cooccurrence_count": row.get("cooccurrence_count"),
                           "label": tag, "subtitle": tag}  # on every sample (the release's "research output")
                    if meta.get("prompt_bars"):
                        why = P.check_prompt(meta, run, _prompts_near(run, pr_cache)) if path.exists() else t("story.prompt_check.file_not_found", lang)
                        if why:
                            rec["prompt_check"] = why
                    if not path.exists():
                        rec["missing"] = True
                    recs.append(rec)
                room["lists"].append({"key": key, "label": label, "items": items})
            rooms.setdefault(exp, {})[arm] = room
    for pid, rec in extra.items():
        if any(pid in (i.get("closest_training_id"), i.get("copy_source"), i.get("reference_id"))
               for e in rooms.values() for a in e.values() for li in a["lists"] for i in li["items"]):
            recs.append({**rec, "id": pid})
    return recs, rooms


def training_facts(reports: dict, fallback: Path | None, lang: str = "en") -> dict:
    """The first report's training facts (report() has put them in its language), else the fallback file's."""
    for r in reports.values():
        if r and r.get("training_facts"):
            return r["training_facts"]
    if fallback and fallback.exists():
        tf = json.loads(fallback.read_text(encoding="utf-8"))
        tf.setdefault("path", "eval/training_facts.json")
        return _facts_texts(tf, lang)
    return {}


def quoted_texts() -> dict[str, str]:
    """{key: English} of every text the public story quotes, read from the public build's own inputs (site.STORY_REPORTS
    under their page keys, and docs/prereg.json, docs/INTENT.md and eval/training_facts.json from the checkout cli's
    story command reads) by the same readers the page uses, so a key and its English are what the build quotes."""
    from .cli import _repo_root  # noqa: PLC0415
    from .site import STORY_REPORTS  # noqa: PLC0415

    root = _repo_root()
    pp = root / "docs" / "prereg.json" if root else None
    prereg = json.loads(pp.read_text()) if pp and pp.exists() else {}
    sink: dict[str, str] = {}
    tok = _SINK.set(sink)
    try:
        reports = {k: report(d, prereg, "en", k) for k, d in STORY_REPORTS.items() if (d / "report.json").exists()}
        intent(root / "docs" / "INTENT.md" if root else None)
        prereg_texts(prereg)
        training_facts(reports, root / "eval" / "training_facts.json" if root else None)
    finally:
        _SINK.reset(tok)
    return sink
