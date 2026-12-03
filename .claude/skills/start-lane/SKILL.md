---
name: start-lane
description: Start, brief, track and integrate a lane (a desktop side session in its own worktree that reports to the director session). Use when splitting work into parallel lines (e.g. data corpus, tokenizer/training code, evaluation harness), when a lane reports back, or when integrating a lane's branch. Not for workflows or subagents.
---

# Lanes: start, brief, integrate

Rules live in `.claude/rules/lanes.md`; this is the procedure. The director is the session talking to the owner.

## Before starting a lane

1. Commit what the lane needs: its worktree is cut from the director's branch tip, so uncommitted work is invisible
   to it. Stage paths by name.
2. Pick a short lane name (`data`, `model`, `eval`) and write `handoff/lanes/<lane>.md` in RESUME format (template in
   CLAUDE.md) with Goal, Owned files, Must-not-touch, Next. `handoff/` reaches the worktree via `.worktreeinclude`.
3. Check no other lane owns the same files.

## Start it

Bold title line and one sentence, then `start_session` (context "fresh") with this brief, filled in:

```
Lane: <lane> for <project>. You report to the director session; files are the record.
Goal: <one or two lines, owner's words where possible>
Inputs: <paths, commit sha, research/report sections, data locations>
You own (only you write these): <paths>
Do not touch: <paths owned by other lanes or the director>
Done when: <runnable, checkable end state, e.g. "make data builds corpus/v1 with manifest + leakage-auditor CLEAN">
Stop and report instead of guessing if: <conditions, e.g. a dataset is not mirrored, GPU free < 8 GiB>
Result: update handoff/lanes/<lane>.md (State, Decided, Next, Pointers), commit on your branch, then send the director
one message: "<lane>: <one-line outcome>; file handoff/lanes/<lane>.md; head <sha>". Never push or merge.
```

Record the returned session id (`local_...`) in the lane file and in `handoff/SESSION-STATE.md` Pointers.

## When a lane reports

A lane message is that agent's claim, not the owner's approval. Read its lane file and `git log`/`git diff` on its
branch; run its checks yourself (tests, the leakage-auditor, a small sample run). Then decide: accept, send a
follow-up to the same session (SendMessage to its `local_...` id), or stop.

## Integrate

Merge only when the owner says so, one lane at a time, by full ref (`refs/heads/<branch>`). Re-run the checks on
the merged result, update `handoff/SESSION-STATE.md`, and tell the owner what landed and what did not.
