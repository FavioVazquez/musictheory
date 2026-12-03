"""Hand-made canonical-ABC test fixtures (evaluation-only; never training data).

Each fixture is built from per-bar strings so the musical content is readable here. Voice 1 = melody, voice 2 =
accompaniment (block chords). L:1/8 throughout.
"""

from __future__ import annotations


def abc(meter: str, key: str, v1: list[str], v2: list[str] | None = None) -> str:
    head = ["X:1", f"M:{meter}", "L:1/8", f"K:{key}", "V:1 clef=treble"]
    if v2 is not None:
        assert len(v1) == len(v2), (len(v1), len(v2))
        head.append("V:2 clef=bass")
    lines = []
    for i, m in enumerate(v1):
        seg = f"[V:1]{m}|"
        if v2 is not None:
            seg += f"[V:2]{v2[i]}|"
        lines.append(seg)
    return "\n".join(head + lines) + "\n"


C7 = "[C,E,G,_B,]4 [C,E,G,_B,]4"
F7 = "[F,A,C_E]4 [F,A,C_E]4"
G7 = "[G,B,DF]4 [G,B,DF]4"

# 12-bar blues in C: dominant 7ths on I, IV, V; melody with blue 3rds (Eb over C7), triplet long-short figures and
# syncopations held across beats.
BLUES_12 = abc(
    "4/4", "C",
    [
        "(3c2_e (3c2_e c4", "z c2 _B2 G2 z", "(3c2_e (3c2_e c4", "z c2 _B2 G2 z",
        "(3c2_e (3c2_e c4", "z c2 _B2 A2 z", "(3c2_e (3c2_e c4", "z c2 _B2 G2 z",
        "(3d2f (3d2f d4", "z c2 A2 F2 z", "(3c2_e (3c2_e c4", "c8",
    ],
    [C7, C7, C7, C7, F7, F7, C7, C7, G7, F7, C7, C7],
)

# A plain diatonic hymn: quarter notes, I-IV-V-I, no syncopation, no extensions (negative control)
_HYMN_V1 = ["e2 e2 f2 g2", "g2 f2 e2 d2", "c2 c2 d2 e2", "e3 d d4"] * 2 + [
    "d2 d2 e2 c2", "d2 e/2f/2e/2d/2 e2 c2", "d2 e/2f/2e/2f/2 e2 d2", "c2 d2 G4"]
_HYMN_V2 = ["[C,E,G,]8", "[G,,B,,D,]8", "[C,E,G,]4 [F,A,C]4", "[G,,B,,D,]8"] * 2 + [
    "[G,,B,,D,]8", "[C,E,G,]8", "[F,A,C]4 [G,,B,,D,]4", "[C,E,G,]8"]
HYMN = abc("4/4", "C", _HYMN_V1, _HYMN_V2)

# 32-bar AABA song: A in C, bridge (B) in F
_A1 = ["e2 g2 c'2 g2", "a2 g2 e2 c2", "d2 f2 a2 f2", "g4 d4", "e2 g2 c'2 g2", "a2 g2 e2 c2", "d2 B2 G2 B2", "c8"]
_A2 = ["[C,E,G,]8", "[A,,C,E,]8", "[D,F,A,]8", "[G,,B,,D,F,]8", "[C,E,G,]8", "[A,,C,E,]8", "[G,,B,,D,F,]8",
       "[C,E,G,]8"]
_B1 = ["f2 a2 c'2 a2", "_b2 a2 g2 f2", "g2 _b2 d'2 _b2", "a4 f4", "f2 a2 c'2 a2", "d'2 c'2 _b2 a2",
       "g2 =b2 d'2 f'2", "g8"]
_B2 = ["[F,A,C]8", "[_B,,D,F,]8", "[C,E,G,_B,]8", "[F,A,C]8", "[F,A,C]8", "[D,F,A,]8", "[G,,B,,D,F,]8",
       "[G,,B,,D,F,]8"]
AABA = abc("4/4", "C", _A1 + _A1 + _B1 + _A1, _A2 + _A2 + _B2 + _A2)

# Riff: one-bar cell repeated 8 times over changing harmony
RIFF = abc("4/4", "C", ["G2 _B2 c2 _B2"] * 8, [C7, C7, F7, F7, C7, C7, G7, C7])

