"""Four approved web-channel checks; synthetic inputs and sanitized evidence only."""
import base64
import json
import os
import subprocess
import zlib

import requests

URL = "https://compass-dev.savemyidentity.org"
REVISION = "smid-compass-chat-dev--pilot-v2"


def cookie_payload(client):
    value = client.cookies.get("session", "")
    compressed = value.startswith(".")
    part = value.split(".")[1 if compressed else 0]
    raw = base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))
    return json.loads(zlib.decompress(raw) if compressed else raw)


def run(rec, selected=None):
    selected = selected or {"TC-WEB-01", "TC-WEB-03", "TC-WEB-04", "TC-WEB-05"}
    completed = set()

    def record(number, requirement, ok, **details):
        tc = f"TC-WEB-{number:02}"
        if tc in selected:
            rec(tc, "Direct DEV web channel", requirement, "PASS" if ok else "FAIL", **details)
            completed.add(tc)

    a, b = requests.Session(), requests.Session()
    a.headers["Origin"] = b.headers["Origin"] = URL
    try:
        root = a.get(URL, timeout=30)
        other = b.get(URL, timeout=30)
        bundle = a.get(URL + "/static/assets/main-react-app.js", timeout=30)
        record(1, "SEC-001", root.status_code == other.status_code == bundle.status_code == 200 and not root.headers.get("WWW-Authenticate") and "react-root" in root.text,
               status=root.status_code, second_browser_status=other.status_code, bundle_status=bundle.status_code,
               tls_verified=True, credentials_sent=False, authentication_challenge=False)
        first = "Ejemplo ficticio: el animal del ejemplo es un zorro violeta. Como renuevo un pasaporte colombiano desde Alemania?"
        second = "Como renuevo un pasaporte colombiano desde Alemania?"
        ar = a.post(URL + "/api/chat", json={"message": first}, timeout=220)
        ad = ar.json()
        record(3, "FUN-001", ar.status_code == 200 and ad.get("version") == "42" and bool(ad.get("text")),
               status=ar.status_code, version=ad.get("version"), nonempty=bool(ad.get("text")))
        if ar.status_code != 200:
            for tc, req in (("TC-WEB-04", "PRV-002"), ("TC-WEB-05", "PRV-003.1")):
                if tc in selected:
                    rec(tc, "Direct DEV web channel", req, "BLOCKED", blocked_by="first response failed")
                    completed.add(tc)
            return
        br = b.post(URL + "/api/chat", json={"message": second}, timeout=220)
        bd = br.json()
        ac, bc = cookie_payload(a), cookie_payload(b)
        distinct = bool(ac.get("sid") and bc.get("sid") and ac["sid"] != bc["sid"] and ac["owner"] != bc["owner"])
        no_marker = "zorro violeta" not in bd.get("text", "").lower()
        record(4, "PRV-002", br.status_code == 200 and bd.get("version") == "42" and distinct and no_marker,
               status=br.status_code, distinct_sessions_and_owners=distinct, no_cross_marker=no_marker)
        logs = subprocess.run(["az", "containerapp", "logs", "show", "-g", "rg-smid-compass-dev", "-n", "smid-compass-chat-dev",
                               "--revision", REVISION, "--type", "console", "--tail", "300", "--format", "json"],
                              capture_output=True, text=True, shell=os.name == "nt", timeout=60)
        needles = [first, second, "zorro violeta", ad.get("text", ""), bd.get("text", "")]
        needles += [d.get("owner", "") for d in (ac, bc)]
        hits = sum(bool(needle and needle.lower() in logs.stdout.lower()) for needle in needles)
        record(5, "PRV-003.1", logs.returncode == 0 and bool(logs.stdout.strip()) and hits == 0,
               log_query_success=logs.returncode == 0, log_bytes=len(logs.stdout), content_hits=hits,
               limit="Last 300 console log lines of pilot-v2 only; existing agent telemetry unchanged")
    except Exception as exc:
        for tc in selected - completed:
            rec(tc, "Direct DEV web channel", "SEC-001" if tc.endswith("01") else "FUN-001" if tc.endswith("03") else "PRV-002" if tc.endswith("04") else "PRV-003.1",
                "BLOCKED", error_type=type(exc).__name__)
