"""Record one S6-auto judge-1 run (v2 section 14.1, Amendment 4) after its music-judge agent has finished.

    uv run python -I scripts/s6_record_run.py --subagents <session>/subagents --agent <agent id> \
        --batch <abs path of batch_NNNN.txt> --run <1..5> --out <analysis runs dir>

Checks, before anything is written:
- the agent's meta names the music-judge agent;
- its first user message is exactly `Batch file: <batch path>` (prereg.json s6_auto.judge1 invocation);
- its transcript carries one resolved model id (mtjudge.s6.model_id_from_transcript).

Then it copies the transcript and meta beside the record (<out>/run<r>/<batch>.transcript.jsonl and .meta.json) and
takes the output from the transcript's final report (the SubagentHandback message, else the last assistant
text). The output is validated against the codes in the batch
file itself (the keys stay apart until every run of the analysis is in).
- A valid run is written as <out>/run<r>/<batch>.json: {model_id, transcript, transcript_sha256, meta, output,
  batch, batch_sha256, agent}. The script prints "ok".
- An invalid run is kept under <out>/run<r>/invalid/ and the script exits 2, so the run is repeated and counted.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from mtjudge.s6 import INVOCATION, model_id_from_transcript, parse_run  # noqa: E402


def sha(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subagents", required=True)
    ap.add_argument("--agent", required=True)
    ap.add_argument("--batch", required=True)
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    tp = os.path.join(a.subagents, f"agent-{a.agent}.jsonl")
    mp = os.path.join(a.subagents, f"agent-{a.agent}.meta.json")
    mid = model_id_from_transcript(tp, mp)  # checks agentType == music-judge and exactly one model id
    rows = [json.loads(x) for x in open(tp, encoding="utf-8") if x.strip()]
    users = [r for r in rows if r.get("type") == "user"]
    first = _text((users[0].get("message") or {}).get("content")) if users else ""
    if first.strip() != INVOCATION.format(path=a.batch):
        raise SystemExit(f"agent {a.agent}: first message {first[:120]!r} is not the registered invocation")
    # the final report arrives through the harness's SubagentHandback tool call (its `message`); else the last text
    texts = []
    for r in rows:
        if r.get("type") != "assistant":
            continue
        content = (r.get("message") or {}).get("content")
        for c in content if isinstance(content, list) else []:
            if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "SubagentHandback":
                texts.append(str((c.get("input") or {}).get("message", "")))
        t = _text(content)
        if t.strip():
            texts.append(t)
    output = texts[-1] if texts else ""
    codes = re.findall(r"^## ([A-Z]{4})$", open(a.batch, encoding="utf-8").read(), re.M)
    name = os.path.splitext(os.path.basename(a.batch))[0]
    d = os.path.join(a.out, f"run{a.run}")
    try:
        parse_run(output, codes)
        valid, err = True, None
    except (ValueError, json.JSONDecodeError) as e:
        valid, err = False, str(e)
        d = os.path.join(d, "invalid")
    os.makedirs(d, exist_ok=True)
    stem = f"{name}.{a.agent}" if not valid else name
    dst_t, dst_m = os.path.join(d, f"{stem}.transcript.jsonl"), os.path.join(d, f"{stem}.meta.json")
    rec_path = os.path.join(d, f"{stem}.json")
    if valid and os.path.exists(rec_path):
        raise SystemExit(f"{rec_path} exists: run {a.run} of {name} is already recorded")
    shutil.copyfile(tp, dst_t)
    shutil.copyfile(mp, dst_m)
    rec = {"model_id": mid, "transcript": os.path.basename(dst_t), "transcript_sha256": sha(dst_t),
           "meta": os.path.basename(dst_m), "output": output, "batch": name, "batch_sha256": sha(a.batch),
           "agent": a.agent, "valid": valid, "error": err}
    with open(rec_path, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1)
    print(json.dumps({"run": a.run, "batch": name, "valid": valid, "model_id": mid, "error": err}))
    return 0 if valid else 2


if __name__ == "__main__":
    sys.exit(main())