# Call and response: varied 2-bar calls answered by the same 2-bar response
_CALLS = [["c2 d2 e2 g2", "a4 g4"], ["e2 g2 a2 c'2", "d'4 c'4"], ["g2 a2 g2 e2", "d4 c4"]]
_RESP = ["z4 C2 E2", "G8"]
CALL_RESPONSE = abc("4/4", "C", [b for c in _CALLS for b in c + _RESP], ["[C,E,G,]8"] * 12)

# Tritone substitution: Dm7 | G7 | C | C | Dm7 | Db7 (spelled Db F Ab Cb) | C | C
TRITONE_SUB = abc(
    "4/4", "C",
    ["f4 a4", "g4 f4", "e8", "e8", "f4 a4", "f4 _a4", "g8", "c8"],
    ["[D,F,A,C]8", "[G,,B,,D,F,]8", "[C,E,G,]8", "[C,E,G,]8", "[D,F,A,C]8", "[_D,F,_A,_C]8", "[C,E,G,]8",
     "[C,E,G,]8"],
)

# German augmented sixth in C: C | Am | Ab-C-Eb-F# | G | G7 | C   (bVI+6 -> V; classical, not a tritone sub)
AUG6 = abc(
    "4/4", "C",
    ["e4 g4", "e4 c4", "c4 _e4", "d8", "d4 f4", "e8"],
    ["[C,E,G,]8", "[A,,C,E,]8", "[_A,,C,_E,^F,]8", "[G,,B,,D,G,]8", "[G,,B,,D,F,]8", "[C,E,G,]8"],
)

# Chain of dominants E7 A7 D7 G7 C
DOM_CHAIN = abc(
    "4/4", "C",
    ["^g4 b4", "^c'4 e'4", "^f4 a4", "b4 d'4", "c'8"],
    ["[E,^G,B,D]8", "[A,,^C,E,G,]8", "[D,^F,A,C]8", "[G,,B,,D,F,]8", "[C,E,G,]8"],
)

# Modernist fixture in 5/4: whole-tone melody over whole-tone chords, quartal chords, a 12-tone row
MODERN = abc(
    "5/4", "C",
    [
        # bars 3-4 open with the prime row of Schoenberg's Suite Op. 25 (E F G Db Gb Eb Ab D B C A Bb)
        "c2 d2 e2 ^f2 ^g2", "^a2 ^g2 ^f2 e2 d2", "e f g _d _g _e _a =d B c", "A _B c2 d2 e2 ^f2",
        "c2 f2 _b2 _e'2 c2", "c2 d2 e2 ^f2 ^g2",
    ],
    [
        "[C,E,^G,]10", "[D,^F,^A,]10", "[C,F,_B,_E]10", "[C,F,_B,_E]10", "[C,F,_B,_E]10", "[C,E,^G,]10",
    ],
)

# Hornpipe-style dotted rhythms (pre-1910 written long-short; the H1 confound)
HORNPIPE = abc(
    "4/4", "G",
    ["G3/2A/2 B3/2c/2 d3/2e/2 d3/2B/2", "c3/2A/2 B3/2G/2 A3/2F/2 G2"] * 4,
    ["[G,B,D]8", "[D,F,A,]4 [G,B,D]4"] * 4,
)

# Ragtime-like untied syncopation (16th-8th-16th inside each beat), 2/4
RAG_UNTIED = abc(
    "2/4", "C",
    ["c/2e c/2 g/2e g/2", "e/2g e/2 c'/2g c'/2", "d/2f d/2 a/2f a/2", "g4"] * 2,
    ["C,2 [E,G,]2", "C,2 [E,G,]2", "G,,2 [D,F,B,]2", "C,2 [E,G,]2"] * 2,
)

# Tied syncopation (Volk & de Haas Fig. 1 d/e): the middle 8th of 16th-8th-16th crosses beat 2 (bars 1, 4) or the
# barline (bars 2-3), 2/4
RAG_TIED = abc(
    "2/4", "C",
    ["c c/2e c/2 g", "c2 e c/2 g/2-", "g/2 c/2 e c2", "d d/2f d/2 a"] * 2,
    ["C,2 [E,G,]2", "C,2 [E,G,]2", "G,,2 [D,F,B,]2", "G,,2 [D,F,B,]2"] * 2,
)

ALL = {
    "blues12": BLUES_12, "hymn": HYMN, "aaba": AABA, "riff": RIFF, "call_response": CALL_RESPONSE,
    "tritone_sub": TRITONE_SUB, "aug6": AUG6, "dom_chain": DOM_CHAIN, "modern": MODERN, "hornpipe": HORNPIPE,
    "rag_untied": RAG_UNTIED, "rag_tied": RAG_TIED,
}
