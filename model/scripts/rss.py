"""Run a command, report elapsed time and peak RSS; kill its process tree if total RSS exceeds MAX_RSS_GIB (48).
Usage: python3 -I model/scripts/rss.py CMD ARGS...  (env MAX_RSS_GIB, default 48)"""
import os, resource, signal, subprocess, sys, time

LIMIT = float(os.environ.get("MAX_RSS_GIB", "48")) * 2**30
PAGE = os.sysconf("SC_PAGE_SIZE")


def tree_rss(root: int) -> int:
    kids, rss = {}, {}
    for d in os.listdir("/proc"):
        if not d.isdigit():
            continue
        try:
            stat = open(f"/proc/{d}/stat").read()
            ppid = int(stat.rsplit(")", 1)[1].split()[1])
            kids.setdefault(ppid, []).append(int(d))
            rss[int(d)] = int(open(f"/proc/{d}/statm").read().split()[1]) * PAGE
        except (OSError, ValueError, IndexError):
            pass
    total, todo = 0, [root]
    while todo:
        p = todo.pop()
        total += rss.get(p, 0)
        todo += kids.get(p, [])
    return total


t = time.time()
proc = subprocess.Popen(sys.argv[1:], start_new_session=True)
peak, killed = 0, False
while proc.poll() is None:
    cur = tree_rss(proc.pid)
    peak = max(peak, cur)
    if cur > LIMIT:
        print(f"rss watchdog: {cur / 2**30:.1f} GiB > {LIMIT / 2**30:.0f} GiB, killing", file=sys.stderr, flush=True)
        os.killpg(proc.pid, signal.SIGKILL)
        killed = True
    time.sleep(2)
rc = proc.returncode
print(f"elapsed_s {time.time() - t:.0f} max_rss_gib {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2**20:.2f} "
      f"tree_peak_gib {peak / 2**30:.2f} rc {rc}{' killed_by_watchdog' if killed else ''}")
sys.exit(rc if rc >= 0 else 128 - rc)
