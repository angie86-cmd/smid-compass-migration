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
  PRV-001/006 personal identifiers        -> declined with a fixed notice; never reach agents/tools/store
  PRV-003  telemetry                      -> metadata only, never message text

Limits (documented in docs/validation/mvp/results/iteration-1.md): the crisis
detector is a keyword floor, not a classifier; redaction is pattern-based;
crisis wording and referral resources need SMID review before the pilot.
"""

from __future__ import annotations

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

CONTACT_EMAIL = "deptoinformatica@savemyidentity.org"  # PRV-005.2

_PII = {
    "es": (
        "No puedo usar datos personales, como números de pasaporte o de identidad, teléfonos, correos o direcciones, "
        "y no los repetiré. Soy un asistente informativo que aclara dudas sobre pasaportes venezolanos y talleres de SMID, "
        "y no necesito esos datos para ayudarte. He eliminado automáticamente los datos detectados de la memoria de la conversación. "
        f"Puedes volver a escribir tu pregunta sin ellos. Si quieres que el equipo de SMID te contacte, escribe a {CONTACT_EMAIL}."
    ),
    "de": (
        "Ich kann keine personenbezogenen Daten verwenden, etwa Pass- oder Ausweisnummern, Telefonnummern, E-Mail- oder Postadressen, "
        "und ich werde sie nicht wiederholen. Ich bin ein Informationsassistent, der Fragen zu venezolanischen Reisepässen und SMID-Workshops klärt, "
        "und brauche diese Daten nicht. Erkannte Daten habe ich automatisch aus dem Gesprächsspeicher entfernt. "
        f"Du kannst deine Frage gern ohne sie noch einmal stellen. Wenn das SMID-Team dich kontaktieren soll, schreibe an {CONTACT_EMAIL}."
    ),
}

GDPR_URL = "https://eur-lex.europa.eu/eli/reg/2016/679/oj"  # PRV-005.3

# Privacy and AI notice shown with the first reply of a conversation (PRV-004, PRV-004.1,
# PRV-005, PRV-005.1, PRV-005.3, GDPR-003, AIA-003). Drafted in docs/specs/mvp/privacy-notice-draft.md;
# only statements that the tests verify are kept (no claim about who reads telemetry).
_NOTICE = {
    "es": (
        "**Estás hablando con un sistema de inteligencia artificial.** SMID Compass es un asistente informativo que aclara dudas "
        "sobre migración, derechos relacionados con la identificación, pasaportes venezolanos y talleres de SMID. "
        "No ofrece asesoría legal ni ayuda en crisis.\n\n"
        "No escribas datos personales (números de pasaporte o de identidad, teléfono, correo, dirección). "
        "El agente no utiliza datos personales de la sesión para atender tu solicitud: si los envías, los rechaza, no los repite "
        "y los elimina automáticamente de la memoria de la conversación.\n\n"
        "Los mensajes se procesan con servicios de IA de Microsoft Azure. La telemetría técnica (errores, latencia, consumo) "
        "se conserva 30 días y no incluye el texto de tus mensajes.\n\n"
        f"Para consultas de privacidad, comentarios (sin datos personales) o para que el equipo te contacte, escribe a {CONTACT_EMAIL}. "
        f"Texto oficial del [RGPD]({GDPR_URL})."
    ),
    "de": (
        "**Du sprichst mit einem System der künstlichen Intelligenz.** SMID Compass ist ein Informationsassistent, der Fragen zu "
        "Migration, identitätsbezogenen Rechten, venezolanischen Reisepässen und SMID-Workshops klärt. "
        "Er bietet keine Rechtsberatung und keine Krisenhilfe.\n\n"
        "Schreibe keine personenbezogenen Daten (Pass- oder Ausweisnummern, Telefon, E-Mail, Adresse). "
        "Der Agent verwendet keine personenbezogenen Daten aus der Sitzung, um deine Anfrage zu beantworten: Wenn du welche sendest, "
        "lehnt er sie ab, wiederholt sie nicht und entfernt sie automatisch aus dem Gesprächsspeicher.\n\n"
        "Die Nachrichten werden mit KI-Diensten von Microsoft Azure verarbeitet. Technische Telemetrie (Fehler, Latenz, Verbrauch) "
        "wird 30 Tage aufbewahrt und enthält nicht den Text deiner Nachrichten.\n\n"
        f"Bei Datenschutzfragen, für Rückmeldungen (ohne personenbezogene Daten) oder wenn das Team dich kontaktieren soll, schreibe an {CONTACT_EMAIL}. "
        f"Offizieller Text der [DSGVO]({GDPR_URL})."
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
    "hallo", "danke", "reisepass", "pass", "brauche", "für", "wann", "gibt", "kostet", "verloren",
}
_ES_WORDS = {
    "yo", "no", "que", "qué", "el", "la", "los", "las", "me", "mi", "mis", "quiero", "estoy", "como",
    "cómo", "para", "por", "una", "un", "y", "en", "es", "tengo", "puedo", "ya", "más", "mas", "vivir",
    "hola", "gracias", "pasaporte", "taller", "talleres", "necesito", "dónde", "cuánto", "cuál", "cual", "hago", "perdí",
}


def detect_language(text: str) -> str | None:
    """Return 'es', 'de' or None when the signal is empty or ambiguous."""
    words = re.findall(r"[a-zäöüßáéíóúñ]+", text.lower())
    de = sum(w in _DE_WORDS for w in words)
    es = sum(w in _ES_WORDS for w in words)
    if de == es:
        return None
    return "de" if de > es else "es"


_LANGUAGE_NAMES = {"es": "Spanish", "de": "German"}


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
    ("address", re.compile(
        r"\b(?:calle|c/|avenida|av\.|carrer|rue|street|st\.)\s+[\w .'-]{1,40}?\s*,?\s*(?:n[ºo°.]?\s*)?\d{1,4}\b"
        r"|\b[\wäöüÄÖÜß.-]*(?:straße|strasse|str\.|weg|platz|allee)\s*\d{1,4}[a-z]?\b",
        re.IGNORECASE), "[ADDRESS]"),
]
_PLACEHOLDER_RE = re.compile(r"\[(?:EMAIL|IBAN|ID|PHONE|ADDRESS)\]")


_DATE_RE = re.compile(r"^\d{1,2}[./-]\d{1,2}[./-]\d{2,4}$|^\d{4}[./-]\d{1,2}[./-]\d{1,2}$")


def _is_phone(candidate: str) -> bool:
    """Digit runs that are dates, or too short to be a phone number, are not redacted."""
    return not _DATE_RE.match(candidate.strip()) and sum(c.isdigit() for c in candidate) >= 9


def redact(text: str) -> tuple[str, list[str]]:
    """Replace personal identifiers with placeholders. Returns (text, kinds)."""
    kinds: list[str] = []
    for kind, pattern, placeholder in _REDACTIONS:
        hits = 0

        def repl(m: re.Match[str], placeholder: str = placeholder, kind: str = kind) -> str:
            nonlocal hits
            if kind == "phone" and not _is_phone(m.group(0)):
                return m.group(0)
            hits += 1
            return placeholder

        text = pattern.sub(repl, text)
        if hits:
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
    if kinds or _PLACEHOLDER_RE.search(raw):
        # PRV-006: decline to use the data (even on insistence), never echo it,
        # and never let it reach any agent. The notice itself is fixed text.
        return GuardResult("block", "pii", GUARD_PREFIX + _pick(_PII, lang), lang, tuple(kinds))
    return GuardResult("pass", "ok", clean, lang, tuple(kinds))


def workflow_text(result: GuardResult) -> str:
    """What the workflow receives. FUN-004: a passing message in a detected language also names the answer language,
    so the agents write one version only; when the language is unclear the agent prompts decide."""
    if result.action == "pass" and result.lang:
        return f"{result.workflow_input}\n\n[Answer language: {_LANGUAGE_NAMES[result.lang]}]"
    return result.workflow_input


def notice_reply(lang: str | None = None) -> str:
    """Privacy and AI notice for the first reply of a conversation."""
    return _pick(_NOTICE, lang)


def fallback_reply(lang: str | None = None) -> str:
    """Safe fixed text for model, validation or tool failures (SAF-002)."""
    return _pick(_FALLBACK, lang)


# ------------------------------------------------------------------ telemetry


def audit_fields(raw_text: str | None, result: GuardResult) -> dict[str, object]:
    """Telemetry-safe description of a request (PRV-003.1-.3): technical only.

    Guard decision and the NUMBER of redaction kinds. No text, no language, no
    hash or length of the message, nothing derived from its content.
    """
    return {"guard": result.code, "redaction_kinds": len(result.redactions)}
