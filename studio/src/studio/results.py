"""Collect an eval lane results directory for the results page.

Input (eval lane, `eval report` / `eval render`): ``<dir>/report.json``, ``<dir>/report.md`` and ``<dir>/tables/*.csv``
(hypotheses, trend_decades, trend_fit, trend_arms, cooccurrence, coherence, originality, copy, checklist, examples).
Wording is taken from the eval lane's own files: the status lines and checklist criteria from report.md, hypothesis
names from prereg.json. Display only: the page draws these numbers; it computes no statistic and selects nothing.
"""

from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

from .pools import guard_path


def _num(v):
    if v is None:
        return None
    s = str(v).strip()
    if s == "":
        return None
    if s in ("True", "False"):
        return s == "True"
    try:
        f = float(s)
    except ValueError:
        return s
    if math.isnan(f):
        return None
    if math.isinf(f):
        return "inf" if f > 0 else "-inf"
    return f


def read_csv(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, newline="", encoding="utf-8") as f:
        return [{k: _num(v) for k, v in row.items()} for row in csv.DictReader(f)]


def _status_from_md(md: str) -> list[str]:
    """The leading blockquote of report.md (e.g. NOT a pre-registered analysis, with reasons), verbatim."""
    out = []
    for line in md.splitlines():
        if line.startswith(">"):
            out.append(line.lstrip("> ").rstrip())
        elif out and not line.strip():
            break
    return [x for x in out if x]


def _criteria_from_md(md: str) -> dict[str, str]:
    """Checklist row texts from report.md's section 2 table: '| S1 | at least 3 of H1-H5 supported | no |'."""
    crit = {}
    for m in re.finditer(r"^\|\s*(S\d|H6)\s*\|\s*([^|]+?)\s*\|", md, re.M):
        crit.setdefault(m.group(1), m.group(2))
    return crit


def _find_prereg(results: Path, given: Path | None) -> dict:
    cands = [given] if given else []
    cands += [results / "prereg.json", results.parent / "prereg.json", results.parent.parent / "prereg.json"]
    for c in cands:
        if c and c.exists():
            return json.loads(c.read_text())
    return {}


def collect(results: Path, prereg: Path | None = None) -> dict:
    t = results / "tables"
    md = (results / "report.md").read_text(encoding="utf-8") if (results / "report.md").exists() else ""
    rep = json.loads((results / "report.json").read_text()) if (results / "report.json").exists() else {}
    pr = _find_prereg(results, prereg)
    names = {h["id"]: h.get("name", h["id"]) for h in pr.get("hypotheses", [])}
    prov = rep.get("provenance", {})
    return {
        "experiment": rep.get("experiment"),
        "created": rep.get("created"),
        "prereg_version": rep.get("prereg_version"),
        "status_lines": _status_from_md(md),
        "notes": rep.get("notes", []),
        "amendments": (prov.get("protocol") or {}).get("amendments", []),
        "provenance": {k: prov.get(k) for k in ("prereg_sha256", "code_sha", "eval_tree_clean",
                                                 "prereg_committed_unchanged", "build_manifest_sha256")},
        "frozen": {k: (prov.get("protocol") or {}).get(k) for k in ("sha256", "frozen_sha256", "frozen_text_unchanged",
                                                                      "committed_unchanged")},
        "population": rep.get("analysis_population", {}),
        "examples_rule": (rep.get("examples") or {}).get("rule"),
        "hypothesis_names": names,
        "trend_window": ((pr.get("trend") or {}).get("window") or {}).get(rep.get("experiment") or "", None),
        "criteria": _criteria_from_md(md),
        "hypotheses": read_csv(t / "hypotheses.csv"),
        "trend_decades": read_csv(t / "trend_decades.csv"),
        "trend_fit": read_csv(t / "trend_fit.csv"),
        "trend_arms": read_csv(t / "trend_arms.csv"),
        "cooccurrence": read_csv(t / "cooccurrence.csv"),
        "coherence": read_csv(t / "coherence.csv"),
        "originality": read_csv(t / "originality.csv"),
        "copy": read_csv(t / "copy.csv"),
        "checklist": read_csv(t / "checklist.csv"),
        "examples": read_csv(t / "examples.csv"),
    }


def example_records(data: dict, results: Path) -> list[dict]:
    """One generations-style record per distinct example sample whose .abc file exists (house sound)."""
    seen, out = set(), []
    for e in data["examples"]:
        sid = e.get("sample_id")
        if not sid or sid in seen:
            continue
        p = Path(str(e.get("path") or ""))
        if not p.is_absolute():
            p = (results / p).resolve()
        e["found"] = p.exists()
        if not p.exists():
            continue
        guard_path(p)  # a sample of a run marked unseen is refused (v2 prereg section 0.6)
        seen.add(sid)
        out.append({"sample_id": str(sid), "path": str(p), "arm": e.get("arm"), "_example": True})
    for e in data["examples"]:  # mark duplicates (same sample in both lists) as found too
        e.setdefault("found", str(e.get("sample_id")) in seen)
    return out
