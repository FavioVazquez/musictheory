"""v3 design B: mt-prepare reads one stamped btune window's g0_train / g0_val outside data/build/ only on its proven
path (director's ruling 2026-12-04): the corpus guard's exact allow-list, check_btune_inputs (begin record's build,
stamp, re-derivation, exact paths and sha256s, every record byte-identical to the pinned build's c_train), the meta,
and the re-begin rule. CPU only, made-up c1750 records."""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from mtmodel import btune, prepare as prep, protocol, s1run
from mtmodel.corpus import LeakageError, build_dirs_of, check_experiment_source, iter_records, stamped_split_inputs
from mtmodel.tokenizer import save_tokenizer, train_tokenizer


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _recs(n=16):
    out = []
    for i in range(n):
        bars = "".join(f"CDEF GABc|c2B2 A2G{(i + j) % 7}|\n" for j in range(3 + i % 5))
        out.append({"id": f"c{i:02d}", "abc": f"X:1\nM:4/4\nL:1/8\nK:C\n{bars}", "year": 1650,
                    "experiments": ["c1750"], "expc_v142_split": "train", "expc_availability_year": 1650})
    return out


@pytest.fixture
def world(tmp_path, monkeypatch):
    build = tmp_path / "data" / "build" / "c1750v3"
    (build / "c1750").mkdir(parents=True)
    lines = [json.dumps(r) for r in _recs()]
    (build / "c1750" / "train.jsonl").write_text("".join(x + "\n" for x in lines))
    (build / "manifest.json").write_text(json.dumps({"files": {"c1750/train.jsonl": _sha(build / "c1750" / "train.jsonl")}}))
    split = tmp_path / "runs" / "split"
    (split / "t0").mkdir(parents=True)
    (split / "t0" / "g0_train.jsonl").write_text("".join(x + "\n" for x in lines[:12]))
    (split / "t0" / "g0_val.jsonl").write_text("".join(x + "\n" for x in lines[12:]))

    def write_splits():
        row = {"t": "1550-1599", "g0_train_sha256": _sha(split / "t0" / "g0_train.jsonl"),
               "g0_val_sha256": _sha(split / "t0" / "g0_val.jsonl")}
        (split / "splits.json").write_text(json.dumps({"transitions": [row]}))
    write_splits()
    stamp = tmp_path / "stamp.json"
    stamp.write_text("{}")
    repo = tmp_path / "repo"
    (repo / "model" / "results").mkdir(parents=True)
    (repo / prep.BEGIN_RECORD).write_text(json.dumps({"build": {"manifest_sha256": _sha(build / "manifest.json")}}))
    monkeypatch.setattr(btune, "committed_on_main_file", lambda p, repo, what: Path(p))
    monkeypatch.setattr(btune, "check_repo", lambda repo: Path(repo))       # tested in test_btune
    monkeypatch.setattr(btune, "check_pin", lambda man, twin: None)
    monkeypatch.setattr(btune, "check_stamp", lambda split, stamp, repo: {})
    monkeypatch.setattr(btune, "verify_split", lambda split, cfg, twin, build: {})
    monkeypatch.setattr(protocol, "effective", lambda repo: {})
    args = dict(split=str(split), stamp=str(stamp), window=0, build=str(build), btune_config="cfg", repo=str(repo))
    return {"build": build, "split": split, "args": args, "write_splits": write_splits, "repo": repo}


def _io(w):
    return [str(w["split"] / "t0" / "g0_train.jsonl")], [str(w["split"] / "t0" / "g0_val.jsonl")]


def test_the_guard_admits_only_the_proven_window_files(world):
    tr, va = _io(world)
    with pytest.raises(LeakageError, match="a copy elsewhere would skip the freeze gate"):
        check_experiment_source(tr[0], "c1750")
    with stamped_split_inputs({tr[0]: world["build"], va[0]: world["build"]}):
        check_experiment_source(tr[0], "c1750")
        check_experiment_source(va[0], "c1750")
        assert world["build"] in build_dirs_of(tr[0])                    # the build's held-out sets still apply
        other = world["split"] / "t0" / "other.jsonl"
        other.write_text("")
        with pytest.raises(LeakageError, match="skip the freeze gate"):
            check_experiment_source(other, "c1750")                     # any other non-build path: refused
        with pytest.raises(LeakageError, match="already set"):
            stamped_split_inputs({}).__enter__()
    with pytest.raises(LeakageError, match="skip the freeze gate"):    # cleared after the context
        check_experiment_source(tr[0], "c1750")


