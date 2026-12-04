"""v3 M7 (docs/v3/PREREGISTRATION.md 3.2): the stage 0.5 gate and choice on synthetic numbers, the exact-grid and
provenance checks (audit of db46266, MED 1 and MED 3), voices = 0 and threshold rounding (director 2026-12-03)."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest

from mtmodel import stage05 as s5

H = lambda c: c * 64  # noqa: E731  (a sha256-shaped placeholder)
MAN, TOK = H("a"), H("b")
REF = {"c_val_coherent": {"R": 0.80, "N": 0.70},
       "c_train": [{"tokens": 100, "notes": 1, "voices": 1}, {"tokens": 200, "notes": 1, "voices": 2},
                   {"tokens": 400, "notes": 2, "voices": 4}, {"tokens": 3000, "notes": 0.5, "voices": 6}],
       "provenance": {"adapter": "mtcoh.stage05", "adapter_sha256": H("c"), "build_manifest_sha256": MAN,
                      "splits": {"c1750/val.jsonl": H("d"), "c1750/train.jsonl": H("e")}, "tokens_sha256": H("f"),
                      "tokenizer_sha256": TOK}}


SEED = 1337


def samples(n=500, coh=(0.85, 0.75), lengths=None, voices=None, cap_hits=0, seed=SEED):
    lengths = lengths or [100] * 22 + [200] * 22 + [400] * 45 + [2048] * 11
    voices = voices or [1] * 22 + [2] * 22 + [4] * 45 + [5] * 11
    return [{"seed": seed * 1_000_000 + i, "tokens": lengths[i % len(lengths)], "cap_hit": i < cap_hits,
             "voices": voices[i % len(voices)], "coherent": {"R": i < coh[0] * n, "N": i < coh[1] * n}}
            for i in range(n)]


def ck_sha(name):
    return hashlib.sha256(f"ckpt {name}".encode()).hexdigest()


def run(name, ctx=2048, starts="work", headers=False, bpb=1.0, q=None, **kw):
    return {"name": name, "context": ctx, "starts": starts, "headers": headers, "bpb": bpb,
            "note_q": (0.5 if starts == "note" else None) if q is None else q, "samples": samples(**kw),
            "provenance": {"adapter": "mtcoh.stage05", "adapter_sha256": H("c"), "run_dir": f"runs/{name}",
                           "index_sha256": H("1"), "val_bpb_sha256": H("2"), "checkpoint_sha256": ck_sha(name),
                           "build_manifest_sha256": MAN, "tokenizer_sha256": TOK}}


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def training_runs(root: Path, runs: list[dict], samples_root: Path | None = None, **over) -> Path:
    """Fake training runs and gate pools matching each run (or, with over, contradicting its labels):
    config.json (with data_meta_sha256), the data meta.json (pinned build, A1 tokenizer, v3h), ckpt/best.pt,
    val_bpb.json, and samples_root/<run>/samples/index.jsonl. Each run's provenance hashes and bpb are set from the
    files written. Returns root; samples go to samples_root (default root.parent / "gate")."""
    samples_root = samples_root or root.parent / "gate"
    for r in runs:
        name = Path(r["provenance"]["run_dir"]).name
        d = root / name
        (d / "ckpt").mkdir(parents=True, exist_ok=True)
        (d / "ckpt" / "best.pt").write_bytes(f"ckpt {r['name']}".encode())
        data = d / "data"
        data.mkdir(exist_ok=True)
        meta = {"v3h": None if r["headers"] else {"stripped": {"train": 1}}, "tokenizer": {"sha256": TOK},
                "inputs": {"train": [{"path": "x", "manifest_sha256": MAN}], "val": [{"path": "y", "manifest_sha256": MAN}]}}
        (data / "meta.json").write_text(json.dumps(meta))
        cfg = {"block_size": r["context"], "starts": r["starts"], "note_q": r["note_q"] or 0.5, "seed": SEED,
               "data": str(data), **over.get(r["name"], {})}
        (d / "config.json").write_text(json.dumps({"config": cfg, "data_meta_sha256": _sha((data / "meta.json").read_bytes())}))
        vb = {"bpb": r["bpb"], "checkpoint_sha256": r["provenance"]["checkpoint_sha256"], "val_sha256": H("d")}
        (d / "val_bpb.json").write_text(json.dumps(vb))
        idx = samples_root / name / "samples" / "index.jsonl"
        idx.parent.mkdir(parents=True, exist_ok=True)
        idx.write_text("".join(json.dumps({"seed": s["seed"], "n_piece_tokens": s["tokens"], "stopped_at_eos": not s["cap_hit"],
                                           "batch": 128, "refill": True,
                                           "checkpoint_sha256": r["provenance"]["checkpoint_sha256"]}) + "\n"
                               for s in r["samples"]))
        r["provenance"]["index_sha256"] = _sha(idx.read_bytes())
        r["provenance"]["val_bpb_sha256"] = _sha((d / "val_bpb.json").read_bytes())
    return root

CELLS = [("work", False), ("work", True), ("note", False), ("note", True)]


def grid(contexts=(2048, 8192), bpb=None, **over):
    out = []
    for c in contexts:
        for s, h in CELLS:
            name = f"{c}-{s}-{'h' if h else 'n'}"
            out.append(run(name, c, s, h, (bpb or {}).get(name, 1.0), **over.get(name, {})))
    return out


def test_ks_and_tv_arithmetic_and_rounding():
    assert s5.ks_weighted([1, 2, 3], [1, 2, 3], [1, 1, 1]) == pytest.approx(0)
    assert s5.ks_weighted([1, 1, 1, 1], [1, 9], [1, 3]) == pytest.approx(0.75)
    assert s5.tv({"1": 1.0}, {"2": 1.0}) == 1.0 and s5.voice_bin(7) == "5+" and s5.voice_bin(0) == "0"
    assert 0.65 - 0.5 > 0.15 and s5.at_most(0.65 - 0.5, 0.15) and not s5.at_most(0.150000001, 0.15)
    assert s5.at_least(0.77, 0.80 - 0.03)
    with pytest.raises(ValueError):
        s5.voice_bin(-1)


def test_a_ks_of_exactly_015_passes_the_gate():
    # 20 samples, 13 of length 100 (F = 0.65) against a reference with F = 0.5 at 100: KS = 0.65 - 0.5
    ref = {**REF, "c_train": [{"tokens": 100, "notes": 1, "voices": 1}, {"tokens": 5000, "notes": 1, "voices": 1}]}
    smp = [{"tokens": 100 if i < 13 else 5000, "cap_hit": False, "voices": 1, "coherent": {"R": True, "N": True}}
           for i in range(20)]   # the gate itself does not count samples; check_grid does
    g = s5.gate({**run("x"), "context": 8192, "samples": smp}, ref)
    assert g["ks"] == 0.65 - 0.5 and g["ks"] > 0.15 and g["pass"]


def test_each_gate_at_its_threshold():
    assert s5.gate(run("a"), REF)["pass"]
    assert not s5.gate(run("b", coh=(0.76, 0.75)), REF)["pass"]
    assert s5.gate(run("b2", coh=(0.77, 0.67)), REF)["pass"]
    assert not s5.gate(run("c", lengths=[100] * 100), REF)["pass"]
    assert not s5.gate(run("d", voices=[1] * 100), REF)["pass"]
    hits = s5.gate(run("e", cap_hits=150), REF)
    assert hits["cap_share"] == 0.30 and not hits["pass"] and hits["cap_hits"] == 150


def test_zero_voice_samples_are_their_own_bin_counted_never_a_crash():
    v = [1] * 22 + [2] * 22 + [4] * 45 + [5] * 11
    base = s5.gate(run("a", voices=v), REF)
    zero = s5.gate(run("z", voices=[0] * 3 + v[3:]), REF)
    assert zero["voices_0"] == 15 and base["voices_0"] == 0 and zero["tv_voices"] > base["tv_voices"]


def test_cap_hits_are_left_out_of_the_coherent_share():
    smp = samples(cap_hits=50)
    for s in smp[:50]:
        s["coherent"] = {"R": False, "N": False}
    assert s5.gate({**run("x"), "samples": smp}, REF)["coherent_R"] == pytest.approx(75 / 90)


def test_order_and_the_one_percent_rule_on_the_full_grid():
    bpb = {"2048-work-n": 1.00, "2048-work-h": 0.995, "2048-note-n": 0.985, "2048-note-h": 0.99,
           "8192-work-n": 0.90, "8192-work-h": 0.99, "8192-note-n": 0.99, "8192-note-h": 0.80}
    res = s5.choose(grid(bpb=bpb, **{"8192-work-n": {"coh": (0.5, 0.5)}}), REF)
    assert res["order"][:4] == ["2048-work-n", "2048-work-h", "2048-note-n", "2048-note-h"]
    acts = {st["name"]: st["action"].split()[0] for st in res["steps"]}
    assert acts["2048-work-n"] == "pick" and acts["2048-work-h"] == "kept" and acts["2048-note-n"] == "replaces"
    assert acts["8192-work-n"] == "out" and res["pick"] == "8192-note-h"
    assert res["pick_run_dir"] == "runs/8192-note-h" and res["grid"] == {"contexts": [2048, 8192], "redesign": False,
                                                                         "note_q": 0.5}
    near = {**{k: 1.0 for k in bpb}, "2048-work-n": 1.0, "2048-note-h": 0.991}
    assert s5.choose(grid(bpb=near), REF)["pick"] == "2048-work-n"          # 0.9% lower: not enough


def test_only_the_exact_grid_is_accepted():
    g = grid()
    with pytest.raises(ValueError, match="not the stage 0.5 grid"):
        s5.choose(g[:-1], REF)                                                # a dropped run
    with pytest.raises(ValueError, match="need --with-16k"):
        s5.choose(g + grid((16384,)), REF)
    assert s5.choose(g + grid((16384,)), REF, with_16k=True)["grid"]["contexts"] == [2048, 8192, 16384]
    with pytest.raises(ValueError, match="not the stage 0.5 grid"):
        s5.choose(g + grid((16384,))[:2], REF, with_16k=True)                  # a partial 16k level
    with pytest.raises(ValueError, match="not the stage 0.5 grid"):
        s5.choose([{**r, "context": 4096} if r["context"] == 8192 else r for r in g], REF)
    dup = [dict(r) for r in g]
    dup[1]["name"] = dup[0]["name"]
    with pytest.raises(ValueError, match="duplicate run names"):
        s5.choose(dup, REF)
    with pytest.raises(ValueError, match="one run per cell"):
        s5.choose(g + [{**g[0], "name": "again"}], REF)


def test_note_q_per_run_and_the_redesign_round():
    with pytest.raises(ValueError, match="note_q 0.75"):
        s5.choose(grid(**{"2048-note-h": {"q": 0.75}}), REF)
    first = s5.choose(grid(), REF)
    redesign = grid(**{n: {"q": 0.75} for n in ("2048-note-n", "2048-note-h", "8192-note-n", "8192-note-h")})
    assert s5.choose(redesign, REF, redesign=True, first_round=first)["grid"]["note_q"] == 0.75
    with pytest.raises(ValueError, match="redesign round uses 0.75"):
        s5.choose(grid(), REF, redesign=True, first_round=first)
    with pytest.raises(ValueError, match="work-weighted run has no note_q"):
        s5.choose(grid(**{"2048-work-n": {"q": 0.5}}), REF)


def test_inputs_without_the_adapters_provenance_are_refused():
    g = grid()
    with pytest.raises(ValueError, match="reference: no provenance"):
        s5.choose(g, {k: v for k, v in REF.items() if k != "provenance"})
    bad = [dict(r) for r in g]
    bad[3] = {**bad[3], "provenance": {k: v for k, v in bad[3]["provenance"].items() if k != "val_bpb_sha256"}}
    with pytest.raises(ValueError, match="lacks \\['val_bpb_sha256'\\]"):
        s5.choose(bad, REF)
    other = [dict(r) for r in g]
    other[0] = {**other[0], "provenance": {**other[0]["provenance"], "tokenizer_sha256": H("9")}}
    with pytest.raises(ValueError, match="tokenizer_sha256 differs"):
        s5.choose(other, REF)
    with pytest.raises(ValueError, match="not sha256"):
        s5.choose(g, {**REF, "provenance": {**REF["provenance"], "splits": {"x": "nothex"}}})


def _write_inputs(tmp_path, ref=REF, runs=None):
    rp = tmp_path / "ref.json"
    rp.write_text(json.dumps(ref))
    paths = []
    for r in runs or grid():
        p = tmp_path / f"{r['name']}.json"
        p.write_text(json.dumps(r))
        paths.append(str(p))
    return rp, paths


def test_cli_checks_the_a1_pins_and_records_inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(s5, "a1_pins", lambda repo: ([MAN], TOK))
    monkeypatch.setattr(s5, "sixteen_k_decision", lambda repo: False)
    monkeypatch.setattr(s5, "check_reference_files", lambda ref, tokens, repo, train: {"checked": True})
    g = grid()
    root = training_runs(tmp_path / "runs", g)
    rp, paths = _write_inputs(tmp_path, runs=g)
    out = tmp_path / "pick.json"
    base = ["choose", "--reference", str(rp), "--tokens", str(tmp_path / "tokens.json"), "--train",
            str(tmp_path / "train.jsonl"), "--runs", *paths,
            "--runs-root", str(root), "--samples-root", str(tmp_path / "gate"), "--out", str(out)]
    s5.main(base)
    res = json.loads(out.read_text())
    assert res["pick"] and res["a1_pins"] == {"build_manifest_sha256": MAN, "tokenizer_sha256": TOK}
    assert res["inputs"]["reference"]["sha256"] == hashlib.sha256(rp.read_bytes()).hexdigest()
    assert set(res["verified"]) == {r["name"] for r in g}
    monkeypatch.setattr(s5, "a1_pins", lambda repo: ([H("0")], TOK))
    with pytest.raises(SystemExit, match="not a build docs/v3 pins"):
        s5.main(base)
    monkeypatch.setattr(s5, "a1_pins", lambda repo: ([MAN], H("0")))
    with pytest.raises(SystemExit, match="stage 1 tokenizer"):
        s5.main(base)
    monkeypatch.setattr(s5, "a1_pins", lambda repo: ([MAN], TOK))
    with pytest.raises(SystemExit, match="says the 16k level is not run"):
        s5.main([*base, "--with-16k"])
    monkeypatch.setattr(s5, "sixteen_k_decision", lambda repo: True)
    with pytest.raises(SystemExit, match="says the 16k level is run"):
        s5.main(base)


REPO = Path(__file__).resolve().parents[2]


@pytest.mark.skipif(subprocess.run(["git", "-C", str(REPO), "cat-file", "-e", "main:docs/v3/amendments.json"],
                                   capture_output=True).returncode != 0, reason="needs main with docs/v3 amended")
def test_a1_pins_on_main_name_the_stage1_tokenizer():
    pins, tok = s5.a1_pins(REPO)
    assert tok == "35ca6d378124316a65ab3c6cc547782b8d3fa4e21536d1d8c4f2d20bfe2f5053"
    assert "6caf2bb097465d0b3fc894f138517c834554c7998bd8940344753c82ad22e6c8" in pins


def test_tokens_counts_the_whole_record_without_mode_or_eos(tmp_path):
    from mtmodel.tokenizer import MusicTokenizer, save_tokenizer, train_tokenizer
    recs = [{"id": f"w{i}", "abc": f"X:1\n%v3h voices=1 bars=b1 metre=4/4\nM:4/4\nK:C\nCDEF G{i % 7}AB|\n", "year": 1700,
             "notes": 5, "experiments": ["c1750"]} for i in range(12)]
    f = tmp_path / "data/build/v9/c1750/train.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text("".join(json.dumps(r) + "\n" for r in recs))
    save_tokenizer(train_tokenizer([r["abc"] for r in recs], 300), tmp_path / "tok.json", "c1750")
    out = tmp_path / "tokens.json"
    s5.main(["tokens", "--train", str(f), "--tokenizer", str(tmp_path / "tok.json"), "--out", str(out)])
    tok = MusicTokenizer.load(tmp_path / "tok.json")
    tf = json.loads(out.read_text())
    got = tf["counts"]
    assert got == {r["id"]: len(tok.encode(r["abc"])) for r in recs}
    assert all(got[r["id"]] == len(tok.encode_doc("abc", r["abc"])) - 2 for r in recs)
    assert tf["tokenizer_sha256"] == hashlib.sha256((tmp_path / "tok.json").read_bytes()).hexdigest()
    assert tf["train_sha256"] == hashlib.sha256(f.read_bytes()).hexdigest()


def _agree(train, tokenizer, experiment, limit=None):
    """c_train records fed through the sampler's path: prompt = X:1 (+ the %v3h line), new = the rest's ids + <eos>;
    sample.piece_tokens must equal stage05's token count for the record."""
    from mtmodel.corpus import iter_records
    from mtmodel.sample import piece_tokens
    from mtmodel.tokenizer import MusicTokenizer
    tok = MusicTokenizer.load(tokenizer)
    counts = s5.token_counts(str(train), str(tokenizer), experiment)
    n = 0
    for r in iter_records([train], experiment):
        lines = r["abc"].split("\n")
        k = 2 if lines[1].startswith("%v3h") else 1
        prompt = "\n".join(lines[:k]) + "\n"
        new = [*tok.encode(r["abc"][len(prompt):]), tok.eos_id]
        assert piece_tokens(tok, prompt, new) == counts[str(r["id"])], r["id"]
        n += 1
        if limit and n >= limit:
            break
    return n


