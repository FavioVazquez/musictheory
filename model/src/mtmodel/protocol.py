"""The effective v3 protocol on main (docs/v3/prereg.json overlaid with docs/v3/amendments.json): the data builds it
pins and the stage 1 tokenizer amendment A1 pins (tokenizer.stage1_sha256). Read with git from the repository that
holds a data build, so a worktree's own copy can never stand in for main."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

V3_DIR = "docs/v3"


def effective(repo: str | Path, prereg_dir: str = V3_DIR) -> dict | None:
    """main's prereg.json + amendments.json under prereg_dir, or None if main has no prereg.json there."""
    from .arme import protocol_overlay

    def show(f: str) -> str | None:
        # refs/heads/main, never a tag or other ref that happens to be called main (audit of claude/model-grid, L2)
        r = subprocess.run(["git", "-C", str(repo), "show", f"refs/heads/main:{prereg_dir}/{f}"], capture_output=True,
                           text=True)
        return r.stdout if r.returncode == 0 else None
    pre = show("prereg.json")
    if pre is None:
        return None
    eff = json.loads(pre)
    if (am := show("amendments.json")) is not None:
        eff = protocol_overlay(eff, json.loads(am))
    return eff


def build_pins(eff: dict | None) -> list[str]:
    eff = eff or {}
    pins = [((eff.get("data_build") or {}).get("manifest_sha256"))] + [
        (d or {}).get("manifest_sha256") for d in (eff.get("data_builds") or [])]
    return list(dict.fromkeys(p for p in pins if p))


def stage1_tokenizer(eff: dict | None) -> str | None:
    return ((eff or {}).get("tokenizer") or {}).get("stage1_sha256")


def tokenizer_for(eff: dict | None, manifest_sha256: str) -> tuple[bool, str | None]:
    """(is this a build the protocol pins, the tokenizer sha256 it requires). A data_builds entry's own
    tokenizer_sha256 wins (a later amendment may pin stages 2-3's tokenizers per build); else the stage 1 tokenizer
    (tokenizer.stage1_sha256) for the stage 1 build (an entry named c1750*); else no tokenizer requirement."""
    for d in (eff or {}).get("data_builds") or []:
        if (d or {}).get("manifest_sha256") == manifest_sha256:
            if d.get("tokenizer_sha256"):
                return True, d["tokenizer_sha256"]
            return True, stage1_tokenizer(eff) if str(d.get("name", "")).startswith("c1750") else None
    return False, None


def repo_of(path: str | Path) -> Path | None:
    s = str(Path(path).resolve())
    return Path(s.split("/data/build/")[0]) if "/data/build/" in s else None


def check_v3_tokenizer(inputs: list[dict], tokenizer_sha256: str, eff_of=None) -> str | None:
    """Under docs/v3 (an input from a build the effective v3 protocol pins with a tokenizer, tokenizer_for), the
    tokenizer must be that one: A1's stage 1 tokenizer for c1750v3. One fitted on train + val, or any other, never
    trains or prepares v3 data (A1 review, 2026-12-03). Returns the pinned sha256 checked, or None.
    eff_of(repo) -> effective protocol (tests inject it)."""
    eff_of = eff_of or effective
    seen: dict[Path, dict | None] = {}
    for inp in inputs:
        repo = repo_of(inp.get("path", ""))
        man = inp.get("manifest_sha256")
        if repo is None or not man:
            continue
        if repo not in seen:
            seen[repo] = eff_of(repo)
        eff = seen[repo]
        pinned, want = tokenizer_for(eff, man)
        if pinned and want:
            if tokenizer_sha256 != want:
                raise SystemExit(f"tokenizer sha256 {tokenizer_sha256[:12]} is not the stage 1 tokenizer docs/v3 pins "
                                 f"({want[:12]}) for {inp['path']}; refusing")
            return want
    return None
