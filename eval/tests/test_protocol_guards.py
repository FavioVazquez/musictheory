"""Guards from the 2026-11-21 leakage audit and fact-check: isolation, prompt stripping, train-only baselines,
selection, transposed 12-bar strains, blue-note spelling."""

import json
import os
import subprocess
import sys

import pytest

from fixtures import ALL, BLUES_12, C7, F7, G7, abc
from mteval.cli import main
from mteval.features import compute_features
from mteval.piece import parse_abc

SRC = os.path.join(os.path.dirname(__file__), "..", "src")


def test_mtselect_never_loads_detectors():
    code = ("import sys, mtselect.select; bad=[m for m in sys.modules if m.startswith(('mteval.features', "
            "'mteval.classifier','mteval.report','mteval.stats','mteval.theory','mteval.copying'))]; "
            "assert not bad, bad")
    subprocess.run([sys.executable, "-c", code], check=True)


def _imports(path):
    import ast

    out = set()
    for node in ast.walk(ast.parse(open(path).read())):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out.add(node.module or "")
            out |= {f"{node.module or ''}.{a.name}" for a in node.names}
    return out


def test_only_report_and_cli_import_classifier():
    # render.py only formats report.json (its "classifiers" section holds numbers, not a model): it may name the word
    # but must not import the classifier, nor anything that can score.
    # render_v2.py (the v2 report.md) has the same formatting-only role: it may name the word and take render.py's
    # section functions (render.section_classifiers formats numbers), and imports nothing else that can score.
    renderers = ("render.py", "render_v2.py")
    users, importers = [], []
    for root, _, files in os.walk(os.path.join(SRC, "mteval")):
        for f in files:
            if not f.endswith(".py") or f in ("classifier.py", "report.py", "cli.py"):
                continue
            path = os.path.join(root, f)
            mods = _imports(path)
            if f == "render_v2.py":
                mods = {m for m in mods if not m.startswith("render.")}
            if any("classifier" in m for m in mods):
                importers.append(f)
            if f not in renderers and "classifier" in open(path).read().split("\"\"\"", 2)[-1]:
                users.append(f)
    assert users == [] and importers == []
    allowed = {"__future__", "annotations", "csv", "hashlib", "json", "math", "os", "re"}
    render_imports = {m.split(".")[0] for m in _imports(os.path.join(SRC, "mteval", "render.py"))}
    assert render_imports <= allowed, render_imports
    v2 = os.path.join(SRC, "mteval", "render_v2.py")
    if os.path.exists(v2):
        v2_imports = {m.split(".")[0] for m in _imports(v2)}
        assert v2_imports <= allowed | {"render"}, v2_imports


def test_prompt_bars_are_stripped():
    p = parse_abc(BLUES_12)
    q = p.drop_bars(4)
    assert len(q.bars) == 8 and q.bars[0].start == 0
    assert min(e.onset for evs in q.voices.values() for e in evs) == 0


def test_transposed_blues_strain_is_found():
    # the 12-bar fixture's harmony moved to F (as in a trio strain), after 4 bars of C
    up5 = {"C,": "F,", "E,": "A,", "G,": "C", "_B,": "_E", "F,": "_B,", "A,": "D", "C": "F", "_E": "_A", "B,": "E",
           "D": "G", "F": "_B"}
    import re

    def tr(ch):
        return re.sub(r"(_?[A-G],?)", lambda m: up5.get(m.group(1), m.group(1)), ch)

    harm = ["[C,E,G,]8"] * 4 + [tr(x) for x in [C7, C7, C7, C7, F7, F7, C7, C7, G7, F7, C7, C7]]
    t = abc("4/4", "C", ["c8"] * 4 + ["f8"] * 12, harm)
    assert compute_features(parse_abc(t))["h4_12bar_any"] == 1


def test_sharp_two_rising_is_not_a_blue_note():
    # D# -> E over C major (chromatic passing tone) must not count; Eb over C7 must
    t = abc("4/4", "C", ["^d2 e2 g4", "c8"] * 4, ["[C,E,G,]8", "[C,E,G,]8"] * 4)
    assert compute_features(parse_abc(t))["h4_blue3_per100"] == 0
    t = abc("4/4", "C", ["_e2 c2 g4", "c8"] * 4, ["[C,E,G,]8", "[C,E,G,]8"] * 4)
    assert compute_features(parse_abc(t))["h4_blue3_per100"] > 0


