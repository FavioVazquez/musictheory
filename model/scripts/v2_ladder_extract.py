"""Path-free extract of the v2 ladder result for the stage-5 report (prereg section 3.3: every rung reported).

    python3 -I model/scripts/v2_ladder_extract.py [CHAIN_DIR] [OUT]
    (defaults: runs/v2-chain, model/results/v2_ladder.json)

Reads only what the chain wrote (director 2026-12-01: "Don't add anything that isn't in those two files"):
  CHAIN_DIR/choice.txt        model/scripts/v2_choice.py's output: one row per rung x budget, one BUDGET line per
                              size, the CHOSEN RECIPE line, the NEEDS_500M line, then a JSON block (size pick)
  CHAIN_DIR/final-recipe.txt  the FINAL RECIPE line written after the pilot gate
  CHAIN_DIR/500m.done         the chain's stamp for the 500M decision step (UTC time it ran)
and writes OUT with the rows, budgets, chosen recipe, NEEDS_500M, the final recipe and each source's sha256. Nothing else
from the sources is copied (the JSON block holds machine paths; it is only cross-checked against the text lines).

Refuses (exit 1, nothing written) when a row or line is missing or malformed, when a rung x budget is duplicated or
absent, or when the JSON block's budgets / needs_500m disagree with the text. Output is deterministic (no timestamps
of its own), so a rerun on the same sources gives the same bytes. Prints one line: the output path and its sha256.

The result is HELD (director 2026-12-01): the numbers stay out of every public export until the stage-5 report opens it.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

SIZES = ("30m", "100m", "250m")
BUDGETS = ("0.5x", "1x", "2x")

ROW = re.compile(
    r"^(?P<size>\d+m) (?P<budget>[\d.]+x) \((?P<tokens>[\d.]+)B tokens\): status (?P<status>\w+), "
    r"best step (?P<best>\d+)/(?P<steps>\d+), abc val BPB (?P<abc>[\d.]+), music_prose (?P<prose>[\d.]+), "
    r"general (?P<general>[\d.]+)$"
)
BUDGET = re.compile(r"^(?P<size>\d+m): BUDGET (?P<budget>[\d.]+x) \(abc val BPB (?P<abc>[\d.]+)\)$")
CHOSEN = re.compile(r"^CHOSEN RECIPE \((?P<why>[^)]*)\): (?P<size>\d+m) at (?P<budget>[\d.]+x) \((?P<run>[A-Za-z0-9._-]+)\)$")
NEEDS = re.compile(r"^NEEDS_500M (?P<ans>yes|no) \((?P<why>[^)]*)\)$")
FINAL = re.compile(r"^FINAL RECIPE: (?P<size>\d+m) at (?P<budget>[\d.]+x) \((?P<why>[^)]*)\)$")
STAMP = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


class Refused(Exception):
    pass


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _mult(budget: str) -> float:
    return float(budget[:-1])


def extract(chain: Path) -> dict:
    choice_p, final_p, stamp_p = chain / "choice.txt", chain / "final-recipe.txt", chain / "500m.done"
    for p in (choice_p, final_p, stamp_p):
        if not p.is_file():
            raise Refused(f"missing source {p.name}")
    text = choice_p.read_text(encoding="utf-8")
    head, brace, tail = text.partition("\n{")
    if not brace:
        raise Refused("choice.txt: no JSON block after the text lines")
    block = json.loads("{" + tail)
    lines = [ln for ln in head.splitlines() if ln.strip()]

    rows: dict[tuple[str, str], dict] = {}
    budget_of: dict[str, dict] = {}
    chosen = needs = None
    for ln in lines:
        if m := ROW.match(ln):
            key = (m["size"], m["budget"])
            if key in rows:
                raise Refused(f"choice.txt: duplicate row {key[0]} {key[1]}")
            rows[key] = {
                "size": m["size"], "budget": m["budget"], "tokens_billion": float(m["tokens"]),
                "status": m["status"], "best_step": int(m["best"]), "steps": int(m["steps"]),
                "val_bpb": {"abc": float(m["abc"]), "music_prose": float(m["prose"]), "general": float(m["general"])},
            }
        elif m := BUDGET.match(ln):
            budget_of[m["size"]] = {"budget": m["budget"], "abc_val_bpb": float(m["abc"])}
        elif m := CHOSEN.match(ln):
            chosen = {"size": m["size"], "budget": m["budget"], "run": m["run"], "rule": m["why"]}
        elif m := NEEDS.match(ln):
            needs = {"answer": m["ans"], "basis": m["why"]}
        else:
            raise Refused("choice.txt: a text line matches no known form")

    want = {(s, b) for s in SIZES for b in BUDGETS}
    if set(rows) != want:
        raise Refused(f"choice.txt: rows {len(rows)}, want the {len(want)} rung x budget rows of {SIZES} x {BUDGETS}")
    if set(budget_of) != set(SIZES):
        raise Refused("choice.txt: a BUDGET line is missing")
    if chosen is None or needs is None:
        raise Refused("choice.txt: CHOSEN RECIPE or NEEDS_500M line missing")
    for s, b in budget_of.items():
        if rows[(s, b["budget"])]["val_bpb"]["abc"] != b["abc_val_bpb"]:
            raise Refused(f"choice.txt: {s} BUDGET line disagrees with its row")
    jb = block.get("budgets") or {}
    if {k: float(v) for k, v in jb.items()} != {s: _mult(b["budget"]) for s, b in budget_of.items()}:
        raise Refused("choice.txt: JSON budgets disagree with the BUDGET lines")
    if block.get("needs_500m") is not (needs["answer"] == "yes"):
        raise Refused("choice.txt: JSON needs_500m disagrees with the NEEDS_500M line")

    flines = [ln for ln in final_p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if len(flines) != 1 or not (fm := FINAL.match(flines[0])):
        raise Refused("final-recipe.txt: not one FINAL RECIPE line")
    stamp = stamp_p.read_text(encoding="utf-8").strip()
    if not STAMP.match(stamp):
        raise Refused("500m.done: not a 'YYYY-MM-DD HH:MM:SS' stamp")

    return {
        "what": "v2 ladder result (prereg section 3.3) and the chosen recipe, extracted from the chain's own files",
        "release": "HELD until the v2 stage-5 report opens it (director 2026-12-01); not for any public export before",
        "generated_by": "model/scripts/v2_ladder_extract.py",
        "rows": [rows[(s, b)] for s in SIZES for b in BUDGETS],
        "budget_per_size": {s: budget_of[s] for s in SIZES},
        "chosen_recipe": chosen,
        "needs_500m": {**needs, "decided_utc": stamp},
        "final_recipe": {"size": fm["size"], "budget": fm["budget"], "note": fm["why"]},
        "sources": {
            "runs/v2-chain/choice.txt": _sha(choice_p),
            "runs/v2-chain/final-recipe.txt": _sha(final_p),
            "runs/v2-chain/500m.done": _sha(stamp_p),
        },
    }


def main(argv: list[str]) -> int:
    chain = Path(argv[0]) if argv else Path("runs/v2-chain")
    out = Path(argv[1]) if len(argv) > 1 else Path("model/results/v2_ladder.json")
    try:
        doc = extract(chain)
    except Refused as e:
        print(f"refused: {e}")
        return 1
    data = (json.dumps(doc, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    banned = ("/ho" + "me/", "work" + "trees", "lane" + "-", "busy" + "-brattain")  # parts: test_shipped_names
    if any(w in data.decode() for w in banned):
        print("refused: output would contain a machine path")
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(out)
    print(f"wrote {out} sha256 {hashlib.sha256(data).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
