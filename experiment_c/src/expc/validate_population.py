"""Descriptive re-check (no decision attaches): target separation under the ANALYSIS population of
PREREGISTRATION.md sections 4.3-4.4 (bar-validity floor + degeneracy guard, copies removed), instead of the P1
two-part floor used by the registered validation (validate.py). Reads results/validation/features_real.csv.gz and
results/guard/{guard_numbers.json,guard_values.csv.gz}; writes results/validation/population_check.json."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from expc.targets import TARGETS  # noqa: E402
from expc.validate import ALPHA, DELTA_MIN, LATE, N_PERM, SEED  # noqa: E402
from mteval.stats import cliffs_delta, perm_test_greater  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
f = pd.read_csv(ROOT / "results/validation/features_real.csv.gz")
g = pd.read_csv(ROOT / "results/guard/guard_values.csv.gz")
nums = json.loads((ROOT / "results/guard/guard_numbers.json").read_text())["numbers"]
d = f.merge(g[["side", "id", "maxrun", "distinct"]], on=["side", "id"])
ok = (d.coh_bar_validity >= nums["bar_validity_floor"]) & (d.maxrun <= nums["guard_maxrun"]) & \
     (d["distinct"] >= nums["guard_distinct"]) & (d.error.fillna("") == "")
ok &= ~((d.side == "target") & (d.copy_bars.fillna(0) >= 4))
C, T = d[ok & (d.side == "c_train")], d[ok & (d.side == "target")]
late = C[C.named & C.avail.between(*LATE)]
res = {}
for k in TARGETS:
    res[k] = {"mean_target": T[k].mean(), "mean_c_train": C[k].mean(),
              "p": perm_test_greater(T[k].to_numpy(), C[k].to_numpy(), N_PERM, SEED),
              "delta": cliffs_delta(T[k].to_numpy(), C[k].to_numpy()),
              "delta_late": cliffs_delta(T[k].to_numpy(), late[k].to_numpy())}
    res[k]["would_pass_V1_V2"] = bool(res[k]["p"] < ALPHA and res[k]["delta"] >= DELTA_MIN)
out = {"n": {"c_train": int(len(C)), "target": int(len(T)), "late_layer": int(len(late))}, "results": res}
(ROOT / "results/validation/population_check.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print(out["n"]); [print(k, round(v["delta"], 3), round(v["delta_late"], 3), v["would_pass_V1_V2"]) for k, v in res.items()]
