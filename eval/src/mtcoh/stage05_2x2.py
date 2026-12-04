"""A7 item 4's 2x2, the eval side (docs/v3/PREREGISTRATION.md 18 Amendment A7, main bdd0dab): the A7 count on the
12 committed stage 0.5 gate pools. Report only: it decides nothing and is never used for the pick.

Order (A7 item 3): it runs only after the A7 pick is committed (main c984d6c, model/results/v3-stage05-pick-a7.json
sha256 413a3cf7...); it refuses unless that commit and file are on main.

The counter is the pinned adapter's own (mtcoh.stage05 at eval 9b91dcf, file sha256 7ede45b9...): this module refuses
unless the stage05.py it imports has exactly that hash, and it never edits it. Per committed pool it builds the
committed run record (stage05.run_record, seeds train_seed x 1e6 + 0..499, the same fields as the committed outputs)
and adds, per sample, declared_voice_count's fields (voices_a7, undeclared_voices, attacked_notes,
undeclared_attacked_notes) and, per run, a7_run_fields (undeclared_voice_rate, undeclared_note_share, raw counts),
plus an `a7_2x2` block naming the pool set, the pick commit and the counter. The other cells of the 2x2 are already
on record: committed pools x committed count (eval 3421bb1, 2365e4b) and fresh pools x both counts (eval 743dacf:
`voices` and `voices_a7`). The table (TV, gate rows, pass/fail per cell) is the model lane's.

  python -I -m mtcoh.stage05_2x2 --run-dir <committed gate pool> --train-run <training run> \
      --build-manifest M.json --tokenizer T.json --out run.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from mtcoh import stage05
from mteval.io import iter_run

PIN_ADAPTER_SHA256 = "7ede45b9e96683e83b7d419428fc2a299e75a4242f6901eb23030dda18ace993"  # stage05.py at 9b91dcf
PIN_EVAL_COMMIT = "9b91dcfa5544ae933a34d1ca9bf62df0d2a2a235"
PICK_COMMIT = "c984d6c79b915c9d1f3cbb2d4d42943e621f2f4a"
PICK_FILE = "model/results/v3-stage05-pick-a7.json"
PICK_SHA256 = "413a3cf71b45b42b97ffd9d55f5634a20df3296ea341738e773966670385c9b3"
COMMITTED_POOLS = (  # round 1's 8 grid pools and the redesign round's 4 note pools (the 12 committed gate pools)
    "v3s05-2k-work-n", "v3s05-2k-work-h", "v3s05-2k-note-n", "v3s05-2k-note-h",
    "v3s05-8k-work-n", "v3s05-8k-work-h", "v3s05-8k-note-n", "v3s05-8k-note-h",
    "v3s05-2k-note-n-q75", "v3s05-2k-note-h-q75", "v3s05-8k-note-n-q75", "v3s05-8k-note-h-q75")


def _git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(stage05._REPO), *args], capture_output=True)


def check_order() -> None:
    """Refuse unless the A7 pick commit is on main with the pick file's pinned bytes, and the counter is the pin."""
    if stage05.adapter_sha256() != PIN_ADAPTER_SHA256:
        raise SystemExit(f"mtcoh/stage05.py is not the pinned adapter ({PIN_ADAPTER_SHA256[:8]}, eval {PIN_EVAL_COMMIT[:7]})")
    if _git("merge-base", "--is-ancestor", PICK_COMMIT, "refs/heads/main").returncode != 0:
        raise SystemExit(f"the A7 pick commit {PICK_COMMIT[:7]} is not on main: the 2x2 runs only after the A7 pick")
    r = _git("show", f"{PICK_COMMIT}:{PICK_FILE}")
    if r.returncode != 0 or hashlib.sha256(r.stdout).hexdigest() != PICK_SHA256:
        raise SystemExit(f"{PICK_FILE} at {PICK_COMMIT[:7]} is not the committed A7 pick ({PICK_SHA256[:8]})")


def committed_run(run_dir: str, train_run: str, build_manifest: str, tokenizer: str,
                  val_bpb: str | None = None) -> dict:
    check_order()
    name = Path(run_dir).resolve().name
    if name not in COMMITTED_POOLS:
        raise SystemExit(f"{name!r} is not one of the 12 committed gate pools")
    rec = stage05.run_record(run_dir, train_run, build_manifest, tokenizer, val_bpb)  # committed seeds only
    items = list(iter_run(run_dir))
    if [it.meta.get("seed") for it in items] != [s["seed"] for s in rec["samples"]]:
        raise SystemExit(f"{run_dir}: sample order changed between reads")
    rows = [stage05.declared_voice_count(it.abc) for it in items]
    for s, d in zip(rec["samples"], rows):
        s.update(d)
    rec.update(stage05.a7_run_fields(rows))
    rec["a7_2x2"] = {"pools": "committed", "report_only": True, "pick_commit": PICK_COMMIT,
                     "pick_sha256": PICK_SHA256, "counter": "mtcoh.stage05.declared_voice_count",
                     "counter_eval_commit": PIN_EVAL_COMMIT, "counter_adapter_sha256": PIN_ADAPTER_SHA256,
                     "module_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="mtcoh.stage05_2x2")
    for a in ("--run-dir", "--train-run", "--build-manifest", "--tokenizer", "--out"):
        ap.add_argument(a, required=True)
    ap.add_argument("--val-bpb", help="default: <train run>/val_bpb.json")
    a = ap.parse_args(argv)
    rec = committed_run(a.run_dir, a.train_run, a.build_manifest, a.tokenizer, a.val_bpb)
    Path(a.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
