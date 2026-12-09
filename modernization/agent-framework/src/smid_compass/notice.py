"""Privacy and AI notice in the first reply (PRV-004/.1, PRV-005/.1/.3, GDPR-003, AIA-003).

Users reach the agent through Foundry's own chat (Playground, then the published
link), so the only text SMID controls is the agent's reply. This module wraps the
host's native workflow event stream, like fallback.py, and puts the fixed notice in
front of the text of the first message of the first reply of a conversation:
the same message item, in streaming (first delta, `done` texts and the final
snapshot) and in non-streaming responses, which are built from the same stream.

No notice when: the request continues a conversation (`previous_response_id`,
`conversation`, or an assistant turn already in the input), or the message is a
crisis signal (SAF-001: the support referral stays first and unchanged). A crisis
opener therefore means the notice is not shown later in that conversation; this is
a decision for SMID, recorded in the results.
"""

from __future__ import annotations

import copy
from collections.abc import AsyncGenerator, AsyncIterator, Callable
from typing import Any

from .fallback import _input_text
from .guards import SUPPORTED, detect_language, evaluate_input, notice_reply

SEPARATOR = "\n\n---\n\n"
ALL_NOTICES = {notice_reply(lang) for lang in SUPPORTED} | {notice_reply(None)}


def strip_notice(text: str) -> str:
    """An answer without the privacy notice the host put in front of the first reply of a conversation."""
    head, sep, rest = text.partition(SEPARATOR)
    return rest if sep and head in ALL_NOTICES else text


def _has_assistant_turn(value: Any) -> bool:
    if isinstance(value, list):
        return any(_has_assistant_turn(v) for v in value)
    return isinstance(value, dict) and value.get("role") == "assistant"


def notice_text(request: Any, context: Any) -> str | None:
    """The notice to prepend, or None when this request must not carry it."""
    get = request.get if hasattr(request, "get") else (lambda _k, _d=None: None)
    if get("previous_response_id") or get("conversation") or getattr(context, "conversation_id", None):
        return None
    if _has_assistant_turn(get("input")):
        return None
    text = _input_text(request)
    if evaluate_input(text).code == "crisis":
        return None
    return notice_reply(detect_language(text)) + SEPARATOR


def _prefix_content(content: Any, notice: str) -> None:
    for part in content or []:
        if isinstance(part, dict) and part.get("type") == "output_text" and isinstance(part.get("text"), str):
            part["text"] = notice + part["text"]


def with_notice(
    response_events: Callable[..., AsyncIterator[Any]],
) -> Callable[..., AsyncGenerator[Any, None]]:
    """Wrap `NativeResponsesWorkflow.response_events`: notice before the first message text."""

    async def noticed(request: Any, context: Any, cancellation_signal: Any) -> AsyncGenerator[Any, None]:
        notice = notice_text(request, context)
        first_id: str | None = None
        delta_done = False
        async for event in response_events(request, context, cancellation_signal):
            if notice is None or not hasattr(event, "get"):
                yield event
                continue
            kind = event.get("type")
            event = copy.deepcopy(dict(event))
            item = event.get("item") or {}
            if kind == "response.output_item.added" and first_id is None and item.get("type") == "message":
                first_id = item.get("id")
            elif event.get("item_id") == first_id and first_id is not None:
                if kind == "response.output_text.delta" and not delta_done:
                    event["delta"] = notice + event.get("delta", "")
                    delta_done = True
                elif kind == "response.output_text.done" and isinstance(event.get("text"), str):
                    event["text"] = notice + event["text"]
                elif kind == "response.content_part.done":
                    _prefix_content([event.get("part")], notice)
            elif kind == "response.output_item.done" and first_id is not None and item.get("id") == first_id:
                _prefix_content(item.get("content"), notice)
            elif kind in ("response.completed", "response.incomplete") and first_id is not None:
                for out in (event.get("response") or {}).get("output") or []:
                    if out.get("id") == first_id:
                        _prefix_content(out.get("content"), notice)
                        break
            yield event

    return noticed


def install_notice(server: Any) -> None:
    """Wrap the server's native workflow stream. Fails loudly if the library changes shape."""
    native = getattr(server, "_native_workflow", None)
    if native is None or not hasattr(native, "response_events"):
        raise RuntimeError("PRV-004: native workflow stream not found; the notice would not be shown.")
    native.response_events = with_notice(native.response_events)
