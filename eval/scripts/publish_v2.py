"""Path-free published copies of the v2 stage-5 results (director and release, 2026-12-01), written only after the
reports are final. Everything lands under eval/results/v2/:

  <exp>/report.json, report.md, README.md   the merged final reports (main1909, calib1890, control). Machine paths
                                            become lane prefixes as in phase one (`model-lane:runs/...`); report.md is
                                            rendered from the redacted report.json, and a masked comparison with the
                                            original rendering shows that only paths changed.
  frozen/<run>.json, README.md              redacted copies of the v2 freeze manifests that hold a machine path, with
                                            each original's and copy's sha256 (release GATES-STAGE5 section 3.4).
  samples/<pool>/samples/*.abc, index.jsonl, SHA256SUMS, and samples/POOLS.json
                                            the published generated pools, sample files byte for byte, index rows with
                                            the checkpoint path redacted (GATES-STAGE5 section 8). Before writing, each
                                            sample is checked privately against its original freeze manifest (sha256 of
                                            the original index row and the ABC text).
  s6/<exp>/batches.jsonl, key.json, judge1_runs.jsonl, README.md, and s6/README.md
                                            the S6-auto scored sets (owner, 2026-12-01: judge outputs on generated
                                            pieces only, path-free): codes of model-generated groups only; held-out
                                            pieces, anchors and corpus-built baselines are dropped, their codes appear
                                            nowhere.

No machine path is written into this file: the repository root comes from git, and each lane worktree's label is
given on the command line (--lane NAME=LABEL). The script refuses to finish if any written text file still holds a
home or temp path or a worktree name. Usage (from the repository root of the eval worktree):

  uv run --project eval python -I eval/scripts/publish_v2.py --lane <wt>=model-lane --lane <wt>=eval-lane \
      --lane <wt>=data-lane --model-runs <model lane runs dir> [--reports] [--frozen] [--samples] [--s6]
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

OUT = os.path.join("eval", "results", "v2")
EXPS = ("main1909", "calib1890", "control")
SAMPLE_POOLS = [f"gen-v2-{e}-{a}-s{s}" for e, arms in (("main1909", ("A", "ckpt10", "ckpt30", "B")),
                                                     ("calib1890", ("A", "B"))) for a in arms for s in range(5)]
# S6 groups whose pieces come from v2's own trained models (release GATES-STAGE5 section 8: everything else is
# corpus-built: n-gram, random, shuffle, real-piece and held-out pools), and the runs each group was drawn from
S6_GROUPS = {"arm:A": "gen-v2-{e}-A-s*", "arm:B": "gen-v2-{e}-B-s*", "arm:C": "sel-v2-{e}-C-s*",
             "base:ckpt10": "gen-v2-{e}-ckpt10-s*", "base:ckpt30": "gen-v2-{e}-ckpt30-s*",
             "base:ckpt10_sel": "sel-v2-{e}-ckpt10C-s*", "base:ckpt30_sel": "sel-v2-{e}-ckpt30C-s*"}
JUDGE1_FIELDS = ("year", "lo", "hi", "style", "recognised", "recognised_text")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class Redactor:
    def __init__(self, lanes: dict[str, str]):
        common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], check=True,
                                capture_output=True, text=True).stdout.strip()
        self.main = os.path.dirname(common.rstrip("/"))
        home = os.path.expanduser("~")
        wt = os.path.join(self.main, ".claude", "worktrees")
        rel_main = "~" + self.main[len(home):] if self.main.startswith(home + "/") else None
        pairs = []
        for name, label in lanes.items():
            for root in (os.path.join(wt, name), rel_main and f"{rel_main}/.claude/worktrees/{name}"):
                if root:
                    pairs.append((root + "/", label + ":"))
        for root in (self.main, rel_main):
            if root:
                pairs.append((root + "/", ""))
        self.pairs = sorted(pairs, key=lambda p: -len(p[0]))  # longest root first
        self.names = list(lanes)

    def text(self, s: str) -> tuple[str, int]:
        n = 0
        for root, repl in self.pairs:
            k = s.count(root)
            if k:
                s, n = s.replace(root, repl), n + k
        return s, n

    def leaks(self, s: str) -> list[str]:
        bad = re.findall(r"(?<![\w.~:/-])/(?:home|tmp|Users|mnt)/[\w.-]+", s)
        bad += [n for n in self.names if n in s]
        bad += re.findall(r"~/[\w.-]+", s)
        return bad


def write(path: str, data: bytes) -> str:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    return sha(data)


# ------------------------------------------------------------------------------------------------ reports


def mask(s: str) -> str:
    """Both path forms (machine and lane-prefixed) to one token, for the masked comparison."""
    s = re.sub(r"(?:~|/home)/[\w.-]+(?:/[\w.@+-]+)*", "<P>", s)
    s = re.sub(r"\b(?:model|eval|data|expc)-lane:[\w.@+/-]*", "<P>", s)
    return re.sub(r"(?<![\w.<])runs/[\w.@+/-]*|(?<![\w.<])eval/[\w.@+/-]*|(?<![\w.<])data/[\w.@+/-]*", "<P>", s)


def publish_reports(red: Redactor, merged: dict[str, str]) -> list[dict]:
    from mteval.render_v2 import render_v2_markdown

    rows = []
    for exp, src in merged.items():
        raw = open(src, encoding="utf-8").read()
        md_src = os.path.splitext(src)[0] + ".md"
        md_raw = open(md_src, encoding="utf-8").read()
        red_json, n = red.text(raw)
        rep = json.loads(red_json)
        md = render_v2_markdown(rep)
        md_orig = render_v2_markdown(json.loads(raw))
        if md_orig != md_raw:
            raise SystemExit(f"{md_src} is not the rendering of {src}")
        if mask(md) != mask(md_orig):
            raise SystemExit(f"{exp}: report.md differs from the original rendering beyond paths")
        if mask(red_json) != mask(raw):
            raise SystemExit(f"{exp}: report.json differs from the original beyond paths")
        d = os.path.join(OUT, exp)
        rows.append({"exp": exp, "file": "report.json", "orig": sha(raw.encode()),
                     "pub": write(os.path.join(d, "report.json"), red_json.encode()),
                     "paths": len(re.findall(r"\b(?:model|eval|data|expc)-lane:", red_json))})
        rows.append({"exp": exp, "file": "report.md", "orig": sha(md_raw.encode()),
                     "pub": write(os.path.join(d, "report.md"), md.encode()),
                     "paths": len(re.findall(r"\b(?:model|eval|data|expc)-lane:", md))})
    return rows


def report_readmes(rows: list[dict], merged: dict[str, str]) -> None:
    head = subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    for exp, src in merged.items():
        rep = json.load(open(src, encoding="utf-8"))
        prov = rep.get("provenance") or {}
        rdir = os.path.dirname(os.path.dirname(os.path.abspath(src)))  # runs/report-v2-<exp>/merged/report.json
        runs_root = os.path.dirname(rdir)
        srcs = []
        for name in [os.path.basename(rdir)] + [f"{os.path.basename(rdir)}-{x}" for x in
                                                ("strict_coherence", "no_omr", "arm_C_phase_one_rule")]:
            for sub in ("report.json", "s6refresh/report.json"):  # as computed; S6 block re-applied (deviation D1)
                p = os.path.join(runs_root, name, sub)
                if os.path.exists(p):
                    srcs.append((f"runs/{name}/{sub}", p))
        what = ("the score-only control's descriptive report (scored against main1909, never as a baseline; "
                "PREREGISTRATION v2 section 16) with its strict_coherence and no_omr reruns merged in"
                if exp == "control" else
                "the confirmatory report (PREREGISTRATION v2 sections 10-16) with its pre-registered sensitivity "
                "reruns merged in")
        lines = [f"# v2 stage-5 final report: {exp}", "",
                 f"The final v2 stage-5 report: {what} (`eval report-v2-merge`), published as it was made except that "
                 "machine paths are redacted. Read `report.md`; `report.json` holds every number. The fact-check is "
                 "`FACT_CHECK.md`.", "",
                 "## Provenance", "",
                 f"- eval code at report time: `{(prov.get('code_sha') or '-')}`; "
                 f"protocol commit: `{((prov.get('protocol') or {}).get('commit') or '-')}`.",
                 f"- merged and published at eval commit `{head}`; report facts re-read from eval/v2/report_facts.json "
                 f"(sha256 `{(rep.get('report_facts_source') or {}).get('sha256', '-')}`).",
                 "- source reports (git-ignored run folders, not published):"]
        lines += [f"  - `{n}`: sha256 `{sha(open(p, 'rb').read())}`; eval code at report time "
                  f"`{(json.load(open(p)).get('provenance') or {}).get('code_sha', '-')}`"
                  + ("; S6 block recomputed later by report-v2-s6-refresh (commits in report fact s6_gate_collection)"
                     if "/s6refresh/" in n else "") for n, p in srcs]
        lines += ["", "## Redaction note", "",
                  "Only paths changed, as in phase one: a path into a lane's worktree became a lane prefix plus the "
                  "repository-relative path (`model-lane:runs/gen-v2-main1909-A-s0` is `runs/gen-v2-main1909-A-s0` in "
                  "the model lane's worktree; likewise `eval-lane:` and `data-lane:`). `report.md` is rendered from the "
                  "redacted `report.json` by the report's own renderer, so a path the original rendering had shortened "
                  "(to a home-relative path, or to a repository-relative path for the eval lane's own worktree) now carries its lane "
                  "prefix too. Masking every path in both versions leaves them identical (checked by "
                  "`eval/scripts/publish_v2.py`). `paths` counts the lane-prefixed paths in the published file.", "",
                  "| file | sha256 original (merged) | sha256 published | paths |", "|---|---|---|---|"]
        lines += [f"| {r['file']} | `{r['orig']}` | `{r['pub']}` | {r['paths']} |" for r in rows if r["exp"] == exp]
        if rep.get("s6_published_dir"):
            lines += ["", f"S6-auto scored sets: `{rep['s6_published_dir']}/` (keys and judge-1 rows)."]
        lines += ["", "The generated sample pools are not published with this report; they follow after launch, once "
                      "the copy-disqualified samples are removed and the text lines are checked against the text corpus "
                      "(owner ruling 2026-12-02; report fact v2_samples_held)."]
        write(os.path.join(OUT, exp, "README.md"), ("\n".join(lines) + "\n").encode())


# ------------------------------------------------------------------------------------------------ frozen


def publish_frozen(red: Redactor) -> list[tuple[str, str, str]]:
    rows = []
    for f in sorted(glob.glob(os.path.join("eval", "frozen", "*-v2*.json"))):
        base = os.path.basename(f)
        if not re.match(r"(gen|base|null|sel|pools)-v2", base):
            continue  # v2pilot stays held (section 1.6)
        raw = open(f, "rb").read()
        if b"/home/" not in raw:
            continue
        txt, _ = red.text(raw.decode("utf-8"))
        if red.leaks(txt):
            raise SystemExit(f"{base}: a machine path survives: {red.leaks(txt)[:2]}")
        rows.append((base, sha(raw), write(os.path.join(OUT, "frozen", base), txt.encode("utf-8"))))
    lines = ["# Path-redacted frozen manifests (v2)", "",
             "Copies of the v2 freeze manifests in `eval/frozen/` that hold an absolute checkpoint path. The machine "
             "path of each lane's worktree becomes a lane prefix, as in the phase-one reports (`model-lane:runs/"
             "main-v2-main1909-100m-v2r1x-s0/ckpt/best.pt` is that file in the model lane's worktree). Nothing else changes: sample "
             "hashes, index hash, checkpoint hashes, counts and n are the originals'. Each per-sample sha256 is the "
             "hash of the original index row (with its original checkpoint path) plus the ABC text, so it verifies "
             "only against the original rows; the sample pools, when published, carry a SHA256SUMS file for the public check. "
             "`check_frozen` runs against the originals, which stay held. Written by `eval/scripts/publish_v2.py`.", "",
             "| manifest | original sha256 | published sha256 |", "|---|---|---|"]
    lines += [f"| {n} | `{a}` | `{b}` |" for n, a, b in rows]
    write(os.path.join(OUT, "frozen", "README.md"), ("\n".join(lines) + "\n").encode())
    return rows


# ------------------------------------------------------------------------------------------------ samples


def publish_samples(red: Redactor, model_runs: str) -> list[dict]:
    pools = []
    for pool in SAMPLE_POOLS:
        src = os.path.join(model_runs, pool, "samples")
        man = json.load(open(os.path.join("eval", "frozen", f"{pool}.json"), encoding="utf-8"))
        idx_raw = open(os.path.join(src, "index.jsonl"), "rb").read()
        if sha(idx_raw) != man["index_sha256"]:
            raise SystemExit(f"{pool}: index.jsonl differs from its manifest")
        rows = [json.loads(x) for x in idx_raw.decode("utf-8").splitlines() if x.strip()]
        dst = os.path.join(OUT, "samples", pool)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        sums, total, red_rows, ckpts = [], 0, [], set()
        for r in rows:
            sid = r["sample_id"]
            b = open(os.path.join(src, f"{sid}.abc"), "rb").read()
            if sha((json.dumps(r, sort_keys=True) + "\n" + b.decode("utf-8")).encode("utf-8")) != man["samples"][sid]:
                raise SystemExit(f"{pool}/{sid}: does not match its freeze manifest")
            h = write(os.path.join(dst, "samples", f"{sid}.abc"), b)
            sums.append(f"{h}  samples/{sid}.abc")
            total += len(b)
            rr = dict(r)
            if rr.get("checkpoint"):
                rr["checkpoint"], _ = red.text(str(rr["checkpoint"]))
                ckpts.add(rr["checkpoint"])
            red_rows.append(rr)
        if len(rows) != man["n"] or len(ckpts) != 1:
            raise SystemExit(f"{pool}: {len(rows)} rows (manifest n {man['n']}), {len(ckpts)} checkpoints")
        idx = "".join(json.dumps(r) + "\n" for r in red_rows).encode("utf-8")
        sums.append(f"{write(os.path.join(dst, 'samples', 'index.jsonl'), idx)}  samples/index.jsonl")
        total += len(idx)
        write(os.path.join(dst, "SHA256SUMS"), ("\n".join(sorted(sums, key=lambda x: x.split('  ')[1])) + "\n").encode())
        arm = rows[0]["arm"]
        pools.append({"pool": pool, "origin": "generated", "arm": arm, "checkpoint": ckpts.pop(),
                      "n_samples": len(rows), "bytes": total, "manifest": f"eval/results/v2/frozen/{pool}.json"})
    write(os.path.join(OUT, "samples", "POOLS.json"), (json.dumps(pools, indent=1) + "\n").encode())
    return pools


# ------------------------------------------------------------------------------------------------ S6


def _pool_index(exp: str) -> dict[str, dict[str, str]]:
    """group -> {sample_id: run} from the freeze manifests of that group's runs (one run per id, else refuse)."""
    out = {}
    for g, pat in S6_GROUPS.items():
        m = {}
        for f in sorted(glob.glob(os.path.join("eval", "frozen", pat.format(e=exp) + ".json"))):
            run = os.path.basename(f)[:-5]
            for sid in json.load(open(f, encoding="utf-8"))["samples"]:
                if sid in m:
                    raise SystemExit(f"{sid} is in {m[sid]} and {run}")
                m[sid] = run
        out[g] = m
    return out


