# Iteration 1 test results / Resultados de pruebas de la iteración 1

Status of the iteration / Estado: **NOT COMPLETED** (see "Requirements still open"). Spec: `origin/main` `a1ddced`. Catalog: [test-cases.md](test-cases.md). Commands: [run-tests.md](run-tests.md). Generated table per case: [results-auto.md](results-auto.md). Strategy: [testing-strategy.md](../../../testing-strategy.md). Date: 2026-12-03.

Labels: PASS, FAIL, PARTIAL, NOT RUN, BLOCKED (concrete impediment only).

**Tested version / Versión probada:** Azure DEV Hosted Agent `smid-compass-agent-framework` **v6**, built from commit `c7937bd` (image `azd-deploy-1796319784`); code under test unchanged since (`src/` identical to HEAD, recorded in the evidence). v5 is kept as rollback. Runner and catalog files added after that commit do not affect the deployed image.

## Results per environment
| Environment | What ran | Result | Evidence |
|---|---|---|---|
| CI (unit suite) | `--target ci`: TC-I1-01…11, 20…26 (18 cases, 28 tests) | **PASS** 18/18 | [run-ci.json](evidence/run-ci.json) |
| **Azure DEV v6** | `--target dev --iteration 1`: TC-I1-31, 32, 34…38, 40…42, 50, 51 | 25 PASS · 3 FAIL (TC-I1-36 ×2 informational; **TC-I1-42 gating**) · 2 PARTIAL (TC-I1-40, 51). Run of 2026-12-04, commit `48aae3c`, deployed v6 | [run-dev.json](evidence/run-dev.json) |
| aux: Hosted-local | state-file scans TC-I1-35, 39, 40 and local console TC-I1-41 | see "Auxiliary" below | [run-local.json](evidence/run-local.json) |
| aux: Hosted-local, real dependency failure | TC-I1-33 (earlier runner, same code) | **PASS** 3/3 | [hosted-dependency-down.json](evidence/hosted-dependency-down.json) |
| Retired | DEV-runner (TC-I1-30) and the earlier Hosted-local runner | history only | `dev-runner.json`, `hosted-local.json` |

Azure DEV v6 per case: TC-I1-31 **PASS** (16 rows: 8 inputs × stream and non-stream; one visible message, no Router JSON, exact fixed text for guard cases, sequence numbers increasing); TC-I1-32 **PASS** (14 guard fixtures); TC-I1-34 **PASS**; TC-I1-35 **PASS**; TC-I1-36 **FAIL** (informational: agents keep no memory, FUN-001.2, iteration 2); TC-I1-37 **PASS**; TC-I1-38 **PASS**; TC-I1-40 **PARTIAL**; TC-I1-41 **PASS** (34 sessions, 2.1 MB of container console read with `azd ai agent monitor`, 27 needles, 0 hits); TC-I1-42 **FAIL** (with Application Insights connected: 12 619 traces, 859 dependencies, 37 requests, 34 exceptions, 79 GenAI-content rows; 104 rows contain test identifiers/markers); TC-I1-50 **PASS**; TC-I1-51 **PARTIAL**.

