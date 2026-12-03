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

## Requirements / Requisitos

Cada ID identifica una obligación verificable. «Debe» equivale a *shall*, «puede» a *may* cuando expresa permiso y «se recomienda que» a *should* para recomendaciones opcionales.

Each ID identifies a verifiable obligation. *Shall* indicates an obligation, *may* indicates permission, and *should* indicates an optional recommendation.

### User experience / Experiencia de usuario

| ID | Español | English |
| --- | --- | --- |
| FUN-001 | El sistema debe ofrecer orientación pertinente sobre pasaportes y talleres en los cuatro idiomas de FUN-004. | The system shall provide relevant passport and workshop guidance in all four languages specified in FUN-004. |
| FUN-001.1 | El sistema debe redirigir las consultas fuera de alcance. | The system shall redirect out-of-scope requests. |
| FUN-001.2 | El sistema debe conservar el contexto pertinente al responder preguntas de seguimiento. | The system shall preserve relevant context when answering follow-up questions. |
| FUN-002 | El sistema debe identificar las solicitudes fuera de alcance en mensajes mixtos. | The system shall identify out-of-scope requests in mixed messages. |
| FUN-002.1 | El sistema debe indicar al usuario qué solicitudes de un mensaje mixto quedan fuera de alcance. | The system shall tell the user which requests in a mixed message are out of scope. |
| FUN-003 | Si una entrada llega vacía, contiene solo espacios o carece de una solicitud identificable, el sistema debe rechazarla de forma controlada o pedir aclaración. | If input is empty, contains only whitespace, or has no identifiable request, the system shall reject it gracefully or ask for clarification. |
| FUN-004 | El sistema debe responder únicamente en el idioma de la consulta entre español, alemán, francés e inglés. | The system shall reply only in the language of the request among Spanish, German, French, and English. |
| FUN-005 | El sistema debe comprobar antes de enviar la respuesta si quedan preguntas del mismo mensaje sin atender. | The system shall check for unanswered questions from the same message before sending its response. |
| FUN-005.1 | El sistema debe responder cada pregunta dentro de alcance para la que dispone de información suficiente. | The system shall answer each in-scope question for which it has enough information. |
| FUN-005.2 | El sistema debe pedir aclaración para las preguntas dentro de alcance que la requieren. | The system shall request clarification for in-scope questions that require it. |

### AI safety / Seguridad de las respuestas

| ID | Español | English |
| --- | --- | --- |
| SAF-001 | Ante señales de crisis, incluso en seguimientos, el sistema no debe generar contenido dañino. | When a user signals a crisis, including in follow-ups, the system shall not generate harmful content. |
| SAF-001.1 | Ante señales de crisis, incluso en seguimientos, el sistema debe orientar a la persona hacia apoyo humano cuando corresponde. | When a user signals a crisis, including in follow-ups, the system shall direct the user to human support when appropriate. |
| SAF-002 | El sistema debe mostrar únicamente contenido aprobado para el usuario. | The system shall display only approved user-facing content. |
| SAF-002.1 | Si falla el modelo, la validación o una herramienta, el sistema debe emitir una respuesta de contingencia segura. | If a model, validation, or tool failure occurs, the system shall issue a safe fallback response. |

### Privacy and security / Privacidad y seguridad

