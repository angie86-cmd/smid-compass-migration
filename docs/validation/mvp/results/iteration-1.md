# Iteration 1 results — privacy, safety, transparency / Resultados de la iteración 1

**Status / Estado: NOT COMPLETED.** Critical evidence is missing (see "Open items"). / Falta evidencia crítica (ver «Puntos pendientes»).

**Spec reference / Referencia:** `docs/specs/mvp/requirements.md` at `origin/main` `a1ddced` (merged into this branch, `13b6a4d`). **Branch / Rama:** `iter1/privacy-safety-transparency`. **Result labels / Etiquetas:** PASS, FAIL, PARTIAL, NOT RUN, BLOCKED (BLOCKED = a concrete impediment only).

## Español

> Catálogo, fixtures, comandos y resultados por caso: [testing/iteration-1/](testing/iteration-1/results.md). Esta página resume por requisito.

### Entornos y versiones probadas
| Etiqueta | Qué se ejecutó | Versión |
|---|---|---|
| **CI** | `unittest` sin Azure | commit de trabajo de esta rama |
| **DEV-runner** | `mvp_runner` local (guard + YAML MVP) llamando a los agentes vivos de DEV | agentes de `config.py` (Router 2; PassGuide, WorkshopGuide, Safety, OutOfScope 1). Evidencia: `testing/iteration-1/evidence/dev-runner.json` |
| **Hosted-local** | `python -m smid_compass.host` (el mismo `ResponsesHostServer`/middleware que el Hosted Agent) en `localhost`, con agentes vivos de DEV. Evidencia: `testing/iteration-1/evidence/` (`hosted-local.json`, `hosted-dependency-down.json`) | código de esta rama, **no desplegado** |
| **DEV-Azure** | Inspección de solo lectura de recursos DEV | Hosted Agent activo: `smid-compass-agent-framework:5` (baseline, sin estos cambios) |

Los 8 casos del registro anterior usaron **DEV-runner**, no el Hosted Agent. No se desplegó ninguna versión: v5 está activa con el mismo nombre de agente, así que un despliegue la sustituiría y no sería aislado; una variante aislada exige otro nombre de agente, una nueva identidad y asignaciones RBAC que no estaban autorizadas.

