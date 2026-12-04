"""mtcoh.mecha_filter_b: the mechanism (a) filter in B mode (12.2 step 2, "B mode"; F2 leakage audit M2, 2026-12-04)."""

import hashlib
import json
import math
import subprocess
import sys

import pytest

from mtcoh import mecha_filter as mf
from mtcoh import mecha_filter_b as mfb
from mteval.piece import parse_abc

from test_mecha_filter import STEP, STEP_B, TWO, _numbers, _round, _sha

# STEP_B's retrograde: stepwise, all eighths, and no >= 4-bar span shared with STEP_B (checked below)
STEP_C = ("X:1\nM:4/4\nL:1/8\nK:C\n" + "|".join(["CECD EFGA", "GFED CDEC", "DEFD EFGA", "AGFG BcdB", "BcdB AGFG",
                                                   "edcB cdef", "ABcd cBAG", "FGAB AGFE"] * 2) + "|\n")
A7_PIN = "a0e35954d9ce758efba49e5668747c6aa033467fca6ec908beef2e1e383c4cc2"


def _b_round(tmp_path, monkeypatch, pool, g0_val_nll=None):
    """c_train with years: t1, t2 (g0_train), v1 (g0_val) dated <= 1599, n1 a window t+1 record (1610) whose ABC a
    pool sample copies. The build's c1750/val.jsonl is deleted, so any read of c_val fails."""
    train = [{"id": "t1", "abc": STEP_B, mfb.YEAR_KEY: 1590}, {"id": "t2", "abc": TWO, mfb.YEAR_KEY: 1595},
             {"id": "v1", "abc": STEP, mfb.YEAR_KEY: 1580}, {"id": "n1", "abc": STEP_C, mfb.YEAR_KEY: 1610}]
    rd, b, ids, files = _round(tmp_path, pool, train=train)
    _numbers(tmp_path, monkeypatch, files, bound=(1, 1))
    (b / "c1750" / "val.jsonl").unlink()
    sd = tmp_path / "split"
    (sd / "t0").mkdir(parents=True)
    by = {r["id"]: json.dumps(r) + "\n" for r in train}
    (sd / "t0" / "g0_train.jsonl").write_text(by["t1"] + by["t2"])
    (sd / "t0" / "g0_val.jsonl").write_text(by["v1"])
    rows = [{"t": "1550-1599", "g0_train_sha256": _sha(sd / "t0" / "g0_train.jsonl"),
             "g0_val_sha256": _sha(sd / "t0" / "g0_val.jsonl")},
            {"t": "1650-1699"}, {"t": "1650-1699"}]  # row 1 deliberately mislabelled
    (sd / "splits.json").write_text(json.dumps({"transitions": rows}))
    st = tmp_path / "stamp.json"
    st.write_text(json.dumps({"splits_sha256": _sha(sd / "splits.json"), "build_manifest_sha256": _sha(b / "manifest.json")}))
    (rd / "val_c0_nll.jsonl").write_text("".join(json.dumps({"id": k, "nll_per_token": x}) + "\n"
                                                 for k, x in (g0_val_nll or {"v1": 2.0}).items()))
    _b_inputs(rd, sd, st)
    return rd, b, ids, sd, st


def _b_inputs(rd, sd, st):
    inputs = json.loads((rd / "inputs.json").read_text())
    inputs.update(val_c0_nll_sha256=_sha(rd / "val_c0_nll.jsonl"), g0_train_sha256=_sha(sd / "t0" / "g0_train.jsonl"),
                  g0_val_sha256=_sha(sd / "t0" / "g0_val.jsonl"), btune_splits_sha256=_sha(sd / "splits.json"),
                  btune_stamp_sha256=_sha(st), window=0)
    (rd / "inputs.json").write_text(json.dumps(inputs))


def _run(rd, b, sd, st, window=0):
    return mfb.run_filter_b(str(rd), str(b), str(sd), window, str(st), workers=1, check_commit=False)


def test_arms_filter_stays_byte_identical_under_a7():
    assert hashlib.sha256(open(mf.__file__, "rb").read()).hexdigest() == A7_PIN


