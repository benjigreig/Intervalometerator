#!/bin/bash
# Runs every lint check for the fork. One command, same locally and in CI (INTV-6).
#   scripts/lint.sh
# Uses the tools in .venv/ if it exists (see requirements-dev.txt), otherwise whatever is on PATH.
# Exits non-zero if either check fails. Both always run, so one report shows everything.

set -u
cd "$(dirname "$0")/.." || exit 2

if [[ -d .venv/bin ]]; then
	PATH="$PWD/.venv/bin:$PATH"
fi

status=0

echo '== ruff (Python)'
ruff check . || status=1

echo '== shellcheck (shell)'
# Warnings and errors only. The baseline of disabled codes is in .shellcheckrc.
shellcheck -S warning "Raspberry Pi/setup.sh" "Raspberry Pi/myIp.sh" || status=1

if [[ $status -eq 0 ]]; then
	echo 'All lint checks passed'
fi
exit $status
