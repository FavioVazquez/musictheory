"""v3 M11 (docs/v3/F1.md): the design-B tuning driver (prereg 12.3, windows 2.6). Skeleton: the window splits, the
predictive-drift objective (NLL only), the coherence condition and the automatic pick. Running the loops waits for F2
(the grid, R) and mechanism (a) (mtmodel.mecha).

Windows (2.6), by availability year A (expc_availability_year) on c1750v3's c_train records only (the pinned build's
c1750/train.jsonl, sha-checked; every record of split train):
  t = 1550-1599 -> 1600-1649, 1600-1649 -> 1650-1699, 1650-1699 -> 1700-1749; each window holds >= 200 records;
  A = 1750 (the death-year pile) is in no window. Records dated only by a death year stay in (option P) and are
  counted per window (disclosed).
Per transition t: G_0 trains only on c_train records with A <= the end of t, minus its validation slice; the t+1
pieces are the c_train records of window t+1. Per setting (d, h) of the grid the loop (12.2) runs R rounds from G_0
to G_R, its corpus stream being G_0's training records.
  PD_t = mean NLL_{G_0}(t+1 pieces) - mean NLL_{G_R}(t+1 pieces), per token (NLL rows of exactly those ids; the
  scorer must score each piece's body with %v3h excluded and the 3.2 sliding window: the rows' producer, not this
  module, owns that) counted only if the final pool's coherent share under the selection floor (6.3) >= the
  reference share - 3 points (the eval lane's coherence record for that pool).
Validation slice (F2 draft (e), not c_val, which 2.6 keeps out of tuning): the c_train records with A <= 1699 are
grouped once by main's mteval.halves.work_links on Items with composer=None (content hash + >= 4-bar span links),
group key "anon:" + its smallest content hash; a group is held back iff sha256(salt + key) % mod == 0. Window t's
slice = the held-back records with A <= end of t; fewer than min_records in any t -> fallback_mod for every t. The
slice gives G_0^t's best checkpoint, C_0's val p90 and the reference coherent share; the selection floor thresholds
stay as frozen (c_val p10/p5, 6.3).
Pick: the setting with the highest mean PD over the windows; ties (equal float64 means) go to the lower d, then by
tie_h. No eligible setting = no pick (M-B is not run). No target, no style marker and no instrument output is read:
only c_train dates, ids and ABC (for the grouping), NLLs and the coherence record.

Every F2 value is a required config value (no defaults), equal to the effective twin's design_b.<key> (prereg_dir
exactly docs/v3; paths fixed in code): d_grid,
h_grid, rounds, pd_mean ("tokens" = sum NLL / sum tokens, "pieces" = mean of per-piece NLL per token), uncounted
("disqualify" or "zero"), tie_h ("lower" or "higher"), g0_val {salt, mod, fallback_mod, min_records} (no fallback
past fallback_mod: B refuses), exclude_linked_next (bool: drop from window t's PD pieces the t+1 records whose
connected work group over A <= 1749 holds a record with A <= end of t; the direct-link count is reported beside it;
ruled true by connected groups at the F2 leakage audit, 2026-12-04), header_source ("g0_train": B's prompt headers
come from window t's g0_train only; leakage audit L1). Protocol-lane drafts of
2026-12-03 (2782478, DRAFT until the F2 freeze, no B run before it): pieces, disqualify, lower,
{"20261203|v3|bval|", 10, 5, 20}; exclude_linked_next true and header_source "g0_train" (F2 leakage audit, 2026-12-04).

    python -m mtmodel.btune split --config configs/btune-<name>.json --build data/build/c1750v3 --out runs/v3-btune/splits
        # writes t<i>/{g0_train,g0_val,next}.jsonl and splits.json
    python -m mtmodel.btune pick  --config configs/btune-<name>.json --split runs/v3-btune/splits --build data/build/c1750v3 \
        --stamp model/btune/stamps/<name>.json --results files.json   # stamp on main + re-derived split, then PD
    python -m mtmodel.btune verify --config ... --split ... --build ... --out <stamp>   # the one full check (10-25 min)
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

WINDOWS = ((1550, 1599), (1600, 1649), (1650, 1699), (1700, 1749))
TRANSITIONS = ((0, 1), (1, 2), (2, 3))
MIN_RECORDS = 200
EXCLUDED_YEAR = 1750
MARGIN = 0.03          # "3 points" on a share in [0, 1]
DECIMALS = 12          # the coherence margin is compared after rounding (0.77 >= 0.80 - 0.03)
YEAR_KEY = "expc_availability_year"
F2_KEYS = ("d_grid", "h_grid", "rounds", "pd_mean", "uncounted", "tie_h", "g0_val", "exclude_linked_next",
           "header_source")
G0_VAL_KEYS = ("salt", "mod", "fallback_mod", "min_records")
HALVES_PATH = "eval/src/mteval/halves.py"   # the eval lane's work grouping (2.5), called from main
TWIN_NS = "design_b"   # F2 values live at <twin>.design_b.<key>; fixed here, never chosen by a config (audit H2)
MAIN_REF = "refs/heads/main"   # never a tag or another ref named main (audit L2)
CHOICES = {"pd_mean": ("tokens", "pieces"), "uncounted": ("disqualify", "zero"), "tie_h": ("lower", "higher"),
           # B draws its %v3h headers from G_0^t's training split only (F2 12.3; leakage audit L1, 2026-12-04)
           "header_source": ("g0_train",)}


def _ids_sha(ids: list[str]) -> str:
    return hashlib.sha256("\n".join(ids).encode()).hexdigest()


def window_of(year: int) -> int | None:
    return next((i for i, (lo, hi) in enumerate(WINDOWS) if lo <= year <= hi), None)


def splits(records: list[dict]) -> list[dict]:
    """Per transition: the G_0 training ids (A <= end of t) and the t+1 ids, with counts and the death-year-only
    counts per window. Refuses an undated record and a window under MIN_RECORDS."""
    undated = [r["id"] for r in records if not isinstance(r.get(YEAR_KEY), int)]
    if undated:
        raise ValueError(f"{len(undated)} c_train records have no {YEAR_KEY} (e.g. {undated[0]})")
    per = [[r for r in records if window_of(r[YEAR_KEY]) == i] for i in range(len(WINDOWS))]
    small = [f"{WINDOWS[i][0]}-{WINDOWS[i][1]}: {len(w)}" for i, w in enumerate(per) if len(w) < MIN_RECORDS]
    if small:
        raise ValueError(f"windows under {MIN_RECORDS} c_train records (2.6 rule): {small}")
    out = []
    for t, nxt in TRANSITIONS:
        end = WINDOWS[t][1]
        g0 = sorted(r["id"] for r in records if r[YEAR_KEY] <= end)
        nx = sorted(r["id"] for r in per[nxt])
        assert not set(g0) & set(nx)
        out.append({"t": f"{WINDOWS[t][0]}-{end}", "next": f"{WINDOWS[nxt][0]}-{WINDOWS[nxt][1]}",
                    "g0_ids": g0, "next_ids": nx, "g0_n": len(g0), "next_n": len(nx),
                    "g0_ids_sha256": _ids_sha(g0), "next_ids_sha256": _ids_sha(nx),
                    "death_year_only": {"t": sum(1 for r in per[t] if r.get("year_source") == "composer_death_upper_bound"),
                                        "next": sum(1 for r in per[nxt] if r.get("year_source") == "composer_death_upper_bound")}})
    return out


def mean_nll(rows: list[dict], ids: list[str], how: str) -> float:
    """The per-token mean NLL of exactly `ids` from mt-score rows ({id, nll, nll_sum, n_tokens})."""
    by = {r["id"]: r for r in rows}
    if len(by) != len(rows) or sorted(by) != sorted(ids):
        raise ValueError("NLL rows do not cover exactly the t+1 pieces (once each)")
    if any(by[i]["nll"] is None or by[i]["n_tokens"] <= 0 for i in ids):
        raise ValueError("a t+1 piece has no NLL")
    if how == "tokens":
        return sum(by[i]["nll_sum"] for i in ids) / sum(by[i]["n_tokens"] for i in ids)
    if how == "pieces":
        return sum(by[i]["nll"] for i in ids) / len(ids)
    raise ValueError(f"pd_mean must be one of {CHOICES['pd_mean']}")


def predictive_drift(g0_rows: list[dict], gr_rows: list[dict], ids: list[str], how: str) -> float:
    return mean_nll(g0_rows, ids, how) - mean_nll(gr_rows, ids, how)


def counted(coherence: dict) -> bool:
    """The 12.3 condition from the eval lane's record of the final pool: share >= the reference share - 3 points.
    The reference is the window's held-back c_train slice (F2 draft (e)), not c_val. Rounded, so 0.77 vs 0.80 - 0.03
    is not lost to float noise."""
    for k in ("share", "reference_share", "pool_manifest_sha256"):
        if k not in coherence:
            raise ValueError(f"coherence record lacks {k!r}")
    return round(coherence["share"] - (coherence["reference_share"] - MARGIN), DECIMALS) >= 0


def _key_held(key: str, salt: str, mod: int) -> bool:
    return int(hashlib.sha256((salt + key).encode("utf-8")).hexdigest(), 16) % mod == 0


def group_keys(records: list[dict], repo: Path) -> dict:
    """Group key per record id, computed once over the records: mteval.halves.work_links on Items with composer=None
    (content-hash and >= 4-bar span links; no composer links), key = "anon:" + the group's smallest content hash;
    also the links themselves as sorted id pairs. Runs main's halves.py (a git archive of main) in a separate
    `python -I`; its sha256 and main's commit are returned."""
    import subprocess
    import sys
    import tempfile
    r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--verify", MAIN_REF + "^{commit}"], capture_output=True,
                       text=True)
    main_sha = r.stdout.strip()
    if r.returncode != 0 or not main_sha:
        raise ValueError(f"{repo}: no {MAIN_REF}")
    with tempfile.TemporaryDirectory() as td:
        tree = Path(td) / "src"
        tree.mkdir()
        arch = subprocess.run(["git", "-C", str(repo), "archive", main_sha, "eval/src/mteval"], capture_output=True)
        if arch.returncode != 0:
            raise ValueError(f"{HALVES_PATH} is not on main")
        subprocess.run(["tar", "-x", "-C", str(tree)], input=arch.stdout, check=True)
        src = tree / "eval" / "src"
        inp = Path(td) / "items.jsonl"
        inp.write_text("".join(json.dumps({"id": x["id"], "abc": x["abc"]}) + "\n" for x in records))
        code = ("import json, sys; sys.path.insert(0, sys.argv[1])\n"
                "from mteval.halves import Item, _UF, content_hash, work_links\n"
                "its = [Item(r['id'], r['abc'], None) for r in map(json.loads, open(sys.argv[2]))]\n"
                "uf = _UF(len(its))\n"
                "lk = work_links(its)\n"
                "for a, b, _ in lk: uf.union(a, b)\n"
                "m = {}\n"
                "for i in range(len(its)): m.setdefault(uf.find(i), []).append(i)\n"
                "out = {}\n"
                "for idx in m.values():\n"
                "    key = 'anon:' + min(content_hash(its[i].abc) for i in idx)\n"
                "    for i in idx: out[its[i].id] = key\n"
                "json.dump({'keys': out, 'links': sorted({tuple(sorted((its[a].id, its[b].id))) for a, b, _ in lk})},"
                " sys.stdout)\n")
        res = subprocess.run([sys.executable, "-I", "-c", code, str(src), str(inp)], capture_output=True, text=True)
        if res.returncode != 0:
            raise ValueError(f"work grouping failed: {res.stderr.strip()[-400:]}")
        halves_sha = hashlib.sha256((src / "mteval" / "halves.py").read_bytes()).hexdigest()
    got = json.loads(res.stdout)
    keys = got["keys"]
    if sorted(keys) != sorted(x["id"] for x in records):
        raise ValueError("work grouping did not return one key per record")
    return {"keys": keys, "links": [tuple(x) for x in got["links"]], "main_commit": main_sha,
            "halves_sha256": halves_sha}


