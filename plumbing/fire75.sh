#!/usr/bin/env bash
# fire75.sh: after the hour of the plumbing, fire the ring clock routine once the circle closed 75%.
# Owner, 2026-12-29T00:25:25Z: "חווט את זה לplumbing כך שהטריגר יופעל בכל סגירה של 75% מעגל פלאמבינג"
# Reading: the circle is one UTC hour (pi = 30 minutes, as in plumbing hourly), so 75% = 3pi/2 = minute 45.
# Env: ROUTINE_FIRE_TOKEN (secret of environment .els), FIRE_URL. Prints no token.
set -uo pipefail
now=${NOW:-$(date -u +%s)}; at=$((now % 3600)); wait=$((2700 - at)); [ $wait -gt 0 ] || wait=0
echo "CHNK|circle|phase=$((at / 10))/360deg|close=270deg|wait=${wait}s"
if [ -z "${ROUTINE_FIRE_TOKEN:-}" ]; then echo "CHNK|fire|ring clock|WAIT|ROUTINE_FIRE_TOKEN"; exit 0; fi
[ $wait -eq 0 ] || ${SLEEP:-sleep} $wait
code=$(printf 'header = "Authorization: Bearer %s"\n' "$ROUTINE_FIRE_TOKEN" | curl -sS -K - -o /dev/null -w '%{http_code}' --max-time 60 -X POST "$FIRE_URL" \
  -H 'anthropic-version: 2023-06-01' -H 'Content-Type: application/json' -d '{"text":"plumbing circle closed 75%"}')
rc=$?; echo "CHNK|fire|ring clock|http=$code|curl_exit=$rc"
[ "$code" = 200 ]
