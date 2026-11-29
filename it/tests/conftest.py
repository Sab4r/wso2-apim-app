"""Shared fixtures: DCR client, OAuth2 token, MySQL connection, unique API names."""
import base64
import os
import time
import uuid

import pymysql
import pytest
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)  # self-signed wso2carbon.jks in the IT stack

APIM = os.environ.get("APIM_URL", "https://apim:9443").rstrip("/")
ADMIN_USER = os.environ.get("WSO2_ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ["WSO2_ADMIN_PASSWORD"]
SCOPES = "apim:api_view apim:api_create apim:api_publish apim:api_manage apim:subscribe"


@pytest.fixture(scope="session")
def http():
    s = requests.Session()
    s.verify = False
    return s


@pytest.fixture(scope="session")
def dcr_client(http):
    """Scenario 1a: Dynamic Client Registration against the Key Manager."""
    basic = base64.b64encode(f"{ADMIN_USER}:{ADMIN_PASSWORD}".encode()).decode()
    r = http.post(
        f"{APIM}/client-registration/v0.17/register",
        headers={"Authorization": f"Basic {basic}"},
        json={
            "callbackUrl": "www.example.com",
            "clientName": f"it-client-{uuid.uuid4().hex[:8]}",
            "owner": ADMIN_USER,
            "grantType": "password refresh_token client_credentials",
            "saasApp": True,
        },
        timeout=60,
    )
    assert r.status_code in (200, 201), f"DCR failed: {r.status_code} {r.text[:300]}"
    body = r.json()
    assert body.get("clientId") and body.get("clientSecret")
    return body


@pytest.fixture(scope="session")
def token(http, dcr_client):
    """Scenario 1b: OAuth2 password grant on /oauth2/token with the Publisher/DevPortal scopes."""
    r = http.post(
        f"{APIM}/oauth2/token",
        auth=(dcr_client["clientId"], dcr_client["clientSecret"]),
        data={"grant_type": "password", "username": ADMIN_USER, "password": ADMIN_PASSWORD, "scope": SCOPES},
        timeout=60,
    )
    assert r.status_code == 200, f"token failed: {r.status_code} {r.text[:300]}"
    body = r.json()
    assert "apim:api_create" in body.get("scope", "")
    return body["access_token"]


@pytest.fixture(scope="session")
def auth(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def db():
    conn = pymysql.connect(
        host=os.environ.get("MYSQL_HOST", "mysql"),
        user="apimadmin",
        password=os.environ["MYSQL_APIM_PASSWORD"],
        database="apim_db",
        connect_timeout=10,
        autocommit=True,
    )
    yield conn
    conn.close()


@pytest.fixture(scope="session")
def api_name():
    return f"ItPetstore{int(time.time())}"