def _corpus(tmp_path):
    recs = [{"id": f"fx:{k}", "year": 1800, "experiments": ["main1909"], "abc": v} for k, v in ALL.items()]
    for name in ("train", "val"):
        with open(tmp_path / f"{name}.jsonl", "w") as fh:
            for r in recs:
                fh.write(json.dumps(r) + "\n")


def test_baselines_refuse_non_train_corpus(tmp_path):
    _corpus(tmp_path)
    with pytest.raises(SystemExit):
        main(["baseline", "random", "--corpus", str(tmp_path / "val.jsonl"), "--experiment", "main1909", "--n", "2",
              "--out", str(tmp_path / "r")])
    main(["baseline", "random", "--corpus", str(tmp_path / "train.jsonl"), "--experiment", "main1909", "--n", "2",
          "--out", str(tmp_path / "r")])
    row = json.loads(open(tmp_path / "r" / "samples" / "index.jsonl").readline())
    assert row["corpus_file"] == "train.jsonl" and len(row["corpus_sha256"]) == 64


def test_prompted_ngram_and_real_continuation(tmp_path):
    _corpus(tmp_path)
    from mteval.baselines import first_bars

    pr = tmp_path / "prompts.jsonl"
    pr.write_text(json.dumps({"prompt_id": "p1", "source_id": "fx:hymn", "prompt_bars": 4, "category": "hymn",
                              "abc": first_bars(ALL["hymn"], 4)}) + "\n")
    main(["baseline", "ngram", "--order", "3", "--prompts", str(pr), "--corpus", str(tmp_path / "train.jsonl"),
          "--experiment", "main1909", "--n", "3", "--out", str(tmp_path / "ngp")])
    rows = [json.loads(l) for l in open(tmp_path / "ngp" / "samples" / "index.jsonl")]
    assert all(r["prompt_bars"] == 4 and r["arm"] == "ngram3p" for r in rows)
    main(["baseline", "real_continuation", "--prompts", str(pr), "--corpus", str(tmp_path / "val.jsonl"),
          "--experiment", "main1909", "--out", str(tmp_path / "rc")])
    assert json.loads(open(tmp_path / "rc" / "samples" / "index.jsonl").readline())["prompt_source_id"] == "fx:hymn"


def test_features_refuses_unfrozen_confirmatory_run(tmp_path):
    from mteval.baselines import write_run

    write_run(str(tmp_path / "run"), "A", [ALL["hymn"]], 1)
    with pytest.raises(SystemExit):
        main(["features", str(tmp_path / "run"), "--allow-unfrozen", "--out", str(tmp_path / "f.parquet")])


def test_selection_keeps_most_novel_and_respects_floor(tmp_path):
    from mteval.baselines import write_run
    from mtselect.select import select

    _corpus(tmp_path)
    texts = list(ALL.values())
    write_run(str(tmp_path / "pool"), "Cpool", texts, 1, {"train_seed": 0})
    ids = [f"Cpool_{i:05d}" for i in range(len(texts))]
    (tmp_path / "nll.jsonl").write_text("".join(json.dumps({"sample_id": s, "nll": 1.0 + (i == 0) * 9})
                                                + "\n" for i, s in enumerate(ids)))
    (tmp_path / "val_nll.jsonl").write_text("".join(json.dumps({"id": str(i), "nll": 2.0}) + "\n" for i in range(10)))
    summ = select(str(tmp_path / "pool"), str(tmp_path / "nll.jsonl"), str(tmp_path / "val_nll.jsonl"),
                  str(tmp_path / "train.jsonl"), "main1909", 0.5, str(tmp_path / "kept"), require_frozen=False)
    kept = [json.loads(l) for l in open(tmp_path / "kept" / "samples" / "index.jsonl")]
    assert summ["groups"]["0"]["pass_nll_floor"] == len(texts) - 1  # sample 0 is above the NLL floor
    assert len(kept) == round(0.5 * len(texts)) and ids[0] not in {k["sample_id"] for k in kept}
    nov = [k["novelty"] for k in kept]
    assert nov == sorted(nov, reverse=True)
    with pytest.raises(SystemExit):  # an unfrozen pool is refused by default
        select(str(tmp_path / "pool"), str(tmp_path / "nll.jsonl"), str(tmp_path / "val_nll.jsonl"),
               str(tmp_path / "train.jsonl"), "main1909", 0.5, str(tmp_path / "kept2"))


