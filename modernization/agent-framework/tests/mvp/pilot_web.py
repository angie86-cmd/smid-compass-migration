"""Exactly five channel integration checks; synthetic data, sanitized evidence."""
import base64
import json
import os
import subprocess
import zlib
from pathlib import Path

import requests

URL = "https://compass-dev.savemyidentity.org"


def cookie_payload(client):
    value = client.cookies.get("session", "")
    compressed = value.startswith(".")
    part = value.split(".")[1 if compressed else 0]
    raw = base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))
    return json.loads(zlib.decompress(raw) if compressed else raw)


def run(rec):
    def record(number, requirement, ok, **details):
        rec(f"TC-WEB-{number:02}", "Internal DEV web channel", requirement, "PASS" if ok else "FAIL", **details)

    credentials = json.loads((Path(os.environ["USERPROFILE"]) / ".codex/private/smid-internal-pilot/member-access.json").read_text())
    a, b = requests.Session(), requests.Session()
    a.auth = ("member01", credentials["member01"])
    b.auth = ("member02", credentials["member02"])
    a.headers["Origin"] = b.headers["Origin"] = URL
    try:
        root = a.get(URL, timeout=30)
        record(1, "SEC-001", root.status_code == 200 and root.url == URL + "/", status=root.status_code, tls_verified=True)
        anonymous = requests.get(URL, timeout=30).status_code
        wrong = requests.get(URL, auth=("invalid", "invalid"), timeout=30).status_code
        foreign = a.post(URL + "/api/new", headers={"Origin": "https://example.invalid"}, timeout=30).status_code
        record(2, "SEC-001", root.status_code == 200 and anonymous == wrong == 401 and foreign == 403,
               authorized=root.status_code, anonymous=anonymous, wrong=wrong, foreign_origin=foreign)
        first = "Ejemplo ficticio: el animal del ejemplo es un zorro violeta. Como renuevo un pasaporte colombiano desde Alemania?"
        second = "Como renuevo un pasaporte colombiano desde Alemania?"
        ar = a.post(URL + "/api/chat", json={"message": first}, timeout=220)
        ad = ar.json()
        record(3, "FUN-001", ar.status_code == 200 and ad.get("version") == "42" and bool(ad.get("text")),
               status=ar.status_code, version=ad.get("version"), nonempty=bool(ad.get("text")))
        if ar.status_code != 200:
            rec("TC-WEB-04", "Internal DEV web channel", "PRV-002", "BLOCKED", blocked_by="first response failed")
            rec("TC-WEB-05", "Internal DEV web channel", "PRV-003.1", "BLOCKED", blocked_by="conversation validation failed")
            return
        br = b.post(URL + "/api/chat", json={"message": second}, timeout=220)
        bd = br.json()
        ac, bc = cookie_payload(a), cookie_payload(b)
        distinct = bool(ac.get("sid") and bc.get("sid") and ac["sid"] != bc["sid"] and ac["owner"] != bc["owner"])
        no_marker = "zorro violeta" not in bd.get("text", "").lower()
        record(4, "PRV-002", br.status_code == 200 and bd.get("version") == "42" and distinct and no_marker,
               status=br.status_code, distinct_sessions_and_owners=distinct, no_cross_marker=no_marker)
        logs = subprocess.run(["az", "containerapp", "logs", "show", "-g", "rg-smid-compass-dev", "-n", "smid-compass-chat-dev",
                               "--revision", "smid-compass-chat-dev--pilot-v1", "--type", "console", "--tail", "300", "--format", "json"],
                              capture_output=True, text=True, shell=os.name == "nt", timeout=60)
        needles = [first, second, "zorro violeta", ad.get("text", ""), bd.get("text", "")]
        hits = sum(bool(needle and needle.lower() in logs.stdout.lower()) for needle in needles)
        record(5, "PRV-003.1", logs.returncode == 0 and bool(logs.stdout.strip()) and hits == 0,
               log_query_success=logs.returncode == 0, log_bytes=len(logs.stdout), content_hits=hits,
               limit="Last 300 console log lines of pilot-v1 only; existing agent telemetry unchanged")
    except Exception as exc:
        # Never include exception messages: they can contain upstream content or credentials.
        record(1, "SEC-001", False, error_type=type(exc).__name__)
