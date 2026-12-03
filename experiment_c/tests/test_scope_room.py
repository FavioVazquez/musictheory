"""The owner's split of the box (director via the model lane, 2026-12-01 ~00:55 UTC): musictheory's scopes together take
at most 14 cores / 88 GB, the whole box at most 30 cores / 200 GB. Before every scoped launch C waits until its own
scope fits under both sums (scripts/scope_room.sh). The sums come from systemd user scopes; these tests stand in a
fake systemctl, cgroup tree and /proc so they never read the real box."""
import os
import re
import stat
import subprocess
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
G = 1 << 30
FAKE_PART = "fake" + uuid.uuid4().hex  # in unit descriptions and paths: must never reach the output


@pytest.fixture
def xdir():
    """An exec-able scratch directory ($TMPDIR is noexec here), under the git-ignored runs/, removed afterwards."""
    import shutil
    d = ROOT / "runs" / ".test-exec" / uuid.uuid4().hex[:12]
    d.mkdir(parents=True)
    yield d
    shutil.rmtree(d, ignore_errors=True)


class Box:
    """A fake systemd user manager: units/<unit> hold `show` output, cg/<group>/cgroup.procs the pids, proc/<pid>/cwd
    a symlink. Knobs (files): fail (list-units fails, as in the sandbox), pause-at k (touch PAUSE at the k-th list),
    drop-at k (from the k-th list on, no units)."""

    def __init__(self, d: Path):
        self.d, self.proj = d, d / "musictheory"
        for sub in ("units", "cg", "proc", "elsewhere"):
            (d / sub).mkdir()
        (self.proj / "wt").mkdir(parents=True)
        self.sc = d / "systemctl"
        self.sc.write_text(f"""#!/usr/bin/env bash
D={d}
if [[ " $* " == *" list-units "* ]]; then
  n=$(( $(cat $D/sc-n 2>/dev/null || echo 0) + 1 )); echo $n > $D/sc-n
  [[ -e $D/pause-at ]] && (( n >= $(cat $D/pause-at) )) && touch $D/PAUSE
  [[ -e $D/fail ]] && {{ echo "Failed to connect to bus" >&2; exit 1; }}
  [[ -e $D/drop-at ]] && (( n >= $(cat $D/drop-at) )) && exit 0
  for f in $D/units/*; do [[ -e "$f" ]] && echo "$(basename "$f") loaded active running {FAKE_PART} desc"; done
  echo "session-3.scope loaded active running not a run- scope"
  exit 0
fi
if [[ " $* " == *" show "* ]]; then u="${{@: -1}}"; [[ -f $D/units/$u ]] && cat $D/units/$u; exit 0; fi
exit 1
""")
        self.sc.chmod(self.sc.stat().st_mode | stat.S_IEXEC)
        self.next_pid = 100

    def scope(self, name, quota, mem, cwds=()):
        """quota: CPUQuotaPerSecUSec text ("2s", "500ms", "infinity"); mem: bytes or "infinity"; cwds: one process
        per entry, a Path for its working directory or None for an unreadable process."""
        cg = f"/user.slice/{name}"
        (self.d / "cg" / cg.lstrip("/")).mkdir(parents=True)
        pids = []
        for c in cwds:
            pid = self.next_pid
            self.next_pid += 1
            pids.append(pid)
            if c is not None:
                (self.d / "proc" / str(pid)).mkdir()
                os.symlink(c, self.d / "proc" / str(pid) / "cwd")
        (self.d / "cg" / cg.lstrip("/") / "cgroup.procs").write_text("".join(f"{p}\n" for p in pids))
        (self.d / "units" / name).write_text(f"ControlGroup={cg}\nCPUQuotaPerSecUSec={quota}\nMemoryMax={mem}\n")

    def env(self, **kw):
        e = {"PATH": os.environ["PATH"], "HOME": str(self.d), "EXPC_SYSTEMCTL": str(self.sc),
             "EXPC_CGROUP_ROOT": str(self.d / "cg"), "EXPC_PROC_ROOT": str(self.d / "proc"),
             "EXPC_PROJECT_ROOT": str(self.proj), "ROOM_POLL_S": "0",
             "EXPC_LOAN_UNTIL": "2020-01-01T00:00:00Z"}  # base caps 14 / 88 unless a test sets the loan
        e.update(kw)
        return e

    def bash(self, body, timeout=60, **kw):
        return subprocess.run(["bash", "-c", f'PAUSE={self.d}/PAUSE; source {SCRIPTS}/scope_room.sh; {body}'],
                              capture_output=True, text=True, env=self.env(**kw), timeout=timeout)