def exclude_linked_next(records: list[dict], links: list[tuple[str, str]]) -> list[dict]:
    """Candidate leakage fix (open F2 audit item, switch exclude_linked_next; protocol-lane draft 2026-12-03): per
    transition, the t+1 records whose CONNECTED work group (work_links over the c_train records with A <= 1749,
    composers None, joined transitively) holds any record with A <= end of t. These are dropped from the PD pieces.
    The count with direct links only (a t+1 record linked straight to such a record) is reported beside it."""
    year = {r["id"]: r[YEAR_KEY] for r in records}
    parent = {i: i for i in year}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    nbrs: dict[str, set[str]] = {}
    for a, b in links:
        if a not in year or b not in year:
            raise ValueError(f"link ({a}, {b}) names a record outside the grouped set")
        nbrs.setdefault(a, set()).add(b)
        nbrs.setdefault(b, set()).add(a)
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    earliest: dict[str, int] = {}
    for i, y in year.items():
        r = find(i)
        earliest[r] = min(earliest.get(r, y), y)
    out = []
    for t, nxt in TRANSITIONS:
        end, (lo, hi) = WINDOWS[t][1], WINDOWS[nxt]
        cand = sorted(i for i, y in year.items() if lo <= y <= hi)
        drop = [i for i in cand if earliest[find(i)] <= end]
        direct = [i for i in cand if any(year[j] <= end for j in nbrs.get(i, ()))]
        assert set(direct) <= set(drop)
        out.append({"t": f"{WINDOWS[t][0]}-{end}", "excluded_ids": drop, "excluded_n": len(drop),
                    "excluded_direct_n": len(direct)})
    return out


