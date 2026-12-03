# Architecture and lane contract

Owner: the director session. Lanes read this; only the director changes it. Charter: [INTENT.md](INTENT.md).

## Who owns what (one writer per path)

| Path | Owner | What lives there |
|---|---|---|
| `data/` | data lane | Acquisition scripts, works registry, filters, canonicalizer, corpus builds. Own uv project (`data/pyproject.toml` + `data/uv.lock`). Raw downloads in `data/raw/` (git-ignored) |
| `model/` | model lane | Tokenizer training, GPT trainer (nanoGPT-style, written by us), configs, sampling. Own uv project. Runs in `runs/` (git-ignored) |
| `studio/` | studio lane | Score engraving, audio rendering, HTML pages and galleries. Own uv project; any JS tooling inside `studio/` |
| `eval/` | eval lane (started at milestone M4) | Feature detectors H1-H6, baselines, statistics, pre-registration |
| `docs/`, `research/`, `CLAUDE.md`, `.claude/`, `handoff/SESSION-STATE.md`, `scripts/` | director | Charter, architecture, provenance, harness |
| `handoff/lanes/<lane>.md` | that lane | Lane RESUME file |

Each lane is its own uv project so lanes never fight over one `pyproject.toml` or `uv.lock`. Every `pyproject.toml`
resolves packages from PyPI. Third-party code comes in through
`scripts/fetch-github.sh` (pinned, logged in `docs/provenance.md`); a lane appends its own rows there only through
that script.

## Formats between lanes

**Canonical score text: interleaved ABC** (ABC 2.1), one bar per line, all voices of a bar together as
`[V:1] ... [V:2] ...`, header fields limited to `X: M: L: Q: K: V:`. No chord symbols, no `R:`, no lyrics, titles or
free-text fields in training text (provenance lives in metadata, not in the ABC). The analysis master copy is the
source file (Humdrum **kern or MusicXML), referenced by path.

**Corpus record** (`data/build/<version>/<split>.jsonl`, one JSON object per work or movement):

```json
{"id": "jrp:Jos2721", "source": "humdrum-data/jrp", "source_path": "...", "composer": "Josquin des Prez",
 "composer_birth": 1450, "composer_death": 1521, "year": 1502, "year_source": "!!!ODT",
 "first_pub_year": null, "license": "CC BY-NC-SA 4.0", "tags": ["mass"],
 "experiments": ["main1909", "calib1890"], "abc": "X:1\nM:4/4\n..."}
```

`experiments` lists which training sets the record is allowed in: `main1909` (on or before 1909-12-31) and/or
`calib1890` (on or before 1890-12-31 and not ragtime/cakewalk). Evaluation-only references (1912-1935) live in a
separate directory, `data/build/<version>/eval_only/reference_post1911.jsonl`, so no `*.jsonl` glob over the build
root can pick it up; the tokenizer and trainer must never read anything under `eval_only/`.

**Text record** (`data/build/<version>/text_<split>.jsonl`): `{"id", "source", "year", "year_source", "license",
"kind": "music_prose" | "general", "experiments": ["main1909", "calib1890"], "text"}`. `experiments` is required, as
for scores, so calib1890 prose is gated explicitly (not only by year).

**Generations** (`runs/<run>/samples/<sample_id>.abc` plus `runs/<run>/samples/index.jsonl` with
`{"sample_id", "checkpoint", "arm", "prompt_id", "temperature", "seed"}`). The studio and eval lanes read these.

**Studio input**: any of the above (ABC text, kern, MusicXML, MIDI) plus a metadata dict; output is a self-contained
HTML page (engraved score, audio, piano roll, metadata) under `studio/out/` (git-ignored except curated showcases).

## Rules every lane inherits

- docs/INTENT.md no-cheating rules; the `leakage-auditor` agent runs on every corpus build, tokenizer and prompt set.
- GPU work follows the `gpu-job` skill (20 GiB cap, never touch other processes).
- Downloads: GitHub via `scripts/fetch-github.sh`; public data hosts with the sandbox off; packages via the public registry.
- Lanes commit on their own branch, never push or merge, and report with one message: lane, outcome, lane file,
  head sha (`start-lane` skill).
