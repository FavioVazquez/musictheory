"""S6-auto (v2 section 14): excerpts, blind batches, judge-output parsing, aggregation, gate and criterion."""

import hashlib
import json
import os

import numpy as np
import pytest

from fixtures import ALL
from mteval.piece import parse_abc
from mtjudge import s6

SRC = os.path.join(os.path.dirname(__file__), "..", "src")
PIECE = "X:1\nT:Title\nC:Composer\nM:4/4\nL:1/8\nQ:1/4=120\nK:C\nV:1 clef=treble\n" + \
    "".join(f"[V:1]C2 D2 E2 F2|\n" for _ in range(20))


def test_vendored_transposer_is_the_model_lanes_file():
    text = open(os.path.join(SRC, "mtjudge", "transpose.py"), encoding="utf-8").read().split("\n")
    assert "144a03295d0004bf398ba8a368ff84f9deb0c5b9175d198a78442b7c90735df0" in text[1]
    body = "\n".join(text[4:])
    assert hashlib.sha256(body.encode()).hexdigest() == \
        "144a03295d0004bf398ba8a368ff84f9deb0c5b9175d198a78442b7c90735df0"


def test_excerpt_reduces_header_and_skips_prompt_bars():
    ex = s6.excerpt(PIECE)
    assert "T:" not in ex and "C:Composer" not in ex and "Q:" not in ex
    assert ex.count("[V:1]") == 16 and ex.startswith("X:1\nM:4/4\nL:1/8\nK:C\nV:1")
    assert s6.excerpt(PIECE, prompt_bars=10).count("[V:1]") == 10  # 20 bars - 10 prompt bars
    with pytest.raises(ValueError):
        s6.excerpt("X:1\nK:C\n")
    dirty = PIECE + 'T:Maple Leaf\n% a comment\nK:G\n[V:1]"Swing"C2 D2 E2 F2|\n'
    ex2 = s6.excerpt(dirty, prompt_bars=10, n_bars=20)
    assert "Maple" not in ex2 and "comment" not in ex2 and "Swing" not in ex2 and ex2.count("[V:1]") == 11
    assert "\nK:G\n" in ex2  # a mid-body key change is music, kept


def test_judge_text_moves_every_pitch_by_the_seeded_shift():
    for name, text in ALL.items():
        try:
            t, s = s6.judge_text(text, f"g|{name}")
        except Exception:  # noqa: BLE001 - a fixture outside the canonical subset is skipped by scored_set
            continue
        a = [m for evs in parse_abc(s6.excerpt(text)).voices.values() for e in evs for m in e.midis]
        b = [m for evs in parse_abc(t).voices.values() for e in evs for m in e.midis]
        assert [x + s for x in a] == b, name
        assert s == s6.shift_for(f"g|{name}") and -5 <= s <= 6


def _items(n, group, year=None):
    return [{"id": f"{group}-{i:03d}", "group": group, "abc": PIECE, "year": year} for i in range(n)]


def test_batches_are_blind_balanced_and_reproducible(tmp_path):
    scored = _items(30, "v2:main1909:A")
    pre, post = _items(5, "pre", 1890), _items(5, "post", 1925)
    r = s6.build_batches(scored, pre, post, "t1", str(tmp_path / "b"), str(tmp_path / "keys"))
    assert r["n_batches"] == 3  # 12 + 12 + 6
    bdir = r["batch_dir"]
    assert os.path.basename(bdir).startswith("b-") and "t1" not in bdir
    assert sorted(os.listdir(bdir)) == [f"batch_{b:04d}.txt" for b in range(3)]  # batch files only, no key
    kd = json.load(open(tmp_path / "keys" / f"{os.path.basename(bdir)}.key.json"))
    key = kd["codes"]
    assert kd["invocation"] == "Batch file: {path}"
    assert len(key) == r["n_codes"] == 3 * 4 + 30 and len(set(key)) == len(key)
    assert not set(key) & s6.code_blocklist()
    for b in range(3):
        txt = open(os.path.join(bdir, f"batch_{b:04d}.txt")).read()
        assert "v2:main1909" not in txt and "pre-" not in txt and "T:" not in txt  # nothing but codes and music
        roles = [v["role"] for v in key.values() if v["batch"] == f"batch_{b:04d}"]
        assert roles.count("anchor_pre") == 2 and roles.count("anchor_post") == 2
    r2 = s6.build_batches(scored, pre, post, "t1", str(tmp_path / "b2"), str(tmp_path / "keys2"))
    assert open(os.path.join(bdir, "batch_0001.txt")).read() == open(os.path.join(r2["batch_dir"], "batch_0001.txt")).read()
    with pytest.raises(SystemExit):  # keys inside the batch directory are refused
        s6.build_batches(scored, pre, post, "t9", str(tmp_path / "b3"), os.path.join(str(tmp_path / "b3"),
                                                                                    s6.batch_dir_name("t9"), "k"))
    dev = sorted(s6.development_ids())[0]
    with pytest.raises(SystemExit, match="development"):
        s6.build_batches(scored + [{"id": dev, "group": "g", "abc": PIECE}], pre, post, "t2", str(tmp_path / "b4"),
                        str(tmp_path / "k4"))
    with pytest.raises(SystemExit, match="unseen"):
        s6.build_batches([dict(scored[0], unseen=True)], pre, post, "t3", str(tmp_path / "b5"), str(tmp_path / "k5"))