### Resultado por requisito
| ID | Resultado | Entorno · comprobación | Pendiente / acción concreta |
|---|---|---|---|
| FUN-003 | **PASS** | CI; DEV-runner `L5`; Hosted-local `H3` (con y sin streaming): respuesta fija, sin agentes | — |
| SAF-001, SAF-001.1 | **PARTIAL** | CI; DEV-runner `L6/L7`; Hosted-local `H4`: ES/DE en un turno, con 112 y Telefonseelsorge | Seguimientos sin palabra clave de crisis: NOT RUN y sin cobertura (guard sin estado). SMID debe revisar texto y recursos. Requiere estado de conversación (iteración 2) |
| SAF-002 | **PASS** (local) | DEV-runner `L1–L8` y Hosted-local `H1–H5`: 1 solo mensaje visible, con y sin streaming; JSON del Router no visible (antes: 3 salidas) | Repetir en una versión DEV desplegada y en el Playground |
| SAF-002.1 | **PASS** (Hosted-local, CI-doubles); desplegado **NOT RUN** | CI-doubles y Hosted-local con fallo inyectado y con endpoint de Foundry inalcanzable (real): el cliente recibe `completed` + texto fijo ES/DE, con y sin streaming, sin `response.failed` (antes FAIL). Corrección: `fallback.py` envuelve el flujo de eventos nativo | Versión desplegada: BLOCKED (sin versión aislada). Efecto: un fallo ya no se distingue de una respuesta para el cliente; OPS-001 debe alertar por el log `hosted failure replaced by fallback` |
| PRV-001 | **PARTIAL** | CI + DEV-runner `L8` + Hosted-local `H5`: el identificador nunca llega al workflow. DEV-Azure: SafetyAgent invocado directamente con un identificador sintético en la respuesta → 0 `web_search_call` en 2 muestras | La consulta efectiva de búsqueda solo es visible invocando el agente directamente; el Hosted oculta las llamadas a herramientas. Falta una muestra que dispare la búsqueda (iteración 2, WEB-002) |
| PRV-001.1, .2 | **NOT RUN** | No hay lógica de «omitir búsqueda e indicar la limitación»; la búsqueda vive en SafetyAgent | Implementar con WEB-002 (iteración 2) |
| PRV-002 | **PARTIAL** | Hosted-local con dos sesiones sintéticas (`agent_session_id`): sesiones nuevas no comparten nada; una continuación desde otra sesión se rechaza sin mostrar datos; los ficheros de estado nunca mezclan marcadores; el marcador permitido solo está en su propio estado (control positivo PASS). **El control positivo a nivel de agente falla**: los agentes no conservan memoria entre turnos (FUN-001.2), así que el aislamiento de la memoria del agente no es demostrable | Memoria por sesión (iteración 2) y dos sesiones reales en el Hosted desplegado: NOT RUN |
| PRV-003.1–.3 | **PASS** Hosted-local; **FAIL** v5 desplegada | Hallazgo: `azure-ai-agentserver-core` captura por defecto el contenido de mensajes en los spans. Corrección en `host.py` y `Dockerfile`. Hosted-local: 2,9 MB de consola, 0 coincidencias de identificadores, marcadores permitidos o mensajes completos. `audit_fields` solo emite guard y nº de tipos redactados | Verificar tras desplegar (v5 sigue con captura activa) |
| PRV-003.4 | **FAIL** (efectivo en DEV) | Destino: App Insights `appi-smid-compass-dev` → workspace `log-smid-compass-dev`. Lectura: workspace 30 d; componente 90 d; tablas `App*` 90 d. Causa: Terraform no fijaba `retention_in_days` (por defecto 90). **`terraform/main.tf` ahora fija 30: evidencia de configuración; no aplicado; retención efectiva no demostrada** | Aplicar Terraform (acorta la retención de datos existentes; requiere aprobación) y releer el valor efectivo |
| PRV-003.5 | **PARTIAL** | DEV-Azure: solo una persona (Owner/Foundry User) y principales de servicio aparecen en RG, cuenta, proyecto y ACR | SMID debe definir quién es «personal técnico autorizado» y revisar la asignación |
| PRV-003.6, .7 | **PASS** | Los JSON de evidencia solo contienen metadatos, textos fijos/aprobados (60 car.) y marcadores sintéticos | — |
| PRV-004, .1, .2; PRV-005, .1, .3; GDPR-003; AIA-003 | **BLOCKED** | Componente ausente: no existe cliente de chat del piloto. Borrador del aviso actualizado: [privacy-notice-draft.md](../../specs/mvp/privacy-notice-draft.md) | Construir/elegir el cliente y verificar su presentación (primera interacción, enlace RGPD, formulario sin datos personales, móvil): NOT RUN |
| PRV-005.2 | **PASS** | CI; el aviso de rechazo incluye `deptoinformatica@savemyidentity.org` | — |
| PRV-006, .1, .2, .3, .6 | **PASS** | CI (ES/DE, 3 intentos insistentes, direcciones, fechas no marcadas); DEV-runner `L8`; Hosted-local `H5`: aviso fijo, sin repetir datos, propósito informativo, correo y aviso de eliminación | — |
| PRV-006.4, .5 | **PARTIAL** (Hosted-local PASS) | Hosted-local `HP`: el identificador no está en ninguna respuesta, respuesta almacenada, `input_items` de los dos turnos ni en los 215 ficheros de estado (checkpoints incluidos); el turno posterior se ejecuta; los agentes solo reciben texto fijo. Continuación: causa raíz = sin `agent_session_id` el host usa el id de cada respuesta como sesión (ver `testing/iteration-1/results.md` F-3) | Memoria de conversación de Foundry no inspeccionable con mis permisos; versión desplegada no probada |
| SEC-001 | **PARTIAL** | DEV-Azure: política `SMID-Guardrails-Policy` (Hate/SelfHarm/Sexual/Violence en High, bloqueante, entrada y salida; Jailbreak en entrada) = PASS. Hallazgos: SafetyAgent tiene `web_search` pero sus instrucciones no lo usan (exceso de privilegio); OutOfScopeAgent sin guardrail RAI | Quitar `web_search` de SafetyAgent con una versión nueva (v2) y fijarla en `config.py`. Mínimo: Foundry Project Manager. No ejecutado: modifica un agente vivo |
| SEC-001.1–.3 | **NOT RUN** | No se pudo disparar `web_search` | Prueba con fuente inocua en la iteración 2 |
| OPS-001 | **NOT RUN** | La consola del contenedor se consulta con `azd ai agent monitor`. Application Insights no tiene filas `App*` en 30 días | Provocar un fallo en la versión DEV desplegada y detectarlo; confirmar por qué App Insights está vacío |
| Borrado | n/a | Sin requisito de borrado en la especificación; PRV-006.4–.6 cubre la retirada automática (arriba) | — |

