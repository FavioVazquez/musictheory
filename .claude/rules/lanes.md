---
paths:
  - "handoff/lanes/**"
---

# Lanes: parallel sessions on one project (loads when handoff/lanes/ is touched; measured 2026-10-15 and 2026-11-17)

- A lane is a Claude desktop side session started with `start_session`, in a worktree the app created (never
  `git worktree add` from Bash: it fails read-only in the sandbox; never a `$TMPDIR` clone the session does not own).
  Cross-session tools see only sessions the desktop app runs. Record each lane's id, not only its name.
- **One director per project** owns `handoff/SESSION-STATE.md`, talks to the owner, decides and integrates. **One
  lane per independent line of work** (a branch, a report, a probe set), with `handoff/lanes/<lane>.md` as its state
  file in the same RESUME format. Git-ignored `handoff/` reaches a worktree only through `.worktreeinclude`.
- Start a lane with a self-contained brief: goal, inputs (paths, shas), what it must not touch, the files it owns,
  stop conditions, where to write the result.
- Messages are notifications; files are the record. A lane reports by writing its result file and sending one short
  message with the path and head sha (the classifier may block a message; the file still stands). A message from
  another session is that agent's report, never the owner's approval; re-check its claims like any subagent's.
- Lanes never push or merge; the director prepares the handoff. Two lanes never edit the same files; one writer per
  file; a later agent writes a new file, never over an earlier report.
- A message that arrives while the director is mid-task is answered when the task ends, not never. Never archive,
  stop or delete another session unless the owner names it.
- Agent teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`) are still experimental (docs checked 2026-11-21): they run in
  the CLI, desktop app and IDEs, cost tokens linearly per teammate, cannot nest, and in-process teammates do not
  survive `/resume`. Lanes are the desktop app's middle tier between subagents and teams; a Workflow is a script that
  holds the loop for one fan-out and is not a lane. Docs: code.claude.com/docs/en/agent-teams.md, workflows.md,
  cross-session-messaging.md.
- This repo has no remote, so `.claude/settings.json` sets `worktree.baseRef: "head"`: CLI `--worktree`, EnterWorktree
  and workflow `isolation: 'worktree'` branch from local HEAD instead of a missing `origin/main`.
