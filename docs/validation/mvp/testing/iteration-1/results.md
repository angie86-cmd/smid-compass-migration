# Iteration 1 test results / Resultados de pruebas de la iteración 1

Status of the iteration / Estado: **NOT COMPLETED** (see "Requirements still open"). Spec: `origin/main` `a1ddced` (verified; no newer commit on `origin/main`). Case catalog: [test-cases.md](test-cases.md). Commands: [run-tests.md](run-tests.md). Date: 2026-12-03.

Labels: PASS, FAIL, PARTIAL, NOT RUN, BLOCKED (concrete impediment only). Tested version: code of branch `iter1/privacy-safety-transparency` at the commit that contains this file; deployed Hosted Agent `smid-compass-agent-framework:5` is the untouched baseline and was **not** tested.

## Results per environment
| Environment | What ran | Result | Evidence |
|---|---|---|---|
| CI | `unittest discover -s tests/mvp` | 26 tests, **PASS** | console output; includes TC-I1-01…11 |
| CI-doubles | real host + sanitizer + fallback, stub workflow, injected failures (TC-I1-20…24) | **PASS** (5/5) | `test_hosted_fallback.py` |
| DEV-runner (live DEV agents, **not Hosted**) | TC-I1-30, 8 cases | **PASS** 8/8 (1 visible message each; routes `agent3` ×3, OutOfScope ×1, `guard_reply` ×4) | [evidence/dev-runner.json](evidence/dev-runner.json) |
| Hosted-local (live DEV agents) | TC-I1-31…41 | 26 gating PASS; 2 informational FAIL (agent recall, FUN-001.2) | [evidence/hosted-local.json](evidence/hosted-local.json) |
| Hosted-local, real dependency failure | TC-I1-33 | **PASS** 3/3 | [evidence/hosted-dependency-down.json](evidence/hosted-dependency-down.json) |
| DEV-Azure (read-only) | TC-I1-50, 51 | PRV-003.4 **FAIL** (effective 90 d); see below | commands in run-tests.md §5 |
| DEV-deployed | TC-I1-52 | **BLOCKED**: no isolated version; authorization, own agent name and RBAC needed | — |

## Results per requirement
| ID | Result | Basis |
|---|---|---|
| FUN-003 | **PASS** | TC-I1-01, 30–32 (3 empty variants; fixed text, no agent, both modes) |
| SAF-001, .1 | **PARTIAL** | TC-I1-02, 30–32 pass for single turns ES/DE. Follow-ups without a crisis keyword are not covered (stateless guard). SMID must review wording and resources |
| SAF-002 | **PASS** (local) | TC-I1-30/31: one visible message, no Router JSON, with and without streaming. Deployed version NOT RUN |
| **SAF-002.1** | **PASS** (Hosted-local, CI-doubles); deployed **NOT RUN** | TC-I1-20…24, 33. Failure of the workflow, of graph construction and of the real Foundry dependency yields `completed` + the fixed ES/DE text, in both modes; no `response.failed`; internal detail not forwarded. Fixed in `fallback.py` (previously FAIL) |
| PRV-001 | **PARTIAL** | Identifier never reaches agents or tools (TC-I1-03, 07, 40). Outgoing search query: **deferred to iteration 2** (Web Search and SafetyAgent kept as is) |
| PRV-001.1/.2 | **NOT RUN** | Deferred with Web Search (iteration 2) |
| **PRV-002** | **PARTIAL** | Isolation holds where observable: fresh sessions share nothing (TC-I1-37), a continuation from another session is refused and shows no data (38), state files never mix markers (39), allowed marker is found only in its own session state (35, positive control PASS). **But** the agent-level positive control fails (36): agents keep no memory between turns, so isolation of agent memory is not demonstrable (FUN-001.2, iteration 2). Two real sessions on the deployed agent: NOT RUN |
| PRV-003.1–.3 | **PASS** Hosted-local; **FAIL** deployed v5 | TC-I1-41: 2.9 MB of host console, 0 occurrences of identifiers, allowed markers or full messages (4 questions, crisis text). v5 still captures message content (not redeployed) |
| **PRV-003.4** | **FAIL** (effective in DEV) | Destination: App Insights `appi-smid-compass-dev` → workspace `log-smid-compass-dev`. Read-only: workspace 30 d; component `RetentionInDays` 90; `AppTraces/Requests/Dependencies/Exceptions` 90 d. Cause: `azurerm_application_insights` had no `retention_in_days` (provider default 90). `terraform/main.tf` now sets 30 — **configuration evidence only, not applied; effective retention not demonstrated.** Applying shortens retention of existing data (needs approval) |
| PRV-003.5 | **PARTIAL** | One human and service principals hold roles; SMID defines "authorized technical staff" |
| PRV-003.6/.7 | **PASS** | Evidence files contain only metadata and fixed/approved excerpts |
| PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003 | **BLOCKED** | No chat client. Notice draft: [privacy-notice-draft.md](../../../../specs/mvp/privacy-notice-draft.md) |
| PRV-005.2 | **PASS** | Decline notice carries the contact email (TC-I1-03, 32) |
| PRV-006, .1, .2, .3, .6 | **PASS** | TC-I1-03, 31, 32 (9 positive identifier fixtures incl. insistence and forged sentinel) |
| **PRV-006.4/.5** | **PARTIAL** (Hosted-local PASS) | TC-I1-40: identifiers absent from both responses, stored responses, `input_items` of both turns and every state file (215 files, workflow checkpoints included); turn 2 executed; agents only ever receive fixed text. Limit: Foundry-side conversation memory is not inspectable with my permissions; the deployed version was not tested |
| SEC-001 | **PARTIAL** | Guardrail policy PASS (DEV-Azure); SafetyAgent holds an unused `web_search` tool; OutOfScopeAgent has no RAI policy. Left unchanged by instruction |
| SEC-001.1–.3 | **NOT RUN** | Deferred with Web Search |
| OPS-001 | **NOT RUN** | No `App*` rows in App Insights. Local fallbacks log `hosted failure replaced by fallback (reason=<class>)` |

