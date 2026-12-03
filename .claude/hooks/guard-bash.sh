#!/usr/bin/env bash
# PreToolUse hook for Bash: deterministic guards for rules that CLAUDE.md only asks for.
# Denies (with a reason Claude sees) instead of relying on memory:
#  - printing the environment (holds proxy credentials; output may be logged)
#  - verbose curl (prints headers incl. proxy auth)
#  - git add -A / --all / . (the sandbox shows /dev/null placeholders as untracked files)
set -u
cmd=$(jq -r '.tool_input.command // empty' 2>/dev/null)
[ -z "$cmd" ] && exit 0

deny() {
  jq -n --arg r "$1" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"deny",permissionDecisionReason:$r}}'
  exit 0
}

# Split on command separators so each simple command is checked on its own.
while IFS= read -r part; do
  p=$(printf '%s' "$part" | sed -E 's/^[[:space:]]+//; s/^(sudo|command|exec|time|nohup)[[:space:]]+//')
  case "$p" in
    printenv|printenv\ *|env|"env -0"|"export -p"|"declare -x"|"declare -px"|"set -x"|"set -o xtrace"|"bash -x "*)
      deny "Blocked by guard-bash: do not print the environment or trace shell commands here; it holds proxy credentials and output may be logged. Print only the specific variable you need, e.g. \${VAR:+set}." ;;
  esac
  if printf '%s' "$p" | grep -Eq '^curl([[:space:]].*)?[[:space:]](-v|--verbose|-[a-zA-Z]*v[a-zA-Z]*)([[:space:]]|$)'; then
    deny "Blocked by guard-bash: curl -v/--verbose prints proxy headers. Use -s -o /dev/null -w '%{http_code}' or -I instead."
  fi
  if printf '%s' "$p" | grep -Eq '^git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+add[[:space:]]+(.*[[:space:]])?(-A|--all|\.|:/)([[:space:]]|$)'; then
    deny "Blocked by guard-bash: never git add -A/--all/. here; the sandbox shows placeholder files as untracked. Stage paths by name."
  fi
done < <(printf '%s\n' "$cmd" | sed -E 's/(\&\&|\|\||;|\|)/\n/g')
exit 0
