"""v2-only humdrum/kern sources (reports/v2/FRAME.md (a3); decisions in reports/v2/frame/a3_kern/decisions.csv).

v1.4.2's registry (mtdata.kern.KERN_SOURCES) is not changed: v1.4.2 works keep their records. The repositories fetched
for v2 are registered here and run through the unchanged v1.4.2 kern rules (mtdata.build_scores.kern_rows and
mtdata.kern.date_kern), plus two v2 rules for records new in v2, both exclusion-only:
  * arrangement screen (PREREGISTRATION v2 section 2 "Dating: as v1.4.2 ... arrangement screen"): a file that credits an
    arranger (`!!!LAR`) is an arrangement; it is excluded unless the arrangement's own publication is dated (no new
    file carries such a date, so every credited arrangement is excluded);
  * A4 class (FRAME A4): a work by a composer born <= 1895 who died after 1909 is admitted only with a first
    publication <= 1909 on primary or catalogue-level evidence (reports/v2/a4/final.csv, final == admit); its year is
    that first publication.
Licences: the repository LICENSE file where there is one; otherwise none is stated and the encoding is research-only,
as for the v1.4.2 repositories of the same accounts.
"""
from __future__ import annotations

import csv
import os
import re

from .kern import KernSource, UNSTATED

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(DATA, "raw", "github")
A4_FINAL = os.path.join(DATA, "reports", "v2", "a4", "final.csv")
NCSA = "CC BY-NC-SA 4.0 (repo LICENSE)"
NC = "CC BY-NC 4.0 (repo LICENSE)"

KERN_SOURCES_V2: dict[str, KernSource] = {s.repo: s for s in [
    KernSource("benory__AMS-Institute-Scores", NC, "nc"),
    KernSource("benory__Rossi-scores", UNSTATED, "research_only"),
    KernSource("craigsapp__chopin-humdrum-nifc", UNSTATED, "research_only"),
    KernSource("craigsapp__chopin-mazurka24-2", UNSTATED, "research_only"),
    KernSource("craigsapp__creighton-nova-scotia", UNSTATED, "research_only",
               note="Creighton field collection (published 1932); dated by the v1.4.2 rules"),
    KernSource("craigsapp__densmore-teton-sioux", "CC BY-NC-SA 4.0 (repo LICENSE.txt)", "nc",
               note="Densmore, Teton Sioux Music (BAE Bulletin 61, 1918)"),
    KernSource("craigsapp__knuth-fantasia-apocalyptica", UNSTATED, "research_only",
               note="composed 2012-2017; undated under the rules"),
    KernSource("craigsapp__lassus-geistliche-psalmen", UNSTATED, "research_only"),
    KernSource("craigsapp__performance-scores", UNSTATED, "research_only"),
    KernSource("craigsapp__performances", UNSTATED, "research_only"),
    KernSource("craigsapp__scriabin", UNSTATED, "research_only"),
    KernSource("craigsapp__vivaldi-op6", UNSTATED, "research_only"),
    KernSource("humdrum-tools__bach-wtc-fugues", UNSTATED, "research_only"),
    KernSource("humdrum-tools__barbershop", UNSTATED, "research_only",
               note="barbershop arrangements (every file credits an arranger)"),
    KernSource("pl-wnifc__mikolaj-gomolka-psalms", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__chaminade-album-des-enfants", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__corelli-trio-sonatas", NCSA, "nc"),
    KernSource("WolfgangDrescher__debussy-childrens-corner", NCSA, "nc"),
    KernSource("WolfgangDrescher__faure-dolly-suite", NCSA, "nc"),
    KernSource("WolfgangDrescher__gonzaga-dances", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__hensel-chorlieder", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__kittel-24-chorales", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__lassus-bicinia", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__lassus-bicinium-project", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__lassus-tricinium-project", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__mendelssohn-choral-works", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__schiorring-choral-bog", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__schubert-dances", UNSTATED, "research_only"),
    KernSource("WolfgangDrescher__schumann-album-fuer-die-jugend", NCSA, "nc"),
    KernSource("WolfgangDrescher__schumann-kinderszenen", NCSA, "nc"),
    KernSource("WolfgangDrescher__tchaikovsky-childrens-album", NCSA, "nc"),
    KernSource("WolfgangDrescher__tchaikovsky-the-seasons", NCSA, "nc"),
]}

# stated format skips (FRAME (a3): "skipped only for a stated date, licence or format reason")
SKIPPED_V2 = {
    "WolfgangDrescher__chorale-project-v1": "format: phrase/segment fragments of the Bach 370 chorales (an on-disk "
                                            "repository, craigsapp/bach-370-chorales), not whole works",
    "WolfgangDrescher__chorale-project": "format: test fixtures (copies of the Bach 370 chorales), not whole works",
}

_LAR = re.compile(r"^!!!LAR[^:]*:\s*(.+)$", re.M)


