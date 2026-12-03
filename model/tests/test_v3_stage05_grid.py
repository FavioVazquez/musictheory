"""v3 stage 0.5 grid runner (scripts/v3_stage05_grid.sh): the dry run plans exactly the prereg's 8 runs and every
step with the right flags. No GPU, nothing launched."""

import json
import os
import subprocess
import sys
from pathlib import Path

MODEL = Path(__file__).resolve().parents[1]
SCRIPT = MODEL / "scripts" / "v3_stage05_grid.sh"


def _build(tmp: Path) -> Path:
    b = tmp / "data" / "build" / "c1750v3"
    (b / "c1750").mkdir(parents=True)
    for f in ("train.jsonl", "val.jsonl"):
        (b / "c1750" / f).write_text("")
    (b / "manifest.json").write_text(json.dumps({"files": {}}))
    return b


def _plan(tmp: Path, **extra: str) -> list[str]:
    env = {"PATH": os.environ["PATH"], "HOME": os.environ.get("HOME", ""), "PY": sys.executable, "DRY_RUN": "1",
           "ROOM_DIR": str(tmp / "no-room"), **extra}
    r = subprocess.run(["bash", str(SCRIPT), str(MODEL.parent), str(_build(tmp)), str(tmp / "out")],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    return [ln for ln in r.stdout.splitlines() if ln.startswith("plan ")]


def test_dry_run_plans_the_8_cell_grid_at_2k_and_8k(tmp_path):
    plans = _plan(tmp_path)
    data = [p for p in plans if p.startswith("plan data ")]
    assert len(data) == 4 and sum("--strip-v3h" in p for p in data) == 2
    assert all("--scores-only" in p and "--augment-epochs 8" in p and "--experiment c1750" in p for p in data)
    assert {p.split("--block-size ")[1].split()[0] for p in data} == {"2048", "8192"}
    runs = [p.split(":")[0].split()[-1] for p in plans if p.startswith("plan train ")]
    assert runs == [f"v3s05-{c}-{s}-{h}" for c in ("2k", "8k") for s, h in
                    (("work", "n"), ("work", "h"), ("note", "n"), ("note", "h"))]
    assert not any("16384" in p or "16k" in p for p in plans)
    for p in plans:
        if p.startswith("plan train "):
            run = p.split(":")[0].split()[-1]
            assert f"configs/v3-30m-{run.split('-')[1]}.json" in p and f"--starts {run.split('-')[2]}" in p
            assert ("--note-q 0.5" in p) == ("-note-" in run)
            assert f"/data/c1750v3-{'2048' if '-2k-' in run else '8192'}-{run[-1]}" in p
        if p.startswith("plan gate "):
            run = p.split(":")[0].split()[-1]
            ctx = "2048" if "-2k-" in run else "8192"
            for flag in ("--n-total 500", "--seed 1337000000", "--temperature 1.0", "--top-k 0", "--top-p 1.0",
                         "--min-p 0.0", f"--max-total-tokens {ctx}", "--batch 128", "--refill", "--unseen",
                         f"/gate/{run} ", f"/runs/{run}/ckpt/best.pt"):
                assert flag in p, (run, flag)
    prompts = [p for p in plans if p.startswith("plan prompts v3s05")]
    assert len(prompts) == 8 and sum("--no-header" in p for p in prompts) == 4
    assert all("--n 500" in p and "--seed-base 1337000000" in p for p in prompts)
    assert len([p for p in plans if p.startswith("plan prompts check ")]) == 4
    vb = [p for p in plans if p.startswith("plan valbpb ")]
    assert len(vb) == 8 and all("c1750/val.jsonl" in p and "val_bpb.json" in p for p in vb)


def test_every_planned_prompts_command_parses_with_v3prompts(tmp_path, monkeypatch):
    """The 2026-12-03 14:05 stop: the check call lacked --n/--seed-base, which v3prompts' argparse requires even with
    --check. Each planned v3prompts command line now runs through v3prompts.main (the check itself stubbed)."""
    import shlex

    from mtmodel import v3prompts
    checked = []
    monkeypatch.setattr(v3prompts, "check_prompts", lambda rows, train, exp: checked.append((train, exp)) or len(rows))
    lines = [p for p in _plan(tmp_path) if p.startswith("plan prompts ")]
    for p in lines:
        args = shlex.split(p.split(" -m mtmodel.v3prompts ", 1)[1])
        if "--check" in args:
            f = Path(args[args.index("--check") + 1])
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("")
            v3prompts.main(args)
        elif "--no-header" in args:
            v3prompts.main(args)
            assert len(Path(args[args.index("--out") + 1]).read_text().splitlines()) == 500
    assert len(checked) == 4


def test_redesign_round_plans_only_the_4_note_runs_at_q_075(tmp_path):   # prereg 3.2 Choice item 4
    plans = _plan(tmp_path, REDESIGN="1")
    runs = [p.split(":")[0].split()[-1] for p in plans if p.startswith("plan train ")]
    assert runs == [f"v3s05-{c}-note-{h}-q75" for c in ("2k", "8k") for h in ("n", "h")]
    trains = [p for p in plans if p.startswith("plan train ")]
    assert all("--starts note" in p and "--note-q 0.75" in p and "--note-q 0.5" not in p for p in trains)
    assert not any("-work-" in p for p in plans if p.startswith(("plan train ", "plan gate ", "plan valbpb ")))
    gates = [p for p in plans if p.startswith("plan gate ")]
    assert len(gates) == 4 and all("--seed 1337000000" in p and "--batch 128" in p and "--refill" in p for p in gates)
    assert all(f"/gate/{r} " in g for r, g in zip(runs, gates))
