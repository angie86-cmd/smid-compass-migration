"""Safe fallback for Hosted failures (SAF-002.1).

The Responses host reports any dependency failure (model, tool, workflow
state) as a terminal `response.failed` event with a generic error and no
user-facing text. Neither the hosting library nor the workflow YAML offers a
hook for a fallback, so this module wraps the host's native workflow event
stream: a terminal `response.failed` (or an exception that escapes the
stream) is replaced by one approved fixed message followed by
`response.completed`. Works for streaming and non-streaming requests because
both are served from the same event stream.

Only the exception class reaches the logs (PRV-003). The failed event's own
message is never forwarded, as it may carry internal detail.
"""

from __future__ import annotations

import logging
from collections.abc import AsyncGenerator, AsyncIterator, Callable
from typing import Any

from azure.ai.agentserver.responses.streaming import ResponseEventStream

from .guards import detect_language, fallback_reply

audit_log = logging.getLogger("smid_compass.audit")


def _input_text(request: Any) -> str:
    """Best-effort plain text of the request input, for language selection only."""
    value = request.get("input") if hasattr(request, "get") else None
    parts: list[str] = []

    def walk(v: Any) -> None:
        if isinstance(v, str):
            parts.append(v)
        elif isinstance(v, list):
            for item in v:
                walk(item)
        elif isinstance(v, dict):
            for key in ("content", "text"):
                if key in v:
                    walk(v[key])

    walk(value)
    return " ".join(parts)


def _message_events(stream: ResponseEventStream, text: str) -> list[Any]:
    item = stream.add_output_item_message()
    events = [item.emit_added()]
    events.extend(item.text_content(text))
    events.append(item.emit_done())
    return events


def _renumber(events: list[Any], start: int) -> list[Any]:
    out = []
    for offset, event in enumerate(events):
        payload = dict(event)
        payload["sequence_number"] = start + offset
        out.append(payload)
    return out


def fallback_events(request: Any, failed_event: dict[str, Any] | None, next_sequence: int, *, started: bool) -> list[Any]:
    """Events that replace a failure: the fixed text and a completed terminal."""
    text = fallback_reply(detect_language(_input_text(request)))
    snapshot = dict((failed_event or {}).get("response") or {})
    response_id = snapshot.get("id") or "caresp_fallback"
    for key in ("error", "incomplete_details", "usage", "completed_at", "failed_at"):
        snapshot.pop(key, None)
    snapshot["status"] = "in_progress"
    stream = ResponseEventStream(response_id=response_id, response=snapshot) if snapshot.get("id") else ResponseEventStream(
        response_id=response_id, request=request
    )
    # The builder's state machine requires created/in_progress first. When the
    # client already received them from the failed stream, build them and drop them.
    lifecycle = [stream.emit_created(), stream.emit_in_progress()]
    events: list[Any] = [] if started else lifecycle
    events.extend(_message_events(stream, text))
    events.append(stream.emit_completed())
    return _renumber(events, next_sequence)


def with_safe_fallback(
    response_events: Callable[..., AsyncIterator[Any]],
) -> Callable[..., AsyncGenerator[Any, None]]:
    """Wrap `NativeResponsesWorkflow.response_events` with the SAF-002.1 fallback."""

    async def safe(request: Any, context: Any, cancellation_signal: Any) -> AsyncGenerator[Any, None]:
        last_sequence = -1
        started = False
        inner = response_events(request, context, cancellation_signal)
        try:
            async for event in inner:
                kind = event.get("type") if hasattr(event, "get") else None
                if kind == "response.failed":
                    audit_log.warning("hosted failure replaced by fallback (reason=failed_event)")
                    for replacement in fallback_events(request, event, last_sequence + 1, started=True):
                        yield replacement
                    return
                if kind in ("response.created", "response.in_progress"):
                    started = True
                seq = event.get("sequence_number") if hasattr(event, "get") else None
                if isinstance(seq, int):
                    last_sequence = seq
                yield event
        except Exception as exc:  # noqa: BLE001 - any escape must become the safe text
            audit_log.warning("hosted failure replaced by fallback (reason=%s)", type(exc).__name__)
            for replacement in fallback_events(request, None, last_sequence + 1, started=started):
                yield replacement
        finally:
            aclose = getattr(inner, "aclose", None)
            if aclose is not None:
                await aclose()

    return safe


def install_safe_fallback(server: Any) -> None:
    """Wrap the server's native workflow stream. Fails loudly if the library changes shape."""
    native = getattr(server, "_native_workflow", None)
    if native is None or not hasattr(native, "response_events"):
        raise RuntimeError("SAF-002.1: native workflow stream not found; fallback would not be active.")
    native.response_events = with_safe_fallback(native.response_events)