def test_every_record_must_be_a_byte_identical_copy_of_the_builds_c_train(world):
    tr, va = _io(world)
    got = prep.check_btune_inputs(tr, va, **world["args"])
    assert got["records_proven"] == 16 and got["window"] == 0 and got["build_manifest_sha256"] == _sha(
        world["build"] / "manifest.json")
    for where in ("g0_train.jsonl", "g0_val.jsonl"):                     # one altered record anywhere -> refused
        f = world["split"] / "t0" / where
        good = f.read_text()
        lines = good.splitlines()
        rec = json.loads(lines[1])
        rec["abc"] = rec["abc"].replace("CDEF", "CDEG", 1)
        lines[1] = json.dumps(rec)
        f.write_text("".join(x + "\n" for x in lines))
        world["write_splits"]()                                          # even with splits.json naming the change
        with pytest.raises(LeakageError, match="is not byte-identical to a c_train record"):
            prep.check_btune_inputs(tr, va, **world["args"])
        f.write_text(good)
        world["write_splits"]()
    f = world["split"] / "t0" / "g0_val.jsonl"
    f.write_text(f.read_text() + json.dumps({**_recs()[0], "id": "zz"}) + "\n")   # a record the build lacks
    world["write_splits"]()
    with pytest.raises(LeakageError, match="'zz' is not byte-identical"):
        prep.check_btune_inputs(tr, va, **world["args"])


def test_paths_shas_and_the_begin_records_build_are_checked(world):
    tr, va = _io(world)
    with pytest.raises(LeakageError, match="--val must be exactly"):
        prep.check_btune_inputs(tr, tr, **world["args"])
    (world["split"] / "t0" / "g0_train.jsonl").write_text((world["split"] / "t0" / "g0_train.jsonl").read_text() + "\n")
    with pytest.raises(LeakageError, match="not the file the stamped splits.json names"):
        prep.check_btune_inputs(tr, va, **world["args"])
    world["write_splits"]()
    (world["repo"] / prep.BEGIN_RECORD).write_text(json.dumps({"build": {"manifest_sha256": "0" * 64}}))
    with pytest.raises(LeakageError, match="not the build the begin record names"):
        prep.check_btune_inputs(tr, va, **world["args"])


def test_prepare_on_the_stamped_path_records_the_window_in_meta(world, tmp_path):
    tr, va = _io(world)
    texts = [r["abc"] for r in _recs()]
    save_tokenizer(train_tokenizer(texts, 300), tmp_path / "tok.json", "c1750")
    with pytest.raises(LeakageError, match="skip the freeze gate"):    # without the proof: refused, as before
        prep.prepare(tr, va, "c1750", str(tmp_path / "tok.json"), 64, str(tmp_path / "plain"))
    meta = prep.prepare(tr, va, "c1750", str(tmp_path / "tok.json"), 64, str(tmp_path / "out"), btune=world["args"])
    on_disk = json.loads((tmp_path / "out" / "meta.json").read_text())
    assert on_disk["btune"]["window"] == 0 and "build_dir" not in on_disk["btune"] and on_disk == json.loads(
        json.dumps(meta))
    from mtmodel.mround import corpus_inputs
    assert corpus_inputs(on_disk) == {"train": [_sha(tr[0])], "val": [_sha(va[0])]}   # the window's files
    with pytest.raises(LeakageError, match="skip the freeze gate"):    # the allow-list ended with the call
        list(iter_records(tr, "c1750"))
    f = world["split"] / "t0" / "g0_val.jsonl"                           # prepare runs the proof itself (audit E2)
    lines = f.read_text().splitlines()
    lines[0] = lines[0].replace("CDEF", "CDEG", 1)
    f.write_text("".join(x + "\n" for x in lines))
    world["write_splits"]()
    with pytest.raises(LeakageError, match="not byte-identical"):
        prep.prepare(tr, va, "c1750", str(tmp_path / "tok.json"), 64, str(tmp_path / "out2"), btune=world["args"])


def test_duplicate_ids_in_c_train_are_refused(world):   # audit E3
    tr, va = _io(world)
    ct = world["build"] / "c1750" / "train.jsonl"
    ct.write_text(ct.read_text() + ct.read_text().splitlines()[0] + "\n")
    (world["build"] / "manifest.json").write_text(json.dumps({"files": {"c1750/train.jsonl": _sha(ct)}}))
    (world["repo"] / prep.BEGIN_RECORD).write_text(json.dumps({"build": {"manifest_sha256": _sha(world["build"] / "manifest.json")}}))
    with pytest.raises(LeakageError, match="duplicate record id 'c00'"):
        prep.check_btune_inputs(tr, va, **world["args"])


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                          capture_output=True, text=True).stdout.strip()


