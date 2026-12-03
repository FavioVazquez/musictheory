"""C generation pools carry the unseen mark (director, 2026-11-25): every sample file starts with
"%unseen v2-prereg-0.6 <pool>" and its index rows have "unseen": true. The mark is an operational guard only:
selection, analysis and the NLL reader must give exactly what the same pool without the mark gives, and select_c's
output must keep the mark."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
VAL = ROOT / "data/build/c1750-v1/c1750/val.jsonl"
GEN = ROOT / "scripts/c1750_gen.sh"

from expc.pools import UNSEEN_MARK, is_marked, iter_pool, raw_text, strip_unseen_mark  # noqa: E402

pytestmark = pytest.mark.skipif(not VAL.exists(), reason="derived build not written")


def _pool(base: Path, name: str, n=30, bad_every=5, marked=False) -> tuple[str, str, str]:
    """A pool of real c_val pieces, as mt-sample writes it (with --unseen when marked)."""
    sdir = base / name / "samples"
    sdir.mkdir(parents=True)
    recs = [json.loads(l) for l in open(VAL)][:n]
    with open(sdir / "index.jsonl", "w") as idx, open(base / f"{name}-nll.jsonl", "w") as nf:
        for i, r in enumerate(recs):
            sid = f"s{i:03d}"
            row = {"sample_id": sid, "train_seed": 0, "arm": "C"}
            if marked:
                row["unseen"] = True
            idx.write(json.dumps(row) + "\n")
            (sdir / f"{sid}.abc").write_text((f"{UNSEEN_MARK} {name}\n" if marked else "") + r["abc"])
            nf.write(json.dumps({"sample_id": sid, "nll": 1.0 if i % bad_every else 9.0}) + "\n")
    val = base / f"{name}-val_nll.jsonl"
    with open(val, "w") as vf:
        for i, l in enumerate(open(VAL)):
            vf.write(json.dumps({"id": json.loads(l)["id"], "nll": 1.0 + i / 100}) + "\n")
    return str(base / name), str(base / f"{name}-nll.jsonl"), str(val)


def test_strip_unseen_mark():
    assert strip_unseen_mark(f"{UNSEEN_MARK} c1750-A-s0\nX:1\nK:C\n") == "X:1\nK:C\n"
    assert strip_unseen_mark("X:1\nK:C\n") == "X:1\nK:C\n"
    assert strip_unseen_mark(f"{UNSEEN_MARK} c1750-A-s0") == ""
    assert strip_unseen_mark("%unseen-other x\nX:1\n") == "%unseen-other x\nX:1\n"  # only the exact mark
    assert strip_unseen_mark(None) is None
    assert is_marked(f"{UNSEEN_MARK} p\nX:1\n") and not is_marked("X:1\n")


def test_mark_matches_the_vendored_sampler():
    code = ("import sys; sys.path.insert(0, sys.argv[1]); from mtmodel.sample import UNSEEN_MARK; print(UNSEEN_MARK)")
    out = subprocess.run([sys.executable, "-I", "-c", code, str(ROOT / "vendor/model/src")], capture_output=True,
                         text=True, check=True).stdout.strip()
    assert out == UNSEEN_MARK


def test_every_generation_is_sampled_unseen():
    r = subprocess.run(["bash", str(GEN), "generate", "30m", "1", "0", "1", "2"], capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "DRY_RUN": "1", "HOME": str(ROOT)})
    cmds = [l for l in r.stdout.splitlines() if "mtmodel.sample" in l]
    assert r.returncode == 0, r.stderr
    assert len(cmds) == 3 * (1 + 4 + 2 + 8) and all(" --unseen " in c for c in cmds)


def test_iter_pool_strips_the_mark_and_keeps_the_file(tmp_path):
    plain, _, _ = _pool(tmp_path, "plain")
    marked, _, _ = _pool(tmp_path, "c1750-C-s0", marked=True)
    a, b = list(iter_pool(plain)), list(iter_pool(marked))
    assert [i.id for i in a] == [i.id for i in b] and [i.abc for i in a] == [i.abc for i in b]
    assert all(i.meta.get("unseen") is True for i in b)
    assert all(raw_text(i).startswith(f"{UNSEEN_MARK} c1750-C-s0\n") for i in b)


def test_eval_parser_reads_marked_text_the_same(tmp_path):
    """Belt and braces: even unstripped, eval's ABC parser skips the mark (an ABC comment line)."""
    from mteval.piece import parse_abc
    for l in list(open(VAL))[:20]:
        abc = json.loads(l)["abc"]
        p, q = parse_abc(abc), parse_abc(f"{UNSEEN_MARK} c1750-A-s0\n" + abc)
        assert (p.end, len(p.bars), p.parse_errors, p.bar_errors) == (q.end, len(q.bars), q.parse_errors, q.bar_errors)
        assert {v: [(e.onset, e.dur, e.midis, e.tie_in) for e in evs] for v, evs in p.voices.items()} == \
               {v: [(e.onset, e.dur, e.midis, e.tie_in) for e in evs] for v, evs in q.voices.items()}


