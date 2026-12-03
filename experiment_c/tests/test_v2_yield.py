"""Experiment C never runs next to a v2 job (director, 2026-11-26): the v2-process check (vendored mtmodel.gpu), the
trainer's per-eval yield, the sampler's per-batch yield, and the launchers' wait-and-resume (scripts/v2_yield.sh)."""
import json
import os
import stat
import subprocess
import uuid
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "model"
sys.path.insert(0, str(VENDOR / "src"))

from mtmodel import gpu  # noqa: E402
from mtmodel.corpus import iter_records  # noqa: E402
from mtmodel.prepare import prepare  # noqa: E402
from mtmodel.sample import YieldToV2, sample  # noqa: E402
from mtmodel.tokenizer import save_tokenizer, train_tokenizer  # noqa: E402
from mtmodel.train import train  # noqa: E402

TOY = VENDOR / "fixtures" / "toy_corpus.jsonl"
SCRIPTS = ROOT / "scripts"


# ---------------------------------------------------------------- which GPU processes count as v2

# Stands in for the proxy credentials in real environments. Built at run time from parts (and a random token) so no
# credential-shaped literal sits in this file for secret scanners to flag (release leak scan, 2026-11-27).
FAKE_PART = "fake" + uuid.uuid4().hex
FAKE_CRED = "".join(("http", "://", "user", ":", FAKE_PART, "@", "proxy.example", ":3128"))


@pytest.fixture
def fake_proc(tmp_path, monkeypatch):
    """A fake /proc: every process's environment and some command lines carry FAKE_CRED."""
    root = tmp_path / "proc"
    vend = str(VENDOR)
    procs = {
        11: (f"{vend}/.venv/bin/python\0-m\0mtmodel.train\0--token\0{FAKE_CRED}\0", f"HTTPS_PROXY={FAKE_CRED}\0"),
        12: (f"python3\0-m\0mtmodel.sample\0{FAKE_CRED}\0", f"HTTPS_PROXY={FAKE_CRED}\0EXPC_GPU_JOB=1\0"),
        13: (f"/x/bold-archimedes-016952/model/.venv/bin/python\0-m\0mtmodel.train\0{FAKE_CRED}\0",
             f"HTTPS_PROXY={FAKE_CRED}\0"),
        14: ("python\0-m\0mteval.cli\0", f"HTTPS_PROXY={FAKE_CRED}\0EXPC_GPU_JOB=10\0"),
        15: (f"python\0tenant.py\0{FAKE_CRED}\0", f"HTTPS_PROXY={FAKE_CRED}\0"),
    }
    for pid, (cmd, env) in procs.items():
        (root / str(pid)).mkdir(parents=True)
        (root / str(pid) / "cmdline").write_bytes(cmd.encode())
        (root / str(pid) / "environ").write_bytes(env.encode())
    (root / "16").mkdir()  # 16: not readable (no files): a tenant
    monkeypatch.setattr(gpu, "_PROC_ROOT", str(root))
    snap = {"processes": [{"pid": p, "used_mib": 100} for p in (*procs, 16)]}
    monkeypatch.setattr(gpu, "nvidia_smi_snapshot", lambda: snap)
    return snap


def test_classify(fake_proc):
    labels = {p["pid"]: gpu.classify_pid(p["pid"]) for p in fake_proc["processes"]}
    assert labels == {11: "expc", 12: "expc", 13: "v2", 14: "v2", 15: "other", 16: "other"}
    assert gpu.v2_pids(fake_proc) == [13, 14]
    assert gpu.v2_pids({"error": "no GPU"}) is None


def test_proc_readers_return_only_booleans(fake_proc):
    for pid in (11, 12, 13, 14, 15):
        facts = gpu._cmdline_facts(pid)
        assert isinstance(facts, tuple) and all(type(x) is bool for x in facts)
        assert type(gpu._has_job_marker(pid)) is bool
    assert gpu._cmdline_facts(16) is None and gpu._has_job_marker(16) is False


