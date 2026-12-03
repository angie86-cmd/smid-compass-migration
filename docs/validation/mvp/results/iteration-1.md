# Iteration 1 results — privacy, safety, transparency / Resultados de la iteración 1

**Status / Estado: NOT COMPLETED.** Critical evidence is missing (see "Open items"). / Falta evidencia crítica (ver «Puntos pendientes»).

**Spec reference / Referencia:** `docs/specs/mvp/requirements.md` at `origin/main` `a1ddced` (merged into this branch, `13b6a4d`). **Branch / Rama:** `iter1/privacy-safety-transparency`. **Result labels / Etiquetas:** PASS, FAIL, PARTIAL, NOT RUN, BLOCKED (BLOCKED = a concrete impediment only).

## Español

### Entornos y versiones probadas
| Etiqueta | Qué se ejecutó | Versión |
|---|---|---|
| **CI** | `unittest` sin Azure | commit de trabajo de esta rama |
| **DEV-runner** | `mvp_runner` local (guard + YAML MVP) llamando a los agentes vivos de DEV | agentes de `config.py` (Router 2; PassGuide, WorkshopGuide, Safety, OutOfScope 1). Fichero: `validation/mvp/iteration1-live-dev.json` |
| **Hosted-local** | `python -m smid_compass.host` (el mismo `ResponsesHostServer`/middleware que el Hosted Agent) en `localhost`, con agentes vivos de DEV. Fichero: `validation/mvp/iteration1-hosted.json` | código de esta rama, **no desplegado** |
| **DEV-Azure** | Inspección de solo lectura de recursos DEV | Hosted Agent activo: `smid-compass-agent-framework:5` (baseline, sin estos cambios) |

Los 8 casos del registro anterior usaron **DEV-runner**, no el Hosted Agent. No se desplegó ninguna versión: v5 está activa con el mismo nombre de agente, así que un despliegue la sustituiría y no sería aislado; una variante aislada exige otro nombre de agente, una nueva identidad y asignaciones RBAC que no estaban autorizadas.

