# Retención y borrado de datos en Azure DEV / Data retention and deletion in Azure DEV

Comprobado el 14.12.2026 en el servicio (Azure DEV, hosted v40), solo con datos sintéticos y sin activar registro de contenido. **No se ha cambiado ninguna política de retención ni el aviso de privacidad: es una decisión pendiente de la Product Owner.**
Checked on 2026-12-14 against the Azure DEV service with synthetic data only and no content logging. **No retention policy and no privacy notice was changed: the decision is the Product Owner's.**

## 1. Los tres almacenes / The three stores

| Almacén / Store | Contiene / Holds | Retención observada en el servicio / Observed in the service | Solo documentado / Documented only | Se borra con / Removed by |
|---|---|---|---|---|
| Estado del workflow (`state_stores`: `checkpoints`, `workflow_bindings`) | Instantáneas del flujo, con el texto **ya redactado** y los mensajes intermedios de los agentes / workflow snapshots with the **redacted** text and the agents' intermediate messages | **30 días** (`item_ttl_seconds=2592000`, `user_isolation=true`, leído del descriptor que devuelve el servicio). Según el SDK es deslizante desde la última escritura / **30 days**, read from the descriptor the service returns; sliding from the last write per the SDK | — | Solo por caducidad. No hay operación del usuario y no es legible desde fuera (401) / only by expiry; no caller operation, not readable from outside (401) |
| Respuestas (`store=true`) y conversaciones / Responses and conversations | Cada mensaje (redactado) y cada respuesta / every (redacted) message and every answer | Sin campo de caducidad en los objetos. Respuestas del 20.11 siguen legibles: **al menos 24 días** / no expiry field; responses of 20 November still readable: **at least 24 days** | Configuración básica: 60 días y después 404; configuración estándar: Cosmos DB propio, TTL de 60 días modificable ([FAQ](https://learn.microsoft.com/en-us/azure/foundry/agents/faq)). El máximo **no está verificado** | `DELETE` de **cada** respuesta **y** de la conversación / of **each** response **and** of the conversation |
| Sesión del agente hosted / Hosted agent session | Cómputo y sistema de archivos de la sesión (vacío en nuestras pruebas) / session compute and filesystem (empty in our tests) | **30 días desde el último acceso** (`expires_at - last_accessed_at = 30,0` días) / **30 days after last access** | — | `DELETE …/endpoint/sessions/{id}` (204) |

La telemetría es un cuarto almacén, ya definido: 30 días, sin contenido de mensajes (PRV-003). Telemetry is a fourth store: 30 days, no message content.

## 2. ¿Se persisten los datos originales que interceptan los guards? / Are intercepted originals persisted?

Mensaje sintético con un número de pasaporte, un correo y un código, enviado por `previous_response_id` y por objeto `conversation` en el endpoint del agente (el único que acepta un hosted agent, y por tanto el que usa Playground).

| Dónde se buscó / Where searched | Original encontrado / Original found |
|---|---|
| Respuesta y sus `input_items` / response and input items | No: se guarda `[ID]`, `[EMAIL]`, `[SECRET]` |
| Elementos de la conversación / conversation items | No: igual, redactado |
| Archivos de la sesión / session files | No |
| Application Insights y Log Analytics, todas las tablas, 4 h / all tables | No (una búsqueda de control sí devuelve filas / a control search does return rows) |
| Diagnósticos de la cuenta Foundry / account diagnostic settings | No hay ninguno configurado / none configured |
| Estado del workflow / workflow state | No verificable en DEV (401). En local, la misma versión de código no guarda identificadores (TC-I1-68) / not readable in DEV; the same code locally keeps none |
| Interior de la plataforma (puerta de enlace, copias internas) / platform internals | **No observable.** Solo lo cubren los términos de Microsoft / **not observable** |

**Límite importante:** solo se redacta lo que los guards detectan (identificadores, correos, teléfonos, códigos y claves). El resto del mensaje se guarda **literalmente**, incluido lo que una persona cuente libremente (nombre, situación personal, salud, crisis).
**Important limit:** only what the guards detect is redacted. Everything else is stored **verbatim**, including anything a person freely tells (name, personal situation, health, crisis).

## 3. Qué elimina cada borrado / What each deletion removes

| Acción / Action | Se elimina / Removed | **Permanece** / **Remains** |
|---|---|---|
| Borrar la sesión / delete the session | La sesión (después 404 `session_not_found`) | Respuestas, `input_items` y conversación. **La cadena se puede seguir continuando** con `previous_response_id` / responses and conversation; the chain can still be continued |
| Borrar la conversación / delete the conversation | La conversación y sus elementos (404) | **Las respuestas creadas en ella y sus `input_items`** (200) / **the responses created in it** |
| Borrar una respuesta / delete a response | Esa respuesta y sus `input_items` (404; la cadena no continúa) | **Sus mensajes dentro de la conversación** y el estado del workflow / **its messages inside the conversation**, and workflow state |
| Cualquiera de las anteriores / any of them | — | Estado del workflow hasta su caducidad (según el código de la librería, sin borrado asociado; no observable) / workflow state until expiry (per the library code; not observable) |

**Borrado más completo disponible hoy:** borrar cada respuesta, borrar la conversación y borrar la sesión. Quedan el estado del workflow (≤ 30 días desde su última escritura) y la telemetría sin contenido (30 días). Quien usa el chat publicado no puede invocar estas operaciones por sí mismo (pendiente de comprobar en la prueba de publicación).

## 4. ¿Se puede reducir la retención sin romper la continuidad? / Can retention be reduced?

| Mecanismo / Mechanism | Opción / Option | Efecto / Effect |
|---|---|---|
| Estado del workflow | El SDK admite `item_ttl_seconds`, pero la librería de hosting no lo expone: haría falta otro parche como el de la caché, y **solo aplica a almacenes nuevos** (es inmutable) / needs another patch; new stores only | Posible. La continuidad se pierde pasado el plazo elegido |
| Conversaciones y respuestas (configuración básica) | No hay configuración documentada de plazo / no documented setting | Solo borrado explícito (tarea programada propia: nueva pieza a operar) |
| Conversaciones y respuestas (configuración estándar) | Cosmos DB propio con TTL modificable / own Cosmos DB with editable TTL | Cambio de infraestructura (Terraform), coste y operación / infrastructure change |
| `store=false` | Nada se guarda | Rompe la continuidad y la continuidad de crisis. Descartado / rejected |

## 5. Decisiones para la Product Owner / Decisions for the Product Owner

1. Completar el aviso de transparencia con el plazo de conservación de la conversación. Con lo verificado solo puede afirmarse «hasta 30 días» para el estado del workflow; para las conversaciones, Microsoft documenta 60 días y no está verificado en nuestro proyecto.
2. Definir cómo atender una solicitud de supresión (RGPD): hoy exige que alguien de SMID tenga los identificadores de respuesta y conversación; la telemetría no registra contenido para localizarlos.
3. Decidir si 30/60 días es aceptable para el piloto o si se estudia la configuración estándar.
4. Confirmar en la configuración del proyecto si es básica (se infiere; no verificado) antes de publicar cualquier plazo.

## 6. Reproducir / Reproduce

[privacy_probe.py](evidence/privacy_probe.py) (desde `modernization/agent-framework`, con `az login`). Las pruebas adicionales de borrado de conversación frente a respuesta se ejecutaron con las mismas llamadas. Los identificadores de sesión y respuesta no se publican.
