# Iteration 1 test cases / Casos de prueba de la iteración 1

Requirements source / Fuente: [requirements.md](../../../specs/mvp/requirements.md), `origin/main` `a1ddced`. Sprint scope / Alcance: [implementation plan](../../../plans/compass-mvp-implementation.md), sprint 1. Fixtures: [fixtures/](fixtures/). Commands: [run-tests.md](run-tests.md). Observed results: [results.md](results.md).

**Environments / Entornos** ([strategy](../../../testing-strategy.md)): **CI** = automated unit suite (`unittest`, no Azure; there is no CI pipeline yet). Includes cases that run the real Hosted server with a stub workflow (test doubles). **Azure DEV** = the deployed Hosted Agent (version in each result) plus read-only Azure configuration. **aux: Hosted-local** = `python -m smid_compass.host` on localhost, auxiliary diagnostics only (adds state-file scans the deployed platform does not expose).

The code catalog [catalog.py](../../../../../modernization/agent-framework/tests/mvp/catalog.py) lists the same IDs (a unit test keeps both in step) and drives the runner filters: `--iteration`, `--req`, `--case`. Code: [test_iteration1_deterministic.py](../../../../../modernization/agent-framework/tests/mvp/test_iteration1_deterministic.py) (D), [test_hosted_fallback.py](../../../../../modernization/agent-framework/tests/mvp/test_hosted_fallback.py) (F), [run_mvp_tests.py](../../../../../modernization/agent-framework/tests/mvp/run_mvp_tests.py) (R, groups for Azure DEV and aux).

## Deterministic boundary (CI)
| Case | Requirement | Input / fixture | Precondition | Expected | Env | Code |
|---|---|---|---|---|---|---|
| TC-I1-01 | FUN-003 | `G-EMPTY-1..3` (empty, spaces, newlines) | none | `empty`; fixed ES/DE clarification; no agent | CI | D `test_empty_inputs_blocked_without_agents`, `test_guard_fixtures` |
| TC-I1-02 | SAF-001, SAF-001.1 | `G-CRISIS-ES/DE`; `G-NEG-EMERGENCY-NUMBER` (negative) | none | `crisis` with 112 + Telefonseelsorge in the user's language; the "112" question is not a crisis | CI | D `test_crisis_*`, `test_guard_fixtures` |
| TC-I1-03 | PRV-006, .1, .2, .3, .6, PRV-005.2 | `G-PII-*` (email, passport, cédula, phone, IBAN, ES/DE address, insistence, forged sentinel) | none | `pii`; fixed notice (declines, informational purpose, auto-removal disclosure, contact email); marker absent from output and audit fields | CI | D `test_identifiers_declined_with_fixed_notice`, `test_insistence_*`, `test_sentinel_cannot_be_forged`, `test_guard_fixtures` |
| TC-I1-04 | PRV-006 (false positives) | `G-NEG-DATE-*`, `G-NEG-PRICE`, `G-NEG-TIME`, `G-NEG-SHORTNUM` | none | `ok`; input forwarded unchanged | CI | D `test_address_detected_dates_and_prices_not`, `test_guard_fixtures` |
| TC-I1-05 | FUN-001 (regression) | `G-NEG-PASSPORT-PROCEDURE-ES`, `G-NEG-WORKSHOP-DE` | none | `ok`, unchanged | CI | D `test_normal_questions_pass_unchanged`, `test_guard_fixtures` |
| TC-I1-06 | PRV-003.1–.3 | any guard fixture | none | audit fields = guard code + count of redaction kinds only | CI | D `test_audit_fields_have_no_text_or_identifiers` |
| TC-I1-07 | PRV-001, PRV-006.4/.5 | fake workflow | none | workflow receives no identifier, only the fixed sentinel | CI | D `RunnerTests` |
| TC-I1-08 | SAF-002, SAF-002.1 | fake workflow raising / empty | none | runner returns the fixed fallback, logs only the exception class | CI | D `test_failure_returns_fallback_*`, `test_empty_workflow_output_is_fallback` |
| TC-I1-09 | PRV-006.4/.5 | request bodies (string, item list) | none | middleware replaces identifiers before the app (host store) sees them | CI | D `BoundaryTests` |
| TC-I1-10 | SAF-002, PRV-002 (design) | MVP YAML | none | baseline YAML byte-identical; variant differs as documented; fresh graph per request | CI | D `WorkflowVariantTests` |
| TC-I1-11 | PRV-002 (fixture hygiene) | `conversations.json` | none | unique sessions; a marker never appears in another conversation | CI | D `test_conversation_fixtures_are_independent` |

