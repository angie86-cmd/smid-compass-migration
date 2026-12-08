# MVP traceability / Trazabilidad del MVP

See [requirements](../../specs/mvp/requirements.md) and [proposed test cases](test-cases.md). Add the implementation reference and versioned result when each check is ready.

Ver [requisitos](../../specs/mvp/requirements.md) y [casos de prueba propuestos](test-cases.md). Añadir la referencia de implementación y el resultado por versión cuando cada verificación esté lista.

| Requirement / Requisito | Test / Prueba | Evidence / Evidencia |
| --- | --- | --- |
| FUN-001 | TC-FUN-001 | Pending / Pendiente (iteration 2) |
| FUN-004 | TC-I1-61, 62; UAT-I1-12…15 | es/de: iteration 1 (v13), see below; fr/en: pending (iteration 2) |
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
| FUN-004 (es, de) | PASS (v13), UAT pending | guards.py (`workflow_text`), host.py, agents/*.md, config.py; TC-I1-61, 62 | moved from iteration 2 by Product Owner decision of 2026-12-08 (D-6); fr, en stay in iteration 2 |
| SAF-001, SAF-001.1 | PARTIAL | TC-I1-02, 31, 32 | CI; Azure DEV v6 (single turn); follow-ups without keyword not covered |
| SAF-002 | PASS | TC-I1-23, 31 | CI; Azure DEV v6, stream and non-stream |
| SAF-002.1 | PASS (CI, aux) | fallback.py; TC-I1-20…26, 33 | injected failures incl. late failure during streaming; real dependency failure local; not demonstrable in DEV |
| PRV-001 | PASS | TC-I1-03, 07, 40, 54 | no identifier reaches agents or tools; SafetyAgent formed no search query even when told to (2026-12-04) |
| PRV-001.1 | PASS (boundary) | TC-I1-54 | identifier + search request declined, no search item |
| PRV-001.2 | PARTIAL | TC-I1-54 | no web search step in the flow (iteration 2), nothing to limit |
| PRV-002 | PARTIAL | TC-I1-34…39; fixtures/conversations.json | Azure DEV v6: sessions isolated, foreign session refused; agent memory absent (FUN-001.2) |
| PRV-003.1–.3 | PASS (v13) | host.py, guards.py; TC-I1-06, 28, 29, 41, 42, 59 | D-2 and D-4: project disconnected, one exporter (own Application Insights); 0 content rows |
| PRV-003.4 | PASS (configuration) | terraform/main.tf, retention.tf; TC-I1-50 | Azure DEV read: workspace, component and 12 tables 30/30; applied by the Product Owner, plan No changes (2026-12-08) |
| PRV-003.5 | PASS (v15) | TC-I1-51; fixtures/authorized-staff.json | only authorized staff can query the telemetry |
| PRV-003.6, .7 | PASS | validation/mvp/*.json | metadata only |
| PRV-004, PRV-004.1; PRV-005, .1, .3; GDPR-003; AIA-003 | PASS (agent, v13) | notice.py, guards.py; TC-I1-27, 53 | D-3: notice in first reply es/de; Playground interface items remain UAT |
| PRV-004.2 | NOT RUN | privacy-notice-draft.md | feedback without personal data: no SMID mechanism; Playground's own control not observable by CLI: UAT / decision |
| PRV-005.2 | PASS | guards.py | CI |
| PRV-006, .1, .2, .3, .6 | PASS | guards.py; TC-I1-03, 31, 32 | CI; Azure DEV v6 |
| PRV-006.4, .5 | PARTIAL | boundary.py; TC-I1-40, 68 | Azure DEV v15: responses and input items clean; deployed state store not readable; every checkpoint of the same code clean (CI) |
| SEC-001 | PARTIAL | TC-I1-51 | roles and guardrail PASS; unused web_search tool on SafetyAgent, no RAI policy on OutOfScope: Product Owner decision |
| SEC-001.1–.3 | PASS (v15, iteration-1 channels) | agents/*.md, config.py; TC-I1-56, 60, 64 | D-1, D-9: message, agent input and retrieved documents; web content in iteration 2 |
| OPS-001 | PASS (v13) | host.py; TC-I1-29, 55, 59 | D-2, D-4: provoked failure visible in AppTraces, no content, no export errors |
| UAT defects D-4…D-7 (FUN-001, FUN-004, OPS-001) | D-4, D-5, D-7 resolved; D-6 open | workflow mvp.yaml, host.py, agents/*.md; TC-I1-29, 57…63, 67 | [register](testing/iteration-1/results.md) |
| Content preservation in the safety review (FUN-001, SAF-002) | PASS (v15), UAT pending | workflow mvp.yaml, agents/SMID-SafetyAgent, PassGuide; TC-I1-64, 65, 66 | D-8 resolved |
