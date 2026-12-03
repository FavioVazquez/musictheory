"""model/scripts/v2_ladder_extract.py: path-free extract of the v2 ladder (director 2026-12-01). Fixtures use made-up
numbers in the chain's own line formats; the committed model/results/v2_ladder.json is checked against the real chain
files by sha256 only, so a failure never prints a held number."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

MODEL = Path(__file__).resolve().parents[1]
REPO = MODEL.parent
spec = importlib.util.spec_from_file_location("v2_ladder_extract", MODEL / "scripts" / "v2_ladder_extract.py")
lx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lx)

BAD_WORDS = ("/ho" + "me/", "work" + "trees", "lane" + "-", "busy" + "-brattain")


def _rows():
    out, k = [], 0
    for s in ("30m", "100m", "250m"):
        for b in ("0.5x", "1x", "2x"):
            k += 1
            out.append(f"{s} {b} (1.{k}0B tokens): status complete, best step {100 * k}/{100 * k + 7}, "
                       f"abc val BPB 0.{k}111, music_prose 1.{k}222, general 1.{k}333")
        out.append(f"{s}: BUDGET 1x (abc val BPB 0.{k - 1}111)")
    return out


def _write(d: Path, rows=None, block=None, final="FINAL RECIPE: 100m at 1x (pilot gate passed at 1x; no remedy)",
           stamp="2026-01-02 03:04:05"):
    d.mkdir(parents=True, exist_ok=True)
    rows = _rows() if rows is None else rows
    block = {"size_pick": {"run": "/ho" + "me/x/" + "work" + "trees/y/runs/z"}, "needs_500m": False,
             "budgets": {"30m": 1, "100m": 1, "250m": 1}} if block is None else block
    text = "\n".join(rows + ["CHOSEN RECIPE (v2 plan section 2): 100m at 1x (v2ladder-x-100m-cool1x)",
                             "NEEDS_500M no (250m vs 100m at their chosen budgets)"]) + "\n" + json.dumps(block, indent=1) + "\n"
    (d / "choice.txt").write_text(text, encoding="utf-8")
    (d / "final-recipe.txt").write_text(final + "\n", encoding="utf-8")
    (d / "500m.done").write_text(stamp + "\n", encoding="utf-8")
    return d


def test_extract_has_every_row_the_decisions_and_source_shas_and_no_machine_path(tmp_path):
    d = _write(tmp_path / "chain")
    out = tmp_path / "out.json"
    assert lx.main([str(d), str(out)]) == 0
    raw = out.read_text(encoding="utf-8")
    assert not [w for w in BAD_WORDS if w in raw]
    doc = json.loads(raw)
    assert [(r["size"], r["budget"]) for r in doc["rows"]] == [(s, b) for s in ("30m", "100m", "250m")
                                                               for b in ("0.5x", "1x", "2x")]
    r = doc["rows"][4]
    assert r == {"size": "100m", "budget": "1x", "tokens_billion": 1.5, "status": "complete", "best_step": 500,
                 "steps": 507, "val_bpb": {"abc": 0.5111, "music_prose": 1.5222, "general": 1.5333}}
    assert doc["budget_per_size"]["100m"] == {"budget": "1x", "abc_val_bpb": 0.5111}
    assert doc["chosen_recipe"] == {"size": "100m", "budget": "1x", "run": "v2ladder-x-100m-cool1x",
                                    "rule": "v2 plan section 2"}
    assert doc["needs_500m"] == {"answer": "no", "basis": "250m vs 100m at their chosen budgets",
                                 "decided_utc": "2026-01-02 03:04:05"}
    assert doc["final_recipe"] == {"size": "100m", "budget": "1x", "note": "pilot gate passed at 1x; no remedy"}
    for name in ("choice.txt", "final-recipe.txt", "500m.done"):
        assert doc["sources"][f"runs/v2-chain/{name}"] == hashlib.sha256((d / name).read_bytes()).hexdigest()
    assert "HELD" in doc["release"]
    # deterministic: same sources, same bytes
    out2 = tmp_path / "out2.json"
    assert lx.main([str(d), str(out2)]) == 0 and out2.read_bytes() == out.read_bytes()


@pytest.mark.parametrize("case", ["missing_row", "duplicate_row", "json_budget", "json_needs", "final", "stamp",
                                  "stray_line"])
def test_extract_refuses_and_writes_nothing(tmp_path, case, capsys):
    rows = _rows()
    kw = {}
    if case == "missing_row":
        rows = [r for r in rows if not r.startswith("250m 2x")]
    elif case == "duplicate_row":
        rows = rows[:1] + rows
    elif case == "json_budget":
        kw["block"] = {"needs_500m": False, "budgets": {"30m": 2, "100m": 1, "250m": 1}}
    elif case == "json_needs":
        kw["block"] = {"needs_500m": True, "budgets": {"30m": 1, "100m": 1, "250m": 1}}
    elif case == "final":
        kw["final"] = "FINAL: something else"
    elif case == "stamp":
        kw["stamp"] = "yesterday"
    elif case == "stray_line":
        rows = rows + ["an unexpected line"]
    d = _write(tmp_path / "chain", rows=rows, **kw)
    out = tmp_path / "out.json"
    assert lx.main([str(d), str(out)]) == 1
    assert capsys.readouterr().out.startswith("refused:")
    assert not out.exists()


def test_committed_extract_matches_the_chain_files():
    committed = REPO / "model" / "results" / "v2_ladder.json"
    chain = REPO / "runs" / "v2-chain"
    if not (chain / "choice.txt").is_file():
        pytest.skip("runs/v2-chain is not in this checkout (git-ignored; the model lane's worktree has it)")
    fresh = (json.dumps(lx.extract(chain), indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    assert committed.is_file(), "model/results/v2_ladder.json is not committed"
    assert hashlib.sha256(committed.read_bytes()).hexdigest() == hashlib.sha256(fresh).hexdigest(), \
        "committed v2_ladder.json differs from a fresh extract of runs/v2-chain (rerun the script)"