def exclusion_from_keys(records: list[dict], keys: dict[str, str]) -> list[list[str]]:
    """The exclude_linked_next drop lists from the connected-group keys over A <= 1749 (re-derivable from stored
    keys): per t, the t+1 ids whose group holds a record with A <= end of t."""
    year = {r["id"]: r[YEAR_KEY] for r in records if r[YEAR_KEY] <= WINDOWS[TRANSITIONS[-1][1]][1]}
    if sorted(keys) != sorted(year):
        raise ValueError("the A <= 1749 group keys do not cover exactly those records")
    earliest: dict[str, int] = {}
    for i, y in year.items():
        earliest[keys[i]] = min(earliest.get(keys[i], y), y)
    out = []
    for t, nxt in TRANSITIONS:
        end, (lo, hi) = WINDOWS[t][1], WINDOWS[nxt]
        out.append(sorted(i for i, y in year.items() if lo <= y <= hi and earliest[keys[i]] <= end))
    return out


def derive(records: list[dict], by_id: dict[str, str], keys: dict[str, str], keys_1749: dict[str, str] | None,
           g0_val: dict) -> tuple[dict, list[dict]]:
    """Everything a split holds, from the records and the stored group keys: per t the three files' bytes and the
    id hashes. The same function writes a split and verifies one."""
    sp = splits(records)
    vs = val_slices(records, keys, g0_val)
    drops = exclusion_from_keys(records, keys_1749) if keys_1749 is not None else [[] for _ in TRANSITIONS]
    files, rows = {}, []
    for i, (w, v) in enumerate(zip(sp, vs["transitions"], strict=True)):
        assert sorted(v["val_ids"] + v["train_ids"]) == w["g0_ids"]
        drop = set(drops[i])
        nxt = [x for x in w["next_ids"] if x not in drop]
        row = {**{k: x for k, x in w.items() if not k.endswith("_ids")},
               **{k: x for k, x in v.items() if not k.endswith("_ids") and k != "t"},
               "next_excluded_linked": len(drop), "next_used": len(nxt), "next_used_ids_sha256": _ids_sha(sorted(nxt))}
        for name, ids in (("g0_train", v["train_ids"]), ("g0_val", v["val_ids"]), ("next", nxt)):
            b = "".join(by_id[x] for x in ids).encode()
            files[f"t{i}/{name}.jsonl"] = b
            row[f"{name}_sha256"] = hashlib.sha256(b).hexdigest()
        rows.append(row)
    return {"mod": vs["mod"], "files": files}, rows


