"""The samples the page shows are exactly the final report's list (a), in its order (director's ruling 2026-11-25;
docs/PREREGISTRATION.md Amendment 2). Reads the report itself and the built data:

  python3 -I tools/check-list-a.py --report <writeup/sources/phase1/main1909/report.json> --data <dist or public>/data
  exit 1 on any difference (the line's samples, the first one shown, the map's placed samples)
"""
import argparse
import json
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--report", type=Path, required=True)
ap.add_argument("--data", type=Path, required=True)
a = ap.parse_args()
want = [e["sample_id"] for e in json.loads(a.report.read_text(encoding="utf-8"))["examples"]["arms"]["A"]["first_by_id"]]
line = json.loads((a.data / "line.json").read_text(encoding="utf-8"))
got = [s["id"] for s in line["samples"]]
first = next((p["id"] for p in line["pieces"] if p.get("kind") == "generated"), None)
sky = [s["id"] for s in json.loads((a.data / "sky-model.json").read_text(encoding="utf-8"))["samples"]]
bad = 0
for name, ids in (("line samples", got), ("map samples", sky)):
    ok = ids == want
    print(f"{name}: {'ok' if ok else 'DIFFERENT'} ({len(ids)})"); bad += not ok
    if not ok:
        print("   want", [i[-7:] for i in want]); print("   got ", [i[-7:] for i in ids])
ok = first == want[0]
print(f"first shown: {'ok' if ok else 'DIFFERENT'} ({first and first[-7:]})"); bad += not ok
rule = line.get("samplesRule") or {}
ok = rule.get("ids") == want and rule.get("label") == "the first ten coherent pieces, unselected"
print(f"rule recorded: {'ok' if ok else 'DIFFERENT'}"); bad += not ok
sys.exit(1 if bad else 0)