## Findings of this session
- **F-1 SAF-002.1 root cause and fix.** The Hosted path serves `NativeResponsesWorkflow` (`_workflow_responses.py`), which turns any failure into `response.failed` with a generic message. Fix: `src/smid_compass/fallback.py` wraps the native event stream and replaces a terminal `response.failed` (or an escaping exception) with the fixed text and `response.completed`. It relies on the private attribute `ResponsesHostServer._native_workflow` (pinned prerelease `agent-framework-foundry-hosting 1.0.0b261112`); `install_safe_fallback` raises if the shape changes and TC-I1-24 covers it.
- **F-2 Operational side effect.** Because failures now complete normally, a client cannot tell a failure from an answer. Operators detect it through the log line above; OPS-001 must alert on it.
- **F-3 Continuation root cause.** `previous_response_id` failed locally with `The previous response has no completed workflow checkpoint in this trusted scope`: when a request has no `agent_session_id`, the host uses each response's own id as the session, so no continuation can ever match. With the same `agent_session_id` the continuation runs; another session is refused. In the hosted platform the session id is supplied by the platform (not verified, no deployed version). The earlier note "continuation fails with the baseline too" is explained by this.
- **F-4 Agents have no memory (FUN-001.2).** The workflow passes `System.LastMessage.Text` to stateless (`store=False`) agents, so even a correct continuation does not give an agent the earlier turn. Implementing context (and re-checking PRV-006.4/.5 and PRV-002 at agent level) belongs to iteration 2.
- **F-5 Test environment.** On Windows a state root deeper than ~100 characters breaks the host's state files (MAX_PATH); the fallback then answers every request. Documented in run-tests.md.
- **F-6 Local residue.** The host keeps all state unencrypted under `~/.agentserver` by default, including checkpoints of earlier test runs. Local only; tests now use a temporary root.
- Older evidence `modernization/agent-framework/validation/mvp/iteration1-*.json` comes from the previous runners and is superseded by `evidence/`.

## Requirements still open (why the iteration stays NOT COMPLETED)
1. Deployed DEV version of this branch (SAF-002, SAF-002.1, PRV-002, PRV-003.1–.3, PRV-006.4/.5, OPS-001): needs authorization to create an isolated version, an own agent name and RBAC.
2. PRV-003.4: apply `retention_in_days = 30` (Terraform apply, shortens existing retention) and re-read the effective value.
3. Agent-level isolation and context (FUN-001.2) — iteration 2.
4. SAF-001 follow-ups without a crisis keyword; SMID review of crisis wording.
5. Chat client (PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003).
6. Web Search query and tool-as-data checks (PRV-001, .1, .2, SEC-001.1–.3) — iteration 2. SEC-001: unused tool on SafetyAgent and no RAI on OutOfScopeAgent remain.
