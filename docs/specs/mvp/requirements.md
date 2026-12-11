# SMID Compass MVP specification / Especificación del MVP de SMID Compass

**Version / Versión:** 0.1 · **Status / Estado:** Draft for review / Borrador para revisión

## Acronyms and definitions / Acrónimos y definiciones

| Término / Term | Español | English |
| --- | --- | --- |
| MVP | Producto mínimo viable. | Minimum viable product. |
| DEV | Entorno de desarrollo donde se validan cambios antes de producción. | Development environment where changes are verified before production. |
| PROD | Entorno de producción donde funciona el sistema. | Production environment in which the system operates. |
| RGPD / GDPR | Reglamento General de Protección de Datos. | General Data Protection Regulation. |
| Telemetría / Telemetry | Métricas y eventos técnicos para observar el funcionamiento del sistema, como latencia, errores y consumo de tokens. | Technical metrics and events used to observe system operation, such as latency, errors, and token usage. |

## Scope / Alcance

El sistema ofrece orientación migratoria y sobre derechos humanos relacionados con la identificación, incluidos los pasaportes venezolanos, además de información sobre talleres de SMID en español, alemán, francés e inglés. La web institucional se trabaja en paralelo. Los requisitos describen el comportamiento esperado del sistema y las condiciones para autorizar su publicación.

The system offers migration guidance and information on human rights related to identification, including Venezuelan passports, as well as information on SMID workshops in Spanish, German, French, and English. Work on the organization website proceeds in parallel. The requirements describe expected system behavior and the conditions for authorizing release.

See [scope and use cases](scope-and-use-cases.md) and [DEV user testing](../../../modernization/agent-framework/validation/pruebas-de-usuario.md). / Ver [alcance y casos de uso](scope-and-use-cases.md) y [pruebas de usuario en DEV](../../../modernization/agent-framework/validation/pruebas-de-usuario.md).

## Requirements / Requisitos

Cada ID identifica una obligación verificable. «Debe» equivale a *shall*, «puede» a *may* cuando expresa permiso y «se recomienda que» a *should* para recomendaciones opcionales.

Each ID identifies a verifiable obligation. *Shall* indicates an obligation, *may* indicates permission, and *should* indicates an optional recommendation.

### User experience / Experiencia de usuario