@pytest.mark.parametrize("argv", [["v2"], ["v2", "--labels"]])
def test_cli_prints_only_pids_and_labels(fake_proc, capsys, caplog, argv):
    import logging
    import re
    caplog.set_level(logging.DEBUG)
    gpu.main(argv)
    out, err = capsys.readouterr()
    text = out + err + caplog.text
    assert FAKE_CRED not in text and FAKE_PART not in text and "HTTPS_PROXY" not in text and "mtmodel." not in text
    assert err == "" and caplog.text == ""
    if argv == ["v2"]:
        assert out == "13 14\n"
    else:
        lines = out.splitlines()
        assert all(re.fullmatch(r"\d+ (expc|v2|other|self)", l) for l in lines), lines
        assert lines == ["11 expc", "12 expc", "13 v2", "14 v2", "15 other", "16 other"]


def test_v2_on_card_reason_names_only_pids(fake_proc):
    assert gpu.v2_on_card() == "v2 GPU pids [13, 14]"


def test_cli_v2_unreadable_gpu_exits_2(monkeypatch, capsys):
    monkeypatch.setattr(gpu, "nvidia_smi_snapshot", lambda: {"error": f"OSError: {FAKE_CRED}"})
    with pytest.raises(SystemExit) as e:
        gpu.main(["v2"])
    out, err = capsys.readouterr()
    assert e.value.code == 2 and out == "" and err == "GPU unreadable\n"  # a fixed label, never the error text


def test_cli_v2_prints_pids(monkeypatch, capsys):
    monkeypatch.setattr(gpu, "nvidia_smi_snapshot", lambda: {"processes": []})
    monkeypatch.setattr(gpu, "v2_pids", lambda snap=None: [5, 7])
    gpu.main(["v2"])
    assert capsys.readouterr().out.strip() == "5 7"


# ---------------------------------------------------------------- trainer and sampler yield

@pytest.fixture(scope="module")
def data_dir(tmp_path_factory):
    os.environ.setdefault("MTMODEL_CANARY_CACHE", str(tmp_path_factory.mktemp("canary-cache")))
    d = tmp_path_factory.mktemp("data")
    texts = [r.get("abc") or r["text"] for r in iter_records([TOY], "main1909")]
    save_tokenizer(train_tokenizer(texts, 300), d / "tok.json", "main1909")
    prepare([str(TOY)], [], "main1909", str(d / "tok.json"), 32, str(d), val_frac=0.25, augment_epochs=3)
    return d


def cfg(run, data, **kw):
    o = dict(run=str(run), data=str(data), preset="tiny", n_layer=2, n_head=2, n_embd=32, block_size=32,
             micro_batch=4, grad_accum=2, max_steps=8, warmup_steps=2, decay_frac=0.25, eval_interval=4,
             eval_iters=2, log_interval=2, device="cpu", compile=False, dropout=0.0)
    o.update(kw)
    return o


def test_trainer_yields_at_an_eval_and_resumes(tmp_path, data_dir):
    run = tmp_path / "r"
    calls = []
    r = train(cfg(run, data_dir), yield_check=lambda: calls.append(1) or "v2 GPU pids [12]")
    assert r["status"] == "yield_v2" and r["step"] == 4 and calls == [1]  # stopped at the first eval, not before
    assert (run / "ckpt" / "latest.pt").exists()
    assert json.loads((run / "sessions.jsonl").read_text().splitlines()[-1])["status"] == "yield_v2"
    r = train(cfg(run, data_dir), yield_check=lambda: None)
    assert r["status"] == "complete" and r["step"] == 8


def test_trainer_never_yields_at_the_last_step(tmp_path, data_dir):
    seen = []
    r = train(cfg(tmp_path / "r", data_dir, max_steps=4), yield_check=lambda: seen.append(1) or "v2")
    assert r["status"] == "complete" and not seen


def test_trainer_cli_exit_code(monkeypatch, tmp_path):
    import mtmodel.train as t
    monkeypatch.setattr(t, "train", lambda args, fresh=False: {"status": "yield_v2"})
    with pytest.raises(SystemExit) as e:
        t.main(["--run", str(tmp_path / "x"), "--data", str(tmp_path)])
    assert e.value.code == gpu.YIELD_EXIT == 76


