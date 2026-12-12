#!/usr/bin/env bash
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")/.." && pwd)"
test_dir="$(mktemp -d)"
trap 'rm -rf "$test_dir"' EXIT
for name in adc_math clock command; do
  cc -std=c99 -Wall -Wextra -Werror "$repo_dir/tests/firmware/$name.c" -o "$test_dir/$name"
  "$test_dir/$name"
done
printf 'Passed sign-extension, 25-pulse/interrupt-state, and bounded command-parser tests.\n'
