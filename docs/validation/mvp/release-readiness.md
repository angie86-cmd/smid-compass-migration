# MVP release readiness / Preparación del lanzamiento del MVP

**Current decision / Decisión actual — 2026-12-15:** GO for internal DEV pilot; public production release remains NO-GO pending formal acceptance. / GO para piloto interno en DEV; lanzamiento público pendiente de aceptación formal.

Hosted v42 (GPT-6.1-terra), web revision pilot-v3, rollout checks completed. Round 7 UAT: 14 PASS, 1 FAIL, 3 NOT RUN; D-47 remains open. December development closed; January 2027 review covers pilot feedback, latency, pending tests, permissions, retention and Terraform reconciliation.

Versión v42, revisión web pilot-v3; pruebas de rollout completadas. UAT ronda 7: 14 PASS, 1 FAIL, 3 NOT RUN; D-47 abierto. Revisión en enero de 2027.

[PO decision and rollout acceptance](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/uat/consolidated-iterations-1-2.md) · [Technical pilot evidence](https://github.com/angie86-cmd/smid-compass-migration/blob/4eb0c9bb3784d98bd98dad1c672f3b7948e5f887/modernization/internal-pilot-webchat/README.md)

The approved web pilot is a temporary DEV exception to the earlier Foundry Publish plan. The public release gate and historical checks below remain applicable to the future public-release decision, subject to architecture review. / El piloto web es una excepción temporal en DEV al plan anterior de Foundry Publish. Las condiciones de lanzamiento público siguen pendientes de revisión.

Test flow and gates / Flujo de pruebas: [testing-strategy.md](../testing-strategy.md).

| Español | English |
| --- | --- |
| Aprobar las pruebas críticas de la versión candidata y resolver los defectos críticos. | Pass critical tests for the release candidate and resolve critical defects. |
| Revisar permisos, tratamiento de datos, respuesta de contingencia y monitorización. | Review permissions, data handling, fallback behavior, and monitoring. |
| Registrar los riesgos residuales, sus responsables y la decisión explícita. | Record residual risks, their owners, and the explicit decision. |
| Validar en el enlace al chat publicado con Publish de Foundry, desde móvil, el aviso de privacidad, la etiqueta de IA y el canal de feedback antes de enlazar en Linktree. | Verify on the chat link published with Foundry Publish, from mobile, the privacy notice, the AI label and the feedback channel before linking from Linktree. |

## EU governance checks / Comprobaciones de gobernanza de la UE

Estas comprobaciones son responsabilidad del equipo humano de SMID. El equipo debe documentar qué obligaciones aplican al uso previsto del sistema.

- **RGPD.** Revisar los datos que el sistema realmente trata, incluidos los que elimina de la sesión. Verificar el contrato de encargado cuando un proveedor cumple ese rol. Determinar, según el tratamiento real, si hay transferencias internacionales y si se requiere una evaluación de impacto. El cifrado especificado en GDPR-008, GDPR-008.1 y GDPR-009 es un control técnico del sistema en el marco de las medidas de seguridad adecuadas al riesgo del artículo 32. [Texto oficial del RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj).
- **Reglamento de IA.** Verificar que el sistema se identifica claramente como IA desde la primera interacción (AIA-003). Revisar la clasificación y la aplicabilidad del marcado legible por máquina según el rol de SMID, la finalidad prevista y la arquitectura. Para la clasificación, distinguir la orientación informativa de funciones como evaluar solicitudes migratorias o tomar decisiones sobre ellas. [Texto oficial del Reglamento de IA](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).

SMID's human team is responsible for these checks. The team shall document which obligations apply to the system's intended use.

- **GDPR.** Review the data the system actually processes, including data it deletes from the session. Verify the processor agreement where a provider acts as a processor. Determine, based on the actual processing, whether international transfers take place and whether an impact assessment is required. The encryption specified in GDPR-008, GDPR-008.1, and GDPR-009 is a technical system control under Article 32's risk-appropriate security measures. [Official GDPR text](https://eur-lex.europa.eu/eli/reg/2016/679/oj).
- **AI Act.** Verify that the system clearly identifies itself as AI from the first interaction (AIA-003). Review classification and the applicability of machine-readable marking based on SMID's role, the intended purpose, and the architecture. For classification, distinguish informational guidance from functions such as evaluating or deciding migration applications. [Official AI Act text](https://eur-lex.europa.eu/eli/reg/2024/1689/oj).

| ID | Referencia / Reference | Español | English |
| --- | --- | --- | --- |
| GDPR-001 | Art. 5, 25 | SMID debe documentar los flujos de datos del sistema, incluidos chat, modelo, búsqueda, telemetría y feedback. | SMID shall document system data flows, including chat, model, search, telemetry, and feedback. |
| GDPR-002 | Art. 5, 6 | SMID debe documentar la base jurídica de cada finalidad para la que trata datos personales. | SMID shall document the lawful basis for each purpose for which it processes personal data. |
| GDPR-004 | Art. 13 | SMID debe incluir en el aviso la información exigible según los tratamientos identificados en GDPR-001. | SMID shall include in the notice the required information for the processing identified in GDPR-001. |
| GDPR-005 | Art. 12, 15–22 | SMID debe disponer de un procedimiento para atender solicitudes de ejercicio de derechos en los plazos aplicables. | SMID shall maintain a procedure to handle data subject rights requests within the applicable time limits. |
| GDPR-006 | Art. 28 | SMID debe verificar que existe un contrato conforme al artículo 28 con cada proveedor que actúa como encargado. | SMID shall verify that an Article 28-compliant contract is in place with each vendor acting as a processor. |
| GDPR-007 | Arts. 44–49 | SMID debe documentar el mecanismo aplicable antes de autorizar una transferencia internacional de datos personales. | SMID shall document the applicable mechanism before authorizing an international transfer of personal data. |
| GDPR-010 | Arts. 33–34 | SMID debe disponer de un procedimiento para evaluar y notificar brechas de datos personales según los criterios y plazos aplicables. | SMID shall maintain a procedure for assessing and notifying personal data breaches under the applicable criteria and deadlines. |
| GDPR-011 | Art. 35 | SMID debe documentar antes de la puesta en servicio si el tratamiento requiere una evaluación de impacto. | SMID shall document before the system enters service whether the processing requires a data protection impact assessment. |
| GDPR-012 | Art. 35 | Si la evaluación de impacto es obligatoria, SMID debe completarla antes de iniciar el tratamiento correspondiente. | If a data protection impact assessment is required, SMID shall complete it before starting the relevant processing. |
| AIA-001 | Arts. 3, 6; anexo / Annex III | SMID debe documentar antes de la puesta en servicio su rol, la finalidad prevista del sistema y la clasificación que corresponde a esa finalidad. | SMID shall document its role, the system's intended purpose, and the classification applicable to that purpose before the system enters service. |
| AIA-002 | Art. 5 | SMID debe verificar antes de la puesta en servicio que los usos previstos excluyen las prácticas prohibidas aplicables. | SMID shall verify before the system enters service that intended uses exclude applicable prohibited practices. |
| AIA-004 | Art. 4 | SMID debe aplicar medidas de alfabetización en IA adecuadas a las funciones de las personas que operan el sistema. | SMID shall implement AI literacy measures suited to the roles of the people operating the system. |
| AIA-005 | Art. 50.2 | SMID debe documentar si la obligación de marcado legible por máquina se aplica a las respuestas del sistema. | SMID shall document whether the machine-readable marking obligation applies to system responses. |
| AIA-007 | Arts. 3, 6, 50 | SMID debe volver a evaluar las obligaciones aplicables antes de ampliar la finalidad prevista del sistema. | SMID shall reassess applicable obligations before expanding the system's intended purpose. |

## Canary Releases and rollback / Lanzamientos canary y reversión

Investigated 2026-12-09 (Product Owner decision), native Microsoft Foundry capabilities only; no infrastructure added. / Investigado el 2026-12-09, solo capacidades nativas de Foundry; sin infraestructura adicional.

- **What Foundry offers / Qué ofrece Foundry.** The endpoint of a hosted agent selects versions through a version-selector policy: it can pin 100 % of the traffic to one version or split it by percentage between versions (for example 90/10), configured on the agent endpoint (REST PATCH). / El endpoint de un agente hospedado elige versión con una política de selectores: fija el 100 % a una versión o reparte por porcentaje.
- **Not verified / No verificado.** Whether the split applies to the chat link produced by **Foundry Publish** (our channel) is not verified and nothing was changed to find out: it needs a change on the agent endpoint in DEV, and an unverified traffic split must not touch PROD. Until the Product Owner authorizes that check, treat gradual distribution as **unavailable**. / No se verificó si el reparto aplica al enlace de Foundry Publish; hasta autorización se considera no disponible.
- **Native alternative, in use / Alternativa nativa vigente.** (1) **Versioning:** every deployment is an immutable agent version (image tag `azd-deploy-N`); [deployments.json](testing/deployments.json) maps version, commit and image; prompt-agent versions are pinned in code. (2) **Validation before exposure:** unit tests, automated DEV campaign, consolidated UAT, PO acceptance; only then publication. (3) **Rollback:** repin the previous version (`scripts/dev_version.py pin N`) and, for prompt agents, the previous pin in `config.py`; verified in earlier iterations (v12 to v13). The pilot starts with a small invited group as a manual canary, with the Linktree link as the only exposure and the ability to remove it at once. / Versionado inmutable, validación antes de exponer y reversión por re-pin de la versión anterior; el piloto con un grupo reducido actúa como canary manual.
