#!/usr/bin/env bash
# Find the test file that creates an unwanted file or directory.
# Usage: find-polluter.sh <path-to-check> <test-glob> [runner...]
# Example: find-polluter.sh '.git' 'src/**/*.test.ts' bun test
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: $0 <path-to-check> <test-glob> [runner...]" >&2
  echo "Example: $0 '.git' 'src/**/*.test.ts' bun test" >&2
  exit 2
fi

pollution=$1
pattern=${2#./}
shift 2
if [ $# -eq 0 ]; then
  set -- npm test
fi

if [ -e "$pollution" ]; then
  echo "$pollution already exists; remove it and rerun." >&2
  exit 2
fi

# find -path cannot match '**/' against zero directories, so also try the
# pattern with '**/' removed to cover files directly under the base.
files=$(find . \( -path "./$pattern" -o -path "./${pattern//\*\*\//}" \) -type f | sort -u)
if [ -z "$files" ]; then
  echo "No test files match $pattern" >&2
  exit 2
fi
total=$(printf '%s\n' "$files" | wc -l | tr -d ' ')
echo "Checking $total test files for $pollution with: $*"

count=0
while IFS= read -r file; do
  count=$((count + 1))
  echo "[$count/$total] $file"
  "$@" "$file" >/dev/null 2>&1 || true
  if [ -e "$pollution" ]; then
    echo "Polluter: $file created $pollution"
    ls -la "$pollution"
    exit 1
  fi
done <<<"$files"

echo "No test created $pollution."