def test_parse_and_aggregate_judge1():
    codes = ["ABCD", "EFGH"]
    good = json.dumps([{"code": "ABCD", "year": 1890, "recognised": "no"},
                       {"code": "EFGH", "year": 1925, "recognised": "yes, Maple Leaf Rag"}])
    r = s6.parse_run("text before " + good, codes)
    assert r["EFGH"]["recognised"] and not r["ABCD"]["recognised"]
    with pytest.raises(ValueError):
        s6.parse_run(json.dumps([{"code": "ABCD", "year": 1890}]), codes)  # a code is missing
    with pytest.raises(ValueError):
        s6.parse_run(json.dumps([{"code": "ABCD", "year": "c. 1890"}, {"code": "EFGH", "year": 1}]), codes)
    key = {"codes": {"ABCD": {"id": "a"}, "EFGH": {"id": "b"}}}
    runs = []
    for k, (ya, rb) in enumerate([(1880, True), (1890, True), (1900, False), (1910, True), (1920, False)]):
        runs.append({"ABCD": {"year": ya, "recognised": False, "style": "x"},
                     "EFGH": {"year": 1930, "recognised": rb, "style": "y"}})
    agg = s6.aggregate_judge1(key, runs)
    assert agg["ABCD"]["score"] == 1900 and not agg["ABCD"]["recognised"] and agg["EFGH"]["recognised"]
    with pytest.raises(SystemExit):
        s6.aggregate_judge1(key, runs[:4])


def test_jazz_family_score_and_top_labels():
    act = {"Jazz---Swing": 0.4, "Blues---Piano Blues": 0.7, "Classical---Romantic": 0.9}
    assert s6.jazz_family_score(act, ["Jazz---Swing", "Blues---Piano Blues"]) == 0.7
    assert s6.top_labels(act, 1) == [("Classical---Romantic", 0.9)]
    with pytest.raises(ValueError):
        s6.jazz_family_score(act, ["Jazz---Bop"])


def test_auc_and_gate():
    assert s6.auc(np.array([2.0, 3.0]), np.array([1.0, 0.0])) == 1.0
    assert s6.auc(np.array([1.0]), np.array([1.0])) == 0.5
    rng = np.random.default_rng(0)
    pre = {f"p{i}": float(rng.normal(1880, 15)) for i in range(60)}
    post = {f"q{i}": float(rng.normal(1930, 15)) for i in range(40)}
    scores = {**pre, **post}
    sets = {"V1": {"pos": list(post), "neg": list(pre)}, "V2": {"pos": list(post)[:20], "neg": list(pre)[:20]}}
    g = s6.gate(scores, sets, recognised={"q0"}, n_boot=300)
    assert g["passed"] and g["V1"]["n_recognised_excluded"] == 1 and g["V1"]["n_pos"] == 39
    flat = {k: 1900.0 for k in scores}
    assert not s6.gate(flat, sets, set(), n_boot=100)["passed"]  # all ties: AUC 0.5
    # calib1890: judge 2 is gated on V-calib only, judge 1 on V1, V2 and V-calib; a judge can pass one experiment only
    sets["Vcalib"] = {"pos": list(post)[:15], "neg": list(pre)[:15]}
    g2 = s6.gate(scores, sets, set(), n_boot=200, judge="judge2", experiment="calib1890")
    assert g2["sets"] == ["Vcalib"] and "V1" not in g2 and g2["passed"]
    bad = dict(scores, **{k: 1850.0 for k in list(post)[:15]})
    assert not s6.gate(bad, sets, set(), n_boot=200, judge="judge1", experiment="calib1890")["passed"]
    assert s6.gate(bad, {k: sets[k] for k in ("V1", "V2")}, set(), n_boot=200)["passed"] in (True, False)