def publish_s6(exp: str, key_path: str, runs_dir: str, excerpts: bool = True) -> dict:
    from mtjudge.s6 import RUNS, parse_run

    key = json.load(open(key_path, encoding="utf-8"))
    bdir = key["batch_dir"]
    pidx = _pool_index(exp)
    by_batch: dict[str, list[str]] = {}
    for code, m in key["codes"].items():
        by_batch.setdefault(m["batch"], []).append(code)
    pub = {c: m for c, m in key["codes"].items() if m["role"] == "scored" and m["group"] in S6_GROUPS}
    pkey, batches, judged, model_ids = {}, [], [], set()
    for c, m in sorted(pub.items(), key=lambda x: (x[1]["batch"], x[0])):
        run, _, sid = m["id"].partition("/")  # key ids are <run>/<sample_id>
        if pidx[m["group"]].get(sid) != run:
            raise SystemExit(f"{exp} {c}: {m['group']} id is not a sample of a run of that group")
        pkey[c] = {"pool": run, "sample_id": sid, "group": m["group"], "batch": m["batch"], "shift": m["shift"]}
    for b in sorted(by_batch):
        text = open(os.path.join(bdir, f"{b}.txt"), encoding="utf-8").read()
        parts = re.split(r"^## ([A-Z]{4})\n", text, flags=re.M)
        ex = dict(zip(parts[1::2], parts[2::2]))
        if sorted(ex) != sorted(by_batch[b]):
            raise SystemExit(f"{exp} {b}: batch codes differ from the key")
        for c in sorted(x for x in by_batch[b] if x in pub):
            batches.append({"batch": b, "code": c, "excerpt": ex[c].rstrip("\n")})
        for r in range(1, RUNS + 1):
            rec = json.load(open(os.path.join(runs_dir, f"run{r}", f"{b}.json"), encoding="utf-8"))
            got = parse_run(rec["output"], by_batch[b])
            model_ids.add(rec["model_id"])
            for c in sorted(x for x in by_batch[b] if x in pub):
                judged.append({"batch": b, "run": r, "code": c, "model_id": rec["model_id"],
                               **{k: got[c][k] for k in JUDGE1_FIELDS}})
    d = os.path.join(OUT, "s6", exp)
    files = {}
    if excerpts:
        files["batches.jsonl"] = "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in batches).encode("utf-8")
    files.update({
        "key.json": (json.dumps({"tag": key["tag"], "n_batches": key["n_batches"],
                                 "runs_per_batch": key["runs_per_batch"], "invocation": key["invocation"],
                                 "codes": pkey}, indent=1) + "\n").encode("utf-8"),
        "judge1_runs.jsonl": "".join(json.dumps(x, ensure_ascii=False) + "\n" for x in judged).encode("utf-8"),
    })
    shas = {n: write(os.path.join(d, n), v) for n, v in files.items()}
    groups = {}
    for m in pkey.values():
        groups[m["group"]] = groups.get(m["group"], 0) + 1
    return {"exp": exp, "codes": len(pkey), "batches_with_published_codes": len({m["batch"] for m in pkey.values()}),
            "n_batches": key["n_batches"], "judge1_rows": len(judged), "groups": groups, "shas": shas,
            "key_sha256_original": sha(open(key_path, "rb").read()), "model_ids": sorted(model_ids),
            "total_codes_in_key": len(key["codes"]), "excerpts": excerpts}


