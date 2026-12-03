"""Transposer vs music21 on canonical interleaved ABC fixtures, all 12 shifts.

music21 does not split interleaved inline voices, ignores inline [K:] fields and does not carry naturals within a
bar, so each voice is compared as its own single-voice tune with inline key changes moved to K: lines; canonical text writes every accidental that differs from the key signature,
so music21's reading of it is exact.
"""

import json
import random
import re
from pathlib import Path

import pytest

music21 = pytest.importorskip("music21")
from music21 import converter, interval, key as m21key  # noqa: E402

from mtmodel.transpose import (  # noqa: E402
    SHIFTS, STEPS, TransposeError, epoch_shift, parse_key, transpose_abc, transpose_key,
)

MAJOR_BY_SHARPS = {-7: "Cb", -6: "Gb", -5: "Db", -4: "Ab", -3: "Eb", -2: "Bb", -1: "F", 0: "C", 1: "G", 2: "D",
                   3: "A", 4: "E", 5: "B", 6: "F#", 7: "C#"}
ACC = {-2: "__", -1: "_", 0: "=", 1: "^", 2: "^^"}
TOY = Path(__file__).parents[1] / "fixtures" / "toy_corpus.jsonl"


def sig_alters(sig):
    a = {s: 0 for s in STEPS}
    order = "FCGDAEB"
    for s in (order[:sig] if sig > 0 else order[sig:] if sig < 0 else ""):
        a[s] = 1 if sig > 0 else -1
    return a


def make_piece(rng: random.Random) -> str:
    """Random canonical ABC: data-lane policy (explicit accidental whenever it differs from the key signature)."""
    sig = rng.randint(-7, 7)
    nv = rng.choice([1, 1, 2, 2, 3])
    head = ["X:1", f"M:{rng.choice(['4/4', '3/4', '6/8', '2/4'])}", "L:1/8", f"K:{MAJOR_BY_SHARPS[sig]}"]
    head += [f"V:{i} clef={rng.choice(['treble', 'bass', 'alto'])}" for i in range(1, nv + 1)]
    vsig = [sig] * nv
    lines = []
    for b in range(rng.randint(3, 8)):
        segs = []
        for v in range(nv):
            inline = ""
            if b > 0 and rng.random() < 0.08:
                vsig[v] = rng.randint(-6, 6)
                inline = f"[K:{MAJOR_BY_SHARPS[vsig[v]]}]"
            sa, bar_acc, toks = sig_alters(vsig[v]), {}, []

            def note():
                step, octave = rng.choice(STEPS), rng.randint(2, 6)
                alter = sa[step] if rng.random() < 0.7 else max(-2, min(2, sa[step] + rng.choice([-1, 1])))
                implied = bar_acc.get((step, octave), sa[step])
                pre = ""
                if alter != implied or alter != sa[step]:
                    pre = ACC[alter]
                    bar_acc[(step, octave)] = alter
                return pre + (step.lower() + "'" * (octave - 5) if octave >= 5 else step + "," * (4 - octave))

            for _ in range(rng.randint(2, 6)):
                r = rng.random()
                ln = rng.choice(["", "2", "/2", "3", "4"])
                if r < 0.1:
                    toks.append("z" + ln)
                elif r < 0.25:
                    toks.append("[" + "".join(note() for _ in range(rng.randint(2, 3))) + "]" + ln)
                elif r < 0.32:
                    toks.append("(3" + " ".join(note() for _ in range(3)))
                else:
                    toks.append(note() + ln + ("-" if rng.random() < 0.1 else ""))
            left = "|:" if rng.random() < 0.05 else ""
            right = rng.choice(["|"] * 8 + ["||", ":|", "|]"])
            segs.append(f"[V:{v + 1}]{left}{inline}" + " ".join(toks) + right)
        lines.append("".join(segs))
    return "\n".join(head + lines) + "\n"


def fixtures() -> list[tuple[str, str]]:
    rng = random.Random(1909)
    out = [(f"gen{i:02d}", make_piece(rng)) for i in range(36)]
    for line in open(TOY):
        rec = json.loads(line)
        if "abc" in rec:
            out.append((rec["id"], rec["abc"]))
    return out


FIXTURES = fixtures()


def split_voices(abc: str) -> tuple[list[str], dict[str, list[str]]]:
    lines = abc.strip("\n").split("\n")
    header = [ln for ln in lines if re.match(r"^[XMLQK]:", ln)]
    bodies: dict[str, list[str]] = {}
    for ln in lines:
        if not ln.startswith("["):
            continue
        for vid, seg in re.findall(r"\[V:(\w+)\]((?:(?!\[V:).)*)", ln):
            # music21 ignores inline [K:]; a K: line before the bar is read correctly
            for k in re.findall(r"\[K:([^\]]*)\]", seg):
                bodies.setdefault(vid, []).append(f"K:{k}")
            bodies.setdefault(vid, []).append(re.sub(r"\[K:[^\]]*\]", "", seg))
    return header, bodies


def m21_pitches(header: list[str], body: list[str]):
    s = converter.parse("\n".join(header + body) + "\n", format="abc")
    out = []
    for n in s.flatten().notes:
        out.append(tuple(sorted(n.pitches, key=lambda p: p.ps)))
    return out