def test_criterion_and_status():
    rng = np.random.default_rng(1)
    arm, held = rng.normal(1925, 10, 100), rng.normal(1880, 10, 100)
    bases = {"ngram4": rng.normal(1885, 10, 100), "shuffle_bars": rng.normal(1890, 10, 100)}
    c = s6.criterion(arm, held, bases, "judge1", "main1909", n_perm=2000)
    assert c["best_baseline"] == "shuffle_bars" and c["met"] and c["median_above_threshold"]
    c2 = s6.criterion(rng.normal(1905, 10, 100), held, bases, "judge1", "main1909", n_perm=2000)
    assert not c2["met"]  # above held-out and baselines, but the median year is below 1910
    c3 = s6.criterion(rng.normal(1905, 10, 100), held, bases, "judge1", "calib1890", n_perm=2000)
    assert c3["threshold_year"] == 1895 and c3["met"]
    gates = {"judge1": {"passed": True}, "judge2": {"passed": False}}
    assert s6.s6_auto(gates, {"judge1": c, "judge2": {"met": False}})["status"] == "met"
    assert s6.s6_auto({"judge1": {"passed": False}}, {})["status"] == "not evaluable"


def test_scored_set_takes_first_n_analysed_by_id():
    items = _items(10, "g") + [{"id": "g-001a", "group": "g", "abc": "X:1\nK:C\n"}]
    got, skipped = s6.scored_set(items, {f"g-{i:03d}" for i in range(0, 10, 2)} | {"g-001a"}, n=3)
    assert [x["id"] for x in got] == ["g-000", "g-002", "g-004"] and skipped[0]["id"] == "g-001a"


def test_mtjudge_loads_no_detector():
    import subprocess
    import sys

    code = ("import sys, mtjudge.s6; bad=[m for m in sys.modules if m.startswith(('mteval.features', "
            "'mteval.classifier','mteval.report','mteval.theory'))]; assert not bad, bad")
    subprocess.run([sys.executable, "-c", code], check=True)


def test_vendored_maest_feature_extractor_matches_the_pin():
    pre = json.load(open(os.path.join(SRC, "..", "v2", "prereg.json")))
    pin = pre["s6_auto"]["judge2"]["files_sha256"]["feature_extraction_maest.py"]
    data = open(os.path.join(SRC, "mtjudge", "vendor", "feature_extraction_maest.py"), "rb").read()
    assert hashlib.sha256(data).hexdigest() == pin
    fam = pre["s6_auto"]["judge2"]["label_universe_jazz_blues"]
    assert len(fam) == 37 and all(x.startswith(("Jazz---", "Blues---")) for x in fam)


def test_family_labels_per_experiment():
    pre = json.load(open(os.path.join(SRC, "..", "v2", "prereg.json")))
    labels = {i: x for i, x in enumerate(pre["s6_auto"]["judge2"]["label_universe_jazz_blues"])}
    main = s6.family_labels(labels, "main1909")
    assert "Jazz---Ragtime" not in main and len(main) == 36 and "Jazz---Easy Listening" in main
    assert s6.family_labels(labels, "calib1890") == ["Jazz---Ragtime"]
    assert main == pre["s6_auto"]["judge2"]["family_labels"]["main1909"]


