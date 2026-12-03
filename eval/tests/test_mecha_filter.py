"""mtcoh.selection and mtcoh.mecha_filter: the detector-free v3 mechanism (a) filter (12.2 step 2)."""

import hashlib
import json
import subprocess
import sys

import pytest

from mtcoh import mecha_filter as mf
from mtcoh.selection import melody, top_stepwise
from mteval.piece import parse_abc

HEAD = "X:1\nM:4/4\nL:1/4\nK:C\n"
STEP = HEAD + "C D E F|G A B c|c B A G|F E D C|\n" * 2          # stepwise melody, regular bars
LEAP = HEAD + "C G c G|C c G C|C G c G|C c G C|\n" * 2          # mostly leaps
BAD = HEAD + "C D E|F G A B c d|C|\n"                            # bars of the wrong length
# a varied stepwise melody (the copy rule needs >= 5 distinct interval/IOI tokens, mteval.copying.MIN_DISTINCT)
STEP_B = ("X:1\nM:4/4\nL:1/8\nK:C\n" + "|".join(["CDEF GFED", "EFGA BAGF", "GABc dcBA", "cdef edcB", "BcdB AGFG",
                                                   "ABcA GFED", "DEFD EFGA", "GFED CDEC"] * 2) + "|\n")
TWO = HEAD + "V:1\nV:2\n" + "".join(f"[V:1]{b}|[V:2]C,4|\n" for b in ("C D E F", "G A B c", "c B A G", "F E D C") * 2)


def _gate_stepwise(a):
    """The gate's definition (eval branch mtgate.floors.top_stepwise, not on main): the share of consecutive
    Analysis.melody intervals of <= 2 semitones; NaN with fewer than 2 melody notes."""
    mel = a.melody
    if len(mel) < 2:
        return float("nan")
    iv = [abs(mel[i + 1].midi - mel[i].midi) for i in range(len(mel) - 1)]
    return sum(x <= 2 for x in iv) / len(iv)


def test_melody_and_stepwise_equal_the_gate_definition():
    from mteval.theory import Analysis

    for t in (STEP, LEAP, BAD, TWO, STEP_B, HEAD + "C|\n"):
        p = parse_abc(t)
        a, b = _gate_stepwise(Analysis(p)), top_stepwise(p)
        assert (a != a and b != b) or a == b, t
        assert [(n.onset, n.midi) for n in melody(p)] == [(n.onset, n.midi) for n in Analysis(p).melody]


def test_filter_is_detector_free():
    code = "import sys, mtcoh.mecha_filter; print('\\n'.join(sorted(sys.modules)))"
    loaded = subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True).stdout.split()
    banned = ("mtgate", "mteval.features", "mteval.theory", "mteval.classifier", "mteval.report", "mteval.stats",
              "mteval.arm_e", "mteval.extract", "mteval.trend", "mteval.baserates", "mtjudge", "expc.targets",
              "expc.analysis")
    assert not [m for m in loaded if m.startswith(banned)]


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _round(tmp_path, pool, val_nll=None, train=None):
    """A fake build (c1750/train + val) and one round dir. pool: [(sample_id, abc, nll)]."""
    from mteval.baselines import write_run

    b = tmp_path / "build"
    (b / "c1750").mkdir(parents=True)
    train = train or [{"id": "t1", "abc": LEAP}, {"id": "t2", "abc": TWO}]
    val = [{"id": "v1", "abc": STEP}, {"id": "v2", "abc": STEP}]
    files = {}
    for name, rows in (("train", train), ("val", val)):
        p = b / "c1750" / f"{name}.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rows))
        files[f"c1750/{name}.jsonl"] = {"sha256": _sha(p)}
    (b / "manifest.json").write_text(json.dumps({"files": files}))
    rd = tmp_path / "round"
    write_run(str(rd / "pool"), "Ma", [t for _, t, _ in pool], 0, {"unseen": True})
    # write_run names samples Ma_00000...; map the given ids in order
    ids = [f"Ma_{i:05d}" for i in range(len(pool))]
    (rd / "c0_nll.jsonl").write_text("".join(json.dumps({"sample_id": i, "nll_per_token": n, "tokens": 10}) + "\n"
                                             for i, (_, _, n) in zip(ids, pool)))
    (rd / "val_c0_nll.jsonl").write_text("".join(json.dumps({"id": v, "nll_per_token": x, "tokens": 10}) + "\n"
                                                 for v, x in (val_nll or {"v1": 1.0, "v2": 2.0}).items()))
    inputs = {"pool_manifest_sha256": mf.pool_manifest_sha256(str(rd / "pool")),
              "c0_nll_sha256": _sha(rd / "c0_nll.jsonl"), "val_c0_nll_sha256": _sha(rd / "val_c0_nll.jsonl"),
              "c_train_sha256": files["c1750/train.jsonl"]["sha256"], "build_manifest_sha256": _sha(b / "manifest.json")}
    (rd / "inputs.json").write_text(json.dumps(inputs))
    return rd, b, ids, files