def test_a_rebegin_supersedes_mains_previous_record_and_changes_only_the_allowed_files(tmp_path):   # E1
    repo = tmp_path / "r"
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    m = repo / "model" / "src" / "mtmodel"
    m.mkdir(parents=True)
    for f in ("prepare.py", "corpus.py", "s1run.py", "mrun.py"):
        (m / f).write_text("x = 1\n")
    _git(repo, "add", "model")
    _git(repo, "commit", "-q", "-m", "old code")
    old = _git(repo, "rev-parse", "HEAD")
    begin = repo / s1run.BEGIN_PATH
    begin.parent.mkdir(parents=True)
    begin.write_text(json.dumps({"code_commit": old}))
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "first begin")
    first = _sha(begin)
    assert s1run.previous_begin(repo, first) is None
    s1run.check_rebegin(repo, {"code_commit": old}, first)                # the first record supersedes none
    with pytest.raises(SystemExit, match="main has no earlier one"):
        s1run.check_rebegin(repo, {"code_commit": old, "supersedes": {}}, first)
    for f in ("prepare.py", "corpus.py", "s1run.py"):
        (m / f).write_text("x = 2\n")
    _git(repo, "commit", "-q", "-am", "allowed")
    ok = _git(repo, "rev-parse", "HEAD")
    sup = {"begin_sha256": first, "code_commit": old, "ran_under": {}}
    s1run.check_rebegin(repo, {"code_commit": ok, "supersedes": sup})     # being written over the first
    with pytest.raises(SystemExit, match="must supersede it"):            # opt-out is refused
        s1run.check_rebegin(repo, {"code_commit": ok})
    with pytest.raises(SystemExit, match="not the begin record's previous version"):   # a claim off main's history
        s1run.check_rebegin(repo, {"code_commit": ok, "supersedes": {**sup, "code_commit": ok}})
    begin.write_text(json.dumps({"code_commit": ok, "supersedes": sup}))
    _git(repo, "commit", "-q", "-am", "second begin")
    s1run.check_rebegin(repo, json.loads(begin.read_text()), _sha(begin))   # on main: previous = the first
    (m / "mrun.py").write_text("x = 2\n")
    _git(repo, "commit", "-q", "-am", "not allowed")
    bad = _git(repo, "rev-parse", "HEAD")
    sup2 = {"begin_sha256": _sha(begin), "code_commit": ok, "ran_under": {}}
    with pytest.raises(SystemExit, match="outside the allowed files: \\['model/src/mtmodel/mrun.py'\\]"):
        s1run.check_rebegin(repo, {"code_commit": bad, "supersedes": sup2})
    (repo / "model" / "results" / "made.json").write_text("{}")
    _git(repo, "add", "model/results/made.json")
    _git(repo, "commit", "-q", "-m", "a record made under it")
    with pytest.raises(SystemExit, match="not the record made under"):
        s1run.check_rebegin(repo, {"code_commit": ok, "supersedes": {**sup2, "code_commit": ok,
                                                                     "ran_under": {"model/results/made.json": "0" * 64}}})


def test_the_stamped_path_needs_the_codes_own_repository(world, monkeypatch):
    from mtmodel import btune as bt
    monkeypatch.undo()
    tr, va = _io(world)
    with pytest.raises(ValueError, match="is not the repository this code runs from"):
        prep.check_btune_inputs(tr, va, **world["args"])


# ------------------------------------------- the sweep: every check relaxed on cpu or under a test-only flag, off cpu
def _prepared(world, tmp_path, name="out"):
    tr, va = _io(world)
    texts = [r["abc"] for r in _recs()]
    tok = tmp_path / "tok.json"
    if not tok.exists():
        save_tokenizer(train_tokenizer(texts, 300), tok, "c1750")
    prep.prepare(tr, va, "c1750", str(tok), 64, str(tmp_path / name), btune=world["args"])
    return tmp_path / name, json.loads((tmp_path / name / "meta.json").read_text())


