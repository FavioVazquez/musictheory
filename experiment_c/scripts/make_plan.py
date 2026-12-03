"""Write the analysis PLAN.json for the final Experiment C run (prereg sections 5-8; format in src/expc/analysis.py).
Paths only: it reads no pool, score or result. Seeds 0 1 2.

  arms        A: runs/gen/c1750-A-s<s>;  C: runs/sel/c1750-Csel-s<s>;  CN (exploratory, no verdict): runs/sel/c1750-CN-s<s>
  baselines   A: runs/baselines/c1750-<kind>-s<s> (6 kinds) + runs/gen/c1750-{ckpt10,ckpt30}-s<s>
              C / CN: the selection-aware nulls runs/sel/c1750-null-<kind>-{sel,selN}-s<s> (6 kinds + ckpt10C, ckpt30C)
  reference   C: runs/sel/c1750-heldout_sel-s<s>;  CN: runs/sel/c1750-heldout_selN-s<s>  (arm A: c_train, the default)
  unselected  C / CN: runs/gen/c1750-C-s<s>, and the unselected null pools (S3c uses these)

A baseline kind whose three selected pools are all empty (samples/index.jsonl of 0 bytes; a stat, never a read) is
left out of plan["baselines"][arm] and listed in plan["dropped_empty_baselines"][arm] as {kind: {"n": 0, "ruling": ...}}
(director's operational ruling, RUNLOG 2026-12-01). With no all-empty kind the plan is unchanged apart from that key.
analysis.py cannot load a kind with no rows in any seed, and such a kind affects no criterion: a baseline with < 100
analysed pieces is excluded from the best baseline and S2c, and arms C / CN judge S3c on the unselected pools. The
dropped names appear only in the plan inside report.json; this script prints neither them nor a dir count.

    python3 -I scripts/make_plan.py OUT.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs"
SEEDS = (0, 1, 2)
KINDS = ("ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "random")


def per_seed(fmt: str) -> list[str]:
    return [str(RUNS / fmt.format(s=s)) for s in SEEDS]


def all_empty(dirs: list[str]) -> bool:
    """True only if every dir has a samples/index.jsonl of 0 bytes (a missing index is not empty: analysis refuses it)."""
    idx = [Path(d) / "samples" / "index.jsonl" for d in dirs]
    return all(i.is_file() and i.stat().st_size == 0 for i in idx)


RULING = ("director's operational ruling 2026-12-01 (RUNLOG): a baseline kind empty in all 3 seeds is left out of the "
          "plan; the frozen rules already exclude it from every criterion (best baseline and S2c need >= 100 analysed "
          "pieces; arms C / CN judge S3c on the unselected pools)")


def drop_empty_baselines(p: dict) -> dict:
    p["dropped_empty_baselines"] = {}
    for arm in ("C", "CN"):
        gone = sorted(k for k, ds in p["baselines"][arm].items() if all_empty(ds))
        for k in gone:
            del p["baselines"][arm][k]
        p["dropped_empty_baselines"][arm] = {k: {"n": 0, "ruling": RULING} for k in gone}
    return p


def plan() -> dict:
    p = {"arms": {"A": per_seed("gen/c1750-A-s{s}"), "C": per_seed("sel/c1750-Csel-s{s}"),
                  "CN": per_seed("sel/c1750-CN-s{s}")},
         "baselines": {"A": {k: per_seed(f"baselines/c1750-{k}-s{{s}}") for k in KINDS}
                       | {k: per_seed(f"gen/c1750-{k}-s{{s}}") for k in ("ckpt10", "ckpt30")}},
         "reference": {"C": per_seed("sel/c1750-heldout_sel-s{s}"), "CN": per_seed("sel/c1750-heldout_selN-s{s}")},
         "unselected": {}}
    for arm, tag in (("C", "sel"), ("CN", "selN")):
        p["baselines"][arm] = {k: per_seed(f"sel/c1750-null-{k}-{tag}-s{{s}}") for k in KINDS + ("ckpt10C", "ckpt30C")}
        p["unselected"][arm] = per_seed("gen/c1750-C-s{s}")
        p["unselected"][f"{arm}_null"] = ({k: per_seed(f"null/c1750-null-{k}-s{{s}}") for k in KINDS}
                                          | {k: per_seed(f"gen/c1750-{k}-s{{s}}") for k in ("ckpt10C", "ckpt30C")})
    return p


def all_dirs(p: dict) -> list[str]:
    out = []
    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            out.extend(v)
    walk(p)
    return sorted(set(out))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    pl = drop_empty_baselines(plan())
    Path(sys.argv[1]).write_text(json.dumps(pl, indent=1) + "\n")
    d = all_dirs(pl)
    print(f"{sys.argv[1]}: plan written; missing run dirs now: {sum(not Path(x).is_dir() for x in d)}")