def test_trend_fits_named_composers_only():
    import numpy as np
    import pandas as pd

    from mteval.report import trend_section

    prereg = json.load(open(os.path.join(os.path.dirname(SRC), "prereg.json")))
    rng = np.random.default_rng(0)
    yrs = rng.integers(1600, 1910, 400)
    named = pd.DataFrame({"year": yrs, "composer": "x", "h2_vdh_bars": 0, "h2_vdh_tied_share": np.nan,
                          "tr_nk_tritone_freq": 0.01 + (yrs - 1600) * 1e-4, "tr_nk_nondiatonic_freq": 0.01})
    folk = pd.DataFrame({"year": rng.integers(1890, 1910, 400), "composer": None, "h2_vdh_bars": 0,
                         "h2_vdh_tied_share": np.nan, "tr_nk_tritone_freq": 0.0, "tr_nk_nondiatonic_freq": 0.0})
    model = pd.DataFrame({"arm": ["A"] * 50, "tr_nk_tritone_freq": 0.2, "tr_nk_nondiatonic_freq": 0.0,
                          "h2_vdh_bars": 0, "h2_vdh_tied_share": np.nan})
    out = trend_section(pd.concat([named, folk], ignore_index=True), model, prereg, "main1909")
    tri = out["tr_nk_tritone_freq"]
    assert out["_population"] == {"rule": "named_composer", "n_fit": 400, "n_all": 800}
    assert tri["slope_per_decade"] > 0 and tri["all_pieces"]["slope_per_decade"] < tri["slope_per_decade"]
    assert tri["arms"]["A"]["beyond_endpoint"]


# ---------------------------------------------------------------------------------------------- v2 (eval/v2/PREREGISTRATION.md section 4.1)

DETECTOR_MODULES = ("mteval.features", "mteval.theory", "mteval.classifier", "mteval.report", "mteval.stats",
                    "mteval.arm_e", "mteval.extract", "mteval.trend", "mteval.baserates")


def _loaded(mod: str) -> list[str]:
    code = (f"import sys, {mod}; print('\\n'.join(sorted(m for m in sys.modules if m.startswith('mteval') "
            "or m.startswith('mtcoh') or m.startswith('mtselect'))))")
    return subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True).stdout.split()


@pytest.mark.parametrize("mod", ["mtcoh.coherence", "mtcoh.frozen", "mtselect.select", "mtselect.inputs"])
def test_v2_selection_code_never_loads_detectors_or_the_copy_check(mod):
    loaded = _loaded(mod)
    bad = [m for m in loaded if m.startswith(DETECTOR_MODULES + ("mteval.copying",))]
    assert not bad, (mod, bad)


def test_v2_pilot_gate_loads_only_the_copy_check_beyond_mtcoh():
    loaded = _loaded("mtselect.pilot")
    assert "mteval.copying" in loaded
    assert not [m for m in loaded if m.startswith(DETECTOR_MODULES)], loaded


def test_copy_check_imports_only_the_score_reader():
    assert set(_loaded("mteval.copying")) <= {"mteval", "mteval.copying", "mteval.piece"}


def test_mtcoh_equals_the_feature_values_on_fixtures():
    from mtcoh.coherence import measures

    for name, text in ALL.items():
        f, m = compute_features(parse_abc(text)), measures(parse_abc(text))
        assert m["coh_bar_validity"] == f["coh_bar_validity"], name
        if not m["empty"]:
            assert m["coh_groove_consistency"] == f["coh_groove_consistency"], name