def verify_split(split_dir: Path, cfg_path: Path, twin: dict, build: Path, repo: Path | None = None) -> dict:
    """A split dir is trusted only after it is re-derived (audit R1): its config sha256 is the current config's, its
    build is the pinned one, and every id list and file byte is recomputed from the build's c_train with the config's
    g0_val and the stored group keys (which must cover exactly the records they group). With repo, the grouping is
    re-run from main too (10-25 min on one core) and the stored keys must equal it."""
    split_dir = Path(split_dir)
    s = json.loads((split_dir / "splits.json").read_text())
    if s.get("config_sha256") != _sha(Path(cfg_path)):
        raise ValueError(f"{split_dir}: written under another config than {cfg_path}")
    f2 = validate(json.loads(Path(cfg_path).read_text()), twin)["f2"]
    if not same(s.get("g0_val"), f2["g0_val"]) or s.get("exclude_linked_next") is not f2["exclude_linked_next"]:
        raise ValueError(f"{split_dir}: its g0_val / exclude_linked_next are not the config's")
    lines, recs, pin = load_c_train(Path(build), twin)
    if s.get("build_manifest_sha256") != pin["build_manifest_sha256"] or s.get("train_sha256") != pin["train_sha256"]:
        raise ValueError(f"{split_dir}: split from another build or train file than {build}")
    by_id = {r["id"]: (x if x.endswith("\n") else x + "\n") for r, x in zip(recs, lines)}
    keys, keys_1749 = s.get("group_keys") or {}, s.get("group_keys_1749")
    last_end = WINDOWS[TRANSITIONS[-1][0]][1]
    if sorted(keys) != sorted(r["id"] for r in recs if r[YEAR_KEY] <= last_end):
        raise ValueError(f"{split_dir}: its group keys do not cover exactly the c_train records with A <= {last_end}")
    if f2["exclude_linked_next"] != (keys_1749 is not None):
        raise ValueError(f"{split_dir}: A <= 1749 group keys present iff exclude_linked_next")
    if repo is not None:
        if not same(keys, group_keys([r for r in recs if r[YEAR_KEY] <= last_end], Path(repo))["keys"]):
            raise ValueError(f"{split_dir}: its group keys are not main's work grouping")
        if keys_1749 is not None:
            nend = WINDOWS[TRANSITIONS[-1][1]][1]
            if not same(keys_1749, group_keys([r for r in recs if r[YEAR_KEY] <= nend], Path(repo))["keys"]):
                raise ValueError(f"{split_dir}: its A <= 1749 group keys are not main's work grouping")
    d, rows = derive(recs, by_id, keys, keys_1749, f2["g0_val"])
    for rel, b in d["files"].items():
        if (split_dir / rel).read_bytes() != b:
            raise ValueError(f"{split_dir / rel}: not what the split's inputs give")
    if s.get("mod_used") != d["mod"] or len(s.get("transitions") or []) != len(rows):
        raise ValueError(f"{split_dir}: mod / transitions differ from the re-derivation")
    for got, want in zip(s["transitions"], rows):
        if any(not same(got.get(k), v) for k, v in want.items()):
            raise ValueError(f"{split_dir}: window {want['t']} differs from the re-derivation")
    return s


def _git(repo: Path, *args: str, text: bool = True):
    import subprocess
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=text)


