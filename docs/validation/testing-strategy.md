# SMID Compass testing strategy and governance / Estrategia y gobernanza de pruebas

**Status / Estado:** proposal for Product Owner approval / propuesta pendiente de aprobación. Nothing in runners, Azure or PROD has been changed to implement it. / No se ha modificado ningún runner, Azure ni PROD para implementarla.

**Origin of the previous approach / Origen del enfoque anterior:** [test-plan.md](mvp/test-plan.md) (commit `3773c62`, 2026-11-25) put the manual [DEV user checklist](../../modernization/agent-framework/validation/pruebas-de-usuario.md) (from `20d184b`, 2026-11-23) first and mixed technical checks with user checks. Hosted-local and DEV-runner were added in iteration 1 as diagnostic tools and drifted into de facto phases. This document replaces that sequence. / El plan anterior ponía primero la checklist manual y mezclaba pruebas técnicas con pruebas de usuario. Hosted-local y DEV-runner nacieron en la iteración 1 como herramientas de diagnóstico y acabaron funcionando como fases. Este documento sustituye esa secuencia.

## 1. Flow / Flujo obligatorio

```
Unit tests / CI → Azure DEV automated → Azure DEV UAT → Quality gate + PO approval → Azure PROD
```

No other mandatory phase exists. / No hay otras fases obligatorias.

| Stage / Fase | Who / Quién | What / Qué | Exit / Salida |
|---|---|---|---|
| Unit tests / CI | automation | Unit and regression tests, test doubles, controlled failure injection, no Azure | all green on the commit |
| Azure DEV automated | automation | Same requirement-linked cases against the **deployed** version in the existing DEV; also read-only checks of effective Azure configuration | no FAIL on gating cases; results recorded with commit and deployed version |
| Azure DEV UAT | Product Owner | Observable behaviour, answer quality and usefulness, conversational experience, clarity of messages, Safety and Privacy as the user sees them | acceptance criteria signed |
| Quality gate + PO approval | Product Owner | Explicit approval; open risks recorded in [release-readiness.md](mvp/release-readiness.md) | explicit decision |
| Azure PROD | team, after approval | Deployment only after approval, then automated smoke tests | smoke green |

Rule: technical tests are automated by default. A manual technical test needs a written justification in the case catalog. The Product Owner never runs a technical check that can be automated. / Las pruebas técnicas se automatizan por defecto; una excepción manual exige justificación escrita. La Product Owner no ejecuta pruebas técnicas automatizables.

## 2. Categories in Azure DEV automated / Categorías

Each category applies only where the iteration's requirements call for it. / Cada categoría se aplica solo si los requisitos de la iteración lo piden.

| Category / Categoría | Iteration 1 | Notes / Notas |
|---|---|---|
| Integration, System, End-to-End, Functional | yes | Hosted Agent `/responses` against the deployed version |
| Security, Safety | yes | guard fixtures, forged sentinel, crisis, fallback |
| Data protection and privacy | yes | identifiers absent from responses, input items and telemetry; effective retention |
| API and streaming | yes | stream and non-stream, event order, terminal event |
| Session management | yes | continuity and isolation through `agent_session_id` / `previous_response_id` |
| Regression | yes | all previous iterations' gating cases |
| Effective Azure configuration | yes | read-only `az rest` / `az role assignment list`; no writes |
| Performance and stress, token and cost | no (iteration 3) | per the [implementation plan](../plans/compass-mvp-implementation.md) |
| Web Search (outgoing query, external content) | no (iteration 2) | deferred; tool and SafetyAgent unchanged |

## 3. Automation and evidence / Automatización y evidencias

Reuse what exists; do not build a new framework. / Reutilizar; no crear un framework nuevo.

| Need / Necesidad | Existing component / Componente existente | Gap / Carencia |
|---|---|---|
| Full run per iteration | `python -m unittest discover -s tests/mvp` and the Hosted runner | no single PowerShell entry point |
| Selective by requirement or case ID | none; case IDs exist only as row names | add a filter argument (`CASES=TC-I1-37,…`, `REQ=PRV-002`) and tag rows with TC IDs |
| Regression of earlier iterations | the same discovery covers it | gating cases need a flag; informational cases must not gate |
| Reproducible from PowerShell | commands in [run-tests.md](mvp/testing/iteration-1/run-tests.md) are bash-style | give PowerShell equivalents |
| CI/CD later | unittest exit codes and runner exit codes | no pipeline file yet (none planned now) |
| Commit and deployed version | not recorded by the runners | write `git rev-parse HEAD`, the dirty flag, and the agent version read from the target into every evidence file |
| Automatic results and evidence | runners write sanitized JSON under `evidence/` | `results.md` is still filled by hand; generate its table from the JSON |
| Sensitive data in evidence | fixtures are synthetic; evidence stores counts and booleans, not texts | keep; add a check that fails the run if a fixture identifier appears in an evidence file |
| Traceability | [traceability.md](mvp/traceability.md) and `test-cases.md` | keep one ID per case; UAT reuses the same IDs |

## 4. Governance / Gobernanza

- This document is the single source for the test flow. Other documents link here and do not restate the flow. / Este documento es la fuente única; los demás enlazan aquí.
- Hosted-local and DEV-runner are **auxiliary diagnostic tools**, used when a failure needs local state inspection, a failure the deployed service cannot be made to produce, or a pre-deployment smoke. They are not acceptance phases, and their results do not replace DEV automated results. / Hosted-local y DEV-runner son herramientas auxiliares de diagnóstico, no fases de aceptación.
- A full campaign is not repeated in another environment without a demonstrated technical need written in the results. / No se repite una campaña completa en otro entorno sin necesidad técnica demostrada.
- Environment labels in results: `CI`, `DEV automated (deployed vX)`, `UAT`, `PROD smoke`, and for auxiliary tools `aux:Hosted-local`, `aux:DEV-runner`.
- Referenced from: [docs/README.md](../README.md), [test-plan.md](mvp/test-plan.md), [release-readiness.md](mvp/release-readiness.md). The repository has no `CLAUDE.md`, `AGENTS.md` or CI configuration, so these are the governance documents today.

## 5. Constraints that stay / Restricciones

No PROD change. No new infrastructure without approval. No Terraform apply or deployment yet. No MVP scope growth. Telemetry retention is reviewed independently. Web Search stays in iteration 2. The iteration stays **Not completed** until its acceptance criteria are met. / Sin cambios en PROD, sin infraestructura nueva ni Terraform apply ni despliegue sin aprobación; retención de telemetría con revisión independiente; Web Search en la iteración 2; la iteración sigue **Not completed**.
