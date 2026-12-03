"""Write fixtures/toy_corpus.jsonl: a tiny corpus for unit tests and the end-to-end smoke run. NOT training data.

Score records: well-known pre-1850 melodies (public domain), transcribed from memory into the canonical
interleaved ABC of docs/ARCHITECTURE.md (header X M L Q K V only, one bar per line, voices as [V:n]). Two short
two-voice pieces are simple exercises written for this fixture. Text records are plain sentences about scales and
keys written for this fixture (2026), marked year 1900 only so the experiment guard accepts them; they carry no
historical claim and use no post-1909 musical vocabulary.

Run: python fixtures/toy_corpus.py   (rewrites fixtures/toy_corpus.jsonl next to this file)
"""

import json
from pathlib import Path

H = "X:1\nM:{m}\nL:{l}\nQ:1/4=100\nK:{k}\nV:1\n"
H2 = "X:1\nM:{m}\nL:{l}\nQ:1/4=90\nK:{k}\nV:1\nV:2\n"


def mono(m, l, k, bars):
    return H.format(m=m, l=l, k=k) + "".join(f"[V:1] {b} |\n" for b in bars)


def duo(m, l, k, pairs):
    return H2.format(m=m, l=l, k=k) + "".join(f"[V:1] {a} | [V:2] {b} |\n" for a, b in pairs)


TUNES = [
    # (id, year, source note, abc)
    ("toy:ah-vous-dirai-je", 1761, "French air, first printed 1761", mono("2/4", "1/8", "C", [
        "C2 C2", "G2 G2", "A2 A2", "G4", "F2 F2", "E2 E2", "D2 D2", "C4",
        "G2 G2", "F2 F2", "E2 E2", "D4", "G2 G2", "F2 F2", "E2 E2", "D4",
        "C2 C2", "G2 G2", "A2 A2", "G4", "F2 F2", "E2 E2", "D2 D2", "C4"])),
    ("toy:frere-jacques", 1780, "French round, 18th century", mono("4/4", "1/4", "F", [
        "F G A F", "F G A F", "A B c2", "A B c2",
        "c/d/c/B/ A F", "c/d/c/B/ A F", "F C F2", "F C F2"])),
    ("toy:yankee-doodle", 1775, "American air, 18th century", mono("2/4", "1/8", "G", [
        "GGAB", "GBA D", "GGAB", "G2 F2", "GGAB", "cBAG", "FDEF", "G2 G2",
        "E>FED", "EFG2", "D>EDC", "B,2 D2", "E>FED", "EFGE", "DGFA", "G2 G2"])),
    ("toy:ode-an-die-freude", 1824, "Beethoven, Symphony No. 9 (1824), theme", mono("4/4", "1/4", "D", [
        "F F G A", "A G F E", "D D E F", "F3/2 E/ E2",
        "F F G A", "A G F E", "D D E F", "E3/2 D/ D2",
        "E E F D", "E F/G/ F D", "E F/G/ F E", "D E A,2",
        "F F G A", "A G F E", "D D E F", "E3/2 D/ D2"])),
    ("toy:hot-cross-buns", 1798, "English street cry, printed 18th century", mono("4/4", "1/4", "C", [
        "E D C2", "E D C2", "C/C/C/C/ D/D/D/D/", "E D C2"])),
    ("toy:london-bridge", 1744, "English rhyme tune, 18th century", mono("4/4", "1/4", "C", [
        "G3/2 A/ G F", "E F G2", "D E F2", "E F G2",
        "G3/2 A/ G F", "E F G2", "D2 G2", "E C2 z"])),
    ("toy:mary-lamb", 1830, "American nursery tune, 1830s", mono("4/4", "1/4", "C", [
        "E D C D", "E E E2", "D D D2", "E G G2",
        "E D C D", "E E E E", "D D E D", "C4"])),
    ("toy:exercise-contrary", 1900, "two-voice scale exercise written for this fixture", duo("4/4", "1/4", "C", [
        ("C D E F", "c B A G"), ("G A B c", "F E D C"), ("c B A G", "C D E F"), ("F E D C", "G A B c"),
        ("E2 G2", "c2 G2"), ("F2 D2", "A2 B2"), ("E2 D2", "c2 B2"), ("C4", "c4")])),
    ("toy:exercise-thirds", 1900, "two-voice thirds exercise written for this fixture", duo("3/4", "1/4", "G", [
        ("B c d", "G A B"), ("e d c", "c B A"), ("B A G", "G F D"), ("A3", "F3"),
        ("B c d", "G A B"), ("e f g", "c d e"), ("d c A", "B A F"), ("G3", "G,3")])),
]

TEXTS = [
    "The major scale is formed of seven tones, with half steps between the third and fourth and between the "
    "seventh and eighth degrees. Every major key has a relative minor whose tonic lies a minor third below.",
    "A melody moves either by step or by leap. Good voice leading prefers steps, and a large leap is usually "
    "followed by motion in the opposite direction. Parallel fifths and octaves between two voices are avoided.",
    "In common time each bar holds four quarter notes. A dot after a note adds half of its value. A march in "
    "two-four time is counted in two strong beats, and the trio often moves to the key of the subdominant.",
]


def records():
    for rid, year, note, abc in TUNES:
        yield {"id": rid, "source": "fixture", "source_path": None, "composer": None, "composer_birth": None,
               "composer_death": None, "year": year, "year_source": note, "first_pub_year": None,
               "license": "public domain", "tags": ["fixture"], "experiments": ["main1909"],
               "abc": abc}
    for i, text in enumerate(TEXTS):
        yield {"id": f"toy:text{i}", "source": "fixture", "year": 1900,
               "year_source": "fixture text written 2026 for tests; not historical", "license": "CC0",
               "kind": "music_prose", "experiments": ["main1909"], "text": text}


if __name__ == "__main__":
    out = Path(__file__).with_suffix(".jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for r in records():
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {out}")