def _main_halves_sha(repo: Path) -> tuple[str, str]:
    main = _git(repo, "rev-parse", "--verify", MAIN_REF + "^{commit}").stdout.strip()
    r = _git(repo, "show", f"{main}:{HALVES_PATH}", text=False)
    if not main or r.returncode != 0:
        raise ValueError(f"{repo}: {HALVES_PATH} is not on {MAIN_REF}")
    return main, hashlib.sha256(r.stdout).hexdigest()


def _common_dir(path: Path) -> Path | None:
    r = _git(Path(path), "rev-parse", "--path-format=absolute", "--git-common-dir")
    return Path(r.stdout.strip()).resolve() if r.returncode == 0 and r.stdout.strip() else None


def _code_common_dir() -> Path | None:
    return _common_dir(Path(__file__).resolve().parent)


def check_repo(repo: Path) -> Path:
    """--repo must be the code's own repository (same git common dir as this file's checkout): the twin, main's
    grouping and every on-main check are read from it, so another clone with its own main cannot stand in (T2)."""
    got, want = _common_dir(Path(repo)), _code_common_dir()
    if got is None or want is None or got != want:
        raise ValueError(f"--repo {repo} is not the repository this code runs from")
    return Path(repo)


def write_stamp(split_dir: Path, cfg_path: Path, twin: dict, build: Path, repo: Path, out: Path) -> dict:
    """The one full check of a split (audit S1): verify_split with main's grouping re-run, then a stamp naming the
    split's sha256, its config and build, and main's commit and halves.py sha256. The stamp is committed to git and
    merged to main; pick and mecha B mode accept a split only with a stamp that is on main as committed."""
    verify_split(split_dir, cfg_path, twin, build, repo)
    main, halves = _main_halves_sha(repo)
    s = json.loads((Path(split_dir) / "splits.json").read_text())
    stamp = {"splits_sha256": _sha(Path(split_dir) / "splits.json"), "config_sha256": s["config_sha256"],
             "build_manifest_sha256": s["build_manifest_sha256"], "main_commit": main, "halves_sha256": halves,
             "exclude_linked_next": s["exclude_linked_next"]}
    Path(out).write_text(json.dumps(stamp, indent=1) + "\n")
    return stamp


def committed_on_main_file(path: Path, repo: Path, what: str) -> Path:
    """path must lie inside the PROJECT repository (repo) and be committed on refs/heads/main with these very bytes;
    the stamp file's own repo is never asked (audit T1)."""
    path, repo = Path(path).resolve(), Path(repo)
    top = Path(_git(repo, "rev-parse", "--show-toplevel").stdout.strip() or "/nonexistent").resolve()
    try:
        rel = str(path.relative_to(top))
    except ValueError:
        raise ValueError(f"{path}: {what} is not inside the project repository {top}") from None
    tracked = _git(repo, "ls-files", "--full-name", "--error-unmatch", "--", rel).returncode == 0
    on_main = _git(repo, "show", f"{MAIN_REF}:{rel}", text=False)
    if not tracked or on_main.returncode != 0 or on_main.stdout != path.read_bytes():
        raise ValueError(f"{path}: {what} is not committed on main as it is")
    return path


def check_stamp(split_dir: Path, stamp_path: Path, repo: Path) -> dict:
    """A split's grouping counts as checked only by a stamp from write_stamp that is committed on main with these very
    bytes, names this splits.json's sha256, and was made against the halves.py main has now (else re-stamp)."""
    stamp_path = committed_on_main_file(stamp_path, repo, "the split's stamp")
    st = json.loads(stamp_path.read_text())
    if st.get("splits_sha256") != _sha(Path(split_dir) / "splits.json"):
        raise ValueError(f"{split_dir}: splits.json is not the one the stamp checked")
    if st.get("halves_sha256") != _main_halves_sha(Path(repo))[1]:
        raise ValueError(f"{stamp_path}: made against another halves.py than main's; re-stamp the split")
    return st


