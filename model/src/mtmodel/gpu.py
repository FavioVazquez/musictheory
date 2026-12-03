"""GPU helpers: hard memory cap, GPU process snapshot, git provenance.

Import this module before any CUDA work. It sets PYTORCH_ALLOC_CONF (expandable segments) before torch initializes the
allocator, and points the torch.compile/Triton caches at an exec-able directory.
"""

from __future__ import annotations

import os

os.environ.setdefault("PYTORCH_ALLOC_CONF", "expandable_segments:True")
# /tmp is mounted noexec on this box (2026-11-21): Triton cannot load the .so files torch.compile builds in the default
# /tmp/torchinductor_<user>. Keep compile caches in the git-ignored runs/.torch-cache (override: MTMODEL_CACHE).
_CACHE = os.environ.get("MTMODEL_CACHE") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "runs", ".torch-cache")
os.environ.setdefault("TORCHINDUCTOR_CACHE_DIR", os.path.normpath(os.path.join(_CACHE, "inductor")))
os.environ.setdefault("TRITON_CACHE_DIR", os.path.normpath(os.path.join(_CACHE, "triton")))

import subprocess  # noqa: E402
from pathlib import Path  # noqa: E402

import torch  # noqa: E402

GIB = 2**30


def setup_cuda(budget_gib: float, device: int = 0) -> float:
    """Cap this process's caching allocator at `budget_gib` and enable TF32. Returns the fraction set.

    Over the cap our own process raises OOM; other processes are never starved by us.
    """
    total = torch.cuda.get_device_properties(device).total_memory
    frac = min(1.0, budget_gib * GIB / total)
    torch.cuda.set_per_process_memory_fraction(frac, device)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    return frac


def nvidia_smi_snapshot() -> dict:
    """What the GPU and every process use right now (never touches other processes)."""
    out: dict = {}
    try:
        g = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=20, check=True,
        ).stdout.strip().split(",")
        out["gpu_mem_used_mib"], out["gpu_mem_total_mib"], out["gpu_util_pct"] = (int(x) for x in g)
        apps = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid,used_memory", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=20, check=True,
        ).stdout.strip().splitlines()
        me = os.getpid()
        procs = []
        for line in apps:
            if not line.strip():
                continue
            pid, mem = (x.strip() for x in line.split(","))
            procs.append({"pid": int(pid), "used_mib": int(mem), "ours": int(pid) == me, "lane": is_ours(int(pid))})
        out["processes"] = procs
        out["others_used_mib"] = sum(p["used_mib"] for p in procs if not p["ours"])
        out["ours_used_mib"] = sum(p["used_mib"] for p in procs if p["ours"])
        out["lane_used_mib"] = sum(p["used_mib"] for p in procs if p["lane"])
        out["foreign_used_mib"] = sum(p["used_mib"] for p in procs if not p["lane"])
        out["foreign_pids"] = [p["pid"] for p in procs if not p["lane"]]
    except (OSError, subprocess.SubprocessError, ValueError) as e:  # no GPU visible (sandbox) or parse issue
        out["error"] = f"{type(e).__name__}: {e}"
    return out


# GPU budget for all of our processes together (gpu-job skill; owner 2026-11-23 for v2, "Approved, use the whole card up
# to 42 GiB", no expiry): up to 42 GiB while no process we did not start is on the card; otherwise min(20, free - 4) GiB.
# The card reports 44.99 GiB, so 42 GiB of ours leaves 3 GiB free; that is the headroom while the card is ours alone.
# (Replaces the weekend allowance of 36 GiB, which ended Mon 2026-11-23 06:00 UTC.)
SOLE_TOTAL_GIB, SOLE_HEADROOM_GIB = 42.0, 3.0
STRICT_TOTAL_GIB, HEADROOM_GIB = 20.0, 4.0


def is_ours(pid: int) -> bool:
    """A GPU process of this lane: its command line runs mtmodel (train, sample, score, bench)."""
    try:
        return b"mtmodel" in Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return False  # not visible: treat as foreign (conservative)


def lane_total_gib(snap: dict) -> float:
    """Total our processes may hold right now under the rule."""
    total = snap["gpu_mem_total_mib"] / 1024
    free_without_us = total - snap["foreign_used_mib"] / 1024
    if not snap["foreign_pids"]:
        return min(SOLE_TOTAL_GIB, free_without_us - SOLE_HEADROOM_GIB)
    return min(STRICT_TOTAL_GIB, free_without_us - HEADROOM_GIB)


def launch_budget_gib(snap: dict | None = None) -> float:
    """Cap for a new process: the lane total minus what our running processes already hold, and never more than the
    card's free memory minus the headroom of the rule in force (3 GiB with the card ours alone, else 4)."""
    snap = snap or nvidia_smi_snapshot()
    if "error" in snap:
        return 0.0
    free = (snap["gpu_mem_total_mib"] - snap["gpu_mem_used_mib"]) / 1024
    headroom = HEADROOM_GIB if snap["foreign_pids"] else SOLE_HEADROOM_GIB
    return max(0.0, min(lane_total_gib(snap) - snap["lane_used_mib"] / 1024, free - headroom))


def over_budget(snap: dict | None = None) -> str | None:
    """Reason string when our processes together hold more than the rule now allows (a running job should checkpoint and
    let its launcher resume it under the smaller cap), else None."""
    snap = snap or nvidia_smi_snapshot()
    if "error" in snap:
        return None
    allowed, held = lane_total_gib(snap), snap["lane_used_mib"] / 1024
    if held > allowed + 0.5:
        why = f"foreign GPU pids {snap['foreign_pids']}" if snap["foreign_pids"] else "card ours alone"
        return f"{why}: lane holds {held:.1f} GiB > {allowed:.1f} GiB allowed"
    return None


def main(argv: list[str] | None = None) -> None:
    """`python -m mtmodel.gpu budget` prints the cap (GiB, integer) a new process may use now; `snapshot` prints JSON."""
    import json
    import sys
    args = sys.argv[1:] if argv is None else argv
    snap = nvidia_smi_snapshot()
    if args and args[0] == "snapshot":
        print(json.dumps({**snap, "lane_total_gib": None if "error" in snap else round(lane_total_gib(snap), 1)}, indent=1))
    else:
        print(int(launch_budget_gib(snap)))


def git_info(path: str | Path = ".") -> dict:
    def run(*args: str) -> str:
        return subprocess.run(["git", *args], cwd=path, capture_output=True, text=True, timeout=20).stdout.strip()

    try:
        return {"sha": run("rev-parse", "HEAD"), "dirty": bool(run("status", "--porcelain", "--", "."))}
    except (OSError, subprocess.SubprocessError):
        return {"sha": None, "dirty": None}


if __name__ == "__main__":
    main()
