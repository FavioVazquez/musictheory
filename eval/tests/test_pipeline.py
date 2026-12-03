"""End-to-end: corpus jsonl -> features -> index -> baselines -> freeze -> report (tiny, self-contained)."""

import json
import os
import random

from fixtures import ALL
from mteval.baselines import generate, write_run
from mteval.cli import main
from mteval.report import check_frozen


def _corpus(tmp_path):
    recs = []
    rnd = random.Random(0)
    names = list(ALL)
    for i in range(60):
        k = names[i % len(names)]
        recs.append({"id": f"fx:{k}:{i}", "source": "fixtures", "composer": f"c{i % 7}", "year": 1700 + 3 * i,
                     "experiments": ["main1909", "calib1890"] if 1700 + 3 * i <= 1890 else ["main1909"],
                     "abc": ALL[k]})
    rnd.shuffle(recs)
    tr, va = recs[:45], recs[45:]
    for name, rs in (("train", tr), ("val", va)):
        with open(tmp_path / f"{name}.jsonl", "w") as fh:
            for r in rs:
                fh.write(json.dumps(r) + "\n")
    return tmp_path / "train.jsonl", tmp_path / "val.jsonl"


def test_end_to_end(tmp_path, monkeypatch):
    train, val = _corpus(tmp_path)
    cf, hf = tmp_path / "corpus.parquet", tmp_path / "held.parquet"
    main(["features", str(train), "--out", str(cf), "--workers", "1"])
    main(["features", str(val), "--out", str(hf), "--workers", "1"])
    idx = tmp_path / "index.npz"
    main(["index", "--corpus", str(train), "--experiment", "main1909", "--out", str(idx)])
    texts = [json.loads(l)["abc"] for l in open(train)]
    # a fake "model" run (shuffled bars) and two baselines
    model = tmp_path / "run_model"
    write_run(str(model), "A", generate("shuffle_bars", texts, 20, seed=5), seed=5,
              extra={"train_seed": 0, "prompt_id": "none"})
    ng = tmp_path / "ngram3"
    main(["baseline", "ngram", "--corpus", str(train), "--experiment", "main1909", "--n", "10", "--order", "3",
          "--out", str(ng)])
    rnd = tmp_path / "random"
    main(["baseline", "random", "--corpus", str(train), "--experiment", "main1909", "--n", "10", "--out", str(rnd)])
    rnd2 = tmp_path / "random_s102"  # a second baseline seed under the same name: concatenated, not replaced
    main(["baseline", "random", "--corpus", str(train), "--experiment", "main1909", "--n", "10", "--seed", "102",
          "--out", str(rnd2)])
    held = tmp_path / "heldout"
    main(["baseline", "heldout_pool", "--corpus", str(val), "--experiment", "main1909", "--out", str(held)])
    empty = tmp_path / "empty_sel"  # an arm C null pool of which the NLL floor kept nothing
    write_run(str(empty), "random", [], seed=101, extra={"train_seed": 101})
    # unfrozen run must be refused
    out = tmp_path / "rep"
    args = ["report", str(model), "--corpus-features", str(cf), "--heldout-features", str(hf), "--index", str(idx),
            "--baseline", f"ngram3={ng}", "--baseline", f"random={rnd}", "--baseline", f"random={rnd2}", "--baseline", f"heldout_pool={held}",
            "--baseline", f"C:empty_sel={empty}", "--corpus-jsonl", str(train),
            "--heldout-jsonl", str(val), "--workers", "1", "--out", str(out)]
    try:
        main(args)
        raise AssertionError("report ran on an unfrozen run")
    except SystemExit as e:
        assert "not frozen" in str(e)
    fz = tmp_path / "frozen"
    fz.mkdir()
    import subprocess

    def git(*a):
        subprocess.run(["git", "-C", str(fz), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                       capture_output=True)

    git("init", "-q")
    main(["freeze", str(model), "--frozen-dir", str(fz)])
    assert not check_frozen(str(model), str(fz))[0]  # written but not committed
    for d in ("ngram3", "random", "random_s102", "heldout"):
        main(["freeze", str(tmp_path / d), "--frozen-dir", str(fz)])
    git("add", ".")
    git("commit", "-qm", "freeze")
    assert check_frozen(str(model), str(fz))[0]
    # a prereg with small permutation/bootstrap counts for speed
    pre = json.load(open(__import__("mteval.cli", fromlist=["x"]).DEFAULT_PREREG))
    pre["n_perm"], pre["n_boot"], pre["originality"]["n_samples_per_group"] = 200, 100, 5
    pre["n_samples_per_arm_per_seed"] = 20
    bd = tmp_path / "build"
    bd.mkdir()
    (bd / "manifest.json").write_text('{"version": "test"}')
    pre["data_build"] = {"version": "test", "manifest_sha256": "0" * 64}
    pf = tmp_path / "prereg.json"
    pf.write_text(json.dumps(pre))
    args += ["--frozen-dir", str(fz), "--build-dir", str(bd)]
    try:  # a build other than the pre-registered one is refused
        main(args + ["--prereg", str(pf)])
        raise AssertionError("report ran on a build that is not the pre-registered one")
    except SystemExit as e:
        assert "pre-registered" in str(e)
    import hashlib

    pre["data_build"]["manifest_sha256"] = hashlib.sha256((bd / "manifest.json").read_bytes()).hexdigest()
    pf.write_text(json.dumps(pre))
    try:  # a baseline dir is checked like a run: the empty pool is not frozen yet
        main(args + ["--prereg", str(pf)])
        raise AssertionError("report ran with an unfrozen baseline")
    except SystemExit as e:
        assert "empty_sel" in str(e) and "not frozen" in str(e)
    main(["freeze", str(empty), "--frozen-dir", str(fz)])
    git("add", ".")
    git("commit", "-qm", "freeze empty")
    facts = os.path.join(os.path.dirname(__file__), "..", "training_facts.json")
    main(args + ["--prereg", str(pf), "--training-facts", facts])
    rep = json.load(open(out / "report.json"))
    # training facts (section 11) and the descriptive per-seed breakdown
    assert [i["id"] for i in rep["training_facts"]["items"]] == ["pre_freeze_syntax_proxy", "empty_selected_pool_handling",
                                                                  "piece_length_cap", "texts_by_run_and_id", "experiment_selection", "calibration_rag_source",
                                                                  "calibration_baseline_scope", "s3_baseline_scope",
                                                                  "size_choice",
                                                                  "control_updates", "undertrained", "seed_spread"]
    seeds = rep["per_seed"]["arms"]["A"]
    assert [r["train_seed"] for r in seeds] == ["0"] and seeds[0]["n"] == rep["primary"]["A"]["n"]
    assert rep["runs"][str(model)]["frozen"]
    assert rep["baseline_dirs"]["random"]["dirs"] == [str(rnd), str(rnd2)] and rep["copy"]["random"]["n"] == 20
    assert "A" in rep["primary"] and set(rep["primary"]["A"]["hypotheses"]) == {"H1", "H2", "H3", "H4", "H5", "H6"}
    # shuffled training bars copy whole bars: copy detector must see long copies
    assert rep["copy"]["model:A"]["copy_bars_max"] >= 4
    assert "originality" in rep and "heldout_pre1910 (baseline)" in rep["originality"]
    assert "A" in rep["success"]
    # v2 Amendment 6 item 10: with a copy-free held-out list, S2 and S4 add a copy-free comparison and every full-set
    # number stays exactly as it was (the copy-free originality draw has its own generator)
    import mteval.report as R

    held_ids = [json.loads(x)["id"] for x in open(val) if x.strip()]
    cf_ids = set(held_ids[: len(held_ids) // 2])
    real_build = R.build_report

    def with_cf(a):
        a.copy_free_ids = cf_ids
        return real_build(a)

    monkeypatch.setattr(R, "build_report", with_cf)
    out_cf = tmp_path / "rep_cf"
    main([x if x != str(out) else str(out_cf) for x in args] + ["--prereg", str(pf), "--training-facts", facts])
    monkeypatch.setattr(R, "build_report", real_build)
    rep_cf = json.load(open(out_cf / "report.json"))
    co, co_cf = rep["primary"]["A"]["cooccurrence"], rep_cf["primary"]["A"]["cooccurrence"]
    assert {k: v for k, v in co_cf.items() if k != "heldout_copy_free"} == co
    assert co_cf["heldout_copy_free"]["n"] == sum(1 for i in held_ids if i in cf_ids)
    o, o_cf = rep["originality"], rep_cf["originality"]
    assert {k: v for k, v in o_cf.items() if "copy-free" not in k} == o
    assert "heldout_pre1910 copy-free (baseline)" in o_cf
    s, s_cf = rep["success"]["A"], rep_cf["success"]["A"]
    assert (not s["S2_cooccurrence_same_pieces"]) <= (not s_cf["S2_cooccurrence_same_pieces"])  # never easier
    assert "copy-free" in (out_cf / "report.md").read_text()
    assert rep["piece_length_cap"] == {"cap_quarters": 100_000, "rows": []}
    # S3 reads only the arm's comparison pool (section 8 scope, section 9 exclusion, never the arm's reference):
    # `random` (fewer than 100 coherent pieces) is listed for description but not used
    pa = rep["primary"]["A"]
    assert set(pa["coherence_ok_share_baselines"]) == set(pa["baseline_pool"])
    assert "random" in pa["coherence_ok_share_not_in_pool"] and "random" not in pa["coherence_ok_share_baselines"]
    assert rep["success"]["A"]["S3_coherence_not_below_baselines"] == (
        pa["coherence_ok_share"] >= max(pa["coherence_ok_share_baselines"].values(), default=0.0))
    # real-music pools stay in the comparison despite < 100 coherent pieces; generated ones do not
    notes = " ".join(rep["notes"])
    assert "baseline heldout_pool:" not in notes and "baseline random:" in notes
    assert "empty_sel" in rep["baseline_dirs"] and "holds 0 pieces" in notes
    md = (out / "report.md").read_text()
    assert rep["analysis_population"]["sizes"]["empty_sel"] == 0 and "empty_sel" not in rep["primary"]["A"]["baseline_pool"]
    # arm C pools: given-but-empty is excluded and listed with its n; pre-registered pools not given are missing
    cp = {r["name"]: r for r in rep["arm_C_pools"]["rows"]}
    assert (cp["empty_sel"]["n"], cp["empty_sel"]["n_coherent"]) == (0, 0)
    assert cp["empty_sel"]["status"].startswith("excluded")
    assert {"ngram3_sel", "random_sel", "heldout_sel"} <= set(rep["arm_C_pools"]["missing"])
    assert cp["heldout_sel"]["status"].startswith("missing")
    sec11 = md.split("## 11.")[1]
    assert sec11.index("### Deviations") < sec11.index("### Implementation notes") < sec11.index("### Training facts")
    assert "`empty_sel` n = 0 kept, 0 coherent" in sec11 and "`heldout_sel`" in sec11.split("Missing (not given")[1]
    assert md.startswith("# Evaluation report")
    # pre-declared examples (prereg section 13): first 10 by sample_id + top 10 by co-occurrence, analysed pieces only
    ex = rep["examples"]["arms"]["A"]
    ids = [r["sample_id"] for r in ex["first_by_id"]]
    assert len(ids) == 10 and ids == sorted(ids)
    cos = [r["cooccurrence_count"] for r in ex["top_cooccurrence"]]
    assert cos == sorted(cos, reverse=True) and all(os.path.exists(r["path"]) for r in ex["first_by_id"])
    # each example names its pool (run dir basename) and its file sits under that pool's samples dir (published layout)
    assert all(r["pool"] == os.path.basename(os.path.normpath(r["run"])) and "/" not in r["pool"]
               and os.path.basename(os.path.dirname(os.path.dirname(r["path"]))) == r["pool"] for r in ex["first_by_id"])
    # rendering: tables + re-render from report.json gives the same markdown
    for t in ("hypotheses", "checklist", "copy", "examples", "trend_fit", "per_seed", "training_facts"):
        assert (out / "tables" / f"{t}.csv").exists()
    for sec in ("## 1. Summary", "## 2. Success checklist", "## 3. Hypotheses", "## 9. Examples", "<!-- WRITE:",
                "### Per training seed (descriptive)", "## 11. Deviations, training facts and limitations", "3.6x fewer updates",
                "deviations and training limitations in section 11"):
        assert sec in md
    main(["render", str(out / "report.json"), "--out", str(tmp_path / "again.md"), "--tables-dir",
          str(tmp_path / "t2"), "--prereg", str(pf)])
    assert (tmp_path / "again.md").read_text() == md
    # calibration B path: same run scored as calib1890 with the direction check
    out2 = tmp_path / "rep_calib"
    main([a if a != str(out) else str(out2) for a in args] + ["--prereg", str(pf), "--experiment", "calib1890",
                                                              "--rag-features", str(cf)])
    rep2 = json.load(open(out2 / "report.json"))
    assert "calibration_B" in rep2 and "A" in rep2["calibration_B"]["arms"]

    # each experiment's report reads only its own rows: a calib1890 report given whole-build tables (main1909-only rows
    # included) must compare against the calib1890 rows alone, floors included (section 10.2 "the calib1890 corpus")
    import pandas as pd

    assert rep["experiment_selection"]["corpus"]["table_rows"] == rep["experiment_selection"]["corpus"]["experiment_rows"]
    cdf, hdf = pd.read_parquet(cf), pd.read_parquet(hf)
    for t in (cdf, hdf):  # every third row becomes main1909-only (as the build's 1891-1909 records are)
        t.loc[t.index[::3], "experiments"] = "main1909"
    cf2, hf2 = tmp_path / "corpus2.parquet", tmp_path / "held2.parquet"
    cdf.to_parquet(cf2)
    hdf.to_parquet(hf2)
    out2 = tmp_path / "rep_calib"
    swap = {str(out): str(out2), str(cf): str(cf2), str(hf): str(hf2)}
    main([swap.get(x, x) for x in args] + ["--prereg", str(pf), "--experiment", "calib1890"])
    rep2 = json.load(open(out2 / "report.json"))
    is_cal = cdf["experiments"].astype(str).str.contains("calib1890")
    assert rep2["experiment_selection"]["corpus"] == {"table_rows": len(cdf), "experiment_rows": int(is_cal.sum())}
    assert 0 < is_cal.sum() < len(cdf)
    hcal = hdf[hdf["experiments"].astype(str).str.contains("calib1890")]
    assert rep2["experiment_selection"]["heldout"]["experiment_rows"] == len(hcal) < len(hdf)
    q = pre["coherence"]["floor_percentile_of_heldout"] / 100
    for m, v in rep2["coherence_floors"].items():  # floors from the calib1890 held-out rows only
        assert v == float(hcal[m].quantile(q)), m

def test_texts_for_matches_run_and_id_not_id_alone(tmp_path):
    """Baseline sample ids repeat across seed dirs (and a selected null pool shares ids with its source pool), so the
    classifier and originality inputs for a group must come from that group's own dirs only."""
    from types import SimpleNamespace

    import pandas as pd

    from mteval.io import iter_run
    from mteval.report import _texts_for

    a, b = tmp_path / "base-random-s0", tmp_path / "base-random-s1"
    write_run(str(a), "random", ["X:1\nK:C\nC D E F|\n", "X:1\nK:C\nG A B c|\n"], seed=101)
    write_run(str(b), "random", ["X:1\nK:C\nz4|\n", "X:1\nK:C\nc B A G|\n"], seed=102)
    ids_a = [it.id for it in iter_run(str(a))]
    assert ids_a == [it.id for it in iter_run(str(b))]  # the collision this guards against
    args = SimpleNamespace(runs=[], baseline=[f"random={a}", f"random={b}"], heldout_jsonl=None)
    df = pd.DataFrame({"id": ids_a[:1], "run": [str(a)]})
    got = _texts_for(df, args, "random")
    assert [(it.id, it.abc) for it in got] == [(ids_a[0], "X:1\nK:C\nC D E F|\n")]


def test_select_experiment_uses_the_experiments_field():
    """calib1890 is a subset of the build: its report must compare against calib1890 records only (section 10.2)."""
    import pandas as pd

    from mteval.report import select_experiment

    t = pd.DataFrame({"id": list("abcd"), "experiments": ["main1909,calib1890", "main1909", None, "main1909, calib1890"]})
    assert list(select_experiment(t, "calib1890")["id"]) == ["a", "d"]
    assert list(select_experiment(t, "main1909")["id"]) == ["a", "b", "d"]
    assert list(select_experiment(t.drop(columns="experiments"), "calib1890")["id"]) == list("abcd")