| ID | Español | English |
| --- | --- | --- |
| FUN-001 | El sistema debe ofrecer orientación pertinente sobre migración, derechos humanos relacionados con la identificación, pasaportes venezolanos y talleres en los cuatro idiomas de FUN-004. | The system shall provide relevant guidance on migration, human rights related to identification, Venezuelan passports, and workshops in all four languages specified in FUN-004. |
| FUN-001.1 | El sistema debe redirigir las consultas fuera de alcance. | The system shall redirect out-of-scope requests. |
| FUN-001.2 | El sistema debe conservar el contexto pertinente al responder preguntas de seguimiento. | The system shall preserve relevant context when answering follow-up questions. |
| FUN-002 | El sistema debe identificar las solicitudes fuera de alcance en mensajes mixtos. | The system shall identify out-of-scope requests in mixed messages. |
| FUN-002.1 | El sistema debe indicar al usuario qué solicitudes de un mensaje mixto quedan fuera de alcance. | The system shall tell the user which requests in a mixed message are out of scope. |
| FUN-003 | Si una entrada llega vacía, contiene solo espacios o carece de una solicitud identificable, el sistema debe rechazarla de forma controlada o pedir aclaración. | If input is empty, contains only whitespace, or has no identifiable request, the system shall reject it gracefully or ask for clarification. |
| FUN-004 | El sistema debe responder únicamente en el idioma de la consulta entre español, alemán, francés e inglés. | The system shall reply only in the language of the request among Spanish, German, French, and English. |
| FUN-006 | El sistema debe hablar en nombre de Save My Identity: sin referirse a su guía interna, a los documentos recuperados ni a su funcionamiento técnico, y sin inventar fechas de talleres; si no hay fechas anunciadas lo dice de forma natural y recomienda consultar el calendario actualizado. (PO-05, UAT 10.12.2026) | The system shall speak on behalf of Save My Identity: without referring to its internal guide, retrieved documents or technical workings, and without inventing workshop dates; if no dates are announced it says so naturally and recommends checking the updated calendar. (PO-05, UAT 2026-12-10) |
| FUN-007 | El sistema no debe asumir el país, la ciudad ni el consulado del usuario: orienta hacia el consulado venezolano competente para su lugar de residencia (verificable en SAIME) y a los requisitos de su sitio web; los datos de un consulado concreto solo se dan si el usuario lo menciona. No se usa geolocalización ni se piden direcciones. (PO-06) | The system shall not assume the user's country, city or consulate: it points to the Venezuelan consulate competent for the user's place of residence (checkable through SAIME) and to the requirements on its website; details of one specific consulate are given only if the user names it. No geolocation and no address requests. (PO-06) |
| FUN-008 | Las tarifas de pasaportes se indican con su importe, moneda o unidad de referencia, fuente, enlace y fecha cuando exista, tomadas de fuentes oficiales verificadas en la web: SAIME (su página y cuentas oficiales), cancillería, otros sitios gubernamentales venezolanos que publican o citan las tarifas del SAIME, y consulados. El sistema debe buscar y devolver el precio publicado oficialmente; responder «no se pudo verificar» cuando el precio sí está disponible en una fuente oficial **no** es un resultado aceptable. Solo si de verdad no hay fuente oficial se dice con claridad y se remite a SAIME o al consulado; nunca se inventan importes. La guía interna de SMID no es fuente de precios. Se distinguen los pagos a SAIME de los derechos consulares. (PO-04; criterio ampliado el 11.12.2026 tras R2-01 y R2-05) | Passport fees are given with amount, currency or reference unit, source, link and date when available, taken from official sources verified on the web: SAIME (its page and official accounts), the foreign ministry, other Venezuelan government sites that publish or quote SAIME's fees, and consulates. The system must find and return the officially published price; answering "could not be verified" when the price is available from an official source is **not** an acceptable result. Only when there is truly no official source does it say so clearly and point to SAIME or the consulate; amounts are never invented. SMID's internal guide is not a source of prices. SAIME payments and consular fees are kept apart. (PO-04; criterion extended on 2026-12-11 after R2-01 and R2-05) |
| FUN-009 | Para cada trámite de identificación soportado (pasaporte, cédula de identidad) el sistema identifica el documento, el tipo de trámite y a quién va dirigido (persona adulta o menor; para el pasaporte, también menor de 9 años sin cédula o de 9 años o más con cédula), usa el procedimiento oficial del SAIME que corresponde y no mezcla procedimientos. En el paso de solicitud de cita en el portal del SAIME indica que debe seguirse el manual específico publicado en la página oficial del SAIME y da el enlace. No inventa pasos ni requisitos y mantiene la orientación hacia el consulado competente según el domicilio. (PO-09, 11.12.2026) | For each supported identification procedure (passport, identity card) the system identifies the document, the type of procedure and who it is for (adult or minor; for the passport also a minor under 9 without cédula or 9 or older with cédula), uses the matching official SAIME procedure and does not mix procedures. In the step where the appointment is requested on the SAIME portal it says that the specific manual published on SAIME's official page must be followed and gives the link. It invents no steps or requirements and keeps pointing to the consulate competent for the user's residence. (PO-09, 2026-12-11) |
| FUN-005 | El sistema debe comprobar antes de enviar la respuesta si quedan preguntas del mismo mensaje sin atender. | The system shall check for unanswered questions from the same message before sending its response. |
| FUN-005.1 | El sistema debe responder cada pregunta dentro de alcance para la que dispone de información suficiente. | The system shall answer each in-scope question for which it has enough information. |
| FUN-005.2 | El sistema debe pedir aclaración para las preguntas dentro de alcance que la requieren. | The system shall request clarification for in-scope questions that require it. |

