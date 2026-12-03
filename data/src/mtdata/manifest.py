"""Manifest + data report for a build: checksums, counts, token estimates, tables by decade/source/license.

    uv run python -m mtdata.manifest --version v1

Writes data/build/<version>/manifest.json and data/build/<version>/DATA_REPORT.md (both committed).
Token estimates: scores = ABC characters / 2.5 (a char-level/BPE middle ground, to be replaced by the model lane's
tokenizer count); text = characters / 4.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from collections import Counter, defaultdict

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


_V14_LIMITS = {
    "accepted": "Accepted by the director for this training round (2026-11-21); every item over-drops or over-removes "
                "period text, none adds post-cutoff text. Fixes are queued for v2.",
    "items": [
        "Worded years split over a line break ('eighteen\\n hundred and ...') are read as 19xx (filter_patch."
        "_worded_value defaults to 1900): 344 of 362 worded first-hits in main1909 are false (audit), mostly LoC "
        "general text; no music_prose record was dropped by a worded hit.",
        "OCR fragments 'MMI'/'MMV' are read as Roman years 2001-2005: 223 of 228 Roman first-hits are false (audit), "
        "including 9 IA music books dropped from main1909 (e.g. ia:villageharmonyor00bost, ia:principlesofexpr00chri). "
        "v2: Roman years >= 2000 only in imprint/copyright context.",
        "Library-slip over-strip: 3,761 records had a 'slip' block removed, 49 of them real slips (replay of the "
        "048f7ca rule); 1.75M chars, under 0.01% of music_prose in either experiment (work/audit/v1.4/"
        "slip_loss_report.json). 19 main1909 and 12 calib1890 text_train records are left with empty text (the "
        "model lane's loader skips them). v2: 048f7ca slip rule and empty records dropped.",
        "Near-empty records (under 100 chars after cleaning): hmd:train-00015:13:4083, hmd:train-00018:12:4028 "
        "(main1909); hmd:train-00025:0:3551, hmd:train-00028:19:2137 (both experiments).",
        "A garbled LoC library fragment 'Boof<keeper proces' remains in loc:02014927 (calib1890).",
    ],
}
KNOWN_LIMITATIONS = {"v1.4": _V14_LIMITS, "v1.4.1": _V14_LIMITS, "v1.4.2": _V14_LIMITS}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_scores(path: str) -> dict:
    agg = defaultdict(Counter)
    with open(path) as fh:
        for ln in fh:
            r = json.loads(ln)
            n, c = r["notes"] or 0, len(r["abc"])
            for e in r["experiments"] or ["(none)"]:
                key = e
                agg[f"exp:{key}"]["works"] += 1
                agg[f"exp:{key}"]["notes"] += n
                agg[f"exp:{key}"]["abc_chars"] += c
                dec = f"{(r['year'] // 10) * 10}s" if r["year"] and r["year"] >= 1800 else (
                    f"{(r['year'] // 100) * 100}s" if r["year"] else "?")
                agg[f"{key}|decade|{dec}"]["works"] += 1
                agg[f"{key}|decade|{dec}"]["notes"] += n
                agg[f"{key}|source|{r['source']}"]["works"] += 1
                agg[f"{key}|source|{r['source']}"]["notes"] += n
                agg[f"{key}|license|{r['license_class']}"]["works"] += 1
                agg[f"{key}|license|{r['license_class']}"]["notes"] += n
                ys = r['year_source'].split(':')[0].split(' (')[0]
                agg[f"{key}|year_source|{ys}"]["works"] += 1
                agg[f"{key}|year_source|{ys}"]["notes"] += n
                for t in r["tags"]:
                    agg[f"{key}|tag|{t}"]["works"] += 1
                    agg[f"{key}|tag|{t}"]["notes"] += n
            agg["all"]["works"] += 1
            agg["all"]["notes"] += n
            agg["all"]["abc_chars"] += c
    return {k: dict(v) for k, v in agg.items()}


def table(stats: dict, exp: str, dim: str, sort_key=None) -> str:
    rows = [(k.split("|", 2)[2], v) for k, v in stats.items() if k.startswith(f"{exp}|{dim}|")]
    rows.sort(key=sort_key or (lambda x: -x[1].get("notes", x[1].get("works", 0))))
    out = [f"| {dim} | works | notes |", "|---|---:|---:|"]
    for name, v in rows:
        out.append(f"| {name} | {v.get('works', 0):,} | {v.get('notes', 0):,} |")
    return "\n".join(out)


def filter_patch_section(rep: dict) -> list[str]:
    """DATA_REPORT section for mtdata.filter_patch (v1.4: PG-19 removed, per-experiment year and edition checks)."""
    L = ["", f"## Filter patch {rep['new']} (from {rep['base']})", "",
         "Director ruling 2026-11-21: every PG-19 record removed (dated by the original work, text from later "
         "editions); on the rest, the current modern-token gate re-run, a per-experiment in-text year check (date "
         "contexts, imprint lines, Roman numerals) and an edition-marker check, then the 5% per-title cap re-applied. "
         "Decisions: `audit_logs/doc_actions.jsonl` (lines with `\"patch\"`), `audit_logs/date_checks.jsonl`, "
         "`audit_logs/modern_gate.jsonl` (re-run lines carry `\"patch\"`).", "",
         "| split | document drop reason | docs |", "|---|---|---:|"]
    L += [f"| {k.split('|', 1)[0]} | {k.split('|', 1)[1]} | {v:,} |"
          for k, v in sorted(rep["doc_drops"].items(), key=lambda x: -x[1])]
    L += ["", "| split / source | removed from calib1890 only (year or edition check) |", "|---|---:|"]
    L += [f"| {k} | {v:,} |" for k, v in sorted(rep["calib_removals"].items())]
    L += ["", "| experiment / check / source | records flagged |", "|---|---:|"]
    L += [f"| {k} | {v:,} |" for k, v in sorted(rep["date_checks"].items())]
    L += ["", "HMD rows marked `counted_only`: newspaper pages are exempt from the edition-marker rule (the page is the "
          "dated issue itself; book advertisements say \"new edition\"). They are counted, not dropped."]
    L += ["", "| PG-19 removed (split:kind:experiment) | docs |", "|---|---:|"]
    L += [f"| {k.rsplit(':', 1)[0]} | {v:,} |" for k, v in sorted(rep["pg19_removed"].items())]
    L += ["", "### Remaining training text per experiment (est. tokens = chars / 4)", "",
          "| kind:experiment | est. tokens | flag |", "|---|---:|---|"]
    for k, v in sorted(rep["remaining_tokens_chars_div_4"].items()):
        flag = "BELOW 30M" if k.startswith("music_prose") and v < 30_000_000 else ""
        L.append(f"| {k} | {v:,} | {flag} |")
    L += ["", "Score files unchanged from the base build (sha256 equal): " +
          ", ".join(f"{k} {'yes' if v else 'NO'}" for k, v in rep["scores_identical_to_base"].items()) + "."]
    L += ["", f"### Per-title cap: {int(rep['cap'] * 100)}% of each experiment's general-English stream (re-applied)",
          "", "A capped title keeps its documents in ascending sha1('cap\\0' + id) order up to the cap (the same "
          "order as earlier builds); val uses the train cut-off hash.", "",
          "| experiment | title | share before | keep fraction | cut-off hash |", "|---|---|---:|---:|---:|"]
    for e, c in rep["cap_detail"].items():
        before = {x["title"]: x["share"] for x in c["top_titles_before"]}
        for t, f in c["keep_fraction"].items():
            L.append(f"| {e} | {t} | {before.get(t, 0):.2%} | {f:.3f} | {c['hash_cutoff'][t]:.6f} |")
    L += ["", "### Final per-title shares, measured on the written train files (general text)", "",
          "| experiment | general chars | largest title share | top titles |", "|---|---:|---:|---|"]
    for e, v in sorted(rep["final_shares"].items()):
        tops = "; ".join(f"{x['title']} {x['share']:.2%}" for x in v["top"][:5])
        L.append(f"| {e} | {v['general_chars']:,} | {v['max_share']:.2%} | {tops} |")
    agg = {}
    for k, v in rep["modern_gate_rerun"].items():
        act, _src, tok = k.split("|", 2)
        agg[(act, tok)] = agg.get((act, tok), 0) + v
    L += ["", "### Modern-token gate re-run (rules added after v1.3)", "", "| action | token or rule | lines |",
          "|---|---|---:|"]
    L += [f"| {a} | {t} | {v:,} |" for (a, t), v in sorted(agg.items(), key=lambda x: -x[1])[:30]]
    return L


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1")
    args = ap.parse_args(argv)
    bdir = os.path.join(DATA, "build", args.version)
    files = sorted(f for f in os.listdir(bdir) if f.endswith((".jsonl", ".parquet", ".json")) and f != "manifest.json")
    for sub in ("calib1890", "eval_only", "audit_logs"):
        if os.path.isdir(os.path.join(bdir, sub)):
            files += sorted(f"{sub}/{f}" for f in os.listdir(os.path.join(bdir, sub)) if f.endswith(".jsonl"))
    man = {"version": args.version, "files": {}}
    try:
        man["git_head"] = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                                         cwd=DATA).stdout.strip()
    except Exception:  # noqa: BLE001
        man["git_head"] = None
    for f in files:
        p = os.path.join(bdir, f)
        man["files"][f] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
    score_stats = {}
    for split in ("train", "val", "test", "reference_post1911"):
        p = os.path.join(bdir, "eval_only" if split.startswith("reference") else "", f"{split}.jsonl")
        if os.path.exists(p):
            score_stats[split] = scan_scores(p)
    man["scores"] = {s: {k: v for k, v in st.items() if "|" not in k} for s, st in score_stats.items()}
    for s, st in man["scores"].items():
        for k, v in st.items():
            v["est_tokens"] = int(v.get("abc_chars", 0) / 2.5)
    tpath = os.path.join(bdir, "text_stats.json")
    if os.path.exists(tpath):
        with open(tpath) as fh:
            ts = json.load(fh)
        man["text"] = {"records": ts["records"], "est_tokens_chars_div_4": ts["est_tokens_chars_div_4"],
                       "chars": {k: v for k, v in ts["chars"].items() if k.count(":") >= 1}}
        patch = ts.get("v1_2_patch")
        if patch:  # incremental release: counts come from the patched files, not the base build
            ch = patch["text_chars"]
            man["text"] = {"records": {**{k: v for k, v in ts["records"].items() if ":" in k and not
                                          k.startswith(("train:", "val:"))}, **patch["text_records"]},
                           "est_tokens_chars_div_4": {k.rsplit(":", 1)[0]: v // 4 for k, v in ch.items()
                                                      if k.endswith(":main1909")},
                           "chars": ch, "base": patch["base"]}
    sp = os.path.join(bdir, "scores_stats.json")
    if os.path.exists(sp):
        with open(sp) as fh:
            man["scores_build"] = json.load(fh)
    with open(os.path.join(bdir, "manifest.json"), "w") as fh:
        json.dump(man, fh, indent=1)

    # ------------------------------------------------------------------ report
    tr = score_stats.get("train", {})
    lines = [f"# Data report: build {args.version}", "",
             "Generated by `uv run python -m mtdata.manifest --version " + args.version + "` from the files in this",
             "directory. Checksums are in `manifest.json`. Scores are counted in sounding notes (chord tones count",
             "once each); score tokens are estimated as ABC characters / 2.5 and text tokens as characters / 4.", ""]
    lines.append("## Scores by split and experiment\n")
    lines.append("| split | experiment | works | notes | est. tokens |\n|---|---|---:|---:|---:|")
    for s, st in man["scores"].items():
        for k, v in sorted(st.items()):
            if k.startswith("exp:"):
                lines.append(f"| {s} | {k[4:]} | {v['works']:,} | {v['notes']:,} | {v['est_tokens']:,} |")
    for exp in ("main1909", "calib1890"):
        lines += ["", f"## Training scores ({exp}, train split) by decade\n",
                  table(tr, exp, "decade", sort_key=lambda x: x[0]),
                  "", f"### by source\n", table(tr, exp, "source"),
                  "", f"### by licence class\n", table(tr, exp, "license"),
                  "", f"### by date evidence (works)\n", table(tr, exp, "year_source"),
                  "", f"### tags\n", table(tr, exp, "tag")]
    from .tags import VOCAB
    for exp in ("main1909", "calib1890"):
        lines += ["", f"## Controlled-vocabulary tags by split ({exp})\n",
                  "Works per tag; the eval lane needs at least 20 held-out (test) works per category to draw prompts.\n",
                  "| tag | train | val | test | flag |", "|---|---:|---:|---:|---|"]
        for t in VOCAB:
            c = [score_stats.get(sp, {}).get(f"{exp}|tag|{t}", {}).get("works", 0) for sp in ("train", "val", "test")]
            lines.append(f"| {t} | {c[0]:,} | {c[1]:,} | {c[2]:,} | {'BELOW 20 in test' if c[2] < 20 else ''} |")
    if "reference_post1911" in score_stats:
        lines += ["", "## Evaluation-only references (1912-1935)\n",
                  table(score_stats["reference_post1911"], "(none)", "source"), "",
                  table(score_stats["reference_post1911"], "(none)", "decade", sort_key=lambda x: x[0])]
    if "text" in man:
        t = man["text"]
        lines += ["", "## Text\n", "| key | records |", "|---|---:|"]
        lines += [f"| {k} | {v:,} |" for k, v in sorted(t["records"].items())]
        lines += ["", "| split:kind | est. tokens |", "|---|---:|"]
        lines += [f"| {k} | {v:,} |" for k, v in sorted(t["est_tokens_chars_div_4"].items())]
        lines += ["", "| characters by key | chars |", "|---|---:|"]
        lines += [f"| {k} | {v:,} |" for k, v in sorted(t["chars"].items())]
    pr = os.path.join(bdir, "patch_report.json")
    rep = None
    if os.path.exists(pr):
        with open(pr) as fh:
            rep = json.load(fh)
    if rep and rep.get("kind") == "filter_patch":
        lines += filter_patch_section(rep)
    elif rep:
        lines += ["", f"## Incremental release {rep['new']} (from {rep['base']})", "",
                  "Derived from the audited base build without re-running the pipeline (director, 2026-11-21): "
                  "assembly scrub with every removed span logged in `audit_logs/removed_spans.jsonl`; whole-document "
                  "drops and cap decisions in `audit_logs/doc_actions.jsonl`; score splits unchanged except the "
                  "dropped records below.", "",
                  f"Scrubbed documents: {rep['scrub']['docs_scrubbed']:,} ({rep['scrub']['by_source']}).", "",
                  "| document drop reason | docs |", "|---|---:|"]
        lines += [f"| {k} | {v:,} |" for k, v in sorted(rep["doc_drops"].items(), key=lambda x: -x[1])]
        for dp in rep.get("drop_patches", []):
            lines += ["", f"### Record-drop patch {dp['new']} (from {dp['base']}"
                      + (f", {dp['scope']})" if dp.get("scope") else ")"), "",
                      "Only these records differ from the base build (no other data change); final shares, gate and "
                      "cap tables below are the base build's.", "", "| id | file | kind | chars | reason |",
                      "|---|---|---|---:|---|"]
            lines += [f"| {k} | {v['file']} | {v['kind']} | {v['chars']:,} | {v['reason']} |"
                      for k, v in dp["dropped"].items()]
        fs = rep.get("final_shares")
        if fs:
            lines += ["", "### Final per-title shares, measured on the written train files (general text)", "",
                      "| experiment | general chars | largest title share | top titles |", "|---|---:|---:|---|"]
            for e, v in sorted(fs.items()):
                tops = "; ".join(f"{x['title']} {x['share']:.2%}" for x in v["top"][:5])
                lines.append(f"| {e} | {v['general_chars']:,} | {v['max_share']:.2%} | {tops} |")
        dw = rep.get("dw_placeholders")
        if dw:
            lines += ["", f"PG-19 `<DW..>` placeholders: {dw['records_with_codes']:,} records had codes; "
                      f"{dw['sentences_removed']:,} sentences removed; {dw['records_dropped_over_20pct']:,} records "
                      "dropped (more than 20% of sentences)."]
        mg = rep.get("modern_gate")
        if mg:
            agg = {}
            for k, v in mg["counts"].items():
                act, src, tok = k.split("|", 2)
                agg[(act, tok)] = agg.get((act, tok), 0) + v
            lines += ["", f"### Modern-token gate (all sources; a document is dropped if more than {mg['max_lines']} "
                      f"lines have a token or one lies within {mg['edge_chars']} chars of an edge)", "",
                      "Every decision is in `audit_logs/modern_gate.jsonl`.", "",
                      "| action | token or whitelist rule | lines |", "|---|---|---:|"]
            lines += [f"| {a} | {t} | {v:,} |" for (a, t), v in sorted(agg.items(), key=lambda x: -x[1])[:40]]
        if rep.get("rules") in ("v1.4", "v2"):
            lines += ["", "### v1.4 rules: PG-19 removed, per-experiment year and edition checks", "",
                      "The year check reads each record as scanned (scanner wrappers removed, before scrub and gate): "
                      "a date-context year after the experiment's cutoff (Arabic to 1999, Roman, worded) removes the "
                      "record from that experiment; a main1909 failure drops it. Edition markers in the first 3,000 "
                      "chars need an edition year within the cutoff (HMD newspaper pages counted only). Decisions: "
                      "`audit_logs/date_checks.jsonl`.", "", "| experiment / check / source | records |", "|---|---:|"]
            lines += [f"| {k} | {v:,} |" for k, v in sorted(rep["date_checks"].items())]
            lines += ["", "| removed from calib1890 only (source / reason) | records |", "|---|---:|"]
            lines += [f"| {k} | {v:,} |" for k, v in sorted(rep["calib1890_removed"].items())]
            lines += ["", "#### Remaining training text per experiment (est. tokens = chars / 4)", "",
                      "| kind:experiment | est. tokens | flag |", "|---|---:|---|"]
            for k, v in sorted(rep["remaining_tokens_chars_div_4"].items()):
                flag = "BELOW 30M" if k.startswith("music_prose") and v < 30_000_000 else ""
                lines.append(f"| {k} | {v:,} | {flag} |")
            si = rep.get("scores_identical_to")
            if si:
                lines += ["", f"Score files byte-identical to {si['build']}: " +
                          ", ".join(f"{k} {'yes' if v else 'NO'}" for k, v in si["files"].items()) + "."]
        lines += ["", "| score record dropped | reason |", "|---|---|"]
        lines += [f"| {k} | {v} |" for k, v in rep["score_drops"].items()]
        lines += ["", f"### Per-title cap: {int(rep['cap'] * 100)}% of each experiment's general-English stream", "",
                  f"Unit: {rep['cap_unit']}. A capped title keeps the documents whose sha1('cap\\0' + id) falls below "
                  "its keep fraction (deterministic; val uses the same fractions). Shares before the cap are also "
                  "given by document count.", ""]
        for exp, t in rep["titles"].items():
            lines += [f"**{exp}**: general chars {t['general_chars_before']:,} before, about "
                      f"{t['general_chars_after_est']:,} after; capped titles {t['capped']}", "",
                      "| title | chars share before | docs share before | chars share after (est.) | keep fraction |",
                      "|---|---:|---:|---:|---:|"]
            lines += [f"| {x['title']} | {x['chars_share_before']:.2%} | {x['docs_share_before']:.2%} | "
                      f"{x['chars_share_after_est']:.2%} | {x['keep_fraction']:.3f} |" for x in t["top_titles"]]
            lines.append("")
    lim = KNOWN_LIMITATIONS.get(args.version)
    if lim:
        lines += ["", "## Known limitations", "", lim["accepted"], ""] + [f"- {x}" for x in lim["items"]]
    with open(os.path.join(bdir, "DATA_REPORT.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print(json.dumps(man["scores"], indent=1))


if __name__ == "__main__":
    main()