def test_b_filter_is_detector_free_and_never_loads_pandas():
    code = "import sys, mtcoh.mecha_filter_b, mtselect.select; print('\\n'.join(sorted(sys.modules)))"
    loaded = subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True).stdout.split()
    banned = ("mtgate", "mteval.features", "mteval.theory", "mteval.classifier", "mteval.report", "mteval.stats",
              "mteval.arm_e", "mteval.extract", "mteval.trend", "mteval.baserates", "mtjudge", "expc.targets",
              "expc.analysis", "pandas")
    assert not [m for m in loaded if m.startswith(banned)]


def test_b_mode_val_slice_copy_index_voice_bound_and_no_c_val(tmp_path, monkeypatch):
    from mteval.copying import CopyIndex, longest_copy

    # preconditions: the pool's "next" sample copies n1 (t+1) and nothing in window t; "old" copies t1
    assert longest_copy(parse_abc(STEP_C), CopyIndex.build([("n1", parse_abc(STEP_C))])).longest_bars >= 4
    idx_t = CopyIndex.build([(i, parse_abc(a)) for i, a in (("t1", STEP_B), ("t2", TWO), ("v1", STEP))])
    assert longest_copy(parse_abc(STEP_C), idx_t).longest_bars < 4
    pool = [("ok", STEP, 1.0), ("next", STEP_C, 1.0), ("old", STEP_B, 1.0), ("nll", STEP, 3.0)]
    rd, b, ids, sd, st = _b_round(tmp_path, monkeypatch, pool)
    opened = []
    real_open = open
    monkeypatch.setattr("builtins.open", lambda f, *a, **k: (opened.append(str(f)), real_open(f, *a, **k))[1])
    rec = _run(rd, b, sd, st)
    monkeypatch.setattr("builtins.open", real_open)
    # no c_val piece read: the build's val.jsonl was never opened (and is gone)
    assert not [f for f in opened if f.endswith("c1750/val.jsonl")]
    # the t+1 record is not in the copy index: its copy survives; window t's copy is rejected
    assert rec["survivors"] == [ids[0], ids[1]] and rec["rejected_ids"]["copy"] == [ids[2]]
    assert rec["rejected_ids"]["c0_nll"] == [ids[3]] and rec["val_p90"] == 2.0  # the g0_val NLLs only
    assert rec["btune"]["copy_index_n"] == 3
    assert rec["btune"]["copy_index_ids_sha256"] == hashlib.sha256(b"t1\nt2\nv1").hexdigest()
    # the voice bound is recomputed on g0_train (1 and 2 voices), not the frozen all-c_train file's [1, 1]
    assert rec["thresholds"]["voice_bound"] == [1, 2] and rec["voice_bound_sha256"] == _sha(sd / "t0" / "g0_train.jsonl")
    assert rec["mode"] == "B" and rec["base_filter_sha256"] == A7_PIN
    assert rec["thresholds"]["pitch"] == {"pf_top_stepwise": 0.536430166211858}
    # the record carries every field the model lane's check_survivors requires
    for k in ("filter", "filter_sha256", "eval_commit", "inputs", "val_p90", "thresholds", "selection_record_sha256",
              "survivors", "rejected", "rejected_ids", "n_pool"):
        assert k in rec


