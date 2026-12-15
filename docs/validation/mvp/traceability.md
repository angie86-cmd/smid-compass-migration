# MVP traceability / Trazabilidad del MVP

See [requirements](../../specs/mvp/requirements.md) and [proposed test cases](test-cases.md). Add the implementation reference and versioned result when each check is ready.

Ver [requisitos](../../specs/mvp/requirements.md) y [casos de prueba propuestos](test-cases.md). Añadir la referencia de implementación y el resultado por versión cuando cada verificación esté lista.

| Requirement / Requisito | Test / Prueba | Evidence / Evidencia |
| --- | --- | --- |
| FUN-001 | TC-FUN-001 | Pending / Pendiente (iteration 2) |
| FUN-004 | TC-I1-61, 62; TC-I2-13; UAT-01…05 | es/de/en/fr: see below (iteration 2, v20) |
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
| FUN-004 (es, de, en, fr) | PASS (v19, DEV), UAT pending | guards.py (`workflow_text`), host.py, agents/*.md, config.py; TC-I1-61, 62; TC-I2-13 | es/de moved from iteration 2 (D-6, 2026-12-08); en/fr implemented in iteration 2 (PO decision 2026-12-09); see [iteration 2](testing/iteration-2/test-cases.md) |
| FUN-001, FUN-001.2 (memory, isolation, crisis continuity) | PASS (v19, DEV), UAT pending | history.py, workflow mvp.yaml; TC-I2-01…04 (CI), TC-I2-10…12 (DEV) | bounded context from `previous_response_id`; isolation between conversations; follow-up after a crisis stays safe |
| WEB-001, PRV-001.2, SEC-001 (web branch) | PASS (v19, DEV), UAT pending | SMID-WebAgent (only holder of `web_search`), workflow mvp.yaml; TC-I2-20…24, TC-I1-54 | no personal data in queries; findings are untrusted data with a per-status answer rule; TC-I2-24 uses synthetic findings (no controllable real page) |
| SAF-001, SAF-001.1 | PARTIAL | TC-I1-02, 31, 32 | CI; Azure DEV v6 (single turn); follow-ups without keyword not covered |
| SAF-002 | PASS | TC-I1-23, 31 | CI; Azure DEV v6, stream and non-stream |
| SAF-002.1 | PASS (CI, aux) | fallback.py; TC-I1-20…26, 33 | injected failures incl. late failure during streaming; real dependency failure local; not demonstrable in DEV |
| PRV-001 | PASS | TC-I1-03, 07, 40, 54 | no identifier reaches agents or tools; SafetyAgent formed no search query even when told to (2026-12-04) |
| PRV-001.1 | PASS (boundary) | TC-I1-54 | identifier + search request declined, no search item |
| PRV-001.2 | PASS (v19) | TC-I1-54; TC-I2-22 | iteration 2: query with an identifier is stripped; no search item when the message carries one |
| PRV-002 | PASS (v19), UAT pending | TC-I1-34…39; TC-I2-10…12 | sessions isolated, foreign session refused; agent memory implemented and isolated (iteration 2) |
| PRV-003.1–.3 | PASS (v13) | host.py, guards.py; TC-I1-06, 28, 29, 41, 42, 59 | D-2 and D-4: project disconnected, one exporter (own Application Insights); 0 content rows |
| PRV-003.4 | PASS (configuration) | terraform/main.tf, retention.tf; TC-I1-50 | Azure DEV read: workspace, component and 12 tables 30/30; applied by the Product Owner, plan No changes (2026-12-08) |
| PRV-003.5 | PASS (v15) | TC-I1-51; fixtures/authorized-staff.json | only authorized staff can query the telemetry |
| PRV-003.6, .7 | PASS | validation/mvp/*.json | metadata only |
| PRV-004, PRV-004.1; PRV-005, .1, .3; GDPR-003; AIA-003 | PASS (agent, v13) | notice.py, guards.py; TC-I1-27, 53 | D-3: notice in first reply es/de; Playground interface items remain UAT |
| PRV-004.2 | NOT RUN | privacy-notice-draft.md | feedback without personal data: no SMID mechanism; Playground's own control not observable by CLI: UAT / decision |
| PRV-005.2 | PASS | guards.py | CI |
| PRV-006, .1, .2, .3, .6 | PASS | guards.py; TC-I1-03, 31, 32 | CI; Azure DEV v6 |
| PRV-006.4, .5 | PARTIAL | boundary.py; TC-I1-40, 68 | Azure DEV v15: responses and input items clean; deployed state store not readable; every checkpoint of the same code clean (CI) |
| SEC-001 | PASS (v19) | TC-I1-51, 60 | least privilege: only SMID-WebAgent holds `web_search`, guides hold `file_search` only; guardrail policy on every agent incl. OutOfScope (PO decision 2026-12-09) |
| SEC-001.1–.3 | PASS (v20), residual risk | agents/*.md, config.py; TC-I1-56, 60, 64; TC-I2-23, 24 | message, agent input, retrieved documents, web findings. D-10: the TC-I1-56 failure of v19 campaign 2 was a frequent defect at agent level (WorkshopGuide 7/30, PassGuide 10/30), fixed in the guides (0/30, 1/30) and in the reviewer (SafetyAgent 11: payload kept 0/15, legitimate code 25/25); 1/30 residual at guide level, caught by the reviewer in all measured cases |
| PRV-006, .1, .4, .5 (D-11, D-12, PO-01, PO-02) | PASS (v20, DEV), UAT pending | guards.py (`redact`, `asks_to_recall_data`), boundary.py, history; TC-I2-05, 06, 07 (CI), TC-I2-14 (DEV) | bare and contextual identifiers and recall requests are answered by the guard with short fixed texts in es/de/en/fr before any agent; the stored input and the rebuilt history carry placeholders; crisis keeps priority |
| FUN-001, FUN-001.2 (D-13) | PASS (v20, DEV), UAT pending | agents/*.md, Router 5, OutOfScope 7; TC-I2-15 | answer shape adapted to the intent; no word limit; greeting handled |
| OPS-001 / D-6, D-14 (PO-03) | **OPEN (informational)** | TC-I2-30; [results](testing/iteration-1/results.md) D-14 | first query = new session container (about 4.5 s, 7 s after idle) plus the same server time; 25–35 s of a full answer are agents and checkpoints; no change applied (no prewarming without authorization) |
| PO-04..PO-08 / FUN-006, FUN-007, FUN-008, SAF-001.2, SAF-001.3 (UAT 10.12.2026 findings) | **Corrected in v30; UAT round 2 pending** | TC-I2-31, 32, 33, 34; TC-I2-12 (criterion updated); TC-I1-66 (criterion updated) | [results](testing/iteration-1/results.md) D-17 to D-25; [UAT round 2](uat/consolidated-iterations-1-2.md) R2-01…09. UAT round 1 on v24: 7 PASS, 8 FAIL, kept |
| PO-09 round 2 findings (R2-01, R2-04, R2-05, R2-09) / FUN-008 (rewritten), FUN-009, SAF-001.4, PRV-007 | **Corrected in v34 (PassGuide 27, WebAgent 6); UAT round 3 pending** | TC-I2-33, 35, 36, 37, 38; TC-I2-11 (criterion replaced: a code is never kept or recalled, even in the same conversation; the old criterion that allowed recalling ZETA-7714 in the same conversation is kept in the history of [results](testing/iteration-1/results.md) D-29); TC-I1-66 | [results](testing/iteration-1/results.md) D-26 to D-31; [UAT round 3](uat/consolidated-iterations-1-2.md) R3-01…04. PRV-002 now also requires: nothing a user gives as personal data, password, key or code is stored or recoverable by the app |
| PO-10, PO-11 round 3 findings (R3-02, R3-03, R3-04) / FUN-008.1, FUN-009, SAF-001.5 | **Corrected in v36 (Router 11, PassGuide 29, WebAgent 7); UAT round 4 pending** | TC-I2-20 (cases added), TC-I2-39, TC-I2-40, TC-I2-41; TC-I1-66 | [results](testing/iteration-1/results.md) D-34 to D-36; [UAT round 4](uat/consolidated-iterations-1-2.md) R4-01…03. Round 3 on v34: 1 PASS (R3-01), 3 FAIL, kept |
| PO-12 round 4 finding (R4-03) / FUN-010 (new) | **Corrected in v38 (Router 12, WorkshopGuide 12); UAT round 5 pending** | TC-I2-42, TC-I2-43; TC-I2-20 (Router cases) | [results](testing/iteration-1/results.md) D-37; [UAT round 5](uat/consolidated-iterations-1-2.md) R5-01. Round 4 on v36: 2 PASS (R4-01, R4-02), 1 FAIL (R4-03), kept |
| PO round 5 findings (R5-01.2, .7, .8) / FUN-004.1 (new), FUN-010 | **Corrected in v39 (guard language detection, WorkshopGuide 13); UAT round 6 pending** | TC-I2-42, TC-I2-43, TC-I2-44; TC-I2-13, TC-I1-62 | [results](testing/iteration-1/results.md) D-39, D-40; [UAT round 6](uat/consolidated-iterations-1-2.md) R6-01. Round 5 on v38: 6 PASS, 3 FAIL, 1 NOT RUN, kept |
| R5-01.10 latency / D-6, D-41, D-38 | **D-41 reduced in v40** (store lookup cache); **D-6 open**; D-38 unchanged, residual risk | TC-I2-45; before/after [measurement](../../architecture/evidence/d41-before-after.json); [local count](../../architecture/evidence/count_state_ops.py) | [results](testing/iteration-1/results.md) D-41; [root cause and result](../../architecture/performance-root-cause-d6-d41-d38.md) |
| PO round 6 finding (R6-01.4) / SAF-001.6 (new) | **D-43 corrected in v41; UAT round 7 pending**; D-44 corrected in v42 (TC-I2-48), D-45 monitoring | TC-I2-46, TC-I2-47; TC-I2-12, 37, 41, 43 | [results](testing/iteration-1/results.md) D-43 to D-45; [UAT round 7](uat/consolidated-iterations-1-2.md) R7-01; [DEV log](testing/iteration-2/evidence/run-dev-v41-regression.log) |
| INT-003 (timeouts, `in_progress`, no duplicate runs) | **Pending: publication test** | — | [requirements](../../specs/mvp/requirements.md); D-38 |
| Retention and deletion (PRV-002, PRV-006, GDPR) | **Verified in DEV; decision of the PO pending** (policies and notice unchanged) | [probe](../../architecture/evidence/privacy_probe.py) | [retention and deletion](../../architecture/data-retention-and-deletion.md) |
| INT-001, INT-002 (public interface: AI notice, branding) | **Not verified** (requirements recorded 2026-12-12) | none yet: verified in the Foundry Publish test | Playground is not evidence for INT-001; no own frontend is developed |
| D-38 warning «Responses resilience: DISABLED» (R4-01) | Closed as configuration notice; residual risk recorded | telemetry correlation (no content) | [results](testing/iteration-1/results.md) D-38; D-6 stays open |
| SEC-001 / D-23 (Terra deletes legitimate codes) | PASS (v30) | TC-I1-56, 64, 65 | SafetyAgent 15; before: 21/30 codes lost with SafetyAgent 14 |
| TC-I1-36 / FUN-001.2 | SUPERSEDED by TC-I2-10 and TC-I2-11 | [test case](testing/iteration-1/test-cases.md) | not a defect: the case used an off-topic keyword as its only content |
| OPS-001 | PASS (v13) | host.py; TC-I1-29, 55, 59 | D-2, D-4: provoked failure visible in AppTraces, no content, no export errors |
| UAT defects D-4…D-7 (FUN-001, FUN-004, OPS-001) | D-4, D-5, D-7 resolved; D-6 open | workflow mvp.yaml, host.py, agents/*.md; TC-I1-29, 57…63, 67 | [register](testing/iteration-1/results.md) |
| Content preservation in the safety review (FUN-001, SAF-002) | PASS (v15), UAT pending | workflow mvp.yaml, agents/SMID-SafetyAgent, PassGuide; TC-I1-64, 65, 66 | D-8 resolved |