def sums(r):
    assert r.returncode == 0, r.stdout + r.stderr
    return [float(x) for x in r.stdout.split()]


def test_sums_split_project_and_box(xdir):
    b = Box(xdir)
    b.scope("run-r1.scope", "2s", 32 * G, [b.proj / "wt"])                          # ours: project
    b.scope("run-r2.scope", "16s", 112 * G, [xdir / "elsewhere"])                    # another project
    b.scope("run-r3.scope", "500ms", 4 * G, [None])                                  # unreadable: counts to both
    b.scope("run-r4.scope", "infinity", "infinity", [xdir / "elsewhere", b.proj])    # one project process is enough
    assert sums(b.bash("scope_sums")) == [2 + 16 + 0.5 + 32, 32 + 112 + 4 + 250, 2 + 0.5 + 32, 32 + 4 + 250]


def test_sums_skip_gone_units_and_other_scopes(xdir):
    b = Box(xdir)
    b.scope("run-r1.scope", "2s", 16 * G, [b.proj])
    (xdir / "units" / "run-r9.scope").write_text("ControlGroup=\nCPUQuotaPerSecUSec=infinity\nMemoryMax=infinity\n")
    assert sums(b.bash("scope_sums")) == [2, 16, 2, 16]  # an exited unit and session-3.scope add nothing


def test_unreadable_user_bus_is_never_room(xdir):
    """In the sandbox systemctl --user cannot reach the bus: that must hold C, never read as "total 0"."""
    b = Box(xdir)
    (xdir / "fail").touch()
    (xdir / "pause-at").write_text("3")
    assert b.bash("scope_sums").returncode == 1
    r = b.bash("expc_room_wait")
    assert r.returncode == 4, r.stdout + r.stderr
    assert "cannot read the user scopes" in r.stdout + r.stderr and "going on" not in r.stdout


@pytest.mark.parametrize("case", ["project", "box"])
def test_room_wait_holds_until_both_sums_fit(xdir, case):
    b = Box(xdir)
    if case == "project":  # 2 + 70 + ours 16 = 88 fits; 76 + 16 = 92 > 88 does not
        b.scope("run-r1.scope", "8s", 76 * G, [b.proj])
    else:  # project empty, but the box: 190 + ours 16 > 200
        b.scope("run-r1.scope", "20s", 190 * G, [xdir / "elsewhere"])
    (xdir / "drop-at").write_text("4")
    r = b.bash("expc_room_wait")
    assert r.returncode == 0, r.stdout + r.stderr
    assert (xdir / "sc-n").read_text().strip() == "4"  # held for 3 checks, went on at the 4th
    assert "no scope room" in r.stdout and "C waits" in r.stdout and "going on" in r.stdout


def test_room_wait_cpu_caps(xdir):
    b = Box(xdir)
    b.scope("run-r1.scope", "13s", 8 * G, [b.proj])  # 13 + ours 2 = 15 > 14 project cores
    (xdir / "pause-at").write_text("3")
    r = b.bash("expc_room_wait")
    assert r.returncode == 4 and "no scope room" in r.stdout


def test_room_wait_fits_exactly(xdir):
    b = Box(xdir)
    b.scope("run-r1.scope", "12s", 72 * G, [b.proj])          # 12 + 2 = 14, 72 + 16 = 88: fits
    b.scope("run-r2.scope", "16s", 112 * G, [xdir / "elsewhere"])  # box 30 / 200: fits
    r = b.bash("expc_room_wait")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "scope room: project 12" in r.stdout and "box 28" in r.stdout


