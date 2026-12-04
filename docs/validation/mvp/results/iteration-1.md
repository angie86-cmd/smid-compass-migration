# Iteration 1 results — privacy, safety, transparency / Resultados de la iteración 1

**Status / Estado: NOT COMPLETED.** Critical evidence is missing (see "Open items"). / Falta evidencia crítica (ver «Pendientes»).

Spec: `docs/specs/mvp/requirements.md` at `origin/main` `a1ddced`. Branch `iter1/privacy-safety-transparency`. Labels: PASS, FAIL, PARTIAL, NOT RUN, BLOCKED (concrete impediment only). Per-case results, evidence, findings and commands live in [testing/iteration-1/results.md](../testing/iteration-1/results.md) (one place, not repeated here); the generated per-case table is [results-auto.md](../testing/iteration-1/results-auto.md); flow: [testing-strategy.md](../../testing-strategy.md).

## Español
**Versión probada:** Hosted Agent DEV `smid-compass-agent-framework` **v6** (construida del commit `c7937bd`; ejecución del 2026-12-04 con el commit `48aae3c`); v5 queda como rollback verificado.

| Entorno | Resultado |
|---|---|
| CI (suite unitaria; no existe pipeline CI) | 18 casos, 28 tests: PASS |
| Azure DEV v6 | 25 PASS, 3 FAIL (TC-I1-36 ×2 informativos, memoria de agentes, iteración 2; **TC-I1-42 bloqueante**), 2 PARTIAL (TC-I1-40, 51) |
| Auxiliar: Hosted-local | escaneo de estado en disco y fallo real de dependencia |

Por requisito: **PASS** FUN-003, SAF-002, SAF-002.1 (CI/aux; no demostrable en DEV), PRV-003.4 (configuración: 12 tablas, componente y workspace a 30/30 días), PRV-003.6/.7, PRV-005.2, PRV-006/.1/.2/.3/.6. **FAIL** PRV-003.1–.3 en telemetría. **PARTIAL** SAF-001, PRV-001, PRV-002, PRV-003.5, PRV-006.4/.5, SEC-001. **BLOCKED** PRV-004/.5, GDPR-003, AIA-003 (sin cliente de chat). **NOT RUN** PRV-001.1/.2 y SEC-001.1–.3 (iteración 2), OPS-001.

**Pendientes:** (1) con Application Insights conectado, el servicio de Foundry guarda el contenido de los mensajes (PRV-003.1–.3 FAIL, hallazgo F-7); la conexión se probó el 2026-12-04 y se retiró; hace falta un control de contenido del servicio o una decisión de la Product Owner; (2) estado desplegado y memoria de agentes no observables (FUN-001.2, iteración 2); (3) aplicar `terraform/retention.tf` para registrar las tablas en el estado (plan: 12 por añadir; necesita autorización); (4) seguimientos de SAF-001 y revisión SMID del texto de crisis; (5) definir «personal técnico autorizado» (PRV-003.5); (6) cliente de chat; (7) UAT de la Product Owner ([guía](../uat/iteration-1.md)); (8) Web Search en la iteración 2.

## English
**Version tested:** DEV Hosted Agent `smid-compass-agent-framework` **v6** (built from commit `c7937bd`; run of 2026-12-04 at commit `48aae3c`); v5 is the verified rollback.

| Environment | Result |
|---|---|
| CI (unit suite; there is no CI pipeline) | 18 cases, 28 tests: PASS |
| Azure DEV v6 | 25 PASS, 3 FAIL (TC-I1-36 ×2 informational, agent memory, iteration 2; **TC-I1-42 gating**), 2 PARTIAL (TC-I1-40, 51) |
| Auxiliary: Hosted-local | state-file scans and a real dependency failure |

By requirement: **PASS** FUN-003, SAF-002, SAF-002.1 (CI/aux; not demonstrable in DEV), PRV-003.4 (configuration: 12 tables, component and workspace at 30/30 days), PRV-003.6/.7, PRV-005.2, PRV-006/.1/.2/.3/.6. **FAIL** PRV-003.1–.3 on telemetry. **PARTIAL** SAF-001, PRV-001, PRV-002, PRV-003.5, PRV-006.4/.5, SEC-001. **BLOCKED** PRV-004/.5, GDPR-003, AIA-003 (no chat client). **NOT RUN** PRV-001.1/.2 and SEC-001.1–.3 (iteration 2), OPS-001.

**Open items:** (1) with Application Insights connected the Foundry service stores message content (PRV-003.1–.3 FAIL, finding F-7); the connection was tried on 2026-12-04 and removed; a service-side content control or a Product Owner decision is needed; (2) deployed state and agent memory are not observable (FUN-001.2, iteration 2); (3) apply `terraform/retention.tf` so the tables are tracked in state (plan: 12 to add; needs authorization); (4) SAF-001 follow-ups and SMID review of the crisis wording; (5) define "authorized technical staff" (PRV-003.5); (6) chat client; (7) Product Owner UAT ([guide](../uat/iteration-1.md)); (8) Web Search in iteration 2.
