#!/bin/sh
# Post-deployment smoke tests (CDC E09) against the WSO2 APIM deployed by Argo CD.
#   BASE_URL=https://am.wso2.com WSO2_ADMIN_PASSWORD=... scripts/smoke-k8s.sh
# In Jenkins BASE_URL is a kubectl port-forward of the WSO2 service (read-only ServiceAccount);
# from a workstation it is the Gateway (https://am.wso2.com, minikube tunnel).
# Checks: (1) health  /services/Version -> 200
#         (2) business DCR client -> OAuth2 token -> GET /api/am/publisher/v4/apis -> 200
set -eu
BASE="${BASE_URL:-https://am.wso2.com}"
: "${WSO2_ADMIN_PASSWORD:?}"
USER_NAME="${WSO2_ADMIN_USER:-admin}"
CURL="curl -sk --max-time 30"
fail() { echo "[smoke] FAIL: $*" >&2; exit 1; }

code=$($CURL -o /dev/null -w '%{http_code}' "$BASE/services/Version")
[ "$code" = 200 ] || fail "health /services/Version returned $code"
echo "[smoke] 1/2 health OK (/services/Version = 200)"

dcr=$($CURL -u "$USER_NAME:$WSO2_ADMIN_PASSWORD" -H 'Content-Type: application/json' \
  -d "{\"callbackUrl\":\"www.example.com\",\"clientName\":\"smoke-$(date +%s)\",\"owner\":\"$USER_NAME\",\"grantType\":\"password client_credentials\",\"saasApp\":true}" \
  "$BASE/client-registration/v0.17/register")
cid=$(printf '%s' "$dcr" | sed -n 's/.*"clientId":"\([^"]*\)".*/\1/p')
csec=$(printf '%s' "$dcr" | sed -n 's/.*"clientSecret":"\([^"]*\)".*/\1/p')
[ -n "$cid" ] && [ -n "$csec" ] || fail "DCR registration failed"

tok=$($CURL -u "$cid:$csec" -d "grant_type=password&username=$USER_NAME&password=$WSO2_ADMIN_PASSWORD&scope=apim:api_view" \
  "$BASE/oauth2/token" | sed -n 's/.*"access_token":"\([^"]*\)".*/\1/p')
[ -n "$tok" ] || fail "OAuth2 token request failed"

code=$($CURL -o /dev/null -w '%{http_code}' -H "Authorization: Bearer $tok" "$BASE/api/am/publisher/v4/apis")
[ "$code" = 200 ] || fail "GET /api/am/publisher/v4/apis returned $code"
echo "[smoke] 2/2 business OK (DCR + token + Publisher API list = 200)"
