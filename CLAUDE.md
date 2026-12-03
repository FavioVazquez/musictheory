# musictheory

Claude Code reads this file at the start of every session. It holds what Claude cannot read from the code: the
machine, the exact commands, the rules the project chose, and what was learned the hard way. The machine sections
below have placeholders: replace every `<...>` with what you measured on your machine, with the date you measured it.

## The project

Charter: [docs/INTENT.md](docs/INTENT.md) (the question, the cutoff of 31 Dec 1909, the no-cheating rules, phase two).
Read it before designing data, training, prompts or evaluation; change it only when the owner says so.

- Python first: one `uv` project per lane directory (`data/`, `model/`, `eval/`, `studio/`), Python 3.12.
- Model provenance: the LM is trained from scratch, never from pretrained weights or a pretrained tokenizer.
  Record every reused repository with owner, country, licence and commit in `docs/provenance.md`
  (`scripts/fetch-github.sh` appends the row).
- Frozen files (`docs/PREREGISTRATION.md`, `docs/prereg.json`, `docs/FREEZE.md`, `docs/v2/`, `docs/expc/`,
  `eval/frozen/`, `.claude/agents/music-judge.md`) are never edited. Changes are dated amendments appended at the end.

## Where things run

- Linux (`<distribution>`), `<N>` cores, `<RAM>` GB RAM, bash 5. Measured `<date>`.
- GPU: 1x `<model>` (`<memory>` GB), driver `<version>`. If the card is shared, set a budget in the `gpu-job` skill
  (for example: our processes together use at most min(20 GiB, free - 4 GiB)) and check `nvidia-smi` before a launch.
- System packages the studio needs: FluidSynth 2.x (`fluidsynth`, plus `libsndfile` and audio headers if a Python
  binding builds from source).
- If you run Claude Code with its Bash sandbox, note what the sandbox can and cannot reach on your machine (GPU device
  files, network hosts, writable paths), and run only the GPU step itself outside it.

## Heavy jobs

- Run any job that uses many cores or tens of GB inside a limited scope, so one job cannot freeze the machine:
  `systemd-run --user --scope -q -p MemoryMax=<n>G -p CPUQuota=<cores*100>% nice -n 10 <cmd>`
  (`model/scripts/scoped.sh MEM CORES CMD` wraps this). Keep all jobs together well under the machine's totals.
- Make long jobs resumable by chunk, so a crash or reboot costs one chunk.
- Big scratch goes under the project (`data/work/`, `runs/`, both git-ignored), not a RAM-backed `/tmp`.

## Network and packages

- Python packages from PyPI through `uv` (`uv sync` in each lane directory; `uv lock` after changing dependencies).
  npm packages (studio tools only) from the npm registry.
- Data downloads go into `data/raw/<source>/` with checksums, resumable (`curl -C -`), in the background.
  `DATA_LICENSES.md` lists every source and how to obtain it at the pinned revision.
- GitHub code: `bash scripts/fetch-github.sh OWNER/REPO COMMIT --country CC --license LIC --why ...` unpacks to
  `third_party/<repo>@<sha12>/` and logs `docs/provenance.md`. Pin commit shas.

## How we work: pick the smallest tier that fits

1. **Inline.** A question, a read, one edit, a handful of tool calls.
2. **Subagent.** Broad searches, design passes, page reads, independent pieces of one change.
   A subagent's report is a claim: check the diff or the file before calling it done.
3. **Lane.** A parallel session in its own git worktree for an independent line of work that ends in its own
   artifact (a branch, a report). Rules: `.claude/rules/lanes.md`. One director, one lane per line of work, one writer
   per file, files are the record, lanes never push or merge.

## Harness kit

- Hooks (`.claude/settings.json`): `SessionStart` prints the git position, free GPU memory and the director/lane
  RESUME file; `PreToolUse` Bash guard denies printing the environment, `curl -v`, and `git add -A/./--all`.
- Agents (`.claude/agents/`): `leakage-auditor` before any training run or corpus change; `fact-checker` before a
  claim goes into a report or decision; `music-judge` (frozen; evaluation only).
- Skills: `gpu-job` (size, cap, launch, resume GPU work), `start-lane` (brief and integrate lanes).
- Plans go to `handoff/plans/`, state to `handoff/` (git-ignored). Training output goes to `runs/` (git-ignored).
- The hooks and skills refer to this file as `CLAUDE.md`; keep it at the repository root.

## Handoff state (survives context resets and session changes)

The director keeps `handoff/SESSION-STATE.md`; each lane keeps `handoff/lanes/<lane>.md`, in this format:

```markdown
# RESUME: <project or lane> (updated YYYY-MM-DD)
## Goal          one or two lines, the owner's words where possible
## State         what is true now: branch/sha, what works, what was verified and how
## Decided       decisions with a one-line why (newest first)
## Next          the very next concrete step, then the rest
## Open          questions waiting on the owner; blockers
## Pointers      paths, session ids, URLs, commands to resume
```

## Verification and reporting

- Done means run and checked: tests pass, the script ran on real input, the file opens. Say what was not verified.
- Report failures with the actual output. Facts about the machine get the date they were measured.

## Security and hygiene

- Never print the environment (`env`, `printenv`, `set -x`, `export -p`, `curl -v`): it may hold credentials.
- Scratch files go under `$TMPDIR`. Downloaded or extracted files go in their own empty directory, and Python that
  reads them runs with `-I`.
- No personal details (name, email) in requests to outside services.