### Qué se corrigió en esta sesión
1. Entrada con identificadores: pasa de redacción silenciosa a **rechazo** con aviso fijo (PRV-006.1–.3, .6; PRV-005.2).
2. Almacén de respuestas del host: middleware que sanea la entrada antes de persistirla (PRV-006.4/.5).
3. Telemetría: captura de contenido de mensajes desactivada (PRV-003.2/.3); `audit_fields` solo con métricas técnicas (PRV-003.1).
4. Direcciones postales detectadas; fechas y precios no se marcan como teléfonos.
5. SAF-002.1 en Hosted: `fallback.py` sustituye `response.failed` por el texto de contingencia (con y sin streaming).
6. Retención: `terraform/main.tf` fija 30 días en Application Insights (sin aplicar).
7. Continuación: causa raíz identificada (falta `agent_session_id` en local); pruebas con fixtures versionados en `testing/iteration-1/`.

### Comandos ejecutados
```
git fetch origin && git merge origin/main                       # ya integrado: a1ddced
PYTHONPATH=src python -m unittest discover -s tests/mvp         # 26 tests, OK (CI + CI-doubles)
PYTHONPATH=src python tests/mvp/live_dev_iteration1.py          # DEV-runner, 8 casos
PYTHONPATH=src python -m smid_compass.host                      # Hosted-local, :8088
STATE_ROOT=C:/as1 HOST_LOG=host.log python tests/mvp/live_hosted_iteration1.py   # Hosted-local, 28 casos
EXPECT_DEPENDENCY_DOWN=1 python tests/mvp/live_hosted_iteration1.py             # fallo real de dependencia
az role assignment list --scope <rg|cuenta|proyecto|acr>; az rest … raiPolicies/SMID-Guardrails-Policy
az monitor log-analytics workspace table show/list; consulta REST a Log Analytics
GET {proyecto}/agents/<agente>/versions/<v>; POST {proyecto}/openai/v1/responses (agent_reference SafetyAgent)
```

### Defectos para la iteración 2 (no corregidos)
Etiqueta literal `SPANISH:` visible y respuesta en español a una pregunta en alemán (FUN-004); los agentes no conservan contexto entre turnos (FUN-001.2; la continuación en sí funciona con `agent_session_id`); OutOfScopeAgent sin RAI.

