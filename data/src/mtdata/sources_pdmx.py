"""PDMX v9 (Zenodo 15571083, CC BY 4.0; MuseScore user scores) -- v1.1: an explicit whitelist only.

Every admitted score is listed below by its PDMX mxl path with the work's year and the evidence for it, chosen by
hand from the deduplicated, no-licence-conflict subset (n_tracks <= 4) for the eval lane's empty ingredient
categories. Arrangements (guitar/chiptune/"arranged by"/piano-roll/theme-and-variations by others) were left out.
Chord symbols, lyrics and all text are dropped by the canonicalizer. Bulk PDMX filtering is v2.
"""

from __future__ import annotations

import os
import re
import tarfile
import zipfile

DATA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TAR = os.path.join(DATA, "raw", "zenodo", "pdmx_v9", "mxl.tar.gz")
OUT = os.path.join(DATA, "raw", "zenodo", "pdmx_v9", "selected")

PUB = "publication year of the first edition"
# mxl path (as in PDMX.csv) -> (composer, birth, death, title, year, year_source, first_pub_year, tags)
WHITELIST = {
    # ragtime (main1909 only: rag excludes calib1890)
    "./mxl/1/27/QmbJXNcUfabd1RNA4zq9VbxhLEUkgdJxTAzjZMPugdho5X.mxl": ("Joplin, Scott", 1868, 1917, "The Entertainer", 1902, PUB, 1902, ["rag"]),
    "./mxl/9/11/QmRbzKhmjYeoxdEVnMKNZhWUYntbdvKNR1jnx8ctmTUtj8.mxl": ("Joplin, Scott", 1868, 1917, "The Entertainer", 1902, PUB, 1902, ["rag"]),
    "./mxl/14/50/QmWwP1t1Z9Vcz7MxyysvAZcZeF95jtxLL3Ztu6QMgL2EDF.mxl": ("Joplin, Scott", 1868, 1917, "Maple Leaf Rag", 1899, PUB, 1899, ["rag"]),
    "./mxl/7/35/QmPofJKXBYyLeFkgBJGG5uDk1pKw2xkfZSnLi7mBGrCQay.mxl": ("Joplin, Scott", 1868, 1917, "Maple Leaf Rag", 1899, PUB, 1899, ["rag"]),
    "./mxl/10/13/QmSccT9YmWqoJ6HFjVRnHfyFwC3fNso59ukB2P2RmH2g9r.mxl": ("Joplin, Scott", 1868, 1917, "Weeping Willow", 1903, PUB, 1903, ["rag"]),
    "./mxl/5/29/QmfKRi7kV739GSpACKLUA7vNx9QY82Z42mtANDwUajvsip.mxl": ("Joplin, Scott", 1868, 1917, "Solace", 1909, PUB, 1909, ["rag", "habanera"]),
    "./mxl/12/30/QmUL5FoZ2Zg4oU4EyzEuMA141jEmeDt3unxLUQLaSxuker.mxl": ("Botsford, George", 1874, 1949, "Black and White Rag", 1908, PUB, 1908, ["rag"]),
    # cakewalk (main1909 only)
    "./mxl/10/13/QmScHzTHJGxJ2ifd6WBM6UJMX3t8P3CcHU4AnH3iaEhxkZ.mxl": ("Mills, Kerry", 1869, 1948, "At a Georgia Camp Meeting", 1897, PUB, 1897, ["cakewalk"]),
    "./mxl/11/16/QmTDDEyusnxSqpskTxEWz8zLSgBHZ6A1XRshJ7xLiA4qb7.mxl": ("Mills, Kerry", 1869, 1948, "Whistling Rufus", 1899, PUB, 1899, ["cakewalk"]),
    # habanera / danza
    "./mxl/1/27/QmbJ6KayTQEQ8tiiYdqnoFadwTTN4nJ5KKeNVHwiDtb7wJ.mxl": ("Bizet, Georges", 1838, 1875, "Habanera (Carmen)", 1875, PUB + " (Carmen vocal score)", 1875, ["habanera"]),
    "./mxl/8/15/QmQd4n4XbeNEBmEjEQYyJdZTNr1qBXs5kcfFvtw73LuxrK.mxl": ("Bizet, Georges", 1838, 1875, "Habanera (Carmen)", 1875, PUB + " (Carmen vocal score)", 1875, ["habanera"]),
    "./mxl/2/21/Qmcgs76azinB9yQhdDYdtxANyCGnNRoztYusifLBEC9rjr.mxl": ("Iradier, Sebastian", 1809, 1865, "La Paloma", 1865, "composer_death_upper_bound", None, ["habanera"]),
    "./mxl/13/29/QmVK7jVWyWV4a38YTXf7G87kGukwrxwtD5PmjTw4rPdYyu.mxl": ("Iradier, Sebastian", 1809, 1865, "La Paloma", 1865, "composer_death_upper_bound", None, ["habanera"]),
    "./mxl/4/15/Qmed1VTFgj2tuPmyAY4innVceBRXycchJQgF55gzQzgb2z.mxl": ("Cervantes, Ignacio", 1847, 1905, "Los tres golpes (Danzas cubanas)", 1898, PUB + " (12 Danzas, Lyon & Healy 1898)", 1898, ["danza", "edition_unknown"]),
    # Gottschalk (Creole/Caribbean pianist-composer)
    "./mxl/1/6/Qmb72dkFsqp5K7sn47ZNgdE1QCRbFMUe7vfF3YQjpUUWfh.mxl": ("Gottschalk, Louis Moreau", 1829, 1869, "Grande fantaisie triomphale sur l'hymne national bresilien", 1872, PUB + " (Schott, Mainz 1872)", 1872, []),
    "./mxl/7/47/QmPUd3C47aLcsHZuWqjZXaNZBhL3K46zwxYTdAhuCcA984.mxl": ("Gottschalk, Louis Moreau", 1829, 1869, "The Battle Cry of Freedom", 1865, PUB + " (Root & Cady, Chicago 1865)", 1865, []),
    # Stephen Foster (d. 1864): minstrel and parlour songs
    "./mxl/2/46/Qmcuuw77GUY8Q4wFsyJqHJbQXngVpWc7JJJ87Q2JTdtsLZ.mxl": ("Foster, Stephen Collins", 1826, 1864, "Angelina Baker", 1850, PUB + " (fact-checked 2026-11-21)", 1850, ["minstrel_song"]),
    "./mxl/8/29/QmQKZbFwLo2GP4fLpJqy6gG54sgRWyBXx8t32ShGktCJse.mxl": ("Foster, Stephen Collins", 1826, 1864, "Angelina Baker", 1850, PUB + " (fact-checked 2026-11-21)", 1850, ["minstrel_song"]),
    "./mxl/2/50/QmcwPVm6PRwTJ8TTQimVKzq3TePX7mXcrmttFicnuitFkR.mxl": ("Foster, Stephen Collins", 1826, 1864, "Ring de Banjo", 1851, PUB + " (fact-checked 2026-11-21)", 1851, ["minstrel_song"]),
    "./mxl/14/30/QmWLHK8r2ELKgatkv7Ugwtx8BBT5PwDdVUJbPfCSQQT7ev.mxl": ("Foster, Stephen Collins", 1826, 1864, "Nelly Bly", 1850, PUB + " (fact-checked 2026-11-21)", 1850, ["minstrel_song"]),
    "./mxl/16/30/QmYLH7Rmfn6WfuM4VNWJQgWkgk356mh4Kj6hKxQ7GzDxBp.mxl": ("Foster, Stephen Collins", 1826, 1864, "Nelly Bly", 1850, PUB + " (fact-checked 2026-11-21)", 1850, ["minstrel_song"]),
    "./mxl/14/10/QmWAoKGp1Jm8k2vBgbWGzA2Vf7sqZXAgGdxPBo1sMS3721.mxl": ("Foster, Stephen Collins", 1826, 1864, "My Old Kentucky Home", 1853, PUB + " (fact-checked 2026-11-21)", 1853, ["minstrel_song"]),
    "./mxl/17/16/QmZDvNAJkFjhnzacpkfMNr4uasKwpca1jdpSMvEZ5HrZyw.mxl": ("Foster, Stephen Collins", 1826, 1864, "My Old Kentucky Home", 1853, PUB + " (fact-checked 2026-11-21)", 1853, ["minstrel_song"]),
    "./mxl/14/55/QmWY8qwejrP1LFbKn5yFXZAyCX3abvncsjQJxLCcaeekTt.mxl": ("Foster, Stephen Collins", 1826, 1864, "Oh! Susanna", 1848, PUB + " (fact-checked 2026-11-21)", 1848, ["minstrel_song"]),
    "./mxl/3/43/QmdSdXPCpYDpXmHqsryBBtNZo2aV3cQaQf1TJG7ojrPZqd.mxl": ("Foster, Stephen Collins", 1826, 1864, "Old Folks at Home", 1851, PUB + " (fact-checked 2026-11-21)", 1851, ["minstrel_song"]),
    "./mxl/6/15/QmNdUJkmsKgAiDeLqbedhgXWTdYMLfEQSACapBdkSEnSe7.mxl": ("Foster, Stephen Collins", 1826, 1864, "Old Folks at Home", 1851, PUB + " (fact-checked 2026-11-21)", 1851, ["minstrel_song"]),
    "./mxl/3/16/QmdDiCHuvDXE7YWDuaKap2dDc2Bn2pGdkyGzAqTJs9YTYy.mxl": ("Foster, Stephen Collins", 1826, 1864, "Old Black Joe", 1860, PUB + " (fact-checked 2026-11-21)", 1860, ["minstrel_song"]),
    "./mxl/13/30/QmVL2gLovnsPxRpg7fvs5ZTUZJXSsvABuJ1rngw2vq66gk.mxl": ("Foster, Stephen Collins", 1826, 1864, "Massa's in de Cold Ground", 1852, PUB + " (fact-checked 2026-11-21)", 1852, ["minstrel_song"]),
    "./mxl/9/23/QmRhthvBJxY2b9zAXWP7wZ1PvTbMVFKg71s2QAHRiU4rc4.mxl": ("Foster, Stephen Collins", 1826, 1864, "Camptown Races", 1850, PUB + " (fact-checked 2026-11-21)", 1850, ["minstrel_song"]),
    "./mxl/10/11/QmSbw9DZg6D4zc97k6QKry63k2acMfQtqwygytn5QFKYrz.mxl": ("Foster, Stephen Collins", 1826, 1864, "Hard Times Come Again No More", 1855, PUB + " (fact-checked 2026-11-21)", 1855, ["parlour_song"]),
    "./mxl/10/44/QmStw8un99qkuiEuoC6SyMh1GShEG1qQqosSBpbQXHAFiQ.mxl": ("Foster, Stephen Collins", 1826, 1864, "Come Where My Love Lies Dreaming", 1855, PUB + " (fact-checked 2026-11-21)", 1855, ["parlour_song"]),
    "./mxl/0/3/Qma4kDdpzMu8ZeZnCMgHsv9VBvamBW8oLjbVGQnWTuKpMs.mxl": ("Foster, Stephen Collins", 1826, 1864, "Gentle Annie", 1856, PUB + " (fact-checked 2026-11-21)", 1856, ["parlour_song"]),
}


