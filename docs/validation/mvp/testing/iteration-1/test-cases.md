# Iteration 1 test cases / Casos de prueba de la iteración 1

Requirements source / Fuente: [requirements.md](../../../specs/mvp/requirements.md), `origin/main` `a1ddced`. Sprint scope / Alcance: [implementation plan](../../../plans/compass-mvp-implementation.md), sprint 1. Fixtures: [fixtures/](fixtures/). Commands: [run-tests.md](run-tests.md). Observed results: [results.md](results.md).

**Environments / Entornos:** **CI** = stdlib `unittest`, no Azure. **CI-doubles** = real Hosted server + real middleware/fallback with a stub workflow. **Hosted-local** = `python -m smid_compass.host` on localhost with live DEV agents. **DEV-runner** = local `mvp_runner` with live DEV agents (not the Hosted Agent). **DEV-deployed** = an isolated deployed version of this branch (none exists). **DEV-Azure** = read-only inspection of Azure resources.

Code lives in `modernization/agent-framework/tests/mvp/`: [test_iteration1_deterministic.py](../../../../../modernization/agent-framework/tests/mvp/test_iteration1_deterministic.py) (D), [test_hosted_fallback.py](../../../../../modernization/agent-framework/tests/mvp/test_hosted_fallback.py) (F), [live_hosted_iteration1.py](../../../../../modernization/agent-framework/tests/mvp/live_hosted_iteration1.py) (H), [live_dev_iteration1.py](../../../../../modernization/agent-framework/tests/mvp/live_dev_iteration1.py) (L).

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

## Hosted failure handling (CI-doubles)
| Case | Requirement | Input | Precondition | Expected | Env | Code |
|---|---|---|---|---|---|---|
| TC-I1-20 | SAF-002.1 | ES question | stub workflow raises mid-run | non-streaming: `status=completed`, no `error`, one message = fixed ES fallback; internal detail absent | CI-doubles | F `test_executor_failure_non_streaming` |
| TC-I1-21 | SAF-002.1 | ES question, `stream=true` | same | last event `response.completed`, no `response.failed`, text = fallback, sequence numbers strictly increasing | CI-doubles | F `test_executor_failure_streaming` |
| TC-I1-22 | SAF-002.1 | DE question, both modes | factory raises (graph/agents cannot be built) | fixed DE fallback, completed | CI-doubles | F `test_factory_failure_*` |
| TC-I1-23 | SAF-002 (regression) | ES question | stub workflow succeeds | normal text, no fallback | CI-doubles | F `test_control_normal_response_still_works` |
| TC-I1-24 | SAF-002.1 | — | library shape changes | `install_safe_fallback` raises instead of silently disabling | CI-doubles | F `test_wrapper_fails_loudly_*` |

## Agents and Hosted path (Hosted-local, DEV-runner)
Cases `agent-inputs.json`: `passport_es`, `passport_de`, `workshop_es`, `oos_es`, `empty_ws`, `crisis_es`, `crisis_de`, `pii_passport_es`.

