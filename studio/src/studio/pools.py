"""Pre-registered generation pools: which dirs, which pieces, and whether eval has frozen them.

A pools page shows, per experiment, one tab per arm and, per training seed, the first N samples by sample_id (the
pre-registered "unselected first-10", prereg section 13 and Amendment 2). Nothing is ranked, filtered or chosen by
content. Real pools go on a page only once eval's freeze manifest (eval/frozen/<run>.json, committed to git) matches
the files on disk; ``freeze_status`` mirrors eval's own hashes (mteval/freezing.py) without importing eval.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from .i18n import t

PENDING_BANNER = t("page.banner.pending")


class UnseenRunError(SystemExit):
    """A run that must not be seen (v2 prereg section 0.6, "unseen_pools"): the sampler (model lane mt-sample
    --unseen; eval baseline for n-gram lineage pools) writes "unseen": true in every row of the run's index.jsonl, for
    the v2 pilot pool, arm E / E0 / n-gram / scale-check generations 0-3, and every v2 and Experiment C run until its
    report is final. A SystemExit, so no per-piece error handler can turn it into a text card."""


def refuse_unseen(rows, where) -> None:
    """Refuse the whole run if any of its index rows (or records) carries "unseen": true."""
    for r in rows:
        if isinstance(r, dict) and r.get("unseen") is True:
            raise UnseenRunError(f"refused: {where} is marked unseen (\"unseen\": true; v2 prereg section 0.6): a "
                                 f"pilot pool, an arm E generation before the last, or a v2 / Experiment C run whose "
                                 f"report is not final. The studio never reads, renders, engraves, plays or publishes it")


# The sampler's in-file mark (model lane mt-sample --unseen, mtmodel.corpus.UNSEEN_MARK): the first line of every
# sample file of an unseen run is "%unseen v2-prereg-0.6 <run id>". Matched anywhere in a text, so a copy moved out
# of its run dir, or concatenated into another file, is still refused.
UNSEEN_MARK = "%unseen v2-prereg-0.6"


def refuse_marked(text, where) -> None:
    """Refuse a score text carrying the sampler's unseen mark, wherever the file sits."""
    if isinstance(text, (bytes, bytearray)):
        text = bytes(text).decode("utf-8", "replace")
    if isinstance(text, str) and UNSEEN_MARK in text:
        i = text.index(UNSEEN_MARK)
        line = text[i:].split("\n", 1)[0].strip()[:120]
        raise UnseenRunError(f"refused: {where} carries the unseen mark ({line!r}; v2 prereg section 0.6): a sample "
                             f"of a pilot pool, an arm E generation before the last, or a v2 / Experiment C run whose "
                             f"report is not final. The studio never reads, renders, engraves, plays or publishes it")


_GUARDED: dict[str, bool] = {}


def guard_path(path: Path) -> None:
    """For a single score file: if it sits in a run's samples dir, refuse it when that run's index has unseen rows."""
    p = Path(path)
    d = p if p.is_dir() else p.parent
    for idx in (d / "index.jsonl", d / "samples" / "index.jsonl"):
        key = str(idx.resolve()) if idx.exists() else ""
        if key and key not in _GUARDED:
            refuse_unseen(_read_rows(idx), idx.parent)
            _GUARDED[key] = True

# tab order and text. Names follow docs/prereg.json "arms"; decoding facts follow the model lane's generation plan
# (runs/generation-plan-v1.4.2.md). "label" is the pre-declared caption the page must show for that pool. The texts are
# the catalogue's (page.pools.*); arms(lang) gives them in a language, ARMS in English.
def arms(lang: str = "en") -> list[dict]:
    def T(k):
        return t(k, lang)
    before, after = T("page.pools.label.before_selection"), T("page.pools.label.after_selection")
    return [
        {"key": "A", "name": T("page.pools.arm.a.name"), "about": T("page.pools.arm.a.about")},
        {"key": "B", "name": T("page.pools.arm.b.name"), "prompted": True, "about": T("page.pools.arm.b.about")},
        {"key": "B0", "name": T("page.pools.arm.b0.name"), "prompted": True, "about": T("page.pools.arm.b0.about")},
        {"key": "C", "name": T("page.pools.arm.c.name"), "label": before, "about": T("page.pools.arm.c.about")},
        {"key": "Csel", "name": T("page.pools.arm.csel.name"), "label": after, "sel": True,
         "about": T("page.pools.arm.csel.about")},
        {"key": "ckpt10", "name": T("page.pools.arm.ckpt10.name"), "about": T("page.pools.arm.ckpt10.about")},
        {"key": "ckpt30", "name": T("page.pools.arm.ckpt30.name"), "about": T("page.pools.arm.ckpt30.about")},
        {"key": "ckpt10C", "name": T("page.pools.arm.ckpt10c.name"), "label": before, "about": T("page.pools.arm.ckpt10c.about")},
        {"key": "ckpt30C", "name": T("page.pools.arm.ckpt30c.name"), "label": before, "about": T("page.pools.arm.ckpt30c.about")},
        {"key": "control", "name": T("page.pools.arm.control.name"), "label": T("page.pools.label.control"),
         "about": T("page.pools.arm.control.about")},
    ]


