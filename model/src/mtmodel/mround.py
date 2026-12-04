"""v3 mechanism (a), one round's training data (docs/v3/PREREGISTRATION.md 12.2 steps 4-6). Detector-free: it reads
the pool's ABC, the committed kept list and the corpus data dir, nothing else.

  commit   r<k>/commit.json names the round's pool (samples digest + index sha256) and kept.json (sha256). It is
           committed to git (tracked, unchanged against HEAD) before anything trains on the kept pieces (step 6).
  data     G_{k+1}'s data dir: the corpus data's streams (symlinked, unchanged) plus a 'sel' stream of the kept
           pieces only (round k's, 12.2 step 4), the %unseen mark stripped, canonical ABC, tokenized with the corpus
           data's frozen tokenizer and the same augmentation (its epochs and seed; variants train_sel_e0..e7). The
           pieces are in sample_id order, so the transposition shifts never depend on the ranking.
  H        sel_pieces.json gives each kept piece's token span in every variant file, so H's stream (mecha.h_stream)
           draws a piece's variant from exactly the tokens the sel stream holds (12.2 step 5).

meta["mecha"] records what went in; mt-train refuses a 'sel' stream unless check_mecha_data (or arm E's gate) accepts
it: the source corpus data unchanged, the commit file committed and re-hashing, the kept ids those of the commit.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path

from .corpus import check_canonical_abc, file_sha256

SEL = "sel"


def ids_sha256(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


def dir_digest(sdir: Path) -> dict:
    """{n_files, sha256}: sha256 over sorted 'name<TAB>sha256' lines of every file in a samples dir (as arm E)."""
    lines = [f"{p.name}\t{file_sha256(p)}" for p in sorted(Path(sdir).iterdir()) if p.is_file()]
    return {"n_files": len(lines), "sha256": hashlib.sha256("\n".join(lines).encode()).hexdigest()}


def pool_digest(pool_dir: Path) -> dict:
    sdir = Path(pool_dir) / "samples"
    return {**dir_digest(sdir), "index_sha256": file_sha256(sdir / "index.jsonl")}


def pool_ids(pool_dir: Path) -> list[str]:
    return [json.loads(x)["sample_id"] for x in open(Path(pool_dir) / "samples" / "index.jsonl") if x.strip()]


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)


def at(repo: Path, p: str) -> Path:
    """A committed record's path: relative to the repository (committed files carry no machine path)."""
    return Path(p) if Path(p).is_absolute() else Path(repo) / p


def corpus_inputs(meta: dict) -> dict:
    """{"train": [sha256], "val": [sha256]} of a data dir's corpus inputs (sorted), as btune.checkpoint_inputs."""
    ins = meta.get("inputs") or {}
    return {"train": sorted(i["sha256"] for i in ins.get("train") or []),
            "val": sorted(i["sha256"] for i in ins.get("val") or [])}


def verify_round_commit(path: Path, repo: Path) -> dict:
    """The round's commit file must be tracked and unchanged against HEAD in repo, the code's own repository (audit
    K5), and its pool and kept.json must re-hash to it (12.2 step 6: hash-frozen before the next round trains)."""
    from .btune import check_repo
    path, repo = Path(path).resolve(), check_repo(Path(repo)).resolve()
    try:
        rel = str(path.relative_to(repo))
    except ValueError:
        raise ValueError(f"{path}: the round commit is not inside {repo}") from None
    if _git(repo, "ls-files", "--error-unmatch", "--", rel).returncode != 0:
        raise ValueError(f"{rel}: the round commit is not committed to git")
    if _git(repo, "diff", "--quiet", "HEAD", "--", rel).returncode != 0:
        raise ValueError(f"{rel}: the round commit differs from HEAD")
    rec = json.loads(path.read_text())
    pool, kept = at(repo, rec["pool"]["dir"]), at(repo, rec["kept"]["path"])
    got = pool_digest(pool)
    if any(got[k] != rec["pool"][k] for k in ("sha256", "index_sha256", "n_files")):
        raise ValueError(f"{rel}: the pool {pool} no longer matches its committed digest")
    if file_sha256(kept) != rec["kept"]["sha256"]:
        raise ValueError(f"{rel}: {kept} no longer matches its committed sha256")
    prec = pool / "pool_record.json"
    if "pool_record_sha256" not in rec["pool"] or not prec.exists() or file_sha256(prec) != rec["pool"]["pool_record_sha256"]:
        raise ValueError(f"{rel}: the pool's pool_record.json (its layout) is missing or changed")
    return rec


