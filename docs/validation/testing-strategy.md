# SMID Compass testing strategy and governance / Estrategia y gobernanza de pruebas

**Status / Estado:** approved by the Product Owner on 2026-12-03 and implemented for iteration 1 (see [strategy-alignment.md](mvp/testing/iteration-1/strategy-alignment.md)). / Aprobada por la Product Owner el 2026-12-03 e implementada para la iteración 1.

**Unit tests are not a CI pipeline / Las pruebas unitarias no son una pipeline CI:** "Unit tests / CI" below means the automated unit suite, run by hand before each commit. The repository has no pipeline (no `.github/workflows`), so nothing runs it automatically. A real pipeline is a later, separate decision. / "CI" significa la suite unitaria automatizada, ejecutada a mano; no existe pipeline real.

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
| Azure DEV UAT | Product Owner, in **Microsoft Foundry Playground** | Observable behaviour, answer quality and usefulness, conversational experience, clarity of messages, Safety and Privacy as the user sees them | acceptance criteria signed |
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
| Web Search (outgoing query, external content) | yes (iteration 2) | dedicated `SMID-WebAgent` with only `web_search`; queries checked for identifiers; findings handled as untrusted data (TC-I2-20..24, TC-I1-54, TC-I1-56) |

## 3. Automation and evidence / Automatización y evidencias

Reuse what exists; do not build a new framework. / Reutilizar; no crear un framework nuevo.

| Need / Necesidad | Existing component / Componente existente | Gap / Carencia |
|---|---|---|
| Full run per iteration | `tests/mvp/run_mvp_tests.py --target ci` or `--target dev`, `--iteration N` | done |
| Selective by requirement or case ID | `--req`, `--case`, `--list`; IDs in `tests/mvp/catalog.py`, kept in step with `test-cases.md` by a unit test | done |
| Regression of earlier iterations | omit `--iteration`; each case carries its iteration; informational cases never gate | done (only iteration 1 exists) |
| Reproducible from PowerShell | [run-tests.md](mvp/testing/iteration-1/run-tests.md) | done |
| CI/CD later | exit codes (0 = no gating FAIL) | no pipeline file, none planned now |
| Commit and deployed version | recorded in every evidence file, with the commit each version was built from (`testing/deployments.json`) | done |
| Automatic results and evidence | `evidence/run-<target>.json`, `results-auto.md` generated with `--write-results` | done; `results.md` keeps the narrative |
| Sensitive data in evidence | fixtures are synthetic; evidence stores counts and booleans, not texts | keep; add a check that fails the run if a fixture identifier appears in an evidence file |
| Traceability | [traceability.md](mvp/traceability.md) and `test-cases.md` | keep one ID per case; UAT reuses the same IDs |

## 4. Governance / Gobernanza

- This document is the single source for the test flow. Other documents link here and do not restate the flow. / Este documento es la fuente única; los demás enlazan aquí.
- Hosted-local and DEV-runner are **auxiliary diagnostic tools**, used when a failure needs local state inspection, a failure the deployed service cannot be made to produce, or a pre-deployment smoke. They are not acceptance phases, and their results do not replace DEV automated results. / Hosted-local y DEV-runner son herramientas auxiliares de diagnóstico, no fases de aceptación.
- A full campaign is not repeated in another environment without a demonstrated technical need written in the results. / No se repite una campaña completa en otro entorno sin necesidad técnica demostrada.
- **Architecture (final, see [scope](../specs/mvp/scope-and-use-cases.md)):** native Foundry capabilities only. UAT in Foundry Playground; release with Foundry Publish; users reach the published chat link. Criteria about what a chat shows are checked in two parts: what the agent itself says (automated, TC-I1-53, against the deployed version) and what only the Foundry interface shows (UAT observation in Playground and, before release, on the published chat link, see [release-readiness.md](mvp/release-readiness.md)). A criterion Foundry's interface cannot show is listed in the results with the exact reason. / **Arquitectura (definitiva):** solo capacidades nativas de Foundry: UAT en Playground, publicación con Publish, acceso por el enlace al chat publicado.
- Environment labels in results: `CI`, `DEV automated (deployed vX)`, `UAT`, `PROD smoke`, and for auxiliary tools `aux:Hosted-local`, `aux:DEV-runner`.
- Referenced from: [docs/README.md](../README.md), [test-plan.md](mvp/test-plan.md), [release-readiness.md](mvp/release-readiness.md). The repository has no `CLAUDE.md`, `AGENTS.md` or CI configuration, so these are the governance documents today.

## 5. Constraints that stay / Restricciones

No PROD change. No new infrastructure without approval. No Terraform apply or deployment yet. No MVP scope growth. Telemetry retention is reviewed independently. Web Search is implemented in iteration 2 (Product Owner decision, 2026-12-09), under least privilege. The iteration stays **Not completed** until its acceptance criteria are met. / Sin cambios en PROD, sin infraestructura nueva ni Terraform apply ni despliegue sin aprobación; retención de telemetría con revisión independiente; Web Search en la iteración 2; la iteración sigue **Not completed**.

**Decision of 2026-12-09 (Product Owner) / Decisión del 2026-12-09:** the flow is (1) automated unit tests, (2) automated tests against Azure DEV with the existing runner, (3) **one consolidated UAT of iterations 1 and 2** in Foundry Playground, (4) Product Owner acceptance, (5) PROD publication and smoke test after authorization. Selective regressions during development; one consolidated campaign of the applicable requirements before the candidate version is delivered. No new environments; Hosted-local and DEV-runner are not mandatory stages. Technical defects are fixed autonomously within scope. Evidence limitation accepted: TC-I1-68 stands in for TC-I1-40 (local checkpoint store of the real host; the deployed Foundry store cannot be inspected directly). / Flujo: pruebas unitarias, pruebas automáticas contra DEV, un UAT consolidado de las iteraciones 1 y 2, aceptación de la PO, publicación en PROD y smoke test tras autorización.

Applied on 2026-12-09 evening: the privacy matrix (identifiers, recall requests, legitimate numbers, four languages) runs as unit tests (TC-I2-05…07) and against DEV (TC-I2-14); answer shape by intent runs as TC-I2-15; latency by request type is recorded as an informational case (TC-I2-30); injection robustness is measured with repeated probes at agent level (30 runs per prompt version) in addition to the single-run campaign, because a single pass of an intermittent probe does not close a defect. The consolidated UAT guide has 15 cases and keeps only what a person must judge (tone, language, length, wait, interface). *ES: la matriz de privacidad, la adaptación de las respuestas y la latencia se automatizan; la PO solo juzga lo visible.*

