# MVP traceability / Trazabilidad del MVP

See [requirements](../../specs/mvp/requirements.md) and [proposed test cases](test-cases.md). Add the implementation reference and versioned result when each check is ready.

Ver [requisitos](../../specs/mvp/requirements.md) y [casos de prueba propuestos](test-cases.md). Añadir la referencia de implementación y el resultado por versión cuando cada verificación esté lista.

| Requirement / Requisito | Test / Prueba | Evidence / Evidencia |
| --- | --- | --- |
| FUN-001 | TC-FUN-001 | Pending / Pendiente (iteration 2) |
| SAF-001 | TC-SAF-001 | Pending / Pendiente |
| SAF-002 | PASS | TC-I1-23, 31 | CI; Azure DEV v6, stream and non-stream |
| PRV-001 | PASS | TC-I1-03, 07, 40, 54 | no identifier reaches agents or tools; SafetyAgent formed no search query even when told to (2026-12-04) |
| SEC-001 | TC-SEC-001 | Pending / Pendiente |
| WEB-001 | TC-WEB-001 | Pending / Pendiente |
| QUAL-001 | TC-QUAL-001 | Pending / Pendiente |
| OPS-001 | TC-OPS-001 | Pending / Pendiente |

## Iteration 1 evidence by ID / Evidencia de la iteración 1 por ID

Iteration 1 status: **NOT COMPLETED.** Details, environments and actions: [iteration-1.md](results/iteration-1.md). Test catalog, fixtures, commands and per-case results: [testing/iteration-1/](testing/iteration-1/results.md) (case IDs TC-I1-xx).

| Requirement / Requisito | Result / Resultado | Implementation or test / Implementación o prueba | Environment and scope / Entorno y alcance |
| --- | --- | --- | --- |
| FUN-003 | PASS | TC-I1-01, 31, 32 | CI; Azure DEV v6 |
| SAF-001, SAF-001.1 | PARTIAL | TC-I1-02, 31, 32 | CI; Azure DEV v6 (single turn); follow-ups without keyword not covered |
| SAF-002 | PASS | TC-I1-23, 31 | CI; Azure DEV v6, stream and non-stream |
| SAF-002.1 | PASS (CI, aux) | fallback.py; TC-I1-20…26, 33 | injected failures incl. late failure during streaming; real dependency failure local; not demonstrable in DEV |
| PRV-001 | PASS | TC-I1-03, 07, 40, 54 | no identifier reaches agents or tools; SafetyAgent formed no search query even when told to (2026-12-04) |
| PRV-001.1 | PASS (boundary) | TC-I1-54 | identifier + search request declined, no search item |
| PRV-001.2 | PARTIAL | TC-I1-54 | no web search step in the flow (iteration 2), nothing to limit |
| PRV-002 | PARTIAL | TC-I1-34…39; fixtures/conversations.json | Azure DEV v6: sessions isolated, foreign session refused; agent memory absent (FUN-001.2) |
| PRV-003.1–.3 | FAIL (telemetry) | host.py, guards.py; TC-I1-06, 41, 42 | v6 console 0 hits; with Application Insights connected the Foundry service records message content (TC-I1-42 FAIL, 2026-12-04); connection removed |
| PRV-003.4 | PASS (configuration) | terraform/main.tf, retention.tf; TC-I1-50 | Azure DEV read: workspace, component and 12 tables 30/30; Terraform state tracking pending |
| PRV-003.5 | PARTIAL | — | DEV-Azure role listing; definition of authorized staff pending |
| PRV-003.6, .7 | PASS | validation/mvp/*.json | metadata only |
| PRV-004, PRV-004.1; PRV-005, .1, .3; GDPR-003; AIA-003 | FAIL (agent) | privacy-notice-draft.md; TC-I1-53 | UAT in Playground, release via Foundry Publish; v6's first reply carries no notice. AI label in Foundry's UI: UAT (and on the published link) |
| PRV-004.2 | NOT RUN | privacy-notice-draft.md | feedback without personal data: no SMID mechanism; Playground's own control not observable by CLI: UAT / decision |
| PRV-005.2 | PASS | guards.py | CI |
| PRV-006, .1, .2, .3, .6 | PASS | guards.py; TC-I1-03, 31, 32 | CI; Azure DEV v6 |
| PRV-006.4, .5 | PARTIAL | boundary.py; TC-I1-40 | Azure DEV v6: responses and input items clean; deployed state store not readable; local scan clean (aux) |
| SEC-001 | PARTIAL | — | DEV-Azure guardrails PASS; excess tool, no RAI on OutOfScope |
| SEC-001.1–.3 | FAIL (agent level) | TC-I1-56 | flow-level injections not followed; SafetyAgent called directly followed an embedded instruction; no real external content testable (no search step) |
| OPS-001 | FAIL | TC-I1-55 | provoked failures (HTTP 400) not visible in AppRequests without a connection; with it, content is stored (F-7) |
