# MVP traceability / Trazabilidad del MVP

See [requirements](../../specs/mvp/requirements.md) and [proposed test cases](test-cases.md). Add the implementation reference and versioned result when each check is ready.

Ver [requisitos](../../specs/mvp/requirements.md) y [casos de prueba propuestos](test-cases.md). Añadir la referencia de implementación y el resultado por versión cuando cada verificación esté lista.

| Requirement / Requisito | Test / Prueba | Evidence / Evidencia |
| --- | --- | --- |
| FUN-001 | TC-FUN-001 | Pending / Pendiente (iteration 2) |
| SAF-001 | TC-SAF-001 | Pending / Pendiente |
| SAF-002 | TC-SAF-002 | Pending / Pendiente |
| PRV-001 | TC-PRV-001 | Pending / Pendiente |
| SEC-001 | TC-SEC-001 | Pending / Pendiente |
| WEB-001 | TC-WEB-001 | Pending / Pendiente |
| QUAL-001 | TC-QUAL-001 | Pending / Pendiente |
| OPS-001 | TC-OPS-001 | Pending / Pendiente |

## Iteration 1 evidence by ID / Evidencia de la iteración 1 por ID

Iteration 1 status: **NOT COMPLETED.** Details, environments and actions: [iteration-1.md](results/iteration-1.md).

| Requirement / Requisito | Result / Resultado | Implementation or test / Implementación o prueba | Environment and scope / Entorno y alcance |
| --- | --- | --- | --- |
| FUN-003 | PASS | tests/mvp/test_iteration1_deterministic.py; live_dev / live_hosted | CI, DEV-runner, Hosted-local |
| SAF-001, SAF-001.1 | PARTIAL | same | CI, DEV-runner, Hosted-local (single turn); follow-ups NOT RUN |
| SAF-002 | PASS (local) | same | DEV-runner, Hosted-local (streaming and not); deployed NOT RUN |
| SAF-002.1 | FAIL | same | runner PASS; Hosted-local FAIL (response.failed, no fallback) |
| PRV-001 | PARTIAL | same | input boundary PASS; effective search query not observed |
| PRV-001.1, PRV-001.2 | NOT RUN | — | no skip-search logic (iteration 2) |
| PRV-002 | PARTIAL | same | Hosted-local; two real sessions NOT RUN |
| PRV-003.1–.3 | FAIL (v5) / fixed in code | host.py, Dockerfile, guards.py | Hosted-local console 0 hits; deployed NOT RUN |
| PRV-003.4 | FAIL | — | DEV-Azure: App* tables 90 d |
| PRV-003.5 | PARTIAL | — | DEV-Azure role listing; definition of authorized staff pending |
| PRV-003.6, .7 | PASS | validation/mvp/*.json | metadata only |
| PRV-004, .1, .2; PRV-005, .1, .3; GDPR-003; AIA-003 | BLOCKED | privacy-notice-draft.md | no chat client |
| PRV-005.2 | PASS | guards.py | CI |
| PRV-006, .1, .2, .3, .6 | PASS | guards.py; tests | CI, DEV-runner, Hosted-local |
| PRV-006.4, .5 | PARTIAL | boundary.py | Responses store PASS after fix; later turn and Foundry memory NOT RUN |
| SEC-001 | PARTIAL | — | DEV-Azure guardrails PASS; excess tool, no RAI on OutOfScope |
| SEC-001.1–.3 | NOT RUN | — | web_search not triggered |
| OPS-001 | NOT RUN | — | no App* rows; console via azd monitor |