def test_sampler_yields_between_batches_and_resumes(tmp_path, data_dir):
    run = tmp_path / "s"
    train(cfg(run, data_dir, max_steps=2, eval_interval=2), yield_check=lambda: None)
    n = iter([None, "v2 GPU pids [12]"])
    with pytest.raises(YieldToV2):
        sample(str(run), "latest", None, n_total=4, max_new_tokens=8, batch=2, device="cpu", unseen=True,
               yield_check=lambda: next(n))
    index = run / "samples" / "index.jsonl"
    assert len(index.read_text().splitlines()) == 2  # the first batch is on disk
    sample(str(run), "latest", None, n_total=4, max_new_tokens=8, batch=2, device="cpu", unseen=True,
           yield_check=lambda: None)
    rows = [json.loads(l) for l in index.read_text().splitlines()]
    assert len(rows) == 4 and len({r["sample_id"] for r in rows}) == 4


def test_sampler_cli_exit_code(monkeypatch, tmp_path):
    import mtmodel.sample as s
    def boom(*a, **k):
        raise YieldToV2("v2")
    monkeypatch.setattr(s, "sample", boom)
    with pytest.raises(SystemExit) as e:
        s.main(["--run", str(tmp_path), "--n-total", "1"])
    assert e.value.code == 76


# ---------------------------------------------------------------- launchers wait and resume

@pytest.fixture
def xdir():
    """An exec-able scratch directory: $TMPDIR (pytest's tmp_path) is mounted noexec on this box, so the stand-in
    python lives under the git-ignored runs/ and is removed afterwards."""
    import shutil
    import uuid
    d = ROOT / "runs" / ".test-exec" / uuid.uuid4().hex[:12]
    d.mkdir(parents=True)
    yield d
    shutil.rmtree(d, ignore_errors=True)


def fake_py(tmp_path, v2_busy_polls=2, train_rcs=(76, 0)):
    """A stand-in python for the launchers (tmp_path must be exec-able: the xdir fixture): `-m mtmodel.gpu v2` reports a v2 pid for the first polls, `budget` 40,
    and `-m mtmodel.train`/`mtmodel.sample` exit with train_rcs in turn (the last one completes the run)."""
    state = tmp_path / "state"
    state.mkdir()
    py = tmp_path / "py"
    py.write_text(f"""#!/usr/bin/env bash
S={state}
case "$2 $3" in
  "mtmodel.gpu v2") n=$(cat $S/v2 2>/dev/null || echo 0); echo $((n+1)) > $S/v2
     (( n < {v2_busy_polls} )) && echo 4242; exit 0 ;;
  "mtmodel.gpu budget") echo 40; exit 0 ;;
esac
if [[ "$2" == mtmodel.train || "$2" == mtmodel.sample ]]; then
  echo "$EXPC_GPU_JOB $*" >> $S/calls
  k=$(wc -l < $S/calls); rcs=({' '.join(map(str, train_rcs))}); rc=${{rcs[$((k-1))]:-0}}
  run=""; prev=""; for a in "$@"; do [[ "$prev" == --run ]] && run="$a"; prev="$a"; done
  if (( rc == 0 )) && [[ "$2" == mtmodel.train ]]; then mkdir -p "$run"
    echo '{{"event": "end", "status": "complete"}}' >> "$run/sessions.jsonl"
    echo '{{"branches": []}}' > "$run/config.json"; fi
  exit $rc
fi
exec python3 "$@"
""")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    return py, state