@pytest.mark.parametrize("device", ["cuda", "cuda:0", "cpu"])
def test_mt_train_re_proves_btune_data_on_every_device(world, tmp_path, monkeypatch, device):
    from mtmodel.train import check_v3_data
    data, meta = _prepared(world, tmp_path)
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    got = check_v3_data(meta, data / "meta.json", [], device)
    assert got["btune"]["window"] == 0 and got["btune"]["records_proven"] == 16
    f = world["split"] / "t0" / "g0_train.jsonl"                         # a record altered after the prepare
    lines = f.read_text().splitlines()
    lines[3] = lines[3].replace("CDEF", "CDEG", 1)
    f.write_text("".join(x + "\n" for x in lines))
    world["write_splits"]()
    with pytest.raises(LeakageError, match="not byte-identical"):
        check_v3_data(meta, data / "meta.json", [], device)


def test_btune_meta_must_name_its_proof_and_the_pinned_tokenizer(world, tmp_path, monkeypatch):
    from mtmodel.train import check_v3_data
    data, meta = _prepared(world, tmp_path)
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: "0" * 64)
    with pytest.raises(SystemExit, match="not the tokenizer the v3 twin pins"):
        check_v3_data(meta, data / "meta.json", [], "cuda")
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    bad = json.loads(json.dumps(meta))
    del bad["btune"]["args"]["stamp"]
    with pytest.raises(SystemExit, match="does not name"):
        check_v3_data(bad, data / "meta.json", [], "cuda")
    bad = json.loads(json.dumps(meta))
    bad["inputs"]["val"][0]["sha256"] = "1" * 64
    with pytest.raises(SystemExit, match="not the proven window files"):
        check_v3_data(bad, data / "meta.json", [], "cuda")


def test_data_with_no_build_input_and_no_btune_block_is_refused_off_cpu():
    from mtmodel.train import check_v3_data
    meta = {"inputs": {"train": [{"path": "/x/toy.jsonl", "sha256": "a" * 64}]}, "tokenizer": {"sha256": "t" * 64}}
    for device in ("cuda", "cuda:1", "mps"):
        with pytest.raises(SystemExit, match="no input from a data/build corpus"):
            check_v3_data(meta, Path("meta.json"), [], device)
    assert check_v3_data(meta, Path("meta.json"), [], "cpu") is None    # the one relaxation: toy data, tests only
    assert check_v3_data(meta, Path("meta.json"), [("main", {})], "cuda") is None   # build data: its own gates


def test_a_rounds_data_on_a_btune_window_is_re_proved_too(world, tmp_path, monkeypatch):
    """mround.build_round_data copies the window's meta (inputs and btune block), so G's fine-tune in a B round goes
    through the same re-proof off cpu."""
    from mtmodel.train import check_v3_data
    data, meta = _prepared(world, tmp_path)
    round_meta = {**json.loads(json.dumps(meta)), "mecha": {"lineage": "B-t0-a0"},
                  "streams": {**meta["streams"], "sel": {}}}
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    assert check_v3_data(round_meta, data / "meta.json", [], "cuda")["btune"]["window"] == 0


def test_the_plan_modes_run_nothing(tmp_path, monkeypatch):
    """s1run / mrun --dry-run skip the begin and data gates because they execute nothing: run_scoped only prints."""
    calls = []
    monkeypatch.setattr(s1run.subprocess, "run", lambda *a, **k: calls.append(a) or (_ for _ in ()).throw(
        AssertionError("a plan mode ran a command")))
    st = s1run.Settings(repo=tmp_path, out=tmp_path / "out", dry_run=True)
    assert s1run.run_scoped(st, "x", ["python", "-m", "mtmodel.train"], 4, 32, gpu=True) is None
    assert not calls and "plan x:" in st.log[-1] and not (tmp_path / "out").exists()


def test_train_itself_gates_off_cpu(world, tmp_path, monkeypatch):
    """train() on device cuda (no GPU here): proven B data passes the docs/v3 gate and fails only later, at CUDA;
    unpinned toy data stops at the gate."""
    from mtmodel.train import train
    data, meta = _prepared(world, tmp_path)
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    base = dict(preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=64, micro_batch=2, grad_accum=1,
                max_steps=1, warmup_steps=1, eval_interval=1, eval_iters=1, compile=False, dropout=0.0,
                prereg_dir="docs/v3", device="cuda", starts="work")
    with pytest.raises(BaseException) as e:
        train({**base, "run": str(tmp_path / "g-b"), "data": str(data)})
    assert "no input from a data/build corpus" not in str(e.value)       # past the gate: it stops at CUDA
    toy = tmp_path / "toy"
    (toy).mkdir()
    tm = json.loads(json.dumps(meta))
    del tm["btune"]
    for f in (data).iterdir():
        if f.name != "meta.json":
            (toy / f.name).symlink_to(f)
    (toy / "meta.json").write_text(json.dumps(tm))
    with pytest.raises(SystemExit, match="no input from a data/build corpus"):
        train({**base, "run": str(tmp_path / "g-toy"), "data": str(toy)})


