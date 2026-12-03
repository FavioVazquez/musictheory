"""Is this pool dir exactly what eval froze on main? (v2 score phase gate: "pools hash-frozen and committed before any
scoring", director 2026-11-29.)

    <eval venv python> -I model/scripts/v2_frozen_check.py MANIFEST.json RUN_DIR

MANIFEST.json is eval/frozen/<run>.json as committed on main (the caller extracts it with `git show main:...`).
The hashes are recomputed with eval's own code (mteval.freezing.hash_manifest: per sample, sha256 of its full index
row plus its ABC; index.jsonl's sha256; checkpoint sha256s) and compared like mteval.freezing.check_frozen does, so
the gate cannot drift from eval's definition. Prints one line: "frozen OK <run>: <n> samples" (exit 0) or what differs
(exit 1). It prints no sample text, no index field and no statistic of the outputs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from mteval.freezing import _ckpt_keys, hash_manifest


def main(argv: list[str]) -> int:
    manifest, run_dir = Path(argv[0]), Path(argv[1])
    name = run_dir.name
    want = json.loads(manifest.read_text(encoding="utf-8"))
    if want.get("run") != name:
        print(f"frozen MISMATCH {name}: manifest is for {want.get('run')!r}")
        return 1
    have = hash_manifest(str(run_dir))
    for k in ("checkpoints",):
        have[k] = _ckpt_keys(have.get(k) or {})
        want[k] = _ckpt_keys(want.get(k) or {})
    for k in ("samples", "index_sha256", "checkpoints"):
        if want.get(k) != have.get(k):
            n = len(set((want.get("samples") or {}).items()) ^ set(have["samples"].items())) if k == "samples" else 1
            print(f"frozen MISMATCH {name}: {k} differs ({n} entries)")
            return 1
    print(f"frozen OK {name}: {len(have['samples'])} samples")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