def test_sampler_piece_count_equals_the_c_train_count(tmp_path):
    from mtmodel.tokenizer import save_tokenizer, train_tokenizer
    recs = [{"id": f"w{i}", "abc": f"X:1\n%v3h voices=2 bars=b{1 + i % 5} metre=3/4\nM:3/4\nL:1/8\nK:G\n"
             + "GAB cde|d2B2 G2|\n" * (1 + i % 6), "year": 1700, "notes": 5, "experiments": ["c1750"]} for i in range(30)]
    f = tmp_path / "data/build/v9/c1750/train.jsonl"
    f.parent.mkdir(parents=True)
    f.write_text("".join(json.dumps(r) + "\n" for r in recs))
    save_tokenizer(train_tokenizer([r["abc"] for r in recs], 300), tmp_path / "tok.json", "c1750")
    assert _agree(f, tmp_path / "tok.json", "c1750") == 30


C1750V3_TRAIN = Path(os.environ.get("MT_C1750V3_TRAIN", REPO / "data/build/c1750v3/c1750/train.jsonl"))
STAGE1 = REPO / "model/tokenizers/v3/c1750v3/tokenizer.json"


@pytest.mark.skipif(not (C1750V3_TRAIN.exists() and STAGE1.exists()), reason="needs c1750v3 c_train (MT_C1750V3_TRAIN) "
                    "and the stage 1 tokenizer")
