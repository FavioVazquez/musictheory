"""Tally a gate's interaction sweep (design lane, 2026-11-25; QA.md part 3).

Usage: python3 -I scripts/qa-interact-tally.py AUDIT_DIR [CHAPTER ...]
Reads AUDIT_DIR/interact-<chapter>-p<h>/qa-interact.json (or .partial.json when a half did not finish, flagged), plus
any interact-<chapter>-p<h>b/ re-run of a crashed half: a re-run replaces the crashed half's records for the
(width, state) pairs it covers. Prints per chapter: controls a reader can see, how many answer, how many sound above
-60 dBFS, folded controls skipped, link statuses (in-site 200 / non-200, off-site OK / UNVERIFIED / DEAD), and every
DEAD or GONE record. Writes AUDIT_DIR/interact-tally.json.
"""
import collections
import glob
import json
import os
import sys
from urllib.parse import urlparse

audit = sys.argv[1]
chapters = sys.argv[2:] or sorted({os.path.basename(p)[len('interact-'):].rsplit('-p', 1)[0]
                                    for p in glob.glob(f'{audit}/interact-*-p*')})


def load(d):
    for name in ('qa-interact.json', 'qa-interact.partial.json'):
        f = f'{d}/{name}'
        if os.path.exists(f):
            return json.load(open(f)), name.endswith('partial.json')
    return [], True


out = {}
for ch in chapters:
    recs, notes = [], []
    halves = sorted(d for d in glob.glob(f'{audit}/interact-{ch}-p*') if not d.endswith('b'))
    for d in halves:
        r, partial = load(d)
        rerun = d + 'b'
        if os.path.isdir(rerun):
            rb, pb = load(rerun)
            cover = {(x['width'], x['state']) for x in rb}
            r = [x for x in r if (x['width'], x['state']) not in cover] + rb
            notes.append(f'{os.path.basename(d)}: crashed, re-run {os.path.basename(rerun)} for {len(cover)} views'
                         + (' (re-run still partial)' if pb else ''))
            partial = pb
        elif partial:
            notes.append(f'{os.path.basename(d)}: PARTIAL')
        recs += r
    origin = None
    st = collections.Counter()
    links = {'insite_200': set(), 'insite_other': {}, 'off_ok': set(), 'off_unverified': {}, 'off_dead': {}}
    bad = []
    for x in recs:
        if x.get('link'):
            u = x['link']
            host = urlparse(u).netloc
            insite = host.startswith('127.0.0.1') or host.startswith('localhost')
            if insite:
                (links['insite_200'].add(u) if x['status'] == 'OK' else links['insite_other'].__setitem__(u, x.get('note')))
            elif x['status'] == 'OK':
                links['off_ok'].add(u)
            elif x['status'] == 'UNVERIFIED':
                links['off_unverified'][u] = x.get('note')
            else:
                links['off_dead'][u] = x.get('note')
            st['link'] += 1
            continue
        if x.get('folded'):
            st['folded'] += 1
            continue
        if x.get('reachable') is False:
            st['covered'] += 1
            continue
        st['visible'] += 1
        if x['status'] == 'OK':
            st['answer'] += 1
            if x.get('soundDb') is not None and x['soundDb'] > -60:
                st['sound'] += 1
        else:
            bad.append({k: x.get(k) for k in ('width', 'state', 'tag', 'name', 'cls', 'box', 'status', 'clicked')})
    res = {'records': len(recs), 'counts': dict(st), 'notes': notes,
           'insite_200': len(links['insite_200']), 'insite_other': links['insite_other'],
           'off_ok': len(links['off_ok']), 'off_unverified': links['off_unverified'], 'off_dead': links['off_dead'],
           'bad': bad}
    out[ch] = res
    print(f"{ch}: {st['answer']}/{st['visible']} visible controls answer, {st['sound']} sound > -60 dBFS; "
          f"covered {st['covered']}, folded {st['folded']}; in-site links 200: {res['insite_200']}, other: "
          f"{len(res['insite_other'])}; off-site OK {res['off_ok']}, unverified {len(res['off_unverified'])}, "
          f"dead {len(res['off_dead'])}" + (f"; {'; '.join(notes)}" if notes else ''))
    for u, n in res['insite_other'].items():
        print(f'  in-site {n}: {u}')
    for u, n in res['off_dead'].items():
        print(f'  DEAD {n}: {u}')
    for b in bad[:40]:
        print(f'  {b["status"]} {b["width"]} {b["state"]} {b["tag"]} "{(b["name"] or "")[:50]}" .{b["cls"]} {b["box"]}')
    if len(bad) > 40:
        print(f'  ... {len(bad) - 40} more')
json.dump(out, open(f'{audit}/interact-tally.json', 'w'), indent=1)