def val_slices(records: list[dict], keys: dict[str, str], g0_val: dict) -> dict:
    """G_0^t's validation slice per transition (F2 draft (e)): held back iff sha256(salt + group key) % mod == 0,
    over the records with A <= the last t's end; window t's val = held-back records with A <= end of t, its training
    records the others with A <= end of t (also the loop's corpus stream). If any t's slice has fewer than
    min_records, fallback_mod is used for every t; if one still has fewer, B refuses (no further fallback). A group
    never straddles the slice."""
    last_end = WINDOWS[TRANSITIONS[-1][0]][1]
    pool = [r for r in records if r[YEAR_KEY] <= last_end]
    if any(r["id"] not in keys for r in pool):
        raise ValueError("a record has no group key")

    def build(mod: int) -> list[dict]:
        held = {r["id"] for r in pool if _key_held(keys[r["id"]], g0_val["salt"], mod)}
        out = []
        for t, _ in TRANSITIONS:
            end = WINDOWS[t][1]
            ids = sorted(r["id"] for r in pool if r[YEAR_KEY] <= end)
            out.append({"t": f"{WINDOWS[t][0]}-{end}", "mod": mod, "val_ids": [x for x in ids if x in held],
                        "train_ids": [x for x in ids if x not in held]})
        return out

    sl = build(g0_val["mod"])
    if min(len(s["val_ids"]) for s in sl) < g0_val["min_records"]:
        sl = build(g0_val["fallback_mod"])
        if min(len(s["val_ids"]) for s in sl) < g0_val["min_records"]:   # no further fallback (director 2026-12-03)
            raise ValueError(f"a validation slice holds < {g0_val['min_records']} records even at % "
                             f"{g0_val['fallback_mod']}: B refuses to pick (as for no eligible setting)")
    for s in sl:
        s.update(val_n=len(s["val_ids"]), train_n=len(s["train_ids"]), val_ids_sha256=_ids_sha(s["val_ids"]),
                 train_ids_sha256=_ids_sha(s["train_ids"]))
    return {"mod": sl[0]["mod"], "transitions": sl}


def validate(cfg: dict, twin: dict | None) -> dict:
    """btune is v3-only: prereg_dir must be exactly "docs/v3" (no other spelling skips the check; audit H1), and every
    F2 value must equal the effective twin's at the fixed path design_b.<key> (no config-chosen paths; audit H2)."""
    if cfg.get("prereg_dir") != "docs/v3":
        raise ValueError(f"btune runs only under prereg_dir 'docs/v3' (got {cfg.get('prereg_dir')!r})")
    if "twin_paths" in cfg:
        raise ValueError("twin_paths is not a btune config key: the F2 paths are fixed in code (design_b.<key>)")
    f2 = cfg.get("f2", {})
    lacking = [k for k in F2_KEYS if k not in f2]
    if lacking:
        raise ValueError(f"F2 values missing (no defaults; they come from the F2 twin): {lacking}")
    for k, allowed in CHOICES.items():
        if f2[k] not in allowed:
            raise ValueError(f"{k} must be one of {allowed}, not {f2[k]!r}")
    if not isinstance(f2["exclude_linked_next"], bool):
        raise ValueError("exclude_linked_next must be true or false")
    if not isinstance(f2["g0_val"], dict) or sorted(f2["g0_val"]) != sorted(G0_VAL_KEYS):
        raise ValueError(f"g0_val must have exactly {G0_VAL_KEYS}")
    if twin is None:
        raise ValueError("no effective v3 twin on main to check the F2 values against")
    node = twin.get(TWIN_NS)
    for k in F2_KEYS:
        if not isinstance(node, dict) or k not in node:
            raise ValueError(f"F2 value {k}: the twin has no {TWIN_NS}.{k} (F2 not frozen yet?)")
        if not same(node[k], f2[k]):
            raise ValueError(f"F2 value {k} = {f2[k]!r}, but the committed twin's {TWIN_NS}.{k} is {node[k]!r}")
    return cfg


def _sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def same(a, b) -> bool:
    """Equal as canonical JSON: types count at every depth (10 is not 10.0, true is not 1.0; audit R4)."""
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def check_pin(msha: str, twin: dict) -> None:
    from .protocol import build_pins, tokenizer_for
    if msha not in build_pins(twin) or not tokenizer_for(twin, msha)[0]:
        raise ValueError(f"manifest {msha[:12]} is not a build the v3 protocol pins")
    if not any(str((d or {}).get("name", "")).startswith("c1750") and (d or {}).get("manifest_sha256") == msha
               for d in twin.get("data_builds") or []):
        raise ValueError(f"the pinned build {msha[:12]} is not the stage 1 (c1750*) build")


def manifest_file_sha(build: Path, rel: str) -> str:
    files = json.loads((Path(build) / "manifest.json").read_text()).get("files") or {}
    want = files.get(rel)
    want = want.get("sha256") if isinstance(want, dict) else want
    if not want or _sha(Path(build) / rel) != want:
        raise ValueError(f"{Path(build) / rel}: sha256 does not match the build manifest")
    return want


def checkpoint_inputs(ckpt: Path) -> dict:
    """A checkpoint's data provenance (audit R2): its data dir's meta.json must hash to the checkpoint's
    data_meta_sha256; returns the checkpoint's sha256 and the sha256s of the meta's train and val inputs."""
    import torch
    ck = torch.load(Path(ckpt), map_location="cpu", weights_only=True)   # no pickle code runs (audit S4)
    data = (ck.get("config") or {}).get("data")
    meta = Path(data or "") / "meta.json"
    if not data or not meta.exists() or _sha(meta) != ck.get("data_meta_sha256"):
        raise ValueError(f"{ckpt}: its data meta is missing or does not hash to the checkpoint's data_meta_sha256")
    m = json.loads(meta.read_text())
    ins = m.get("inputs") or {}
    return {"checkpoint_sha256": _sha(Path(ckpt)), "train": sorted(i["sha256"] for i in ins.get("train") or []),
            "val": sorted(i["sha256"] for i in ins.get("val") or [])}