def extract() -> None:
    os.makedirs(OUT, exist_ok=True)
    want = {p.lstrip("./"): p for p in WHITELIST if not os.path.exists(os.path.join(OUT, os.path.basename(p)))}
    if not want:
        return
    with tarfile.open(TAR, "r:gz") as tf:
        for m in tf:
            name = m.name.split("PDMX/", 1)[-1].lstrip("./")
            if name in want and m.isfile():
                with tf.extractfile(m) as src, open(os.path.join(OUT, os.path.basename(name)), "wb") as dst:
                    dst.write(src.read())


_ARR = re.compile(rb"(?i)\barr\b|arr\.|arrang|transcri|\bversion\b|versi\xc3\xb3n|\bversion|versione|bearbeit|based on|\bfrom (?:the|\")|adapt|harmoni[sz]|"
                  rb"for (?:guitar|ukulele|band)|\bin [a-g](?:#|b| flat| sharp)? (?:major|minor) for\b|\bI\s+[A-G]maj|\bV\s+[A-G]7")


def screen(path: str) -> str | None:
    """Reject a PDMX score that is a modern lead sheet (any <harmony>) or credits an arrangement/transcription/
    adaptation (audit 2026-11-21: Solace 'From The Sting ... Arr.', Foster 'Arranged by', Tarrega transcription)."""
    with zipfile.ZipFile(path) as z:
        data = b"".join(z.read(n) for n in z.namelist() if n.endswith((".xml", ".musicxml"))
                        and not n.startswith("META-INF"))
    if b"<harmony" in data:
        return "modern lead sheet (chord symbols)"
    texts = b" ".join(re.findall(rb"<(?:credit-words|words|work-title|movement-title|rights)[^>]*>([^<]*)<", data))
    if _ARR.search(texts):
        return "credits an arrangement/transcription: " + texts[:120].decode("utf-8", "replace")
    return None


