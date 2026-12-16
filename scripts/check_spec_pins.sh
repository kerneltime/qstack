#!/usr/bin/env bash
# Compare files with the pin file. Never writes pins: the coordinator does, on the property owner's approval.
# Usage: check_spec_pins.sh ROOT PINS [FILE...]
#   PINS is `sha256sum` output, relative to ROOT or absolute.
#   Each FILE, named as PINS names it, must be listed in PINS.
# Exit: 0 pins match, 1 mismatch or unpinned FILE, 2 usage.
# Adapted from hao-ai-lab/vstack scripts/check_spec_pins.sh (MIT, see ../NOTICE.md).
set -uo pipefail
if (($# < 2)); then
	echo 'Usage: check_spec_pins.sh ROOT PINS [FILE...]' >&2; exit 2
fi
cd "$1" || exit 1
pins=$2; shift 2
for f in "$@"; do
	# A pin line is 64 hex digits, two separator characters, then the name.
	if ! awk -v f="$f" 'substr($0, 67) == f { found = 1 } END { exit !found }' "$pins"; then
		echo "SPEC PIN MISSING: $f is not listed in $pins; run invalid" >&2; exit 1
	fi
done
if sha256sum --check --strict --quiet "$pins"; then
	echo "spec pins OK ($(wc -l <"$pins") files)"
else
	echo 'SPEC PIN MISMATCH: run invalid; property-owner decision and coordinator re-pin required' >&2
	exit 1
fi