def test_sampler_piece_count_equals_the_c_train_count_on_the_real_split():
    assert _agree(C1750V3_TRAIN, STAGE1, "c1750") == 3147


def test_a_relabelled_or_duplicated_run_is_refused(tmp_path):
    """Audit of ec9dbf2, finding 1: a run's cell comes from its training run, not its label."""
    g = grid()
    root = training_runs(tmp_path / "runs", g)
    assert s5.choose(g, REF, runs_root=root, samples_root=root.parent / 'gate')["pick"]
    swapped = [dict(r) for r in g]                     # swap the labels of two runs (the auditor's probe)
    i, j = 1, 2
    for k in ("starts", "headers", "note_q"):
        swapped[i][k], swapped[j][k] = g[j][k], g[i][k]
    with pytest.raises(ValueError, match="is labelled"):
        s5.choose(swapped, REF, runs_root=root, samples_root=root.parent / 'gate')
    one = [{**r, "provenance": {**r["provenance"], "run_dir": "runs/same"}} for r in g]
    with pytest.raises(ValueError, match="share a run_dir"):
        s5.choose(one, REF, runs_root=root, samples_root=root.parent / 'gate')
    same_ck = [{**r, "provenance": {**r["provenance"], "checkpoint_sha256": H("4")}} for r in g]
    with pytest.raises(ValueError, match="share a checkpoint_sha256"):
        s5.choose(same_ck, REF, runs_root=root, samples_root=root.parent / 'gate')
    root2 = training_runs(tmp_path / "runs2", g, tmp_path / "gate2", **{"2048-note-h": {"note_q": 0.75}})
    with pytest.raises(ValueError, match="note_q 0.5 but its training run used 0.75"):
        s5.choose(g, REF, runs_root=root2, samples_root=root2.parent / 'gate2')
    root3 = training_runs(tmp_path / "runs3", g, tmp_path / "gate3", **{"8192-work-h": {"block_size": 2048}})
    with pytest.raises(ValueError, match="is labelled"):
        s5.choose(g, REF, runs_root=root3, samples_root=root3.parent / 'gate3')
    (root / "2048-work-n" / "ckpt" / "best.pt").write_bytes(b"another checkpoint")
    with pytest.raises(ValueError, match="checkpoint_sha256 is not"):
        s5.choose(g, REF, runs_root=root, samples_root=root.parent / 'gate')


