"""Fetch an open-access scan into design/art/raw/<dir>/ and log it in design/art/SOURCES.csv.

  python3 -I design/art/fetch.py DIR FILENAME URL --institution .. --object .. --title .. --date .. \
      --rights "exact rights text" --rights-url URL --used-for ".."

Refuses unless the rights text names CC0, the Public Domain Mark, "public domain" or "no known restrictions".
Zip archives (archive.org *_jp2.zip) are kept as downloaded; extract pages with --member NAME, which writes the member
next to the zip and logs both hashes. Runs outside the sandbox (public data hosts); no credentials are sent.

Polite fetching (director's rule, 2026-11-24; Wikimedia's policy for automated clients asks the same):
- one fixed, generic, descriptive User-Agent (UA below): no personal name or email, never rotated or varied;
- at least PACE seconds between requests to the same host (tracked in raw/.fetch-pace.json);
- on HTTP 429 or 503: honour Retry-After once (capped at 300 s), retry once, and if still throttled stop and skip the
  file. Never dodge a rate limit (no other agents, proxies or parallel retries).
Downloads go through curl, which the image hosts here accept, with the same UA.
"""
import argparse, csv, hashlib, json, subprocess, sys, time, zipfile, datetime
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
OK = ('cc0', 'publicdomain', 'public domain', 'no known restrictions', 'creative commons zero')
UA = 'musictheory-research-bot/0.1 (art sourcing)'
PACE = 5.0


def polite_get(url, dest):
    """Download url to dest with the fixed UA, per-host pacing and one Retry-After wait; exit on a second throttle."""
    host = urlparse(url).netloc
    state_p = HERE / 'raw' / '.fetch-pace.json'
    state = json.loads(state_p.read_text()) if state_p.exists() else {}
    for attempt in (1, 2):
        wait = PACE - (time.time() - state.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        hdr = Path(str(dest) + '.hdr')
        r = subprocess.run(['curl', '-s', '-L', '-m', '600', '-A', UA, '-D', str(hdr), '-o', str(dest) + '.part',
                            '-w', '%{http_code}', url], capture_output=True, text=True)
        state[host] = time.time(); state_p.write_text(json.dumps(state))
        code = r.stdout.strip()
        if r.returncode != 0 and code != '200':
            Path(str(dest) + '.part').unlink(missing_ok=True); hdr = Path(str(dest) + '.hdr'); hdr.unlink(missing_ok=True)
            sys.exit(f'not fetched: curl exit {r.returncode} (last HTTP {code}) from {host}; network or timeout, not a throttle')
        if code == '200':
            hdr.unlink(missing_ok=True); Path(str(dest) + '.part').rename(dest); return
        Path(str(dest) + '.part').unlink(missing_ok=True)
        retry = 60
        for line in (hdr.read_text(errors='ignore').splitlines() if hdr.exists() else []):
            if line.lower().startswith('retry-after:'):
                try: retry = min(300, int(line.split(':', 1)[1].strip()))
                except ValueError: pass
        hdr.unlink(missing_ok=True)
        if code in ('429', '503') and attempt == 1:
            print(f'{host} throttled ({code}); waiting {retry} s once, as asked', file=sys.stderr); time.sleep(retry); continue
        sys.exit(f'not fetched: HTTP {code} from {host}' + (' (still throttled: skip this file or try much later)' if code in ('429', '503') else ''))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dir'); a.add_argument('filename'); a.add_argument('url')
    for k in ('institution', 'object', 'title', 'date', 'rights', 'rights-url', 'used-for'):
        a.add_argument('--' + k, required=True)
    a.add_argument('--member')
    o = a.parse_args()
    if not any(t in o.rights.lower().replace(' ', '') or t in o.rights.lower() for t in OK):
        sys.exit(f'refused: rights text does not name CC0 or public domain: {o.rights!r}')
    d = HERE / 'raw' / o.dir
    d.mkdir(parents=True, exist_ok=True)
    p = d / o.filename
    if not p.exists():
        polite_get(o.url, p)
    raw_sha, file_rel, file_sha = sha(p), p.relative_to(HERE.parent), ''
    if o.member:
        with zipfile.ZipFile(p) as z:
            name = next(n for n in z.namelist() if n.endswith(o.member))
            out = d / Path(name).name
            out.write_bytes(z.read(name))
        file_rel, file_sha = out.relative_to(HERE.parent), sha(out)
    row = [str(file_rel).removeprefix('design/'), o.institution, o.object, o.title, o.date, o.rights, o.url,
           datetime.date.today().isoformat(), raw_sha, file_sha or raw_sha, o.used_for]
    csv_path = HERE / 'SOURCES.csv'
    rows = list(csv.reader(csv_path.open()))
    rows = [r for r in rows if not (len(r) > 0 and r[0] == row[0])] + [row]
    with csv_path.open('w', newline='') as f:
        csv.writer(f).writerows(rows)
    print(file_rel, (file_sha or raw_sha)[:12], 'logged')


if __name__ == '__main__':
    main()
