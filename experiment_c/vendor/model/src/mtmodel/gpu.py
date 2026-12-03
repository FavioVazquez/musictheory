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


# expc vendor patch (2026-11-26, director): Experiment C never runs next to a v2 job. Its launchers wait before every
# (re)start while any v2 GPU process is on the card, and the trainer (each eval) and sampler (each batch) checkpoint and
# exit 76 when one appears; the launcher then waits and resumes. A "v2 process" is any GPU process of the project
# (command line names mtmodel or mteval) that is not C's own: C's processes run the vendored tree (its path is in the
# command line) or carry EXPC_GPU_JOB=1 (exported by experiment_c/scripts/v2_yield.sh). Other processes are not v2; the
# budget rule above covers them.
EXPC_JOB_ENV = "EXPC_GPU_JOB"
YIELD_EXIT = 76
_VENDOR_ROOT = str(Path(__file__).resolve().parents[2])  # experiment_c/vendor/model
_PROJECT_TOKENS = (b"mtmodel", b"mteval")


_PROC_ROOT = "/proc"  # tests point this at a fake tree
_JOB_MARKER = f"{EXPC_JOB_ENV}=1".encode()

# Hygiene (director, 2026-11-26): other processes' command lines and environments (which on this box hold proxy
# credentials) are read only inside the two functions below, which return booleans. No cmdline or environ content is
# ever returned, printed, logged or written: callers see only pids and a label (tests/test_v2_yield.py checks this).


def _cmdline_facts(pid: int) -> tuple[bool, bool] | None:
    """(runs the vendored tree, names a project module) for /proc/<pid>/cmdline; None when not readable."""
    try:
        raw = Path(f"{_PROC_ROOT}/{pid}/cmdline").read_bytes()
    except OSError:
        return None
    try:
        return _VENDOR_ROOT.encode() in raw, any(t in raw for t in _PROJECT_TOKENS)
    finally:
        del raw


def _has_job_marker(pid: int) -> bool:
    """True when /proc/<pid>/environ holds exactly the entry EXPC_GPU_JOB=1. The environment is scanned in-process for
    that one entry and discarded; nothing else from it leaves this function."""
    try:
        raw = Path(f"{_PROC_ROOT}/{pid}/environ").read_bytes()
    except OSError:
        return False
    try:
        return (b"\0" + raw + b"\0").find(b"\0" + _JOB_MARKER + b"\0") >= 0
    finally:
        del raw


def classify(facts: tuple[bool, bool] | None, has_marker: bool) -> str:
    """Returns expc (C's own), v2 (another project GPU job) or other (another process, or not readable)."""
    if facts is None:
        return "other"
    vendored, project = facts
    if vendored or (project and has_marker):
        return "expc"
    return "v2" if project else "other"


def classify_pid(pid: int) -> str:
    """The label for one pid; the environment is read only for project processes not running the vendored tree."""
    facts = _cmdline_facts(pid)
    marker = facts is not None and facts[1] and not facts[0] and _has_job_marker(pid)
    return classify(facts, marker)


def v2_pids(snap: dict | None = None) -> list[int] | None:
    """PIDs of v2 GPU processes on the card now (never this process); None when the GPU cannot be read."""
    snap = snap or nvidia_smi_snapshot()
    if "error" in snap:
        return None
    me = os.getpid()
    return [int(p["pid"]) for p in snap.get("processes", []) if p["pid"] != me and classify_pid(p["pid"]) == "v2"]


# expc vendor patch (2026-11-29, director): v2 GPU work runs as chains of jobs (e.g. tmux v2-gen) with seconds between
# them, so a clear card in a gap does not mean v2 is done. C also waits (launchers) and yields (trainer, sampler) while
# the chain is alive: a marker file the model lane keeps while a chain runs (first line: the chain's pid; removed on
# exit) exists, or a v2 chain tmux session exists. A marker whose pid is dead still counts (C never deletes it; the
# reason says "stale pid"). Same defaults as experiment_c/scripts/v2_yield.sh (tests check they agree). Overrides:
# EXPC_V2_CHAIN_MARKERS (colon-separated paths), EXPC_V2_CHAIN_TMUX (space-separated session names; empty: none),
# EXPC_TMUX (the tmux binary). Only fixed labels leave this code, never a marker file's content.
V2_CHAIN_MARKERS_DEFAULT = "<repo>/runs/V2_GPU_CHAIN"
V2_CHAIN_TMUX_DEFAULT = "v2-gen"


def _marker_state(path: str) -> str | None:
    """None (no file), "live", "stale" (pid not running) or "nopid" (first line is not a pid)."""
    try:
        with open(path, "rb") as fh:
            first = fh.readline(64).strip()
    except FileNotFoundError:
        return None
    except OSError:
        return "nopid"
    if not first.isdigit():
        return "nopid"
    return "live" if os.path.exists(f"/proc/{int(first)}") else "stale"


def _tmux_session_alive(tmux: str, name: str) -> bool:
    import subprocess
    try:
        return subprocess.run([tmux, "has-session", "-t", f"={name}"], stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def v2_chain_alive() -> str | None:
    """A fixed label while a v2 GPU chain is alive (marker file or tmux session), else None."""
    for path in filter(None, os.environ.get("EXPC_V2_CHAIN_MARKERS", V2_CHAIN_MARKERS_DEFAULT).split(":")):
        state = _marker_state(path)
        if state is not None:
            return {"live": "v2 chain marker", "stale": "v2 chain marker (stale pid)",
                    "nopid": "v2 chain marker (no pid)"}[state]
    tmux = os.environ.get("EXPC_TMUX", "tmux")
    for name in os.environ.get("EXPC_V2_CHAIN_TMUX", V2_CHAIN_TMUX_DEFAULT).split():
        if _tmux_session_alive(tmux, name):
            return f"tmux {name}"
    return None


def v2_on_card() -> str | None:
    """Reason to yield (for the trainer's per-eval and the sampler's per-batch check), else None. An unreadable GPU
    never triggers a yield here: the launcher's pre-launch wait refuses to start on it instead. Also yields while a v2
    chain is alive (2026-11-29), so a gap between v2 jobs never lets C share the card with the next one."""
    pids = v2_pids()
    if pids:
        return f"v2 GPU pids {pids}"
    chain = v2_chain_alive()
    return f"v2 chain alive ({chain})" if chain else None


def main(argv: list[str] | None = None) -> None:
    """`python -m mtmodel.gpu budget` prints the cap (GiB, integer) a new process may use now; `snapshot` prints JSON."""
    import json
    import sys
    args = sys.argv[1:] if argv is None else argv
    snap = nvidia_smi_snapshot()
    if args and args[0] == "v2":  # expc vendor patch: v2 pids on the card, space-separated (empty: clear); exit 2 unreadable
        pids = v2_pids(snap)
        if pids is None:
            print("GPU unreadable", file=sys.stderr)  # a fixed label: never the error text
            sys.exit(2)
        if len(args) > 1 and args[1] == "--labels":  # "pid label" per GPU process (labels: expc, v2, other)
            for p in snap.get("processes", []):
                print(int(p["pid"]), "self" if p["pid"] == os.getpid() else classify_pid(p["pid"]))
            return
        print(" ".join(map(str, pids)))
        return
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