def s6_readmes(infos: list[dict]) -> None:
    for i in infos:
        g = "\n".join(f"| `{k}` | {v} |" for k, v in sorted(i["groups"].items()))
        lines = [f"# S6-auto scored set, {i['exp']} (judge 1, generated pieces only)", "",
                 "Published with the final v2 stage-5 report (owner decision, 2026-12-01: the judge outputs on "
                 "generated pieces only, path-free, never before the report is final). The protocol is "
                 "PREREGISTRATION v2 section 14; the report's S6-auto section holds the analysis.", "",
                 "Only pieces generated by v2's own trained models are published: arms A, B and C and the "
                 "checkpoint baselines ckpt10 and ckpt30 (and their arm-C-style selections). Held-out real pieces, "
                 "anchors and corpus-built baselines (n-gram, random, shuffle, real continuation) are left out of "
                 "every file here: none of their codes is a key or a judge row. Judge 1's free-text answers may name "
                 "other excerpts of the same batch; the report fact s6_publication_scope lists the two unpublished codes "
                 "named in published text. Each batch the judge read also held these groups.", "",
                 "## Files", "",
                 ("- `batches.jsonl`: one row per published code, `{batch, code, excerpt}`, the excerpt exactly as the "
                  "judge read it in its batch file (16 bars, transposed by `shift` semitones)." if i["excerpts"] else
                  "- No excerpt text is published here (no `batches.jsonl`): a mechanical check of the published "
                  "groups' excerpts found copied spans and prose lines, so the excerpts are held with the sample pools "
                  "(director's rule, 2026-12-02; counts: 2 excerpts with a 4-bar copied span, both calib1890; 6 with three "
                  "or more prose lines, 4 main1909 and 2 calib1890; 9 with at least one prose line)."),
                 "- `key.json`: code -> `{pool, sample_id, group, batch, shift}`; `sample_id` is an id in the pool's "
                 "freeze manifest (path-redacted copies in `eval/results/v2/frozen/` for the generation and selection "
                 "runs). The generated sample pools are published after launch (report fact v2_samples_held).",
                 f"- `judge1_runs.jsonl`: one row per published code and judge run (5 runs per batch): `batch, run, "
                 f"code, model_id` and judge 1's fields `{', '.join(JUDGE1_FIELDS)}` as parsed by "
                 "`mtjudge.s6.parse_run`; `style` and `recognised_text` are the judge's short free-text answers, and "
                 "nothing else of its output (such as its reasoning) is published.", "",
                 "## Counts", "",
                 f"- Published codes: {i['codes']} of the key's {i['total_codes_in_key']} (in "
                 f"{i['batches_with_published_codes']} of {i['n_batches']} batches).",
                 f"- Judge-1 rows: {i['judge1_rows']} (published codes x 5 runs). Model id: "
                 f"{', '.join(i['model_ids'])}.", "",
                 "| group | codes |", "|---|---|", g, "",
                 "## sha256", "",
                 "| file | sha256 |", "|---|---|"]
        lines += [f"| {n} | `{h}` |" for n, h in i["shas"].items()]
        lines += ["", f"The full key these rows come from (held, with the dropped codes) has sha256 "
                      f"`{i['key_sha256_original']}`; it was sealed before the first judge run "
                      "(eval/v2/s6/scored_keys_seal.json).", ""]
        write(os.path.join(OUT, "s6", i["exp"], "README.md"), "\n".join(lines).encode())
    top = ["# S6-auto scored sets (v2 stage 5)", "",
           "One folder per experiment: " + ", ".join(f"[`{i['exp']}/`]({i['exp']}/README.md)" for i in infos)
           + ". Generated pieces only; see each README for the files, counts and sha256.", ""]
    write(os.path.join(OUT, "s6", "README.md"), "\n".join(top).encode())


