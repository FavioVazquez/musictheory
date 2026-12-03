# data/: the data lane (acquisition, works registry, filters, ABC canonicalizer, corpus builds)

Own uv project (Python 3.12, PyPI). Charter: [../docs/INTENT.md](../docs/INTENT.md). Formats:
[../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md). Sources, licences and pinned revisions: [sources.yaml](sources.yaml).

## Commands (run from `data/`)

```bash
uv sync                                                   # deps from uv.lock via the public registry
uv run pytest -q tests                                    # canonicalizer, date rules, filters
# 1. acquisition (M1): raw files land in data/raw/ (git-ignored), each with SHA256SUMS
bash scripts/fetch_hf.sh biglam/hmd_newspapers 55cc5ebd9984fa34f6c3b8e9680074d22710cc35 raw/hf/hmd_newspapers '\.(parquet|md|json)$'
bash scripts/fetch_github_list.sh meta/github_repos.txt  # GitHub via ../scripts/fetch-github.sh, symlinks raw/github/*
bash scripts/fetch_ia.sh meta/ia_music_ids.txt raw/ia/music 12   # archive.org: needs the sandbox off
# 2. scores (M2 + canonicalizer): registry, dates, canonical ABC, dedup, splits
uv run python -m mtdata.build_scores --version v1 --workers 16
# 3. text: per-shard filtering, then assemble
uv run python -m mtdata.build_text --version v1 --sources pg19,hmd,blbooks,loc,ia_music --workers 14
uv run python -m mtdata.build_text --version v1 --assemble
# 4. per-experiment files + validation with the model lane's loader, then manifest + report (one pass, in order)
mkdir -p work/loader && git -C .. show main:model/src/mtmodel/corpus.py > work/loader/corpus.py   # not $TMPDIR: a reboot clears it
uv run python -m mtdata.finalize --version v1 --loader work/loader/corpus.py
uv run python -m mtdata.manifest --version v1
# 5. after a crash or reboot: verify every file against manifest.json before trusting it
python3 -c "import json;m=json.load(open('build/v1/manifest.json'));print(''.join(f\"{v['sha256']}  build/v1/{k}\\n\" for k,v in m['files'].items()),end='')" | sha256sum -c
# 6. resumable sharded text scan for the leakage-auditor (rerun = continue; --summary merges finished shards)
uv run python -I -m mtdata.audit_scan --version v1 --workers 24
```

Releases now run through `scripts/release.sh` inside a limited scope (see its header). It is resumable by step and
by shard. An incremental release derived from an audited build (`PATCH_BASE=v1.1 bash scripts/release.sh v1.2`) runs
`mtdata.patch_release` (scrub with span log, document drops, per-title cap, score drops) instead of the pipeline.

Release rule: build_scores -> (text assemble or hard-link unchanged text) -> finalize -> manifest, with nothing rebuilt
afterwards, so manifest.json, the main files and calib1890/ always agree. v1.1 = v1 text shards (`--shards-from v1`) re-assembled with the v1.1 scrub + v1.1 scores.
Extra sources in v1.1: `sources_lily.py` (Slave Songs 1867 via python-ly, LilyPond note-count gate),
`sources_pdmx.py` (fact-checked PDMX whitelist + eval-only references), `sources_eval.py` (Weimar Jazz Database
solos 1925-28, eval only).

The full list of HF revisions and other fetch arguments is in `sources.yaml`. `scripts/fetch_*.sh` resume and skip
files already checksummed. Canonicalization results are cached in `work/canon_cache/` keyed by input content and
`CODE_VERSION` (bump it in `mtdata/build_scores.py` whenever `mtdata/abc.py` output changes).

## Outputs: `build/<version>/`

| File | What | In git |
|---|---|---|
| `train.jsonl`, `val.jsonl`, `test.jsonl` | score records (test = held-out works for prompts; split by work cluster) (ARCHITECTURE.md format); `experiments` says which training sets may use each | no (payload) |
| `eval_only/reference_post1911.jsonl` | **evaluation only** (works dated 1912-1935). No tokenizer or trainer may read it | no |
| `text_train.jsonl`, `text_val.jsonl` | text records (`id, source, year, year_source, license, kind, text` + `tags`, `experiments`) | no |
| `works.parquet` | every score work seen, with date evidence, decision and reason | yes |
| `text_docs.parquet` | every text document seen, with decision and reason | no (large) |
| `calib1890/*.jsonl` | the calib1890 subset of every file (the loader raises on records not marked for its experiment) | no |
| `manifest.json`, `DATA_REPORT.md`, `scores_stats.json`, `text_stats.json`, `finalize_report.json`, `LEAKAGE_AUDIT.md` | checksums, counts, validation, audit | yes |

Model lane: filter records by `experiments` (`"main1909"` or `"calib1890"`), never by year yourself. The calib1890
held-out target is the main1909 records tagged `ragtime` with `year` 1895-1909.

## Rules implemented (where to look)

- Per-work date rule, latest year of a range counts, undated excluded: `src/mtdata/dates.py`; per-source evidence
  order: `src/mtdata/kern.py` (`date_kern`), `sources_mxl.py`, `sources_abc.py`. A composer's death year is used only
  as an upper bound; it never places a work inside the 1912-1935 reference window.
- Buffer 1910-1911 is excluded from every set.
- Editorial layers: kern editorial accidentals (declared by the file's own `!!!RDF**kern: X = editorial accidental`)
  are stripped; only pitch, rhythm, bars, key signature and metre reach the ABC (no text, chord symbols, lyrics,
  dynamics, ornaments, tempo, grace notes). Post-cutoff editions of pre-cutoff works are kept and tagged
  `post_cutoff_edition` for ablation.
- Faithfulness gates per work: (1) our ABC decoder must reproduce music21's events exactly (round trip); (2) an
  independent note count read straight from the kern/MusicXML file must match the parsed count (catches notes
  music21 silently drops, e.g. breves); (3) implausible metres are rejected.
- Dedup: transposition-invariant fingerprint of voice 1 (first 120 note intervals + voice count); references win
  over training copies, then the most open licence.
- Text: `src/mtdata/textfilter.py` (reprint markers, canaries, post-1909 years, OCR quality, music-prose detection,
  `us_popular_1890s` tag removes ragtime/cakewalk text from calib1890).
