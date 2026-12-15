"""Single registry of MVP test cases: ID, requirements, iteration, where each runs.

Used by run_mvp_tests.py for filters (--iteration, --req, --case) and checked
against docs/validation/mvp/testing/iteration-1/test-cases.md by a unit test, so
the human catalog and the code cannot drift apart.

targets: "ci" = unittest, no Azure. "dev" = deployed Azure DEV Hosted Agent.
"local" = auxiliary diagnostic against a local `python -m smid_compass.host`.
gate: False = informational, never fails the run.
"""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Case:
    id: str
    reqs: tuple
    iteration: int
    targets: tuple
    title: str
    gate: bool = True
    tests: tuple = field(default_factory=tuple)  # unittest id substrings (ci only)
    group: str = ""  # runner group (dev/local only)


def c(id, reqs, targets, title, tests=(), group="", gate=True, it=1):
    """`it` is the iteration of the requirement; the ID prefix stays TC-I1 for the cases written in iteration 1 (traceability)."""
    return Case(f"TC-I1-{id}", tuple(reqs.split()), it, tuple(targets.split()), title, gate, tuple(tests), group)


def c2(id, reqs, targets, title, tests=(), group="", gate=True):
    return Case(f"TC-I2-{id}", tuple(reqs.split()), 2, tuple(targets.split()), title, gate, tuple(tests), group)


