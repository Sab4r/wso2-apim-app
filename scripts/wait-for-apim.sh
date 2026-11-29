#!/bin/sh
# Active wait for WSO2 APIM readiness, with a timeout (CDC E05).
#   wait-for-apim.sh [base_url] [timeout_seconds]     e.g. wait-for-apim.sh https://localhost:9443 600
# Ready = /services/Version answers 200 AND the Publisher REST API answers (401 without token = server up).
BASE="${1:-https://localhost:9443}"
TIMEOUT="${2:-600}"
START=$(date +%s)
echo "[wait-for-apim] waiting for $BASE (timeout ${TIMEOUT}s)"
while :; do
  v=$(curl -sk -o /dev/null -w '%{http_code}' "$BASE/services/Version" || true)
  p=$(curl -sk -o /dev/null -w '%{http_code}' "$BASE/api/am/publisher/v4/apis" || true)
  if [ "$v" = 200 ] && { [ "$p" = 401 ] || [ "$p" = 200 ]; }; then
    echo "[wait-for-apim] ready after $(( $(date +%s) - START ))s (Version=$v, Publisher=$p)"
    exit 0
  fi
  if [ $(( $(date +%s) - START )) -ge "$TIMEOUT" ]; then
    echo "[wait-for-apim] TIMEOUT after ${TIMEOUT}s (Version=$v, Publisher=$p)" >&2
    exit 1
  fi
  sleep 5
done