def _iter(raw_github: str):
    for repo in sorted(os.listdir(raw_github)):
        if repo not in KERN_SOURCES_V2:
            continue
        base = os.path.join(raw_github, repo)
        for dp, _dn, fn in os.walk(base, followlinks=True):
            for f in sorted(fn):
                if f.endswith((".krn", ".kern")):
                    full = os.path.join(dp, f)
                    yield KERN_SOURCES_V2[repo], os.path.relpath(full, base), full


def a4_admits() -> dict[str, dict]:
    """kern A4 rows by 'repo/rel' path -> final.csv row (final == admit)."""
    if not os.path.exists(A4_FINAL):
        return {}
    return {r["mxl"]: r for r in csv.DictReader(open(A4_FINAL, encoding="utf-8"))
            if not r["mxl"].startswith("./mxl") and r["final"] == "admit"}



def _drop_collection_agn(rows: list[dict]) -> None:
    """Director 2026-11-24 (eval pre-draw tag check finding 3): a Humdrum !!!AGN value shared by every file of a
    repository is collection metadata, not evidence about the work (WolfgangDrescher/mendelssohn-choral-works has
    "AGN: Choral" on all 28 part-songs; schubert-dances has "Walzer" on German dances too). For such repositories the
    vocabulary tags are recomputed from the work and collection titles (all language variants) without AGN, so a
    collection AGN keeps its tag only where a title names the genre (Schiorring "Choral-Bog" stays chorale); other
    tags are kept."""
    from collections import defaultdict

    from .build_scores import first, read_refs
    from .tags import VOCAB, tag
    by_src: dict[str, list] = defaultdict(list)
    for r in rows:
        refs, comments = read_refs(os.path.join(DATA, r["source_path"]))
        by_src[r["source"]].append((r, refs, comments))
    for src, items in by_src.items():
        agns = {tuple(refs.get("AGN", [])) for _, refs, _ in items}
        if len(agns) != 1 or not next(iter(agns)):
            continue
        for r, refs, comments in items:
            title = first(refs, "OTL", "OTL@@DE", "OTL@EN", "OTP") or (comments[0] if comments else "")
            # every language variant of the work and collection titles (OTL@@LA, OPR@@DA "Choral-Bog" ...): a
            # collection AGN keeps its tag only where a title of the work or of its collection names the genre
            texts = [title] + [v for k, vs in refs.items() if re.match(r"(?:OTL|OTP|OMD|OPR|GCO)(?:@|$)", k) for v in vs]
            new = set(tag(texts, source=src.replace("/", "__"), composer=r.get("composer")))
            old = set(r["tags"])
            r["tags"] = sorted((old - set(VOCAB)) | (new & set(VOCAB)) | (new - set(VOCAB) - {"proto_blues"}) |
                               (old & {"proto_blues"}))
            if old != set(r["tags"]):
                r["tags_collection_agn_dropped"] = " ".join(next(iter(agns)))

_OTL_ANY = re.compile(r"^!!!OTL(?:@@?[A-Za-z]{2,3})?:\s*(.+)$", re.M)  # not OTL-incipit


def kern_rows_v2(raw_github: str = RAW) -> list[dict]:
    """Rows for the v2-only kern repositories, through the unchanged v1.4.2 kern_rows (its file iterator swapped for
    the v2 registry), then the v2 arrangement screen and the A4 admits."""
    from . import build_scores as B
    orig = B.iter_kern_files
    B.iter_kern_files = _iter
    try:
        rows = B.kern_rows(raw_github)
    finally:
        B.iter_kern_files = orig
    a4 = a4_admits()
    _drop_collection_agn(rows)
    for r in rows:
        r["kern_v2"] = True
        rel = os.path.relpath(os.path.join(DATA, r["source_path"]), raw_github)
        text = open(os.path.join(DATA, r["source_path"]), encoding="utf-8", errors="replace").read()
        r["_date_text"] = " ".join(re.findall(r"^!!!(?:ODT|PDT)[^:]*:\s*(.+)$", text, re.M))
        if not (r.get("title") or "").strip():
            # director 2026-11-24 (audit B3): v1.4.2's lookup reads OTL / OTL@@DE / OTL@EN / OTP only, so files titled
            # in another language (OTL@@LA, OTL@@DA) had no title and missed the title-key clustering input
            otl = _OTL_ANY.search(text)
            if otl:
                r["title"] = otl.group(1).strip()
                r["title_from"] = "OTL fallback"
        lar = _LAR.search(text)
        if lar:
            r["role"], r["date_reason"] = "exclude", f"arrangement (arranger credited: {lar.group(1).strip()[:60]}; " \
                                                     "the arrangement itself is not dated)"
            continue
        if rel in a4:
            f = a4[rel]
            from .v2_rules import latest_pub_year
            y = latest_pub_year(f["first_pub_year"])
            r["year"], r["first_pub_year"] = y, y
            r["year_source"] = f"A4 first publication ({f['evidence_type']}): {f['source_url']}"
            r["date_reason"] = ""
            r["a4_evidence"] = f["evidence_type"]
    return rows
