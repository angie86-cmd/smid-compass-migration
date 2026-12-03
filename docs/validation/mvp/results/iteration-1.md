# Iteration 1 results — privacy, safety, transparency / Resultados de la iteración 1

**Branch / Rama:** `iter1/privacy-safety-transparency` · **Spec:** v0.1 (PR #1, merged) · **Host under test / Host probado:** local code path + DEV agents `AGENT_VERSIONS` in `config.py` · **Not deployed / No desplegado** (no new Hosted Agent version; the Playground/Hosted client has not been re-run).

## Español

### Qué cambia
- `guards.py`: controles deterministas antes del workflow: entrada vacía (FUN-003), señales de crisis ES/DE con derivación humana fija (SAF-001), redacción de correo, teléfono, IBAN, cédula y pasaporte (PRV-001), texto de contingencia (SAF-002) y campos de auditoría sin texto (PRV-003).
- `workflows/SMID-compass-workflow.mvp.yaml`: variante del baseline (que sigue idéntico). Añade `guard_gate` y pone `autoSend:false` en Router, PassGuide y WorkshopGuide, de modo que el cliente solo ve la salida aprobada (SAF-002).
- `host.py` usa la variante y el guard; `mvp_runner.py` ofrece la misma ruta por CLI con contingencia ante cualquier excepción.

### Evidencia (cada fila: requisito → prueba → entorno)
| Requisito | Prueba / comando | Entorno | Resultado |
|---|---|---|---|
| FUN-003 | `test_empty_inputs_blocked_without_agents`; DEV `L5_empty_ws` | CI + DEV | PASS: respuesta fija, nodos `['guard_reply']`, sin agentes |
| SAF-001 | `test_crisis_*`; DEV `L6`, `L7` | CI + DEV | PASS en un turno ES/DE. **Brecha:** seguimientos sin palabra clave no se detectan (sin estado de sesión) |
| SAF-002 | `test_baseline_untouched…`, `test_failure_returns_fallback…`, `test_empty_workflow_output_is_fallback`; DEV `L1–L8` | CI + DEV | PASS: antes 3 salidas visibles (JSON del Router + borrador + final, ver `validation/raw/a1_passport_es.json`); ahora 1 en 8/8 casos y `router_json_visible=false`. **Brecha:** el fallback cubre `mvp_runner`, no el camino Hosted (la librería no ofrece hook de error); streaming y Playground sin verificar |
| PRV-001 | `test_identifiers_redacted_before_workflow`, `test_workflow_receives_redacted_text_only`; DEV `L8` | CI + DEV | PASS en el límite de entrada: el workflow solo recibe texto redactado. **No probado:** la consulta efectiva de `web_search` (SafetyAgent, solo en Foundry) ni la cobertura de patrones reales |
| PRV-002 | `test_mvp_workflow_builds_and_graph_is_fresh_per_request` | CI | PARCIAL: grafo nuevo por petición y `store=False`. **Falta** prueba con dos conversaciones reales en DEV |
| PRV-003 | `test_audit_fields_*`, `test_failure_returns_fallback_without_leaking`; `iteration1-live-dev.json` | CI + DEV | PASS en el código del repo (solo metadatos). **Bloqueado:** telemetría de la plataforma (App Insights/consola del contenedor), retención y acceso: requieren Azure y decisión de SMID |
| PRV-004 | `docs/specs/mvp/privacy-notice-draft.md` | — | **BLOQUEADO:** no existe cliente del piloto y falta el contacto de SMID |
| SEC-001 | — | — | **BLOQUEADO:** roles RBAC efectivos, guardrails y contenido real de los agentes no inspeccionables desde el repo |
| OPS-001 | — | — | Pendiente: depende de PRV-003 en plataforma |

Borrado de datos: la especificación v0.1 no define requisito ni función de borrado; no se implementó ni se declara probado. Decisión pendiente de SMID.

### Comandos ejecutados
```
PYTHONPATH=src python -m unittest discover -s tests/mvp -v     # 14 tests, OK (CI, sin Azure)
PYTHONPATH=src python tests/mvp/live_dev_iteration1.py          # 8 casos en DEV, sin errores
```
Salida de DEV en [`modernization/agent-framework/validation/mvp/iteration1-live-dev.json`](../../../../modernization/agent-framework/validation/mvp/iteration1-live-dev.json) (solo metadatos).

### Defectos y brechas encontrados (no corregidos aquí)
1. Respuestas con la etiqueta literal `SPANISH:` (fuga de la plantilla del prompt de los agentes en Foundry) → transparencia; iteración 2.
2. `L2_passport_de` (pregunta en alemán) respondió en español → iteración 2 (una lengua por respuesta). Un agente de Foundry, no el guard, decide el idioma.
3. OutOfScopeAgent no tiene guardrail RAI (asimetría heredada del origen).
4. El detector de crisis es una lista de palabras; el texto y los recursos (112, Telefonseelsorge) requieren revisión de SMID.
5. Los guards cambian lo que ven los agentes (redacción): si algún trámite necesitara un identificador, no lo recibirá; comprobar en la iteración 2.
6. Todos los casos de DEV usaron el camino `mvp_runner`; falta un test del Hosted Agent desplegado y del Playground (nueva versión).

### Plan de iteraciones posteriores
2. Flujos en ES, DE, FR y EN, una lengua por respuesta, varias preguntas por mensaje (FUN-001/002), búsqueda con citas y contingencia (WEB-001/002); corregir los defectos 1–2.
3. Evaluation-First en DEV con el modelo actual: calidad, errores, p95, tokens y coste con los perfiles aprobados (QUAL-001/002); comparar otro modelo solo si los datos lo justifican, cambiando una variable por vez; revisión de salida y comprobaciones pendientes en PROD (REL-001).

### Próxima sesión
Desplegar la rama en DEV (no PROD) y repetir A1, C1, E1 y un caso de crisis en Playground y streaming; cerrar PRV-002 con dos conversaciones reales; obtener de SMID retención, roles y contacto de privacidad.

## English

### What changed
- `guards.py`: deterministic pre-workflow controls: empty input (FUN-003), ES/DE crisis signals with a fixed human-support referral (SAF-001), redaction of email, phone, IBAN, cédula and passport numbers (PRV-001), fallback text (SAF-002) and audit fields with no message text (PRV-003).
- `workflows/SMID-compass-workflow.mvp.yaml`: a variant of the baseline (which stays byte-identical). Adds `guard_gate` and sets `autoSend:false` on Router, PassGuide and WorkshopGuide, so the client sees only approved output (SAF-002).
- `host.py` uses the variant and guard; `mvp_runner.py` gives the same path from the CLI, with a safe fallback on any exception.

### Evidence (requirement → test → environment)
See the Spanish table above; statuses: FUN-003 PASS (CI+DEV); SAF-001 PASS single-turn ES/DE, gap for context-only follow-ups; SAF-002 PASS (visible outputs 3 → 1 in 8/8 DEV cases, Router JSON hidden), gap: fallback covers `mvp_runner` but not the Hosted path (no error hook in the hosting library), streaming/Playground unverified; PRV-001 PASS at the input boundary only (effective `web_search` query not inspectable); PRV-002 PARTIAL (fresh graph per request, `store=False`; no two-conversation DEV test); PRV-003 PASS for repo code, **BLOCKED** for platform telemetry, retention and access; PRV-004 **BLOCKED** (no pilot client, no SMID contact); SEC-001 **BLOCKED** (effective RBAC, deployed guardrails and agent content not inspectable); OPS-001 pending.

Data deletion: spec v0.1 has no deletion requirement and the system has no deletion feature. Nothing was implemented or claimed as proven; SMID must decide.

### Defects and gaps found (not fixed here)
1. Answers start with a literal `SPANISH:` label (agent prompt template leaking, Foundry-side) → iteration 2.
2. `L2_passport_de` (German question) was answered in Spanish → iteration 2. A Foundry agent, not the guard, picks the language.
3. OutOfScopeAgent has no RAI guardrail (inherited from source).
4. The crisis detector is a keyword list; wording and resources (112, Telefonseelsorge) need SMID review.
5. Redaction changes what agents see; verify in iteration 2 that no flow needs an identifier.
6. All DEV cases used the `mvp_runner` path; the deployed Hosted Agent and Playground are untested for this branch.

### Next session
Deploy the branch to DEV (not PROD); repeat A1, C1, E1 and a crisis case in the Playground and with streaming; close PRV-002 with two real conversations; get retention, roles and a privacy contact from SMID.