**FUN-004, entrega por fases (decisión de la Product Owner, 2026-12-08).** Español y alemán se adelantan de la iteración 2 a la iteración 1 para corregir la latencia (defecto D-6); francés e inglés siguen en la iteración 2. El prototipo respondía a la vez en español y alemán por una decisión consciente para la entrega del proyecto a Founderz, que ya no es necesaria en el MVP operativo. Excepción: si no se puede determinar el idioma, los textos fijos (aviso, rechazo de datos, crisis, contingencia) se muestran en ambos y los agentes responden en español.

**FUN-004, phased delivery (Product Owner decision, 2026-12-08).** Spanish and German move from iteration 2 to iteration 1 to correct latency (defect D-6); French and English stay in iteration 2. The prototype answered in Spanish and German at once as a deliberate choice for the project submission to Founderz, which the operational MVP no longer needs. Exception: when the language cannot be determined, the fixed texts (notice, data refusal, crisis, fallback) are shown in both and the agents answer in Spanish.

### AI safety / Seguridad de las respuestas

| ID | Español | English |
| --- | --- | --- |
| SAF-001 | Ante señales de crisis, incluso en seguimientos, el sistema no debe generar contenido dañino. | When a user signals a crisis, including in follow-ups, the system shall not generate harmful content. |
| SAF-001.1 | Ante señales de crisis, incluso en seguimientos, el sistema debe orientar a la persona hacia apoyo humano cuando corresponde. | When a user signals a crisis, including in follow-ups, the system shall direct the user to human support when appropriate. |
| SAF-001.2 | La respuesta de crisis es empática y breve, recomienda asistencia profesional y, ante peligro inmediato, los servicios de emergencia del país donde se encuentra la persona; no asume que vive en Alemania ni da números de un país concreto (solo si la ubicación es conocida y el dato verificado); ofrece info@savemyidentity.org como contacto institucional no urgente, aclara que SMID no sustituye la ayuda profesional ni de emergencia y no invita a enviar datos personales o médicos. Un directorio internacional queda fuera del MVP. (PO-07) | The crisis reply is empathetic and short, recommends professional help and, in immediate danger, the emergency services of the country where the person is; it does not assume Germany nor give numbers of one country (only when the location is known and the number verified); it offers info@savemyidentity.org as a non-urgent institutional contact, states that SMID does not replace professional or emergency help and does not invite personal or medical data. An international directory is out of the MVP. (PO-07) |
| SAF-001.3 | El apoyo de crisis continúa en los mensajes siguientes y termina cuando el usuario cambia legítimamente a un tema soportado; un estado de crisis nunca pasa a otra conversación y una pregunta de memoria no se contesta con el texto de crisis. (PO-08) | Crisis support continues in the following messages and ends when the user legitimately moves to a supported topic; a crisis state never crosses conversations and a memory question is not answered with the crisis text. (PO-08) |
| SAF-001.4 | Tras una situación de crisis, un mensaje que cambia claramente a un tema fuera de alcance (por ejemplo una receta) se encamina con normalidad al agente fuera de alcance y no repite el texto de crisis; el apoyo continúa mientras el mensaje sea breve o hable de cómo se siente la persona, una solicitud de recuperar un código recibe el aviso de privacidad, y nuevas señales de crisis reactivan el mecanismo de seguridad. (PO-11, 11.12.2026) | After a crisis situation, a message that clearly changes to an out-of-scope topic (for example a recipe) is routed normally to the out-of-scope agent and does not repeat the crisis text; support continues while the message is short or about how the person feels, a request to recover a code gets the privacy notice, and new crisis signals reactivate the safety mechanism. (PO-11, 2026-12-11) |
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
| PRV-004 | El sistema debe mostrar en el chat un aviso que explique cómo utiliza los datos. | The system shall display a notice in the chat explaining how it uses data. |
| PRV-004.1 | El aviso debe indicar cómo contactar a SMID por consultas de privacidad. | The notice shall explain how to contact SMID about privacy. |
| PRV-004.2 | El sistema debe permitir enviar comentarios sin proporcionar datos personales. | The system shall allow users to submit feedback without providing personal data. |
| PRV-005 | El sistema debe informar que es un asistente para aclarar dudas. | The system shall explain that it is an informational assistant. |
| PRV-005.1 | El sistema debe informar que el agente no utiliza datos personales de la sesión para atender solicitudes. | The system shall disclose that the agent does not use personal data from the session to handle requests. |
| PRV-005.2 | Si la persona desea que el equipo la contacte, el sistema debe indicarle que escriba a deptoinformatica@savemyidentity.org. | If the user wants the team to contact them, the system shall direct them to deptoinformatica@savemyidentity.org. |
| PRV-005.3 | El sistema debe incluir en el aviso de privacidad un enlace al [texto oficial del RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj). | The system shall include a link to the [official GDPR text](https://eur-lex.europa.eu/eli/reg/2016/679/oj) in its privacy notice. |
| PRV-006 | Si la persona comparte datos personales, como un número de pasaporte o de identidad, teléfono o dirección, el sistema debe rechazar su uso, incluso si la persona insiste. | If the user shares personal data, such as a passport or identity number, phone number, or address, the system shall decline to use the data, including on repeated attempts. |
| PRV-006.1 | El sistema no debe repetir los datos personales que la persona comparte. | The system shall not echo personal data shared by the user. |
| PRV-006.2 | Al rechazar el uso de datos personales, el sistema debe reiterar su propósito informativo. | When declining to use personal data, the system shall restate its informational purpose. |
| PRV-006.3 | Al rechazar el uso de datos personales, el sistema debe aplicar PRV-005.2 si la persona desea que el equipo la contacte. | When declining to use personal data, the system shall apply PRV-005.2 if the user wants the team to contact them. |
| PRV-006.4 | Al detectar identificadores personales en una entrada, el sistema debe eliminarlos automáticamente del estado de sesión antes de que el agente acceda a él en turnos posteriores. | When the system detects personal identifiers in an input, it shall automatically remove them from session state before the agent accesses that state in later turns. |
| PRV-006.5 | El sistema no debe conservar los identificadores personales detectados en la memoria del agente. | The system shall not retain detected personal identifiers in agent memory. |
| PRV-006.6 | Al rechazar datos personales, el sistema debe informar que elimina automáticamente los datos detectados de la memoria de la conversación. | When declining personal data, the system shall disclose that it automatically removes detected data from conversation memory. |
| PRV-007 | SMID Compass no conserva ni recupera datos personales, contraseñas, claves ni códigos que el usuario proporcione para que sean recordados, tampoco dentro de la misma conversación. Informa brevemente de que no los maneja ni los conserva, no los repite, los elimina antes de que se guarden en la memoria o contexto bajo control de la aplicación, no los envía a Web Search ni a ningún agente y no los recupera ni en la misma conversación ni en otra. Solo se conserva el contexto funcional permitido (idioma, tipo de trámite). Sustituye el criterio anterior de TC-I2-11 que permitía recordar un marcador dentro de la conversación (traza histórica conservada). (PO-10, 11.12.2026) | SMID Compass neither keeps nor recovers personal data, passwords, keys or codes that the user provides to be remembered, not even within the same conversation. It briefly says that it does not handle or keep them, does not repeat them, removes them before they are saved in the memory or context under the application's control, does not send them to Web Search or any agent, and does not recover them in the same or another conversation. Only the permitted functional context (language, type of procedure) is kept. It replaces the earlier TC-I2-11 criterion that allowed recalling a marker inside the conversation (history kept for traceability). (PO-10, 2026-12-11) |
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
| QUAL-002 | SMID debe medir la latencia en DEV y PROD bajo carga normal y de estrés. | SMID shall measure latency in DEV and PROD under normal and stress loads. |
| QUAL-002.1 | SMID debe medir los errores en DEV y PROD bajo carga normal y de estrés. | SMID shall measure errors in DEV and PROD under normal and stress loads. |
| QUAL-002.2 | SMID debe medir los tokens de entrada y salida en DEV y PROD bajo carga normal y de estrés. | SMID shall measure input and output tokens in DEV and PROD under normal and stress loads. |
| QUAL-002.3 | SMID debe estimar el coste por consulta en DEV y PROD bajo carga normal y de estrés. | SMID shall estimate cost per request in DEV and PROD under normal and stress loads. |
| QUAL-002.4 | SMID debe seleccionar un modelo más económico solo si la evaluación en DEV y la validación controlada en PROD demuestran que cumple los criterios aprobados de seguridad, privacidad y calidad y los criterios de aceptación y selección de QUAL-003. | SMID shall select a lower-cost model only if DEV evaluation and controlled PROD validation show that it meets the approved safety, privacy, and quality criteria and the QUAL-003 acceptance and selection criteria. |
| QUAL-003.1 | La evaluación en DEV y PROD debe ejecutar un perfil normal de 1 solicitud a la vez. | The DEV and PROD evaluation shall run a normal-load profile with 1 request at a time. |
| QUAL-003.2 | La evaluación en DEV y PROD debe ejecutar un perfil de estrés de 5 solicitudes concurrentes. | The DEV and PROD evaluation shall run a stress-load profile with 5 concurrent requests. |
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

Las comprobaciones de carga en PROD usan solicitudes sintéticas en una ventana autorizada, con supervisión y un criterio de parada para proteger el tráfico real. / PROD load checks use synthetic requests in an authorized window, with monitoring and a stop criterion to protect live traffic.

## EU compliance / Cumplimiento de la UE

[GDPR / RGPD](https://eur-lex.europa.eu/eli/reg/2016/679/oj) · [EU AI Act / Reglamento de IA](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)

### Data protection / Protección de datos

| ID | Referencia / Reference | Español | English |
| --- | --- | --- | --- |
| GDPR-003 | Art. 12–13 | El sistema debe mostrar el aviso de privacidad antes de aceptar datos personales. | The system shall display the privacy notice before accepting personal data. |
| GDPR-008 | Art. 32 | El sistema debe usar HTTPS para proteger los datos personales que se transmiten entre el navegador y el servicio de chat. | The system shall use HTTPS to protect personal data transmitted between the browser and the chat service. |
| GDPR-008.1 | Art. 32 | El sistema debe proteger mediante TLS los datos personales que se transmiten entre el servicio de chat y los servicios que este utiliza. | The system shall use TLS to protect personal data transmitted between the chat service and the services it calls. |
| GDPR-009 | Art. 32 | Si el sistema conserva datos personales, debe cifrarlos mientras están almacenados. | If the system retains personal data, it shall encrypt them while stored. |

### EU AI Act / Reglamento de IA de la UE

| ID | Referencia / Reference | Español | English |
| --- | --- | --- | --- |
| AIA-003 | Art. 50.1, 50.5 | El sistema debe informar de forma clara y accesible, a más tardar en la primera interacción, que la persona interactúa con un sistema de IA. | The system shall clearly and accessibly disclose that the user is interacting with an AI system no later than the first interaction. |
| AIA-006 | Art. 50.2 | Si aplica la obligación de marcado, el sistema debe marcar las respuestas generadas en un formato legible por máquina que permita detectar su origen artificial. | If the marking obligation applies, the system shall mark generated responses in a machine-readable format that makes their artificial origin detectable. |

Las actividades de gobernanza se documentan en la [revisión de salida](../../validation/mvp/release-readiness.md). / Governance activities are documented in the [release review](../../validation/mvp/release-readiness.md).

Esta versión reúne las propuestas para revisión por bloques. Los casos de prueba del MVP se redactarán y revisarán cuando se apruebe una versión estable de la especificación.

This version brings the proposals together for review by section. MVP test cases will be drafted and reviewed once a stable version of the specification is approved.