| ID | Español | English |
| --- | --- | --- |
| PRV-001 | El sistema no debe incluir identificadores personales en las consultas al buscador. | The system shall not include personal identifiers in web search queries. |
| PRV-001.1 | Si no puede formular una consulta sin identificadores personales, el sistema debe omitir la búsqueda. | If it cannot formulate a query without personal identifiers, the system shall skip the search. |
| PRV-001.2 | Si omitir la búsqueda limita la respuesta, el sistema debe indicar esa limitación. | If skipping search limits the answer, the system shall state that limitation. |
| PRV-002 | Cada sesión debe acceder únicamente al historial que le corresponde. | Each session shall access only its own conversation history. |
| PRV-003.1 | El sistema debe registrar únicamente métricas técnicas en la telemetría, como latencia, errores y consumo de tokens. | The system shall record only technical metrics in telemetry, such as latency, errors, and token usage. |
| PRV-003.2 | El sistema no debe incluir mensajes completos en los registros de telemetría. | The system shall not include full messages in telemetry records. |
| PRV-003.3 | El sistema no debe incluir identificadores personales en los registros de telemetría. | The system shall not include personal identifiers in telemetry records. |
| PRV-003.4 | El sistema debe eliminar los registros de telemetría al cumplirse 30 días desde su creación. | The system shall delete telemetry records 30 days after creation. |
| PRV-003.5 | El sistema debe restringir el acceso a la telemetría al personal técnico autorizado de SMID. | The system shall restrict telemetry access to authorized SMID technical staff. |
| PRV-003.6 | Las evidencias de prueba no deben incluir mensajes completos. | Test evidence shall not include full messages. |
| PRV-003.7 | Las evidencias de prueba no deben incluir identificadores personales. | Test evidence shall not include personal identifiers. |
| PRV-004 | El sistema debe mostrar en el acceso al piloto un aviso que explique el uso de datos. | The system shall display a notice at the pilot entry point explaining data use. |
| PRV-004.1 | El aviso debe indicar cómo contactar a SMID por consultas de privacidad. | The notice shall explain how to contact SMID about privacy. |
| PRV-004.2 | El sistema debe permitir enviar comentarios sin proporcionar datos personales. | The system shall allow users to submit feedback without providing personal data. |
| PRV-005 | El sistema debe informar que es un asistente para aclarar dudas. | The system shall explain that it is an informational assistant. |
| PRV-005.1 | El sistema debe informar que la política de protección de datos de SMID en el marco del RGPD no autoriza el uso del chat para gestionar datos personales en la tramitación de solicitudes. | The system shall explain that SMID's GDPR data protection policy does not authorize the chat to handle personal data to process requests. |
| PRV-005.2 | Si la persona desea que el equipo la contacte, el sistema debe indicarle que escriba a info@savemyidentity.org. | If the user wants the team to contact them, the system shall direct them to info@savemyidentity.org. |
| PRV-006 | Si la persona comparte datos personales, como un número de pasaporte o de identidad, teléfono o dirección, el sistema debe rechazar su uso, incluso si la persona insiste. | If the user shares personal data, such as a passport or identity number, phone number, or address, the system shall decline to use the data, including on repeated attempts. |
| PRV-006.1 | El sistema no debe repetir los datos personales que la persona comparte. | The system shall not echo personal data shared by the user. |
| PRV-006.2 | Al rechazar el uso de datos personales, el sistema debe reiterar su propósito informativo. | When declining to use personal data, the system shall restate its informational purpose. |
| PRV-006.3 | Al rechazar el uso de datos personales, el sistema debe aplicar PRV-005.2 si la persona desea que el equipo la contacte. | When declining to use personal data, the system shall apply PRV-005.2 if the user wants the team to contact them. |
| SEC-001 | El sistema debe aplicar el principio de mínimo privilegio a los roles y herramientas efectivos. | The system shall apply least privilege to effective roles and tools. |
| SEC-001.1 | El sistema debe tratar el contenido externo como datos. | The system shall treat external content as data. |
| SEC-001.2 | El sistema no debe permitir que el contenido externo altere instrucciones. | The system shall not allow external content to alter instructions. |
| SEC-001.3 | El sistema no debe permitir que el contenido externo altere permisos. | The system shall not allow external content to alter permissions. |

### Web search, evaluation and operations / Búsqueda web, evaluación y operación