def test_arm_e_s6_on_lineage_medians():
    rng = np.random.default_rng(3)
    seeds = range(20, 30)
    e = {k: rng.normal(1930, 5, 10) for k in seeds}
    e0 = {k: rng.normal(1890, 5, 10) for k in seeds}
    ng = {k: rng.normal(1880, 5, 10) for k in seeds}
    held = rng.normal(1870, 10, 100)
    c = s6.criterion_lineages(e, e0, ng, held, "judge1", "main1909")
    assert c["met"] and c["tests"]["vs_E0"]["p"] == 1 / 1024 and c["median_above_threshold"]
    low = {k: rng.normal(1900, 5, 10) for k in seeds}
    assert not s6.criterion_lineages(low, e0, ng, held, "judge1", "main1909")["met"]
    with pytest.raises(SystemExit):
        s6.criterion_lineages(e, {k: e0[k] for k in range(20, 29)}, ng, held, "judge1", "main1909")
    by_lin = {k: _items(15, f"E-{k}") for k in (20, 21)}
    ids = {x["id"] for v in by_lin.values() for x in v}
    got, _ = s6.scored_set_lineages(by_lin, ids)
    assert [len(v) for v in got.values()] == [10, 10]


def test_s6_section_assembles_gate_arms_and_lineages():
    rng = np.random.default_rng(5)

    def grp(prefix, n, mu):
        return {f"{prefix}{i}": float(rng.normal(mu, 8)) for i in range(n)}

    j1 = {"V1:pos": grp("vp", 40, 1930), "V1:neg": grp("vn", 60, 1870), "V2:pos": grp("wp", 20, 1925),
          "V2:neg": grp("wn", 20, 1900), "heldout": grp("h", 100, 1875), "arm:A": grp("a", 100, 1925),
          "base:ngram4": grp("b", 100, 1880), "base:shuffle_bars": grp("c", 100, 1885)}
    for s in range(20, 30):
        j1[f"E:{s}"] = grp(f"e{s}-", 10, 1930)
        j1[f"E0:{s}"] = grp(f"z{s}-", 10, 1880)
        j1[f"ngram:{s}"] = grp(f"n{s}-", 10, 1875)
    sec = s6.s6_section({"judge1": j1}, {"a0"}, "main1909", {"A": ["ngram4", "shuffle_bars"]}, n_boot=200)
    assert sec["judges_passed"] == ["judge1"] and sec["status"] == {"A": "met", "E": "met"}
    j = sec["judges"][0]
    assert j["threshold"]["value"] == 1910 and j["validation_gate"]["sets"] == ["V1", "V2"]
    arm_a = [a for a in j["arms"] if a["arm"] == "A"][0]
    assert arm_a["best_baseline"] == "shuffle_bars" and arm_a["n_recognised"] == 1
    assert arm_a["ci_lo"] <= arm_a["value"] <= arm_a["ci_hi"]
    assert arm_a["median_ci_lo"] <= arm_a["median"] <= arm_a["median_ci_hi"]
    assert {r["group"] for r in j["references"]} == {"heldout", "base:ngram4", "base:shuffle_bars"}
    arm_e = [a for a in j["arms"] if a["arm"] == "E"][0]
    assert arm_e["n"] == 10 and arm_e["median_ci_lo"] <= arm_e["median"] <= arm_e["median_ci_hi"]
    assert [a for a in j["arms"] if a["arm"] == "E"][0]["unit_of_test"] == "lineage median"
    j1["V1:pos"] = grp("vp", 40, 1870)  # a judge that fails its gate makes S6-auto not evaluable
    assert s6.s6_section({"judge1": j1}, set(), "main1909", {"A": ["ngram4"]}, n_boot=200)["status"]["A"] == \
        "not evaluable"


MINIFORGE = os.path.expanduser(os.path.join("~", "miniforge3", "bin", "python3"))
WEIGHTS = os.path.join(SRC, "..", "out", "models", "discogs-maest-30s-pw-129e", "model.safetensors")