## Results per requirement
| ID | Result | Basis |
|---|---|---|
| FUN-003 | **PASS** | TC-I1-01 (CI), 31, 32 (Azure DEV v6) |
| SAF-001, .1 | **PARTIAL** | TC-I1-02, 31, 32 pass for single turns ES/DE. Follow-ups without a crisis keyword are not covered (stateless guard). SMID must review wording and resources |
| SAF-002 | **PASS** | TC-I1-23, 31 on v6, both modes |
| **SAF-002.1** | **PASS** in CI and aux; **not demonstrable in DEV** | TC-I1-20…26: workflow failure, graph failure and failure **after text was streamed** end `completed` with the fixed ES/DE text, no `response.failed`, items closed, no internal detail; TC-I1-33 with a real unreachable dependency. A dependency failure cannot be forced in the deployed agent without changing its configuration, so there is no DEV case |
| PRV-001 | **PARTIAL** | Identifier never reaches agents or tools (TC-I1-03, 07, 40). Outgoing search query: iteration 2 |
| PRV-001.1/.2 | **NOT RUN** | Deferred with Web Search |
| **PRV-002** | **PARTIAL** | v6: fresh sessions share nothing (TC-I1-37), a continuation from another session shows no data (38), the positive control proves a datum is observable in its own session (35). Agent-level memory does not exist yet (36), so isolation of agent memory cannot be shown; local state files never mix markers (39, aux) |
| **PRV-003.1–.3** | **FAIL** (telemetry) / PASS (console) | Container console of v6: 0 occurrences of identifiers, markers or full messages (TC-I1-41); audit fields hold no text (TC-I1-06). **FAIL on telemetry (TC-I1-42, F-7):** once Application Insights is connected, the Foundry service (`responsesapi`) records full prompts and answers in `AppGenAIContent` and `AppDependencies`, outside the container's control |
| **PRV-003.4** | **PASS** (configuration) | TC-I1-50: workspace 30, component 30, the 12 Compass `App*` tables analytic 30 and total 30, plan Analytics. Data older than the setting is purged by the service on its own schedule (not observable here). Declared in `terraform/retention.tf` + `main.tf`; the Terraform state does not track the tables yet (F-10) |
| PRV-003.5 | **PARTIAL** | Agent identity holds no role; guardrail policy all 9 filters blocking; 1 human holds a privileged role at subscription scope. SMID has not defined "authorized technical staff" |
| PRV-003.6/.7 | **PASS** | Evidence files contain only metadata, counts and fixed/approved excerpts |
| PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003 | **BLOCKED** | No chat client. Notice draft: [privacy-notice-draft.md](../../../../specs/mvp/privacy-notice-draft.md) |
| PRV-005.2 | **PASS** | Decline notice carries the contact email (TC-I1-03, 32) |
| PRV-006, .1, .2, .3, .6 | **PASS** | TC-I1-03 (CI), 31, 32 (v6) |
| **PRV-006.4/.5** | **PARTIAL** | v6 TC-I1-40: identifiers absent from both responses, stored responses and input items of both turns (Responses API); turn 2 executed. The deployed state store is not readable (F-8). Local scan of the same code: every state file clean (aux) |
| SEC-001 | **PARTIAL** | Guardrail policy PASS; SafetyAgent holds an unused `web_search` tool; OutOfScopeAgent has no RAI policy. Left unchanged by instruction |
| SEC-001.1–.3 | **NOT RUN** | Deferred with Web Search |
| OPS-001 | **NOT RUN** | No telemetry in Application Insights (F-7); failures are visible only in the container console as `hosted failure replaced by fallback (reason=<class>)` |

## Auxiliary: state inspection on a local host
Why it exists: the deployed state store is not readable (F-8), so the checks that need files run on a local host built from the same code. Justified, narrow run (`--target local --case TC-I1-35 --case TC-I1-39 --case TC-I1-40 --case TC-I1-41`), not a campaign. Result: TC-I1-35, 39, 40, 41 **PASS** (5 rows, evidence [run-local.json](evidence/run-local.json)): the allowed marker is found only in its own session, no state file holds both markers, identifiers are in no response, stored response, input item or state file (workflow checkpoints included) after the later turn ran, and the local console has 0 hits. The runner also exercised the other API cases there (all PASS, TC-I1-36 informational FAIL).

## Findings of this session
- **F-1 SAF-002.1 root cause and fix.** The Hosted path serves `NativeResponsesWorkflow` (`_workflow_responses.py`), which turns any failure into `response.failed` with a generic message. Fix: `src/smid_compass/fallback.py` wraps the native event stream and replaces a terminal `response.failed` (or an escaping exception) with the fixed text and `response.completed`. It relies on the private attribute `ResponsesHostServer._native_workflow` (pinned prerelease `agent-framework-foundry-hosting 1.0.0b261112`); `install_safe_fallback` raises if the shape changes and TC-I1-24 covers it.
- **F-2 Operational side effect.** Because failures now complete normally, a client cannot tell a failure from an answer. Operators detect it through the log line above; OPS-001 must alert on it.
- **F-3 Continuation root cause.** `previous_response_id` failed locally with `The previous response has no completed workflow checkpoint in this trusted scope`: when a request has no `agent_session_id`, the host uses each response's own id as the session, so no continuation can ever match. With the same `agent_session_id` the continuation runs; another session is refused. In the hosted platform the session id is supplied by the platform (not verified, no deployed version). The earlier note "continuation fails with the baseline too" is explained by this.
- **F-4 Agents have no memory (FUN-001.2).** The workflow passes `System.LastMessage.Text` to stateless (`store=False`) agents, so even a correct continuation does not give an agent the earlier turn. Implementing context (and re-checking PRV-006.4/.5 and PRV-002 at agent level) belongs to iteration 2.
- **F-5 Test environment.** On Windows a state root deeper than ~100 characters breaks the host's state files (MAX_PATH); the fallback then answers every request. Documented in run-tests.md.
- **F-6 Local residue.** The host keeps all state unencrypted under `~/.agentserver` by default, including checkpoints of earlier test runs. Local only; tests now use a temporary root.
- Older evidence `modernization/agent-framework/validation/mvp/iteration1-*.json` comes from the previous runners and is superseded by `evidence/`.

