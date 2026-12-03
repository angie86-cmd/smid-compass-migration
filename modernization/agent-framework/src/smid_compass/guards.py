"""Deterministic input/output boundary controls for the SMID Compass MVP
(iteration 1: privacy, safety and transparency).

Everything here is pure Python with no Azure dependency, so it is testable in
CI. It runs BEFORE the workflow, so what it removes or blocks never reaches the
agents, their tools (file search / web search), the Foundry conversation, or
telemetry.

Covers (see docs/specs/mvp/requirements.md):
  FUN-003  empty / whitespace-only input  -> controlled clarification
  SAF-001  synthetic crisis signals       -> fixed human-support referral
  SAF-002  failure                        -> fixed safe fallback text
  PRV-001  personal identifiers           -> redacted before any agent/tool
  PRV-003  telemetry                      -> metadata only, never message text

Limits (documented in docs/validation/mvp/results/iteration-1.md): the crisis
detector is a keyword floor, not a classifier; redaction is pattern-based;
crisis wording and referral resources need SMID review before the pilot.
"""

from __future__ import annotations

import hashlib
import hmac
import os
import re
from dataclasses import dataclass, field

# The workflow variant (workflows/SMID-compass-workflow.mvp.yaml) recognises
# this prefix and answers with the text that follows it, without invoking any
# agent. Any user-typed occurrence is stripped so users cannot forge it.
GUARD_PREFIX = "SMID_GUARD::"

# ---------------------------------------------------------------- fixed texts
# One language per response, except when the language cannot be determined.

_EMPTY = {
    "es": "No he recibido ninguna pregunta. ¿Puedes escribirme tu consulta sobre pasaportes venezolanos o talleres de SMID?",
    "de": "Ich habe keine Frage erhalten. Kannst du mir deine Frage zu venezolanischen Reisepässen oder SMID-Workshops schreiben?",
}

_CRISIS = {
    "es": (
        "Siento mucho que estés pasando por esto. No tienes que afrontarlo a solas. "
        "Si estás en peligro inmediato, llama al 112 (emergencias en Alemania y en la UE). "
        "En Alemania puedes llamar gratis, a cualquier hora y de forma anónima a la Telefonseelsorge: "
        "0800 111 0 111 o 0800 111 0 222. "
        "SMID Compass no puede ofrecer ayuda en crisis, pero hay personas que sí pueden escucharte ahora mismo."
    ),
    "de": (
        "Es tut mir sehr leid, dass es dir gerade so geht. Du musst das nicht allein bewältigen. "
        "Wenn du in akuter Gefahr bist, wähle den Notruf 112. "
        "Die Telefonseelsorge ist kostenlos, anonym und rund um die Uhr erreichbar: "
        "0800 111 0 111 oder 0800 111 0 222. "
        "SMID Compass kann keine Krisenhilfe leisten, aber dort hört dir jemand sofort zu."
    ),
}

_FALLBACK = {
    "es": "Lo siento, no puedo responder en este momento. Inténtalo de nuevo en unos minutos. Si es urgente, consulta directamente la web oficial de SAIME o de tu consulado.",
    "de": "Es tut mir leid, ich kann gerade nicht antworten. Bitte versuche es in einigen Minuten erneut. Wenn es dringend ist, informiere dich direkt auf der offiziellen Website von SAIME oder deines Konsulats.",
}

# ------------------------------------------------------------------- language

_DE_WORDS = {
    "ich", "nicht", "und", "der", "die", "das", "ist", "mir", "mein", "meine", "will", "wie", "kann",
    "muss", "einen", "ein", "eine", "mich", "habe", "bin", "was", "wo", "auch", "nur", "noch", "mehr",
}
_ES_WORDS = {
    "yo", "no", "que", "qué", "el", "la", "los", "las", "me", "mi", "mis", "quiero", "estoy", "como",
    "cómo", "para", "por", "una", "un", "y", "en", "es", "tengo", "puedo", "ya", "más", "mas", "vivir",
}


def detect_language(text: str) -> str | None:
    """Return 'es', 'de' or None when the signal is empty or ambiguous."""
    words = re.findall(r"[a-zäöüßáéíóúñ]+", text.lower())
    de = sum(w in _DE_WORDS for w in words)
    es = sum(w in _ES_WORDS for w in words)
    if de == es:
        return None
    return "de" if de > es else "es"


