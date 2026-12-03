"""scripts/write_report.py renders a report.json shaped exactly like analysis.py's (built here by analysis.analyse_arm
on synthetic frames, with fewer permutations), copies it byte for byte and states the dropped-kind ruling. No real
pool, feature or result is read."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def frame(rng, n, retained, seeded=True, side=None):
    d = {k: rng.random(n) for k in retained + ["c_period4"]}
    d.update({"id": [f"p{i}" for i in range(n)], "pass_R": rng.random(n) < 0.8, "pass_N": rng.random(n) < 0.7,
              "is_copy": rng.random(n) < 0.02, "error": [""] * n, "n_voices": rng.integers(1, 7, n),
              "train_seed": rng.integers(0, 3, n) if seeded else [np.nan] * n})
    if side:
        d.update({"side": [side] * n, "named": rng.random(n) < 0.7, "avail": rng.integers(1550, 1751, n),
                  "print_dated": rng.random(n) < 0.5})
    return pd.DataFrame(d)


@pytest.fixture
def tree(tmp_path, monkeypatch):
    from expc import analysis
    monkeypatch.setattr(analysis, "N_PERM", 200)
    monkeypatch.setattr(analysis, "N_BOOT", 50)
    prereg = json.loads((ROOT / "prereg.json").read_text())
    ret = prereg["targets"]["retained"]
    rng = np.random.default_rng(0)
    corpus = pd.concat([frame(rng, 400, ret, False, "c_train"), frame(rng, 120, ret, False, "target")], ignore_index=True)
    kinds = ["ngram3", "ngram4", "ngram5", "shuffle_bars", "shuffle_pitches", "ckpt10C", "ckpt30C"]
    orig = {k: {"mean": 0.5, "ci_lo": 0.4, "ci_hi": 0.6, "n": 200} for k in
            ("c_test|R", "c_test|N", "A|R", "A|N", "C|R", "C|N", "CN|R", "CN|N")}
    arms = {}
    for name in ("A", "C", "CN"):
        bases = {k: frame(rng, 300, ret) for k in kinds}
        bases["ngram3"] = bases["ngram3"].iloc[:0]  # an empty kind that stayed in (one seed non-empty in real life)
        ref = None if name == "A" else frame(rng, 200, ret)
        uns = None if name == "A" else {"arm": frame(rng, 500, ret), "null": {k: frame(rng, 300, ret) for k in kinds}}
        arms[name] = analysis.analyse_arm(name, frame(rng, 300, ret), bases, ref, corpus, ("R", "N"), prereg, uns, orig)
    ruling = "director's operational ruling 2026-12-01 (RUNLOG)"
    plan = {"arms": {"A": ["a0", "a1", "a2"], "C": ["c0", "c1", "c2"], "CN": ["n0", "n1", "n2"]},
            "dropped_empty_baselines": {"C": {"random": {"n": 0, "ruling": ruling}}, "CN": {}}}
    rep = {"label": "Experiment C analysis (frozen protocol)", "S3c_population": "R", "S3c_note": analysis.S3C_NOTE,
           "amendments_sha256": "a" * 64, "prereg_sha256": "b" * 64, "plan": plan, "arms": arms,
           "originality_16beat": orig}
    root = tmp_path / "experiment_c"
    final = root / "runs" / "analysis" / "final"
    final.mkdir(parents=True)
    (final / "report.json").write_text(json.dumps(rep, indent=1, default=float) + "\n")
    (final / "report.md").write_text("# synthetic\n")
    (root / "prereg.json").write_text((ROOT / "prereg.json").read_text())
    for n in ("c1750-Csel-s0", "c1750-null-ngram3-sel-s0", "c1750-null-random-sel-s0", "c1750-null-shuffle_pitches-sel-s0"):
        (root / "runs" / "sel" / n).mkdir(parents=True)
        (root / "runs" / "sel" / n / "selection.json").write_text(json.dumps({"groups": {"0": {"kept": 7}, "1": {"kept": 0}}}))
    spec = importlib.util.spec_from_file_location("write_report_t", ROOT / "scripts" / "write_report.py")
    w = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(w)
    w.ROOT, w.FINAL, w.OUT, w.SEL = root, final, root / "results" / "analysis", root / "runs" / "sel"
    return w, root, rep


def test_renders_every_arm_and_the_ruling(tree, monkeypatch):
    w, root, rep = tree
    monkeypatch.setattr(sys, "argv", ["write_report.py", "--date", "2026-12-01"])
    assert w.main() == 0
    md = (root / "REPORT.md").read_text()
    for name, r in rep["arms"].items():
        assert r["headline"]["verdict"] in md
        for pop in ("R", "N"):
            assert f"population {pop}: {r['populations'][pop]['verdict']}" in md
    assert "arm C: random" in md and "n = 0" in md and "operational ruling" in md
    assert "kept 7" in md and "Traceback" not in md
    pub = (root / "results/analysis/report.json").read_bytes()
    assert pub == (root / "runs/analysis/final/report.json").read_bytes().replace((str(root) + "/").encode(), b"")
    assert b"/home/" not in pub
    assert w.sha(root / "results/analysis/report.json") in md


def test_refuses_a_dev_report(tree, monkeypatch):
    w, root, rep = tree
    rep["label"] = "DEV: not a result"
    (root / "runs/analysis/final/report.json").write_text(json.dumps(rep, default=float))
    monkeypatch.setattr(sys, "argv", ["write_report.py", "--date", "2026-12-01"])
    with pytest.raises(SystemExit):
        w.main()