def test_exactly_500_samples_with_the_prereg_seeds(tmp_path):
    """Audit of ec9dbf2, finding 2: dropping or swapping samples cannot change the gate."""
    g = grid()
    root = training_runs(tmp_path / "runs", g)
    short = [dict(r) for r in g]
    short[0] = {**short[0], "samples": short[0]["samples"][:499]}
    with pytest.raises(ValueError, match="499 samples"):
        s5.choose(short, REF, runs_root=root, samples_root=root.parent / 'gate')
    other = [dict(r) for r in g]
    other[3] = {**other[3], "samples": samples(seed=42)}
    with pytest.raises(ValueError, match="sample seeds are not 1337000000"):
        s5.choose(other, REF, runs_root=root, samples_root=root.parent / 'gate')


def test_sixteen_k_decision_comes_from_mains_log(tmp_path):
    import subprocess as sp
    repo = tmp_path / "repo"
    (repo / "model/reports").mkdir(parents=True)
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    log = repo / s5.LOG_PATH
    with pytest.raises(SystemExit, match="exactly one"):
        s5.sixteen_k_decision(repo)
    for line, want in (("STAGE05_16K: not run", False), ("STAGE05_16K: run", True)):
        log.write_text(f"# log\n\n{line}\n")
        sp.run([*g, "add", s5.LOG_PATH], check=True)
        sp.run([*g, "commit", "-q", "-m", line], check=True)
        assert s5.sixteen_k_decision(repo) is want
    first = repo / "pick.json"
    first.write_text(json.dumps({"pick": None, "grid": {"redesign": False}}))
    with pytest.raises(SystemExit, match="not committed on main"):
        s5.committed_on_main(repo, str(first))
    sp.run([*g, "add", "pick.json"], check=True)
    sp.run([*g, "commit", "-q", "-m", "pick"], check=True)
    assert s5.committed_on_main(repo, str(first)) == "pick.json"


def test_samples_and_bpb_come_from_the_runs_own_files(tmp_path):
    """Audit of cb42a90, finding 1: an edited sample, BPB or meta.json in a run JSON is refused."""
    g = grid()
    root = training_runs(tmp_path / "runs", g)
    gate = tmp_path / "gate"
    assert s5.choose(g, REF, runs_root=root, samples_root=gate)["pick"]
    bpb = [dict(r) for r in g]
    bpb[0] = {**bpb[0], "bpb": 0.5}
    with pytest.raises(ValueError, match="bpb is not the run's"):
        s5.choose(bpb, REF, runs_root=root, samples_root=gate)
    smp = [dict(r) for r in g]
    edited = [dict(s) for s in smp[1]["samples"]]
    edited[0] = {**edited[0], "tokens": 10**6}
    smp[1] = {**smp[1], "samples": edited}
    with pytest.raises(ValueError, match="disagrees with its index row"):
        s5.choose(smp, REF, runs_root=root, samples_root=gate)
    (gate / "2048-note-n" / "samples" / "index.jsonl").write_text("{}\n")
    with pytest.raises(ValueError, match="does not hash to index_sha256"):
        s5.choose(g, REF, runs_root=root, samples_root=gate)


