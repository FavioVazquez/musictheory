"""v3 stage 1 round runner (mtmodel.mrun), end to end on CPU: two rounds of an M-a lineage and its outcome, with tiny
models, a scratch repository for the round commits, made-up pools of toy-corpus pieces (the sampler is replaced; the
scorer, the round data, G's and H's fine-tunes are the real code) and a stub filter that writes eval's record format.
Also the G fine-tune's command against 12.2 step 4's numbers."""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from mtmodel import btune, mecha, mrun, s1run
from mtmodel.corpus import iter_records, unseen_mark_line
from mtmodel.data import load_meta
from mtmodel.mround import corpus_inputs
from mtmodel.prepare import prepare
from mtmodel.tokenizer import save_tokenizer, train_tokenizer
from mtmodel.train import train

TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"
SRC = Path(__file__).resolve().parents[1] / "src"
REPO = Path(__file__).resolve().parents[2]
TINY = {"preset": "tiny", "n_layer": 2, "n_head": 2, "n_embd": 32, "block_size": 32, "micro_batch": 4, "grad_accum": 2,
        "lr": 0.001, "dropout": 0.0, "compile": False, "eval_iters": 1, "log_interval": 1, "warmup_steps": 1,
        "keep_fracs": "0.1,0.3"}
STUB = '''import hashlib, json, sys
from pathlib import Path
here = Path(__file__).resolve().parents[3]
prov = json.loads((here / "stub_prov.json").read_text())
a = sys.argv[1:]
if a[0] == "pool-sha":
    p = Path(a[a.index("--pool") + 1]) / "samples" / "index.jsonl"
    print(hashlib.sha256(p.read_bytes()).hexdigest())
    sys.exit(0)
rd = Path(a[a.index("--round-dir") + 1])
ids = [json.loads(x)["sample_id"] for x in open(rd / "pool" / "samples" / "index.jsonl") if x.strip()]
rec = {"filter": "mtcoh.mecha_filter", "filter_sha256": prov["filter"], "eval_commit": prov["commit"],
       "inputs": json.loads((rd / "inputs.json").read_text()), "val_p90": 9.9, "thresholds": {"val_p90": 9.9},
       "selection_record_sha256": prov["sel"], "selection_numbers_sha256": prov["num"],
       "survivors": ids[1:], "rejected": {"floor": 1}, "rejected_ids": {"floor": ids[:1]}, "n_pool": len(ids)}
Path(a[a.index("--out") + 1]).write_text(json.dumps(rec))
'''


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                          capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    (repo / ".gitignore").write_text("runs/\n")
    (repo / "model" / "configs").mkdir(parents=True)
    (repo / "model" / "configs" / "tiny.json").write_text(json.dumps(TINY))
    (repo / "model" / "src" / "mtmodel").mkdir(parents=True)
    (repo / "model" / "src" / "mtmodel" / "sample.py").write_bytes((SRC / "mtmodel" / "sample.py").read_bytes())
    _git(repo, "add", ".gitignore", "model/configs/tiny.json", "model/src/mtmodel/sample.py")
    _git(repo, "commit", "-q", "-m", "w")
    out = repo / "runs" / "v3-stage1"
    st = s1run.Settings(repo=repo, out=out, build=tmp_path / "build", recipe="model/configs/tiny.json", device="cpu")
    data = s1run.data_dirs(st)["arm"]
    data.mkdir(parents=True)
    save_tokenizer(train_tokenizer([r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")], 300),
                   data / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(data / "tok.json"), 32, str(data), val_frac=0.25, augment_epochs=3)
    g0 = s1run.g0_run(st, "s0")
    train({**TINY, "run": str(g0), "data": str(data), "max_steps": 10, "eval_interval": 5, "device": "cpu", "seed": 0})
    corpus = corpus_inputs(load_meta(data))
    build = tmp_path / "build"
    (build / "c1750").mkdir(parents=True)
    (build / "c1750" / "train.jsonl").write_text("{}\n")
    (build / "manifest.json").write_text(json.dumps({"files": {"c1750/train.jsonl": hashlib.sha256(b"{}\n").hexdigest()}}))
    val = tmp_path / "val.jsonl"
    recs = [r for r in iter_records([TOY], "main1909") if r.get("abc")][:3]
    val.write_text("".join(json.dumps({"id": r["id"], "abc": r["abc"]}) + "\n" for r in recs))
    # the stub filter checkout and its provenance
    code = tmp_path / "code"
    (code / "eval" / "src" / "mtcoh").mkdir(parents=True)
    (code / "eval" / "src" / "mtcoh" / "__init__.py").write_text("")
    (code / "eval" / "src" / "mtcoh" / "mecha_filter_arm.py").write_text(STUB)
    pins = {p: hashlib.sha256(p.encode()).hexdigest() for p in mecha.FILTER_PINS}
    pins[mecha.ENTRY_FILES["arm"]] = hashlib.sha256((code / mecha.ENTRY_FILES["arm"]).read_bytes()).hexdigest()
    prov = {"main_commit": "c" * 40, "filter_sha256": pins,
            "data_sha256": {"selection_record_sha256": "e" * 64, "selection_numbers_sha256": "7" * 64}}
    (code / "stub_prov.json").write_text(json.dumps({"filter": pins[mecha.FILTER_FILES["arm"]], "commit": "c" * 40,
                                                      "sel": "e" * 64, "num": "7" * 64}))
    monkeypatch.setattr(mecha, "filter_on_main", lambda repo, twin, commit=None: prov)
    monkeypatch.setattr(mecha, "check_filter_checkout", lambda code, py, prov: Path(py))
    monkeypatch.setattr(mecha, "_no_cache", lambda py, d: [str(py), "-B"])     # the stub needs PYTHONPATH (no -I)
    monkeypatch.setattr(btune, "check_repo", lambda repo: Path(repo))
    monkeypatch.setattr(s1run, "pick_recipe", lambda repo: {"starts": "work", "note_q": 0.5})
    monkeypatch.setenv("PYTHONPATH", f"{SRC}{os.pathsep}{code / 'eval' / 'src'}")
    abcs = [r["abc"] for r in iter_records([TOY], "main1909") if r.get("abc")]
    calls = []
    noncanon = {"at": set()}          # pool indices whose piece gets a comment line (non-canonical ABC)

    def fake_scoped(st_, name, argv, cores, mem_g, gpu=False, cwd=None):
        calls.append((name, argv, cores, mem_g, gpu, str(cwd) if cwd else None))
        if "mtmodel.sample" in argv:     # a made-up pool: toy pieces, the sampler's row format, unseen
            pool = Path(argv[argv.index("--run") + 1])
            n, seed = int(argv[argv.index("--n-total") + 1]), int(argv[argv.index("--seed") + 1])
            (pool / "samples").mkdir(parents=True)
            rows = []
            for i in range(n):
                sid = f"{pool.parent.name}-{pool.name}-s{seed + i}"
                abc = abcs[i % len(abcs)]
                if i in noncanon["at"]:
                    abc = abc.replace("\n", "\n% a comment line\n", 1)
                (pool / "samples" / f"{sid}.abc").write_text(unseen_mark_line(pool.name) + abc)
                rows.append(json.dumps({"sample_id": sid, "seed": seed + i, "unseen": True, "prompt_id": None,
                                        "batch": int(argv[argv.index("--batch") + 1]), "refill": True,
                                        "temperature": 1.0, "max_total_tokens": 2048, "top_k": 0, "top_p": 1.0,
                                        "min_p": 0.0}) + "\n")
            (pool / "samples" / "index.jsonl").write_text("".join(rows))
            return None
        m = argv.index("-m")
        assert argv[1:m] == ["-B", "-X", f"pycache_prefix={(st_.out / 'tmp' / 'pyc-model-empty').resolve()}"] or \
            "mtcoh" in argv[m + 1]                                    # model steps read no bytecode (audit L-b)
        if argv[m + 1] in ("mtmodel.train", "mtmodel.hft"):              # in-process: the scratch repo is allowed
            import importlib
            importlib.import_module(argv[m + 1]).main(argv[m + 2:])
            return None
        r = subprocess.run([sys.executable, *argv[1:]], cwd=cwd or SRC.parent, capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-2000:]
        return None
    monkeypatch.setattr(mrun, "run_scoped", fake_scoped)
    monkeypatch.setattr(s1run, "run_scoped", fake_scoped)
    f2 = {"pool_n": 6, "keep_n": 3, "dose": 0.3, "h_rate": 0.5, "rounds": 2, "g_finetune_tokens": 512,
          "h_step_tokens": 256, "h0": "gen0", "seeds": [0, 1, 2], "pool_seed_base": 300_000_000, "pool_batch": 2,
          "arm_index": {"A0": 0, "M-a": 1, "M-B": 2, "L0": 3, "ckpt10": 4, "ckpt30": 5}, "l0_run": "v3-c1750"}
    cfg = {"name": "M-a-s0", "experiment": "c1750", "prereg_dir": "docs/v3", "mode": "arm", "arm": "M-a",
           "ranker": "h_nll", "f2": f2, "build": str(build), "val_jsonl": str(val)}
    g0rec = s1run.check_g0(g0, 0, corpus)
    L = mrun.Lineage(cfg=cfg, lid="M-a-s0", s=0, t=None, a=1, f=0, g0=g0 / "ckpt" / "best.pt", g0_record=g0rec,
                     corpus=corpus, corpus_data=data, val_jsonl=val, dir=out / "mecha" / "M-a-s0")
    begin = {"filter_checkout": {"path": str(code), "python": sys.executable, "commit": "c" * 40}}
    return {"st": st, "L": L, "begin": begin, "repo": repo, "calls": calls, "prov": prov, "noncanon": noncanon}


def test_a_lineage_runs_its_rounds_commits_each_and_draws_its_outcome(world):
    st, L, repo = world["st"], world["L"], world["repo"]
    mrun.run_lineage(st, L, world["begin"], {})
    for k in range(2):
        rd = mrun.rdir(L, k)
        kept = json.loads((rd / "kept.json").read_text())["kept"]
        assert len(kept) == 3 and json.loads((rd / "round_record.json").read_text())["filter_entry"] == \
            "mtcoh.mecha_filter_arm"
        c = mrun.commit_path(st, L, k)
        assert _git(repo, "ls-files", "--", mrun.rel(st, c)) and not _git(repo, "status", "--porcelain", "--",
                                                                          mrun.rel(st, c))
        rec = json.loads(c.read_text())
        assert rec["kept"]["path"].startswith("runs/") and "/" + str(repo) not in c.read_text()  # no machine path
        assert (rd / "data" / "meta.json").exists() and json.loads((rd / "data" / "meta.json").read_text())[
            "mecha"]["lineage"] == "M-a-s0"
        g = mrun.rdir(L, k + 1) / "G"
        cfgj = json.loads((g / "config.json").read_text())
        assert cfgj["config"]["seed"] == 1000 * 0 + k and cfgj["config"]["mix"] == "abc=0.7,sel=0.3"
        assert cfgj["init_weights"]["sha256"] == s1run._sha(mrun.g_ckpt(L, k))
        h = json.loads((mrun.rdir(L, k + 1) / "H" / "hft.json").read_text())
        assert h["round"] == k and h["h_in_sha256"] == s1run._sha(mrun.h_ckpt(L, k))
    seeds = [json.loads(x)["seed"] for x in open(mrun.rdir(L, 1) / "pool" / "samples" / "index.jsonl")]
    assert seeds[0] == mecha.pool_seed(300_000_000, 0, 1, 1, 0)                 # f 0, a 1 (M-a), j = round 1
    out = st.out / "outcomes" / "M-a-s0"
    rec = json.loads((out / "pool_record.json").read_text())
    assert rec["seeds"] == list(mecha.outcome_seeds(300_000_000, 0, 1)) and rec["n"] == 2000
    assert rec["checkpoint_sha256"] == s1run._sha(mrun.g_ckpt(L, 2))            # from G_R
    pr = json.loads((mrun.rdir(L, 0) / "pool" / "pool_record.json").read_text())
    assert pr["layout"] == mecha.pool_layout({"pool_batch": 2}, s1run._sha(SRC / "mtmodel" / "sample.py"))
    assert json.loads(mrun.commit_path(st, L, 0).read_text())["pool"]["pool_record_sha256"] == \
        s1run._sha(mrun.rdir(L, 0) / "pool" / "pool_record.json")
    names = [c[0] for c in world["calls"]]
    assert names.index("M-a-s0 r0 filter") < names.index("M-a-s0 r0 G") < names.index("M-a-s0 r1 pool")
    filt = [c for c in world["calls"] if c[0].endswith("filter")]
    assert all(c[5] and c[2:4] == (4, 16) for c in filt)                       # run in the checkout, 4 cores
    h0 = [c for c in world["calls"] if c[0] == "M-a-s0 r0 H"][0][1]
    assert h0[h0.index("--h0-sha256") + 1] == L.g0_record["best_sha256"]       # H_0 from the checked G_0 (K4)
    calls_before = len(world["calls"])
    mrun.run_lineage(st, L, world["begin"], {})                                 # resumable: nothing left to do
    assert len(world["calls"]) == calls_before


def test_a_kept_list_that_is_not_the_ranked_survivors_is_never_committed(world):   # audit K6
    st, L = world["st"], world["L"]
    prov, fc = world["prov"], world["begin"]["filter_checkout"]
    mrun.val_step(st, L)
    rd = mrun.rdir(L, 0)
    rd.mkdir(parents=True)
    mrun.pool_step(st, L, 0)
    mrun.score(st, "c0", L.g0, rd / "pool", rd / "c0_nll.jsonl")
    mrun.score(st, "h", L.g0, rd / "pool", rd / "h_nll.jsonl")
    rr = mrun.filter_step(st, L, 0, prov, fc)
    mrun.rank_step(st, L, 0, prov, rr)
    k = json.loads((rd / "kept.json").read_text())
    k["kept"] = list(reversed(k["kept"]))
    (rd / "kept.json").write_text(json.dumps(k))
    with pytest.raises(SystemExit, match="not rank\\(the checked survivors\\)"):
        mrun.commit_step(st, L, 0, prov, rr)
    assert not mrun.commit_path(st, L, 0).exists()


def test_g_fine_tune_command_is_step_4_at_the_frozen_values(tmp_path, monkeypatch):
    st = s1run.Settings(repo=REPO, out=REPO / "runs" / "x")
    f2 = {"g_finetune_tokens": 20_185_088, "dose": 0.3}
    L = mrun.Lineage(cfg={"f2": f2, "ranker": "h_nll"}, lid="B-t1-a3", s=None, t=1, a=3, f=6, g0=Path("g0.pt"),
                     g0_record={}, corpus={}, corpus_data=Path("d"), val_jsonl=Path("v"), dir=tmp_path / "B-t1-a3")
    argv = mrun.g_argv(st, L, 2)
    get = lambda k: argv[argv.index(k) + 1]   # noqa: E731
    assert get("--max-steps") == "77" and get("--lr") == "0.0001" and get("--warmup-frac") == "0.1"
    assert get("--decay-frac") == "0.2" and get("--mix") == "abc=0.7,sel=0.3" and get("--budget-tpp") == "0"
    assert get("--seed") == str(1000 * 6 + 2) and get("--starts") == "note" and get("--note-q") == "0.75"
    assert get("--init-weights").endswith("r2/G/ckpt/latest.pt") and get("--run").endswith("r3/G")
    with pytest.raises(SystemExit, match="not whole steps"):
        mrun.g_argv(st, mrun.Lineage(**{**L.__dict__, "cfg": {"f2": {**f2, "g_finetune_tokens": 1000}}}), 0)


def test_pd_pieces_are_scored_without_their_v3h_line(tmp_path):
    split = tmp_path / "split"
    (split / "t1").mkdir(parents=True)
    (split / "t1" / "next.jsonl").write_text(json.dumps({"id": "a", "abc": "X:1\n%v3h voices=4 bars=b1 metre=3/4\nK:C\nC|\n"}) + "\n")
    st = s1run.Settings(repo=tmp_path, out=tmp_path / "out")
    p = mrun.stripped_next(st, split, 1)
    assert json.loads(p.read_text())["abc"] == "X:1\nK:C\nC|\n"


def test_the_b_pick_needs_the_split_stamp_on_main(tmp_path):
    from mtmodel.protocol import effective
    st = s1run.Settings(repo=REPO, out=tmp_path)
    split = tmp_path / "split"
    split.mkdir()
    (split / "splits.json").write_text("{}")
    stamp = tmp_path / "stamp.json"
    stamp.write_text("{}")
    with pytest.raises(ValueError, match="not inside the project repository|not committed on main"):
        mrun.b_pick(st, effective(REPO), split, stamp, REPO / "model" / "btune" / "config-v3-stage1.json", {},
                    {"filter_checkout": {"commit": "x"}})


def test_a_finished_g_run_must_be_this_lineages_round(world):   # audit R1
    st, L = world["st"], world["L"]
    mrun.run_lineage(st, L, world["begin"], {})
    other = mrun.Lineage(**{**L.__dict__, "lid": "L0-s0", "cfg": {**L.cfg, "arm": "L0", "ranker": "shuffle"},
                            "dir": L.dir.parent / "L0-s0"})
    other.dir.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copytree(mrun.rdir(L, 1), mrun.rdir(other, 1))          # M-a-s0's round 0 fine-tune, same G_0
    with pytest.raises(SystemExit, match="not L0-s0's G_k fine-tune"):
        mrun.g_step(st, other, 0)
    assert not _git(world["repo"], "status", "--porcelain", "--untracked-files=all")   # the lock leaves no file


def test_a_coherence_record_must_name_this_lineages_final_pool(world, tmp_path):   # audit B1
    import shutil
    st, L, repo = world["st"], world["L"], world["repo"]
    mrun.run_lineage(st, L, world["begin"], {})
    shutil.copytree(st.out / "outcomes" / "M-a-s0", L.dir / "final")       # a final pool with its frozen layout
    want = hashlib.sha256((L.dir / "final" / "samples" / "index.jsonl").read_bytes()).hexdigest()   # the stub's sha
    main = _git(repo, "rev-parse", "main")
    coh = tmp_path / "coh.json"
    coh.write_text(json.dumps({"pool_manifest_sha256": want, "eval_commit": main, "share": 0.9,
                               "reference_share": 0.9}))
    got = mrun.check_coherence(st, L, coh, world["begin"], world["prov"])
    assert got["final_pool_manifest_sha256"] == want and got["eval_commit"] == main
    coh.write_text(json.dumps({"pool_manifest_sha256": "0" * 64, "eval_commit": main}))
    with pytest.raises(SystemExit, match="not the coherence record of M-a-s0's final pool"):
        mrun.check_coherence(st, L, coh, world["begin"], world["prov"])
    coh.write_text(json.dumps({"pool_manifest_sha256": want, "eval_commit": "f" * 40}))
    with pytest.raises(SystemExit, match="not a commit of main"):
        mrun.check_coherence(st, L, coh, world["begin"], world["prov"])


def test_the_dry_run_is_scaled_down_on_scratch_seeds_and_kept_apart(tmp_path, monkeypatch):   # audits D1, D2
    from mtmodel import btune as bt
    from mtmodel.protocol import effective
    twin = effective(REPO)
    corpus = {"train": ["a" * 64], "val": ["b" * 64], "tokenizer": "t" * 64}
    monkeypatch.setattr(mrun, "arm_corpus", lambda build, twin: corpus)
    monkeypatch.setattr(bt, "checkpoint_inputs", lambda ck: {"train": ["a" * 64], "val": ["b" * 64],
                                                             "checkpoint_sha256": "c" * 64})
    branch = {"name": "claude/model-stage1-dryrun"}
    real_git = mrun._git
    monkeypatch.setattr(mrun, "_git", lambda repo, *a: subprocess.CompletedProcess(a, 0, branch["name"] + "\n", "")
                        if a[:2] == ("rev-parse", "--abbrev-ref") else real_git(repo, *a))
    g0 = tmp_path / "best.pt"
    g0.write_bytes(b"x")
    st = s1run.Settings(repo=REPO, out=REPO / mrun.DRY_OUT, build=tmp_path, commit_dir=mrun.DRY_COMMITS)
    L = mrun.dry_lineage(st, twin, g0, tmp_path / "data", tmp_path / "val.jsonl")
    f2 = L.cfg["f2"]
    assert (f2["pool_n"], f2["keep_n"], f2["rounds"], f2["pool_seed_base"]) == (256, 51, 1, mrun.DRY_BASE)
    assert f2["dose"] == twin["mechanism_a"]["dose"] and f2["g_finetune_tokens"] == 20_185_088
    assert L.lid == "dryrun-M-a-s0" and L.dir.name == "dryrun-M-a-s0"     # never a stage 1 lineage's name (D1)
    lo, hi = mrun.pool_range(L, 0)
    assert hi < 1_337_000_000 and lo >= 380_000_000                       # outside stage 1 and the stage 0.5 pools
    assert mrun.commit_path(st, L, 0).relative_to(REPO).parts[:4] == ("model", "mecha", "commits", "dryrun")
    for out, cd in ((REPO / "runs" / "v3-stage1", mrun.DRY_COMMITS), (REPO / "runs" / "v3-stage1" / "dry", mrun.DRY_COMMITS),
                    (REPO / mrun.DRY_OUT, "model/mecha/commits/v3-stage1")):
        with pytest.raises(SystemExit, match="its own out dir"):
            mrun.dry_lineage(s1run.Settings(repo=REPO, out=out, build=tmp_path, commit_dir=cd), twin, g0,
                             tmp_path / "data", tmp_path / "val.jsonl")
    with pytest.raises(SystemExit, match="overlap a protocol range"):
        mrun.dry_lineage(st, twin, g0, tmp_path / "data", tmp_path / "val.jsonl", base=300_000_000)
    branch["name"] = "claude/model-stage1-run"
    with pytest.raises(SystemExit, match="named \\*-dryrun"):
        mrun.dry_lineage(st, twin, g0, tmp_path / "data", tmp_path / "val.jsonl")


def test_a_non_canonical_piece_is_never_ranked_kept_or_trained_on(world):   # 12.2 (i), director's ruling
    st, L = world["st"], world["L"]
    world["noncanon"]["at"] = {0, 2}            # 0: the stub filter rejects it (floor) too; 2: an eval survivor
    mrun.run_lineage(st, L, world["begin"], {})
    for k in range(2):
        rd = mrun.rdir(L, k)
        ids = [json.loads(x)["sample_id"] for x in open(rd / "pool" / "samples" / "index.jsonl")]
        comb = json.loads((rd / "combined.json").read_text())
        bad = {ids[0], ids[2]}
        assert comb["rejected"]["canonical"] == 2 and comb["rejected"]["floor"] == 0   # (i) charged first
        assert comb["eval_rejected"] == {"floor": 1} and comb["eval_survivors_n"] == 5
        assert set(comb["survivors"]) == set(ids[1:]) - bad
        kept = json.loads((rd / "kept.json").read_text())["kept"]
        assert not bad & set(kept) and len(kept) == 3
        sel = json.loads((rd / "data" / "sel_pieces.json").read_text())["sample_ids"]
        assert not bad & set(sel)
        cr = json.loads(mrun.commit_path(st, L, k).read_text())
        assert cr["combined_sha256"] == s1run._sha(rd / "combined.json")
        assert cr["filter_counts"]["eval"] == {"floor": 1} and cr["filter_counts"]["combined"]["canonical"] == 2


def test_the_combined_survivors_are_the_texts_and_whatever_the_order(tmp_path):
    import random
    from mtmodel import mecha as mc
    pool = tmp_path / "pool"
    (pool / "samples").mkdir(parents=True)
    abcs = [r["abc"] for r in iter_records([TOY], "main1909") if r.get("abc")]
    rng = random.Random(7)
    ids = [f"p{i:02d}" for i in range(20)]
    canon = {sid: rng.random() < 0.7 for sid in ids}
    for i, sid in enumerate(ids):
        abc = abcs[i % len(abcs)] if canon[sid] else abcs[i % len(abcs)].replace("\n", "\n% c\n", 1)
        (pool / "samples" / f"{sid}.abc").write_text(abc)
    (pool / "samples" / "index.jsonl").write_text("".join(json.dumps({"sample_id": x}) + "\n" for x in ids))
    for trial in range(5):
        first = {sid: rng.choice([None, *mc.FILTER_ORDER]) for sid in ids}          # eval's first failed check
        rec = {"survivors": [x for x in ids if first[x] is None],
               "rejected_ids": {r: [x for x in ids if first[x] == r] for r in mc.FILTER_ORDER},
               "rejected": {r: sum(first[x] == r for x in ids) for r in mc.FILTER_ORDER}}
        got = mrun.combine_canonical(pool, rec)
        assert got["survivors"] == [x for x in ids if first[x] is None and canon[x]]   # the AND, in pool order
        for x in ids:
            want = "canonical" if not canon[x] else first[x]
            assert (x in got["survivors"]) == (want is None)
            if want:
                assert x in got["rejected_ids"][want]
        assert got["rejected"]["canonical"] == sum(not c for c in canon.values()) == got["canonical_failed"]
        assert got["order"] == ["canonical", *mc.FILTER_ORDER]


def test_the_unseen_mark_is_stripped_before_the_canonical_check(tmp_path):   # 9fed45e detail (2)
    pool = tmp_path / "pool"
    (pool / "samples").mkdir(parents=True)
    abc = [r["abc"] for r in iter_records([TOY], "main1909") if r.get("abc")][0]
    (pool / "samples" / "a.abc").write_text(unseen_mark_line("pool") + abc)          # canonical, with its mark
    (pool / "samples" / "index.jsonl").write_text(json.dumps({"sample_id": "a"}) + "\n")
    from mtmodel.corpus import check_canonical_abc
    with pytest.raises(Exception):
        check_canonical_abc(unseen_mark_line("pool") + abc, "a")                     # unstripped, it would fail
    got = mrun.combine_canonical(pool, {"survivors": ["a"], "rejected_ids": {}, "rejected": {}})
    assert got["survivors"] == ["a"] and got["rejected"]["canonical"] == 0


def test_an_unreadable_sample_stops_the_round_by_name(tmp_path):
    pool = tmp_path / "pool"
    (pool / "samples").mkdir(parents=True)
    (pool / "samples" / "a.abc").write_bytes(b"X:1\n\xff\xfe\n")
    (pool / "samples" / "index.jsonl").write_text(json.dumps({"sample_id": "a"}) + "\n")
    with pytest.raises(SystemExit, match="sample a cannot be read"):
        mrun.combine_canonical(pool, {"survivors": ["a"], "rejected_ids": {}, "rejected": {}})


# ------------------------------------------- the B filter's inputs across repositories (director's ruling, 2026-12-04)
def _stamp_world(tmp_path, commit_stamp=True):
    """A runner repo with the stamp, and a filter checkout (its own git repo) that holds a copy at HEAD or not."""
    runner = tmp_path / "runner"
    _git(tmp_path, "init", "-q", "-b", "main", str(runner))
    st_rel = "model/btune/stamps/v3-stage1.json"
    (runner / "model/btune/stamps").mkdir(parents=True)
    (runner / st_rel).write_text('{"splits_sha256": "s"}\n')
    _git(runner, "add", st_rel)
    _git(runner, "commit", "-q", "-m", "stamp")
    code = tmp_path / "checkout"
    _git(tmp_path, "init", "-q", "-b", "main", str(code))
    (code / "eval").mkdir()
    (code / "eval" / "x.py").write_text("x = 1\n")
    _git(code, "add", "eval/x.py")
    if commit_stamp:
        (code / "model/btune/stamps").mkdir(parents=True)
        (code / st_rel).write_text((runner / st_rel).read_text())
        _git(code, "add", st_rel)
    _git(code, "commit", "-q", "-m", "checkout")
    st = s1run.Settings(repo=runner, out=runner / "runs" / "v3-stage1")
    L = mrun.Lineage(cfg={"mode": "B", "btune_stamp": str(runner / st_rel)}, lid="B-t0-a0", s=None, t=0, a=0, f=5,
                     g0=Path("g0"), g0_record={}, corpus={}, corpus_data=Path("d"), val_jsonl=Path("v"), dir=tmp_path)
    return st, L, code, st_rel


def test_the_b_filter_gets_the_checkouts_own_committed_copy_of_the_stamp(tmp_path):
    st, L, code, st_rel = _stamp_world(tmp_path)
    assert mrun.checkout_stamp(st, L, code) == code / st_rel
    (code / st_rel).write_text('{"splits_sha256": "other"}\n')                # edited in the checkout, HEAD unchanged
    with pytest.raises(SystemExit, match="not the stamp check_stamp verified"):
        mrun.checkout_stamp(st, L, code)
    _git(code, "commit", "-q", "-am", "another stamp")                         # committed there, but other bytes
    with pytest.raises(SystemExit, match="not the stamp check_stamp verified"):
        mrun.checkout_stamp(st, L, code)


def test_a_filter_checkout_that_predates_the_stamp_is_refused(tmp_path):
    st, L, code, st_rel = _stamp_world(tmp_path, commit_stamp=False)
    with pytest.raises(SystemExit, match="predates the stamp"):
        mrun.checkout_stamp(st, L, code)
    (code / st_rel).parent.mkdir(parents=True)
    (code / st_rel).write_text((st.repo / st_rel).read_text())                  # an uncommitted copy: still refused
    with pytest.raises(SystemExit, match="predates the stamp"):
        mrun.checkout_stamp(st, L, code)


def test_filter_command_b_needs_the_checkout_stamp_and_arm_is_unchanged(tmp_path):
    pyc = tmp_path / "pyc"
    pyc.mkdir()
    b = {"mode": "B", "build": "BUILD", "btune_split": "SPLIT", "window": 1, "btune_stamp": "RUNNER/stamp.json"}
    with pytest.raises(ValueError, match="checkout's own copy of the btune stamp"):
        mecha.filter_command(b, tmp_path / "r0", "py", pyc)
    argv = mecha.filter_command(b, tmp_path / "r0", "py", pyc, stamp=Path("CHECKOUT/stamp.json"))
    assert argv[argv.index("--btune-stamp") + 1] == "CHECKOUT/stamp.json" and "RUNNER/stamp.json" not in argv
    arm = mecha.filter_command({"mode": "arm", "build": "BUILD"}, tmp_path / "r0", "py", pyc)
    assert "--btune-stamp" not in arm and arm[6] == "mtcoh.mecha_filter_arm"
