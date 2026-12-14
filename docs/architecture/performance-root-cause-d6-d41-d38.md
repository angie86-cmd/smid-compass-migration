# Análisis de causa raíz de rendimiento (D-6, D-41, D-38) / Performance root cause analysis

**Fecha / Date:** 2026-12-14 · **Candidata / Candidate:** hosted v39, GPT-6.1-terra · **Estado / Status:** solo investigación; **ninguna alternativa implementada**, pendiente de autorización de la Product Owner / investigation only; nothing implemented, awaiting the Product Owner's authorisation.

> **Estado 14.12.2026:** la PO autorizó B1; implementado en la candidata **v40** de Azure DEV. Resultado medido en el apartado 10. Los apartados 1 a 9 describen el estado **anterior** (v38/v39).
> **Status:** B1 authorised and implemented in DEV candidate **v40**; measured result in section 10. Sections 1 to 9 describe the earlier state.

## Resumen / Summary

**ES:** La plataforma guarda el estado del workflow con **14 llamadas HTTP secuenciales por cada paso (superstep)** al almacén de estado de Foundry, más unas 30 fijas por turno. La mitad de esas 14 son una consulta de metadatos del almacén que **se repite sin caché**. Un aviso de privacidad, sin ningún modelo, recorre 5 pasos: unas 100 llamadas y unos 6 s de 9 s. El aviso de «resilience DISABLED» es un mensaje de arranque del contenedor y **no tiene relación causal** con esas llamadas. Recomendación: cachear esa consulta de metadatos (cambio pequeño en `host.py`), con una mejora estimada de **2,8 a 3,8 s en cada turno**.

**EN:** The platform persists workflow state with **14 sequential HTTP calls per workflow superstep** to the Foundry state store, plus about 30 fixed ones per turn. Half of those 14 re-read the store's own descriptor, **uncached**. A fixed privacy reply, with no model at all, runs 5 supersteps: about 100 calls and 6 s out of 9 s. The "resilience DISABLED" warning is a container start-up message and has **no causal relation** to those calls. Recommendation: cache that descriptor lookup (a small change in `host.py`), estimated **2.8 to 3.8 s less per turn**.

## 1. Causa raíz demostrada / Demonstrated root cause

### Versiones / Versions

| Paquete / Package | Instalada / Installed | Última publicada el 14.12.2026 / Latest |
|---|---|---|
| `agent-framework-foundry-hosting` | 1.0.0b261112 | 1.0.0b261208: `_state_store.py`, `_workflow_state.py`, `_workflow_responses.py`, `_responses.py` **idénticos** / identical |
| `azure-ai-agentserver-core` | 2.3.1b1 | 2.4.0b1: `storage/_state.py` y `_client.py` **idénticos** / identical |
| `azure-ai-agentserver-responses` | 2.4.0 | 2.5.0b1 (no inspeccionada / not inspected) |
| `agent-framework-core` | 1.26.0 | 1.27.0 (no inspeccionada / not inspected) |

### Qué operaciones son / What the operations are

Nombre en Application Insights (`AppTraces`, registro HTTP del SDK): `Foundry storage <MÉTODO> ***/storage/<ruta>`. Sesión de la ronda 5, 11 peticiones, 1.380 llamadas:

| Operación / Operation | Llamadas / Calls | Media / Avg | Total | % |
|---|---:|---:|---:|---:|
| `GET state_stores/*` (descriptor del almacén / store descriptor) | 673 | 64 ms | 42,8 s | 48 % |
| `GET state_stores/*/items/*` (lectura / read; 12 son 404) | 466 | 59 ms | 27,4 s | 31 % |
| `PUT` y `POST state_stores/*/items` (escritura / write) | 207 | 71 ms | 14,7 s | 16 % |
| Almacén de respuestas / response store (`history/item_ids`, `items/batch/retrieve`, `responses`) | 43 | 92 ms | 3,9 s | 4 % |
| Creación de almacenes / store creation | 4 | 60 ms | 0,2 s | 0 % |

### Quién las origina / Who issues them