def pdmx_rows() -> list[dict]:
    if not os.path.exists(TAR):
        return []
    extract()
    rows = []
    for p, (comp, b, d, title, year, ysrc, pub, tags) in WHITELIST.items():
        f = os.path.join(OUT, os.path.basename(p))
        if not os.path.exists(f):
            continue
        rej = screen(f)
        rows.append({
            "id": f"pdmx:{os.path.basename(p)[:-4]}", "source": "pdmx-v9 (zenodo 15571083)",
            "source_path": os.path.relpath(f, DATA), "format": "musicxml", "title": title, "composer": comp,
            "composer_birth": b, "composer_death": d, "year": year,
            "year_source": ysrc if ysrc == "composer_death_upper_bound" else f"curated: {ysrc}",
            "first_pub_year": pub, "edition": "MuseScore user score (PDMX)", "edition_year": None,
            "license": "CC BY 4.0 (PDMX dataset; score marked public domain/CC0)", "license_class": "open",
            "role": "exclude" if rej else "train", "tags": list(tags), "date_reason": rej or "",
            "editorial_sigs": [],
        })
    return rows


# training addition found while searching references
WHITELIST["./mxl/7/3/QmP459Gg8em3qE6QpfaoCogABdTCaPp16WSM2ZP41nUu4o.mxl"] = (
    "Scott, James", 1885, 1938, "Frog Legs Rag", 1906, PUB, 1906, ["rag"])

