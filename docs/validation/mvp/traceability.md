# MVP traceability / Trazabilidad del MVP

See [requirements](../../specs/mvp/requirements.md) and [proposed test cases](test-cases.md). Add the implementation reference and versioned result when each check is ready.

Ver [requisitos](../../specs/mvp/requirements.md) y [casos de prueba propuestos](test-cases.md). Añadir la referencia de implementación y el resultado por versión cuando cada verificación esté lista.

| Requirement / Requisito | Test / Prueba | Evidence / Evidencia |
| --- | --- | --- |
| FUN-001 | TC-FUN-001 | Pending / Pendiente (iteration 2) |
| SAF-001 | TC-SAF-001 | Pending / Pendiente |
| SAF-002 | TC-SAF-002 | Pending / Pendiente |
| PRV-001 | PARTIAL | TC-I1-03, 07, 40 | input boundary PASS; outgoing search query deferred to iteration 2 |
| SEC-001 | TC-SEC-001 | Pending / Pendiente |
| WEB-001 | TC-WEB-001 | Pending / Pendiente |
| QUAL-001 | TC-QUAL-001 | Pending / Pendiente |
| OPS-001 | TC-OPS-001 | Pending / Pendiente |

## Iteration 1 evidence by ID / Evidencia de la iteración 1 por ID

Iteration 1 status: **NOT COMPLETED.** Details, environments and actions: [iteration-1.md](results/iteration-1.md). Test catalog, fixtures, commands and per-case results: [testing/iteration-1/](testing/iteration-1/results.md) (case IDs TC-I1-xx).

| Requirement / Requisito | Result / Resultado | Implementation or test / Implementación o prueba | Environment and scope / Entorno y alcance |
| --- | --- | --- | --- |
| FUN-003 | PASS | tests/mvp/test_iteration1_deterministic.py; live_dev / live_hosted | CI, DEV-runner, Hosted-local |
| SAF-001, SAF-001.1 | PARTIAL | same | CI, DEV-runner, Hosted-local (single turn); follow-ups NOT RUN |
| SAF-002 | PASS (local) | same | DEV-runner, Hosted-local (streaming and not); deployed NOT RUN |
| SAF-002.1 | PASS (Hosted-local) | fallback.py; test_hosted_fallback.py; live_hosted (TC-I1-20…24, 33) | injected and real dependency failure, both modes; deployed NOT RUN |
| PRV-001 | PARTIAL | TC-I1-03, 07, 40 | input boundary PASS; outgoing search query deferred to iteration 2 |
| PRV-001.1, PRV-001.2 | NOT RUN | — | deferred with Web Search (iteration 2) |
| PRV-002 | PARTIAL | live_hosted (TC-I1-34…39); fixtures/conversations.json | state/response isolation PASS; agent-level memory absent (FUN-001.2); deployed NOT RUN |
| PRV-003.1–.3 | PASS Hosted-local / FAIL v5 | host.py, Dockerfile, guards.py; TC-I1-41 | console scan 0 hits; deployed NOT RUN |
| PRV-003.4 | FAIL (effective) | terraform/main.tf (30 d, not applied); TC-I1-50 | DEV-Azure read: App* 90 d; configuration evidence only |
| PRV-003.5 | PARTIAL | — | DEV-Azure role listing; definition of authorized staff pending |
| PRV-003.6, .7 | PASS | validation/mvp/*.json | metadata only |
| PRV-004, .1, .2; PRV-005, .1, .3; GDPR-003; AIA-003 | BLOCKED | privacy-notice-draft.md | no chat client |
| PRV-005.2 | PASS | guards.py | CI |
| PRV-006, .1, .2, .3, .6 | PASS | guards.py; fixtures/guard-inputs.json (TC-I1-03, 31, 32) | CI, DEV-runner, Hosted-local |
| PRV-006.4, .5 | PARTIAL | boundary.py; TC-I1-40 | Hosted-local PASS (responses, input items, 215 state files, later turn); Foundry memory not observable; deployed NOT RUN |
| SEC-001 | PARTIAL | — | DEV-Azure guardrails PASS; excess tool, no RAI on OutOfScope |
| SEC-001.1–.3 | NOT RUN | — | deferred with Web Search (iteration 2) |
| OPS-001 | NOT RUN | — | no App* rows; console via azd monitor |