def keys_in(abc: str) -> list[str]:
    return re.findall(r"^K:(.*)$", abc, re.M) + re.findall(r"\[K:([^\]]*)\]", abc)


@pytest.mark.parametrize("name,abc", FIXTURES, ids=[f[0] for f in FIXTURES])
def test_matches_music21(name, abc):
    header, bodies = split_voices(abc)
    orig = {v: m21_pitches(header, b) for v, b in bodies.items()}
    assert any(orig.values()), "fixture has no notes"
    for s in SHIFTS:
        out = transpose_abc(abc, s)
        oh, ob = split_voices(out)
        assert set(ob) == set(bodies)
        ds = {transpose_key(parse_key(k), s)[1] for k in keys_in(abc)}
        for v in bodies:
            got = m21_pitches(oh, ob[v])
            assert len(got) == len(orig[v])
            for a, b in zip(orig[v], got, strict=True):
                assert [p.midi + s for p in a] == [p.midi for p in b], (name, s, v)
            if len(ds) == 1:  # one spelling interval for the whole piece: names must match music21 exactly
                (d,) = ds
                iv = interval.intervalFromGenericAndChromatic(
                    interval.GenericInterval(d + 1 if d >= 0 else d - 1), interval.ChromaticInterval(s))
                for a, b in zip(orig[v], got, strict=True):
                    assert [p.transpose(iv).nameWithOctave for p in a] == [p.nameWithOctave for p in b], (name, s, v)
        if len(ds) == 1:
            k0 = parse_key(keys_in(abc)[0])
            k1 = parse_key(keys_in(out)[0])
            (d,) = ds
            iv = interval.intervalFromGenericAndChromatic(
                interval.GenericInterval(d + 1 if d >= 0 else d - 1), interval.ChromaticInterval(s))
            assert m21key.KeySignature(k0.sig).transpose(iv).sharps == k1.sig


@pytest.mark.parametrize("name,abc", FIXTURES[:20], ids=[f[0] for f in FIXTURES[:20]])
def test_round_trip_for_normalized_keys(name, abc):
    if any(not -6 <= parse_key(k).sig <= 5 for k in keys_in(abc)):
        pytest.skip("key outside -6..+5 is renamed by the first transposition")
    for s in SHIFTS:
        if -s in SHIFTS:
            assert transpose_abc(transpose_abc(abc, s), -s) == abc, s


def test_structure_preserved():
    abc = "X:1\nM:4/4\nL:1/8\nK:Bb\nV:1 clef=treble\nV:2 clef=bass\n" \
          "[V:1]|:(3B c d [Bdf]2- [Bdf]2 z2|[V:2]|:B,,8|\n[V:1]_e =e e2 [K:F]B4:|[V:2][K:F]F,8:|\n"
    out = transpose_abc(abc, 2)
    assert out.split("\n")[:6] == ["X:1", "M:4/4", "L:1/8", "K:C", "V:1 clef=treble", "V:2 clef=bass"]
    assert out.split("\n")[6] == "[V:1]|:(3c d e [ceg]2- [ceg]2 z2|[V:2]|:C,8|"
    # bar 2 in Bb: _e (Eb, the key's own flat, written explicitly), =e (E natural), e (carried natural) -> in C: f ^f ^f
    assert out.split("\n")[7] == "[V:1]f ^f ^f2 [K:G]c4:|[V:2][K:G]G,8:|"


def test_modes_and_none():
    assert transpose_abc("X:1\nK:Am\n[V:1]A c e|\n", 3) == "X:1\nK:Cm\n[V:1]c e g|\n"
    assert transpose_abc("X:1\nK:Ddor clef=bass\n[V:1]D F|\n", -2) == "X:1\nK:Cdor clef=bass\n[V:1]C E|\n"
    assert transpose_abc("X:1\nK:none\n[V:1]C ^C D|\n", 1) == "X:1\nK:none\n[V:1]_D =D _E|\n"


def test_errors():
    with pytest.raises(TransposeError):
        transpose_abc("X:1\nK:C\n[V:1]C|\n", 7)
    with pytest.raises(TransposeError):
        transpose_abc("X:1\nK:D exp ^f\n[V:1]C|\n", 1)
    for bad in ("X:1\nK:C\n[V:1]\"G7\" G B|\n", "X:1\nK:C\n[V:1]!trill!C|\n", "X:1\nT:Title\nK:C\n[V:1]C|\n",
                "X:1\nK:C\nw: words\n[V:1]C|\n"):
        with pytest.raises(TransposeError):  # never copy words or symbols into augmented data
            transpose_abc(bad, 2)


def test_epoch_shift_uniform_and_deterministic():
    xs = [epoch_shift(7, i, 3) for i in range(1200)]
    assert xs == [epoch_shift(7, i, 3) for i in range(1200)]
    assert set(xs) == set(SHIFTS) and min(xs.count(s) for s in SHIFTS) > 60
    assert [epoch_shift(7, 5, e) for e in range(8)] != [epoch_shift(7, 5, 0)] * 8
