"""Path-redacted copies of the frozen manifests that hold an absolute path (release lane via the director, 2026-12-01).

For every experiment_c/frozen/*.json containing "/home/", write experiment_c/results/frozen/<same name> with this
experiment's absolute root (".../experiment_c/") removed, so paths read lane-relative (runs/c1750main-.../ckpt/best.pt).
The originals stay in frozen/ (check_frozen runs against them) and stay held; the copies are what ships, byte for
byte. results/frozen/README.md maps each original's sha256 to its copy's. Refuses if any "/home/" survives.

    python3 -I scripts/redact_frozen.py
"""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "frozen", ROOT / "results" / "frozen"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    prefix = str(ROOT) + "/"
    rows = []
    for f in sorted(SRC.glob("*.json")):
        raw = f.read_bytes()
        if b"/home/" not in raw:
            continue
        red = raw.replace(prefix.encode(), b"")
        if b"/home/" in red:
            raise SystemExit(f"{f.name}: an absolute path outside {prefix} survives; not written")
        (OUT / f.name).write_bytes(red)
        rows.append((f.name, sha(raw), sha(red)))
    lines = ["# Path-redacted frozen manifests (Experiment C)", "",
             "These are copies of the manifests in `experiment_c/frozen/` that hold an absolute checkpoint path. The path",
             "prefix of this machine's `experiment_c/` directory is removed, so each path reads relative to",
             "`experiment_c/` (for example `runs/c1750main-.../ckpt/best.pt`). Nothing else changes: sample hashes,",
             "index hash and checkpoint hashes are byte-identical. `check_frozen` runs against the originals, which stay",
             "in the repository's private history. Written by `scripts/redact_frozen.py`.", "",
             "| manifest | original sha256 | published sha256 |", "|---|---|---|"]
    lines += [f"| {n} | `{a}` | `{b}` |" for n, a, b in rows]
    (OUT / "README.md").write_text("\n".join(lines) + "\n")
    print(f"{len(rows)} redacted copies in {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