def _numbers(tmp_path, monkeypatch, files, bound=(1, 1)):
    p = tmp_path / "selection_numbers.json"
    p.write_text(json.dumps({"voice_bound": list(bound), "inputs": {"c1750/train.jsonl": files["c1750/train.jsonl"]["sha256"]}}))
    monkeypatch.setattr(mf, "SELECTION_NUMBERS", p)


def test_filter_reasons_order_and_record(tmp_path, monkeypatch):
    pool = [("ok", STEP, 1.5), ("floor", LEAP, 1.0), ("copy", STEP_B, 1.0), ("nll", STEP, 9.0), ("voices", TWO, 1.0)]
    rd, b, ids, files = _round(tmp_path, pool, train=[{"id": "t1", "abc": STEP_B}])
    _numbers(tmp_path, monkeypatch, files)
    rec = mf.run_filter(str(rd), str(b), workers=1, check_commit=False)
    assert rec["survivors"] == [ids[0]] and rec["n_pool"] == 5
    assert rec["rejected_ids"] == {"floor": [ids[1]], "copy": [ids[2]], "c0_nll": [ids[3]], "voices": [ids[4]]}
    assert rec["val_p90"] == pytest.approx(1.9) and rec["thresholds"]["voice_bound"] == [1, 1]
    assert rec["thresholds"]["pitch"] == {"pf_top_stepwise": pytest.approx(0.536430166211858)}
    assert rec["selection_record_sha256"] == _sha(mf.SELECTION_RECORD)
    assert rec["voice_bound_sha256"] == rec["selection_numbers_sha256"] == _sha(mf.SELECTION_NUMBERS)
    assert sorted(rec["survivors"] + [i for v in rec["rejected_ids"].values() for i in v]) == sorted(ids)


def test_filter_refusals(tmp_path, monkeypatch):
    rd, b, ids, files = _round(tmp_path, [("ok", STEP, 1.0)])
    _numbers(tmp_path, monkeypatch, files)
    mf.run_filter(str(rd), str(b), workers=1, check_commit=False)
    abc = next((rd / "pool" / "samples").glob("*.abc"))
    abc.write_text(STEP + "C|\n")  # one ABC edited: the pool hash no longer matches
    with pytest.raises(mf.Refused, match="inputs.json"):
        mf.run_filter(str(rd), str(b), workers=1, check_commit=False)
    rd2, b2, _, files2 = _round(tmp_path / "x", [("ok", STEP, 1.0)], val_nll={"v1": 1.0})
    _numbers(tmp_path / "x", monkeypatch, files2)
    with pytest.raises(mf.Refused, match="c_val"):
        mf.run_filter(str(rd2), str(b2), workers=1, check_commit=False)


def test_filter_refuses_unmarked_pools(tmp_path, monkeypatch):
    rd, b, ids, files = _round(tmp_path, [("ok", STEP, 1.0)])
    _numbers(tmp_path, monkeypatch, files)
    idx = rd / "pool" / "samples" / "index.jsonl"
    idx.write_text(idx.read_text().replace('"unseen": true', '"unseen": false'))
    inputs = json.loads((rd / "inputs.json").read_text())
    inputs["pool_manifest_sha256"] = mf.pool_manifest_sha256(str(rd / "pool"))
    (rd / "inputs.json").write_text(json.dumps(inputs))
    with pytest.raises(mf.Refused, match="unseen"):
        mf.run_filter(str(rd), str(b), workers=1, check_commit=False)


def test_selection_numbers_file_matches_its_rule():
    rec = json.load(open(mf.SELECTION_NUMBERS))
    assert rec["voice_bound"] == [1, 10] and rec["inputs"]["build_manifest_sha256"].startswith("6caf2bb0")