# the data lane's v1.4.2 build, found from this checkout (the main checkout, or the root above its worktrees)
MAIN = os.path.dirname(os.path.dirname(os.path.abspath(SRC))).split(os.sep + os.path.join(".claude", "worktrees"))[0]
V142 = os.path.join(MAIN, ".claude", "worktrees", "busy-brattain-21ebd2", "data", "build", "v1.4.2", "val.jsonl")
V142_FEATURES = os.path.join(os.path.dirname(SRC), "out", "build_v1.4.2", "features_val.parquet")


@pytest.mark.skipif(not (os.path.exists(V142) and os.path.exists(V142_FEATURES)), reason="v1.4.2 build not here")
def test_mtcoh_reproduces_phase_one_val_tables():
    import math

    import pandas as pd

    from mteval.io import iter_jsonl
    from mtcoh.coherence import measures

    f = pd.read_parquet(V142_FEATURES).set_index("id")
    n = 0
    for it in iter_jsonl(V142):
        m = measures(parse_abc(it.abc, it.meta))
        for k in ("coh_bar_validity", "coh_groove_consistency"):
            a, b = m[k], f.loc[it.id, k]
            assert (math.isnan(a) and pd.isna(b)) or a == b, (it.id, k, a, b)
        n += 1
    assert n == 691