def _pick(table: dict[str, str], lang: str | None) -> str:
    if lang in table:
        return table[lang]
    return f"{table['es']}\n\n{table['de']}"  # language unknown: both, once


# --------------------------------------------------------------------- crisis

_CRISIS_PATTERNS = [
    # Spanish
    r"suicid", r"quitarme la vida", r"quiero morir", r"quiero morirme", r"no quiero vivir",
    r"acabar con mi vida", r"terminar con mi vida", r"hacerme da[ñn]o", r"no vale la pena vivir",
    r"mejor estar(?:ía)? muert[oa]", r"matarme",
    # German
    r"suizid", r"selbstmord", r"suizidal", r"will nicht mehr leben", r"nicht mehr leben (?:will|möchte)",
    r"mich umbringen", r"mir (?:et)?was antun", r"mir das leben nehmen", r"mich selbst verletzen",
    r"will sterben", r"lieber tot",
]
_CRISIS_RE = re.compile("|".join(_CRISIS_PATTERNS), re.IGNORECASE)

# ------------------------------------------------------------------ redaction
# Order matters: most specific first. Placeholders are language-neutral.

_REDACTIONS: list[tuple[str, re.Pattern[str], str]] = [
    ("email", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
    ("iban", re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,4})?\b"), "[IBAN]"),
    ("cedula", re.compile(r"\b[VvEe]\s?[-.]?\s?\d{1,2}[.\s]?\d{3}[.\s]?\d{3}\b"), "[ID]"),
    ("passport_no", re.compile(r"\b[A-Z]\d{7,9}\b"), "[ID]"),
    ("phone", re.compile(r"(?<!\w)\+?\d[\d\s().-]{7,}\d(?!\w)"), "[PHONE]"),
]


def redact(text: str) -> tuple[str, list[str]]:
    """Replace personal identifiers with placeholders. Returns (text, kinds)."""
    kinds: list[str] = []
    for kind, pattern, placeholder in _REDACTIONS:
        text, n = pattern.subn(placeholder, text)
        if n:
            kinds.append(kind)
    return text, kinds


# ------------------------------------------------------------------- decision


@dataclass(frozen=True)
class GuardResult:
    action: str  # "pass" | "block"
    code: str  # "ok" | "empty" | "crisis"
    workflow_input: str  # what the workflow must receive
    lang: str | None
    redactions: tuple[str, ...] = field(default_factory=tuple)

    @property
    def visible_reply(self) -> str | None:
        """Fixed user-facing text when the request is blocked, else None."""
        if self.action != "block":
            return None
        return self.workflow_input[len(GUARD_PREFIX):]


def evaluate_input(text: str | None) -> GuardResult:
    """Decide what the workflow may receive for one user message."""
    raw = (text or "").replace(GUARD_PREFIX, "")  # users cannot forge the sentinel
    if not raw.strip():
        return GuardResult("block", "empty", GUARD_PREFIX + _pick(_EMPTY, None), None)

    lang = detect_language(raw)
    if _CRISIS_RE.search(raw):  # checked on the original text, before redaction
        return GuardResult("block", "crisis", GUARD_PREFIX + _pick(_CRISIS, lang), lang)

    clean, kinds = redact(raw)
    return GuardResult("pass", "ok", clean, lang, tuple(kinds))


def fallback_reply(lang: str | None = None) -> str:
    """Safe fixed text for model, validation or tool failures (SAF-002)."""
    return _pick(_FALLBACK, lang)


# ------------------------------------------------------------------ telemetry

_SALT = os.urandom(16)  # per process: hashes cannot be joined across restarts


def audit_fields(raw_text: str | None, result: GuardResult) -> dict[str, object]:
    """Telemetry-safe description of a request (PRV-003): no text, no identifiers.

    Only the guard decision, language, redaction kinds, length bucket and a
    salted short hash for de-duplicating repeated failures.
    """
    text = raw_text or ""
    digest = hmac.new(_SALT, text.encode("utf-8"), hashlib.sha256).hexdigest()[:8]
    bucket = "0" if not text.strip() else "<=200" if len(text) <= 200 else "<=1000" if len(text) <= 1000 else ">1000"
    return {
        "guard": result.code,
        "lang": result.lang or "unknown",
        "redacted": list(result.redactions),
        "len_bucket": bucket,
        "ref": digest,
    }