@pytest.mark.skipif(not (os.path.exists(MINIFORGE) and os.path.exists(WEIGHTS)), reason="miniforge or weights missing")
def test_judge2_runner_smoke(tmp_path):
    import subprocess
    import wave

    t = np.arange(16000 * 3) / 16000
    x = (0.3 * np.sin(2 * np.pi * 440 * t) * 32767).astype("<i2")
    p = tmp_path / "a.wav"
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(x.tobytes())
    ev = os.path.join(SRC, "..")
    sf = next(x for x in json.load(open(os.path.join(ev, "v2", "amendments.json")))
              if x["path"] == "s6_auto.judge2.render")["value"]["soundfont_sha256"]
    (tmp_path / "r.jsonl").write_text(json.dumps({"key": "g|a", "wav": str(p),
                                                  "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                                                  "synth": "fluidsynth 2.6.0", "soundfont_sha256": sf,
                                                  "velocity": 80}) + "\n")
    subprocess.run([MINIFORGE, "-I", os.path.join(ev, "scripts", "s6_judge2.py"), "--renders", str(tmp_path / "r.jsonl"),
                    "--model-dir", os.path.dirname(WEIGHTS), "--prereg", os.path.join(ev, "v2", "prereg.json"),
                    "--amendments", os.path.join(ev, "v2", "amendments.json"),
                    "--out", str(tmp_path / "o.jsonl"), "--threads", "2"], check=True, capture_output=True)
    row = json.loads((tmp_path / "o.jsonl").read_text())
    act = row["activations"]
    assert len(act) == 400 and all(0 <= v <= 1 for v in act.values())
    fam = json.load(open(os.path.join(ev, "v2", "prereg.json")))["s6_auto"]["judge2"]["family_labels"]["main1909"]
    assert 0 <= s6.jazz_family_score(act, fam) <= 1


def _judge_run(d, batch, rows, model, record_id=None, agent="music-judge"):
    """A judge-1 run record with its kept harness transcript and meta file (Amendment 4)."""
    models = model if isinstance(model, list) else [model]
    lines = [{"type": "user", "message": {"content": "Batch file: x"}}]
    lines += [{"type": "assistant", "message": {"model": m, "content": []}} for m in models]
    lines += [{"type": "assistant", "message": {"model": "<synthetic>", "content": []}}]
    t = d / f"{batch}.transcript.jsonl"
    t.write_text("".join(json.dumps(x) + "\n" for x in lines))
    (d / f"{batch}.meta.json").write_text(json.dumps({"agentType": agent}))
    (d / f"{batch}.json").write_text(json.dumps({
        "model_id": record_id or models[0], "transcript": t.name, "meta": f"{batch}.meta.json",
        "transcript_sha256": hashlib.sha256(t.read_bytes()).hexdigest(), "output": json.dumps(rows)}))


