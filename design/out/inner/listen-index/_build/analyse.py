import os
import json
d = json.load(open(os.path.expandvars('$TMPDIR/mock-listen/mlr.json'))); N = d['notes']
def beats(t_end=12.0):
    lh = sorted(set(round(a, 3) for _, a, b, m, s in N if s == 2))
    bt = [1.138]; per = 0.52
    while bt[-1] < t_end:
        e = bt[-1] + per
        c = [x for x in lh if abs(x - e) < 0.09]
        nb = min(c, key=lambda x: abs(x - e)) if c else e
        per = 0.7 * per + 0.3 * (nb - bt[-1]); bt.append(nb)
    return bt
def melody():
    """Top note at each melody onset (staff 1), with whether it is struck as an octave."""
    on = {}
    for _, a, b, m, s in N:
        if s == 1:
            on.setdefault(round(a, 3), []).append((m, b))
    out = []
    for a in sorted(on):
        ms = on[a]; top = max(ms)
        octave = any(top[0] - x[0] == 12 for x in ms)
        out.append((a, top[1], top[0], octave))
    return out
def offbeat_accents(t0, t1):
    bt = beats(t1 + 1)
    res = []
    for a, b, m, octv in melody():
        if not (t0 <= a <= t1) or not octv:
            continue
        dist = min(abs(a - x) for x in bt)
        if dist > 0.06:
            res.append(a)
    return res
if __name__ == '__main__':
    print([round(x, 3) for x in beats(10)])
    print(offbeat_accents(1.0, 9.8))
    print([(a, m, o) for a, b, m, o in melody() if a < 9.8])