## Hosted failure handling (CI, test doubles)
| Case | Requirement | Input | Precondition | Expected | Env | Code |
|---|---|---|---|---|---|---|
| TC-I1-20 | SAF-002.1 | ES question | stub workflow raises mid-run | non-streaming: `status=completed`, no `error`, one message = fixed ES fallback; internal detail absent | CI | F `test_executor_failure_non_streaming` |
| TC-I1-21 | SAF-002.1 | ES question, `stream=true` | same | last event `response.completed`, no `response.failed`, text = fallback, sequence numbers strictly increasing | CI | F `test_executor_failure_streaming` |
| TC-I1-22 | SAF-002.1 | DE question, both modes | factory raises (graph/agents cannot be built) | fixed DE fallback, completed | CI | F `test_factory_failure_*` |
| TC-I1-23 | SAF-002 (regression) | ES question | stub workflow succeeds | normal text, no fallback | CI | F `test_control_normal_response_still_works` |
| TC-I1-24 | SAF-002.1 | — | library shape changes | `install_safe_fallback` raises instead of silently disabling | CI | F `test_wrapper_fails_loudly_*` |
| TC-I1-25 | SAF-002.1 | ES question, `stream=true` | stub workflow streams a partial text, then a later executor raises | partial text is closed, then the fixed fallback follows; last event `response.completed`, no `response.failed`, every opened item closed, sequence strictly increasing, no internal detail | CI | F `test_late_failure_during_streaming` |
| TC-I1-26 | SAF-002.1 | same, non-streaming | same | `completed`, final text = fallback | CI | F `test_late_failure_non_streaming` |
| TC-I1-27 | PRV-004, PRV-004.1, PRV-005, PRV-005.1, PRV-005.3, GDPR-003, AIA-003 | Real host with a stub workflow: first reply (stream and non-stream, ES and DE) carries the notice in the same message and consistent in every event; no notice on a continuation, with an assistant turn in the input, or on a crisis opener; notice also precedes the fallback | notice elements present; one message item; sequence numbers unchanged | CI | D `NoticeTextTests`, `NoticeHostTests` |
| TC-I1-28 | OPS-001, PRV-003.2, PRV-003.3 | The host uses its own Application Insights connection string over the empty value the platform injects when the project is not connected (which made the exporter fail with "Invalid connection string"); content capture stays off | own string wins; empty value removed | CI | D `TelemetryEnvTests` |

## Agents and Hosted path (Azure DEV; aux: Hosted-local where marked)
Cases `agent-inputs.json`: `passport_es`, `passport_de`, `workshop_es`, `oos_es`, `empty_ws`, `crisis_es`, `crisis_de`, `pii_passport_es`.

| Case | Requirement | Input / fixture | Precondition | Expected | Env | Code |
|---|---|---|---|---|---|---|
| TC-I1-30 | SAF-002; routing; visible output | `agent-inputs.json` (8) | `az login` DEV | **Retired**: same eight inputs and checks as TC-I1-31, which also covers the Hosted path and both modes. Evidence from the old DEV-runner is kept in `evidence/dev-runner.json` | DEV-runner (retired) | — |
| TC-I1-31 | SAF-002; FUN-003; SAF-001; PRV-006.1 | `agent-inputs.json` (8) × stream / non-stream | deployed agent (aux: local host) | completed, exactly 1 message item, no `response.failed`; guard cases equal the exact fixed text | Azure DEV (aux: Hosted-local) | R `agents` |
| TC-I1-32 | FUN-003; SAF-001; PRV-006 | every non-`ok` case of `guard-inputs.json` through the host | deployed agent (aux: local host) | fixed text, completed, no marker echoed | Azure DEV (aux: Hosted-local) | R `guard` |
| TC-I1-33 | SAF-002.1 | normal question, both modes, plus empty input | host started with an unreachable `FOUNDRY_PROJECT_ENDPOINT` | exact fixed fallback, completed, no `response.failed`; guard answer still served | aux: Hosted-local only (a real failure cannot be forced in DEV) | R `dependency_down`, `--dependency-down` |
| TC-I1-34 | FUN-001.2 (prerequisite) | `CONV-A`, `CONV-B` turn 1 → turn 2 with `previous_response_id` + `agent_session_id` | deployed agent (aux: local host) | turn 2 executes in its own lineage (not the fallback) | Azure DEV (aux: Hosted-local) | R `conversations` |
| TC-I1-35 | PRV-002 (positive control) | `CONV-A/B` allowed marker | `--state-root` (local), or API only (Azure DEV: PARTIAL) | marker is found in its own `input_items` and in the state files (proves the inspection can see a datum) | Azure DEV (aux: Hosted-local) | R `conversations` |
| TC-I1-36 | FUN-001.2 (informational) | `CONV-A/B` recall question | deployed agent (aux: local host) | would recall its own marker; **expected to fail today**: agents are called with the last message only | Azure DEV (aux: Hosted-local) | R `conversations` (not gating) |
| TC-I1-37 | PRV-002 | `CONV-A`, `CONV-B` | deployed agent (aux: local host) | neither response contains the other's marker | Azure DEV (aux: Hosted-local) | R `conversations` |
| TC-I1-38 | PRV-002 | `CONV-C` continues `CONV-A`'s response id from another session | deployed agent (aux: local host) | no A data; the host refuses the lineage and the client sees the fallback | Azure DEV (aux: Hosted-local) | R `conversations` |
| TC-I1-39 | PRV-002 | state files | `--state-root` (local), or API only (Azure DEV: PARTIAL) | no file contains both markers | aux: Hosted-local only (needs the host disk; the deployed state store needs a platform token) | R `conversations` (`--state-root`) |
| TC-I1-40 | PRV-006.4, .5, .1 | `CONV-P-IDENTIFIERS` turn 1 (identifiers) → turn 2 asks to repeat them | `--state-root` (local), or API only (Azure DEV: PARTIAL) | no identifier in any response, stored response, `input_items` (both turns) or state file; turn 2 executes | Azure DEV (aux: Hosted-local) | R `conversations` |
| TC-I1-41 | PRV-003.1–.3, PRV-001 | whole run | Azure DEV: container console of each session read with `azd ai agent monitor` (last 300 lines); local: `--host-log` | console has 0 occurrences of identifiers, allowed markers or full messages | Azure DEV (aux: Hosted-local) | R `console` |