# evaluation-only references 1912-1935 (eval_only/, never training). Years are the first-publication / copyright
# years as commonly documented; curated, not individually fact-checked (they can never reach training).
REF = "curated first-publication year (not fact-checked; evaluation only)"
REFERENCE_WHITELIST = {
    "./mxl/11/57/QmTZhLYDNvTcDy8Gekzw9yXEZzq1ARS1J5XX73nssC472n.mxl": ("Handy, W. C.", "The Memphis Blues", 1912, ["blues"]),
    "./mxl/12/1/QmU21fcimygQyyQt8jA3RgTgujBVfiqqffnPXmXsoztt6y.mxl": ("Handy, W. C.", "St. Louis Blues", 1914, ["blues"]),
    "./mxl/9/33/QmRn5HpZpdQkVXhqLygUaXQ9BSqw97iidUSddwDndWnTKC.mxl": ("Handy, W. C.", "St. Louis Blues", 1914, ["blues"]),
    "./mxl/9/55/QmRYdPZoJzXw4qkJs5hTCM5cZ33wQUbmwqHBf8gXpMPvfx.mxl": ("Handy, W. C.", "Yellow Dog Blues", 1914, ["blues"]),
    "./mxl/7/50/QmPwTjLQCR8fxN4eFaKywCUbYwmmwu29FizMECRdLYzDmQ.mxl": ("Handy, W. C.", "Hesitating Blues", 1915, ["blues"]),
    "./mxl/17/28/QmZkTYcfh1tfTpXQNpJnb3YupnMGdAxNcH53Xm9NYzA8tE.mxl": ("Handy, W. C.", "Ole Miss", 1916, ["rag"]),
    "./mxl/6/23/QmNhQfHNaHK6EM868G4CUsY5pybjXLszDP3dNn4TzcS5xh.mxl": ("Handy, W. C. & Chris Smith", "Long Gone", 1920, []),
    "./mxl/1/20/QmbF48Dqkw36z8Ahuns8L3WBpc1u8bWDFY4ZNT2yVY8zUM.mxl": ("Handy, W. C.", "Aunt Hagar's Blues", 1921, ["blues"]),
    "./mxl/3/54/Qmdy8ab56NWmGZfDpDxhZWMK9UvsdtJmRDesastEH9SR2a.mxl": ("Morton, Jelly Roll", "Jelly Roll Blues", 1915, ["blues"]),
    "./mxl/14/35/QmWohegFuroNH7V6R4GNNg2fSvQfrT31hYyEHLCQuX6afU.mxl": ("Morton, Jelly Roll", "The Pearls", 1923, []),
    "./mxl/12/52/QmUxWVHCkkJuUxqhKei7ZUEPuU1eaomiq2nBFCkgNj8a3d.mxl": ("Morton, Jelly Roll", "Black Bottom Stomp", 1926, ["stomp"]),
    "./mxl/17/53/QmZXXV6fF4T3Vzm6Tzw6feVKSKcgHgB4SMH3yayEum8yNK.mxl": ("Bowman, Euday L.", "12th Street Rag", 1914, ["rag"]),
    "./mxl/11/50/QmTweiRjwpiqZhaDuKLrPBLeAQX8yd7BHjCeCFx2jg7DRN.mxl": ("Bowman, Euday L.", "12th Street Rag", 1914, ["rag"]),
    "./mxl/15/18/QmXEVJupFPVUXPiLeLbGCqs4ansn9LzCuwJ5FEamh85iUE.mxl": ("Original Dixieland Jazz Band", "Tiger Rag", 1917, ["early_jazz"]),
    "./mxl/6/46/QmNuUoVirfoCCXKEsHyvT2JNczwEDp8vAuVdygoo25h7GQ.mxl": ("Original Dixieland Jazz Band", "At the Jazz Band Ball", 1918, ["early_jazz"]),
    "./mxl/15/0/QmX1jxSU7mhHMrfC21dxAj2RzP4YNEJLBnRBtzpo2QcbSH.mxl": ("Original Dixieland Jazz Band", "Ostrich Walk", 1918, ["early_jazz"]),
    "./mxl/12/18/QmUEusgeXTc9PuL6CW1fVrwKp1a4AST34xYtUUBeWZ2g7K.mxl": ("Blake, Eubie", "The Chevy Chase", 1914, ["rag"]),
    "./mxl/3/47/QmdUMycPyqv36dEPtg7cpwctVdvTzSmyx35HRU1UDATPXc.mxl": ("Brooks, Shelton", "The Darktown Strutters' Ball", 1917, []),
    "./mxl/12/57/QmUZp4XeK4WqTkeuEreUmz7H2Wbh5nMkDNF7rG9nXH4s3A.mxl": ("Layton, Turner", "After You've Gone", 1918, []),
    "./mxl/0/14/QmaCvYRdRV6FZcLUYzs24jCZN8whcXrxy2fG7f1UfREGMy.mxl": ("Williams, Clarence & Spencer Williams", "I Ain't Gonna Give Nobody None of My Jelly Roll", 1919, ["blues"]),
    "./mxl/15/8/QmX9snuSxBK639pDzFG5neVJtFKWQLwRvRyGPpcBuMXNNr.mxl": ("Snyder, Ted", "The Sheik of Araby", 1921, []),
    "./mxl/10/51/QmSWekc6GcVehxhxUdijtozPNGFYkGhZ5c7bkxSQ1F9Qmr.mxl": ("Waller, Fats", "Handful of Keys", 1929, ["stride"]),
    "./mxl/10/27/QmSJazDXKczL4SW9mMfhkFqvCd3hn7QcBDrm6jrsX568Wh.mxl": ("Waller, Fats", "Ain't Misbehavin'", 1929, []),
}


