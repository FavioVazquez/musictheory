"""Size of the v1.4 library-slip over-stripping, measured on the final build: per experiment and stream, the chars the
slip rule removed from records that are in the final text files, against the stream's remaining chars; plus empty and
near-empty records. The real-slip set is the slip rule at 048f7ca replayed on the v1.1 text (scripts/slip_replay.py).

    python3 -I scripts/slip_loss_report.py --version v1.4 [--replay work/investigate/empty/replay.jsonl]
"""
import argparse, json, os
from collections import Counter, defaultdict
from multiprocessing import Pool

DATA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLIP, REAL = {}, set()


def _batch(lines):
    out = []
    for ln in lines:
        r = json.loads(ln)
        out.append((r["id"], r["kind"], len(r["text"]), len(r["text"].strip())))
    return out


def batches(path, size=16 << 20):
    buf, s = [], 0
    with open(path) as fh:
        for ln in fh:
            buf.append(ln); s += len(ln)
            if s >= size:
                yield buf; buf, s = [], 0
    if buf:
        yield buf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v1.4")
    ap.add_argument("--replay", default=os.path.join(DATA, "work/investigate/empty/replay.jsonl"))
    a = ap.parse_args()
    b = os.path.join(DATA, "build", a.version)
    with open(os.path.join(b, "audit_logs/modern_gate.jsonl")) as fh:
        for ln in fh:
            if '"rule": "library_slip"' in ln:
                e = json.loads(ln)
                SLIP[e["id"]] = SLIP.get(e["id"], 0) + e["chars"]
    if os.path.exists(a.replay):
        with open(a.replay) as fh:
            for ln in fh:
                e = json.loads(ln)
                if e["new"]:
                    REAL.add(e["id"])
    rep = {"version": a.version, "slip_log_records": len(SLIP), "slip_log_chars": sum(SLIP.values()),
           "real_slip_records_048f7ca": len(REAL), "files": {}, "streams": {}}
    agg = defaultdict(Counter)
    with Pool(14) as pool:
        for exp, rel in (("main1909", "text_train.jsonl"), ("main1909", "text_val.jsonl"),
                         ("calib1890", "calib1890/text_train.jsonl"), ("calib1890", "calib1890/text_val.jsonl")):
            f = Counter()
            for rows in pool.imap_unordered(_batch, batches(os.path.join(b, rel))):
                for rid, kind, n, nstrip in rows:
                    k = agg[f"{exp}:{kind}"]
                    k["records"] += 1; k["chars"] += n
                    f["records"] += 1
                    if nstrip == 0:
                        f["empty"] += 1
                    elif nstrip < 100:
                        f["near_empty_lt100"] += 1
                    if rid in SLIP:
                        over = rid not in REAL
                        k["slip_records"] += 1; k["slip_chars"] += SLIP[rid]
                        if over:
                            k["over_records"] += 1; k["over_chars"] += SLIP[rid]
                        if nstrip == 0:
                            f["empty_from_slip"] += 1
                        elif nstrip < 100:
                            f["near_empty_lt100_from_slip"] += 1
            rep["files"][rel] = dict(f)
    for key, k in sorted(agg.items()):
        before = k["chars"] + k["slip_chars"]
        rep["streams"][key] = dict(k, share_of_stream_pct=round(100 * k["slip_chars"] / before, 4) if before else 0,
                                   over_share_pct=round(100 * k["over_chars"] / before, 4) if before else 0)
    out = os.path.join(DATA, "work", "audit", a.version)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "slip_loss_report.json"), "w") as fh:
        json.dump(rep, fh, indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
