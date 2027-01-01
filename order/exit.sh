#!/usr/bin/env bash
# exit.sh CMD... -- runs CMD and defines exit=$status; the pi cycle is a second field (owner, 2026-12-29 03:20Z: "תגדיר exit=$status או שתספור רק מחזורי pi ואז זה 0 ו1 לסירוגין").
# pi = 1800 s of UTC, as in the hourly plumbing, so the bit comes from the clock (NOW for a test) and no turn is counted. The bit never becomes the exit: an exit of 1 would stop every second cycle.
"$@"; status=$?; now=${NOW:-$(date -u +%s)}
echo "CHNK|exit|\$status=$status|255-\$status=$((255 - status))|pi=$((now / 1800 % 2))"; exit "$status"