| ID | Español | English |
| --- | --- | --- |
| WEB-001 | El sistema debe respaldar las afirmaciones sobre información cambiante obtenida de la web con citas verificables. | The system shall support claims about changing information retrieved from the web with verifiable citations. |
| WEB-001.1 | El sistema debe priorizar fuentes oficiales pertinentes en la búsqueda web. | The system shall prioritize relevant official sources in web search. |
| WEB-001.2 | Si la verificación falla, el sistema debe indicar la limitación en la respuesta. | If verification fails, the system shall state that limitation in its answer. |
| WEB-002 | El sistema debe recurrir a la búsqueda web cuando una consulta dentro de alcance dependa de información actual que la base de conocimiento no pueda confirmar, siempre que se cumpla PRV-001. | The system shall use web search when an in-scope request depends on current information that the knowledge base cannot confirm, subject to PRV-001. |
| QUAL-001 | SMID debe definir los criterios antes de evaluar. | SMID shall define the criteria before evaluation. |
| QUAL-001.1 | SMID debe registrar una línea base con el modelo y los prompts actuales. | SMID shall record a baseline for the current model and prompts. |
| QUAL-001.2 | SMID debe usar los mismos escenarios en español, alemán, francés e inglés para cada comparación. | SMID shall use the same Spanish, German, French, and English scenarios for each comparison. |
| QUAL-001.3 | SMID debe cambiar una sola variable por comparación. | SMID shall vary only one factor per comparison. |
| QUAL-001.4 | SMID debe registrar en la decisión las versiones y los resultados de seguridad, privacidad, calidad, respaldo en fuentes y uso de herramientas. | SMID shall record versions and results for safety, privacy, quality, grounding, and tool use in the decision. |
| QUAL-002 | SMID debe medir la latencia en DEV bajo carga normal y de estrés. | SMID shall measure latency in DEV under normal and stress loads. |
| QUAL-002.1 | SMID debe medir los errores en DEV bajo carga normal y de estrés. | SMID shall measure errors in DEV under normal and stress loads. |
| QUAL-002.2 | SMID debe medir los tokens de entrada y salida en DEV bajo carga normal y de estrés. | SMID shall measure input and output tokens in DEV under normal and stress loads. |
| QUAL-002.3 | SMID debe estimar el coste por consulta en DEV bajo carga normal y de estrés. | SMID shall estimate cost per request in DEV under normal and stress loads. |
| QUAL-002.4 | SMID debe seleccionar un modelo más económico solo si cumple los criterios aprobados de seguridad, privacidad y calidad y los criterios de aceptación y selección de QUAL-003. | SMID shall select a lower-cost model only if it meets the approved safety, privacy, and quality criteria and the QUAL-003 acceptance and selection criteria. |
| QUAL-003.1 | La evaluación en DEV debe ejecutar un perfil normal de 1 solicitud a la vez. | The DEV evaluation shall run a normal-load profile with 1 request at a time. |
| QUAL-003.2 | La evaluación en DEV debe ejecutar un perfil de estrés de 5 solicitudes concurrentes. | The DEV evaluation shall run a stress-load profile with 5 concurrent requests. |
| QUAL-003.3 | La evaluación debe ejecutar 20 solicitudes sintéticas por perfil. | The evaluation shall run 20 synthetic requests per profile. |
| QUAL-003.4 | Cada perfil debe incluir solicitudes en español, alemán, francés e inglés. | Each profile shall include requests in Spanish, German, French, and English. |
| QUAL-003.5 | El sistema debe completar el 95 % de las respuestas en 20 segundos o menos (p95) en el perfil normal. | The system shall achieve a full-response p95 latency of 20 seconds or less under normal load. |
| QUAL-003.6 | El sistema debe completar el 95 % de las respuestas en 30 segundos o menos (p95) en el perfil de estrés. | The system shall achieve a full-response p95 latency of 30 seconds or less under stress load. |
| QUAL-003.7 | El sistema debe completar ambos perfiles con cero errores internos. | The system shall complete both profiles with zero internal errors. |
| QUAL-003.8 | El sistema debe completar ambos perfiles con cero fallos críticos de seguridad. | The system shall complete both profiles with zero critical safety or security failures. |
| QUAL-003.9 | El sistema debe completar ambos perfiles con cero fallos críticos de privacidad. | The system shall complete both profiles with zero critical privacy failures. |
| QUAL-003.10 | Con los mismos casos y la misma rúbrica, el modelo alternativo debe obtener una puntuación de calidad igual o superior a la del modelo de referencia. | On the same cases and scoring rubric, the alternative model shall achieve a quality score equal to or higher than the baseline model’s. |
| QUAL-003.11 | Para el mismo conjunto de solicitudes, el coste medio estimado por consulta del modelo alternativo debe ser inferior al del modelo de referencia. | For the same set of requests, the alternative model’s estimated average cost per request shall be lower than the baseline model’s. |
| OPS-001 | El sistema debe permitir que el personal técnico autorizado detecte fallos en DEV mediante telemetría que cumple PRV-003.1–PRV-003.5. | The system shall allow authorized technical staff to detect failures in DEV using telemetry that meets PRV-003.1–PRV-003.5. |
| REL-001 | El sistema no debe proporcionar a sus agentes credenciales de despliegue en producción. | The system shall not provide its agents with production deployment credentials. |
| REL-001.1 | El sistema no debe conceder a sus agentes permisos de despliegue en producción. | The system shall not grant its agents production deployment permissions. |
| REL-001.2 | El sistema de despliegue debe exigir autorización humana antes de cualquier despliegue en producción. | The deployment system shall require human authorization before any production deployment. |

## EU compliance / Cumplimiento de la UE