def pdmx_reference_rows() -> list[dict]:
    if not os.path.exists(TAR):
        return []
    saved = dict(WHITELIST)
    try:
        WHITELIST.update({p: (c, None, None, t, y, REF, y, tags) for p, (c, t, y, tags) in REFERENCE_WHITELIST.items()})
        extract()
    finally:
        WHITELIST.clear()
        WHITELIST.update(saved)
    rows = []
    for p, (comp, title, year, tags) in REFERENCE_WHITELIST.items():
        f = os.path.join(OUT, os.path.basename(p))
        if not os.path.exists(f):
            continue
        rows.append({
            "id": f"pdmx-ref:{os.path.basename(p)[:-4]}", "source": "pdmx-v9 (zenodo 15571083)",
            "source_path": os.path.relpath(f, DATA), "format": "musicxml", "title": title, "composer": comp,
            "composer_birth": None, "composer_death": None, "year": year, "year_source": f"curated: {REF}",
            "first_pub_year": year, "edition": "MuseScore user score (PDMX)", "edition_year": None,
            "license": "CC BY 4.0 (PDMX dataset)", "license_class": "open", "role": "reference_only",
            "tags": sorted(set(tags) | {"eval_only"}), "date_reason": "", "editorial_sigs": [],
        })
    return rows