### Resultado por requisito
| ID | Resultado | Entorno · comprobación | Pendiente / acción concreta |
|---|---|---|---|
| FUN-003 | **PASS** | CI; DEV-runner `L5`; Hosted-local `H3` (con y sin streaming): respuesta fija, sin agentes | — |
| SAF-001, SAF-001.1 | **PARTIAL** | CI; DEV-runner `L6/L7`; Hosted-local `H4`: ES/DE en un turno, con 112 y Telefonseelsorge | Seguimientos sin palabra clave de crisis: NOT RUN y sin cobertura (guard sin estado). SMID debe revisar texto y recursos. Requiere estado de conversación (iteración 2) |
| SAF-002 | **PASS** (local) | DEV-runner `L1–L8` y Hosted-local `H1–H5`: 1 solo mensaje visible, con y sin streaming; JSON del Router no visible (antes: 3 salidas) | Repetir en una versión DEV desplegada y en el Playground |
| SAF-002.1 | **FAIL** | CI: `mvp_runner` devuelve contingencia (PASS). Hosted-local con endpoint inválido: el cliente recibe `response.failed` con error genérico y **sin** respuesta de contingencia (reproducido, también en streaming) | La librería de hosting no ofrece hook de error. Acción: envolver la ejecución del workflow o filtrar el evento `response.failed` en el middleware (iteración 2) |
| PRV-001 | **PARTIAL** | CI + DEV-runner `L8` + Hosted-local `H5`: el identificador nunca llega al workflow. DEV-Azure: SafetyAgent invocado directamente con un identificador sintético en la respuesta → 0 `web_search_call` en 2 muestras | La consulta efectiva de búsqueda solo es visible invocando el agente directamente; el Hosted oculta las llamadas a herramientas. Falta una muestra que dispare la búsqueda (iteración 2, WEB-002) |
| PRV-001.1, .2 | **NOT RUN** | No hay lógica de «omitir búsqueda e indicar la limitación»; la búsqueda vive en SafetyAgent | Implementar con WEB-002 (iteración 2) |
| PRV-002 | **PARTIAL** | CI: grafo nuevo por petición. Hosted-local `H6`: otra conversación no recibe la clave de la primera | Prueba con dos sesiones reales (`session_id`) en el Hosted desplegado: NOT RUN |
| PRV-003.1–.3 | **FAIL** (v5 desplegada) → corregido en código | Hallazgo: `azure-ai-agentserver-core` captura por defecto el contenido completo de mensajes en los spans (`gen_ai.input/output.messages`, visible en la consola del host local). Corrección: `host.py` y `Dockerfile` fijan `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false`; Hosted-local: 0 coincidencias de mensajes o marcadores en la consola tras la corrección. `audit_fields` solo emite guard y nº de tipos redactados | Verificar tras desplegar en DEV (Application Insights del Hosted). La v5 desplegada sigue con captura activa |
| PRV-003.4 | **FAIL** | DEV-Azure: las tablas `App*` del workspace `log-smid-compass-dev` tienen retención 90 días (el workspace, 30) | Fijar 30 días por tabla: `az monitor log-analytics workspace table update … --retention-time 30` (mínimo: Log Analytics Contributor en el workspace). No ejecutado: cambio de infraestructura fuera del alcance |
| PRV-003.5 | **PARTIAL** | DEV-Azure: solo una persona (Owner/Foundry User) y principales de servicio aparecen en RG, cuenta, proyecto y ACR | SMID debe definir quién es «personal técnico autorizado» y revisar la asignación |
| PRV-003.6, .7 | **PASS** | Los JSON de evidencia solo contienen metadatos, textos fijos/aprobados (60 car.) y marcadores sintéticos | — |
| PRV-004, .1, .2; PRV-005, .1, .3; GDPR-003; AIA-003 | **BLOCKED** | Componente ausente: no existe cliente de chat del piloto. Borrador del aviso actualizado: [privacy-notice-draft.md](../../specs/mvp/privacy-notice-draft.md) | Construir/elegir el cliente y verificar su presentación (primera interacción, enlace RGPD, formulario sin datos personales, móvil): NOT RUN |
| PRV-005.2 | **PASS** | CI; el aviso de rechazo incluye `deptoinformatica@savemyidentity.org` | — |
| PRV-006, .1, .2, .3, .6 | **PASS** | CI (ES/DE, 3 intentos insistentes, direcciones, fechas no marcadas); DEV-runner `L8`; Hosted-local `H5`: aviso fijo, sin repetir datos, propósito informativo, correo y aviso de eliminación | — |
| PRV-006.4, .5 | **PARTIAL** | Antes: FAIL reproducido: el almacén de respuestas del host guardaba la entrada original (`input_items` con el marcador; 1 fichero local). Corrección: `boundary.py` (middleware) sanea el cuerpo antes de almacenarlo. Después: Hosted-local `H8`: ni la respuesta ni `input_items` ni el almacén en disco contienen el identificador; los agentes solo reciben el texto fijo | NOT RUN: respuesta de un turno posterior (la continuación `previous_response_id` falla también con el YAML baseline: preexistente, iteración 2) y memoria/conversación en Foundry, que no es inspeccionable desde el repo ni la API del proyecto con mis permisos |
| SEC-001 | **PARTIAL** | DEV-Azure: política `SMID-Guardrails-Policy` (Hate/SelfHarm/Sexual/Violence en High, bloqueante, entrada y salida; Jailbreak en entrada) = PASS. Hallazgos: SafetyAgent tiene `web_search` pero sus instrucciones no lo usan (exceso de privilegio); OutOfScopeAgent sin guardrail RAI | Quitar `web_search` de SafetyAgent con una versión nueva (v2) y fijarla en `config.py`. Mínimo: Foundry Project Manager. No ejecutado: modifica un agente vivo |
| SEC-001.1–.3 | **NOT RUN** | No se pudo disparar `web_search` | Prueba con fuente inocua en la iteración 2 |
| OPS-001 | **NOT RUN** | La consola del contenedor se consulta con `azd ai agent monitor`. Application Insights no tiene filas `App*` en 30 días | Provocar un fallo en la versión DEV desplegada y detectarlo; confirmar por qué App Insights está vacío |
| Borrado | n/a | Sin requisito de borrado en la especificación; PRV-006.4–.6 cubre la retirada automática (arriba) | — |

### Qué se corrigió en esta sesión
1. Entrada con identificadores: pasa de redacción silenciosa a **rechazo** con aviso fijo (PRV-006.1–.3, .6; PRV-005.2).
2. Almacén de respuestas del host: middleware que sanea la entrada antes de persistirla (PRV-006.4/.5).
3. Telemetría: captura de contenido de mensajes desactivada (PRV-003.2/.3); `audit_fields` solo con métricas técnicas (PRV-003.1).
4. Direcciones postales detectadas; fechas y precios no se marcan como teléfonos.

