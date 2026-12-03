"""A synthetic story fixture: eval's render example (tests/fixtures/results-demo, numbers mean nothing) dressed up as
two experiment reports with confirmatory arms A, B and C, examples pointing at the run-demo samples (plus one missing
file), a calibration B section and B vs B0. Layout tests and previews only, never a result.

    uv run python tests/story_fixture.py <out dir>     # writes <out>/main1909, <out>/calib1890
"""

from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent / "fixtures"


def make(dst: Path) -> dict[str, Path]:
    base = json.loads((HERE / "results-demo" / "report.json").read_text())
    md = (HERE / "results-demo" / "report.md").read_text()
    run = (HERE / "run-demo").resolve()
    ids = [json.loads(x)["sample_id"] for x in (run / "samples" / "index.jsonl").read_text().splitlines() if x.strip()]
    rows = [{"sample_id": s, "run": str(run), "path": str(run / "samples" / f"{s}.abc"), "cooccurrence_count": 0}
            for s in ids]
    gone = {"sample_id": "gone-0001", "run": str(run), "path": str(run / "samples" / "gone-0001.abc"),
            "cooccurrence_count": 0}
    out = {}
    for exp in ("main1909", "calib1890"):
        r = copy.deepcopy(base)
        r["experiment"] = exp
        a = r["primary"]["A"]
        b = copy.deepcopy(a)
        b["hypotheses"]["H2"]["supported"] = True  # so the fixture shows both states of a card
        b["hypotheses"]["H2"]["vs_corpus"].update({"diff": 0.21, "ci_lo": 0.05, "ci_hi": 0.4, "p_holm": 0.01})
        b["hypotheses"]["H2"]["vs_best_baseline"].update({"diff": 0.15, "ci_lo": 0.02, "ci_hi": 0.3, "p_holm": 0.03})
        r["primary"] = {"A": a, "B": b, "C": copy.deepcopy(a)}
        r["success"] = {k: dict(r["success"]["A"]) for k in ("A", "B", "C")}
        r["examples"]["arms"] = {k: {"first_by_id": rows + [gone],
                                     "top_cooccurrence": [dict(x, cooccurrence_count=3 - i) for i, x in enumerate(reversed(rows))]}
                                 for k in ("A", "B")}
        if exp == "calib1890":
            h = a["hypotheses"]["H2"]
            r["calibration_B"] = {"targets": ["h2_vdh_untied_per_bar", "h2_lhl_melody_per_bar", "h5_multistrain"],
                                  "n_heldout_rags": 12,
                                  "direction_check": {"h2_vdh_untied_per_bar": {"rags_mean": 0.4, "corpus_mean": 0.1, "kept": True},
                                                      "h2_lhl_melody_per_bar": {"rags_mean": 0.9, "corpus_mean": 0.5, "kept": True},
                                                      "h5_multistrain": {"rags_mean": 0.0, "corpus_mean": 0.1, "kept": False}},
                                  "arms": {"A": {"targets": {"h2_vdh_untied_per_bar": {"vs_corpus": h["vs_corpus"], "vs_best_baseline": h["vs_best_baseline"], "supported": False},
                                                             "h2_lhl_melody_per_bar": {"vs_corpus": h["vs_corpus"], "vs_best_baseline": h["vs_best_baseline"], "supported": False}},
                                                 "all_targets_supported": False}}}
        else:
            r["B_vs_B0"] = {k: v["vs_corpus"] for k, v in a["hypotheses"].items()}
        d = dst / exp
        d.mkdir(parents=True, exist_ok=True)
        (d / "report.json").write_text(json.dumps(r))
        (d / "report.md").write_text(md.replace("main1909", exp))
        out[exp] = d
    shutil.copy(HERE / "results-demo" / "prereg.json", dst / "prereg.json")
    return out


if __name__ == "__main__":
    print(make(Path(sys.argv[1])))