def test_btune_streams_must_be_the_files_prepare_wrote(world, tmp_path, monkeypatch):   # audit T-a
    from mtmodel.train import check_v3_data
    data, meta = _prepared(world, tmp_path)
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    sums = meta["btune"]["stream_files_sha256"]
    assert sums and all(len(h) == 64 for h in sums.values())
    f = data / sorted(meta["btune"]["stream_files_sha256"])[0]
    b = bytearray(f.read_bytes())
    b[0] ^= 1
    f.write_bytes(bytes(b))
    with pytest.raises(SystemExit, match="stream files changed"):
        check_v3_data(meta, data / "meta.json", [], "cuda")


def test_btune_streams_list_only_the_hashed_files(world, tmp_path, monkeypatch):   # audit note on 0bd2a7e
    from mtmodel.train import check_v3_data
    data, meta = _prepared(world, tmp_path)
    monkeypatch.setattr(protocol, "stage1_tokenizer", lambda eff: meta["tokenizer"]["sha256"])
    assert check_v3_data(meta, data / "meta.json", [], "cuda")
    extra = json.loads(json.dumps(meta))
    extra["streams"]["abc"]["train"]["files"] = extra["streams"]["abc"]["train"]["files"] + ["train_abc_extra.bin"]
    with pytest.raises(SystemExit, match="streams are not the files mt-prepare hashed"):
        check_v3_data(extra, data / "meta.json", [], "cuda")
    sel = json.loads(json.dumps(meta))
    sel["streams"]["sel"] = {"train": {"files": ["train_sel_e0.bin"]}}  # a round's sel stream: hashed elsewhere
    assert check_v3_data(sel, data / "meta.json", [], "cuda")


def test_mecha_and_mrun_may_change_only_in_the_re_begin_that_supersedes_84063821(tmp_path, monkeypatch):
    repo = tmp_path / "r"
    _git(tmp_path, "init", "-q", "-b", "main", str(repo))
    m = repo / "model" / "src" / "mtmodel"
    m.mkdir(parents=True)
    for f in ("mecha.py", "mrun.py", "prepare.py"):
        (m / f).write_text("x = 1\n")
    _git(repo, "add", "model")
    _git(repo, "commit", "-q", "-m", "old code")
    old = _git(repo, "rev-parse", "HEAD")
    begin = repo / s1run.BEGIN_PATH
    begin.parent.mkdir(parents=True)
    begin.write_text(json.dumps({"code_commit": old}))
    _git(repo, "add", s1run.BEGIN_PATH)
    _git(repo, "commit", "-q", "-m", "begin")
    prev = _sha(begin)
    for f in ("mecha.py", "mrun.py"):
        (m / f).write_text("x = 2\n")
    _git(repo, "commit", "-q", "-am", "mecha + mrun")
    new = _git(repo, "rev-parse", "HEAD")
    rec = {"code_commit": new, "supersedes": {"begin_sha256": prev, "code_commit": old, "ran_under": {}}}
    with pytest.raises(SystemExit, match="outside the allowed files"):         # any other superseded record: refused
        s1run.check_rebegin(repo, rec)
    blobs = {f"model/src/mtmodel/{f}": _git(repo, "rev-parse", f"{new}:model/src/mtmodel/{f}")
             for f in ("mecha.py", "mrun.py")}
    monkeypatch.setitem(s1run.REBEGIN_ALLOWED_ONCE, prev, blobs)
    s1run.check_rebegin(repo, rec)                                             # superseding that one record: allowed
    (m / "mrun.py").write_text("x = 3\n")                                     # a later edit of an allowed-once file
    _git(repo, "commit", "-q", "-am", "mrun again")
    later = {**rec, "code_commit": _git(repo, "rev-parse", "HEAD")}
    with pytest.raises(SystemExit, match="not the blob allowed once"):          # audit Rb-1
        s1run.check_rebegin(repo, later)
    real = s1run.REBEGIN_ALLOWED_ONCE["84063821a5267edfc947d0e34f6c30c1ff5da43b976fa36b43d942065f2180b5"]
    assert sorted(real) == ["model/src/mtmodel/mecha.py", "model/src/mtmodel/mrun.py"]
