"""S6-auto real-piece sets from the pinned v2 build (v2 pre-registration sections 14.1, 14.3, 14.4; prereg.json
s6_auto.gate and s6_auto.judge1.batch).

Metadata only: a record is chosen by its id, split, experiment, year, tags and omr flag, never by a feature or a
score. The development set is removed before every sort and draw. The sets:

* V1 (broad): pre = 60 of main1909's non-OMR `test`, random.Random("20261121|s6|V1").sample(sorted ids, 60);
  post = every 1912-1935 reference tagged jazz-family, `blues`, `rag`, `stride`, `stomp` or `early_jazz`.
  "Jazz-family" = any tag starting with `jazz` (in builds v1.4.2 and v2 that is `jazz_solo_transcription`, the
  transcribed solos the text names as part of V1: "composed or transcribed").
* V2 (hard contrast): pre = main1909 held-out (val + test) pieces dated 1895-1909 tagged `rag`, `cakewalk` or
  `march`; post = composed references (no `jazz_solo_transcription` tag) tagged `rag`, `blues`, `stride`, `stomp`
  or `early_jazz`.
* V-calib: pos = main1909 held-out (val + test) pieces tagged `rag` dated 1895-1909 (calibration B's set); neg = 60
  of calib1890's held-out `test` dated <= 1890, random.Random("20261121|s6|Vcalib").sample(sorted ids, 60).
* Anchors: pre = the experiment's non-OMR `val`; post = references in no V1/V2 set.
* Held-out comparator: 100 of the experiment's non-OMR `test`, random.Random("20261121|s6|heldout|<experiment>")
  .sample(sorted ids, 100), excluding V1's pre sample and V-calib's neg sample.

A piece whose excerpt cannot be built (the transposer refuses it) stays in its set's id list. It is listed under
`unbuildable` and left out of the batches; the count is reported.
"""

from __future__ import annotations

import json
import os
import random

from mteval.io import iter_jsonl

from .s6 import SEED, development_ids, judge_text

V1_TAGS = ("blues", "rag", "stride", "stomp", "early_jazz")
V2_POST_TAGS = ("rag", "blues", "stride", "stomp", "early_jazz")
V2_PRE_TAGS = ("rag", "cakewalk", "march")
TRANSCRIBED = "jazz_solo_transcription"
N_V1, N_VCALIB, N_HELDOUT = 60, 60, 100


def _records(build: str, split: str, experiment: str | None = None) -> list[dict]:
    path = os.path.join(build, "eval_only", "reference_post1911.jsonl") if split == "reference" else \
        os.path.join(build, f"{split}.jsonl")
    out = []
    for it in iter_jsonl(path, experiment):
        out.append({"id": it.id, "abc": it.abc, "year": it.meta.get("year"), "tags": list(it.meta.get("tags") or []),
                    "omr": bool(it.meta.get("omr")), "split": split, "source": it.meta.get("source")})
    return out


def _jazz_family(tags: list[str]) -> bool:
    return any(t.startswith("jazz") for t in tags) or any(t in V1_TAGS for t in tags)


def _draw(pool: list[dict], n: int, seed: str) -> list[dict]:
    ids = sorted(r["id"] for r in pool)
    by = {r["id"]: r for r in pool}
    pick = random.Random(seed).sample(ids, min(n, len(ids)))
    return [by[i] for i in pick]


def _year(r) -> float | None:
    try:
        return float(r["year"])
    except (TypeError, ValueError):
        return None


def check_pinned(build: str) -> str:
    """The build must be the pinned v2 build (prereg.json data_builds v2, with amendments.json overlaid), and every
    file read here must match its manifest entry. Returns the manifest SHA-256."""
    import hashlib

    from mtselect.inputs import pin

    def sha(path):
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    man = os.path.join(build, "manifest.json")
    want = pin("v2")
    if not want or not os.path.exists(man) or sha(man) != want:
        raise SystemExit(f"{man}: not the pinned v2 build (sha256 must be {want})")
    files = json.load(open(man)).get("files", {})
    for rel in ("val.jsonl", "test.jsonl", "eval_only/reference_post1911.jsonl"):
        if files.get(rel, {}).get("sha256") != sha(os.path.join(build, rel)):
            raise SystemExit(f"{rel}: sha256 does not match the pinned manifest")
    return want