def kept_pieces(pool_dir: Path, kept_ids: list[str]) -> list[tuple[str, str]]:
    """(sample_id, abc) of the kept pieces in sample_id order: each a pool row, its %unseen mark stripped (the mark is
    not training data), canonical ABC (the corpus loader's rule; 12.2 (i))."""
    from .corpus import strip_unseen_mark
    known = set(pool_ids(pool_dir))
    if len(set(kept_ids)) != len(kept_ids):
        raise ValueError("kept ids repeat")
    out = []
    for sid in sorted(kept_ids):
        if sid not in known:
            raise ValueError(f"kept id {sid} is not a row of {pool_dir}")
        abc = strip_unseen_mark((Path(pool_dir) / "samples" / f"{sid}.abc").read_text(encoding="utf-8"))
        check_canonical_abc(abc, f"{pool_dir}:{sid}")
        out.append((sid, abc))
    return out


def build_round_data(orig: Path, commit_path: Path, out: Path, repo: Path, dose: float, lineage: str, corpus: dict,
                     g_k: Path, workers: int = 4) -> dict:
    """G_{k+1}'s data dir (module text). dose = the kept pieces' share of the abc stream (12.2 step 4): the training
    mix is abc = 1 - dose, sel = dose (stage 1 is score-only). corpus = the lineage's corpus inputs (audit K1): for an
    arm the pinned c1750 train / val, for a B lineage window t's g0_train / g0_val of the stamped split; orig must be
    built from exactly those, and G_k (g_k, the checkpoint G_{k+1} starts from) must have been trained on them too,
    so a lineage keeps its corpus from G_0 to G_R. The commit must be this lineage's."""
    from .prepare import StreamWriter, _transpose_all, encode_docs
    from .tokenizer import MusicTokenizer
    from .transpose import epoch_shift

    if not 0 < dose < 1:
        raise ValueError("dose must lie in (0, 1)")
    orig, out = Path(orig).resolve(), Path(out)
    meta = json.loads((orig / "meta.json").read_text())
    if meta.get("arm_e") or meta.get("mecha") or SEL in meta["streams"]:
        raise ValueError(f"{orig} is not a corpus data dir (it already has a {SEL!r} stream)")
    want = {"train": sorted(corpus["train"]), "val": sorted(corpus["val"])}
    if corpus.get("tokenizer") and meta["tokenizer"]["sha256"] != corpus["tokenizer"]:
        raise ValueError(f"{orig} is not tokenized with the pinned stage 1 tokenizer")
    if corpus_inputs(meta) != want:
        raise ValueError(f"{orig} is not built from this lineage's corpus {want} (audit K1)")
    from .btune import checkpoint_inputs
    gi = checkpoint_inputs(Path(g_k))
    if {"train": gi["train"], "val": gi["val"]} != want:
        raise ValueError(f"G_k {g_k} was not trained on this lineage's corpus (audit K1)")
    rec = verify_round_commit(commit_path, repo)
    if rec.get("lineage") != lineage:
        raise ValueError(f"the round commit is lineage {rec.get('lineage')!r}, not {lineage!r}")
    kept = json.loads(at(repo, rec["kept"]["path"]).read_text())["kept"]
    pieces = kept_pieces(at(repo, rec["pool"]["dir"]), kept)
    if not pieces:
        raise ValueError("no kept pieces")
    tok_path = meta["tokenizer"]["path"]
    if file_sha256(tok_path) != meta["tokenizer"]["sha256"]:
        raise ValueError(f"tokenizer {tok_path} changed since {orig} was built")
    tok = MusicTokenizer.load(tok_path)
    aug = meta.get("augment") or {}
    epochs, seed = int(aug.get("epochs") or 0), int(aug.get("seed") or 1909)
    if epochs < 1:
        raise ValueError(f"{orig} has no transposed variants; the sel stream takes the corpus's augmentation")
    out.mkdir(parents=True, exist_ok=False)
    for f in sorted({f for info in meta["streams"].values() for split in ("train", "val")
                     for f in (info.get(split) or {}).get("files", [])}):
        (out / f).symlink_to(orig / f)
        sp = orig / (Path(f).stem + ".starts.npy")
        if sp.exists():
            (out / sp.name).symlink_to(sp)
    ids, bodies = [sid for sid, _ in pieces], [abc for _, abc in pieces]
    budget = meta["block_size"] - 2
    info = {"mode": "abc", "train": {"files": [], "tokens": [], "bytes": [], "chunks": [], "records": len(bodies),
                                     "shifts": None, "cap": None, "keep_prob": 1.0, "chars_available": None,
                                     "records_dropped": 0}}
    spans, failed = [], 0
    for k in range(epochs):
        res = _transpose_all(bodies, [epoch_shift(seed, i, k) for i in range(len(bodies))], workers)
        failed += sum(not ok for _, _, ok in res)
        fname = f"train_{SEL}_e{k}.bin"
        firsts: list[int] = []
        docs, nbytes, _ = encode_docs(tok, "abc", [b for b, _, _ in res], budget, firsts)
        w = StreamWriter(out / fname)
        w.write(docs, nbytes, len(bodies))
        w.close()
        offs = [0]
        for d in docs:
            offs.append(offs[-1] + len(d))
        bounds = firsts + [len(docs)]
        spans.append([[offs[bounds[i]], offs[bounds[i + 1]]] for i in range(len(bodies))])
        for key, v in (("files", fname), ("tokens", w.tokens), ("bytes", w.bytes), ("chunks", w.chunks)):
            info["train"][key].append(v)
    sp_file = out / "sel_pieces.json"
    sp_file.write_text(json.dumps({"sample_ids": ids, "files": info["train"]["files"], "spans": spans}) + "\n")
    new = dict(meta)
    new["streams"] = {**meta["streams"], SEL: info}
    new["created"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    new["mecha"] = {
        "source_data": str(orig), "source_meta_sha256": file_sha256(orig / "meta.json"), "dose": dose,
        "mix": f"abc={1 - dose:g},{SEL}={dose:g}", "transpose_failed": failed, "n_pieces": len(bodies),
        "kept_ids_sha256": ids_sha256(ids), "sel_pieces_sha256": file_sha256(sp_file),
        "sel_files_sha256": {f: file_sha256(out / f) for f in info["train"]["files"]},     # audit K3
        "corpus": want, "lineage": lineage, "g_k": {"path": str(Path(g_k).resolve()), "sha256": gi["checkpoint_sha256"]},
        "commit": {"path": str(Path(commit_path).resolve()), "sha256": file_sha256(commit_path),
                   "repo": str(Path(repo).resolve()), "lineage": rec.get("lineage"), "round": rec.get("round")},
    }
    tmp = out / "meta.json.tmp"
    tmp.write_text(json.dumps(new, indent=2) + "\n")
    tmp.replace(out / "meta.json")
    return new


def check_mecha_data(meta: dict, data_dir: str | Path) -> dict | None:
    """Trainer gate for a round's data (None for data without a mecha record): the source corpus data is unchanged,
    the commit file is committed and re-hashes, the sel stream holds exactly its kept ids, sel_pieces.json is the one
    written with them."""
    me = meta.get("mecha")
    if not me:
        return None
    src = Path(me["source_data"])
    if file_sha256(src / "meta.json") != me["source_meta_sha256"]:
        raise SystemExit(f"{data_dir}: source data {src} changed since this round's data was built; refusing")
    if corpus_inputs(json.loads((src / "meta.json").read_text())) != me["corpus"]:
        raise SystemExit(f"{data_dir}: the source data is not the lineage's corpus; refusing")
    bad = [f for f, h in me["sel_files_sha256"].items() if file_sha256(Path(data_dir) / f) != h]
    if bad or sorted(me["sel_files_sha256"]) != sorted(meta["streams"]["sel"]["train"]["files"]):
        raise SystemExit(f"{data_dir}: the sel token files changed {bad}; refusing")
    c = me["commit"]
    if file_sha256(c["path"]) != c["sha256"]:
        raise SystemExit(f"{data_dir}: the round commit {c['path']} changed since this data was built; refusing")
    try:
        rec = verify_round_commit(Path(c["path"]), Path(c["repo"]))
    except ValueError as e:
        raise SystemExit(f"{data_dir}: {e}; refusing") from None
    kept = json.loads(at(Path(c["repo"]), rec["kept"]["path"]).read_text())["kept"]
    if ids_sha256(sorted(kept)) != me["kept_ids_sha256"]:
        raise SystemExit(f"{data_dir}: the 'sel' stream was not built from the committed kept list; refusing")
    if file_sha256(Path(data_dir) / "sel_pieces.json") != me["sel_pieces_sha256"]:
        raise SystemExit(f"{data_dir}: sel_pieces.json changed; refusing")
    if rec.get("lineage") != me["lineage"]:
        raise SystemExit(f"{data_dir}: built for lineage {me['lineage']!r} from a commit of {rec.get('lineage')!r}")
    return {"n_pieces": me["n_pieces"], "dose": me["dose"], "lineage": me["lineage"], "round": c.get("round"),
            "commit_sha256": c["sha256"], "mix": me["mix"], "g_k_sha256": me["g_k"]["sha256"]}


def h_variants(data_dir: Path) -> dict[str, list[list[int]]]:
    """Each kept piece's token ids in every variant, in the variant files' order (12.2 step 5: H draws one of them).
    Read from the round's data dir after check_mecha_data."""
    import numpy as np
    d = Path(data_dir)
    sp = json.loads((d / "sel_pieces.json").read_text())
    arrays = [np.memmap(d / f, dtype=np.uint16, mode="r") for f in sp["files"]]
    out = {}
    for i, sid in enumerate(sp["sample_ids"]):
        out[sid] = [[int(t) for t in arr[s[i][0]:s[i][1]]] for arr, s in zip(arrays, sp["spans"], strict=True)]
    return out
