"""Integration scenarios (CDC E05) against WSO2 APIM + MySQL started by docker compose.

1. DCR client -> token (Key Manager) -> create an API with the Publisher REST API v4 -> row exists in AM_API (MySQL)
2. Publish the API -> visible through the DevPortal REST API
3. Controlled failures: no token -> 401 ; invalid payload -> 400
"""
import time

import pytest

from conftest import APIM

PUBLISHER = f"{APIM}/api/am/publisher/v4"
DEVPORTAL = f"{APIM}/api/am/devportal/v3"

state = {}


def api_payload(name):
    return {
        "name": name,
        "context": f"/{name.lower()}",
        "version": "1.0.0",
        "description": "Created by the integration tests",
        "policies": ["Unlimited"],
        "endpointConfig": {
            "endpoint_type": "http",
            "production_endpoints": {"url": "http://mockserver:1080/petstore"},
            "sandbox_endpoints": {"url": "http://mockserver:1080/petstore"},
        },
        "operations": [{"target": "/pets", "verb": "GET", "authType": "Application & Application User",
                        "throttlingPolicy": "Unlimited"}],
    }


def test_1_create_api_persists_in_mysql(http, auth, db, api_name):
    r = http.post(f"{PUBLISHER}/apis", headers=auth, json=api_payload(api_name), timeout=60)
    assert r.status_code == 201, f"{r.status_code} {r.text[:300]}"
    api = r.json()
    assert api["name"] == api_name and api["lifeCycleStatus"] == "CREATED"
    state["api_id"] = api["id"]

    with db.cursor() as cur:
        cur.execute("SELECT API_UUID, API_NAME, API_VERSION, CONTEXT FROM AM_API WHERE API_NAME = %s", (api_name,))
        rows = cur.fetchall()
    assert len(rows) == 1, f"expected 1 row in AM_API for {api_name}, got {rows}"
    assert rows[0][0] == api["id"]
    assert rows[0][2] == "1.0.0"


def test_2_published_api_visible_in_devportal(http, auth, api_name):
    api_id = state.get("api_id")
    assert api_id, "scenario 1 did not create the API"
    r = http.post(f"{PUBLISHER}/apis/change-lifecycle", headers=auth,
                  params={"apiId": api_id, "action": "Publish"}, timeout=60)
    assert r.status_code == 200, f"{r.status_code} {r.text[:300]}"

    found = None
    for _ in range(20):  # the DevPortal index is updated asynchronously
        r = http.get(f"{DEVPORTAL}/apis", headers=auth, params={"query": f"name:{api_name}"}, timeout=60)
        assert r.status_code == 200, f"{r.status_code} {r.text[:300]}"
        found = next((a for a in r.json().get("list", []) if a["id"] == api_id), None)
        if found:
            break
        time.sleep(3)
    assert found, f"{api_name} not visible in the DevPortal"
    detail = http.get(f"{DEVPORTAL}/apis/{api_id}", headers=auth, timeout=60)
    assert detail.status_code == 200 and detail.json()["lifeCycleStatus"] == "PUBLISHED"


def test_3a_create_without_token_is_rejected_401(http, api_name):
    r = http.post(f"{PUBLISHER}/apis", json=api_payload(api_name + "NoAuth"), timeout=60)
    assert r.status_code == 401


def test_3b_create_with_invalid_payload_is_rejected_400(http, auth):
    r = http.post(f"{PUBLISHER}/apis", headers=auth, json={"name": "", "context": "no-version"}, timeout=60)
    assert r.status_code == 400, f"{r.status_code} {r.text[:300]}"