def load_c_train(build: Path, twin: dict) -> tuple[list[str], list[dict], dict]:
    """c_train of the pinned c1750v3 build only (audit M1): the build's manifest must be one the effective twin pins
    (a c1750* entry), its c1750/train.jsonl must match the manifest's sha256, and every record must be a c1750 record
    of the train split (expc_v142_split == "train"): c_val, c_test, eval_only and targets are refused."""
    build = Path(build)
    msha = _sha(build / "manifest.json")
    try:
        check_pin(msha, twin)
    except ValueError as e:
        raise ValueError(f"{build}: {e}") from None
    want = manifest_file_sha(build, "c1750/train.jsonl")
    train = build / "c1750" / "train.jsonl"
    lines = [x for x in open(train) if x.strip()]
    recs = [json.loads(x) for x in lines]
    bad = [r.get("id") for r in recs if r.get("expc_v142_split") != "train" or "c1750" not in (r.get("experiments") or [])]
    if bad:
        raise ValueError(f"{len(bad)} records are not c1750 train-split records (e.g. {bad[0]})")
    return lines, recs, {"build_manifest_sha256": msha, "train_sha256": want}


def settings(f2: dict) -> list[tuple[float, float]]:
    return [(d, h) for d in sorted(f2["d_grid"]) for h in sorted(f2["h_grid"])]


def pick(results: dict, f2: dict) -> dict:
    """results[f"d{d}-h{h}"][t] = {"pd": float, "coherence": {...}} for every setting and transition. Returns every
    setting's mean PD (or why it is out) and the pick: highest mean, ties to the lower d, then by tie_h. A tie is an
    equal float64 mean PD (F2 draft (c)), the mean summed in window order."""
    ts = [f"{WINDOWS[t][0]}-{WINDOWS[t][1]}" for t, _ in TRANSITIONS]
    table = {}
    for d, h in settings(f2):
        key = f"d{d:g}-h{h:g}"
        if key not in results or sorted(results[key]) != sorted(ts):
            raise ValueError(f"setting {key}: results must have exactly the transitions {ts}")
        pds, out = [], None
        for t in ts:
            ok = counted(results[key][t]["coherence"])
            if not ok and f2["uncounted"] == "disqualify":
                out = f"window {t} not counted (coherent share below the reference slice's share - 3 points)"
            pds.append(results[key][t]["pd"] if ok else 0.0)
        table[key] = {"d": d, "h": h, "pd": dict(zip(ts, pds)), "mean_pd": None if out else sum(pds) / len(pds),
                      "out": out}
    live = [v for v in table.values() if v["mean_pd"] is not None]
    if not live:
        raise ValueError("no setting is eligible (every one has an uncounted window): no pick, M-B is not run")
    sign = 1 if f2["tie_h"] == "lower" else -1
    best = min(live, key=lambda v: (-v["mean_pd"], v["d"], sign * v["h"]))
    return {"settings": table, "pick": {"d": best["d"], "h": best["h"], "mean_pd": best["mean_pd"]}}


def _rows(p: Path) -> list[dict]:
    return [json.loads(x) for x in open(p) if x.strip()]


