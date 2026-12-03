"""v2 frame (b), after the committed draw: download each sampled scan and run Audiveris on it.

  python -I scripts/v2/omr_items.py download [--workers 6]      # sandbox off: tile.loc.gov, *.archive.org
  python -I scripts/v2/omr_items.py omr [--jobs 6] [--only ID]   # inside a systemd scope (FRAME.md: <= 16 cores)
  python -I scripts/v2/omr_items.py reexport --out-root R        # FRAME.md A6: export retry on books already run

Scans: raw/scans/<catalogue>/<key>.pdf (+ raw/scans/SHA256SUMS). OMR output: work/v2/omr/<key>/ (MusicXML .mxl per
movement, Audiveris log). Status per item: work/v2/omr/status.jsonl. No item is ever replaced (FRAME.md section 2).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame_lib as F  # noqa: E402

SAMPLE = os.path.join(F.DATA, "reports/v2/frame/sample.csv")
SCANS = os.path.join(F.DATA, "raw/scans")
OMR = os.path.join(F.DATA, "work/v2/omr")
AUD = os.path.join(F.DATA, "work/v2/audiveris")
MAX_PAGES = 60
EXTRA_CONSTANTS: list[str] = []  # tuning runs only (FRAME.md A3); the registered settings use none


def key(r: dict) -> str:
    return r["catalogue"] + "-" + F.order("key", r["item_id"])[:16]


def scan_path(r: dict) -> str:
    return os.path.join(SCANS, r["catalogue"], key(r) + ".pdf")


def ia_urls(r: dict) -> list[str]:
    meta = json.load(open(os.path.join(F.DATA, "raw/ia_imslp_meta", r["item_id"] + ".meta.json")))
    servers = list(dict.fromkeys([*F.as_list(meta.get("workable_servers")), meta.get("d1"), meta.get("d2")]))
    from urllib.parse import quote
    return [f"https://{s}{quote(meta['dir'])}/{quote(r['file'])}" for s in servers if s]


def download_one(r: dict) -> dict:
    dest = scan_path(r)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return {"key": key(r), "status": "have"}
    urls = [r["file"]] if r["catalogue"] == "loc" else ia_urls(r)
    err = "not a PDF"
    for u in urls:
        try:
            F.http_get(u, dest, tries=3, pause=0.5)
            with open(dest, "rb") as f:
                head = f.read(5)
            if head != b"%PDF-":
                os.remove(dest)
                continue
            return {"key": key(r), "status": "ok", "url": u}
        except RuntimeError as e:
            err = str(e)[:200]
    return {"key": key(r), "status": "download failed", "error": err}


def cmd_download(a) -> None:
    rows = list(csv.DictReader(open(SAMPLE)))
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        res = list(ex.map(download_one, rows))
    os.makedirs(SCANS, exist_ok=True)
    with open(os.path.join(SCANS, "download_status.jsonl"), "a") as f:
        for x in res:
            f.write(json.dumps(x) + "\n")
    sums = []
    for r in rows:
        p = scan_path(r)
        if os.path.exists(p):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            sums.append(f"{h}  {os.path.relpath(p, SCANS)}")
    old = set(open(os.path.join(SCANS, "SHA256SUMS")).read().split("\n")) if os.path.exists(os.path.join(SCANS, "SHA256SUMS")) else set()
    open(os.path.join(SCANS, "SHA256SUMS"), "w").write("\n".join(sorted((old | set(sums)) - {""})) + "\n")
    from collections import Counter
    print(Counter(x["status"] for x in res))


def n_pages(r: dict) -> int:
    import re
    m = re.match(r"\s*(\d+)", str(r.get("pages") or ""))
    return int(m.group(1)) if m else 0


def java() -> list[str]:
    st = os.path.join(AUD, "state")
    return [os.path.join(AUD, "opt/audiveris/lib/runtime/bin/java"), f"-Djava.io.tmpdir={st}/tmp",
            "-Djava.awt.headless=true", "--enable-native-access=ALL-UNNAMED", "-Dfile.encoding=UTF-8", "-Xmx6G",
            "-cp", os.path.join(AUD, "opt/audiveris/lib/app/*"), "Audiveris", "-batch",
            # FRAME.md A2: LoC PDFs render at 300 DPI to ~34 Mpx; the default 20 Mpx cap removed those sheets unread
            "-constant", "org.audiveris.omr.step.LoadStep.maxPixelCount=0"] + \
        [x for c in EXTRA_CONSTANTS for x in ("-constant", c)]


def audiveris_cmd(pdf: str, out: str, pages: int) -> list[str]:
    """Pass 1: transcribe and save the book. A page without staves (cover, advert) makes the book 'fail' at PAGE,
    but the book is still stored, so pass 2 exports what was recognised."""
    return java() + ["-transcribe", "-save", "-output", out] + \
        (["-sheets", f"1-{MAX_PAGES}"] if pages == 0 or pages > MAX_PAGES else []) + ["--", pdf]


def export_cmd(book: str, out: str) -> list[str]:
    return java() + ["-export", "-output", out, "--", book]


# FRAME.md A6 (tool only): Audiveris 5.11.0 cannot reload a stored sheet whose run table is empty
# (RunTable.afterUnmarshal NPE), and the export pass then writes nothing for the whole book. Retry the export
# without the sheets it names, at most EXPORT_ROUNDS times; the dropped sheet numbers go into DONE.
BAD_SHEET = re.compile(r"No binary table available for sheet #(\d+)")
EXPORT_ROUNDS = 5


def book_sheets(book: str, truncated: bool) -> list[int]:
    import zipfile
    with zipfile.ZipFile(book) as z:
        ids = sorted({int(m.group(1)) for n in z.namelist() for m in [re.match(r"sheet#(\d+)/sheet#\1\.xml$", n)] if m})
    return [i for i in ids if not truncated or i <= MAX_PAGES]


def has_mxl(out: str) -> bool:
    return any(f.endswith(".mxl") for _, _, fs in os.walk(out) for f in fs)


def export_retry(book: str, out: str, env: dict, log, truncated: bool) -> tuple[list[int], str]:
    """Called after an export pass that wrote no MusicXML. Returns (dropped sheets, exit codes)."""
    dropped: list[int] = []
    codes = []
    for _ in range(EXPORT_ROUNDS):
        log.flush()
        txt = open(log.name, errors="replace").read()
        tail = txt[txt.rfind("===== export"):]
        bad = sorted({int(x) for x in BAD_SHEET.findall(tail)} - set(dropped))
        keep = [i for i in book_sheets(book, truncated) if i not in set(dropped) | set(bad)]
        if not bad or not keep:
            break
        dropped += bad
        log.write(f"\n===== export retry without sheets {dropped} (FRAME A6) =====\n")
        log.flush()
        p = subprocess.run(java() + ["-export", "-output", out, "-sheets", *map(str, keep), "--", book],
                           stdout=log, stderr=subprocess.STDOUT, env=env, timeout=1800)
        codes.append(str(p.returncode))
        if has_mxl(out):
            break
    return dropped, "/".join(codes)


def env_for() -> dict:
    st = os.path.join(AUD, "state")
    return dict(os.environ, XDG_CONFIG_HOME=f"{st}/config", XDG_DATA_HOME=f"{st}/data", XDG_CACHE_HOME=f"{st}/cache",
                TESSDATA_PREFIX=os.path.join(F.DATA, "raw/tessdata"))


def omr_one(r: dict) -> dict:
    k, pdf = key(r), scan_path(r)
    out = os.path.join(OMR, k)
    if os.path.exists(os.path.join(out, "DONE")):
        return json.load(open(os.path.join(out, "DONE")))
    if not os.path.exists(pdf):
        return {"key": k, "status": "no scan"}
    os.makedirs(out, exist_ok=True)
    st = os.path.join(AUD, "state")
    env = dict(os.environ, XDG_CONFIG_HOME=f"{st}/config", XDG_DATA_HOME=f"{st}/data", XDG_CACHE_HOME=f"{st}/cache",
               TESSDATA_PREFIX=os.path.join(F.DATA, "raw/tessdata"))
    t0 = time.time()
    dropped: list[int] = []
    with open(os.path.join(out, "audiveris.log"), "w") as log:
        try:
            p = subprocess.run(audiveris_cmd(pdf, out, n_pages(r)), stdout=log, stderr=subprocess.STDOUT, env=env, timeout=3600)
            code = p.returncode
            book = os.path.join(out, k + ".omr")
            if os.path.exists(book):
                log.write("\n===== export pass =====\n")
                log.flush()
                p2 = subprocess.run(export_cmd(book, out), stdout=log, stderr=subprocess.STDOUT, env=env, timeout=1800)
                code = f"{code}/{p2.returncode}"
                if not has_mxl(out):
                    dropped, c3 = export_retry(book, out, env, log, n_pages(r) > MAX_PAGES)
                    code += f"/retry:{c3}" if dropped else ""
        except subprocess.TimeoutExpired:
            code = "timeout"
    mxl = sorted(os.path.relpath(os.path.join(d, f), out) for d, _, fs in os.walk(out) for f in fs
                 if f.endswith(".mxl"))
    res = {"key": k, "item_id": r["item_id"], "status": "ok" if mxl else "no MusicXML", "exit": code,
           "mxl": mxl, "secs": round(time.time() - t0), "truncated": int(n_pages(r) > MAX_PAGES),
           "sheets_dropped": dropped}
    json.dump(res, open(os.path.join(out, "DONE"), "w"))
    return res


def cmd_omr(a) -> None:
    for d in ("tmp", "config", "data", "cache"):
        os.makedirs(os.path.join(AUD, "state", d), exist_ok=True)
    rows = list(csv.DictReader(open(SAMPLE)))
    if a.only:
        rows = [r for r in rows if key(r) == a.only or r["item_id"] == a.only]
    os.makedirs(OMR, exist_ok=True)
    json.dump({"constants": EXTRA_CONSTANTS, "sample": SAMPLE, "export_retry": "A6"}, open(os.path.join(OMR, "settings.json"), "w"))
    with ThreadPoolExecutor(max_workers=a.jobs) as ex, open(os.path.join(OMR, "status.jsonl"), "a") as f:
        for x in ex.map(omr_one, rows):
            f.write(json.dumps(x) + "\n")
            f.flush()
            print(x["key"], x["status"], x.get("secs"), flush=True)


def reexport_one(d: str) -> dict | None:
    """A6 on a book already run: only items whose export wrote nothing and whose log names an unloadable sheet."""
    st = json.load(open(os.path.join(d, "DONE")))
    k = os.path.basename(d)
    book = os.path.join(d, k + ".omr")
    if st.get("mxl") or "sheets_dropped" in st or not os.path.exists(book):
        return None
    with open(os.path.join(d, "audiveris.log"), "a") as log:
        dropped, c3 = export_retry(book, d, env_for(), log, bool(st.get("truncated")))
    mxl = sorted(os.path.relpath(os.path.join(x, f), d) for x, _, fs in os.walk(d) for f in fs if f.endswith(".mxl"))
    json.dump(st, open(os.path.join(d, "DONE.pre-A6"), "w"))
    st.update({"status": "ok" if mxl else "no MusicXML", "mxl": mxl, "sheets_dropped": dropped,
               "exit": f"{st.get('exit')}" + (f"/retry:{c3}" if dropped else "")})
    json.dump(st, open(os.path.join(d, "DONE"), "w"))
    return st


def cmd_reexport(a) -> None:
    import glob
    dirs = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(OMR, "*", "DONE")))
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        res = [x for x in ex.map(reexport_one, dirs) if x]
    from collections import Counter
    print(OMR, "candidates", len(res), Counter((x["status"], bool(x["sheets_dropped"])) for x in res))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["download", "omr", "reexport"])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--only", default="")
    ap.add_argument("--sample", default=SAMPLE)
    ap.add_argument("--out-root", default=OMR)
    ap.add_argument("--constant", action="append", default=[], help="extra Audiveris -constant (tuning runs)")
    a = ap.parse_args()
    SAMPLE, OMR, EXTRA_CONSTANTS = a.sample, os.path.abspath(a.out_root), a.constant
    os.makedirs(OMR, exist_ok=True)
    {"download": cmd_download, "omr": cmd_omr, "reexport": cmd_reexport}[a.cmd](a)