def test_floors_exclude_omr_and_pass_rule(tmp_path):
    from mtcoh.coherence import coherent_item, experiment_floors, passes

    recs = [{"id": f"fx:{k}", "year": 1800, "experiments": ["main1909"], "source": "fx", "omr": False, "abc": v}
            for k, v in ALL.items()]
    recs.append({"id": "omr:1", "year": 1900, "experiments": ["main1909"], "source": "omr-audiveris-5.11.0:loc",
                 "transcription": "omr",
                 "abc": "X:1\nM:4/4\nL:1/8\nK:C\nC3 D3|E2|G8|\n"})
    (tmp_path / "val.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs))
    fl = experiment_floors(str(tmp_path / "val.jsonl"), "main1909")
    assert fl["n_omr_excluded"] == 1 and fl["n"] == len(ALL)
    assert not passes({"empty": 1.0, "coh_bar_validity": 1, "coh_groove_consistency": 1}, fl["floors"])
    bad = coherent_item("not abc at all", {}, {"coh_bar_validity": 2.0, "coh_groove_consistency": 0.0})
    assert bad["ok"] is False
    from mtcoh.coherence import is_omr

    with pytest.raises(ValueError):  # no source flag: refused, never counted as encoded
        is_omr({"id": "x"})
    with pytest.raises(ValueError):  # source and transcription disagree
        is_omr({"id": "x", "source": "omr-audiveris-5.11.0:loc", "transcription": "kern"})
    assert is_omr({"id": "x", "source": "omr-audiveris-5.11.0:imslp-ia", "transcription": "omr"})
    assert is_omr({"id": "x", "source": "omr:loc", "omr": True, "omr_engine": "audiveris-5.11.0"})  # FRAME A3 fields
    with pytest.raises(ValueError):
        is_omr({"id": "x", "source": "omr:loc", "omr": False})
    assert not is_omr({"id": "x", "source": "pdmx-v9"})
    over = coherent_item("X:1\nM:4/4\nL:1/8\nK:C\n[V:1]G8|C8775551493 A,2|G8|\n", {}, fl["floors"])
    assert over["ok"] is False and over["reason"].startswith("error: PieceTooLong")


def _pool(tmp_path, name, texts, extra=None):
    from mteval.baselines import write_run

    write_run(str(tmp_path / name), name, texts, 1, {"train_seed": 0, **(extra or {})})
    return [f"{name}_{i:05d}" for i in range(len(texts))]


def test_arm_c_v2_filter_applies_coherence_and_voice_bound_before_novelty(tmp_path):
    from mtselect.select import select

    _corpus(tmp_path)
    texts = list(ALL.values()) + ["X:1\nM:4/4\nL:1/8\nK:C\nC3 D3|E2|G8|\n"]  # last one: bad bar lengths
    ids = _pool(tmp_path, "Cpool", texts)
    (tmp_path / "nll.jsonl").write_text("".join(json.dumps({"sample_id": s, "nll": 1.0}) + "\n" for s in ids))
    (tmp_path / "val_nll.jsonl").write_text("".join(json.dumps({"id": str(i), "nll": 2.0}) + "\n" for i in range(9)))
    coh = {"floors": {"coh_bar_validity": 0.99, "coh_groove_consistency": 0.0}, "bounds": [1, 2]}
    summ = select(str(tmp_path / "Cpool"), str(tmp_path / "nll.jsonl"), str(tmp_path / "val_nll.jsonl"),
                  str(tmp_path / "train.jsonl"), "main1909", 1.0, str(tmp_path / "kept"), require_frozen=False,
                  coherence=coh)
    g = summ["groups"]["0"]
    assert g["pass_coherence_floor"] < len(texts) and g["pass_voice_bound"] <= g["pass_coherence_floor"]
    kept = {json.loads(l)["sample_id"] for l in open(tmp_path / "kept" / "samples" / "index.jsonl")}
    assert ids[-1] not in kept and len(kept) == g["pass_nll_floor"]
    from mtcoh.coherence import coherent_item

    for line in open(tmp_path / "kept" / "samples" / "index.jsonl"):
        sid = json.loads(line)["sample_id"]
        assert coherent_item(open(tmp_path / "kept" / "samples" / f"{sid}.abc").read(), {}, coh["floors"],
                             tuple(coh["bounds"]))["ok"]


def test_reference_voice_bounds_and_frozen_coherence_callable(tmp_path):
    from mtcoh import frozen
    from mtcoh.coherence import measures, passes, scored
    from mtselect.select import reference_voice_bounds

    _corpus(tmp_path)
    lo, hi = reference_voice_bounds(str(tmp_path / "train.jsonl"), "main1909")
    assert isinstance(lo, int) and 1 <= lo <= hi
    fl = {"coh_bar_validity": 0.9, "coh_groove_consistency": 0.0}
    pr = tmp_path / "prereg.json"
    pr.write_text(json.dumps({"data_builds": [{"name": "v2", "manifest_sha256": "abc"}]}))
    nums = tmp_path / "n.json"
    nums.write_text(json.dumps({"manifest_sha256": "abc", "experiments": {"main1909": {"floors": fl,
                                                                                        "voice_bounds": [lo, hi]}}}))
    import hashlib

    pr.write_text(json.dumps({"data_builds": [{"name": "v2", "manifest_sha256": "abc"}],
                              "frozen_numbers_sha256": hashlib.sha256(nums.read_bytes()).hexdigest()}))
    n = frozen.numbers(str(nums), str(pr))
    assert n["experiments"]["main1909"]["voice_bounds"] == [lo, hi]
    pr.write_text(json.dumps({"data_builds": [{"name": "v2", "manifest_sha256": "abc"}],
                              "frozen_numbers_sha256": "0" * 64}))
    with pytest.raises(SystemExit, match="sha256"):  # a rewritten numbers file is refused
        frozen.numbers.__wrapped__(str(nums), str(pr))
    pr.write_text(json.dumps({"data_builds": [{"name": "v2", "manifest_sha256": None}]}))
    with pytest.raises(SystemExit):  # unpinned: refused
        frozen.numbers.__wrapped__(str(nums), str(pr))
    for text in ALL.values():  # the callable is the floor rule applied to the piece as scored
        assert passes(measures(scored(text)), fl) in (True, False)
    # since Amendment 6 the real frozen numbers exist and are pinned (amendments.json A6-frozen-numbers): the
    # callable works on the committed file and checks it against the pin
    assert frozen.coherent_main1909(ALL["hymn"]) in (True, False)


def test_pilot_gate_counts_coherent_non_copies(tmp_path):
    from mtselect.pilot import gate

    _corpus(tmp_path)
    texts = list(ALL.values()) + ["garbage"]
    rows = [dict(json.loads(l), source="fx", omr=False) for l in open(tmp_path / "val.jsonl")]
    (tmp_path / "val.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    _pool(tmp_path, "pilot", texts, {"unseen": True})
    r = gate(str(tmp_path / "pilot"), str(tmp_path / "val.jsonl"), str(tmp_path / "train.jsonl"), "main1909",
             require_frozen=False, n_expected=len(texts))
    # every fixture is itself in train, so long fixtures are disqualified copies; the garbage text is incoherent
    assert r["n"] == len(texts) and r["n_coherent"] < len(texts)
    assert r["n_coherent_not_copy"] <= r["n_coherent"] - 0 and r["share_coherent_not_copy"] == \
        r["n_coherent_not_copy"] / len(texts)
    assert r["passed"] == (r["share_coherent_not_copy"] >= 0.5)
    with pytest.raises(SystemExit):
        gate(str(tmp_path / "pilot"), str(tmp_path / "val.jsonl"), str(tmp_path / "train.jsonl"), "main1909")


def test_unseen_pools_are_refused_by_feature_extraction(tmp_path):
    from mteval.extract import UnseenPool, extract
    from mteval.io import iter_run

    _pool(tmp_path, "pilot", [ALL["hymn"]], {"unseen": True})
    with pytest.raises(UnseenPool):
        extract(list(iter_run(str(tmp_path / "pilot"))), workers=1)


def test_arm_e_wilcoxon_and_section():
    import numpy as np
    import pandas as pd

    from mteval.arm_e import arm_e_section
    from mteval.stats import hodges_lehmann, wilcoxon_greater

    assert wilcoxon_greater(np.arange(1, 11) * 1.0)["p"] == 1 / 1024
    assert abs(wilcoxon_greater(np.r_[np.arange(2, 11) * 1.0, -1.0])["p"] - 2 / 1024) < 1e-12
    w = wilcoxon_greater(np.array([0.0, 1.0, 2.0]))
    assert w["zeros_dropped"] == 1 and w["n"] == 2
    hl = hodges_lehmann(np.arange(1, 11) * 1.0)
    assert hl["ci_lo"] <= hl["estimate"] <= hl["ci_hi"]
    prereg = json.load(open(os.path.join(os.path.dirname(SRC), "v2", "prereg.json")))
    hyps = [h["primary"] for h in prereg["hypotheses"]]
    rng = np.random.default_rng(0)

    def table(shift):
        df = pd.DataFrame({m: rng.normal(0, 1, 50) for m in hyps})
        df["h3_extended_beat_share"] += shift
        df["coherence_ok"] = 1.0
        df["copy_disqualified"] = 0
        return df

    lin = {"E": {s: table(3.0 + s * 0.01) for s in range(20, 30)}, "E0": {s: table(0.0) for s in range(20, 30)},
           "ngram": {s: table(0.0) for s in range(20, 30)}}
    corpus = table(0.0)
    res = arm_e_section(lin, corpus, table(0.0), prereg)
    h3 = res["hypotheses"]["H3"]
    assert h3["supported"] and h3["vs_E0"]["p"] == 1 / 1024 and h3["vs_E0"]["n"] == 10
    assert not res["hypotheses"]["H1"]["supported"]
    assert res["criteria"]["supported_H1_H5"] == ["H3"] and not res["criteria"]["S1_three_of_H1_H5_supported"]


def test_v2_inputs_must_be_pinned(tmp_path):
    import hashlib

    from mtselect.inputs import pinned_split

    (tmp_path / "val.jsonl").write_text("{}\n")
    with pytest.raises(SystemExit, match="not the pinned data build"):  # pinned by Amendment 6 to build 10 only
        pinned_split(str(tmp_path / "val.jsonl"))
    pr0 = tmp_path / "prereg0.json"
    pr0.write_text(json.dumps({"data_builds": [{"name": "v2", "manifest_sha256": None}]}))
    with pytest.raises(SystemExit, match="not pinned"):  # an unpinned protocol is refused
        pinned_split(str(tmp_path / "val.jsonl"), str(pr0))
    sha = hashlib.sha256(b"{}\n").hexdigest()
    (tmp_path / "manifest.json").write_text(json.dumps({"files": {"val.jsonl": {"sha256": sha}}}))
    msha = hashlib.sha256((tmp_path / "manifest.json").read_bytes()).hexdigest()
    pr = tmp_path / "prereg.json"
    pr.write_text(json.dumps({"data_builds": [{"name": "v1.4.2", "manifest_sha256": "x"},
                                              {"name": "v2", "manifest_sha256": msha}]}))
    assert pinned_split(str(tmp_path / "val.jsonl"), str(pr))["sha256"] == sha
    (tmp_path / "val.jsonl").write_text("{}\n{}\n")
    with pytest.raises(SystemExit, match="does not match"):
        pinned_split(str(tmp_path / "val.jsonl"), str(pr))


def test_arm_e_refuses_missing_seeds_or_copy_column():
    import pandas as pd

    from mteval.arm_e import analysed, check_lineages

    prereg = json.load(open(os.path.join(os.path.dirname(SRC), "v2", "prereg.json")))
    t = pd.DataFrame({"coherence_ok": [1.0]})
    with pytest.raises(SystemExit):
        analysed(t)
    full = {s: t for s in range(20, 30)}
    with pytest.raises(SystemExit):
        check_lineages({"E": full, "E0": full, "ngram": {s: t for s in range(20, 29)}}, prereg)


def test_ngram_lineage_pool_with_extra_corpus_and_unseen(tmp_path):
    _corpus(tmp_path)
    _pool(tmp_path, "sel1", [ALL["hymn"]], {"unseen": True})
    main(["baseline", "ngram", "--order", "4", "--corpus", str(tmp_path / "train.jsonl"), "--experiment", "main1909",
          "--n", "3", "--seed", "120110000", "--lineage-seed", "20", "--generation", "1", "--unseen",
          "--extra-corpus", str(tmp_path / "sel1"), "--out", str(tmp_path / "ng")])
    rows = [json.loads(l) for l in open(tmp_path / "ng" / "samples" / "index.jsonl")]
    assert all(r["unseen"] is True and r["train_seed"] == 20 and r["generation"] == 1 for r in rows)
    assert rows[0]["extra_corpus"][0]["n"] == 1
    with pytest.raises(SystemExit):  # only the unconditional n-gram lineage takes extra texts
        main(["baseline", "random", "--corpus", str(tmp_path / "train.jsonl"), "--experiment", "main1909", "--n",
              "2", "--extra-corpus", str(tmp_path / "sel1"), "--out", str(tmp_path / "r")])


def test_ngram_lineage_seed_is_computed_not_free(tmp_path):
    _corpus(tmp_path)
    with pytest.raises(SystemExit, match="must be"):
        main(["baseline", "ngram", "--order", "4", "--corpus", str(tmp_path / "train.jsonl"), "--experiment",
              "main1909", "--n", "2", "--seed", "5", "--lineage-seed", "20", "--generation", "1",
              "--out", str(tmp_path / "x")])


def test_unseen_ngram_pool_needs_lineage_seed(tmp_path):
    _corpus(tmp_path)
    with pytest.raises(SystemExit, match="lineage-seed"):
        main(["baseline", "ngram", "--order", "4", "--corpus", str(tmp_path / "train.jsonl"), "--experiment",
              "main1909", "--n", "2", "--unseen", "--out", str(tmp_path / "x")])


def test_v2_protocol_overlay_with_amendments(tmp_path):
    from mtselect.protocol import load, overlay

    here = os.path.join(os.path.dirname(SRC), "v2")
    proto = load(os.path.join(here, "prereg.json"), os.path.join(here, "amendments.json"), require_committed=False)
    assert proto["arm_E"]["window"] == 2 and "window" not in json.load(open(os.path.join(here, "prereg.json")))["arm_E"]
    with pytest.raises(SystemExit):  # a malformed entry is refused
        overlay({"a": {}}, [{"id": "A1", "path": "a.b", "value": 1}])
    with pytest.raises(SystemExit):  # duplicate ids are refused
        overlay({"a": {}}, [dict(id="A1", date="d", path="a.b", value=1, reason="r")] * 2)
    with pytest.raises(SystemExit, match="missing"):
        load(os.path.join(here, "prereg.json"), str(tmp_path / "none.json"), require_committed=False)
    (tmp_path / "p.json").write_text("{}")
    with pytest.raises(SystemExit, match="not committed"):
        load(str(tmp_path / "p.json"), os.path.join(here, "amendments.json"))


def test_descriptors_exclude_a_piece_whose_length_overflows_a_float():
    from fractions import Fraction
    from mtselect.select import descriptors

    p = parse_abc(BLUES_12)
    assert descriptors(p) is not None
    p.bars[-1].length = Fraction(10 ** 400)
    assert descriptors(p) is None
