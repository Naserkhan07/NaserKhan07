#!/usr/bin/env bash
# Run a command on the newest main and push what it changed.
# Several workflows write to main, so if another one got there first, start over from its result.
# Usage: publish.sh "commit message" command [args...]
set -euo pipefail
message=$1; shift
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for attempt in 1 2 3 4 5 6; do
  git fetch --quiet origin main
  git reset --quiet --hard origin/main
  "$@"
  git add -A README.md assets arcade game
  if git diff --cached --quiet; then echo "Nothing changed."; exit 0; fi
  git commit --quiet -m "$message"
  if git push --quiet origin HEAD:main; then exit 0; fi
  sleep $((attempt * 2 + RANDOM % 4))
done
echo "Could not push after 6 tries." >&2
exit 1