def test_select_c_same_selection_and_keeps_the_mark(tmp_path, monkeypatch):
    from expc import select_c
    monkeypatch.setattr(select_c, "check_frozen", lambda *a, **k: (True, "", {}))
    out = {}
    for name, marked in (("plain", False), ("c1750-C-s0", True)):
        pool, nll, val = _pool(tmp_path, name, marked=marked)
        s = select_c.select(pool, nll, val, "R", str(tmp_path / f"out-{name}"), keep=5)
        rows = [json.loads(l) for l in open(tmp_path / f"out-{name}" / "samples" / "index.jsonl")]
        out[name] = (s["groups"], [(r["sample_id"], r["novelty"]) for r in rows], rows)
    assert out["plain"][0] == out["c1750-C-s0"][0] and out["plain"][1] == out["c1750-C-s0"][1]
    rows = out["c1750-C-s0"][2]
    assert rows and all(r["unseen"] is True for r in rows)
    sdir = tmp_path / "out-c1750-C-s0" / "samples"
    for r in rows:
        assert (sdir / f"{r['sample_id']}.abc").read_text().startswith(f"{UNSEEN_MARK} c1750-C-s0\n")


def test_analysis_features_identical_on_marked_pool(tmp_path, monkeypatch):
    import pandas as pd
    from expc import analysis
    from mteval.copying import CopyIndex
    from mteval.piece import parse_abc
    monkeypatch.setattr(analysis, "cache_dir", lambda dev: tmp_path / "cache")
    plain, _, _ = _pool(tmp_path, "plain", n=12)
    marked, _, _ = _pool(tmp_path, "c1750-A-s0", n=12, marked=True)
    texts = [json.loads(l)["abc"] for l in list(open(VAL))[:6]]  # half the pieces are their own copies
    monkeypatch.setitem(analysis._CTX, "index", CopyIndex.build((f"t{i}", parse_abc(t)) for i, t in enumerate(texts)))
    a = analysis.features_for_run(plain, 2, dev=True).drop(columns=["run"])
    b = analysis.features_for_run(marked, 2, dev=True).drop(columns=["run"])
    assert (a["error"].fillna("") == "").all() and (a["copy_bars"] > 0).sum() >= 6
    pd.testing.assert_frame_equal(a, b)


def test_vendored_scorer_never_scores_the_mark(tmp_path):
    plain, _, _ = _pool(tmp_path, "plain", n=5)
    marked, _, _ = _pool(tmp_path, "c1750-A-s0", n=5, marked=True)
    code = ("import sys, json; sys.path.insert(0, sys.argv[1]); from mtmodel.score import read_items; "
            "print(json.dumps([[i['id'], i['text'], i['mode']] for i in read_items(sys.argv[2])]))")
    got = [json.loads(subprocess.run([sys.executable, "-I", "-c", code, str(ROOT / "vendor/model/src"), p],
                                     capture_output=True, text=True, check=True).stdout) for p in (plain, marked)]
    assert got[0] == got[1] and not any(UNSEEN_MARK in t for _, t, _ in got[1])