| Capa / Layer | Componente / Component |
|---|---|
| Nuestro código / Our code | `host.build_server` registra `CheckpointStoreProvider` (obligatorio para el workflow nativo) y la fábrica `build_workflow`. No hay ninguna otra llamada de estado nuestra |
| Framework (hosting) | `_workflow_responses.NativeResponsesWorkflow.handle_response` → `_workflow_state.HostedWorkflowRun` (`claim`, `assert_claim`, `stage`, `commit`), `FoundryWorkflowBindingStore`, `_state_store.FoundryCheckpointStore` |
| Framework (core) | `agent_framework/_workflows/_runner.py`: un checkpoint al final de cada superstep (`create_checkpoint_if_enabled`) |
| SDK de Azure | `azure.ai.agentserver.core.storage.FoundryStateStore.get_or_create` → `_fetch_properties` (un `GET` en **cada** llamada; sin caché) |
| Azure | Servicio de almacenamiento de estado y de respuestas de Foundry: **remoto**, unos 60 ms por llamada |

**Por superstep** (`_workflow_responses.py` y `_workflow_state.py`):

| Paso / Step | `GET` descriptor | `GET` item | `PUT` |
|---|---:|---:|---:|
| Guardar el checkpoint / save checkpoint (`assert_claim` + `save`) | 2 | 1 | 1 |
| Leer el checkpoint recién escrito / re-read it (`get_checkpoint`) | 1 | 1 | |
| Leerlo **otra vez** / read it **again** (`stage`) | 1 | 1 | |
| Comprobar el turno, antes y después / claim check before and after (`assert_claim` ×2) | 2 | 2 | |
| Guardar el registro de la respuesta / save the response record | 1 | | 1 |
| **Total: 14** | **7** | **5** | **2** |

Con *n* supersteps: **llamadas ≈ 30 + 14·n**. Medido: 5 pasos → 100 (privacidad, crisis); 7 → 128; 8 → 142; 9 → 156 (pasaporte). La fórmula coincide en los 11 turnos.

**Reproducción local** ([count_state_ops.py](evidence/count_state_ops.py): host y workflow reales, agentes simulados, sin Azure): privacidad 92 y 98 (1.º y 2.º turno), talleres 134 y 140, pasaporte 148 y 154. Sumando las 2 a 6 llamadas del almacén de respuestas, que en local es un fichero, coincide con Azure. Con `store=false`: **0**.

### Respuestas a las preguntas / Answers

- **Qué son / What they are:** checkpoints del workflow y su «binding» (qué checkpoint corresponde a cada respuesta, y quién tiene el turno). No son instrumentación ni memoria conversacional; la memoria usa el almacén de respuestas (4 %).
- **Qué guardan / Content:** el estado serializado del workflow (entrada ya redactada, salidas de los agentes, hallazgos web), y una copia de la respuesta por superstep.
- **Dónde / Where:** almacén de estado de Foundry del proyecto (remoto).
- **Secuencial o paralelo / Sequential:** **estrictamente secuencial** (suma de duraciones ≈ tiempo real ocupado, turno a turno).
- **Duplicadas / Redundant:** sí. (1) 7 de 14 son el mismo descriptor, que no cambia; (2) el checkpoint recién escrito se lee dos veces; (3) `assert_claim` se llama tres veces por superstep. No crecen con la longitud de la conversación.
- **Por qué 100 en una respuesta fija / Why 100 for a fixed reply:** el guard responde **dentro** del workflow (`guard_gate` → `SendActivity` → `EndConversation`), así que recorre 5 supersteps y cada uno cuesta 14 llamadas, haya modelo o no.
- **Camino crítico / Critical path:** solo en parte se solapan con los modelos (el host va un paso por delante). Descontado el solapamiento, quedan **6,1 a 7,6 s por turno** de almacenamiento que sí retrasan la respuesta.

| Turno (sesión ronda 5) | Total servidor | Modelos | Almacenamiento (unión) | No solapado | Resto |
|---|---:|---:|---:|---:|---:|
| Privacidad (fijo) | 9,3 s | 0 | 6,4 s | **6,4 s (69 %)** | 2,9 s |
| Talleres «mi logotipo» | 15,1 s | 5,2 s | 8,6 s | **6,9 s (46 %)** | 3,0 s |
| Pasaporte (con web) | 31,2 s | 19,9 s | 10,2 s | **7,5 s (24 %)** | 3,8 s |

## 2. Flujo actual y sobrecarga / Current flow and overhead

