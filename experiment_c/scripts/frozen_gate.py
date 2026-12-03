"""Gate before `c1750_gen.sh score SIZE MULT SEED` (director, 2026-12-01): every pool that seed's score phase reads must
be frozen and pass check_frozen first. For seed s: the 6 generation pools runs/gen/c1750-<arm>-s<s> (manifests from
eval, cherry-picked) and the 7 CPU null pools runs/null/c1750-null-<kind>-s<s> (c274c9c). Prints one line per pool,
name and OK/BAD only (never a sample or a score), and exits 1 if any pool fails.

    vendor/model/.venv/bin/python -I scripts/frozen_gate.py SEED
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "eval" / "src"))
from mteval.freezing import check_frozen  # noqa: E402

GEN_ARMS = ("A", "C", "ckpt10", "ckpt30", "ckpt10C", "ckpt30C")  # as c1750_gen.sh generate
NULL_KINDS = ("ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random", "heldout_pool")  # as score


def pools(seed: int) -> list[Path]:
    return ([ROOT / "runs" / "gen" / f"c1750-{a}-s{seed}" for a in GEN_ARMS]
            + [ROOT / "runs" / "null" / f"c1750-null-{k}-s{seed}" for k in NULL_KINDS])


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not argv[0].isdigit():
        print(__doc__)
        return 2
    bad = 0
    for p in pools(int(argv[0])):
        ok, _, _ = check_frozen(str(p), str(ROOT / "frozen")) if p.is_dir() else (False, "", {})
        print(f"{p.name} {'OK' if ok else 'BAD'}")
        bad += not ok
    print(f"frozen gate seed {argv[0]}: {13 - bad}/13 OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
