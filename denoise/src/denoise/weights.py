"""The pretrained weights: Moliner and Valimaki's v0.0 checkpoint, downloaded once from the GitHub release and checked
by sha256. They are not bundled with this package (see README, "Licences").

Where they go: $DENOISE_CACHE, else $XDG_CACHE_HOME/denoise, else ~/.cache/denoise.
Where they come from: the public release URL below, or $DENOISE_WEIGHTS_URL (a mirror of the same file; the sha256 is
checked either way, so a mirror cannot change what runs).
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

RELEASES = {
    "v0.0": {
        "url": "https://github.com/eloimoliner/denoising-historical-recordings/releases/download/v0.0/checkpoint.zip",
        "sha256": "964cda73631a60ca09def2640f71b48e97f3e3fee9a6bcaf4827dc1f91030ac9",
        "size": 264031940,
        "files": {
            "checkpoint": "02988027faf3f16b4088ee83c2ade14098e8ffb325c23a576cc639dae48aa936",
            "checkpoint.data-00000-of-00001": "40385267bb050426ed8a1384f983f19b1de18333fb6143689dd6f3bc5420aeaa",
            "checkpoint.index": "d582e6b5724cd7faa646b54bf3befe9e759241261118e2ddc22f1704deffc540",
        },
    }
}
DEFAULT = "v0.0"


class WeightsError(RuntimeError):
    pass


def cache_dir() -> Path:
    if os.environ.get("DENOISE_CACHE"):
        return Path(os.environ["DENOISE_CACHE"])
    base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return Path(base) / "denoise"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify_dir(d: Path, release: str = DEFAULT) -> None:
    """Raise WeightsError unless d holds every checkpoint file of the release with its sha256."""
    for name, want in RELEASES[release]["files"].items():
        p = d / name
        if not p.is_file():
            raise WeightsError(f"{p} is missing")
        got = sha256(p)
        if got != want:
            raise WeightsError(f"{p}: sha256 {got}, expected {want}")


def _stamp(d: Path) -> Path:
    return d / ".verified"


def _stamp_text(d: Path, release: str) -> str:
    return "\n".join(f"{n} {(d / n).stat().st_size} {(d / n).stat().st_mtime_ns}" for n in RELEASES[release]["files"])


def _is_verified(d: Path, release: str) -> bool:
    try:
        return _stamp(d).read_text() == _stamp_text(d, release)
    except OSError:
        return False


def _download(url: str, dst: Path, size: int) -> None:
    """Resumable download to dst (a .part file that is extended with an HTTP Range request)."""
    have = dst.stat().st_size if dst.exists() else 0
    if have >= size:
        return
    req = urllib.request.Request(url, headers={"User-Agent": "denoise-weights-fetch"})
    if have:
        req.add_header("Range", f"bytes={have}-")
    with urllib.request.urlopen(req, timeout=60) as r:
        mode = "ab" if have and r.status == 206 else "wb"
        with open(dst, mode) as f:
            done = have if mode == "ab" else 0
            last = -1
            for chunk in iter(lambda: r.read(1 << 20), b""):
                f.write(chunk)
                done += len(chunk)
                pct = int(100 * done / size)
                if pct // 10 != last and sys.stderr.isatty():
                    last = pct // 10
                    print(f"  weights: {pct} %", file=sys.stderr)


def fetch(release: str = DEFAULT, url: str | None = None, dest: Path | None = None) -> Path:
    """Return the directory holding the verified checkpoint, downloading and unpacking it first if needed."""
    rel = RELEASES[release]
    d = (dest or cache_dir()) / f"moliner-{release}"
    if _is_verified(d, release):
        return d
    if all((d / n).is_file() for n in rel["files"]):
        verify_dir(d, release)
        _stamp(d).write_text(_stamp_text(d, release))
        return d
    d.mkdir(parents=True, exist_ok=True)
    url = url or os.environ.get("DENOISE_WEIGHTS_URL") or rel["url"]
    part = d / "checkpoint.zip.part"
    print(f"denoise: fetching the {release} weights ({rel['size'] / 1e6:.0f} MB) from {url.split('?')[0]}", file=sys.stderr)
    _download(url, part, rel["size"])
    got = sha256(part)
    if got != rel["sha256"]:
        part.unlink()
        raise WeightsError(f"downloaded checkpoint.zip has sha256 {got}, expected {rel['sha256']}; deleted it")
    with zipfile.ZipFile(part) as z:
        for name in rel["files"]:   # only the expected members, by exact name: no path in the archive is trusted
            with z.open(name) as src, open(d / name, "wb") as out:
                shutil.copyfileobj(src, out, 1 << 20)
    part.unlink()
    verify_dir(d, release)
    _stamp(d).write_text(_stamp_text(d, release))
    return d


def resolve(weights_dir: str | os.PathLike | None = None, release: str = DEFAULT) -> Path:
    """An explicit directory (checked by sha256, never downloaded into) or the cache (downloaded if needed)."""
    if weights_dir:
        d = Path(weights_dir)
        if not _is_verified(d, release):
            verify_dir(d, release)
        return d
    return fetch(release)