```mermaid
sequenceDiagram
    participant U as Playground
    participant H as Host (nuestro + SDK)
    participant W as Workflow (superstep i)
    participant M as Modelos / agentes
    participant S as Foundry state store (remoto, ~60 ms)
    participant R as Foundry response store (remoto)
    U->>H: POST /responses (store=true, conversation)
    H->>R: history/item_ids, items/batch/retrieve
    H->>S: leer head + record anterior, restaurar checkpoint, tomar el turno
    loop n supersteps (5 fijo · 7-8 talleres · 9 pasaporte)
        W->>M: Router / Web / Guía / Safety (solo en algunos pasos)
        W->>S: guardar checkpoint (GET descriptor ×2, GET, PUT)
        H->>S: releer checkpoint ×2, assert_claim ×2, guardar record (GET descriptor ×5, GET ×4, PUT)
    end
    H->>S: commit (record completed, head)
    H->>R: guardar respuesta
    H-->>U: texto
```

La sobrecarga está en las dos flechas al *state store* dentro del bucle.

## 3. El warning «Responses resilience: DISABLED» (D-38)

- **Quién / Source:** `azure-ai-agentserver-responses` 2.4.0, `responses/hosting/_routing.py` (línea ~217), al construir el host. Se emite cuando `resilient_background` y `steerable_conversations` están en `False` (valor por defecto; no los fijamos).
- **Cuándo y por qué se repite / When and why:** una vez por proceso al arrancar. Cada sesión nueva de un Hosted Agent arranca su contenedor, así que aparece en cada conversación nueva (429 arranques en 429 instancias en 26 h, D-38).
- **Quién fija `store=true` / Who sets it:** el cliente (Playground); además es el valor por defecto de la API Responses. Nuestro código no lo fija en la petición exterior; los agentes internos usan `store=False` (`agents.py`). El warning **no depende** de la petición: es de arranque.
- **Qué guarda `store=true` / What is stored:** la respuesta y sus elementos de entrada (ya redactados por `boundary.py`) y salida; el estado del workflow (checkpoints, records y head).
- **Dónde / Where:** almacenes de Foundry del proyecto. Terraform no declara Cosmos DB ni *capability host*, por lo que **se infiere** la configuración básica (almacenamiento gestionado por Microsoft); no verificado.
- **Retención / Retention:** el almacén de estado se crea con TTL de **30 días** (`DEFAULT_ITEM_TTL_SECONDS`, verificado en código). Para conversaciones y respuestas almacenadas, la documentación de Microsoft indica **60 días** en el servicio de agentes; no verificado en nuestro despliegue. La ruta de workflow nativo no activa `reclaim_superseded`, así que los checkpoints antiguos **no se borran** hasta que caducan.
- **Eliminación / Deletion:** solo por caducidad; nuestro código no borra. Las páginas consultadas no documentan un procedimiento (no verificado el `DELETE` de la API).
- **Privacidad SMID / Privacy:** el texto de transparencia dice que se recuerda lo dicho en la conversación y que la **telemetría** se conserva 30 días; **no indica cuánto se conserva la conversación**. Es un punto para la PO (PRV / RGPD), independiente del rendimiento.
- **`store=false`:** elimina **todas** las llamadas de estado (0 en la reproducción local), pero el SDK rechaza continuar una conversación (`previous_response_id` o `conversation` con `store=false` → error). Se perderían la memoria (FUN-001.2), la continuidad de crisis (SAF-001) y el aviso solo en el primer turno. **Incompatible** con nuestros requisitos, y además lo decide el cliente.
- **`resilient_background`:** recuperación tras caída solo para peticiones `background=true` y `store=true`; el cliente tendría que sondear. Con workflows, lo posterior al último checkpoint puede repetirse (llamadas y coste duplicados). Añade persistencia (tareas y checkpoints de respuesta): no reduce la latencia.
- **`steerable_conversations`:** la documentación de Microsoft lo marca como **temporalmente no disponible** (el host lanza `RuntimeError`).
- **Impacto en el piloto:** igual que D-38: solo una caída del contenedor durante una respuesta dejaría esa respuesta `in_progress`.

## 4. ¿Hay relación entre ambos? / Are the two related?

**Descartada como causa / Ruled out as cause.** El warning informa de que no hay recuperación tras caída. Las llamadas de estado ocurren porque el workflow nativo guarda su estado siempre que `store=true`, con la resiliencia activada o no. Comparten origen (`store=true`), nada más. Activar la resiliencia **no** reduciría llamadas; añadiría puntos de guardado.

## 5. Alternativas / Alternatives