def test_runs_must_be_trained_on_the_pinned_build_and_tokenizer(tmp_path):
    g = grid()
    root = training_runs(tmp_path / "runs", g)
    gate = tmp_path / "gate"
    meta = root / "8192-note-h" / "data" / "meta.json"
    m = json.loads(meta.read_text())
    meta.write_text(json.dumps({**m, "v3h": {"stripped": {"train": 1}}}))   # rewritten after training
    with pytest.raises(ValueError, match="data_meta_sha256"):
        s5.choose(g, REF, runs_root=root, samples_root=gate)
    for k, v, msg in (("tokenizer", {"sha256": H("9")}, "another tokenizer"),
                      ("inputs", {"train": [{"path": "x", "manifest_sha256": H("9")}], "val": []}, "pinned"), ):
        root2 = training_runs(tmp_path / f"r-{k}", g, tmp_path / f"g-{k}")
        mp = root2 / "8192-note-h" / "data" / "meta.json"
        mp.write_text(json.dumps({**json.loads(mp.read_text()), k: v}))
        cp = root2 / "8192-note-h" / "config.json"
        cfg = json.loads(cp.read_text())
        cp.write_text(json.dumps({**cfg, "data_meta_sha256": _sha(mp.read_bytes())}))
        with pytest.raises(ValueError, match=msg):
            s5.choose(g, REF, runs_root=root2, samples_root=tmp_path / f"g-{k}")


def test_the_redesign_keeps_the_first_rounds_work_runs(tmp_path):
    g = grid()
    first = s5.choose(g, REF)
    notes = ("2048-note-n", "2048-note-h", "8192-note-n", "8192-note-h")
    g2 = grid(**{n: {"q": 0.75} for n in notes})
    for r in g2:                                   # the note runs are retrained: new checkpoints
        if r["starts"] == "note":
            r["provenance"]["checkpoint_sha256"] = ck_sha(r["name"] + "-q075")
    assert s5.choose(g2, REF, redesign=True, first_round=first)["grid"]["note_q"] == 0.75
    g3 = [dict(r) for r in g2]
    g3[0] = {**g3[0], "provenance": {**g3[0]["provenance"], "checkpoint_sha256": ck_sha("retrained work")}}
    with pytest.raises(ValueError, match="keeps the first round's work-weighted runs"):
        s5.choose(g3, REF, redesign=True, first_round=first)
    with pytest.raises(ValueError, match="needs the first round's pick file"):
        s5.choose(g2, REF, redesign=True)


def test_the_reference_is_rechecked_against_tokens_json_and_mains_manifest(tmp_path, monkeypatch):
    """Audits of a971321 and 250672d: tokens.json, the c_train split (notes by id) and the split hashes behind the
    reference are re-checked; counts or notes moved between works are refused."""
    import subprocess as sp
    from mtmodel import protocol
    train = tmp_path / "train.jsonl"
    works = [{"id": f"w{i}", "notes": w["notes"]} for i, w in enumerate(REF["c_train"])]
    train.write_text("".join(json.dumps(w) + "\n" for w in works))
    tr_sha = _sha(train.read_bytes())
    repo = tmp_path / "repo"
    man_p = repo / "data/build/c9/manifest.json"
    man_p.parent.mkdir(parents=True)
    man_p.write_text(json.dumps({"files": {"c1750/val.jsonl": {"sha256": H("d")}, "c1750/train.jsonl": {"sha256": tr_sha}}}))
    g = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    sp.run([*g, "add", "data/build/c9/manifest.json"], check=True)
    sp.run([*g, "commit", "-q", "-m", "m"], check=True)
    man_sha = _sha(man_p.read_bytes())
    monkeypatch.setattr(protocol, "effective", lambda r: {"data_builds": [{"manifest_sha256": man_sha,
                                                                            "manifest": "data/build/c9/manifest.json"}]})
    counts = {f"w{i}": w["tokens"] for i, w in enumerate(REF["c_train"])}
    tok = tmp_path / "tokens.json"
    tok.write_text(json.dumps({"tokenizer_sha256": TOK, "train_sha256": tr_sha, "counts": counts}))
    c_train = [{**w, "id": f"w{i}"} for i, w in enumerate(REF["c_train"])]
    prov = {**REF["provenance"], "build_manifest_sha256": man_sha, "tokens_sha256": _sha(tok.read_bytes()),
            "splits": {"c1750/val.jsonl": H("d"), "c1750/train.jsonl": tr_sha}}
    ref = {**REF, "c_train": c_train, "provenance": prov}
    assert s5.check_reference_files(ref, str(tok), repo, str(train))["manifest_checked_on_main"] == "data/build/c9/manifest.json"
    rev = [w["tokens"] for w in c_train][::-1]
    moved = {**ref, "c_train": [{**w, "tokens": t} for w, t in zip(c_train, rev)]}   # same multiset, other works
    with pytest.raises(SystemExit, match="tokens or notes differ"):
        s5.check_reference_files(moved, str(tok), repo, str(train))
    notes = {**ref, "c_train": [{**c_train[0], "notes": 99}, *c_train[1:]]}
    with pytest.raises(SystemExit, match="tokens or notes differ"):
        s5.check_reference_files(notes, str(tok), repo, str(train))
    no_id = {**ref, "c_train": [{k: v for k, v in w.items() if k != "id"} for w in c_train]}
    with pytest.raises(SystemExit, match="each work needs its id"):
        s5.check_reference_files(no_id, str(tok), repo, str(train))
    with pytest.raises(SystemExit, match="does not hash to"):
        s5.check_reference_files({**ref, "provenance": {**prov, "tokens_sha256": H("0")}}, str(tok), repo, str(train))
    split = {**ref, "provenance": {**prov, "splits": {"c1750/val.jsonl": H("7"), "c1750/train.jsonl": tr_sha}}}
    with pytest.raises(SystemExit, match="not the pinned manifest's entries"):
        s5.check_reference_files(split, str(tok), repo, str(train))
    other = tmp_path / "tokens2.json"
    other.write_text(json.dumps({"tokenizer_sha256": H("9"), "train_sha256": tr_sha, "counts": counts}))
    with pytest.raises(SystemExit, match="not counted with the reference's tokenizer"):
        s5.check_reference_files({**ref, "provenance": {**prov, "tokens_sha256": _sha(other.read_bytes())}},
                                 str(other), repo, str(train))


A7_BASE = 1_342_000_000
BEGIN_SHA = H("5")


