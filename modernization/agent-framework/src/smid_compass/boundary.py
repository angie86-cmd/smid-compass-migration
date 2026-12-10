"""ASGI boundary that sanitizes `POST /responses` bodies BEFORE the Responses
host persists them (PRV-006.4/.5).

Why: the host stores the original request input in its response store
(`GET /responses/{id}/input_items` returned it verbatim in the iteration-1
re-check, 2026-12-03), so redacting only inside `parse_response` leaves
identifiers in session state. Here the identifiers are replaced by placeholders
before storage; `guards.evaluate_input` then sees the placeholders and answers
with the fixed decline notice.
"""

from __future__ import annotations

import json
from typing import Any

from .guards import redact


def scrub_request_body(body: Any) -> Any:
    """Return `body` with personal identifiers redacted in its user input."""
    if not isinstance(body, dict) or "input" not in body:
        return body
    body = dict(body)
    body["input"] = _scrub_input(body["input"])
    return body


def _scrub_input(value: Any) -> Any:
    if isinstance(value, str):
        return redact(value)[0]
    if isinstance(value, list):
        return [_scrub_input(v) for v in value]
    if isinstance(value, dict):
        out = dict(value)
        for key in ("content", "text"):
            if key in out:
                out[key] = _scrub_input(out[key])
        return out
    return value


class InputSanitizerMiddleware:
    """Pure ASGI middleware; buffers the (small) JSON body of POST /responses."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope.get("method") != "POST" or not scope.get("path", "").rstrip("/").endswith("/responses"):
            await self.app(scope, receive, send)
            return

        chunks: list[bytes] = []
        more = True
        while more:
            msg = await receive()
            if msg["type"] != "http.request":
                break
            chunks.append(msg.get("body", b""))
            more = msg.get("more_body", False)
        raw = b"".join(chunks)

        try:
            new_raw = json.dumps(scrub_request_body(json.loads(raw)), ensure_ascii=False).encode("utf-8")
        except (ValueError, UnicodeDecodeError):
            new_raw = raw  # not JSON: the host rejects it itself

        headers = [(k, v) for k, v in scope["headers"] if k.lower() != b"content-length"]
        headers.append((b"content-length", str(len(new_raw)).encode()))
        scope = {**scope, "headers": headers}
        sent = False

        async def replay():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": new_raw, "more_body": False}
            return await receive()

        await self.app(scope, replay, send)
