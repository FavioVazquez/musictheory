"""Adapter: mtcoh outputs -> the model lane's stage 0.5 choice inputs (`mtmodel.stage05`; PREREGISTRATION.md 3.2).

Stage 0.5 reads only coherence flags, lengths and voice counts (3.2 "Gate"): C's frozen populations R and N, with no
pitch floor and no target set (A2 / 3.2: "Stage 0.5 uses only C's frozen R and N"). This module is detector-free: it
imports the score reader, mtcoh's voice count and length cap, and Experiment C's frozen population code
(`expc.coherence`), never a feature detector, the copy check, or mtgate (tests check the import set).

Per sample (a generation run dir: samples/index.jsonl + .abc, read with mteval.io.iter_run, the unseen mark stripped
as expc.pools does):
  tokens    the whole piece's length in c_train's format (director 2026-12-03, fixed before any run): the prompt's
            text tokens plus the new tokens, with <eos> counted on neither side and the mode token on neither side:
            n_prompt_tokens - 1 (mtmodel.sample's prompt is [mode token, *encode(text)]) + n_new_tokens - (1 if
            stopped_at_eos, since len(new) includes the <eos>). The c_train counts (tokens.json) must be
            len(encode(record text)) under the stage 1 tokenizer: header line in, no mode token, no <eos>.
            When the index row carries n_piece_tokens (the model lane's len(tok.encode(prompt_text + new_text)), the
            same encoding as its c_train counts; director 2026-12-03), that is used instead, so no BPE merge across the
            prompt/new boundary can differ. Each sample records which: tokens_source "n_piece_tokens" or "formula";
            the run record counts both.
  n_prompt_tokens, n_new_tokens  copied from the index row as separate fields (the cap check may use them)
  cap_hit   not stopped_at_eos (the sample reached the run's context without <eos>)
  voices    mtcoh.coherence.voice_count of the piece (0 when nothing parses or nothing is attacked)
  coherent  {"R": C's population R (bar validity >= floor and groove >= floor), "N": population N (bar validity >=
            floor, longest identical-bar run <= guard, distinct-bar share >= guard)}, C's frozen numbers from
            experiment_c/prereg.json (sha-checked). A piece that does not parse, or is over the length cap, is
            coherent under neither. The unseen mark is stripped before parsing; a %v3h header line is a comment.
Reference (the stage's c_val and c_train files of a build, each checked against that build's manifest.json):
  c_val_coherent  share of c_val pieces in R and in N (c_val only: no target set)
  c_train         per work: id (the record id, so stage05 checks each row by id), tokens (from a token-count file the model lane writes with the stage 1 tokenizer,
                  keyed by record id; every c_train id must be in it), notes (the record's `notes` field), voices
                  (voice_count of the piece)

Provenance (required by mtmodel.stage05, model lane 2026-12-03), every sha256 lowercase hex:
  reference  adapter, adapter_sha256 (this file), build_manifest_sha256, splits {manifest key: sha256} for the files
             read, tokens_sha256 (the tokens.json used), tokenizer_sha256 (computed from the tokenizer file given)
  run        adapter, adapter_sha256, run_dir (its basename), index_sha256 (samples/index.jsonl), val_bpb_sha256,
             checkpoint_sha256 (the one value all index rows carry; refused if missing or mixed),
             build_manifest_sha256, tokenizer_sha256 (both computed from the files given)
  The run's cell (context, starts, note_q, headers) is re-derived from the training run's config.json
  (config.block_size / starts / note_q, data_meta.v3h), never typed (audit of 92fa748); config.json is hashed into
  provenance as config_sha256; the samples' checkpoint must be the training run's ckpt/best.pt; exactly 500 samples
  with seeds train_seed x 1e6 + 0..499; the run's tokenizer (data_meta.tokenizer.sha256) must be the file given.
  bpb is read from val_bpb.json (key "bpb", as mtmodel.valbpb writes it). val_bpb.json must carry checkpoint_sha256, equal to the samples' checkpoint, and val_sha256, equal to the build manifest's
  c1750/val.jsonl (audit of 92fa748). tokens.json is {tokenizer_sha256, train_sha256, counts}, checked against the
  tokenizer file given and the manifest's c1750/train.jsonl. Each sample carries its index row's seed.

A7 (main bdd0dab), `run --a7` only: the pool's seeds must be exactly 1342000000-1342000499 (A7 item 3's fresh pools;
any other pool is refused before a sample is read). Each sample also carries voices_a7 (item 2's declared-only count),
undeclared_voices, attacked_notes, undeclared_attacked_notes; the run carries undeclared_voice_rate,
undeclared_note_share and their raw counts (item 6, reported only). Without --a7 the output fields are as before.

  python -I -m mtcoh.stage05 run --run-dir <sample run> --train-run <training run, same name> \
      --build-manifest M.json --tokenizer T.json [--val-bpb V.json] [--a7] --out run.json
  python -I -m mtcoh.stage05 reference --build-dir B --tokens tokens.json --tokenizer T.json --out ref.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[3]
if str(_REPO / "experiment_c/src") not in sys.path:
    sys.path.insert(0, str(_REPO / "experiment_c/src"))

from expc.coherence import passes, passes_r  # noqa: E402
from expc.pools import strip_unseen_mark  # noqa: E402
from mtcoh.coherence import check_length, voice_count  # noqa: E402
from mteval.io import iter_run  # noqa: E402
from mteval.piece import parse_abc  # noqa: E402
from mteval import piece as _piece  # noqa: E402  (A7: its token regex and line cleaner, read only)

C_PREREG = _REPO / "experiment_c/prereg.json"
C_PREREG_SHA256 = "76b46d7938961be0c6b9d9609708f817d264768c33aee7cc7f439716061d2162"  # expc.analysis.PREREG_SHA256


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def populations() -> dict:
    if _sha(C_PREREG) != C_PREREG_SHA256:
        raise SystemExit("experiment_c/prereg.json is not the frozen one; refusing")
    return json.load(open(C_PREREG, encoding="utf-8"))["populations"]


def flags(abc: str | None, pops: dict) -> dict:
    """voices is a property of any score that parses (over the length cap too); a piece over the cap, or one that
    does not parse, is coherent under neither population (audit of 92fa748)."""
    try:
        p = parse_abc(strip_unseen_mark(abc) or "")
    except Exception:  # noqa: BLE001 - unparseable: no voices, coherent under neither population
        return {"voices": 0, "coherent": {"R": False, "N": False}}
    v = int(voice_count(p))
    try:
        check_length(p)
    except Exception:  # noqa: BLE001 - over the length cap: coherent under neither population
        return {"voices": v, "coherent": {"R": False, "N": False}}
    return {"voices": v,
            "coherent": {"R": bool(passes_r(p, pops["R"])), "N": bool(passes(p, pops["N"]))}}


# ------------------------------------------------------------------------------------------------ Amendment A7
# A7 (docs/v3/PREREGISTRATION.md 18, main bdd0dab), item 2: criterion 4 counts declared voices only. A separate,
# gate-only counter; mtcoh.coherence.voice_count, mteval.piece, the header writer and 12.2's bound are untouched (tests
# pin their bytes at main 783fb0c). It runs only in `run --a7`, which refuses any pool outside A7's fresh seed range
# (item 3), so no committed pool is counted under A7 before the A7 pick (item 3's order; item 4's 2x2 comes after).
A7_COMMIT = "bdd0dabf44cbca86f4b2713796b7fe97bfb137df"
A7_SEED_BASE = 1342000000  # stage0_5.a7.pick.gate_seed_base (twin, A7 item 3); a test checks it against the twin
A7_SEED_COUNT = 500  # stage0_5.a7.pick.gate_seed_count
_FIELD = __import__("re").compile(r"^([A-Za-z]):(.*)$")


def header_declared(text: str) -> set[str]:
    """A7 item 2: the header is every line from the start up to the first line that is neither an information field
    (`<letter>:`, not starting with `[`) nor a comment (`%`); blank lines are skipped. A declared voice is the first
    whitespace-delimited token after `V:` on a header line, taken literally (`V:1clef=bass` declares `1clef=bass`).
    No `V:` line in the header declares {"1"}. `%v3h` lines (comments) and body `V:` lines declare nothing."""
    out: set[str] = set()
    seen_v = False
    for ln in text.replace("\r", "").split("\n"):
        st = ln.strip()
        if not st or st.startswith("%"):
            continue
        m = _FIELD.match(st)
        if not m or st.startswith("["):
            break
        if m.group(1) == "V":
            seen_v = True
            tok = m.group(2).split()
            if tok:
                out.add(tok[0])
    return out if seen_v else {"1"}


def voice_names(text: str) -> list[str]:
    """The voice names in parse_abc's id order (id = index + 1): "1" first (piece.py creates it before reading the
    body), then each inline `[V:x]` name at its first appearance, found with piece.py's own line split, line cleaner
    and token regex, scanned as parse_abc scans (piece.py is not edited)."""
    names = ["1"]
    in_body = False
    for ln in text.replace("\r", "").split("\n"):
        st = ln.strip()
        if not st or st.startswith("%"):
            continue
        m = _FIELD.match(st)
        if m and not st.startswith("[") and (not in_body or m.group(1) in "MLKV"):
            if m.group(1) == "K":
                in_body = True
            continue
        in_body = True
        body = _piece._strip_noncanon(st)
        pos = 0
        while pos < len(body):
            t = _piece._TOKEN.match(body, pos)
            if not t:
                pos += 1
                continue
            pos = t.end()
            if t.group("voice") and t.group("vnum") not in names:
                names.append(t.group("vnum"))
    return names


def declared_voice_count(abc: str | None) -> dict:
    """A7 item 2's count and item 6's per-sample tallies, on the text flags() parses (unseen mark stripped).
    voices_a7: declared voices with at least one attacked note (voice_count's own test, coherence.py:78); 0 when
    nothing parses. An attacked note is one event that passes that test (e.attack and e.midis), as voice_count."""
    text = strip_unseen_mark(abc) or ""
    try:
        p = parse_abc(text)
    except Exception:  # noqa: BLE001 - unparseable: 0, as flags()
        return {"voices_a7": 0, "undeclared_voices": 0, "attacked_notes": 0, "undeclared_attacked_notes": 0}
    names = voice_names(text)
    decl = header_declared(text)
    n_decl = n_undecl = notes = notes_undecl = 0
    for vid, evs in p.voices.items():
        k = sum(1 for e in evs if e.attack and e.midis)
        if not k:
            continue
        name = names[vid - 1]
        notes += k
        if name in decl:
            n_decl += 1
        else:
            n_undecl += 1
            notes_undecl += k
    return {"voices_a7": n_decl, "undeclared_voices": n_undecl, "attacked_notes": notes,
            "undeclared_attacked_notes": notes_undecl}


def a7_run_fields(per_sample: list[dict]) -> dict:
    """A7 item 6, per run (reported, never gated): the undeclared-voice rate (share of samples with >= 1 undeclared
    voice that has an attacked note; all samples in the denominator) and the undeclared-note share (attacked notes in
    undeclared voices / all attacked notes, pooled; null when the run has no attacked note), with the raw counts."""
    n = len(per_sample)
    uv = sum(1 for d in per_sample if d["undeclared_voices"] > 0)
    an = sum(d["attacked_notes"] for d in per_sample)
    un = sum(d["undeclared_attacked_notes"] for d in per_sample)
    return {"undeclared_voice_rate": uv / n if n else None, "undeclared_note_share": un / an if an else None,
            "undeclared_voice_samples": uv, "attacked_notes": an, "undeclared_attacked_notes": un,
            "a7_commit": A7_COMMIT}


def sample_record(meta: dict, abc: str | None, pops: dict) -> dict:
    for k in ("n_prompt_tokens", "n_new_tokens", "stopped_at_eos"):
        if k not in meta:
            raise ValueError(f"sample {meta.get('sample_id')!r}: index row lacks {k}")
    f = flags(abc, pops)
    stopped = bool(meta["stopped_at_eos"])
    if meta.get("n_piece_tokens") is not None:
        piece, src = int(meta["n_piece_tokens"]), "n_piece_tokens"
    else:
        piece, src = int(meta["n_prompt_tokens"]) - 1 + int(meta["n_new_tokens"]) - (1 if stopped else 0), "formula"
    return {"tokens": piece, "tokens_source": src, "seed": meta.get("seed"), "n_prompt_tokens": int(meta["n_prompt_tokens"]), "n_new_tokens": int(meta["n_new_tokens"]),
            "cap_hit": not bool(meta["stopped_at_eos"]), "voices": f["voices"], "coherent": f["coherent"]}


ADAPTER = "mtcoh.stage05"


def adapter_sha256() -> str:
    return _sha(Path(__file__))


N_GATE_SAMPLES = 500  # prereg 3.2: 500 gate samples per run


def cell_from_config(train_run: Path) -> dict:
    """The run's grid cell, re-derived from its own config.json (mtmodel.train writes {"config": asdict(cfg),
    "data_meta": meta, ...}): context = config.block_size, starts = config.starts, note_q = config.note_q for note
    runs (null for work runs), headers = not meta.v3h.stripped (mt-prepare --strip-v3h, as mtmodel.sample reads it).
    The meta is <config.data>/meta.json when that file exists (its sha256 must equal config.json's data_meta_sha256),
    else config.json's embedded data_meta. Never from hand flags (audit of 92fa748)."""
    cj = json.load(open(train_run / "config.json", encoding="utf-8"))
    cfg, meta = cj.get("config") or {}, cj.get("data_meta") or {}
    mp = Path(str(cfg.get("data") or "")) / "meta.json" if cfg.get("data") else None
    if mp is not None and mp.is_file():  # <config.data>/meta.json (model lane): it must be the meta the run trained on
        if cj.get("data_meta_sha256") and _sha(mp) != cj["data_meta_sha256"]:
            raise SystemExit(f"{mp}: not the data meta this run trained on (config.json data_meta_sha256)")
        meta = json.load(open(mp, encoding="utf-8"))
    starts = cfg.get("starts")
    if starts not in ("work", "note"):
        raise SystemExit(f"{train_run}/config.json: config.starts {starts!r} is not work or note")
    note_q = cfg.get("note_q") if starts == "note" else None
    if starts == "note" and note_q not in (0.5, 0.75):
        raise SystemExit(f"{train_run}/config.json: note_q {note_q!r} is not 0.5 or 0.75")
    tok = (meta.get("tokenizer") or {}).get("sha256")
    if not tok:
        raise SystemExit(f"{train_run}/config.json: data_meta.tokenizer.sha256 missing")
    return {"context": int(cfg["block_size"]), "starts": starts, "note_q": note_q,
            "headers": not bool((meta.get("v3h") or {}).get("stripped")), "train_seed": cfg.get("seed"),
            "tokenizer_sha256": tok}


def run_record(run_dir: str, train_run: str, build_manifest: str, tokenizer: str, val_bpb: str | None = None,
               name: str | None = None, a7: bool = False) -> dict:
    tr = Path(train_run)
    if Path(run_dir).resolve().name != tr.resolve().name:
        raise SystemExit(f"the sample run {Path(run_dir).name!r} and the training run {tr.name!r} differ in name")
    cell = cell_from_config(tr)
    if cell["tokenizer_sha256"] != _sha(Path(tokenizer)):
        raise SystemExit(f"{tr}: the run's tokenizer is not {tokenizer}")
    pops = populations()
    items = list(iter_run(run_dir))
    have = [it.meta.get("seed") for it in items]
    if a7:  # A7 item 3: the fresh pools only; checked before any sample is read or counted
        want = {A7_SEED_BASE + i for i in range(A7_SEED_COUNT)}
        rule = f"A7's fresh seeds {A7_SEED_BASE}-{A7_SEED_BASE + A7_SEED_COUNT - 1}"
    else:
        want = {int(cell["train_seed"]) * 1_000_000 + i for i in range(N_GATE_SAMPLES)}
        rule = "seeds train_seed x 1e6 + 0..499"
    if len(items) != N_GATE_SAMPLES or set(have) != want or len(set(have)) != len(have):
        raise SystemExit(f"{run_dir}: need exactly {N_GATE_SAMPLES} samples with {rule} (have {len(items)})")
    samples = [sample_record(it.meta, it.abc, pops) for it in items]
    a7_rows = None
    if a7:
        a7_rows = [declared_voice_count(it.abc) for it in items]
        for srec, d in zip(samples, a7_rows):
            srec.update(d)
    src = {k: sum(1 for x in samples if x["tokens_source"] == k) for k in ("n_piece_tokens", "formula")}
    cks = {str(it.meta.get("checkpoint_sha256") or "") for it in items}
    if len(cks) != 1 or "" in cks:
        raise SystemExit(f"{run_dir}: index rows must carry one checkpoint_sha256 (found {sorted(cks)[:3]})")
    ck = next(iter(cks))
    best = tr / "ckpt" / "best.pt"
    if not best.is_file() or _sha(best) != ck:
        raise SystemExit(f"{best}: not the checkpoint the samples came from ({ck[:12]})")
    vbp = Path(val_bpb) if val_bpb else tr / "val_bpb.json"
    vb = json.load(open(vbp, encoding="utf-8"))
    if not isinstance(vb, dict) or not vb.get("checkpoint_sha256"):
        raise SystemExit(f"{vbp} has no checkpoint_sha256 (required)")
    if vb["checkpoint_sha256"] != ck:
        raise SystemExit(f"{vbp} scores checkpoint {vb['checkpoint_sha256'][:12]}, the samples come from {ck[:12]}")
    man_files = json.load(open(build_manifest, encoding="utf-8")).get("files", {})
    val_want = (man_files.get("c1750/val.jsonl") or {}).get("sha256")
    if not vb.get("val_sha256") or vb["val_sha256"] != val_want:
        raise SystemExit(f"{vbp}: val_sha256 {vb.get('val_sha256')!r} is not the build manifest's c1750/val.jsonl "
                         f"({val_want})")
    bpb = vb.get("bpb")
    if not isinstance(bpb, (int, float)):
        raise SystemExit(f"{vbp}: no 'bpb' number")
    sdir = Path(run_dir) / "samples" if (Path(run_dir) / "samples").is_dir() else Path(run_dir)
    return {"name": name or tr.resolve().name, "context": cell["context"], "starts": cell["starts"],
            "headers": cell["headers"], "note_q": cell["note_q"], "bpb": float(bpb), "tokens_source_counts": src,
            "samples": samples, **(a7_run_fields(a7_rows) if a7 else {}),
            "provenance": {"adapter": ADAPTER, "adapter_sha256": adapter_sha256(),
                           "run_dir": Path(run_dir).resolve().name, "config_sha256": _sha(tr / "config.json"),
                           "index_sha256": _sha(sdir / "index.jsonl"), "val_bpb_sha256": _sha(vbp),
                           "checkpoint_sha256": ck, "build_manifest_sha256": _sha(Path(build_manifest)),
                           "tokenizer_sha256": cell["tokenizer_sha256"]}}


def _split_file(build_dir: Path, split: str) -> tuple[Path, str]:
    man = json.load(open(build_dir / "manifest.json", encoding="utf-8"))["files"]
    keys = [k for k in man if k.endswith(f"/{split}.jsonl") or k == f"{split}.jsonl"]
    keys = [k for k in keys if "eval_only" not in k]
    if len(keys) != 1:
        raise SystemExit(f"{build_dir}/manifest.json: expected one {split}.jsonl entry, found {keys}")
    p = build_dir / keys[0]
    if _sha(p) != man[keys[0]]["sha256"]:
        raise SystemExit(f"{p} differs from its manifest entry")
    return p, keys[0]


def load_tokens(path: str, build_dir: str, tokenizer: str) -> dict[str, int]:
    """tokens.json = {"tokenizer_sha256", "train_sha256", "counts": {id: n}} (model lane, 2026-12-03): the tokenizer
    must be the one given (its file's sha256) and train_sha256 the build manifest's c1750/train.jsonl."""
    d = json.load(open(path, encoding="utf-8"))
    if not isinstance(d, dict) or not isinstance(d.get("counts"), dict):
        raise SystemExit(f"{path}: expected {{tokenizer_sha256, train_sha256, counts}}")
    if d.get("tokenizer_sha256") != _sha(Path(tokenizer)):
        raise SystemExit(f"{path}: tokenizer_sha256 is not {tokenizer}'s")
    man = json.load(open(Path(build_dir) / "manifest.json", encoding="utf-8"))["files"]
    if d.get("train_sha256") != (man.get("c1750/train.jsonl") or {}).get("sha256"):
        raise SystemExit(f"{path}: train_sha256 is not the build manifest's c1750/train.jsonl")
    return {str(k): int(v) for k, v in d["counts"].items()}


def reference(build_dir: str, tokens: dict[str, int], tokens_path: str | None = None,
              tokenizer: str | None = None) -> dict:
    b = Path(build_dir)
    pops = populations()
    out = {"build_manifest_sha256": _sha(b / "manifest.json")}
    val_p, val_key = _split_file(b, "val")
    vals = [json.loads(ln) for ln in open(val_p, encoding="utf-8") if ln.strip()]
    vf = [flags(r.get("abc"), pops) for r in vals]
    out["c_val_coherent"] = {pop: sum(f["coherent"][pop] for f in vf) / len(vf) for pop in ("R", "N")}
    tr_p, tr_key = _split_file(b, "train")
    works = []
    missing = []
    for ln in open(tr_p, encoding="utf-8"):
        if not ln.strip():
            continue
        r = json.loads(ln)
        rid = str(r["id"])
        if rid not in tokens:
            missing.append(rid)
            continue
        works.append({"id": rid, "tokens": int(tokens[rid]), "notes": int(r["notes"]),
                      "voices": flags(r.get("abc"), pops)["voices"]})
    if missing:
        raise SystemExit(f"{len(missing)} c_train ids have no token count (e.g. {missing[0]})")
    out["c_train"] = works
    out["n"] = {"c_val": len(vals), "c_train": len(works), "c_train_voices_0": sum(1 for w in works if w["voices"] == 0)}
    out["provenance"] = {"adapter": ADAPTER, "adapter_sha256": adapter_sha256(),
                         "build_manifest_sha256": out["build_manifest_sha256"],
                         "splits": {val_key: _sha(val_p), tr_key: _sha(tr_p)},
                         "tokens_sha256": _sha(Path(tokens_path)) if tokens_path else None,
                         "tokenizer_sha256": _sha(Path(tokenizer)) if tokenizer else None}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="mtcoh.stage05")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    for a in ("--run-dir", "--train-run", "--build-manifest", "--tokenizer", "--out"):
        r.add_argument(a, required=True)
    r.add_argument("--val-bpb", help="default: <train run>/val_bpb.json")
    r.add_argument("--name", help="default: the training run's directory name")
    r.add_argument("--a7", action="store_true", help="A7: a fresh pool (seeds 1342000000-1342000499 only); adds "
                   "voices_a7 per sample and item 6's rates per run")
    f = sub.add_parser("reference")
    for a in ("--build-dir", "--tokens", "--tokenizer", "--out"):
        f.add_argument(a, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "run":
        rec = run_record(a.run_dir, a.train_run, a.build_manifest, a.tokenizer, a.val_bpb, a.name, a.a7)
    else:
        rec = reference(a.build_dir, load_tokens(a.tokens, a.build_dir, a.tokenizer), a.tokens, a.tokenizer)
    Path(a.out).write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"-> {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