ARMS: list[dict] = arms()
ARM_KEYS = [a["key"] for a in ARMS]


def pool_dir(runs: Path, version: str, exp: str, arm: str, seed: int) -> Path:
    if arm == "Csel":  # eval's selected arm C (runs is then eval's runs dir)
        return runs / f"sel-{version}-{exp}-C-s{seed}"
    if arm == "control":
        return runs / f"pools-{version}-control-30m-s{seed}-armA"
    return runs / f"gen-{version}-{exp}-{arm}-s{seed}"


def samples_dir(run: Path) -> Path:
    return run / "samples" if (run / "samples").is_dir() else run


def _read_rows(idx: Path) -> list[dict]:
    rows = []
    for line in idx.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("//"):
            rows.append(json.loads(line))
    return rows


def read_index(run: Path) -> list[dict]:
    """The run's index rows; refuses a run with any "unseen" row (UnseenRunError)."""
    rows = _read_rows(samples_dir(run) / "index.jsonl")
    refuse_unseen(rows, run)
    return rows


def first_n(rows: list[dict], n: int, order: str = "sample_id") -> list[dict]:
    """The first n samples: by sample_id (string order, as eval's report picks list (a)) or in index order."""
    if order == "sample_id":
        rows = sorted(rows, key=lambda r: str(r["sample_id"]))
    elif order != "index":
        raise ValueError(f"order must be sample_id or index, not {order!r}")
    return rows[:n]


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sample_hash(row: dict, run: Path) -> str:
    """eval's per-sample hash: sha256 of the index row (sorted keys) + newline + the ABC text."""
    p = samples_dir(run) / f"{row['sample_id']}.abc"
    text = p.read_bytes().decode("utf-8", errors="replace") if p.exists() else ""
    return _sha((json.dumps(row, sort_keys=True) + "\n" + text).encode("utf-8"))


def _git(cwd: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def default_frozen_dir() -> Path | None:
    """eval/frozen in the main checkout (the repository's shared .git's parent), where eval commits manifests."""
    rc, common = _git(Path(__file__).parent, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if rc != 0 or not common:
        return None
    return Path(common).parent / "eval" / "frozen"


def freeze_status(run: Path, shown: list[dict], frozen_dir: Path | None, lang: str = "en") -> tuple[bool, str]:
    """(ok, message). ok only when eval/frozen/<run>.json exists, is tracked and unchanged in git, its index sha256
    matches index.jsonl, and every shown sample's hash matches the manifest. The message is shown on the pools page
    under each seed (in lang)."""
    if frozen_dir is None:
        return False, t("page.pools.freeze.no_dir", lang)
    man = frozen_dir / f"{run.name}.json"
    if not man.exists():
        return False, t("page.pools.freeze.no_manifest", lang, file=man.name)
    rc, _ = _git(frozen_dir, "ls-files", "--error-unmatch", man.name)
    if rc != 0:
        return False, t("page.pools.freeze.not_committed", lang, file=man.name)
    rc, _ = _git(frozen_dir, "diff", "--quiet", "HEAD", "--", man.name)
    if rc != 0:
        return False, t("page.pools.freeze.changed", lang, file=man.name)
    want = json.loads(man.read_text(encoding="utf-8"))
    idx = samples_dir(run) / "index.jsonl"
    if want.get("index_sha256") != _sha(idx.read_bytes()):
        return False, t("page.pools.freeze.index_changed", lang, file=man.name)
    for r in shown:
        if want.get("samples", {}).get(str(r["sample_id"])) != sample_hash(r, run):
            return False, t("page.pools.freeze.sample_changed", lang, sample=r["sample_id"])
    _, log = _git(frozen_dir, "log", "--diff-filter=A", "--format=%h %cs", "--", man.name)
    added = log.splitlines()[-1] if log else "?"
    return True, t("page.pools.freeze.ok", lang, file=man.name, commit=added)


def check_prompt(row: dict, run: Path, prompts: dict[str, dict], lang: str = "en") -> str | None:
    """For a prompted sample: None when its text starts with its prompt's text and that prompt has prompt_bars
    bar lines; otherwise why not, in lang (the page shows it and does not claim which bars are the prompt)."""
    pid = row.get("prompt_id")
    if not pid or not row.get("prompt_bars"):
        return None
    p = prompts.get(pid)
    if p is None:
        return t("page.pools.prompt_check.not_given", lang, prompt=pid)
    f = samples_dir(run) / f"{row['sample_id']}.abc"
    text = f.read_text(encoding="utf-8", errors="replace")
    refuse_marked(text, f)
    ptext = p.get("abc") or p.get("text") or ""
    if not text.startswith(ptext):
        return t("page.pools.prompt_check.not_prefix", lang, prompt=pid)
    body = [ln for ln in ptext.splitlines() if ln.startswith("[V:")]
    if len(body) != int(row["prompt_bars"]):
        return t("page.pools.prompt_check.bar_count", lang, prompt=pid, n=len(body), bars=row["prompt_bars"])
    return None


def read_prompts(paths: list[Path]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in paths:
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["prompt_id"]] = r
    return out