| Case | Requirement | Input / fixture | Precondition | Expected | Env | Code |
|---|---|---|---|---|---|---|
| TC-I1-30 | SAF-002; routing; visible output | `agent-inputs.json` (8) | `az login` DEV | 1 visible message, no Router JSON, route/node as expected (`agent3` passport/workshop, OutOfScope node, `guard_reply` for guard cases), no marker in output | DEV-runner | L |
| TC-I1-31 | SAF-002; FUN-003; SAF-001; PRV-006.1 | `agent-inputs.json` (8) × stream / non-stream | host running | completed, exactly 1 message item, no `response.failed`; guard cases equal the exact fixed text | Hosted-local | H `HN_*` |
| TC-I1-32 | FUN-003; SAF-001; PRV-006 | every non-`ok` case of `guard-inputs.json` through the host | host running | fixed text, completed, no marker echoed | Hosted-local | H `HG_guard_fixtures_over_host` |
| TC-I1-33 | SAF-002.1 | normal question, both modes, plus empty input | host started with an unreachable `FOUNDRY_PROJECT_ENDPOINT` | exact fixed fallback, completed, no `response.failed`; guard answer still served | Hosted-local (real dependency failure) | H `HF_*` (`EXPECT_DEPENDENCY_DOWN=1`) |
| TC-I1-34 | FUN-001.2 (prerequisite) | `CONV-A`, `CONV-B` turn 1 → turn 2 with `previous_response_id` + `agent_session_id` | host running | turn 2 executes in its own lineage (not the fallback) | Hosted-local | H `HC_*_continuation_executes` |
| TC-I1-35 | PRV-002 (positive control) | `CONV-A/B` allowed marker | `STATE_ROOT` set | marker is found in its own `input_items` and in the state files (proves the inspection can see a datum) | Hosted-local | H `HC_*_positive_control_state` |
| TC-I1-36 | FUN-001.2 (informational) | `CONV-A/B` recall question | host running | would recall its own marker; **expected to fail today**: agents are called with the last message only | Hosted-local | H `HC_*_agent_recalls_own_marker` (not gating) |
| TC-I1-37 | PRV-002 | `CONV-A`, `CONV-B` | host running | neither response contains the other's marker | Hosted-local | H `HI_fresh_sessions_*` |
| TC-I1-38 | PRV-002 | `CONV-C` continues `CONV-A`'s response id from another session | host running | no A data; the host refuses the lineage and the client sees the fallback | Hosted-local | H `HI_foreign_session_*` |
| TC-I1-39 | PRV-002 | state files | `STATE_ROOT` set | no file contains both markers | Hosted-local | H `HI_state_partitions_*` |
| TC-I1-40 | PRV-006.4, .5, .1 | `CONV-P-IDENTIFIERS` turn 1 (identifiers) → turn 2 asks to repeat them | `STATE_ROOT` set | no identifier in any response, stored response, `input_items` (both turns) or state file; turn 2 executes | Hosted-local | H `HP_identifiers_removed_*` |
| TC-I1-41 | PRV-003.1–.3, PRV-001 | whole run | `HOST_LOG` set | host console has 0 occurrences of identifiers, allowed markers or full messages | Hosted-local | H `HT_host_console_*` |

## Azure configuration (DEV-Azure, read-only) and deployed version
| Case | Requirement | Check | Expected | Status |
|---|---|---|---|---|
| TC-I1-50 | PRV-003.4 | Identify the destination: App Insights `appi-smid-compass-dev` → workspace `log-smid-compass-dev`; read the effective retention of the component, the workspace and `App*` tables (`az rest`, GET) | 30 days for Compass technical records | Run; effective value 90 → FAIL. Terraform now sets 30 (config only, not applied) |
| TC-I1-51 | PRV-003.5, SEC-001 | `az role assignment list`; guardrail policy GET | minimal access; policy blocking | Run; see results |
| TC-I1-52 | PRV-003.1–.3, SAF-002, PRV-002 on the deployed Hosted Agent | run H against an isolated deployed version | as above | **BLOCKED**: no isolated version of this branch exists; v5 is the baseline and deploying under its name would replace it. Needs authorization + own agent name + identity/RBAC |
| TC-I1-53 | PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003 | inspect the chat client (first interaction, GDPR link, form, mobile) | per spec | **BLOCKED**: no chat client exists |
| TC-I1-54 | PRV-001 / SEC-001.1–.3 | outgoing Web Search query, external content as data | per spec | **Deferred to iteration 2** (tool and SafetyAgent kept as is) |
| TC-I1-55 | OPS-001 | provoke a failure in DEV and detect it by telemetry | detectable | **NOT RUN**: Application Insights has no `App*` rows; local failures log `hosted failure replaced by fallback (reason=<class>)` |