def _begin(ref_sha=H("8"), adapter=H("c")):
    return {"sha256": BEGIN_SHA, "record": {
        "a7_commit": "a" * 40, "gate_seed_base": A7_BASE, "gate_seed_count": 500, "pool_dir": "gate-a7",
        "adapter_sha256": adapter, "adapter_eval_commit": "b" * 40, "reference_sha256": ref_sha,
        "reference_adapter_sha256": H("c"), "untouched": {},
        "layout": {**s5.A7_LAYOUT, "sampler": s5.SAMPLER_PATH, "sampler_sha256": H("6")}, "runs": []}}


def _a7_world(tmp_path, voices_a7=None, voices=None):
    """The redesign set (note runs at q 0.75) with fresh pools at A7's seed base in gate-a7/, each sample carrying
    voices_a7, the runner's begin proof and a pool_record.json per run."""
    notes = ("2048-note-n", "2048-note-h", "8192-note-n", "8192-note-h")
    g = grid(**{n: {"q": 0.75, "seed": A7_BASE // 1_000_000, **({"voices": voices} if voices else {})} for n in notes},
             **{n: {"seed": A7_BASE // 1_000_000, **({"voices": voices} if voices else {})}
                for n in ("2048-work-n", "2048-work-h", "8192-work-n", "8192-work-h")})
    for r in g:
        for i, s in enumerate(r["samples"]):
            s["voices_a7"] = s["voices"] if voices_a7 is None else voices_a7[i % len(voices_a7)]
    sr = tmp_path / "gate-a7"
    root = training_runs(tmp_path / "runs", g, sr)
    (sr / "a7-begin-checked.json").write_text(json.dumps({"begin_sha256": BEGIN_SHA, "checked_at": "t"}))
    for r in g:
        (sr / r["name"] / "pool_record.json").write_text(json.dumps({
            "begin_sha256": BEGIN_SHA, "checkpoint_sha256": ck_sha(r["name"]), "gate_seed_base": A7_BASE,
            "gate_seed_count": 500, "sampler_sha256": H("6"), "batch": 128, "refill": True, "cap": r["context"]}))
    a7 = {"gate_seed_base": A7_BASE, "gate_seed_count": 500, "checkpoints": {r["name"]: ck_sha(r["name"]) for r in g},
          "choose_mode": {"input_sha256": H("9")}}
    pick_in = {"cells": {s5.cell_key(r): ck_sha(r["name"]) for r in g},
               "verified": {r["name"]: s5.verify_run(r, root, sr, REF, seed_base=A7_BASE) for r in g},
               "bpb": {r["name"]: r["bpb"] for r in g}}
    return g, root, a7, pick_in, sr


def _choose(g, a7, pick_in, root, sr, begin=None, **kw):
    return s5.choose_a7(g, REF, a7, pick_in, root, sr, begin or _begin(), kw.pop("input_sha256", H("9")),
                        kw.pop("reference_sha256", H("8")), disclose=False, **kw)


def test_a7_gates_fresh_pools_on_the_a7_voice_count_with_the_input_bpb(tmp_path):
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    res = _choose(g, a7, pick_in, root, sr)
    assert res["grid"]["a7"] and res["grid"]["gate_seed_base"] == A7_BASE and res["pick"] == "2048-work-n"
    assert all(x["voice_count"] == "voices_a7" for x in res["gate"])
    bad = [9] * 100
    g2, root2, a72, in2, sr2 = _a7_world(tmp_path / "b", voices=bad)
    assert _choose(g2, a72, in2, root2, sr2)["pick"] is None
    g3, root3, a73, in3, sr3 = _a7_world(tmp_path / "c", voices=bad, voices_a7=[1] * 22 + [2] * 22 + [4] * 45 + [5] * 11)
    assert _choose(g3, a73, in3, root3, sr3)["pick"] == "2048-work-n"         # criterion 4 reads voices_a7


def test_a7_refuses_old_seeds_other_checkpoints_and_other_bpb(tmp_path):
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    with pytest.raises(ValueError, match="seeds"):
        _choose(g, {**a7, "gate_seed_base": SEED * 1_000_000}, pick_in, root, sr)
    with pytest.raises(ValueError, match="not the input pick's / A7's checkpoint"):
        _choose(g, {**a7, "checkpoints": {**a7["checkpoints"], "2048-work-n": H("7")}}, pick_in, root, sr)
    with pytest.raises(ValueError, match="BPB table"):
        _choose(g, a7, {**pick_in, "bpb": {**pick_in["bpb"], "8192-note-h": 0.5}}, root, sr)
    with pytest.raises(ValueError, match="not the stage 0.5 grid|exactly the input pick's 8 cells"):
        _choose(g[:-1], a7, pick_in, root, sr)
    for r in g:
        r["samples"][0].pop("voices_a7")
    with pytest.raises(ValueError, match="lacks 'voices_a7'"):
        _choose(g, a7, pick_in, root, sr)


def test_a7_rules_come_from_the_twin_and_name_a_missing_key():   # audit X1
    with pytest.raises(ValueError, match="not in the effective twin"):
        s5.a7_pick_rules(None)
    with pytest.raises(ValueError, match=r"lacks \['gate_seed_count', 'checkpoints', 'choose_mode'\]"):
        s5.a7_pick_rules({"stage0_5": {"a7": {"pick": {"gate_seed_base": A7_BASE}}}})
    ok = {"gate_seed_base": A7_BASE, "gate_seed_count": 500, "checkpoints": {}, "choose_mode": {"input_sha256": H("9")}}
    assert s5.a7_pick_rules({"stage0_5": {"a7": {"pick": ok}}}) == ok        # main's A7 shape: no pins in the twin
    with pytest.raises(ValueError, match="500 samples"):
        s5.a7_pick_rules({"stage0_5": {"a7": {"pick": {**ok, "gate_seed_count": 499}}}})


def test_a7_pins_come_from_the_begin_record(tmp_path):   # audits W1, W2, W4, W6 (director: in the begin record)
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    with pytest.raises(ValueError, match="adapter_sha256 must be the begin record's"):
        _choose(g, a7, pick_in, root, sr, begin=_begin(adapter=H("e")))
    b = _begin()
    b["record"]["pool_dir"] = "gate-a7b"
    with pytest.raises(ValueError, match="the fresh pools are gate-a7b/"):
        _choose(g, a7, pick_in, root, sr, begin=b)
    with pytest.raises(ValueError, match="not the one A7 names"):
        _choose(g, a7, pick_in, root, sr, input_sha256=H("0"))
    with pytest.raises(ValueError, match="not the one the begin record names"):
        _choose(g, a7, pick_in, root, sr, reference_sha256=H("0"))
    (sr / "2048-work-n.partial-20261204T000000").mkdir()
    with pytest.raises(ValueError, match="moved-aside pool"):
        _choose(g, a7, pick_in, root, sr)


def test_a7_pools_must_prove_they_followed_the_begin_check(tmp_path):   # audits X2, X3
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    (sr / "a7-begin-checked.json").write_text(json.dumps({"begin_sha256": H("4")}))
    with pytest.raises(ValueError, match="no proof that the pools were drawn after"):
        _choose(g, a7, pick_in, root, sr)
    (sr / "a7-begin-checked.json").write_text(json.dumps({"begin_sha256": BEGIN_SHA}))
    pr = sr / "8192-note-h" / "pool_record.json"
    pr.write_text(json.dumps({**json.loads(pr.read_text()), "batch": 64}))
    with pytest.raises(ValueError, match="pool_record.json does not match"):
        _choose(g, a7, pick_in, root, sr)
    pr.unlink()
    with pytest.raises(ValueError, match="no .*pool_record.json"):
        _choose(g, a7, pick_in, root, sr)


def test_round_1_and_redesign_gate_rows_keep_their_keys():   # audit W5
    assert "voice_count" not in s5.gate(run("x"), REF)


def _git_repo(path, files: dict) -> str:
    import subprocess as sp
    for rel, text in files.items():
        (path / rel).parent.mkdir(parents=True, exist_ok=True)
        (path / rel).write_text(text)
    gi = ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@t"]
    if not (path / ".git").exists():
        sp.run(["git", "init", "-q", "-b", "main", str(path)], check=True)
    sp.run([*gi, "add", "-f", *files], check=True)
    sp.run([*gi, "commit", "-q", "-m", "c"], check=True)
    return sp.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def test_a7_begin_record_carries_the_pins_and_is_checked(tmp_path):   # A7 item 3 + director's rulings
    import subprocess as sp
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    repo = tmp_path / "repo"
    ref_file = tmp_path / "reference.json"
    ref_file.write_text(json.dumps({"provenance": {"adapter_sha256": H("1")}}) + "\n")
    ref_sha = _sha(ref_file.read_bytes())
    untouched = {"eval/src/mtcoh/coherence.py": "def voice_count(p): ...\n"}
    twin = {"stage0_5": {"a7": {"pick": a7, "count": {"c_train_check": {"reference": f"unchanged (reference.json {ref_sha})"}},
                                "implementation": {"untouched_byte_identity": {k: _sha(v.encode()) for k, v in untouched.items()}}}}}
    a7c = _git_repo(repo, {"docs/v3/amendments.json": json.dumps([{"path": "stage0_5.a7.pick"}]),
                           s5.SAMPLER_PATH: "# the sampler\n", s5.ADAPTER_PATH: "def flags(x): ...\n", **untouched})
    gi = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run([*gi, "checkout", "-q", "-b", "eval-a7"], check=True)        # eval's counter lives OFF main
    adapter_text = "def flags(x): ...\ndef declared_voice_count(abc): ...\n"
    ev = _git_repo(repo, {s5.ADAPTER_PATH: adapter_text})
    sp.run([*gi, "checkout", "-q", "main"], check=True)
    with pytest.raises(ValueError, match="holds no declared_voice_count"):
        s5.a7_begin_record(repo, root, twin, a7c, str(ref_file), a7c)
    with pytest.raises(ValueError, match="not the reference A7 names"):
        s5.a7_begin_record(repo, root, twin, a7c, str(tmp_path / "runs" / "2048-work-n" / "config.json"), ev)
    rec = s5.a7_begin_record(repo, root, twin, a7c, str(ref_file), ev)
    assert rec["adapter_eval_commit"] == ev and rec["adapter_sha256"] == _sha(adapter_text.encode())
    assert rec["reference_sha256"] == ref_sha and rec["reference_adapter_sha256"] == H("1") and rec["pool_dir"] == "gate-a7"
    assert rec["a7_commit"] == a7c and rec["untouched"] == twin["stage0_5"]["a7"]["implementation"]["untouched_byte_identity"]
    out = repo / s5.A7_BEGIN_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    with pytest.raises(SystemExit, match="not committed on main"):
        s5.check_a7_begin(repo, str(out), root, twin, repo)
    _git_repo(repo, {s5.A7_BEGIN_PATH: out.read_text()})
    assert s5.check_a7_begin(repo, str(out), root, twin, repo)["sha256"] == _sha(out.read_bytes())
    bad = {**rec, "adapter_sha256": H("2")}
    out.write_text(json.dumps(bad, indent=1, sort_keys=True) + "\n")
    _git_repo(repo, {s5.A7_BEGIN_PATH: out.read_text()})
    with pytest.raises(ValueError, match="is not the begin record's adapter_sha256"):
        s5.check_a7_begin(repo, str(out), root, twin, repo)
    out.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    _git_repo(repo, {s5.A7_BEGIN_PATH: out.read_text()})
    (root / "2048-work-n" / "ckpt" / "best.pt").write_bytes(b"swapped")
    with pytest.raises(ValueError, match="not the begin record's checkpoint"):
        s5.check_a7_begin(repo, str(out), root, twin, repo)
    (root / "2048-work-n" / "ckpt" / "best.pt").write_bytes(b"ckpt 2048-work-n")
    _git_repo(repo, {"eval/src/mtcoh/coherence.py": "edited\n"})
    with pytest.raises(ValueError, match="not the byte-identical file A7 pins"):
        s5.check_a7_begin(repo, str(out), root, twin, repo)


def test_the_untouched_pins_are_checked_at_the_adapters_eval_commit_too(tmp_path):   # audit Z-c
    import subprocess as sp
    repo = tmp_path / "repo"
    good = "def voice_count(p): ...\n"
    pins = {"eval/src/mtcoh/coherence.py": _sha(good.encode())}
    _git_repo(repo, {"eval/src/mtcoh/coherence.py": good})
    gi = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t"]
    sp.run([*gi, "checkout", "-q", "-b", "eval-a7"], check=True)
    ev = _git_repo(repo, {"eval/src/mtcoh/coherence.py": "edited on the eval branch\n"})
    sp.run([*gi, "checkout", "-q", "main"], check=True)
    s5.check_untouched(repo, pins)                                             # main is fine
    with pytest.raises(ValueError, match="is not the byte-identical file A7 pins"):
        s5.check_untouched(repo, pins, ev)


def test_the_reference_keeps_its_own_round_1_adapter(tmp_path):   # director 2026-12-03
    g, root, a7, pick_in, sr = _a7_world(tmp_path)
    b = _begin()
    b["record"]["reference_adapter_sha256"] = H("1")                    # REF's own adapter is H("c")
    with pytest.raises(ValueError, match="reference's own adapter_sha256"):
        _choose(g, a7, pick_in, root, sr, begin=b)


def test_voices_a7_and_the_run_counts_are_rederived_with_the_pinned_counter(tmp_path):   # director 2026-12-03, Y2
    repo = tmp_path / "repo"
    counter = ("def declared_voice_count(abc):\n    v = abc.count('[V:')\n    u = abc.count('[V:9]')\n"
               "    return {'voices_a7': v - u, 'undeclared_voices': u, 'attacked_notes': 2 * v, 'undeclared_attacked_notes': 2 * u}\n")
    c1 = _git_repo(repo, {s5.ADAPTER_PATH: counter, "experiment_c/src/expc/__init__.py": ""})
    adapter = _sha((repo / s5.ADAPTER_PATH).read_bytes())
    sr = tmp_path / "gate-a7"
    (sr / "r" / "samples").mkdir(parents=True)
    texts = ["[V:1]a|[V:2]b|", "[V:1]c|[V:9]d|", "x"]
    (sr / "r" / "samples" / "index.jsonl").write_text("".join(json.dumps({"seed": A7_BASE + i, "sample_id": f"s{i}"}) + "\n" for i in range(3)))
    for i, x in enumerate(texts):
        (sr / "r" / "samples" / f"s{i}.abc").write_text(x)
    r = {"name": "r", "provenance": {"run_dir": "runs/r"}, "undeclared_voice_samples": 1, "attacked_notes": 8,
         "undeclared_attacked_notes": 2, "samples": [{"seed": A7_BASE + i, "voices_a7": v} for i, v in enumerate((2, 1, 0))]}
    assert s5.rederive_voices_a7(repo, [r], sr, adapter, c1) == {"r": {"undeclared_voice_samples": 1, "attacked_notes": 8,
                                                                       "undeclared_attacked_notes": 2}}
    _git_repo(repo, {s5.ADAPTER_PATH: counter + "# edited later\n"})
    assert s5.rederive_voices_a7(repo, [r], sr, adapter, c1)                     # the pinned commit is archived, not main's tip
    with pytest.raises(ValueError, match="differ from the counter's"):
        s5.rederive_voices_a7(repo, [{**r, "attacked_notes": 7}], sr, adapter, c1)
    r["samples"][1]["voices_a7"] = 2
    with pytest.raises(ValueError, match="differs from the counter for 1 samples"):
        s5.rederive_voices_a7(repo, [r], sr, adapter, c1)
    with pytest.raises(ValueError, match="not the begin record's adapter_sha256"):
        s5.rederive_voices_a7(repo, [r], sr, H("1"), c1)


def test_pools_must_postdate_the_begin_record_on_main(tmp_path):   # audit Y3 (file times; not a hard guarantee)
    import os
    repo = tmp_path / "repo"
    _git_repo(repo, {s5.A7_BEGIN_PATH: "{}\n"})
    sr = tmp_path / "gate-a7"
    (sr / "r" / "samples").mkdir(parents=True)
    idx = sr / "r" / "samples" / "index.jsonl"
    idx.write_text("")
    r = {"name": "r", "provenance": {"run_dir": "runs/r"}}
    assert s5.check_order(repo, sr, [r])["first_pool_index_unix"] >= s5.check_order(repo, sr, [r])["begin_committed_unix"]
    os.utime(idx, (1_000_000_000, 1_000_000_000))
    with pytest.raises(ValueError, match="written before the begin record"):
        s5.check_order(repo, sr, [r])


def test_a7_disclosure_reports_undeclared_rates_and_the_prompt_bin_match(tmp_path):   # A7 items 3 and 6
    sr = tmp_path / "gate-a7"
    (sr / "r-h" / "samples").mkdir(parents=True)
    voices_a7 = [4, 5, 7, 2]
    prompts = ["%v3h voices=4 bars=b1 metre=3/4", "%v3h voices=5+ bars=b1 metre=3/4", "%v3h voices=5+ bars=b2 metre=none",
               "%v3h voices=3 bars=b1 metre=4/4"]
    (sr / "r-h.prompts.jsonl").write_text("".join(json.dumps({"prompt_id": f"p{i}", "text": f"X:1\n{p}\n"}) + "\n"
                                                for i, p in enumerate(prompts)))
    (sr / "r-h" / "samples" / "index.jsonl").write_text("".join(json.dumps({"seed": A7_BASE + i, "prompt_id": f"p{i}"}) + "\n"
                                                              for i in range(4)))
    r = {"name": "r-h", "headers": True, "provenance": {"run_dir": "runs/r-h"}, "undeclared_voice_rate": 0.25,
         "undeclared_note_share": 0.01, "samples": [{"seed": A7_BASE + i, "voices_a7": v} for i, v in enumerate(voices_a7)]}
    d = s5.a7_disclosure(r, sr)
    assert d == {"undeclared_voice_rate": 0.25, "undeclared_note_share": 0.01, "a7_count_equals_prompt_v3h_bin": 0.75}
    assert "a7_count_equals_prompt_v3h_bin" not in s5.a7_disclosure({**r, "headers": False}, sr)
    with pytest.raises(ValueError, match="lacks 'undeclared_note_share'"):
        s5.a7_disclosure({k: v for k, v in r.items() if k != "undeclared_note_share"}, sr)
