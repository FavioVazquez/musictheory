"""sha256 table of one seed's selected runs (one population) for eval's freeze check, written straight to a file that
this lane never opens (director 2026-12-01: selected-run hashes and sizes stay unread until the report is final).

For each of the 10 runs of SEED and POP (R: c1750-Csel, c1750-heldout_sel, c1750-null-<kind>-sel; N: c1750-CN,
c1750-heldout_selN, c1750-null-<kind>-selN), the table holds samples/index.jsonl's sha256 (as seed 0's table) and the
sha256 of every file in the run dir, keyed by its path relative to the run dir. Output: runs/sel/S<SEED><POP>-SHA-TABLE.json
(R keeps the name S<SEED>-SHA-TABLE.json). Prints only the output path; exits 3 if a run is missing or unfinished.

    python3 -I scripts/sel_sha_table.py SEED R|N
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEL = ROOT / "runs" / "sel"
KINDS = ("ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random", "ckpt10C", "ckpt30C")


def names(s: int, pop: str) -> list[str]:
    arm, held, tag = ("Csel", "heldout_sel", "sel") if pop == "R" else ("CN", "heldout_selN", "selN")
    return [f"c1750-{arm}-s{s}", f"c1750-{held}-s{s}"] + [f"c1750-null-{k}-{tag}-s{s}" for k in KINDS]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not argv[0].isdigit() or argv[1] not in ("R", "N"):
        print(__doc__)
        return 2
    s, pop = int(argv[0]), argv[1]
    table = {}
    for n in names(s, pop):
        d = SEL / n
        if not (d / "selection.json").is_file() or not (d / "samples" / "index.jsonl").is_file():
            print(f"{n}: missing or unfinished; no table written", file=sys.stderr)
            return 3
        files = {str(p.relative_to(d)): sha(p) for p in sorted(d.rglob("*")) if p.is_file()}
        table[n] = {"index_sha256": files["samples/index.jsonl"], "files": files}
    out = SEL / (f"S{s}-SHA-TABLE.json" if pop == "R" else f"S{s}N-SHA-TABLE.json")
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps({"seed": s, "population": pop, "runs": table}, indent=1, sort_keys=True) + "\n")
    tmp.replace(out)
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