- **F-7 Application Insights: no telemetry when disconnected; content recorded when connected.** On 2026-12-04, with authorization, the project was connected to `appi-smid-compass-dev` (project connection of category `AppInsights`, ApiKey, not shared) with content capture not enabled by us (`OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false` in the image and host). Telemetry flowed, but **full `gen_ai.input.messages`/`output.messages` and tool results were recorded by the Foundry service itself** (`AppRoleName=responsesapi`, agents `SMID-RouterAgent`, `SMID-PassGuide`, `SMID-SafetyAgent`; tables `AppGenAIContent`, `AppDependencies`), not by the container; the container rows (`AppTraces`, `AppRequests`) carried no message text. No documented service-side switch to turn this off was found (only disconnecting). TC-I1-42 therefore **FAILs** (PRV-003.1–.3). **The connection was removed after the run** to honour the no-content condition (project back to only the Container Registry connection); the synthetic rows expire with the 30-day retention. Terraform does not declare the connection, because the effective state has none. Earlier state (before 2026-12-04): 0 rows, no connection, the container's own exporter logs a 403 to Agent365. Reconnect only after a content control exists. Previous finding text: after 34 sessions on v6 the six `App*` tables had 0 rows. After 34 sessions on v6, the six `App*` telemetry tables have 0 rows. The Foundry project has only a Container Registry connection and no Application Insights connection, so the platform injects no connection string; the container's own exporter logs a 403 to Agent365. PRV-003.1–.3 can therefore be shown only on the container console, and OPS-001 has no telemetry to alert on. Fixing it means connecting the project to `appi-smid-compass-dev` (an Azure/Terraform change): **needs authorization**.
- **F-8 What is not readable on the deployed agent.** The Foundry state store (workflow checkpoints) answers 401 `x-foundry-foundation-token missing` (platform-injected header only), and the session file area is empty. Alternatives found and used: the Responses API (`GET /responses/{id}`, `/input_items`) for stored responses, `azd ai agent monitor` for the container console, and an equivalent local scan of the same code (aux). Alternatives not available: reading checkpoints from the platform store.
- **F-9 Quality observations for UAT** (not technical failures; see [uat/iteration-1.md](../../uat/iteration-1.md)): answers can start with `SPANISH:`; a German passport question was answered in Spanish once; a follow-up answer repeated the user's question. Same behavior in v5.
- **F-10 Terraform and the tables.** `terraform/retention.tf` declares the 12 Compass tables at 30/30 days. Import is not possible with azurerm 4.81 (the importer leaves `workspace_id` empty and Read fails with "cannot parse an empty string"); the resource's Create is a plain PUT of the same values, so `terraform plan` shows **12 to add, nothing else**, and the first apply would only bring the tables under state. Not applied: needs the Product Owner's authorization. Destroying a table resource resets it to the workspace default.
- **F-11 Rollback verified.** `scripts/dev_version.py pin 5` served v5 (visible by its Router JSON and PII echo), `latest` served v6 again; v5's image is still in the registry. Procedure in [run-tests.md](run-tests.md).
- **F-12 Retired runners.** `live_dev_iteration1.py` and `live_hosted_iteration1.py` were merged into `run_mvp_tests.py`; the evidence they produced stays as history.

## Requirements still open (why the iteration stays NOT COMPLETED)
1. **Telemetry (F-7):** PRV-003.1–.3 FAIL on telemetry while connected (service-side content). Needs a service-side content control (Foundry/Microsoft) or a decision by the Product Owner; OPS-001 depends on a connected telemetry.
2. **PRV-006.4/.5, PRV-002:** the deployed state store and agent-level memory are not observable; agent memory (FUN-001.2) is iteration 2.
3. **Terraform state:** `retention.tf` is declared; plan 2026-12-04: 12 to add, 0 to change, 0 to destroy; not applied (needs authorization).
4. **SAF-001:** follow-ups without a crisis keyword; SMID review of the crisis wording.
5. **PRV-003.5:** SMID must define "authorized technical staff"; one human holds a privileged role.
6. **Chat client** (PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003).
7. **UAT** by the Product Owner with [the guide](../../uat/iteration-1.md).
8. **Web Search** checks (PRV-001, .1, .2, SEC-001.1–.3) — iteration 2. SEC-001: unused tool on SafetyAgent and no RAI on OutOfScopeAgent remain.
