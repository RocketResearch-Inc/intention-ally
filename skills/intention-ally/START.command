#!/bin/sh
set -eu
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
if sh "$base/START.sh" "$@"; then
 printf '\n%s\n' 'Setup finished. Reload Codex or Claude Code, then ask: Use Intention Ally to set up this chat.'
else
 result=$?
 printf '\n%s\n' 'Setup did not finish. Read the message above; no review or monitoring was started.'
 printf '%s' 'Press Return to close. '; read -r answer
 exit "$result"
fi
printf '%s' 'Press Return to close. '; read -r answer