def build_sets(build: str) -> dict:
    dev = development_ids()
    keep = (lambda rs: [r for r in rs if r["id"] not in dev])  # removed before sorting and drawing
    refs = keep(_records(build, "reference"))
    refs = [r for r in refs if _year(r) is not None and 1912 <= _year(r) <= 1935]
    m_val, m_test = keep(_records(build, "val", "main1909")), keep(_records(build, "test", "main1909"))
    c_test = keep(_records(build, "test", "calib1890"))
    m_held = m_val + m_test

    v1_pre = _draw([r for r in m_test if not r["omr"]], N_V1, f"{SEED}|s6|V1")
    v1_post = [r for r in refs if _jazz_family(r["tags"])]
    v2_pre = [r for r in m_held if _year(r) is not None and 1895 <= _year(r) <= 1909
              and any(t in V2_PRE_TAGS for t in r["tags"])]
    v2_post = [r for r in refs if TRANSCRIBED not in r["tags"] and any(t in V2_POST_TAGS for t in r["tags"])]
    vc_pos = [r for r in m_held if _year(r) is not None and 1895 <= _year(r) <= 1909 and "rag" in r["tags"]]
    vc_neg = _draw([r for r in c_test if _year(r) is not None and _year(r) <= 1890], N_VCALIB, f"{SEED}|s6|Vcalib")
    # mtjudge.s6.gate's shape: "pos" = the later class (scored higher if the judge works), "neg" = the earlier class
    sets = {"V1": {"neg": v1_pre, "pos": v1_post}, "V2": {"neg": v2_pre, "pos": v2_post},
            "Vcalib": {"neg": vc_neg, "pos": vc_pos}}
    in_v = {r["id"] for s in ("V1", "V2") for side in ("neg", "pos") for r in sets[s][side]}
    anchors_post = [r for r in refs if r["id"] not in in_v]
    out = {"sets": sets, "anchors_post": anchors_post, "anchors_pre": {}, "heldout": {}}
    excl = {r["id"] for r in v1_pre} | {r["id"] for r in vc_neg}
    for exp, val, test in (("main1909", m_val, m_test),
                           ("calib1890", keep(_records(build, "val", "calib1890")), c_test)):
        out["anchors_pre"][exp] = [r for r in val if not r["omr"]]
        out["heldout"][exp] = _draw([r for r in test if not r["omr"] and r["id"] not in excl], N_HELDOUT,
                                    f"{SEED}|s6|heldout|{exp}")
    return out


def buildable(items: list[dict], group: str) -> tuple[list[dict], list[str]]:
    ok, bad = [], []
    for r in items:
        try:
            judge_text(r["abc"], f"{group}|{r['id']}", 0)
            ok.append(r)
        except Exception:  # noqa: BLE001 - the transposer's refusal (TransposeError, ValueError)
            bad.append(r["id"])
    return ok, bad


def gate_items(sets: dict, experiment: str, sets_for: list[str]) -> tuple[list[dict], dict]:
    """The scored items of one experiment's gate batch (every set listed for a judge there), grouped as
    `gate:<set>:<neg|pos>`, and the unbuildable ids per group."""
    items, skipped = [], {}
    for s in sets_for:
        for side in ("neg", "pos"):
            g = f"gate:{s}:{side}"
            ok, bad = buildable(sets[s][side], g)
            items += [dict(r, group=g) for r in ok]
            skipped[g] = bad
    return items, skipped


def manifest(out: dict, manifest_sha256: str) -> dict:
    """Ids only (committed; music stays in the build)."""
    ids = (lambda rs: [r["id"] for r in rs])
    return {"manifest_sha256": manifest_sha256,
            "sets": {s: {side: ids(v) for side, v in d.items()} for s, d in out["sets"].items()},
            "counts": {s: {side: len(v) for side, v in d.items()} for s, d in out["sets"].items()},
            "anchors_post": ids(out["anchors_post"]),
            "anchors_pre": {e: ids(v) for e, v in out["anchors_pre"].items()},
            "heldout": {e: ids(v) for e, v in out["heldout"].items()},
            "rules": __doc__.split("\n\n")[1]}


def write_manifest(path: str, out: dict, manifest_sha256: str) -> dict:
    m = manifest(out, manifest_sha256)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(m, fh, indent=1)
    return m