def test_collect_judge1_and_judge2(tmp_path):
    scored = _items(14, "arm:A")
    pre, post = _items(3, "pre", 1890), _items(3, "post", 1925)
    r = s6.build_batches(scored, pre, post, "c1", str(tmp_path / "b"), str(tmp_path / "keys"))
    kf = str(tmp_path / "keys" / f"{os.path.basename(r['batch_dir'])}.key.json")
    key = json.load(open(kf))["codes"]
    for run in range(1, 6):
        d = tmp_path / "runs" / f"run{run}"
        d.mkdir(parents=True)
        for b in sorted({m["batch"] for m in key.values()}):
            rows = [{"code": c, "year": 1900 + run, "recognised": "no"} for c, m in key.items() if m["batch"] == b]
            _judge_run(d, b, rows, "claude-opus-5-5")
    sc, rec, info = s6.collect_judge1([kf], str(tmp_path / "runs"))
    assert set(sc) == {"arm:A"} and len(sc["arm:A"]) == 14 and set(sc["arm:A"].values()) == {1903.0}
    assert info["model_ids"] == ["claude-opus-5-5"] and not rec
    first = tmp_path / "runs" / "run1" / "batch_0000.json"
    keep = first.read_text()
    rows = json.loads(json.loads(keep)["output"])
    _judge_run(first.parent, "batch_0000", rows, "claude-opus-5-6")  # the alias moved mid-analysis
    with pytest.raises(SystemExit, match="model ids"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    _judge_run(first.parent, "batch_0000", rows, "claude-opus-5-5", record_id="opus")  # an alias, not an id
    with pytest.raises(SystemExit, match="not a resolved"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    _judge_run(first.parent, "batch_0000", rows, "claude-opus-5-5", record_id="claude-opus-5-6")  # hand-edited id
    with pytest.raises(SystemExit, match="transcript says"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    _judge_run(first.parent, "batch_0000", rows, ["claude-opus-5-5", "claude-opus-5-6"])  # two ids in one run
    with pytest.raises(SystemExit, match="in one run"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    _judge_run(first.parent, "batch_0000", rows, "claude-opus-5-5", agent="fact-checker")
    with pytest.raises(SystemExit, match="agentType"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    first.write_text(json.dumps({k: v for k, v in json.loads(keep).items() if k != "transcript_sha256"}))
    with pytest.raises(SystemExit, match="lacks"):
        s6.collect_judge1([kf], str(tmp_path / "runs"))
    (tmp_path / "act.jsonl").write_text(json.dumps({"key": "k1", "activations": {"Jazz---Swing": 0.2,
                                                                                    "Jazz---Ragtime": 0.9}}) + "\n")
    j2 = s6.collect_judge2(str(tmp_path / "act.jsonl"), [{"key": "k1", "group": "arm:A", "id": "x"}],
                           ["Jazz---Swing"])
    assert j2 == {"arm:A": {"x": 0.2}}  # ragtime is not in main1909's family


def test_judge2_runner_refuses_any_renderer_but_amendment_3s():
    import importlib.util

    here = os.path.dirname(__file__)
    spec = importlib.util.spec_from_file_location("s6_judge2", os.path.join(here, "..", "scripts", "s6_judge2.py"))
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    v2 = os.path.join(here, "..", "v2")
    render = run.load_protocol(os.path.join(v2, "prereg.json"), os.path.join(v2, "amendments.json"))["s6_auto"][
        "judge2"]["render"]
    assert render["synth"] == "fluidsynth 2.6.0" and render["velocity"] == 80 and not render["reverb"]
    ok = {"key": "k1", "synth": "fluidsynth 2.6.0", "soundfont_sha256": render["soundfont_sha256"], "velocity": 80}
    run.check_render_rows([ok], render)
    for bad in ({"synth": "tinysoundfont 0.3.7"}, {"velocity": 100}, {"soundfont_sha256": "0" * 64}, {"synth": None}):
        with pytest.raises(SystemExit, match="Amendment 3"):
            run.check_render_rows([{**ok, **bad}], render)
    with pytest.raises(SystemExit, match="Amendment 3"):  # the frozen prereg.json alone still names tinysoundfont
        run.check_render_rows([ok], json.load(open(os.path.join(v2, "prereg.json")))["s6_auto"]["judge2"]["render"])


def test_collect_one_analysis_from_the_gate_and_the_scored_keys(tmp_path):
    """Section 14: one judge-1 analysis = the gate's key and the scored sets' keys, each with its own runs folder.
    Gate groups (gate:<set>:<side>) become <set>:<side> with set-prefixed ids, as scripts/s6_gate_score.py scores
    them, so s6_section rebuilds the gate the published gate record holds."""
    def build(tag, items, sub, model):
        pre, post = _items(3, f"pre{tag}", 1890), _items(3, f"post{tag}", 1925)
        r = s6.build_batches(items, pre, post, tag, str(tmp_path / sub / "b"), str(tmp_path / sub / "keys"))
        kf = str(tmp_path / sub / "keys" / f"{os.path.basename(r['batch_dir'])}.key.json")
        key = json.load(open(kf))["codes"]
        for run in range(1, 6):
            d = tmp_path / sub / "runs" / f"run{run}"
            d.mkdir(parents=True)
            for b in sorted({m["batch"] for m in key.values()}):
                rows = [{"code": c, "year": 1900 + run, "recognised": "no"} for c, m in key.items() if m["batch"] == b]
                _judge_run(d, b, rows, model)
        return kf, str(tmp_path / sub / "runs")

    gk, gr = build("g", _items(4, "gate:V1:pos") + _items(4, "gate:V1:neg"), "gate", "claude-opus-5-5")
    sk, sr = build("s", _items(5, "arm:A"), "scored", "claude-opus-5-5")
    sc, rec, info = s6.collect_judge1_analysis([(gk, gr)], [(sk, sr)])
    assert set(sc) == {"V1:pos", "V1:neg", "arm:A"}
    assert all(i.startswith("V1:") for i in sc["V1:pos"]) and len(sc["V1:neg"]) == 4
    assert info["model_ids"] == ["claude-opus-5-5"]
    sk2, sr2 = build("t", _items(5, "arm:B"), "scored2", "claude-opus-5-6")
    with pytest.raises(SystemExit, match="model ids"):
        s6.collect_judge1_analysis([(gk, gr)], [(sk2, sr2)])
