"""Processed recordings (scripts/processed.tsv): which source ids are processed, and the one short tag per method the page
shows where such a recording plays (director 2026-11-28: processing shown where the music plays, as the stand-ins are).

The tag matches the processing note in the source's SOURCES title (sources.py): a low-pass alone is "surface noise
filtered", a low-pass with the presence lift "surface noise filtered, voice lifted", the denoiser "noise-reduced",
the denoiser then a low-pass (static A/B page 3) "noise-reduced and filtered".
RX is what a longer sentence in a credit must say for the same method (scripts/check-proctag.py, Q-PROCTAG)."""
import os
import re
from functools import lru_cache
from pathlib import Path

from .i18n import T

LANG = os.environ.get("COURSE_LANG", "en")   # the language tag_text and lead write by default
COURSE = Path(__file__).resolve().parent.parent.parent
LIST = COURSE / "scripts" / "processed.tsv"

RX = {
    "surface noise filtered": re.compile(r"surface noise\b.{0,40}\bfiltered", re.I),
    "surface noise filtered, voice lifted": re.compile(r"surface noise\b.{0,40}\bfiltered.{0,60}\bvoice\b.{0,30}\blifted", re.I),
    "noise-reduced": re.compile(r"noise[- ]reduc|surface noise reduced|denois", re.I),
    "noise-reduced and filtered": re.compile(r"(noise[- ]reduc|surface noise reduced|denois).{0,160}\bfiltered", re.I),
}

# the same, for a Spanish credit (i18n-es: "Para este curso, el ruido de superficie se reduce con un eliminador de ruido
# neuronal ... y lo que queda por encima de 3,3 kHz se filtra"; "se filtró el ruido de superficie ... y se realzó ... la voz")
_F = r"(filtr\w*.{0,80}ruido de superficie|ruido de superficie.{0,80}filtr)"
_R = r"(ruido.{0,80}reduc|eliminador de ruido)"
RX_ES = {
    "surface noise filtered": re.compile(_F, re.I),
    "surface noise filtered, voice lifted": re.compile(_F + r".{0,120}(realz\w*.{0,60}voz|voz.{0,60}realz)", re.I),
    "noise-reduced": re.compile(_R, re.I),
    "noise-reduced and filtered": re.compile(_R + r".{0,200}filtr", re.I),
}
RXS = {"en": RX, "es": RX_ES}

@lru_cache(maxsize=None)
def table():
    """{processed id: (original id, method)}"""
    out = {}
    for line in (LIST.read_text(encoding="utf-8").splitlines() if LIST.exists() else []):
        if line.strip() and not line.startswith("#"):
            f = line.split("\t")
            out[f[0]] = (f[1], f[2])
    return out


def tag(source):
    """The short tag for a processed source id, or None for a source played as it is."""
    row = table().get(source or "")
    if not row:
        return None
    steps = {s.split(" ", 1)[0] for s in row[1].split("; ")}
    if "moliner" in steps:
        return "noise-reduced and filtered" if "lowpass" in steps else "noise-reduced"
    return "surface noise filtered, voice lifted" if "peak" in steps else "surface noise filtered"


TAG_KEYS = {"surface noise filtered": "tags.surface_noise_filtered",
            "surface noise filtered, voice lifted": "tags.surface_noise_filtered_voice_lifted",
            "noise-reduced": "tags.noise_reduced", "noise-reduced and filtered": "tags.noise_reduced_and_filtered"}


def tag_text(source, lang=None):
    """The tag as the page shows it, in lang (default: $COURSE_LANG); tag() stays the English key Q-PROCTAG checks."""
    t = tag(source)
    return T(TAG_KEYS[t], lang or LANG) if t else None


def lead(source, label, lang=None):
    """label with the tag in front ("Surface noise filtered: Herbert L. Clarke, 1909"), or label as it is."""
    t = tag_text(source, lang)
    return T("tags.lead", lang or LANG, Tag=f"{t[0].upper()}{t[1:]}", label=label) if t else label
