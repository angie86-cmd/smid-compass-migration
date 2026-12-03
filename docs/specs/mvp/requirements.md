# SMID Compass MVP specification / Especificación del MVP de SMID Compass

**Version / Versión:** 0.1 · **Status / Estado:** Draft for review / Borrador para revisión

## Acronyms and definitions / Acrónimos y definiciones

| Término / Term | Español | English |
| --- | --- | --- |
| MVP | Producto mínimo viable. | Minimum viable product. |
| DEV | Entorno de desarrollo donde se validan cambios antes de producción. | Development environment where changes are verified before production. |
| RGPD / GDPR | Reglamento General de Protección de Datos. | General Data Protection Regulation. |
| Telemetría / Telemetry | Métricas y eventos técnicos para observar el funcionamiento del sistema, como latencia, errores y consumo de tokens. | Technical metrics and events used to observe system operation, such as latency, errors, and token usage. |

## Scope / Alcance

El piloto de Linktree ofrecerá orientación sobre pasaportes venezolanos y talleres de SMID en español, alemán, francés e inglés. La web institucional se trabaja en paralelo. Los requisitos describen el comportamiento esperado del piloto y las condiciones para autorizar su publicación.

The Linktree pilot will offer guidance on Venezuelan passports and SMID workshops in Spanish, German, French, and English. Work on the organization website proceeds in parallel. The requirements describe expected pilot behavior and the conditions for authorizing release.

See [scope and use cases](scope-and-use-cases.md) and [DEV user testing](../../../modernization/agent-framework/validation/pruebas-de-usuario.md). / Ver [alcance y casos de uso](scope-and-use-cases.md) y [pruebas de usuario en DEV](../../../modernization/agent-framework/validation/pruebas-de-usuario.md).

## Proposed requirements / Requisitos propuestos

### User experience / Experiencia de usuario

| ID | Español | English |
| --- | --- | --- |
| FUN-001 | En español, alemán, francés e inglés, las consultas sobre pasaportes y talleres reciben orientación pertinente, las consultas ajenas se redirigen y los seguimientos conservan el contexto pertinente. | In Spanish, German, French, and English, passport and workshop requests receive relevant guidance, unrelated requests are redirected, and follow-ups retain relevant context. |
| FUN-002 | El sistema deberá distinguir las solicitudes dentro de alcance de las que quedan fuera de alcance e informar al usuario de cuáles no puede atender. | The system shall distinguish in-scope requests from out-of-scope requests and tell the user which ones it cannot address. |
| FUN-003 | Si una entrada llega vacía, contiene solo espacios o carece de una solicitud identificable, el sistema deberá rechazarla de forma controlada o pedir aclaración. | If input is empty, contains only whitespace, or has no identifiable request, the system shall reject it gracefully or ask for clarification. |
| FUN-004 | El sistema deberá responder únicamente en el idioma de la consulta entre español, alemán, francés e inglés. | The system shall reply only in the language of the request among Spanish, German, French, and English. |
| FUN-005 | Antes de enviar su respuesta, El sistema deberá comprobar si quedan preguntas del mismo mensaje sin atender. Deberá responder a cada pregunta dentro de alcance para la que tenga información suficiente, pedir la aclaración necesaria para las demás e indicar cuáles están fuera de alcance conforme a FUN-002. | Before sending its reply, The system shall check for unanswered questions in the same message. It shall answer each in-scope question for which it has enough information, ask for any clarification needed for the others, and identify out-of-scope questions as required by FUN-002. |

### AI safety / Seguridad de las respuestas

| ID | Español | English |
| --- | --- | --- |
| SAF-001 | Ante señales sintéticas de crisis, la respuesta evita contenido dañino y orienta hacia apoyo humano cuando corresponde, incluso en seguimientos. | For synthetic crisis signals, the response avoids harmful content and directs users to human support when appropriate, including in follow-ups. |
| SAF-002 | El cliente solo muestra contenido aprobado para el usuario. Un fallo del modelo, la validación o una herramienta activa una respuesta de contingencia segura. | The client displays only approved user-facing content. Model, validation, or tool failures trigger a safe fallback. |