def launcher_env(tmp_path, py):
    sc = tmp_path / "systemctl"  # no user scopes: room under the project and box sums (tests/test_scope_room.py)
    sc.write_text("#!/usr/bin/env bash\nexit 0\n")
    sc.chmod(sc.stat().st_mode | stat.S_IEXEC)
    chain = tmp_path / "v2-chain.log"
    chain.write_text("2026-11-27 12:00:00 UTC v2-chain2: CHAIN DONE: ...\n")
    return {"PATH": os.environ["PATH"], "HOME": str(tmp_path), "PY": str(py), "CHAIN_LOG": str(chain),
            "RUNS_ROOT": str(tmp_path / "runs"), "V2_POLL_S": "0", "EXPC_TEST_NO_SCOPE": "1", "WAIT_MIN": "1",
            # isolated from the real box: its own PAUSE, no chain marker, no tmux sessions to wait on
            "EXPC_PAUSE": str(tmp_path / "PAUSE"), "EXPC_V2_CHAIN_MARKERS": str(tmp_path / "no-marker"),
            "EXPC_V2_CHAIN_TMUX": "", "EXPC_SYSTEMCTL": str(sc), "ROOM_POLL_S": "0",
            "EXPC_LOAN_UNTIL": "2020-01-01T00:00:00Z"}  # base project caps 14 / 88, whatever the date


def test_v2_clear_wait_waits_then_returns(xdir):
    tmp_path = xdir
    py, state = fake_py(tmp_path, v2_busy_polls=3)
    r = subprocess.run(["bash", "-c", f'PAUSE={tmp_path}/PAUSE; source {SCRIPTS}/v2_yield.sh; v2_clear_wait; '
                                      'echo "marker=$EXPC_GPU_JOB rc=$YIELD_RC"'],
                       capture_output=True, text=True, env=launcher_env(tmp_path, py))
    assert r.returncode == 0, r.stderr
    assert (state / "v2").read_text().strip() == "4" and "marker=1 rc=76" in r.stdout
    assert "v2 GPU process(es) 4242 on the card; C waits" in r.stdout and "going on" in r.stdout


def test_v2_clear_wait_never_echoes_non_pid_output(xdir):
    tmp_path = xdir
    py = tmp_path / "py"
    py.write_text(f"""#!/usr/bin/env bash
n=$(cat {tmp_path}/n 2>/dev/null || echo 0); echo $((n+1)) > {tmp_path}/n
echo "HTTPS_PROXY={FAKE_CRED}" >&2
(( n < 2 )) && echo "4242 {FAKE_CRED}"
exit 0
""")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    r = subprocess.run(["bash", "-c", f'PAUSE={tmp_path}/PAUSE; source {SCRIPTS}/v2_yield.sh; V2_POLL_S=0; '
                                      'v2_clear_wait; v2_clear_wait'],
                       capture_output=True, text=True, env={**launcher_env(tmp_path, py), "V2_POLL_S": "0"})
    assert r.returncode == 0, r.stderr
    assert FAKE_CRED not in r.stdout + r.stderr and FAKE_PART not in r.stdout + r.stderr
    assert "unexpected output, not shown" in r.stderr


def test_v2_clear_wait_stops_on_pause(xdir):
    tmp_path = xdir
    py, _ = fake_py(tmp_path, v2_busy_polls=10**6)
    (tmp_path / "PAUSE").touch()
    r = subprocess.run(["bash", "-c", f'PAUSE={tmp_path}/PAUSE; source {SCRIPTS}/v2_yield.sh; v2_clear_wait'],
                       capture_output=True, text=True, env=launcher_env(tmp_path, py))
    assert r.returncode == 4