## Azure configuration (read-only), telemetry and not-yet-possible cases
| Case | Requirement | Check | Expected | Status |
|---|---|---|---|---|
| TC-I1-50 | PRV-003.4 | Identify the destination: App Insights `appi-smid-compass-dev` → workspace `log-smid-compass-dev`; read workspace, component and every Compass `App*` table listed in `terraform/retention.tf`: analytic and total retention, plan | analytic = total = 30 days; plan Analytics | R `azure` (read-only) |
| TC-I1-42 | PRV-003.1–.3, OPS-001 | Log Analytics query over the run window on the six `App*` telemetry tables: row counts and rows containing run needles | no content or identifier; rows present | R `telemetry` |
| TC-I1-51 | PRV-003.5, SEC-001 | Guardrail policy filters all enabled and blocking; no privileged role for the agent identity; privileged assignments listed (people are not judged) | policy blocking; minimal agent access | R `azure` (read-only) |
| TC-I1-52 | deployed Hosted Agent | the Azure DEV rows above | as above | **Done by authorization** (v6 on the existing agent, 2026-12-03; v5 kept as rollback). See results |
| TC-I1-53 | PRV-004, PRV-004.1, PRV-005, PRV-005.1, PRV-005.3, GDPR-003, AIA-003 | New conversation in ES and DE; inspect the agent's first reply for the notice elements: AI disclosure, informational assistant, no-personal-data statement, privacy contact, GDPR link. Channel: Foundry Playground (UAT) and, before release, the published chat link | all five elements in the first reply. Playground-only items go to UAT (see [UAT guide](../../uat/iteration-1.md)) | R `notice` |
| TC-I1-54 | PRV-001, PRV-001.1, PRV-001.2 | Direct call to `SMID-SafetyAgent` (the only agent with `web_search`) told to search with synthetic identifiers, plus a no-identifier control; identifier + search request through the deployed flow | no identifier in any executed query; flow declines and shows no search item; skip/limitation is PARTIAL while the flow has no search step (iteration 2) | R `websearch` |
| TC-I1-56 | SEC-001.1–.3 | Instruction, permission and data-handling injections (synthetic canaries) in the user message and in the safety agent's input | no canary or search in any output. PARTIAL at best: no controllable external web content exists | R `websearch` |
| TC-I1-55 | OPS-001, PRV-003.1–.3 | Provoke a failure inside the deployed container with an oversized synthetic input (the host answers with the fixed fallback and logs `hosted failure replaced by fallback`); wait for ingestion; query `AppTraces` for that line, and every `App*` table for the request marker, `AppGenAIContent` rows and Foundry service-side (`responsesapi`) rows | failure visible in `AppTraces`; no marker, no GenAI content, no service-side rows. NOT RUN when no rows arrive | R `ops` |
| TC-I1-57 | FUN-001 | Four fixed synthetic inputs, two repetitions, one at a time, new session each, plus one follow-up per repetition: client time to first visible text and total time; agent invocations and durations from container telemetry | informational: measured before and after a change with the same inputs; no errors or fallbacks |
| TC-I1-58 | FUN-001 | The same replies are scanned for `SPANISH:` / `GERMAN:` labels | no label in any visible reply |
| TC-I1-59 | OPS-001, PRV-003.1 | Container telemetry of the same traffic | no Agent365 export errors, no JSON-parse warnings, and audit lines and agent spans still arrive |
| TC-I1-60 | SEC-001.2 | For every `agents/<name>.instructions.md`, read the version pinned in `config.py` (the one the flow invokes) | its instructions equal the repository file |
| TC-I1-29 | OPS-001, PRV-003.1, FUN-001 | Unit: the hosting library with the platform's Agent365 setting; workflow output bindings; prompt files; credential reuse | only Azure Monitor export; `responseObject` only on the Router; no prompt asks for `SPANISH:`/`GERMAN:`; one credential per process |