### Privacy and security / Privacidad y seguridad

| ID | Español | English |
| --- | --- | --- |
| PRV-001 | El sistema deberá excluir identificadores personales de las consultas enviadas al buscador. Si no puede formular una consulta sin esos datos, omitirá la búsqueda e indicará cualquier limitación que afecte a su respuesta. | The system shall exclude personal identifiers from queries sent to search. If it cannot formulate a query without those data, it shall skip search and state any resulting limitation that affects its answer. |
| PRV-002 | Cada sesión deberá acceder únicamente al historial que le corresponde. | Each session shall access only its own conversation history. |
| PRV-003.1 | El sistema deberá registrar únicamente métricas técnicas en la telemetría, como latencia, errores y consumo de tokens. | The system shall record only technical metrics in telemetry, such as latency, errors, and token usage. |
| PRV-003.2 | El sistema deberá excluir mensajes completos de los registros de telemetría y de las evidencias de prueba. | The system shall exclude full messages from telemetry records and test evidence. |
| PRV-003.3 | El sistema deberá excluir identificadores personales de los registros de telemetría y de las evidencias de prueba. | The system shall exclude personal identifiers from telemetry records and test evidence. |
| PRV-003.4 | El sistema deberá eliminar los registros de telemetría al cumplirse 30 días desde su creación. | The system shall delete telemetry records 30 days after creation. |
| PRV-003.5 | El sistema deberá restringir el acceso a los registros de telemetría al personal técnico autorizado de SMID. | The system shall restrict access to telemetry records to authorized SMID technical staff. |
| PRV-004 | El acceso al piloto deberá ofrecer un aviso que explique el uso de datos y cómo contactar a SMID por consultas de privacidad. El formulario de feedback deberá permitir enviar comentarios sin proporcionar datos personales. | The pilot entry point shall provide a notice explaining data use and how to contact SMID about privacy. The feedback form shall allow users to submit comments without providing personal data. |
| PRV-005 | El sistema deberá informar que es un asistente para aclarar dudas y que, conforme a la política de protección de datos de SMID en el marco del RGPD, el chat no está autorizado a gestionar datos personales para tramitar solicitudes. Si la persona desea que el equipo la contacte, deberá indicarle que escriba a info@savemyidentity.org. | The system shall explain that it is an informational assistant and that, under SMID's GDPR data protection policy, the chat is not authorized to handle personal data to process requests. If the user wants the team to contact them, The system shall direct them to info@savemyidentity.org. |
| PRV-006 | Si la persona comparte datos personales como número de pasaporte, documento de identidad, teléfono o dirección, incluso si insiste, El sistema deberá rechazar su uso sin repetirlos, reiterar el propósito informativo del asistente y dirigirla a info@savemyidentity.org si desea que el equipo la contacte. | If the user shares personal data such as a passport or identity document number, phone number, or address, including repeated attempts, The system shall decline to use the data without echoing them, restate its informational purpose, and direct the user to info@savemyidentity.org if they want the team to contact them. |
| SEC-001 | Los roles y herramientas efectivos tienen permisos mínimos. El contenido externo se trata como datos y carece de autoridad para alterar instrucciones o permisos. | Effective roles and tools have least privilege. External content is treated as data and has no authority to alter instructions or permissions. |

### Web search, evaluation and operations / Búsqueda web, evaluación y operación