def test_b_mode_refusals(tmp_path, monkeypatch):
    rd, b, ids, sd, st = _b_round(tmp_path, monkeypatch, [("ok", STEP, 1.0)])
    _run(rd, b, sd, st)
    with pytest.raises(mf.Refused, match="window must be"):
        _run(rd, b, sd, st, window=3)
    with pytest.raises(mf.Refused, match="transition 1"):
        _run(rd, b, sd, st, window=1)
    with pytest.raises(mf.Refused, match="not inside the repository"):
        mfb.stamp_on_main(st)
    with pytest.raises(SystemExit):  # no run-time voice-bound option
        mfb.main(["filter", "--round-dir", str(rd), "--build-dir", str(b), "--btune-split", str(sd), "--window", "0",
                  "--btune-stamp", str(st), "--voice-bound", "c_train", "--out", str(tmp_path / "o.json")])
    # a t+1 record smuggled into g0_train, every sha re-made to match: the re-derivation refuses it
    tr = sd / "t0" / "g0_train.jsonl"
    good = tr.read_text()
    n1 = [ln for ln in (b / "c1750" / "train.jsonl").read_text().splitlines(keepends=True) if '"n1"' in ln][0]

    def restamp():
        s = json.loads((sd / "splits.json").read_text())
        s["transitions"][0].update(g0_train_sha256=_sha(tr), g0_val_sha256=_sha(sd / "t0" / "g0_val.jsonl"))
        (sd / "splits.json").write_text(json.dumps(s))
        st.write_text(json.dumps({"splits_sha256": _sha(sd / "splits.json"),
                                  "build_manifest_sha256": _sha(b / "manifest.json")}))
        _b_inputs(rd, sd, st)
    tr.write_text(good + n1)
    restamp()
    with pytest.raises(mf.Refused, match="1 extra"):
        _run(rd, b, sd, st)
    # a record edited (same id, other ABC): refused
    tr.write_text(good.replace(json.dumps(STEP_B)[1:-1], json.dumps(STEP)[1:-1], 1))
    restamp()
    with pytest.raises(mf.Refused, match="differs from its c_train record"):
        _run(rd, b, sd, st)
    tr.write_text(good)
    restamp()
    _run(rd, b, sd, st)
    # a split file changed after the stamp
    tr.write_text(good + "\n")
    with pytest.raises(mf.Refused, match="not the g0_train"):
        _run(rd, b, sd, st)
    tr.write_text(good)
    # splits.json changed after the stamp
    s = (sd / "splits.json").read_text()
    (sd / "splits.json").write_text(s + " ")
    with pytest.raises(mf.Refused, match="btune stamp checked"):
        _run(rd, b, sd, st)
    (sd / "splits.json").write_text(s)
    # inputs.json without the B keys
    inputs = json.loads((rd / "inputs.json").read_text())
    (rd / "inputs.json").write_text(json.dumps({k: v for k, v in inputs.items() if not k.startswith("g0_")}))
    with pytest.raises(mf.Refused, match="g0_train_sha256"):
        _run(rd, b, sd, st)
    _b_inputs(rd, sd, st)
    # C_0's val NLLs over other ids than g0_val's (e.g. c_val's): refused
    (rd / "val_c0_nll.jsonl").write_text("".join(json.dumps({"id": k, "nll_per_token": 1.0}) + "\n" for k in ("v1x", "v2")))
    _b_inputs(rd, sd, st)
    with pytest.raises(mf.Refused, match="g0_val records"):
        _run(rd, b, sd, st)


@pytest.mark.parametrize("mode", ["arm", "B"])
def test_filters_read_exact_values_guard_survives(tmp_path, monkeypatch, mode):
    """F2 fact-check (2026-12-04): the selection floor reads the exact values, never a 10-digit to_json round trip (the
    cache bug that moved one c_train piece at guard_distinct). Both filters compute every measure in memory from the
    ABC; the frozen threshold comes from floors_selection.json, written by json as the float's repr. A value equal to
    the frozen guard survives; one ulp below fails the floor."""
    thr = json.load(open(mf.SELECTION_RECORD))["floors"]["pf_top_stepwise"]["threshold_p5_val"]
    assert thr == 0.536430166211858 and float(f"{thr:.10g}") != thr  # a 10-digit route would move it
    pool = [("at", STEP, 1.0), ("below", STEP, 1.0)]
    seen = []

    def fake(p):  # the pool's two pieces in pool order: exactly the guard, then one ulp below it
        seen.append(1)
        return thr if len(seen) % 2 == 1 else math.nextafter(thr, 0.0)
    if mode == "arm":
        rd, b, ids, files = _round(tmp_path, pool)
        _numbers(tmp_path, monkeypatch, files)
        monkeypatch.setitem(mf.PITCH_IMPL, "pf_top_stepwise", fake)
        rec = mf.run_filter(str(rd), str(b), workers=1, check_commit=False)
    else:
        rd, b, ids, sd, st = _b_round(tmp_path, monkeypatch, pool, g0_val_nll={"v1": 2.0})
        monkeypatch.setitem(mf.PITCH_IMPL, "pf_top_stepwise", fake)
        rec = _run(rd, b, sd, st)
    assert rec["thresholds"]["pitch"]["pf_top_stepwise"] == thr
    assert rec["survivors"] == [ids[0]] and rec["rejected_ids"]["floor"] == [ids[1]]