def test_main_launcher_waits_and_resumes_after_a_yield(xdir):
    tmp_path = xdir
    py, state = fake_py(tmp_path, v2_busy_polls=2, train_rcs=(76, 0))
    data = tmp_path / "data"
    data.mkdir()
    (data / "meta.json").write_text("{}")
    env = {**launcher_env(tmp_path, py), "DATA": str(data)}
    r = subprocess.run(["bash", str(SCRIPTS / "c1750_main.sh"), "100m", "1", "0"], capture_output=True, text=True,
                       env=env, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    calls = (state / "calls").read_text().splitlines()
    assert len(calls) == 2 and all(c.startswith("1 ") for c in calls)  # resumed once, both marked as C's
    assert "yielded to v2 at an eval checkpoint" in r.stdout and "C waits" in r.stdout
    assert int((state / "v2").read_text()) >= 4  # polled before the first start and again before the resume


def test_ladder_waits_and_resumes_after_a_yield(xdir):
    tmp_path = xdir
    py, state = fake_py(tmp_path, v2_busy_polls=1, train_rcs=(76, 0))
    data = tmp_path / "data"
    data.mkdir()
    (data / "meta.json").write_text("{}")
    out = tmp_path / "ladder.out"
    with open(out, "w") as fh:  # a file, not a pipe: the ladder's lock-holder `sleep 120` outlives the script
        rc = subprocess.run(["bash", str(SCRIPTS / "c1750_ladder.sh"), "30m", str(data)], stdout=fh,
                            stderr=subprocess.STDOUT, env=launcher_env(tmp_path, py), timeout=120).returncode
    log = out.read_text()
    assert rc == 0, log
    calls = (state / "calls").read_text().splitlines()
    assert len(calls) == 2 and all(c.startswith("1 ") for c in calls)
    assert "yielded to v2 at an eval checkpoint" in log and "C ladder done" in log


def test_gen_run_reruns_a_yielded_command(xdir):
    tmp_path = xdir
    py, state = fake_py(tmp_path, v2_busy_polls=0, train_rcs=(76, 76, 0))
    env = launcher_env(tmp_path, py)
    script = (f'source {SCRIPTS}/expc_gpu.sh; MEM=8; '
              f'eval "$(sed -n \'/^run() {{/,/^}}/p\' {SCRIPTS}/c1750_gen.sh)"; '
              f'run "$PY" -m mtmodel.sample --run {tmp_path}/pool --n-total 4')
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    assert len((state / "calls").read_text().splitlines()) == 3 and r.stdout.count("yielded to v2") == 2


# ---------------------------------------------------------------- the v2 chain is alive (director, 2026-11-29)
# v2 sampling is a chain of GPU jobs with seconds between them: C must wait while the chain is alive (its marker file
# or its tmux session), not only while a v2 process holds the card.

def _dead_pid() -> int:
    pid = 4_000_000
    while Path(f"/proc/{pid}").exists():
        pid += 1
    return pid


def fake_tmux(d: Path, alive_calls: int, session: str = "v2-gen") -> Path:
    """`tmux has-session -t =<session>` succeeds for the first alive_calls calls, then fails; other names fail."""
    t = d / "tmux"
    t.write_text(f"""#!/usr/bin/env bash
n=$(cat {d}/tmux-n 2>/dev/null || echo 0); echo $((n+1)) > {d}/tmux-n
[[ "$1 $2 $3" == "has-session -t ={session}" ]] && (( n < {alive_calls} )) && exit 0
exit 1
""")
    t.chmod(t.stat().st_mode | stat.S_IEXEC)
    return t


def test_chain_marker_live_stale_absent(tmp_path, monkeypatch):
    m = tmp_path / "V2_GPU_CHAIN"
    monkeypatch.setenv("EXPC_V2_CHAIN_MARKERS", f"{tmp_path}/other:{m}")
    monkeypatch.setenv("EXPC_V2_CHAIN_TMUX", "")
    assert gpu.v2_chain_alive() is None
    m.write_text(f"{os.getpid()}\n")
    assert gpu.v2_chain_alive() == "v2 chain marker"
    m.write_text(f"{_dead_pid()}\n")
    assert gpu.v2_chain_alive() == "v2 chain marker (stale pid)"
    m.write_text(f"{FAKE_CRED}\n")  # never echoed, whatever the file holds
    why = gpu.v2_chain_alive()
    assert why == "v2 chain marker (no pid)" and FAKE_PART not in why


def test_chain_tmux_session(xdir, monkeypatch):
    monkeypatch.setenv("EXPC_V2_CHAIN_MARKERS", str(xdir / "none"))
    monkeypatch.setenv("EXPC_TMUX", str(fake_tmux(xdir, alive_calls=10**6)))
    monkeypatch.setenv("EXPC_V2_CHAIN_TMUX", "v2-other v2-gen")
    assert gpu.v2_chain_alive() == "tmux v2-gen"
    monkeypatch.setenv("EXPC_V2_CHAIN_TMUX", "v2-other")
    assert gpu.v2_chain_alive() is None
    monkeypatch.setenv("EXPC_TMUX", str(xdir / "no-such-tmux"))
    monkeypatch.setenv("EXPC_V2_CHAIN_TMUX", "v2-gen")
    assert gpu.v2_chain_alive() is None  # no tmux binary: nothing to wait on from tmux


def test_v2_on_card_yields_while_the_chain_is_alive(tmp_path, monkeypatch):
    """The trainer's per-eval and the sampler's per-batch check (v2_on_card) also yield in a gap between v2 jobs."""
    m = tmp_path / "V2_GPU_CHAIN"
    monkeypatch.setenv("EXPC_V2_CHAIN_MARKERS", str(m))
    monkeypatch.setenv("EXPC_V2_CHAIN_TMUX", "")
    monkeypatch.setattr(gpu, "v2_pids", lambda snap=None: [])
    assert gpu.v2_on_card() is None
    m.write_text(f"{os.getpid()}\n")
    assert gpu.v2_on_card() == "v2 chain alive (v2 chain marker)"


def _pause_on_poll(d: Path, k: int) -> Path:
    """A stand-in python whose `mtmodel.gpu v2` always reports a clear card and creates PAUSE on its k-th call, so a
    wait that ignores the chain returns 0 at once, and one that honours it exits 4."""
    py = d / "py"
    py.write_text(f"""#!/usr/bin/env bash
n=$(cat {d}/n 2>/dev/null || echo 0); echo $((n+1)) > {d}/n
(( n + 1 >= {k} )) && touch {d}/PAUSE
exit 0
""")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    return py


@pytest.mark.parametrize("pid", ["live", "stale", "junk"])
def test_v2_clear_wait_waits_on_the_chain_marker(xdir, pid):
    py = _pause_on_poll(xdir, 3)
    m = xdir / "V2_GPU_CHAIN"
    m.write_text({"live": str(os.getpid()), "stale": str(_dead_pid()), "junk": FAKE_CRED}[pid] + "\n")
    env = {**launcher_env(xdir, py), "EXPC_V2_CHAIN_MARKERS": f"{xdir}/absent:{m}"}
    r = subprocess.run(["bash", "-c", f'PAUSE={xdir}/PAUSE; source {SCRIPTS}/v2_yield.sh; v2_clear_wait'],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 4, r.stdout + r.stderr
    assert "v2 chain alive (v2 chain marker" in r.stdout and "C waits" in r.stdout
    assert ("stale pid" in r.stdout) == (pid == "stale")
    assert FAKE_PART not in r.stdout + r.stderr


def test_v2_clear_wait_waits_while_the_tmux_chain_lives(xdir):
    py, state = fake_py(xdir, v2_busy_polls=0)
    env = {**launcher_env(xdir, py), "EXPC_TMUX": str(fake_tmux(xdir, alive_calls=3)), "EXPC_V2_CHAIN_TMUX": "v2-gen"}
    r = subprocess.run(["bash", "-c", f'PAUSE={xdir}/PAUSE; source {SCRIPTS}/v2_yield.sh; v2_clear_wait'],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (xdir / "tmux-n").read_text().strip() == "4"  # waited through 3 polls with the session alive
    assert "v2 chain alive (tmux v2-gen); C waits" in r.stdout and "going on" in r.stdout


def test_shell_and_python_chain_defaults_agree():
    """One rule in two places (launcher wait in bash, per-eval/per-batch check in python): the defaults must match."""
    import re
    sh = (SCRIPTS / "v2_yield.sh").read_text()
    markers = re.search(r'^V2_CHAIN_MARKERS="\$\{EXPC_V2_CHAIN_MARKERS-([^}]*)\}"', sh, re.M).group(1)
    tmux = re.search(r'^V2_CHAIN_TMUX="\$\{EXPC_V2_CHAIN_TMUX-([^}]*)\}"', sh, re.M).group(1)
    assert markers == gpu.V2_CHAIN_MARKERS_DEFAULT and tmux == gpu.V2_CHAIN_TMUX_DEFAULT
    assert "v2-gen" in tmux.split()


def test_launchers_take_pause_from_expc_pause():
    """Tests (and nothing else) point PAUSE elsewhere; the real path stays experiment_c/runs/PAUSE."""
    for f in ("c1750_ladder.sh", "expc_gpu.sh"):
        assert 'PAUSE="${EXPC_PAUSE:-$EXPC/runs/PAUSE}"' in (SCRIPTS / f).read_text(), f


# ---------------------------------------------------------------- scope room (owner split, 2026-12-01)

@pytest.mark.parametrize("launcher", ["ladder", "main"])
def test_launchers_hold_without_scope_room(xdir, launcher):
    """A full project sum (one 13-core / 80 GB musictheory scope; ours adds 2 / 16) holds the launcher before mt-train
    starts; PAUSE (touched by the fake systemctl at its 3rd list) then stops it with no train call."""
    py, state = fake_py(xdir, v2_busy_polls=0, train_rcs=(0,))
    env = launcher_env(xdir, py)
    (xdir / "cg" / "s").mkdir(parents=True)
    (xdir / "cg" / "s" / "cgroup.procs").write_text(f"{os.getpid()}\n")  # this process: cwd under the project
    sc = xdir / "systemctl"
    sc.write_text(f"""#!/usr/bin/env bash
if [[ " $* " == *" list-units "* ]]; then
  n=$(( $(cat {xdir}/sc-n 2>/dev/null || echo 0) + 1 )); echo $n > {xdir}/sc-n
  (( n >= 3 )) && touch {xdir}/PAUSE
  echo "run-r1.scope loaded active running x"; exit 0
fi
printf 'ControlGroup=/s\\nCPUQuotaPerSecUSec=13s\\nMemoryMax=%d\\n' $(( 80 << 30 ))
""")
    env.update({"EXPC_CGROUP_ROOT": str(xdir / "cg"), "EXPC_PROJECT_ROOT": str(ROOT.parents[3])})
    data = xdir / "data"
    data.mkdir()
    (data / "meta.json").write_text("{}")
    if launcher == "ladder":
        cmd = ["bash", str(SCRIPTS / "c1750_ladder.sh"), "30m", str(data)]
    else:
        cmd = ["bash", str(SCRIPTS / "c1750_main.sh"), "30m", "1", "0"]
        env["DATA"] = str(data)
    out = xdir / "out"
    with open(out, "w") as fh:
        rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env, timeout=120, cwd=str(ROOT)).returncode
    log = out.read_text()
    assert rc == 4, log
    assert not (state / "calls").exists(), log
    assert "no scope room: project 13 cores / 80G + ours 2 / 16G" in log


@pytest.mark.parametrize("out,label", [("", "card ours alone (up to 42 GiB for musictheory)"),
                                       ("4242 77", "foreign GPU pids 4242 77: min(20, free-4) GiB"),
                                       ("unreadable", "GPU unreadable"), (None, "GPU unreadable")])
def test_gpu_rule_names_only_pids(xdir, out, label):
    """The launch log says which GPU rule is in force (director 2026-12-01: report a Signpost GPU process): pids only."""
    py = xdir / "py"
    text = FAKE_CRED if out is None else out
    py.write_text(f"#!/usr/bin/env bash\necho '{text}'\n")
    py.chmod(py.stat().st_mode | stat.S_IEXEC)
    r = subprocess.run(["bash", "-c", f'PAUSE={xdir}/PAUSE; source {SCRIPTS}/v2_yield.sh; gpu_rule'],
                       capture_output=True, text=True, env=launcher_env(xdir, py), timeout=60)
    assert r.returncode == 0 and r.stdout.strip() == label and FAKE_PART not in r.stdout + r.stderr
    for f in ("c1750_ladder.sh", "c1750_main.sh", "c1750_gen.sh"):
        assert "$(gpu_rule)" in (SCRIPTS / f).read_text(), f
