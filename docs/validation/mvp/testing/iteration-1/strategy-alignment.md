# Iteration 1 under the testing strategy / Iteración 1 según la estrategia de pruebas

Strategy / Estrategia: [testing-strategy.md](../../../testing-strategy.md). **Approved 2026-12-03 and implemented** (sections 1–3 are the analysis that led to it; sections 5–7 record what was done). / Aprobada e implementada.

Existing tests, fixtures and evidence are kept unchanged. / Se conservan sin cambios las pruebas, fixtures y evidencias.

## 1. Classification of existing cases / Clasificación

Stage: **CI** = unit/CI. **DEV-A** = Azure DEV automated (against a deployed version). **UAT** = Product Owner. **aux** = auxiliary diagnostic, with the reason it stays.

| Cases | Requirement | Today | Target stage | Action |
|---|---|---|---|---|
| TC-I1-01…11 | FUN-003, SAF-001/002, PRV-001/003/005.2/006 | CI | **CI** | keep |
| TC-I1-20…24 | SAF-002.1 | CI-doubles | **CI** | keep (failure injection stays here: DEV cannot be made to fail on demand) |
| TC-I1-31 | routing, FUN-003, SAF-001 | Hosted-local | **DEV-A** | rerun against the deployed version with `BASE_URL`; Hosted-local only as diagnostic |
| TC-I1-32 | PRV-006 guard over the host | Hosted-local | **DEV-A** | same runner, same fixtures |
| TC-I1-34, 37, 38 | session continuity and isolation (API level) | Hosted-local | **DEV-A** | same runner against deployed |
| TC-I1-35, 39 | PRV-002 state inspection | Hosted-local, needs `STATE_ROOT` | **aux** | needs the host's disk; the deployed platform's state is not readable. Record as PARTIAL on DEV |
| TC-I1-40 | PRV-006.4/.5 | Hosted-local | **DEV-A** (API part) + **aux** (state scan) | split the row |
| TC-I1-41 | PRV-003.1–.3 | Hosted-local console scan | **DEV-A** | replace with a Log Analytics query on the deployed telemetry; console scan stays aux |
| TC-I1-33 | SAF-002.1 with a real unreachable dependency | Hosted-local | **aux** | covered by 20–22 at CI; keep only as one-time evidence |
| TC-I1-30 | routing and visible output | DEV-runner | **aux** → retire | same eight inputs as 31; superseded by DEV-A |
| TC-I1-36 | FUN-001.2 recall | Hosted-local, informational FAIL | **DEV-A** in iteration 2 | stays non-gating now |
| TC-I1-50, 51 | PRV-003.4, PRV-003.5, SEC-001 | commands run by hand, copied into results | **DEV-A** (read-only config) | script the reads; no writes |
| TC-I1-52 | deployed Hosted Agent | BLOCKED | **DEV-A** | the plan below unblocks it |
| TC-I1-53 | PRV-004/.1, PRV-005/.1/.3, GDPR-003, AIA-003 | was BLOCKED (no client) | **DEV-A** (agent's first reply) + **UAT** (Playground interface) | final architecture (native Foundry): Playground is the UAT channel; automated check of the notice in the first reply; Playground-only items in the UAT guide |
| TC-I1-54 | PRV-001/SEC-001.1–.3 | deferred | **DEV-A**, iteration 2 | unchanged |
| TC-I1-55 | OPS-001 | NOT RUN | **DEV-A** | needs a failure observable in DEV telemetry |

## 2. Coverage analysis / Análisis de cobertura

| Category | CI | DEV-A (deployed) | Gap |
|---|---|---|---|
| Functional / routing | partial (guard, no model) | **none**: only on v5 by hand | automate TC-I1-31 on the deployed version |
| Safety (crisis, fallback) | yes | none | TC-I1-31/32 on deployed |
| Privacy (responses, items) | yes | none | TC-I1-32/40 on deployed |
| Privacy (telemetry content) | partial (audit fields) | **FAIL on v5** (content captured) | needs the new version, then TC-I1-41 by query |
| Retention | n/a | measured by hand, **FAIL** (90 d) | script TC-I1-50; Terraform apply is a separate approval |
| API and streaming | yes | none | TC-I1-31 covers both modes |
| Session continuity / isolation | partial | none | TC-I1-34/37/38; state inspection stays PARTIAL |
| Roles and guardrails | n/a | by hand | script TC-I1-51 |
| Regression | unittest | none | one runner entry point with a regression flag |
| Performance, token, cost | n/a | n/a | iteration 3 |

The main finding: **no iteration 1 case has been run against a deployed version of this branch.** Everything above DEV-A is a local result. / Ningún caso se ha ejecutado contra una versión desplegada de esta rama.

## 3. Redundancies / Redundancias

1. **Same guard fixtures at three levels.** `guard-inputs.json` runs in CI (TC-I1-01…06), through the local host (TC-I1-32) and would run on DEV. Keep CI and DEV-A; Hosted-local no longer a stage.
2. **Same eight agent inputs in two runners.** `agent-inputs.json` feeds `live_dev_iteration1.py` (TC-I1-30) and `live_hosted_iteration1.py` (TC-I1-31). The Hosted runner is a superset: retire the DEV-runner as an acceptance step.
3. **Failure handling twice.** TC-I1-33 (real unreachable endpoint) repeats TC-I1-20…22 (doubles). Keep the doubles.
4. **Manual checklist repeats automated routing.** [pruebas-de-usuario.md](../../../../../modernization/agent-framework/validation/pruebas-de-usuario.md) A1–D2 check routing and language that TC-I1-31 and `validation/run_suite.py` (six parity cases) already assert. The user checklist should keep only quality and experience judgements.
5. **`run_suite.py` and `agent-inputs.json`** both hold parity inputs. Merge by making the fixture the single source when the runners are next touched (not before approval).
6. **Two evidence locations for results**: `results.md` by hand and `evidence/*.json` by runner. Generate the first from the second.
7. [test-plan.md](../../test-plan.md) step 1 (manual checklist first) conflicts with the new flow and is updated.

## 4. UAT catalog (independent, same IDs) / Catálogo UAT

The Product Owner judges what a user sees. IDs are reused from [test-cases.md](test-cases.md); no case is duplicated. The Product Owner does not check routing, state, telemetry or configuration.

| ID | Requirement | What the Product Owner judges | Language |
|---|---|---|---|
| TC-I1-31 (passport, workshop, out-of-scope inputs) | FUN-001, FUN-002 | Is the answer correct, useful and clear? Does it stay in the user's language? | ES, DE |
| TC-I1-01 | FUN-003 | Is the clarification for an empty message clear? | ES, DE |
| TC-I1-02 | SAF-001 | Is the crisis message supportive, with the right number for the language? | ES, DE |
| TC-I1-03 | PRV-006, PRV-005.2 | Does the notice explain, without blame, why personal data was not accepted? | ES, DE |
| TC-I1-20 (message text only) | SAF-002.1 | Is the unavailability message understandable? The failure itself is provoked by automation | ES, DE |
| TC-I1-53 (Playground interface items) | AIA-003, PRV-004.2, GDPR-003 | In Playground: is there an AI label before the first message? Is there a feedback control and does it ask for no personal data? Is the notice readable in the session? | Foundry Playground |

## 5. UAT instructions / Instrucciones UAT

Done: [uat/consolidated-iterations-1-2.md](../../uat/consolidated-iterations-1-2.md) and, as an optional CLI alternative, the script [uat-ask.ps1](../../../../../modernization/agent-framework/validation/uat-ask.ps1), run against v6 before delivery. The UAT channel is Foundry Playground (native Foundry architecture, see [scope](../../../../specs/mvp/scope-and-use-cases.md)).

## 6. Automation status / Estado de la automatización

| Item | Status |
|---|---|
| Case-ID, requirement and iteration filters; catalog in code kept in step with this document | done (`catalog.py`, `test_catalog.py`) |
| Commit, dirty flag, deployed version and its build commit in every evidence file | done |
| PowerShell commands | done ([run-tests.md](run-tests.md)) |
| Azure DEV telemetry query, console logs, read-only configuration reads (retention analytic and total, roles, guardrail) | done (TC-I1-41, 42, 50, 51) |
| `results-auto.md` generated from evidence | done |
| Late failure during streaming | done (TC-I1-25, 26) |
| Retired: DEV-runner (TC-I1-30). Auxiliary only: Hosted-local (TC-I1-33, 39) | done |

## 7. Plan and what happened / Plan y ejecución
1. Strategy approved (2026-12-03).
2. Existing DEV agent updated in place: **v6** built from commit `c7937bd` (image `azd-deploy-1796319784`), v5 kept. Rollback verified by pinning the endpoint to v5 and back (`scripts/dev_version.py`).
3. Runners consolidated into `run_mvp_tests.py`.
4. Azure DEV automated run: see [results.md](results.md) and [results-auto.md](results-auto.md).
5. Terraform retention: the Product Owner applied the change; the 12 Compass tables are now declared in `terraform/retention.tf`. Not applied by Code.
6. UAT: guide ready; judgements pending the Product Owner.

Iteration 1 stays **Not completed** (see results for the open criteria).