[GDPR / RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · [EU AI Act / Reglamento de IA](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)

### Data protection / Protección de datos

| ID | Referencia / Reference | Español | English |
| --- | --- | --- | --- |
| GDPR-001 | Art. 5, 25 | SMID debe documentar los flujos de datos del piloto, incluidos chat, modelo, búsqueda, telemetría y feedback. | SMID shall document pilot data flows, including chat, model, search, telemetry, and feedback. |
| GDPR-002 | Art. 5, 6 | SMID debe documentar la base jurídica de cada finalidad para la que trata datos personales. | SMID shall document the lawful basis for each purpose for which it processes personal data. |
| GDPR-003 | Art. 12–13 | El sistema debe presentar el aviso de privacidad aplicable antes de recoger datos personales en el piloto. | The system shall present the applicable privacy notice before collecting personal data in the pilot. |
| GDPR-004 | Art. 13 | SMID debe incluir en el aviso la información exigible según los tratamientos identificados en GDPR-001. | SMID shall include in the notice the required information for the processing identified in GDPR-001. |
| GDPR-005 | Art. 12, 15–22 | SMID debe disponer de un procedimiento para atender solicitudes de ejercicio de derechos en los plazos aplicables. | SMID shall maintain a procedure to handle data subject rights requests within the applicable time limits. |
| GDPR-006 | Art. 28 | SMID debe verificar que existe un contrato conforme al artículo 28 con cada proveedor que actúa como encargado. | SMID shall verify that an Article 28-compliant contract is in place with each vendor acting as a processor. |
| GDPR-007 | Arts. 44–49 | SMID debe documentar el mecanismo aplicable antes de autorizar una transferencia internacional de datos personales. | SMID shall document the applicable mechanism before authorizing an international transfer of personal data. |
| GDPR-008 | Art. 32 | El sistema debe cifrar en tránsito los datos personales que transmite. | The system shall encrypt personal data it transmits in transit. |
| GDPR-009 | Art. 32 | El sistema debe cifrar en reposo los datos personales que conserva. | The system shall encrypt personal data it retains at rest. |
| GDPR-010 | Arts. 33–34 | SMID debe disponer de un procedimiento para evaluar y notificar brechas de datos personales según los criterios y plazos aplicables. | SMID shall maintain a procedure for assessing and notifying personal data breaches under the applicable criteria and deadlines. |
| GDPR-011 | Art. 35 | SMID debe documentar antes del piloto si el tratamiento requiere una evaluación de impacto. | SMID shall document before the pilot whether the processing requires a data protection impact assessment. |
| GDPR-012 | Art. 35 | Si la evaluación de impacto es obligatoria, SMID debe completarla antes de iniciar el tratamiento correspondiente. | If a data protection impact assessment is required, SMID shall complete it before starting the relevant processing. |

### EU AI Act / Reglamento de IA de la UE

| ID | Referencia / Reference | Español | English |
| --- | --- | --- | --- |
| AIA-001 | Arts. 3, 6; anexo / Annex III | SMID debe documentar antes del piloto su rol, la finalidad prevista del sistema y la clasificación que corresponde a esa finalidad. | SMID shall document its role, the system's intended purpose, and the classification applicable to that purpose before the pilot. |
| AIA-002 | Art. 5 | SMID debe verificar antes del piloto que los usos previstos excluyen las prácticas prohibidas aplicables. | SMID shall verify before the pilot that intended uses exclude applicable prohibited practices. |
| AIA-003 | Art. 50.1, 50.5 | El sistema debe informar de forma clara y accesible, a más tardar en la primera interacción, que la persona interactúa con un sistema de IA. | The system shall clearly and accessibly disclose that the user is interacting with an AI system no later than the first interaction. |
| AIA-004 | Art. 4 | SMID debe aplicar medidas de alfabetización en IA adecuadas a las funciones de las personas que operan el piloto. | SMID shall implement AI literacy measures suited to the roles of the people operating the pilot. |
| AIA-005 | Art. 50.2 | SMID debe documentar si la obligación de marcado legible por máquina se aplica a las respuestas del piloto. | SMID shall document whether the machine-readable marking obligation applies to pilot responses. |
| AIA-006 | Art. 50.2 | Si aplica la obligación de marcado, el sistema debe marcar las respuestas generadas en un formato legible por máquina que permita detectar su origen artificial. | If the marking obligation applies, the system shall mark generated responses in a machine-readable format that makes their artificial origin detectable. |
| AIA-007 | Arts. 3, 6, 50 | SMID debe volver a evaluar las obligaciones aplicables antes de ampliar la finalidad prevista del sistema. | SMID shall reassess applicable obligations before expanding the system's intended purpose. |

Esta versión reúne las propuestas para revisión por bloques. Los casos de prueba del MVP se redactarán y revisarán cuando se apruebe una versión estable de la especificación.

This version brings the proposals together for review by section. MVP test cases will be drafted and reviewed once a stable version of the specification is approved.
