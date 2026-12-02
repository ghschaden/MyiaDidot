#!/bin/sh
# Claude Code PreToolUse hook (Bash), .claude/settings.json; 2026-12-02.
#
# A `git commit` goes through only when the pre-commit checks have already
# passed on the exact staged tree (same key as tools/git-hooks/pre-commit:
# staged tree, HEAD, toolchain). The commit then reuses that pass and cannot
# be the run that finds a failing test or an unaccepted baseline.
#
# The order it enforces: stage everything (baselines accepted, FONTLOG and
# TODO.md updated), then `make precommit` (the hook's own checks on the
# staged tree, in the background), read its result, mend and re-stage until
# it passes, then `git commit`. Exit 2 blocks the call and tells Claude why.

cmd=$(jq -r '.tool_input.command // empty')
# only real commit invocations: `git commit`, `git -C dir commit`, not
# `git commit-tree`, nor the word inside a message or a grep
printf '%s\n' "$cmd" | grep -qE '(^|[;&|(]|&&|\|\|)[[:space:]]*(env [^;]*)?git([[:space:]]+-[cC][[:space:]]+[^[:space:]]+)*[[:space:]]+commit([[:space:]]|$)' || exit 0

cd "$CLAUDE_PROJECT_DIR" 2>/dev/null || cd "$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
status=$(MYIA_CHECK_STATUS=1 sh tools/git-hooks/pre-commit 2>&1 | tail -n 1)
[ "$status" = pass ] && exit 0

case "$status" in
    fail) why="they FAILED on this staged tree (log: .git/myia-checks/*.log, newest): mend the cause or accept the intended baselines (review first), re-stage, run make precommit again" ;;
    running) why="they are still running for this staged tree: wait for make precommit to finish" ;;
    none) why="they have not run on this staged tree yet: run \`make precommit\` (in the background; it waits for or reuses a run of the same tree)" ;;
    *) why="the hook stopped before the checks (output: $status)" ;;
esac
echo "commit-gate: commit blocked: the pre-commit checks have not passed on the staged tree; $why. Commit only after it reports a pass (the commit then reuses it)." >&2
exit 2
