"""Pinned files keep their pinned bytes (director 2026-11-26).

Every file the v2 pre-registration pins by SHA-256 must still hash to that value. The pins come from two places:
  * eval/v2/amendments.json and docs/v2/amendments.json: every {"path", "sha256"} object; data_builds entries
    ({"name", "manifest_sha256"} -> data/build/<name>/manifest.json); keys named in KEY_PATHS. Any other 64-hex value
    there must be listed in NOT_REPO_FILES, so a new pin can never go unchecked by accident.
  * eval/v2/PREREGISTRATION.md and docs/v2/PREREGISTRATION.md: a backticked repo path (one containing "/") followed
    within the same line by a backticked SHA-256 (the "`path` (SHA-256 `hex`)" and table forms). Amendment 6 pins
    data/reports/v2/BUILD_REPORT.md this way, not in amendments.json.
The repo root is the parent of data/, or $MT_PIN_ROOT. A checkout without eval/v2/amendments.json (a lane worktree)
skips. A pinned file that is missing, or two pins of one path that disagree, fail like a drifted hash.
"""
from __future__ import annotations

import hashlib
import json
import os
import re

import pytest

ROOT = os.environ.get("MT_PIN_ROOT") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AMENDMENTS = ("eval/v2/amendments.json", "docs/v2/amendments.json")
PREREGS = ("eval/v2/PREREGISTRATION.md", "docs/v2/PREREGISTRATION.md")
HEX = re.compile(r"^[0-9a-f]{64}$")
KEY_PATHS = {"frozen_numbers_sha256": "eval/v2/frozen_numbers.json"}   # amendments.json "path" key -> file
NOT_REPO_FILES = {"soundfont_sha256": "A3: MuseScore_General.sf2, a system soundfont outside the repo"}
TEXT_PIN = re.compile(r"`([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+)`[^`\n]{0,60}?`([0-9a-f]{64})`")


def _amendment_pins(doc, src):
    pins, unresolved = [], []

    def walk(o, key, entry_path):
        if isinstance(o, dict):
            if isinstance(o.get("path"), str) and "/" in o["path"] and isinstance(o.get("sha256"), str):
                pins.append((o["path"], o["sha256"], f"{src} {o['path']}"))
            if isinstance(o.get("name"), str) and isinstance(o.get("manifest_sha256"), str):
                p = f"data/build/{o['name']}/manifest.json"
                pins.append((p, o["manifest_sha256"], f"{src} data_builds {o['name']}"))
            for k, v in o.items():
                if k in ("sha256", "manifest_sha256") and ("path" in o or "name" in o):
                    continue
                walk(v, k, entry_path)
        elif isinstance(o, list):
            for v in o:
                walk(v, key, entry_path)
        elif isinstance(o, str) and HEX.match(o):
            k = entry_path if key == "value" else key
            if k in KEY_PATHS:
                pins.append((KEY_PATHS[k], o, f"{src} {k}"))
            elif k not in NOT_REPO_FILES:
                unresolved.append(f"{src}: {k} = {o[:12]}...")

    for e in doc:
        walk(e.get("value"), "value", e.get("path", ""))
    return pins, unresolved


def collect():
    if not os.path.exists(os.path.join(ROOT, AMENDMENTS[0])):
        return None
    pins, unresolved = [], []
    for a in AMENDMENTS:
        f = os.path.join(ROOT, a)
        if os.path.exists(f):
            p, u = _amendment_pins(json.load(open(f, encoding="utf-8")), a)
            pins += p
            unresolved += u
    for pr in PREREGS:
        f = os.path.join(ROOT, pr)
        if os.path.exists(f):
            for n, ln in enumerate(open(f, encoding="utf-8"), 1):
                for m in TEXT_PIN.finditer(ln):
                    pins.append((m.group(1), m.group(2), f"{pr}:{n}"))
    return pins, unresolved


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def test_every_pin_resolves_to_a_file():
    got = collect()
    if got is None:
        pytest.skip(f"{AMENDMENTS[0]} not in this checkout (lane worktree)")
    pins, unresolved = got
    assert not unresolved, "amendments.json pins with no known file (add to KEY_PATHS or NOT_REPO_FILES):\n" + \
        "\n".join(unresolved)
    assert any(p == "data/reports/v2/BUILD_REPORT.md" for p, _, _ in pins), "the BUILD_REPORT pin was not found"


def test_pinned_files_keep_their_bytes():
    got = collect()
    if got is None:
        pytest.skip(f"{AMENDMENTS[0]} not in this checkout (lane worktree)")
    pins, _ = got
    want, bad = {}, []
    for p, h, where in pins:
        if p in want and want[p][0] != h:
            bad.append(f"{p}: pinned twice with different values ({want[p][1]} {want[p][0][:12]}, {where} {h[:12]})")
        want.setdefault(p, (h, where))
    for p, (h, where) in sorted(want.items()):
        f = os.path.join(ROOT, p)
        if not os.path.exists(f):
            bad.append(f"{p}: missing (pinned at {where})")
        elif (s := _sha(f)) != h:
            bad.append(f"{p}: sha256 {s[:12]}... != pinned {h[:12]}... ({where})")
    assert not bad, "pinned files drifted:\n" + "\n".join(bad)