Ahorros estimados a partir de la sesión medida; **no medidos con la alternativa implementada**.

| | Alternativa | Causa que resuelve | Ahorro estimado | Arquitectura | Privacidad / aislamiento / seguridad | Memoria | Coste | Esfuerzo | Riesgo | Pruebas |
|---|---|---|---|---|---|---|---|---|---|---|
| **B1** | Cachear el descriptor del almacén (no volver a pedir `GET state_stores/*`), parche en `host.py` como el de tiempos de espera ya existente | 7 de 14 llamadas | **2,8 a 3,8 s por turno** (privacidad ~9,3 → ~6,2 s; pasaporte ~31 → ~27,5 s) | Ninguno | Sin cambio: se cachea «existe», por nombre (incluye el ámbito del usuario), sin contenido | Sin cambio | Menos llamadas | Bajo (0,5 a 1 día con pruebas) | Bajo-medio: API privada del SDK; versiones ya fijadas; invalidar ante 404 | Conteo local antes/después; aislamiento, continuidad, fallo de almacenamiento (TC existentes); 1 medición en DEV |
| **B2** | Quitar la segunda lectura del checkpoint y `assert_claim` repetidos | 3 a 5 llamadas por paso | ~1 a 2 s | Ninguno en lo nuestro; cambia la librería | `assert_claim` es el control de turno concurrente: **no tocarlo por nuestra cuenta** | Sin cambio | Menos | Medio-alto (parchear internos) | Alto | Proponerlo a Microsoft, no parchear |
| **A** | Proveedor de checkpoints en memoria (configuración soportada) | La parte de checkpoint (6 de 14) | ~1,5 a 3 s (se solapa con B1) | Cambia dónde vive el estado | El binding sigue remoto | **Se rompe la continuación si el contenedor se reinicia o cambia** | Menos | Medio | **Alto** | No recomendado |
| **C** | Camino rápido para respuestas fijas, fuera del workflow | Las ~100 llamadas en privacidad/crisis | ~5 a 6 s solo en respuestas fijas | Nueva ruta paralela en el host | Hay que replicar aviso, idioma, guard y fallback | Riesgo: la respuesta no tendría checkpoint; con `previous_response_id` la cadena **fallaría** | Menos | Alto | **Alto** | No recomendado ahora |
| **D** | Menos supersteps (fusionar nodos del YAML) | Número de pasos | ~0,9 s por paso eliminado (~0,4 s tras B1) | Cambia el workflow aprobado | Neutro si no se toca el guard ni Safety | Invalida checkpoints de conversaciones en curso (firma del grafo) | Menos | Medio | Medio | Regresión completa |
| **E** | `store=false` | Todas | ~6 a 7 s | Pierde estado | Menos datos guardados | **Se pierde** | Menos | Bajo en código, imposible funcionalmente | Inaceptable | Descartada |
| **F** | Actualizar SDK | Ninguna hoy | 0 | | | | | | | Hosting y core `storage` idénticos en la última versión. Microsoft cacheó o trató casos parecidos para **sesiones de agente** ([#8280](https://github.com/microsoft/agent-framework/issues/8280), [PR #8281](https://github.com/microsoft/agent-framework/pull/8281)), no para checkpoints ni bindings. No encontré un issue oficial sobre este coste por superstep |

(La letra B1/B2 corresponde a la alternativa «B» de la petición.)

## 6. Recomendación (80/20) / Recommendation

1. **Autorizar B1**: un parche pequeño que elimina la mitad de las llamadas (≈48 % del tiempo de almacenamiento) sin tocar workflow, prompts, guard ni datos.
2. Medir una vez en DEV (una sesión guionizada, sin campaña) y comparar con la tabla de la sección 1.
3. Informar a Microsoft del coste por superstep (descriptor sin caché, doble lectura). Requiere autorización: es una publicación externa, sin datos del proyecto.
4. Solo si no basta: D (menos supersteps), en la iteración 3.
5. No hacer: resiliencia, `store=false`, checkpoints en memoria, camino rápido.

No hace falta rediseñar la arquitectura. Lo que B1 no reduce: unos 3 s de almacenamiento, ~3 s de plataforma y el tiempo de los modelos (en pasaporte, ~20 s: búsqueda web, guía y revisión), que sigue siendo D-6.

**EN:** Authorise B1 (cache the store descriptor); measure once in DEV; report upstream (needs authorisation); consider fewer supersteps only if still needed; do not enable resilience, `store=false`, in-memory checkpoints or a fast path. No redesign is needed.

## 7. Criterios de aceptación de rendimiento propuestos / Proposed pilot criteria

Tiempo en servidor (`Inbound POST /responses completed`), contenedor ya iniciado, p95 con al menos 20 turnos por clase. Son propuestas para que la PO decida.

| Clase / Class | Hoy / Today | Propuesta / Proposed (p95) |
|---|---|---|
| Respuesta fija (privacidad, crisis, fuera de alcance por guard) | 8,6 a 9,3 s | ≤ 7 s |
| Talleres | 14,6 a 18,1 s | ≤ 16 s |
| Pasaporte con búsqueda web | 31 s (un turno) | ≤ 32 s |
| Llamadas de estado por superstep | 14 | ≤ 7 |
| Seguridad, privacidad, aislamiento | PASS | Sin ninguna regresión (condición previa) |

El tiempo hasta el primer texto visible no está en la telemetría; si la PO quiere un criterio, hay que medirlo en el cliente durante la prueba de publicación.

## 8. Referencias / References

**Código (versiones instaladas):** `agent_framework_foundry_hosting/_workflow_responses.py` (`handle_response`), `_workflow_state.py` (`HostedWorkflowRun`, `_CheckpointWrites`, `FoundryWorkflowBindingStore`), `_state_store.py` (`FoundryCheckpointStore`); `agent_framework/_workflows/_runner.py`; `azure/ai/agentserver/core/storage/_state.py` (`get_or_create`); `azure/ai/agentserver/responses/hosting/_routing.py`; nuestro `src/smid_compass/host.py`.

**Documentación y repositorios oficiales:**
- [Foundry hosted agents (Agent Framework)](https://learn.microsoft.com/en-us/agent-framework/hosting/foundry-hosted-agent)
- [Foundry Agent Service FAQ](https://learn.microsoft.com/en-us/azure/foundry/agents/faq) (almacenamiento y 60 días)
- [Runtime components](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/runtime-components)
- [microsoft/agent-framework#8280](https://github.com/microsoft/agent-framework/issues/8280), [PR #8281](https://github.com/microsoft/agent-framework/pull/8281), [#8365](https://github.com/microsoft/agent-framework/issues/8365)

## 9. Evidencias y limitaciones / Evidence and limits

**Evidencias:** telemetría ya existente de una sesión de UAT (ronda 5, 11 peticiones; identificador no publicado); reproducción local [count_state_ops.py](evidence/count_state_ops.py); lectura del código instalado; comparación con las últimas ruedas publicadas.

Consulta usada (Log Analytics, con el identificador de sesión en `<id>`):

```kusto
AppTraces | where tostring(Properties) has "<id>" and Message startswith "Foundry storage"
| parse Message with "Foundry storage " method " ***/storage/" path " -> " status " (" ms:double "ms" *
| summarize calls=count(), total_ms=sum(ms) by method, path
```

**Limitaciones:**
- Una sola sesión, en caliente, de 11 turnos: no es un estudio de percentiles ni mide arranque en frío.
- Los ahorros son estimaciones por resta de intervalos; la variación real puede ser distinta.
- La reproducción local cuenta llamadas, no tiempos.
- No se miden los ~3 s de «resto» (plataforma, red, carga de historial) ni el primer texto visible.
- Retención y ubicación de los almacenes de Foundry: según documentación y código, **no verificadas** inspeccionando el servicio.

## 10. Implementación autorizada y resultado medido (v40) / Authorised implementation and measured result

La PO autorizó el 14.12.2026 **solo** la alternativa B1. Implementada en [host.py](../../modernization/agent-framework/src/smid_compass/host.py) (`cache_store_lookups`, commit `4a73f39`) y desplegada en Azure DEV como **v40**. Sin cambios de prompts, agentes, modelo, `store=true`, resiliencia ni persistencia.
The PO authorised **only** alternative B1 on 2026-12-14. Implemented in `host.py` and deployed to Azure DEV as **v40**. No prompt, agent, model, `store=true`, resilience or persistence change.

### 10.1 Qué se guarda / What is kept

Una huella SHA-256 de (proyecto, nombre del almacén, modo de aislamiento, versión de API), en memoria, máximo 1.024 entradas: únicamente «este almacén existe». No se guarda el descriptor, ningún elemento, contenido, identificador ni estado de sesión. Cada operación de elemento sigue yendo al servicio con sus propias cabeceras, así que la autorización y el aislamiento no cambian. El nombre del almacén incluye el ámbito y la conversación, por lo que dos sesiones, proyectos o almacenes nunca comparten entrada. Pruebas: TC-I2-45 ([test_store_cache.py](../../modernization/agent-framework/tests/mvp/test_store_cache.py)).

La primera vez por tipo de almacén y contenedor se hace una lectura adicional para registrar `item_ttl_seconds` y `user_isolation` (sin nombres).

### 10.2 Medición antes y después / Before and after

Azure DEV, 14.12.2026, 3 sesiones por versión y 4 turnos en streaming cada una; medias. Datos: [d41-before-after.json](evidence/d41-before-after.json); método: [measure_turns.py](evidence/measure_turns.py).

| Turno / Turn | Operaciones v39 → v40 | Almacenamiento (suma, s) | Primer texto visible (s) | Total (s) | Rango total v39 / v40 (s) |
|---|---|---|---|---|---|
| Privacidad (fija) | 102 → 53 (−48 %) | 6,69 → 3,80 (−43 %) | 7,05 → 4,90 (−30 %) | 9,54 → 6,61 (**−2,9 s, −31 %**) | 9,0–9,9 / 6,5–6,9 |
| Talleres | 144 → 74 (−49 %) | 9,66 → 5,56 (−42 %) | 16,16 → 12,50 (−23 %) | 18,78 → 14,51 (−4,3 s, −23 %) | 15,9–23,7 / 12,8–17,2 |
| Pasaporte + web | 158 → 81 (−49 %) | 10,41 → 5,99 (−43 %) | 26,95 → 25,51 (−5 %) | 29,46 → 27,28 (−2,2 s, −7 %) | 28,5–30,2 / 26,3–28,3 |
| Primer turno (arranque en frío) | 124 → 68 (−45 %) | 8,77 → 5,17 (−41 %) | 15,63 → 12,81 (−18 %) | 18,15 → 14,52 (−3,6 s, −20 %) | 17,4–18,6 / 14,3–14,8 |

Las lecturas del descriptor pasan de 49–77 por turno a **0** (4 en el primer turno de cada contenedor). Lo atribuible al parche es la reducción de operaciones y de almacenamiento; el total de talleres y pasaporte incluye además la variación de los modelos y de la búsqueda web. El texto sigue apareciendo casi al final de la respuesta. Muestra pequeña (3 por caso): no son percentiles.

**Frente a los criterios del apartado 7, que siguen siendo una propuesta no aprobada:** privacidad y talleres quedarían dentro (≤ 7 s y ≤ 16 s de media; un turno de talleres tardó 17,2 s), pasaporte dentro (≤ 32 s); las llamadas por paso bajan de 14 a unas 7.

### 10.3 Dependencia interna, compatibilidad y rollback / Internal dependency, compatibility and rollback

- Depende de `azure-ai-agentserver-core` **2.3.1b1** (fijada en `constraints.txt`, clase marcada como experimental): sustituye en ejecución `FoundryStateStore.get_or_create` y envuelve `set_item`, `create_item` y `list_keys`; usa el constructor público, que el SDK documenta para omitir la consulta. TC-I2-45 falla si la versión instalada cambia.
- Al actualizar el SDK o la librería de hosting: revisar si el problema está resuelto (entonces **quitar el parche**), ejecutar TC-I2-45 y repetir la medición.
- Si un almacén desaparece mientras el contenedor vive (borrado manual), la primera escritura falla (respuesta de contingencia), la caché se vacía y la siguiente petición lo vuelve a crear.
- **Rollback:** `python scripts/dev_version.py pin 39` (inmediato, sin imagen nueva); o revertir el commit y desplegar.

### 10.4 Riesgo residual del warning (D-38) / Residual risk of the warning

Configuración mantenida. Si el contenedor se detiene de forma brusca durante una respuesta, esa respuesta puede quedar en `in_progress` sin recuperación automática; las demás y el historial no se ven afectados. No se ha observado. El tratamiento en la interfaz pública es el requisito [INT-003](../specs/mvp/requirements.md).

### 10.5 Privacidad y retención / Privacy and retention

Resultados verificados en el servicio: [data-retention-and-deletion.md](data-retention-and-deletion.md).