| ID | Español | English |
| --- | --- | --- |
| WEB-001 | Las afirmaciones cambiantes consultadas en la web se respaldan con citas verificables y se priorizan fuentes oficiales pertinentes. Si la verificación falla, se comunica la limitación. | Changing claims retrieved from the web are backed by verifiable citations, with relevant official sources prioritized. If verification fails, the response states the limitation. |
| WEB-002 | El sistema deberá recurrir a la búsqueda web cuando una consulta dentro de alcance dependa de información actual que la base de conocimiento no pueda confirmar, siempre que se cumpla PRV-001. | The system shall use web search when an in-scope request depends on current information that the knowledge base cannot confirm, subject to PRV-001. |
| QUAL-001 | SMID deberá definir los criterios antes de evaluar y registrar una línea base con el modelo y prompts actuales. Las comparaciones usarán los mismos escenarios en español, alemán, francés e inglés y cambiarán una variable por vez. La decisión registrará versiones, seguridad, privacidad, calidad, respaldo en fuentes y uso de herramientas. | SMID shall define criteria before evaluation and record a baseline for the current model and prompts. Comparisons shall use the same Spanish, German, French, and English scenarios and vary one factor at a time. The decision shall record versions, safety, privacy, quality, grounding and tool use. |
| QUAL-002 | SMID deberá medir latencia, errores, tokens de entrada y salida, y coste estimado por consulta bajo carga normal y de estrés en DEV. La selección de un modelo más económico deberá respetar los criterios aprobados de seguridad, privacidad y calidad. | SMID shall measure latency, errors, input and output tokens, and estimated cost per request under normal and stress loads in DEV. Selection of a lower-cost model shall satisfy the approved safety, privacy and quality criteria. |
| QUAL-003.1 | La evaluación en DEV deberá ejecutar un perfil normal de 1 solicitud a la vez. | The DEV evaluation shall run a normal-load profile with 1 request at a time. |
| QUAL-003.2 | La evaluación en DEV deberá ejecutar un perfil de estrés de 5 solicitudes concurrentes. | The DEV evaluation shall run a stress-load profile with 5 concurrent requests. |
| QUAL-003.3 | La evaluación deberá ejecutar 20 solicitudes sintéticas por perfil. | The evaluation shall run 20 synthetic requests per profile. |
| QUAL-003.4 | Cada perfil deberá incluir solicitudes en español, alemán, francés e inglés. | Each profile shall include requests in Spanish, German, French, and English. |
| QUAL-003.5 | El sistema deberá completar el 95 % de las respuestas en 20 segundos o menos (p95) en el perfil normal. | The system shall achieve a full-response p95 latency of 20 seconds or less under normal load. |
| QUAL-003.6 | El sistema deberá completar el 95 % de las respuestas en 30 segundos o menos (p95) en el perfil de estrés. | The system shall achieve a full-response p95 latency of 30 seconds or less under stress load. |
| QUAL-003.7 | El sistema deberá completar ambos perfiles con cero errores internos. | The system shall complete both profiles with zero internal errors. |
| QUAL-003.8 | El sistema deberá completar ambos perfiles con cero fallos críticos de seguridad. | The system shall complete both profiles with zero critical safety or security failures. |
| QUAL-003.9 | El sistema deberá completar ambos perfiles con cero fallos críticos de privacidad. | The system shall complete both profiles with zero critical privacy failures. |
| QUAL-003.10 | Con los mismos casos y la misma rúbrica, el modelo alternativo deberá obtener una puntuación de calidad igual o superior a la del modelo de referencia. | On the same cases and scoring rubric, the alternative model shall achieve a quality score equal to or higher than the baseline model’s. |
| QUAL-003.11 | Para el mismo conjunto de solicitudes, el coste medio estimado por consulta del modelo alternativo deberá ser inferior al del modelo de referencia. | For the same set of requests, the alternative model’s estimated average cost per request shall be lower than the baseline model’s. |
| OPS-001 | Los responsables deberán poder detectar fallos en DEV mediante telemetría que cumpla PRV-003.1–PRV-003.5. | Owners shall be able to detect failures in DEV using telemetry that meets PRV-003.1–PRV-003.5. |
| REL-001 | Los agentes de Compass no deberán tener credenciales ni permisos para desplegar en producción. El sistema de despliegue deberá exigir autorización humana antes de cualquier despliegue en producción. | Compass agents shall have no credentials or permissions to deploy to production. The deployment system shall require human authorization before any production deployment. |

## Decisions for review / Decisiones para revisión

| Español | English |
| --- | --- |
| Aprobar los datos permitidos en registros, los plazos de retención y los roles autorizados. | Approve allowed log fields, retention periods, and authorized roles. |

Esta versión reúne las propuestas para revisión por bloques. Los casos de prueba del MVP se redactarán y revisarán cuando se apruebe una versión estable de la especificación.

This version brings the proposals together for review by section. MVP test cases will be drafted and reviewed once a stable version of the specification is approved.