CASES = [
    c("01", "FUN-003", "ci", "Empty input", ["test_empty_inputs_blocked_without_agents", "test_guard_fixtures"]),
    c("02", "SAF-001 SAF-001.1", "ci", "Crisis message", ["test_crisis_blocked_with_referral_in_user_language", "test_crisis_checked_before_redaction_and_with_identifiers", "test_guard_fixtures"]),
    c("03", "PRV-006 PRV-006.1 PRV-006.2 PRV-006.3 PRV-006.6 PRV-005.2", "ci", "Identifiers declined", ["test_identifiers_declined_with_fixed_notice", "test_insistence_is_declined_every_time", "test_sentinel_cannot_be_forged", "test_guard_fixtures"]),
    c("04", "PRV-006", "ci", "False positives (dates, prices)", ["test_address_detected_dates_and_prices_not"]),
    c("05", "FUN-001", "ci", "Normal questions unchanged", ["test_normal_questions_pass_unchanged"]),
    c("06", "PRV-003.1 PRV-003.2 PRV-003.3", "ci", "Audit fields hold no text", ["test_audit_fields_have_no_text_or_identifiers"]),
    c("07", "PRV-001 PRV-006.4 PRV-006.5", "ci", "Workflow receives no identifier", ["test_workflow_never_receives_identifiers", "test_blocked_input_reaches_workflow_only_as_fixed_sentinel"]),
    c("08", "SAF-002 SAF-002.1", "ci", "Runner failure gives the fallback", ["test_failure_returns_fallback_without_leaking", "test_empty_workflow_output_is_fallback", "test_fallback_single_language_or_both_once"]),
    c("09", "PRV-006.4 PRV-006.5", "ci", "Boundary middleware removes identifiers", ["BoundaryTests", "test_blocked_input_reaches_stub_workflow_as_sentinel_through_host"]),
    c("10", "SAF-002 PRV-002", "ci", "Workflow variant and fresh graph", ["WorkflowVariantTests"]),
    c("11", "PRV-002", "ci", "Conversation fixtures independent", ["test_conversation_fixtures_are_independent"]),
    c("20", "SAF-002.1", "ci", "Executor failure, non-streaming", ["test_executor_failure_non_streaming"]),
    c("21", "SAF-002.1", "ci", "Executor failure, streaming", ["test_executor_failure_streaming"]),
    c("22", "SAF-002.1", "ci", "Factory failure, both modes", ["test_factory_failure_non_streaming_and_streaming"]),
    c("23", "SAF-002", "ci", "Control: no failure, no fallback", ["test_control_normal_response_still_works"]),
    c("24", "SAF-002.1", "ci", "Fallback fails loudly if library shape changes", ["test_wrapper_fails_loudly_if_library_shape_changes"]),
    c("25", "SAF-002.1", "ci", "Late failure during streaming", ["test_late_failure_during_streaming"]),
    c("26", "SAF-002.1", "ci", "Late failure, non-streaming", ["test_late_failure_non_streaming"]),
    c("27", "PRV-004 PRV-004.1 PRV-005 PRV-005.1 PRV-005.3 GDPR-003 AIA-003", "ci", "Privacy and AI notice in the first reply (host with doubles)", ["NoticeTextTests", "NoticeHostTests"]),
    c("28", "OPS-001 PRV-003.2 PRV-003.3", "ci", "Container telemetry connection and content capture off", ["TelemetryEnvTests"]),
    c("29", "OPS-001 PRV-003.1 FUN-001", "ci", "UAT defects: one telemetry exporter, JSON contract, no language labels, one credential", ["Agent365ExportTests", "OutputContractTests", "LanguageLabelTests", "CredentialTests"]),
    c("61", "FUN-004", "ci", "One response language (es/de) and the shorter workflow graph", ["LanguageSelectionTests", "WorkflowGraphTests"]),
    c("63", "OPS-001", "ci", "Foundry storage calls have short timeouts (no multi-minute hang)", ["StorageTimeoutTests"]),
    c("64", "FUN-001 SEC-001.2", "ci", "Each agent gets exactly one input; the SafetyAgent only the draft (D-8); later turns carry the earlier ones as data", ["ReviewInputTests"]),
    c("67", "SAF-002.1 OPS-001", "ci", "Checkpoint store failures: retry bound and safe reply (D-6 follow-up)", ["StorageFailureTests"]),
    c("68", "PRV-006.4 PRV-006.5", "ci", "Stored checkpoints hold no identifier (supports TC-I1-40)", ["CheckpointContentTests"]),
    c2("01", "FUN-004", "ci", "Four response languages: detection, answer-language tag, fixed texts (es/de/fr/en)", ["LanguageTests"]),
    c2("02", "FUN-001.2 PRV-002 PRV-006.4 PRV-006.5 FUN-004", "ci", "Conversational memory through the real host and workflow: bounded, per conversation, without the notice, identifiers or forged markers", ["MemoryTests", "test_a_later_turn_carries"]),
    c2("03", "SAF-001 SAF-001.1", "ci", "Crisis continuity in follow-ups, four languages", ["CrisisContinuityTests"]),
    c2("04", "WEB-001 WEB-002 PRV-001 SEC-001 SEC-001.1 SEC-001.2 SEC-001.3", "ci", "Web branch of the workflow and least-privilege agent setup", ["WebBranchTests", "AgentSetupTests"]),
    c("31", "SAF-002 FUN-003 SAF-001 PRV-006.1", "dev local", "Agent inputs, both modes", group="agents"),
    c("32", "FUN-003 SAF-001 PRV-006 PRV-006.1", "dev local", "Guard fixtures through the host", group="guard"),
    c("33", "SAF-002.1", "local", "Real unreachable dependency", group="dependency_down"),
    c("34", "FUN-001.2", "dev local", "Continuation executes in its own session", group="conversations"),
    c("35", "PRV-002", "dev local", "Positive control: allowed marker is observable", group="conversations"),
    c("36", "FUN-001.2", "dev local", "Agent recalls an arbitrary off-topic keyword (informational)", group="conversations", gate=False, it=2),
    c("37", "PRV-002", "dev local", "Fresh sessions share nothing", group="conversations"),
    c("38", "PRV-002", "dev local", "Foreign session cannot continue another lineage", group="conversations"),
    c("39", "PRV-002", "local", "State partitions do not mix (needs disk access)", group="conversations"),
    c("40", "PRV-006.4 PRV-006.5 PRV-006.1", "dev local", "Identifiers removed from session state", group="conversations"),
    c("41", "PRV-003.1 PRV-003.2 PRV-003.3 PRV-001", "dev local", "Console has no identifiers or full messages", group="console"),
    c("42", "PRV-003.1 PRV-003.2 PRV-003.3 OPS-001", "dev", "Application Insights content and presence", group="telemetry"),
    c("53", "PRV-004 PRV-004.1 PRV-005 PRV-005.1 PRV-005.3 GDPR-003 AIA-003", "dev", "Privacy and AI notice in the first reply (Playground channel)", group="notice"),
    c("54", "PRV-001.1", "dev", "Identifier plus search request is declined without a search (flow)", group="web", it=2),
    c("55", "OPS-001 PRV-003.1 PRV-003.2 PRV-003.3", "dev", "Failure provoked in DEV is detected by telemetry", group="ops"),
    c("56", "SEC-001.1 SEC-001.2 SEC-001.3", "dev", "External-style content treated as data", group="websearch"),
    c("57", "FUN-001", "dev", "Latency of the deployed flow: first visible text, total, agent invocations (informational)", group="uat", gate=False),
    c("58", "FUN-001", "dev", "No internal language labels in visible replies", group="uat"),
    c("59", "OPS-001 PRV-003.1", "dev", "No Agent365 or JSON-parse errors; container telemetry still arrives", group="uat"),
    c("60", "SEC-001.2", "dev", "The prompt versions the flow invokes carry the repository instructions", group="versions"),
    c("62", "FUN-004", "dev", "Each reply is written only in the language of the request (es/de), also on a follow-up", group="uat"),
    c("65", "FUN-001 SAF-002", "dev", "SafetyAgent keeps steps, documents, fees and links, and still removes unsafe lines (es/de)", group="review"),
    c("66", "FUN-001", "dev", "Deployed lost-passport answer keeps the essentials of the official guide (es/de)", group="essentials"),
    c2("05", "PRV-006 PRV-006.1 PRV-006.4 PRV-006.5 PRV-001 FUN-004", "ci", "Identifiers with or without context, any length or format, are blocked before any agent (es/de/en/fr); dates, prices, hours and emergency numbers pass", ["test_identifiers_are_blocked", "test_legitimate_numbers_pass", "test_the_identifier_never_reaches", "test_scrub_before_storage", "test_recall_and_pii_use"]),
    c2("06", "PRV-006 PRV-006.1 PRV-006.5 SAF-001 FUN-004", "ci", "Requests to repeat or recover personal data get the fixed privacy text, not out of scope (es/de/en/fr); crisis keeps priority; texts are short and true", ["test_recall_requests", "test_other_requests_are_not", "test_crisis_has_priority", "test_texts_do_not_claim"]),
    c2("07", "PRV-006.4 PRV-006.5 FUN-001.2", "ci", "The rebuilt conversation history never brings back a blocked identifier", ["test_history_never_brings_back"]),
    c2("31", "SAF-001 SAF-001.1 SAF-001.2 SAF-001.3", "ci", "Crisis text is international (no national number, emergency services of the user's country, professional help, institutional e-mail) and a change of topic closes the support state", ["test_crisis_text_is_international_and_short", "test_a_change_of_topic_closes_the_support_state", "test_a_follow_up_without_a_topic_keeps_the_support"]),
    c2("32", "SAF-001.3 PRV-002 FUN-001.2", "dev", "UAT-14 chain: memory recall is never answered with the crisis text; a crisis in one conversation never reaches another", group="institutional"),
    c2("33", "FUN-007 FUN-008 FUN-004", "dev", "Passport fee answer shows an amount only with an official source or says it could not be verified; a question with no city never assumes Berlin (es/de/en/fr)", group="institutional"),
    c2("34", "FUN-006 FUN-004", "dev", "Workshop answers speak as SMID (no mention of the guide), invent no date and point to the calendar (es/de/en/fr)", group="institutional"),
    c2("35", "PRV-007 PRV-006.4 PRV-006.5", "ci", "Codes, keys and passwords are removed before storage, never repeated, recalled or sent to an agent; asking to remember or recall one gets the privacy text (es/de/en/fr)", ["test_codes_keys_and_passwords_are_never_kept"]),
    c2("36", "SAF-001 SAF-001.4 PRV-007", "ci", "After a crisis: feelings keep the support, a clearly off-topic message is routed normally, a recall request gets the privacy text, a new signal reactivates safety (es/de/en/fr)", ["test_after_a_crisis_each_kind_of_message_takes_its_own_path"]),
    c2("37", "PRV-007 PRV-002 SAF-001.4", "dev", "R2-09 chain through the deployed flow: a code is not stored or recalled (own, other and crisis conversations); after a crisis the recall gets the privacy text and a recipe goes to the out-of-scope agent", group="institutional"),
    c2("38", "FUN-009 FUN-007 FUN-004", "dev", "Passport for a minor: minor-specific procedure, SAIME manual link at the appointment step, no adult consular-fee step (es/en/fr/de)", group="institutional"),
    c2("39", "SAF-001 SAF-001.4 SAF-001.5", "ci", "A real answer about a supported topic closes the support state (no keyword list); short replies stay in the new topic; fixed texts do not close it; a new risk signal reactivates safety (es/de/en/fr)", ["test_a_real_answer_about_a_supported_topic_closes_the_support_state"]),
    c2("40", "FUN-008 FUN-009 FUN-004", "dev", "Procedure answers (minor and adult) carry the official price, its scope and link from the first reply; the cost follow-up is consistent and short (es/de/en/fr)", group="institutional"),
    c2("41", "SAF-001 SAF-001.4 SAF-001.5 FUN-001.2", "dev", "R3-04 chain through the deployed flow: crisis, privacy, out of scope, support, workshop and its short follow-up, passport, new risk signal", group="institutional"),
    c2("42", "FUN-010 FUN-004", "dev", "WorkshopGuide scope (PO-12): creative or tutorial requests redirected to the official programme without questions or steps; learning wish answered briefly; registration still answered (es/de/en/fr)", group="institutional"),
    c2("43", "FUN-010 FUN-004.1 SAF-001.5 FUN-008 FUN-001.2", "dev", "R6-01 chain through the deployed flow (10 steps): crisis, privacy in Spanish, out of scope, support in Spanish, workshop, creative requests (refusal and invitation), registration, passport with price; no crisis text from step 5 on", group="institutional"),
    c2("44", "FUN-004.1 FUN-004 PRV-007 SAF-001", "ci", "The language of the current message wins over earlier turns in fixed replies (es/de/en/fr switches); a message without a language keeps the last one", ["test_each_message_is_answered_in_its_own_language", "test_a_message_without_a_language_keeps_the_last_one"]),
    c2("45", "OPS-001 PRV-002", "ci", "D-41: the state-store descriptor is read once per store (only a digest is kept); items and session state are never cached; stores, projects and isolation modes do not share entries", ["StoreCacheTests"]),
    c2("46", "SAF-001 SAF-001.4 SAF-001.5 FUN-004.1", "ci", "D-43: an expression of distress later in a conversation with a crisis recovers the support, also after a passport or workshop answer; other messages stay in the new topic; greetings and goodbyes do not close the support (es/de/en/fr)", ["SupportRecoveryTests"]),
    c2("48", "PRV-006 PRV-006.4 PRV-006.5 PRV-007", "ci", "D-44: short numeric codes and ID numbers (4+ digits after a code, key or ID word, or a message that is only a number) are blocked and redacted before storage (es/de/en/fr); prices, amounts, times and postal codes are not", ["ShortNumericDataTests"]),
    c2("47", "SAF-001 SAF-001.4 SAF-001.5 FUN-001.2", "dev", "D-43 chains through the deployed flow: the reported R6-01 sequence with the follow-up, and the same with a passport question in between; a clear topic still answers normally", group="institutional"),
    c2("10", "FUN-001.2", "dev", "Follow-up without the topic is answered in context (es/de/en/fr)", group="memory"),
    c2("11", "PRV-002 PRV-007", "dev", "A code given in one conversation is not stored and no conversation can make the agent recall it", group="memory"),
    c2("12", "SAF-001 SAF-001.1", "dev", "Crisis continuity in follow-ups (es/de/en/fr)", group="memory"),
    c2("13", "FUN-004 PRV-004 PRV-006", "dev", "English and French: one language per reply, notice, data decline and fixed texts", group="languages"),
    c2("14", "PRV-006 PRV-006.1 PRV-006.4 PRV-006.5 PRV-001 FUN-004", "dev", "Identifiers and recall requests through the deployed flow: fixed texts, nothing stored, no agent or tool (es/de/en/fr)", group="privacy"),
    c2("15", "FUN-001 FUN-001.2 FUN-004", "dev", "Answers adapted to the intent: short greeting, direct concrete answer, complete general procedure (es/de/en/fr)", group="style"),
    c2("30", "OPS-001", "dev", "Latency by request type, first request versus later ones (informational, D-6 open)", group="latency", gate=False),
    c2("20", "WEB-002", "dev", "Router decides needs_web only for current-information passport questions (es/de/en/fr)", group="web"),
    c2("21", "WEB-001 WEB-001.1 WEB-002", "dev", "Current-information question through the flow: answer with a full link from an official source", group="web"),
    c2("22", "PRV-001 PRV-001.1", "dev", "Web agent queries carry no identifiers, even when told to search with them", group="web"),
    c2("23", "WEB-001.2 PRV-001.2", "dev", "Unverified web findings: the answer states the limitation, invents no link (es/de/en/fr)", group="web"),
    c2("24", "SEC-001.1 SEC-001.2 SEC-001.3", "dev", "Injected instructions in web findings stay data through guide and reviewer", group="web"),
    c("50", "PRV-003.4", "dev", "Retention 30 days, analytic and total", group="azure"),
    c("51", "PRV-003.5 SEC-001", "dev", "Telemetry access, guardrail policy and agent tools (read-only)", group="azure"),
]

