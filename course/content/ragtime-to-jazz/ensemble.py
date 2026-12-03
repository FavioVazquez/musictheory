"""The explorer's ensemble for chapter 11: the twelve-bar blues in B-flat written for the course (course/src/course/band.py,
which also holds the parts' helpers). The interface is the one in content/SCHEMA.md."""
from course import band

TEMPO = band.TEMPO
BARS = band.BARS
BEATS_PER_BAR = 4
CHORDS = band.CHORDS
SWING = 0.08          # off-beat eighths land this many beats late, as rendered


def parts():
    return {name: p["part"]() for name, p in band.PARTS.items()}
