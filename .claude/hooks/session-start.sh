#!/usr/bin/env bash
# SessionStart hook: orient every new session, lane or resumed/compacted session.
# Prints the director/lane RESUME file, git position and free GPU memory; stdout becomes session context.
# Runs outside the sandbox (hooks are not sandboxed), so nvidia-smi works here.
set -u
root="${CLAUDE_PROJECT_DIR:-$(pwd)}"
cd "$root" 2>/dev/null || exit 0

echo "## Session orientation (from .claude/hooks/session-start.sh)"

branch=$(git branch --show-current 2>/dev/null || true)
if [ -n "$branch" ]; then
  head=$(git log -1 --format='%h %s' 2>/dev/null || true)
  dirty=$(git status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')
  echo "- git: branch \`$branch\` at $head; $dirty tracked file(s) modified"
fi

if command -v nvidia-smi >/dev/null 2>&1; then
  if gpu=$(timeout 10 nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu \
        --format=csv,noheader 2>/dev/null) && [ -n "$gpu" ]; then
    echo "- GPU now (shared, never kill others): $(printf '%s' "$gpu" | head -1)"
  fi
fi

# A lane keeps handoff/lanes/<lane>.md; the director keeps handoff/SESSION-STATE.md. Show what exists.
shown=0
for f in handoff/lanes/*.md; do
  [ -f "$f" ] || continue
  if [ -n "$branch" ] && grep -q -- "$branch" "$f" 2>/dev/null; then
    echo; echo "### Lane state: $f"; head -c 4000 "$f"; shown=1
  fi
done
if [ "$shown" -eq 0 ] && [ -f handoff/SESSION-STATE.md ]; then
  echo; echo "### Director state: handoff/SESSION-STATE.md"; head -c 4000 handoff/SESSION-STATE.md
fi
lanes=$(ls handoff/lanes/*.md 2>/dev/null | wc -l | tr -d ' ')
[ "$lanes" -gt 0 ] && echo && echo "- $lanes lane state file(s) in handoff/lanes/"
exit 0