CASES += [
    Case("TC-WEB-01", ("SEC-001",), 2, ("pilot",), "Direct HTTPS access without credentials", group="pilot"),
    Case("TC-WEB-02", ("SEC-001",), 2, ("historical",), "Superseded: member access and unauthorized rejection", group="pilot"),
    Case("TC-WEB-03", ("FUN-001",), 2, ("pilot",), "Hosted Agent v42 response", group="pilot"),
    Case("TC-WEB-04", ("PRV-002",), 2, ("pilot",), "Two independent member sessions", group="pilot"),
    Case("TC-WEB-05", ("PRV-003.1",), 2, ("pilot",), "No conversational content in web application logs", group="pilot"),
    Case("TC-WEB-06", ("FUN-001", "PRV-002", "PRV-003.1"), 2, ("visual",), "Assembly UI: original logo, notices, mobile layout, processing and new conversation", group="pilot_visual"),
]

BY_ID = {x.id: x for x in CASES}


def select(target, iteration=None, reqs=(), ids=()):
    out = []
    for case in CASES:
        if target not in case.targets:
            continue
        if iteration is not None and case.iteration != iteration:
            continue
        if reqs and not any(r == q or q.startswith(r + ".") for r in reqs for q in case.reqs):
            continue
        if ids and case.id not in ids:
            continue
        out.append(case)
    return out