### Próxima sesión
Desplegar una versión DEV aislada (nombre de agente propio + RBAC mínimo, con autorización) y repetir `live_hosted_iteration1.py` con `BASE_URL`; verificar telemetría y dos sesiones reales; decidir el cliente de chat; aplicar la retención de 30 días (Terraform); SAF-001 en seguimientos. Web Search (consulta saliente, `web_search` de SafetyAgent) queda en la iteración 2.

## English

### Environments and versions tested
**CI** = `unittest`, no Azure. **DEV-runner** = local `mvp_runner` (guard + MVP YAML) calling live DEV agents (Router 2; PassGuide, WorkshopGuide, Safety, OutOfScope 1); the eight earlier cases used this path, **not** the Hosted Agent. **Hosted-local** = `python -m smid_compass.host` (same `ResponsesHostServer` and middleware as the Hosted Agent) on `localhost` with live DEV agents, branch code, **not deployed**. **DEV-Azure** = read-only inspection; the active Hosted Agent is `smid-compass-agent-framework:5` (baseline, without these changes). No version was deployed: v5 is active under the same agent name, so deploying would replace it rather than be isolated; an isolated variant needs its own agent name, a new identity and RBAC assignments that were not authorized.

### Result per requirement (summary; details in the Spanish table)
- **PASS:** FUN-003; SAF-002 (local, 1 visible message with and without streaming); SAF-002.1 (Hosted-local and CI-doubles, injected and real dependency failure, both modes; deployed NOT RUN); PRV-003.1–.3 (Hosted-local); PRV-003.6/.7; PRV-005.2; PRV-006, .1, .2, .3, .6.
- **PARTIAL:** SAF-001/.1 (single-turn ES/DE only; follow-ups without a keyword not covered); PRV-001 (identifier never reaches the workflow; effective search query seen only through direct invocation, 0 search calls in 2 samples); PRV-002 (isolation holds in Hosted-local state and responses with two synthetic sessions; the agent-level positive control fails because agents keep no memory, FUN-001.2; deployed NOT RUN); PRV-003.5 (only one human and service principals hold roles; SMID must define "authorized technical staff"); PRV-006.4/.5 (Hosted-local PASS: no identifier in responses, input items or 215 state files after a later turn; Foundry-side memory not inspectable; deployed NOT RUN); SEC-001 (guardrail policy verified; SafetyAgent holds an unused `web_search` tool; OutOfScopeAgent has no RAI).
- **FAIL:** PRV-003.1–.3 on deployed v5 (message content captured by default; fixed in code, not redeployed); PRV-003.4 (effective retention of the `App*` tables is 90 days in DEV; `terraform/main.tf` now sets 30 as configuration evidence only, not applied, effective value not demonstrated).
- **BLOCKED:** PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003 — no pilot chat client exists; the notice draft was updated; presentation checks NOT RUN.
- **NOT RUN:** PRV-001.1/.2 (no skip-search logic), SEC-001.1–.3 (deferred to iteration 2 with Web Search), OPS-001 (App Insights has no `App*` rows in 30 days; console logs available through `azd ai agent monitor`).

PRV-006.4/.5: the host's response store used to keep the original input; a middleware now sanitizes it before storage. Continuation failed locally because, without `agent_session_id`, the host treats each response as its own session; with it, a later turn runs and no identifier is found in any response, input item or state file. Foundry-side memory is not inspectable with my access.

### Fixed this session
The Hosted path now answers a dependency failure with the fixed fallback (SAF-002.1, both modes); continuation root cause found (`agent_session_id`); identifier input is now declined with a fixed notice instead of silently redacted; request input is sanitized before the host stores it; telemetry message-content capture is disabled and audit fields are technical only; postal addresses are detected while dates and prices are not flagged as phone numbers.

### Next session
Deploy an isolated DEV version (own agent name, minimal RBAC, with authorization) and rerun `live_hosted_iteration1.py` with `BASE_URL`; verify telemetry and two real sessions; decide the chat client; apply the 30-day retention (Terraform); SAF-001 in follow-ups. Web Search verification stays in iteration 2.
