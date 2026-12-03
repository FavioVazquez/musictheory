"""Amendment 5 sensitivity rows (eval/v2/REPORT_SCHEMA.md sensitivities.split_policies), copied from the build log.

  .venv/bin/python -I scripts/v2/split_policies.py [--version v2]

Reads build/<v>/audit_logs/scores_v2.json (log.split policy:<name>:* counters) and writes
reports/v2/split_policies.json. Counts are before the test top-up, which applies to the primary policy only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAMES = [("primary", "amendment5"), ("c_as_heldout", "new-components"), ("A_component_heldout", "component-heldout"),
         ("B_direct_heldout", "direct-heldout"), ("C_seeded", "seeded")]
FIELDS = ["train", "val", "test", "excluded", "cross_split_new_new_links", "cross_split_new_v142_links",
          "new_train_linked_to_v142_heldout", "new_heldout_linked_to_v142_train"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="v2")
    a = ap.parse_args()
    b = os.path.join(DATA, "build", a.version)
    d = json.load(open(os.path.join(b, "audit_logs", "scores_v2.json")))
    s = d["log"]["split"]
    rows = []
    for label, p in NAMES:
        r = {"policy": label, "build_policy_name": p}
        for f in FIELDS:
            r[("new_" + f) if f in ("train", "val", "test", "excluded") else f] = s.get(f"policy:{p}:{f}", 0)
        rows.append(r)
    man = hashlib.sha256(open(os.path.join(b, "manifest.json"), "rb").read()).hexdigest()
    moved = sum(v["moved_new"] for v in d["log"]["topup"].values())
    total = sum(rows[0][k] for k in ("new_train", "new_val", "new_test", "new_excluded"))
    out = {"counts_only": True,
           "source": f"build/{a.version}/audit_logs/scores_v2.json log.split (policy:<name>:* counters), manifest sha256 {man}",
           "scope": f"new training-set works in {a.version} ({total} after dedup), before the test top-up; the top-up then "
                    f"moved {moved} new works from train to test under the primary policy only",
           "multi_split_components": {
               "components": s["a5_multi_split_components:excluded_train_and_heldout"],
               "works": s["a5_multi_split_works:excluded_train_and_heldout"], "val_and_test_only_sent_to_test": 0,
               "note": "new-only components linked to v1.4.2 works of two splits; all link to train and to val/test, so "
                       "all their works are excluded (split integrity)"},
           "rows": rows}
    json.dump(out, open(os.path.join(DATA, "reports", "v2", "split_policies.json"), "w"), indent=1)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
