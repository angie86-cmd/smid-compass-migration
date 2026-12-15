"""Internal DEV adapter. Never logs content, credentials or upstream errors."""
import hashlib
import hmac
import logging
import os
import secrets
import sqlite3
import threading
import time
from datetime import timedelta

import requests
from azure.identity import ManagedIdentityCredential
from flask import Flask, Response, g, jsonify, request, session

logging.disable(logging.CRITICAL)
app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config.update(SECRET_KEY=os.environ["SESSION_SECRET"], SESSION_COOKIE_SECURE=True,
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Strict",
                  PERMANENT_SESSION_LIFETIME=timedelta(hours=4), MAX_CONTENT_LENGTH=16000)
BASE = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass/agents/smid-compass-agent-framework"
credential = ManagedIdentityCredential()
slots = threading.BoundedSemaphore(2)
state_lock = threading.Lock()
busy_owners = set()
LIMIT_DB = os.environ.get("LIMIT_DB", "/tmp/smid-pilot-limits.sqlite")
with sqlite3.connect(LIMIT_DB) as db:
    db.execute("CREATE TABLE IF NOT EXISTS limits (scope TEXT, bucket INTEGER, period INTEGER, count INTEGER, PRIMARY KEY(scope,bucket,period))")


def budget(owner, new_session):
    """Atomic global and browser quotas. No IP, messages or answers are stored."""
    now = int(time.time())
    rules = [("global", 60, 6), ("global", 3600, 60), ("global", 86400, 300),
             (owner, 60, 3), (owner, 86400, 30)]
    if new_session:
        rules.append(("sessions", 86400, 100))
    with sqlite3.connect(LIMIT_DB, timeout=5) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM limits WHERE (bucket+1)*period < ?", (now - 86400,))
        for scope, period, maximum in rules:
            row = db.execute("SELECT count FROM limits WHERE scope=? AND bucket=? AND period=?", (scope, now // period, period)).fetchone()
            if row and row[0] >= maximum:
                return False
        for scope, period, maximum in rules:
            db.execute("INSERT INTO limits VALUES(?,?,?,1) ON CONFLICT(scope,bucket,period) DO UPDATE SET count=count+1", (scope, now // period, period))
    return True


@app.before_request
def authorize():
    if request.path == "/healthz":
        return None
    if not session.get("owner"):
        session.clear()
        session["owner"] = secrets.token_hex(32)
        session.permanent = True
    g.user = hmac.new(app.secret_key.encode(), session["owner"].encode(), hashlib.sha256).hexdigest()
    if request.method == "POST" and request.headers.get("Origin") != "https://compass-dev.savemyidentity.org":
        return jsonify(error="Unauthorized origin"), 403


@app.after_request
def secure(response):
    response.headers.update({"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                             "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
                             "Strict-Transport-Security": "max-age=31536000",
                             "Content-Security-Policy": "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src 'self'; frame-ancestors 'none'"})
    return response


def upstream(method, path, body=None):
    token = credential.get_token("https://ai.azure.com/.default").token
    response = requests.request(method, BASE + path + "?api-version=v1", json=body,
                                headers={"Authorization": "Bearer " + token, "x-ms-user-identity": g.user}, timeout=180)
    response.raise_for_status()
    return response.json()


@app.get("/healthz")
def health():
    return jsonify(status="ok")


@app.get("/")
def index():
    return Response('<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SMID Compass</title><link rel="stylesheet" href="/static/assets/main-react-app.css"><body><div id="react-root"></div><script type="module" src="/static/assets/main-react-app.js"></script></body></html>', mimetype="text/html")


@app.post("/api/new")
def new_chat():
    # Keep browser identity and quotas; only the conversation is reset.
    session.pop("sid", None)
    session.pop("previous", None)
    return jsonify(ok=True)


@app.post("/api/chat")
def chat():
    if not request.is_json:
        return jsonify(error="JSON required"), 415
    body = request.get_json(silent=True) or {}
    message = body.get("message")
    if not isinstance(message, str) or not message.strip() or len(message) > 4000:
        return jsonify(error="Message required, maximum 4000 characters"), 400
    with state_lock:
        if g.user in busy_owners or not slots.acquire(blocking=False):
            return jsonify(error="Ocupado / Busy"), 429, {"Retry-After": "60"}
        busy_owners.add(g.user)
    try:
        if not budget(g.user, not session.get("sid")):
            return jsonify(error="Limite del piloto / Pilot usage limit"), 429, {"Retry-After": "60"}
        # Fail closed if idle-session routing could resolve to another version.
        agent = upstream("GET", "")
        if str(agent.get("versions", {}).get("latest", {}).get("version")) != "42":
            raise ValueError("Version changed")
        if not session.get("sid"):
            sid = "pilot_" + secrets.token_hex(24)
            created = upstream("POST", "/endpoint/sessions", {"agent_session_id": sid,
                "version_indicator": {"type": "version_ref", "agent_version": "42"}})
            session["sid"] = created.get("agent_session_id", sid)
        payload = {"input": message, "stream": False, "store": True, "agent_session_id": session["sid"]}
        if session.get("previous"):
            payload["previous_response_id"] = session["previous"]
        result = upstream("POST", "/endpoint/protocols/openai/responses", payload)
        if str(result.get("agent_reference", {}).get("version")) != "42":
            raise ValueError("Version mismatch")
        text = "\n".join(c.get("text", "") for o in result.get("output", []) for c in o.get("content", []) if c.get("type") == "output_text")
        if not text or not result.get("id"):
            raise ValueError("No response")
        session["previous"] = result["id"]
        return jsonify(text=text, version="42")
    except Exception:
        session.pop("sid", None)
        session.pop("previous", None)
        return jsonify(error="Servicio no disponible / Service unavailable. Nueva conversación / New conversation"), 503
    finally:
        with state_lock:
            busy_owners.discard(g.user)
        slots.release()
