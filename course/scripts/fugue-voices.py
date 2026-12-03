"""Which voice plays each note of BWV 847's opening (chapter 3's voices aid): the soprano and alto of bars 1-N, read from the
Mutopia LilyPond source (work/late-baroque/src/fuga2-studio.ly: relative mode, German note names) and matched note for
note against our encoding's top staff (work/late-baroque/fugue-c-minor/index/notes.json); the bass is the bottom staff.
Prints the chapter.json "voices" object: the soprano's top-staff notes as [seconds, MIDI] (from the encoding's own times),
and the three entries. Exits 1 if any top-staff note is unmatched.
    python3 -I scripts/fugue-voices.py 8 > voices.json
"""
import re, json, sys
SRC = "work/late-baroque/src/fuga2-studio.ly"
BARS = int(sys.argv[1]) if len(sys.argv) > 1 else 8
LET = {"c": (0, 0), "d": (1, 2), "e": (2, 4), "f": (3, 5), "g": (4, 7), "a": (5, 9), "h": (6, 11), "b": (6, 10)}
def voice(name, start):
    s = open(SRC, encoding="utf-8").read()
    body = s[s.index(name + " = {"):]
    body = body[body.index("\\relative"):]
    body = body[body.index("{") + 1:]
    body = re.sub(r"%[^\n]*", "", body).replace("\\global", "")
    L, O = LET[start[0]][0], 3 + start.count("'") - start.count(",")
    t, dur, out, tie = 0.0, 4.0, [], False
    for tok in re.finditer(r"(R|r|[a-h](?:isis|eses|is|es|s)?)([',]*)(!?)(\d+)?(\.*)(\\rest)?(~?)", body):
        nm, marks, _, d, dots, rest, tl = tok.groups()
        if d: dur = 4.0 / int(d) * (1.5 if dots == "." else 1.75 if dots == ".." else 1)
        if nm in ("r", "R"):
            t += dur
        else:
            base = nm[0]; letter, pc = LET[base]
            acc = 0
            suf = nm[1:]
            if base == "e" and suf == "s": acc = -1                  # es = E flat
            elif base == "a" and suf == "s": acc = -1                # as = A flat
            elif suf == "es": acc = -1
            elif suf == "eses": acc = -2
            elif suf == "is": acc = 1
            elif suf == "isis": acc = 2
            # relative octave: nearest within a fourth to the previous note
            best = min((o for o in range(O - 2, O + 3)), key=lambda o: abs((o * 7 + letter) - (O * 7 + L)))
            o = best + marks.count("'") - marks.count(",")
            L, O = letter, o
            if not rest:     # a tied continuation is its own note in the encoding too
                out.append((round(t, 4), 12 * (o + 1) + pc + acc))
            tie = bool(tl) and not rest
            t += dur
        if t >= BARS * 4 - 1e-6: break
    return out
sop, alt = voice("sopran", "g''"), voice("alt", "c''")
n = json.load(open("work/late-baroque/fugue-c-minor/index/notes.json"))
spb = 60 / 72
enc = sorted((round(x[1] / 1000 / spb, 2), x[3]) for x in n["notes"] if x[4] == 1 and x[1] / 1000 / spb < BARS * 4 - 1e-3)
mine = sorted([(round(a, 2), p) for a, p in sop] + [(round(a, 2), p) for a, p in alt])
miss = [x for x in enc if x not in mine]; extra = [x for x in mine if x not in enc]
if miss or extra:
    sys.exit(f"unmatched: in the encoding only {miss[:10]}; parsed only {extra[:10]}")
ms = {(round(x[1] / 1000 / spb, 2), x[3]): x[1] / 1000 for x in n["notes"] if x[4] == 1}
upper = [[round(ms[(round(a, 2), p)], 3), p] for a, p in sop]
sec = lambda beat: round(beat * spb, 3)
print(json.dumps({"names": ["soprano", "alto", "bass"], "upper": upper,
                  "entries": [{"voice": "alto", "label": "subject", "t0": sec(0.5), "t1": sec(8)},
                              {"voice": "soprano", "label": "answer", "t0": sec(8.5), "t1": sec(16)},
                              {"voice": "bass", "label": "subject", "t0": sec(24.5), "t1": sec(32)}],
                  "how": f"scripts/fugue-voices.py {BARS}: the Mutopia source's voices, matched to all {len(enc)} top-staff notes of bars 1-{BARS}"}))