# ------------------------------------------------------------------------------------------------ main


def scan(red: Redactor, roots: list[str]) -> list[str]:
    bad = []
    for root in roots:
        for dp, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(dp, f)
                t = open(p, "rb").read().decode("utf-8", "replace")
                if red.leaks(t):
                    bad.append(f"{p}: {red.leaks(t)[:2]}")
    return bad


def main(argv=None) -> int:
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--lane", action="append", default=[], help="WORKTREE_NAME=LABEL (model-lane, eval-lane, ...)")
    ap.add_argument("--merged", action="append", default=[], help="EXP=merged report.json")
    ap.add_argument("--model-runs")
    ap.add_argument("--s6", action="append", default=[], help="EXP=KEY_JSON=RUNS_DIR")
    ap.add_argument("--reports", action="store_true")
    ap.add_argument("--s6-no-excerpts", action="store_true", help="publish S6 keys and judge rows without batches.jsonl")
    ap.add_argument("--frozen", action="store_true")
    ap.add_argument("--samples", action="store_true")
    ap.add_argument("--out-json", help="write a summary of what was published")
    ap.add_argument("--out", default=OUT, help="output root (default eval/results/v2; a scratch dir for a dry run)")
    a = ap.parse_args(argv)
    OUT = a.out
    red = Redactor(dict(x.split("=", 1) for x in a.lane))
    summary, roots = {}, []
    if a.reports:
        merged = dict(x.split("=", 1) for x in a.merged)
        summary["reports"] = publish_reports(red, merged)
        report_readmes(summary["reports"], merged)
        roots += [os.path.join(OUT, e) for e in EXPS]
    if a.frozen:
        summary["frozen"] = publish_frozen(red)
        roots.append(os.path.join(OUT, "frozen"))
    if a.samples:
        summary["samples"] = publish_samples(red, a.model_runs)
        roots.append(os.path.join(OUT, "samples"))
    if a.s6:
        infos = []
        for spec in a.s6:
            exp, key, runs = spec.split("=", 2)
            infos.append(publish_s6(exp, key, runs, excerpts=not a.s6_no_excerpts))
        s6_readmes(infos)
        summary["s6"] = infos
        roots.append(os.path.join(OUT, "s6"))
    bad = scan(red, [r for r in roots if os.path.isdir(r)])
    if bad:
        print("\n".join(bad[:20]), file=sys.stderr)
        raise SystemExit(f"machine paths or worktree names survive in {len(bad)} file(s)")
    if a.out_json:
        with open(a.out_json, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in summary.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
