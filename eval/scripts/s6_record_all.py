"""Record every finished judge-1 run listed in the S6-auto ledger (a TSV: agent, analysis, batch path, run).

    uv run python -I scripts/s6_record_all.py --ledger ../runs/s6/ledger.tsv --subagents <session>/subagents \
        --runs ../runs/s6/runs

A run counts as finished when its transcript has the SubagentHandback call. Rows already recorded (valid or invalid)
are skipped. Each row is recorded by scripts/s6_record_run.py's checks (agent type, exact invocation, one model id,
output against the batch's codes). The script prints a summary: recorded, invalid (to repeat), still running, and
every model id seen so far (one id per analysis).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s6_record_run  # noqa: E402


def finished(transcript: str) -> bool:
    if not os.path.exists(transcript):
        return False
    for line in open(transcript, encoding="utf-8"):
        if '"SubagentHandback"' in line and '"tool_use"' in line:
            return True
    return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--subagents", required=True)
    ap.add_argument("--runs", required=True)
    a = ap.parse_args(argv)
    done = os.path.join(os.path.dirname(a.ledger), "recorded.tsv")
    seen = {ln.split("\t")[0] for ln in open(done)} if os.path.exists(done) else set()
    out = {"recorded": 0, "invalid": [], "running": [], "model_ids": {}}
    for ln in open(a.ledger):
        if not ln.strip():
            continue
        agent, analysis, batch, run = ln.rstrip("\n").split("\t")
        if agent in seen:
            continue
        if not finished(os.path.join(a.subagents, f"agent-{agent}.jsonl")):
            out["running"].append(f"{os.path.basename(batch)} r{run}")
            continue
        rc = s6_record_run.main(["--subagents", a.subagents, "--agent", agent, "--batch", batch, "--run", run,
                                 "--out", os.path.join(a.runs, analysis)])
        status = "ok" if rc == 0 else "invalid"
        if rc != 0:
            out["invalid"].append(f"{analysis} {os.path.basename(batch)} r{run}")
        else:
            out["recorded"] += 1
        with open(done, "a") as fh:
            fh.write(f"{agent}\t{analysis}\t{os.path.basename(batch)}\t{run}\t{status}\n")
    for analysis in sorted(os.listdir(a.runs)) if os.path.isdir(a.runs) else []:
        ids = set()
        for root, _, files in os.walk(os.path.join(a.runs, analysis)):
            if "invalid" in root:
                continue
            for f in files:
                if f.endswith(".json") and not f.endswith(".meta.json"):
                    ids.add(json.load(open(os.path.join(root, f))).get("model_id"))
        out["model_ids"][analysis] = sorted(ids)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
