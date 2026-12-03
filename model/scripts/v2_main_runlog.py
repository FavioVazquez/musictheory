"""Committed RUNLOG entry for the v2 main runs (director 2026-11-28): that all runs finished, the end time and each
run's guard verdict. No losses, BPBs, sizes, budgets or step counts (those are held), so runs are labelled
<experiment> s<seed>, not by their run dir names (which carry the size and budget).

    model/.venv/bin/python -I model/scripts/v2_main_runlog.py runs/v2-main.log runs/v2-main [--draft]

Prints the entry to stdout. Exits 1 unless the log has "MAIN RUNS DONE" and every run (experiments x seeds) has a
completion line, a guard PASS line and a guard-<run>.ok file ending in "CHECK PASS"; --draft prints what it has.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

EXPS = {"main1909": "main1909", "calib1890": "calib1890", "control": "main1909-scores"}  # main_runs.sh run names
SEEDS = range(5)


def main(argv: list[str]) -> int:
    log, state = Path(argv[0]), Path(argv[1])
    draft = "--draft" in argv
    cur = None
    done: dict[tuple[str, int], str] = {}
    guard: dict[tuple[str, int], str] = {}
    end = None
    by_name = {v: k for k, v in EXPS.items()}
    for line in log.read_text(errors="replace").splitlines():
        if " | " in line:  # check output echoed by the guard
            continue
        if m := re.match(r"^(\S+ \S+) (main1909|calib1890|control):(\d+): start/resume ", line):
            cur = (m[2], int(m[3]))
        elif (m := re.match(r"^(\S+ \S+) complete at step \d+; done", line)) and cur:
            done[cur] = m[1] + " UTC"
        elif m := re.match(r"^(\S+ \S+) UTC v2-guard: (PASS|FAIL) main-v2-(.+)-\d+m-v2r[0-9.]+x-s(\d+)", line):
            exp = by_name.get(m[3])
            if exp:
                guard[(exp, int(m[4]))] = f"{m[2]} {m[1]} UTC"
        elif m := re.match(r"^(\S+ \S+) UTC v2-main: MAIN RUNS DONE", line):
            end = m[1] + " UTC"
    rows, bad = [], []
    for s in SEEDS:
        for exp, name in EXPS.items():
            oks = list(state.glob(f"guard-main-v2-{name}-*-s{s}.ok"))
            oks = [p for p in oks if re.fullmatch(rf"guard-main-v2-{re.escape(name)}-\d+m-v2r[0-9.]+x-s{s}\.ok", p.name)]
            ok_line = oks[0].read_text().strip().splitlines()[-1] if len(oks) == 1 else "missing"
            g, d = guard.get((exp, s), "none"), done.get((exp, s), "not finished")
            if not (g.startswith("PASS") and d.endswith("UTC") and ok_line.endswith("CHECK PASS")):
                bad.append(f"{exp} s{s}")
            rows.append(f"| {exp} s{s} | {d} | {g} | {ok_line} |")
    if end is None:
        bad.append("no MAIN RUNS DONE line")
    out = [f"## v2 main runs finished ({end or 'not yet'})", "",
           f"All {len(EXPS) * len(SEEDS)} v2 main runs (experiments main1909, calib1890 and the score-only control, "
           f"training seeds 0-4) {'finished' if not bad else 'did NOT all finish'}; the chain logged MAIN RUNS DONE at "
           f"{end or '-'}. Source: runs/v2-main.log and runs/v2-main/guard-*.ok (git-ignored). Losses, BPBs, sizes and "
           "budgets are held until the final v2 report.", "",
           "| run | finished | guard verdict (v2_guard.sh) | check |", "|---|---|---|---|", *rows, ""]
    if bad:
        out.append("Incomplete: " + ", ".join(bad))
    print("\n".join(out))
    return 0 if (not bad or draft) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