### Comandos ejecutados
```
git fetch origin && git merge origin/main                       # ya integrado: a1ddced
PYTHONPATH=src python -m unittest discover -s tests/mvp         # 18 tests, OK (CI)
PYTHONPATH=src python tests/mvp/live_dev_iteration1.py          # DEV-runner, 8 casos
PYTHONPATH=src python -m smid_compass.host                      # Hosted-local, :8088
PYTHONPATH=src python tests/mvp/live_hosted_iteration1.py       # Hosted-local, H1–H8
az role assignment list --scope <rg|cuenta|proyecto|acr>; az rest … raiPolicies/SMID-Guardrails-Policy
az monitor log-analytics workspace table show/list; consulta REST a Log Analytics
GET {proyecto}/agents/<agente>/versions/<v>; POST {proyecto}/openai/v1/responses (agent_reference SafetyAgent)
```

### Defectos para la iteración 2 (no corregidos)
Etiqueta literal `SPANISH:` visible y respuesta en español a una pregunta en alemán (FUN-004); continuación `previous_response_id` falla en el host local con baseline y MVP (`H7`; FUN-001.2); fallback Hosted (SAF-002.1); OutOfScopeAgent sin RAI.

### Próxima sesión
Desplegar una versión DEV aislada (nombre de agente propio + RBAC mínimo, con autorización) y repetir `live_hosted_iteration1.py` con `BASE_URL`; verificar telemetría y dos sesiones reales; decidir el cliente de chat; fijar la retención a 30 días; quitar `web_search` de SafetyAgent; SAF-001 en seguimientos.

## English

### Environments and versions tested
**CI** = `unittest`, no Azure. **DEV-runner** = local `mvp_runner` (guard + MVP YAML) calling live DEV agents (Router 2; PassGuide, WorkshopGuide, Safety, OutOfScope 1); the eight earlier cases used this path, **not** the Hosted Agent. **Hosted-local** = `python -m smid_compass.host` (same `ResponsesHostServer` and middleware as the Hosted Agent) on `localhost` with live DEV agents, branch code, **not deployed**. **DEV-Azure** = read-only inspection; the active Hosted Agent is `smid-compass-agent-framework:5` (baseline, without these changes). No version was deployed: v5 is active under the same agent name, so deploying would replace it rather than be isolated; an isolated variant needs its own agent name, a new identity and RBAC assignments that were not authorized.

### Result per requirement (summary; details in the Spanish table)
- **PASS:** FUN-003; SAF-002 (local, 1 visible message with and without streaming); PRV-003.6/.7; PRV-005.2; PRV-006, .1, .2, .3, .6.
- **PARTIAL:** SAF-001/.1 (single-turn ES/DE only; follow-ups without a keyword not covered); PRV-001 (identifier never reaches the workflow; effective search query seen only through direct invocation, 0 search calls in 2 samples); PRV-002 (fresh graph per request and no cross-conversation leak locally; two real sessions on the deployed Hosted Agent NOT RUN); PRV-003.5 (only one human and service principals hold roles; SMID must define "authorized technical staff"); PRV-006.4/.5 (see below); SEC-001 (guardrail policy verified; SafetyAgent holds an unused `web_search` tool; OutOfScopeAgent has no RAI).
- **FAIL:** SAF-002.1 on the Hosted path (a failure yields a generic `response.failed`, no safe fallback; the `mvp_runner` path passes); PRV-003.1–.3 on deployed v5 (the agent server captures full message content in spans by default; fixed in code with `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=false`, 0 hits locally, deployed version not re-tested); PRV-003.4 (`App*` tables keep 90 days vs the 30 required; fix is a per-table retention change, not applied).
- **BLOCKED:** PRV-004/.1/.2, PRV-005/.1/.3, GDPR-003, AIA-003 — no pilot chat client exists; the notice draft was updated; presentation checks NOT RUN.
- **NOT RUN:** PRV-001.1/.2 (no skip-search logic), SEC-001.1–.3 (search could not be triggered), OPS-001 (App Insights has no `App*` rows in 30 days; console logs available through `azd ai agent monitor`).

PRV-006.4/.5: before the fix, the host's response store kept the original input (`input_items` contained the synthetic marker). A middleware now sanitizes the request body before storage; afterwards neither the response, its input items nor the on-disk store contain the identifier, and agents receive only fixed text. NOT RUN: a later-turn answer (`previous_response_id` continuation fails with the baseline YAML too — pre-existing) and Foundry-side conversation memory (not inspectable with my access).

### Fixed this session
Identifier input is now declined with a fixed notice instead of silently redacted; request input is sanitized before the host stores it; telemetry message-content capture is disabled and audit fields are technical only; postal addresses are detected while dates and prices are not flagged as phone numbers.

### Next session
Deploy an isolated DEV version (own agent name, minimal RBAC, with authorization) and rerun `live_hosted_iteration1.py` with `BASE_URL`; verify telemetry and two real sessions; decide the chat client; set table retention to 30 days; remove `web_search` from SafetyAgent; SAF-001 in follow-ups.