def test_output_holds_only_numbers(xdir):
    """Never a unit's description or a process's path (they can name other users' work)."""
    b = Box(xdir)
    d = xdir / "elsewhere" / FAKE_PART
    d.mkdir()
    b.scope("run-r1.scope", "20s", 190 * G, [d])
    (xdir / "pause-at").write_text("3")
    r = b.bash("scope_sums; expc_room_wait")
    assert FAKE_PART not in r.stdout + r.stderr and "elsewhere" not in r.stdout + r.stderr
    assert r.returncode == 4 and "no scope room" in r.stdout


def test_our_scope_comes_from_mem_max_and_cpu_quota(xdir):
    b = Box(xdir)
    r = b.bash('echo "$OUR_CPU $OUR_MEM_G $EXPC_CPU_QUOTA $EXPC_MEM_MAX"')
    assert r.stdout.split() == ["2", "16", "200%", "16G"]
    r = b.bash('echo "$OUR_CPU $OUR_MEM_G"', CPU_QUOTA="150%", MEM_MAX="24G")
    assert r.stdout.split() == ["1.5", "24"]
    assert b.bash("true", MEM_MAX="16000M").returncode == 1  # only whole <n>G, so the sum is exact


def test_caps_and_launcher_scopes():
    sh = (SCRIPTS / "scope_room.sh").read_text()
    caps = dict(re.findall(r'^(PROJ_CPU_BASE|PROJ_MEM_BASE_G|PROJ_CPU_LOAN|PROJ_MEM_LOAN_G|BOX_CPU_MAX|BOX_MEM_MAX_G)'
                           r'="\$\{\1:-(\d+)\}"', sh, re.M))
    assert caps == {"PROJ_CPU_BASE": "14", "PROJ_MEM_BASE_G": "88", "PROJ_CPU_LOAN": "22", "PROJ_MEM_LOAN_G": "150",
                    "BOX_CPU_MAX": "30", "BOX_MEM_MAX_G": "200"}
    assert 'EXPC_LOAN_UNTIL="${EXPC_LOAN_UNTIL:-2026-12-03T06:00:00Z}"' in sh
    for f in ("c1750_ladder.sh", "expc_gpu.sh"):
        t = (SCRIPTS / f).read_text()
        assert 'MemoryMax="$EXPC_MEM_MAX" -p CPUQuota="$EXPC_CPU_QUOTA"' in t, f
        assert "scope_room.sh" in t, f
    for f in ("c1750_ladder.sh", "c1750_main.sh", "c1750_gen.sh"):  # every scoped launch checks room first
        t = (SCRIPTS / f).read_text()
        assert t.count('"${SCOPE[@]}"') == t.count("expc_room_wait") >= 1, f


@pytest.mark.parametrize("until,cap", [("2099-01-01T00:00:00Z", "22 150"), ("2020-01-01T00:00:00Z", "14 88")])
def test_project_caps_follow_the_loan_window(xdir, until, cap):
    """Signpost lends musictheory 22 cores / 150 GB until Thu 2026-12-03 06:00 UTC (director 2026-12-01); then 14 / 88.
    Read at every check, so a launcher started inside the window falls back by itself."""
    b = Box(xdir)
    assert b.bash("project_caps", EXPC_LOAN_UNTIL=until).stdout.split() == cap.split()
    assert b.bash("project_caps", EXPC_LOAN_UNTIL=until, PROJ_CPU_MAX="9", PROJ_MEM_MAX_G="9").stdout.split() == ["9", "9"]


def test_room_wait_uses_the_loan_caps(xdir):
    b = Box(xdir)
    b.scope("run-r1.scope", "18s", 120 * G, [b.proj])  # 18 + 2 = 20 <= 22, 120 + 16 = 136 <= 150; over 14 / 88
    r = b.bash("expc_room_wait", EXPC_LOAN_UNTIL="2099-01-01T00:00:00Z")
    assert r.returncode == 0 and "(cap 22 / 150G)" in r.stdout, r.stdout + r.stderr
    (xdir / "pause-at").write_text("3")
    r = b.bash("expc_room_wait", EXPC_LOAN_UNTIL="2020-01-01T00:00:00Z")
    assert r.returncode == 4 and "(cap 14 / 88G)" in r.stdout, r.stdout + r.stderr
