"""v3 stage 1 runner, piece 2 (mtmodel.s1run): the begin gate, room gating, the G_0 and outcome commands, pools drawn
once. CPU only; nothing is launched (fake room scripts, dry runs, a toy G_0)."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from mtmodel import s1run
from mtmodel.mecha import OUTCOME_N

F2 = {"pool_n": 6000, "keep_n": 1200, "dose": 0.3, "h_rate": 0.5, "rounds": 5, "seeds": [0, 1, 2],
      "pool_seed_base": 300000000, "pool_batch": 128,
      "arm_index": {"A0": 0, "M-a": 1, "M-B": 2, "L0": 3, "ckpt10": 4, "ckpt30": 5}}   # main 1ef0d53 (D-S1)
REPO = Path(__file__).resolve().parents[2]


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                          capture_output=True, text=True).stdout.strip()


def test_the_pick_recipe_is_the_a7_pick_from_its_committed_file():
    r = s1run.pick_recipe(REPO)
    assert (r["pick"], r["block_size"], r["starts"], r["note_q"], r["headers"]) == \
        ("v3s05-2k-note-n-q75", 2048, "note", 0.75, False)


def _begin_repo(tmp_path):
    repo = tmp_path / "repo"
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    (repo / "model" / "src").mkdir(parents=True)
    (repo / "model" / "src" / "x.py").write_text("x = 1\n")
    (repo / "model" / "src" / "mtmodel").mkdir()
    (repo / "model" / "src" / "mtmodel" / "mrun.py").write_text("def combine_canonical(): ...\ndef combined_survivors(): ...\n")
    (repo / "docs" / "v3").mkdir(parents=True)
    (repo / "docs" / "v3" / "PREREGISTRATION.md").write_text(s1run.CANON_HEADING + " (COMMITTED)\n")
    _git(repo, "add", "model/src/x.py", "model/src/mtmodel/mrun.py", "docs/v3/PREREGISTRATION.md")
    _git(repo, "commit", "-q", "-m", "code")
    code = _git(repo, "rev-parse", "HEAD")
    rec = repo / s1run.BEGIN_PATH
    rec.parent.mkdir(parents=True)
    import hashlib
    rec.write_text(json.dumps({"code_commit": code, "twin_sha256": hashlib.sha256(b"null").hexdigest(),  # no docs/v3
                               "filter_checkout": {"commit": code, "filter_sha256": PINS}, "canon_commit": code}))
    return repo, rec, code


PINS = {"eval/src/mtcoh/mecha_filter.py": "a" * 64}


@pytest.fixture(autouse=True)
def _pins_unchanged(monkeypatch):
    """Scratch repos carry no twin: the begin gate's pin check sees the same pins at the checkout's commit and tip."""
    from mtmodel import mecha
    monkeypatch.setattr(mecha, "filter_on_main", lambda repo, twin, commit=None: {"filter_sha256": dict(PINS)})


def test_nothing_runs_without_the_begin_record_on_main_naming_this_code(tmp_path):
    repo, rec, code = _begin_repo(tmp_path)
    with pytest.raises(ValueError, match="not committed on main"):
        s1run.check_begin(repo)
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "begin")
    assert s1run.check_begin(repo)["code_commit"] == code               # the record names its parent's code
    (repo / "docs" / "v3").mkdir(parents=True, exist_ok=True)           # the protocol changes under the run (B2)
    (repo / "docs" / "v3" / "prereg.json").write_text('{"x": 1}')
    (repo / "docs" / "v3" / "amendments.json").write_text("[]")
    _git(repo, "add", "docs/v3")
    _git(repo, "commit", "-q", "-m", "a twin")
    from mtmodel.protocol import effective
    if effective(repo) is not None:
        with pytest.raises(SystemExit, match="effective v3 twin differs"):
            s1run.check_begin(repo)
    _git(repo, "rm", "-q", "docs/v3/prereg.json", "docs/v3/amendments.json")
    _git(repo, "commit", "-q", "-m", "no twin again")
    (repo / "runs").mkdir()
    (repo / "model" / "mecha").mkdir()
    (repo / "model" / "mecha" / "r0.json").write_text("{}")             # round commits move HEAD, not the code
    _git(repo, "add", "model/mecha/r0.json")
    _git(repo, "commit", "-q", "-m", "round 0 commit")
    assert s1run.check_begin(repo)
    (repo / "model" / "src" / "x.py").write_text("x = 2\n")
    with pytest.raises(SystemExit, match="not clean"):                   # an edit in the code trees
        s1run.check_begin(repo)
    _git(repo, "commit", "-q", "-am", "code changed after the begin record")
    with pytest.raises(SystemExit, match="code trees differ"):           # committed code other than the record's
        s1run.check_begin(repo)


def test_begin_record_naming_code_off_this_history_is_refused(tmp_path):
    repo, rec, code = _begin_repo(tmp_path)
    _git(repo, "checkout", "-q", "-b", "side")
    (repo / "model" / "src" / "y.py").write_text("y = 1\n")
    _git(repo, "add", "model/src/y.py")
    _git(repo, "commit", "-q", "-m", "side code")
    side = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "main")
    rec.write_text(json.dumps({**json.loads(rec.read_text()), "code_commit": side}))
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "begin names a side commit")
    with pytest.raises(SystemExit, match="is not on main"):               # audit Q-b
        s1run.check_begin(repo)


def test_room_gate_passes_the_project_caps_and_needs_both_scripts(tmp_path):
    rooms = tmp_path / "release"
    rooms.mkdir()
    (rooms / "project-room.sh").write_text('[ "$MT_PROJECT_CORES/$MT_PROJECT_MEM_G" = 20/140 ] && [ "$1/$2" = 4/32 ]\n')
    (rooms / "scope-room.sh").write_text('[ "$1/$2" = 4/28 ]\n')
    st = s1run.Settings(repo=tmp_path, out=tmp_path / "out", room_dir=rooms)
    assert s1run.room_ok(st, 4, 32)
    assert not s1run.room_ok(st, 4, 33)
    (rooms / "scope-room.sh").write_text("exit 1\n")
    assert not s1run.room_ok(st, 4, 32)
    assert s1run.scope_argv(4, 32, ["py"])[:7] == ["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=32G",
                                                    "-p"]


def test_g0_command_is_the_pick_recipe_at_the_seed_and_keeps_10_and_30_percent(tmp_path):
    st = s1run.Settings(repo=REPO, out=tmp_path)
    argv = s1run.g0_argv(st, tmp_path / "d", tmp_path / "g0" / "s1", 1, s1run.pick_recipe(REPO))
    want = {"--config": str(REPO / s1run.RECIPE), "--starts": "note", "--note-q": "0.75", "--seed": "1",
            "--keep-fracs": "0.1,0.3"}
    assert all(argv[argv.index(k) + 1] == v for k, v in want.items())
    cfg = json.loads((REPO / s1run.RECIPE).read_text())
    assert (cfg["block_size"], cfg["budget_tpp"], cfg["budget_mult"], cfg["keep_fracs"]) == (2048, 20, 1.0, "0.1,0.3")


@pytest.mark.parametrize("kind,s,first,ck", [("A0", 0, 300_990_000, "best.pt"), ("ckpt10", 1, 314_990_000, "frac_0.10.pt"),
                                             ("ckpt30", 2, 325_990_000, "frac_0.30.pt")])
def test_outcome_commands_follow_the_seed_scheme_and_the_pool_layout(tmp_path, kind, s, first, ck):
    st = s1run.Settings(repo=REPO, out=tmp_path, dry_run=True)
    s1run.outcome_g0(st, kind, s, F2)
    line = st.log[-1]
    argv = line.split(": ", 1)[1].split()
    get = lambda k: argv[argv.index(k) + 1]   # noqa: E731
    assert get("--seed") == str(first) and get("--n-total") == str(OUTCOME_N) == "2000"
    assert get("--batch") == "128" and "--refill" in argv and "--unseen" in argv          # 12.2 layout, Q2
    assert get("--temperature") == "1.0" and get("--max-total-tokens") == "2048" and "--prompts" not in argv  # X:1
    assert get("--checkpoint").endswith(f"g0/s{s}/ckpt/{ck}") and get("--run").endswith(f"outcomes/{kind}-s{s}")


def test_a_partial_pool_stops_the_runner(tmp_path):
    st = s1run.Settings(repo=REPO, out=tmp_path)
    pool = tmp_path / "outcomes" / "A0-s0"
    (pool / "samples").mkdir(parents=True)
    (pool / "samples" / "index.jsonl").write_text('{"sample_id": "a"}\n')
    with pytest.raises(SystemExit, match="partial pool"):
        s1run.draw_once(st, "outcome A0 s0", pool, ["x"], OUTCOME_N, {"batch": 128})


def test_check_g0_needs_the_runs_own_10_and_30_percent_checkpoints(tmp_path):
    import torch
    from mtmodel.prepare import prepare
    from mtmodel.tokenizer import save_tokenizer, train_tokenizer
    from mtmodel.corpus import iter_records
    from mtmodel.train import train
    toy = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"
    d = tmp_path / "data"
    d.mkdir()
    save_tokenizer(train_tokenizer([r.get("abc") or r["text"] for r in iter_records([toy], "main1909")], 300),
                   d / "tok.json", "main1909")
    prepare([str(toy)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25)
    run = tmp_path / "g0" / "s1"
    train(dict(run=str(run), data=str(d), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32, micro_batch=4,
               grad_accum=1, max_steps=10, warmup_steps=1, eval_interval=5, eval_iters=1, device="cpu", compile=False,
               dropout=0.0, seed=1, keep_fracs="0.1,0.3"))
    from mtmodel.data import load_meta
    from mtmodel.mround import corpus_inputs
    corpus = corpus_inputs(load_meta(d))
    got = s1run.check_g0(run, 1, corpus)
    assert got["max_steps"] == 10 and len(got["frac_0.10_sha256"]) == 64
    with pytest.raises(SystemExit, match="seed 1, expected 0"):
        s1run.check_g0(run, 0, corpus)
    with pytest.raises(SystemExit, match="not trained on the lineage's corpus"):      # audit P1
        s1run.check_g0(run, 1, {"train": ["0" * 64], "val": corpus["val"]})
    s1run.check_data_corpus(d, corpus)
    with pytest.raises(SystemExit, match="not built from the lineage's corpus"):     # audit P3
        s1run.check_data_corpus(d, {"train": corpus["train"], "val": ["1" * 64]})
    other = torch.load(run / "ckpt" / "frac_0.30.pt", weights_only=False)
    other["step"] = 9
    torch.save(other, run / "ckpt" / "frac_0.30.pt")
    with pytest.raises(SystemExit, match="30% checkpoint"):
        s1run.check_g0(run, 1, corpus)


def test_the_g0_recipe_must_equal_the_pick_runs_config(tmp_path):   # audit P4
    from dataclasses import asdict
    from mtmodel.train import TrainConfig
    cfg = {k: v for k, v in json.loads((REPO / s1run.RECIPE).read_text()).items() if not k.startswith("_")}
    pick = asdict(TrainConfig(**{**cfg, "starts": "note", "note_q": 0.75}))
    f = tmp_path / "config.json"
    f.write_text(json.dumps({"config": pick}))
    assert s1run.check_recipe(REPO, f)["pick_run_config_sha256"] == s1run._sha(f)
    for k, v in (("lr", 2e-3), ("note_q", 0.5), ("block_size", 8192), ("decay_frac", 0.1)):
        f.write_text(json.dumps({"config": {**pick, k: v}}))
        with pytest.raises(SystemExit, match=f"differs from the pick run's config: {{'{k}'"):
            s1run.check_recipe(REPO, f)


def test_data_needs_the_pinned_stage1_tokenizer(tmp_path, monkeypatch):   # audit P2
    from mtmodel import protocol
    st = s1run.Settings(repo=REPO, out=tmp_path, dry_run=True)
    assert s1run._sha(REPO / s1run.TOKENIZER) == protocol.stage1_tokenizer(protocol.effective(REPO))
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: "0" * 64)
    with pytest.raises(SystemExit, match="not the tokenizer the v3 twin pins"):
        s1run.data_step(st, "arm", tmp_path / "t.jsonl", tmp_path / "v.jsonl", {"train": [], "val": []})


def test_the_arms_corpus_comes_from_a_pinned_build_only(tmp_path):   # audit P1
    from mtmodel.protocol import effective
    build = tmp_path / "build"
    (build / "c1750").mkdir(parents=True)
    (build / "c1750" / "train.jsonl").write_text("{}\n")
    (build / "c1750" / "val.jsonl").write_text("{}\n")
    (build / "manifest.json").write_text(json.dumps({"files": {}}))
    with pytest.raises(ValueError, match="not a build the v3 protocol pins"):
        s1run.arm_corpus(build, effective(REPO))


def test_the_btune_config_is_the_committed_twins_design_b():
    from mtmodel import btune
    from mtmodel.protocol import effective
    cfg = json.loads((REPO / "model" / "btune" / "config-v3-stage1.json").read_text())
    assert btune.validate(cfg, effective(REPO))["f2"]["exclude_linked_next"] is True
    assert cfg["f2"]["header_source"] == "g0_train"


def test_filter_checkout_plan_is_a_detached_worktree_with_its_own_venv(tmp_path):
    st = s1run.Settings(repo=REPO, out=tmp_path, dry_run=True)
    main = _git(REPO, "rev-parse", "refs/heads/main")
    got = s1run.filter_checkout(st, main)
    assert got["commit"] == main and got["path"].endswith(f"runs/v3-filter-{main[:12]}")
    assert "--detach" in st.log[-1] and "uv sync --frozen --no-dev" in st.log[-1]
    with pytest.raises(SystemExit, match="not a commit"):
        s1run.filter_checkout(st, "0" * 40)


BUILD = REPO.parent / "v3-grid-code" / "data" / "build" / "c1750v3"


@pytest.mark.skipif(not (BUILD / "c1750" / "train.jsonl").exists(), reason="needs the pinned c1750v3 build on this box")
def test_the_begin_record_names_code_protocol_pins_seeds_and_the_filter_checkout(tmp_path, monkeypatch):
    import sys
    from dataclasses import asdict
    from mtmodel.train import TrainConfig
    monkeypatch.setattr(s1run, "CODE_TREES", ("model/no-such-tree",))   # the test checkout carries uncommitted work
    cfg = {k: v for k, v in json.loads((REPO / s1run.RECIPE).read_text()).items() if not k.startswith("_")}
    pick = tmp_path / "config.json"
    pick.write_text(json.dumps({"config": asdict(TrainConfig(**{**cfg, "starts": "note", "note_q": 0.75}))}))
    st = s1run.Settings(repo=REPO, out=REPO / "runs" / "v3-stage1", build=BUILD, py=sys.executable)
    fc = {"path": "runs/v3-filter-x", "commit": "c" * 40, "python": "runs/v3-filter-x/eval/.venv/bin/python",
          "lock_sha256": "l" * 64}
    real = s1run.interpreter_id
    monkeypatch.setattr(s1run, "interpreter_id", lambda py: real(sys.executable))
    out = tmp_path / "begin.json"
    sup = s1run.supersedes_block(st, ["model/results/v3-stage1-g0.json"])     # main has begin records already
    with pytest.raises(SystemExit, match="repository-relative"):
        s1run.write_begin(st, {**fc, "python": sys.executable}, pick, "7e9c0f0", "1ef0d53", "9fed45e", out,
                          supersedes=sup)
    rec = s1run.write_begin(st, fc, pick, "7e9c0f0", "1ef0d53", "9fed45e", out, supersedes=sup)
    on_main = json.loads(_git(REPO, "show", f"refs/heads/main:{s1run.BEGIN_PATH}"))
    assert rec["supersedes"]["code_commit"] == on_main["code_commit"]      # main's current record is superseded
    with pytest.raises(SystemExit, match="must supersede it"):
        s1run.write_begin(st, fc, pick, "7e9c0f0", "1ef0d53", "9fed45e", out)
    assert rec["canon_commit"].startswith("9fed45e")
    with pytest.raises(SystemExit, match="has no \"### Director's decision: how 12.2 step 2"):
        s1run.check_decision_commit(REPO, "7e9c0f0")                       # before the decision
    text = out.read_text()
    assert Path.home().as_posix() not in text and str(REPO) not in text        # no machine path
    assert rec["code_commit"] == _git(REPO, "rev-parse", "HEAD") and len(rec["seed_table"]) == 171
    assert _git(REPO, "merge-base", "--is-ancestor", rec["f2_commit"], "refs/heads/main") == ""
    assert rec["build"]["train"] == ["d6ff609b2aa8a81b783f33ae39bdb679aa7db40c2042fd3b378b83977999fa65"]
    assert rec["layout"] == {"sampler": "refill", "refill": True, "batch": 128, "unseen": True, "prompt": "X:1",
                             "temperature": 1.0, "max_total_tokens": 2048,
                             "sampler_sha256": s1run._sha(REPO / "model/src/mtmodel/sample.py")}
    assert rec["d_s1_commit"].startswith("1ef0d53") and rec["f2_commit"].startswith("7e9c0f0")
    assert set(rec["readings"]) == {"b_g_seed", "sel_starts"} and ":1092" in rec["readings"]["b_g_seed"]
    with pytest.raises(SystemExit, match="has no \\['D-S1-decision', 'D-S1-arm-index'\\]"):
        s1run.check_record_commit(REPO, "7e9c0f0", ["D-S1-decision", "D-S1-arm-index"])   # before the decision
    with pytest.raises(SystemExit, match="not a commit of main"):
        s1run.check_record_commit(REPO, "0" * 40, [])
    assert rec["pick"]["pick"] == "v3s05-2k-note-n-q75" and rec["out"] == "runs/v3-stage1"
    assert {k: v for k, v in rec["filter_checkout"].items() if k != "interpreter"} == fc
    assert rec["model_interpreter"]["version"].startswith("3.12") and len(rec["model_interpreter"][
        "base_executable_sha256"]) == 64


def test_the_model_python_must_import_this_checkouts_code(tmp_path):
    import sys
    st = s1run.Settings(repo=REPO, out=tmp_path, py=sys.executable)
    assert s1run.check_model_python(st) == (REPO / "model" / "src" / "mtmodel" / "__init__.py").resolve()
    other = tmp_path / "other"
    (other / "model").mkdir(parents=True)
    with pytest.raises(SystemExit, match="imports mtmodel from"):
        s1run.check_model_python(s1run.Settings(repo=other, out=tmp_path, py=sys.executable))


def test_the_interpreters_must_be_the_begin_records(tmp_path):
    import sys
    me = s1run.interpreter_id(sys.executable)
    st = s1run.Settings(repo=REPO, out=tmp_path, py=sys.executable)
    rec = {"model_interpreter": me, "filter_checkout": {"python": "no/such/python", "interpreter": me}}
    with pytest.raises(SystemExit, match="cannot run the interpreter"):   # the filter python is not there
        s1run.check_interpreters(st, rec)
    with pytest.raises(SystemExit, match="not the model interpreter"):
        s1run.check_interpreters(st, {**rec, "model_interpreter": {**me, "version": "3.11"}})


def test_the_begin_gate_confirms_the_pinned_filter_files_at_the_checkout_and_tip(tmp_path, monkeypatch):
    from mtmodel import mecha
    repo, rec, code = _begin_repo(tmp_path)
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "begin")
    assert s1run.check_begin(repo)
    monkeypatch.setattr(mecha, "filter_on_main", lambda repo, twin, commit=None:
                        {"filter_sha256": dict(PINS) if commit else {**PINS, "eval/src/mtcoh/mecha_filter.py": "b" * 64}})
    with pytest.raises(SystemExit, match="pinned filter files differ"):     # main's tip moved off the pins
        s1run.check_begin(repo)
    def refuse(repo, twin, commit=None):
        raise ValueError("main's eval/src/mtcoh/mecha_filter.py is bbbb, the twin pins aaaa")
    monkeypatch.setattr(mecha, "filter_on_main", refuse)
    with pytest.raises(ValueError, match="the twin pins"):
        s1run.check_begin(repo)


def test_a_begin_record_that_cites_no_canonical_decision_is_superseded(tmp_path):   # 9fed45e item 6
    repo, rec, code = _begin_repo(tmp_path)
    r = json.loads(rec.read_text())
    del r["canon_commit"]
    rec.write_text(json.dumps(r))
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "an old begin record")
    with pytest.raises(SystemExit, match="not a commit of main"):
        s1run.check_begin(repo)


def test_the_begin_records_code_must_apply_the_canonical_check(tmp_path):   # audit note on 6d3a299
    repo, rec, code = _begin_repo(tmp_path)
    (repo / "model" / "src" / "mtmodel" / "mrun.py").write_text("def kept_ids(): ...\n")
    _git(repo, "commit", "-q", "-am", "code without (i)")
    old = _git(repo, "rev-parse", "HEAD")
    with pytest.raises(SystemExit, match="does not apply 12.2 \\(i\\)"):
        s1run.check_code_applies_canon(repo, old, code)
    with pytest.raises(SystemExit, match="does not contain the decision"):
        s1run.check_code_applies_canon(repo, code, old)                 # a decision after the code
    s1run.check_code_applies_canon(repo, code, code)


# ------------------------------------------------------------------ the GPU lock (director's ruling, 2026-12-04)
def _probe(lock: Path) -> bool:
    """True when another open file description can take the lock now."""
    import fcntl
    with open(lock, "a") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        fcntl.flock(fh, fcntl.LOCK_UN)
        return True


def test_gpu_steps_hold_the_run_lock_and_cpu_steps_take_none(tmp_path, monkeypatch):
    st = s1run.Settings(repo=tmp_path, out=tmp_path / "out")
    monkeypatch.setattr(s1run, "room_ok", lambda *a: True)
    monkeypatch.setattr(s1run, "gpu_budget", lambda st: 40)
    seen = {}

    def fake_run(argv, cwd=None):
        seen[argv[-1] if argv[-1] != "20" else argv[-3]] = _probe(st.out / s1run.GPU_LOCK)
        return subprocess.CompletedProcess(argv, 0)
    monkeypatch.setattr(s1run.subprocess, "run", fake_run)
    st.out.mkdir(parents=True)
    (st.out / s1run.GPU_LOCK).touch()
    assert s1run.run_scoped(st, "pool", ["sample", "GPU"], 4, 32, gpu=True) == 20
    assert s1run.run_scoped(st, "filter", ["filter", "CPU"], 4, 16) is None
    assert seen == {"GPU": False, "CPU": True}                   # held during the GPU process only
    assert _probe(st.out / s1run.GPU_LOCK)                       # released after it
    log = (st.out / "s1run.log").read_text()
    assert "pool: GPU lock: held (waited 0 s)" in log and "pool: GPU lock: released" in log
    assert "filter: GPU lock" not in log


def test_a_killed_lock_holder_does_not_block_the_other_worker(tmp_path):
    import signal
    import threading
    st = s1run.Settings(repo=tmp_path, out=tmp_path / "out")
    st.out.mkdir(parents=True)
    lock = st.out / s1run.GPU_LOCK
    holder = subprocess.Popen([sys.executable, "-c", "import fcntl, sys, time\n"
                               f"fh = open({str(lock)!r}, 'a'); fcntl.flock(fh, fcntl.LOCK_EX)\n"
                               "print('held', flush=True); time.sleep(600)"], stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline().strip() == "held"
        got = threading.Event()

        def other_worker():
            with s1run.gpu_lock(st, "B-t2-a0 r0 pool"):
                got.set()
        th = threading.Thread(target=other_worker, daemon=True)
        th.start()
        assert not got.wait(1.0)                                 # a live holder blocks it
        holder.send_signal(signal.SIGKILL)                       # killed, never unlocked by itself
        holder.wait(10)
        assert got.wait(10)                                      # the kernel dropped the lock
        th.join(10)
    finally:
        if holder.poll() is None:
            holder.kill()
            holder.wait(10)
    log = (st.out / "s1run.log").read_text()
    assert "B-t2-a0 r0 pool: GPU lock: waiting" in log and "B-t2-a0 r0 pool: GPU lock: held (waited" in log