def gather(spec: dict, split_dir: Path, f2: dict) -> dict:
    """pick's input built from files, not declared numbers (audit M3). spec[f"d{d}-h{h}"][t] = {"g0_checkpoint",
    "g0_nll", "gr_checkpoint", "gr_nll", "coherence": paths}. Call on a split verify_split accepted. PD is computed
    here by predictive_drift over exactly window t's PD pieces (t<i>/next.jsonl, whose ids must hash to splits.json's
    next_used_ids_sha256). Every NLL row must carry its checkpoint's sha256, and G_0 must have been trained on the
    window's g0_train with val g0_val (its data meta; audit R2/R6). The coherence record must name that window's
    reference slice (reference_slice_ids_sha256 == the slice's val_ids_sha256)."""
    split_dir = Path(split_dir)
    s = json.loads((split_dir / "splits.json").read_text())
    g0_seen: dict[str, dict] = {}
    out: dict = {}
    for key, per_t in spec.items():
        out[key] = {}
        for i, tr in enumerate(s["transitions"]):
            t = tr["t"]
            if t not in per_t:
                raise ValueError(f"setting {key}: no files for window {t}")
            nf = split_dir / f"t{i}" / "next.jsonl"
            if _sha(nf) != tr["next_sha256"]:
                raise ValueError(f"{nf}: changed since the split")
            ids = sorted(r["id"] for r in _rows(nf))
            if _ids_sha(ids) != tr["next_used_ids_sha256"]:
                raise ValueError(f"{nf}: ids do not match splits.json")
            f = per_t[t]
            g0p = str(Path(f["g0_checkpoint"]).resolve())
            if g0p not in g0_seen:
                g0_seen[g0p] = checkpoint_inputs(Path(g0p))
            ci = g0_seen[g0p]
            if ci["train"] != [tr["g0_train_sha256"]] or ci["val"] != [tr["g0_val_sha256"]]:
                raise ValueError(f"setting {key} window {t}: G_0 was not trained on this window's g0_train / g0_val")
            g0_rows, gr_rows = _rows(f["g0_nll"]), _rows(f["gr_nll"])
            for rows, ck in ((g0_rows, ci["checkpoint_sha256"]), (gr_rows, _sha(Path(f["gr_checkpoint"])))):
                if any(r.get("checkpoint_sha256") != ck for r in rows):
                    raise ValueError(f"setting {key} window {t}: NLL rows not from the named checkpoint")
            coh = json.loads(Path(per_t[t]["coherence"]).read_text())
            if coh.get("reference_slice_ids_sha256") != tr["val_ids_sha256"]:
                raise ValueError(f"setting {key} window {t}: the coherence record's reference is not this window's "
                                 "held-back slice")
            out[key][t] = {"pd": predictive_drift(g0_rows, gr_rows, ids, f2["pd_mean"]), "coherence": coh}
    return out


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split")
    s.add_argument("--config", required=True)
    s.add_argument("--build", required=True, help="the pinned c1750v3 build (data/build/c1750v3)")
    s.add_argument("--out", required=True)
    s.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p = sub.add_parser("pick")
    p.add_argument("--config", required=True)
    p.add_argument("--split", required=True, help="the split dir (splits.json, t<i>/next.jsonl)")
    p.add_argument("--results", required=True, help="per setting and window: g0/gr checkpoint, g0/gr NLL, coherence")
    p.add_argument("--build", required=True, help="the pinned c1750v3 build the split was made from")
    p.add_argument("--stamp", required=True, help="the split's stamp (btune verify), committed on main")
    v = sub.add_parser("verify")
    v.add_argument("--config", required=True)
    v.add_argument("--split", required=True)
    v.add_argument("--build", required=True)
    v.add_argument("--out", required=True, help="the stamp to write (then commit it; the director merges it)")
    v.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args(argv)
    cfg = json.loads(Path(a.config).read_text())
    from .protocol import effective
    check_repo(Path(a.repo))
    twin = effective(Path(a.repo))
    validate(cfg, twin)
    if a.cmd == "split":
        out = Path(a.out)
        if out.exists() and any(out.iterdir()):
            raise ValueError(f"{out} is not empty: a split is written once (audit L4)")
        lines, recs, pin = load_c_train(Path(a.build), twin)
        by_id = {r["id"]: (x if x.endswith("\n") else x + "\n") for r, x in zip(recs, lines)}
        last_end = WINDOWS[TRANSITIONS[-1][0]][1]
        grouping = group_keys([r for r in recs if r[YEAR_KEY] <= last_end], Path(a.repo))
        keys_1749, direct = None, [0 for _ in TRANSITIONS]
        if cfg["f2"]["exclude_linked_next"]:
            next_end = WINDOWS[TRANSITIONS[-1][1]][1]
            g49 = group_keys([r for r in recs if r[YEAR_KEY] <= next_end], Path(a.repo))
            keys_1749 = g49["keys"]
            ex = exclude_linked_next(recs, g49["links"])
            assert [e["excluded_ids"] for e in ex] == exclusion_from_keys(recs, keys_1749)
            direct = [e["excluded_direct_n"] for e in ex]
        d, rows = derive(recs, by_id, grouping["keys"], keys_1749, cfg["f2"]["g0_val"])
        for rel, b in d["files"].items():
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            (out / rel).write_bytes(b)
        summary = [{**r, "next_excluded_direct": n} for r, n in zip(rows, direct)]
        (out / "splits.json").write_text(json.dumps({
            **pin, "config_sha256": _sha(Path(a.config)), "g0_val": cfg["f2"]["g0_val"],
            "exclude_linked_next": cfg["f2"]["exclude_linked_next"], "mod_used": d["mod"],
            "grouping": {k: grouping[k] for k in ("main_commit", "halves_sha256")},
            "groups": len(set(grouping["keys"].values())), "group_keys": grouping["keys"],
            "group_keys_1749": keys_1749, "transitions": summary}, indent=1) + "\n")
        print(json.dumps(summary, indent=1))
    elif a.cmd == "verify":
        print(json.dumps(write_stamp(Path(a.split), Path(a.config), twin, Path(a.build), Path(a.repo), Path(a.out))))
    else:
        check_stamp(Path(a.split), Path(a.stamp), Path(a.repo))
        verify_split(Path(a.split), Path(a.config), twin, Path(a.build))
        res = gather(json.loads(Path(a.results).read_text()), Path(a.split), cfg["f2"])
        print(json.dumps(pick(res, cfg["f2"]), indent=1))


if __name__ == "__main__":
    main()
