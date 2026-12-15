# DEV web pilot / Piloto web DEV

Status / Estado: **GO for the technical DEV pilot / GO tecnico para el piloto DEV**, 15.12.2026. The four integration checks remain the accepted baseline; assembly UI verification is recorded separately below. This is not UAT or a broader release acceptance. La integracion aprobada se mantiene; la verificacion visual de Asamblea se documenta por separado. No es UAT ni aceptacion general de release.

## Approved scope / Alcance aprobado

PO approved direct access without HTTP Basic, passwords or Microsoft accounts, the minimal DEV RBAC extension, and rebuilding only the web image. This supersedes the earlier requirement for restricted member credentials and is a temporary exception to the Foundry Publish architecture. El acceso directo sin credenciales y la ampliacion RBAC DEV estan aprobados expresamente; sustituyen el requisito anterior. No agent code, prompts, versions, framework, PROD, DNS, certificates or Linktree changed.

## Runtime / Ejecucion

- URL: https://compass-dev.savemyidentity.org
- Web image / imagen web: `smidcompassdeva5bc33.azurecr.io/smid-compass-chat:pilot-v3`.
- Digest: `sha256:57e7a80157f125d28bae06277fac5a890d6689f5fef80123850a97dd96b88277`.
- ACR Task `dt1k`: Succeeded. This rebuild contains only the requested UI and static assets; the backend and its controls are unchanged from pilot-v2. No local Docker images used; no Agent Framework image changed.
- Revision / revision: `smid-compass-chat-dev--pilot-v3`. Healthy, Provisioned, RunningAtMaxScale.
- Resources unchanged / recursos iguales: 0.25 vCPU, 0.5 GiB; min/max replicas 1/1; ingress port 8080. Existing HTTPS certificate and domain unchanged.
- System Managed Identity: `c6dbe979-19b9-41b9-9ec4-6771a83b27d3`; registry pull uses this identity and `AcrPull`, without ACR administrator credentials.

## Access, isolation and privacy / Acceso, aislamiento y privacidad

Open the URL directly. No username, password or Microsoft account. Do not publish to Linktree yet. Abrir directamente el enlace, sin credenciales. No publicar todavia en Linktree.

Each browser cookie jar receives a random signed owner identifier. The server derives a separate Foundry delegated user identity with HMAC; the browser cannot choose another identity or send session IDs in the request body. Each new conversation explicitly creates a session on v42. Turns send that session ID and previous response ID; the adapter rejects responses reporting another version. A separate browser profile or private window is required for separate people on a shared device. New conversation resets session references but preserves browser identity and quotas. It does not delete old Foundry state.

Cada navegador tiene identificador aleatorio firmado y una identidad delegada distinta en Foundry. En equipos compartidos, usar perfiles o ventanas privadas separados. Nueva conversacion no borra el estado anterior en Foundry. No introducir datos personales. La version se fija expresamente en 42 y cualquier respuesta de otra version se rechaza.

Cookies are Secure, HttpOnly, SameSite Strict, with a four-hour session lifetime. POST requires the exact site Origin; chat accepts JSON and at most 4000 input characters, with a 16000-byte request ceiling. Chat messages remain in React memory; the web app stores no message or answer content. Existing Foundry storage and agent telemetry policies remain unchanged.

Access logging and Python logging are disabled; no web telemetry exporter is configured. SQLite stores only quota counts, time buckets and opaque identifiers; no IP addresses, prompts or answers. Browser identity/session references are in signed cookies. The old `member-hashes` secret is unused by pilot-v2 and pilot-v3 and retained only for old-revision rollback; it is not referenced by the new revision. Earlier credential files are obsolete and must not be distributed. No data-deletion claim is made.

## Abuse and consumption controls / Limites de abuso y consumo

Single worker and one replica are required for these controls:

| Limit / Limite | Value / Valor |
|---|---|
| Concurrent Foundry requests / Peticiones simultaneas | 2 globally; 1 per browser identity |
| Global request quotas / Cuotas globales | 6/minute, 60/hour, 300/day |
| Browser request quotas / Cuotas por navegador | 3/minute, 30/day |
| New session attempts / Intentos de sesion nueva | 100/day globally |
| Busy or quota exceeded / Ocupado o cuota agotada | HTTP 429 with Retry-After |

Counters use atomic SQLite transactions at `/tmp/smid-pilot-limits.sqlite`; failed upstream attempts consume quota too. New-conversation requests preserve identity and cannot reset quotas. Fixed UTC time buckets are used, so bursts can straddle boundaries. Cookie clearing bypasses browser quotas but not global quotas. Counters survive worker restarts while the replica filesystem survives, and reset on replica replacement/redeployment. These are pilot usage limits, not an absolute Azure billing cap or bot-proof identity verification. They were reviewed in code; no extra abuse test campaign was executed.

Las cuotas globales siguen aplicando aunque se borren las cookies. Las cuotas se reinician al sustituir la replica; no constituyen un tope economico absoluto. Mantener una sola replica. No se ejecutaron campanas adicionales.

## RBAC extension / Ampliacion RBAC

Existing role `SMID DEV internal pilot chat`, ID `d1f99e43-6b4f-486f-9a8d-0f820fdd359c`, retains its single assignment to the web Managed Identity at:

`/subscriptions/a5bc333b-cd24-4c66-95e0-18013949c94f/resourceGroups/rg-smid-compass-dev/providers/Microsoft.CognitiveServices/accounts/smid-compass-dev-a5bc33/projects/smid-compass`

Only two DataActions were added:

- `Microsoft.CognitiveServices/accounts/AIServices/agents/write`: explicitly required by the observed HTTP 403 for creating a v42 session.
- `Microsoft.CognitiveServices/accounts/AIServices/endpoints/interact/action`: documented permission for endpoint Responses interaction.

No new assignments, wildcard, ARM management actions, Owner, Contributor or Foundry User grants. Exact current definition: [role.json](role.json). The PO explicitly accepted the temporary risk: agent write can also create/update agents and versions within DEV; it is not session-only. The adapter does not invoke those operations. [Official Microsoft permission reference](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-permissions).

La PO acepta temporalmente el riesgo de escritura de agentes en este proyecto DEV. La aplicacion no modifica agentes. Revision y posible reduccion obligatorias en enero.

## Approved verification / Verificacion aprobada

| Case / Caso | Result / Resultado |
|---|---|
| Direct access without credentials / Acceso sin credenciales | PASS: both browsers and JS bundle 200, no authentication challenge |
| Agent response / Respuesta | PASS: nonempty response reporting version 42 |
| Session isolation / Aislamiento | PASS: distinct session IDs and owners; no cross-session synthetic marker |
| Content-free logs / Logs sin contenido | PASS: query succeeded, zero synthetic-content matches in the last 300 console log lines |

Only four cases run through the existing runner: `tests/mvp/run_mvp_tests.py --target pilot`. TC-WEB-02 is historical. Synthetic data only. Results: [run-pilot.json](../../docs/validation/mvp/testing/iteration-1/evidence/run-pilot.json). The earlier restricted pilot NO-GO is archived in [run-pilot-v1.json](../../docs/validation/mvp/testing/iteration-1/evidence/run-pilot-v1.json).

No UAT, agent regression campaign or full unit-suite repeat. The local msgspec DLL issue is documented separately in [MSGSPEC-LOCAL-BLOCKER.md](MSGSPEC-LOCAL-BLOCKER.md), and does not explain the Foundry 403. No se repitio la suite unitaria completa por instruccion expresa de la PO.

## Rollback and Terraform / Reversion y Terraform

Previous functional revision `pilot-v2` is retained. [rollback.ps1](rollback.ps1) now defaults to restoring its exact template/image and port 8080 in a new revision, preserving domain/certificate and current secrets. Optionally select Hello World `o8wcwk5` to withdraw the chat. It has not been executed. It does not remove identity, roles, secrets or Foundry conversations.

La reversion por defecto restaura el piloto funcional v2; Hello World sigue disponible como retirada opcional del chat. No se ha ejecutado. Para retirar los dos permisos RBAC anadidos, eliminarlos de DataActions en una copia de la definicion actual y ejecutar `az role definition update`, tras la decision correspondiente.

Reconcile before the next Terraform apply: system identity; ACR system-identity registry entry; AcrPull; project custom role assignment and its two added DataActions; session-secret reference; current pilot-v3 image digest/revision suffix and prior removal of MEMBER_HASHES env reference; port 8080; replica scale 1/1. No Terraform apply executed. Reconciliar estos cambios antes del proximo apply.

## January / Enero

Observed latency remains a January item; no performance optimization was attempted. La latencia queda pendiente para enero. Review and reduce `agents/write` if the platform offers a narrower session API/permission; review all inherited pilot permissions, including obsolete invoke/session permissions. Define end date, operator ownership, sustainable bot/consumption controls, budget alerts and storage retention/revocation. Reconcile Terraform and handle the local msgspec workstation issue separately. Revisar privilegios, limites, presupuesto, retencion y retirada del piloto; no dar por resuelto el problema local de DLL.

## Attribution / Atribucion

Microsoft React chat components reused from [Azure sample](https://github.com/Azure-Samples/get-started-with-ai-agents), commit `abf8f3dabb2c30c004e9851dde0dc10f98aee6b3`. MIT license retained in [LICENSE.microsoft](LICENSE.microsoft). The reused UI components have only the requested logo, Spanish labels, processing indicator and styling adjustments; App.tsx connects them to the unchanged adapter. No sample infrastructure or agent backend is deployed.


## Assembly UI update / Interfaz de Asamblea (15.12.2026)

Original [SMID_Logo.jpg](../../docs/public/logo/SMID_Logo.jpg) is committed in its supplied location and copied byte-for-byte to `frontend/public/assets/SMID_Logo.jpg`. SHA256: `30dd201d9a3208758864d966316141dfd4e59d9ce1c168a4b28843dfcaf5904e`. No crop, redesign or aspect-ratio change. The same asset is used by header and assistant avatar; the obsolete template-images path causing the broken icon was replaced. Logo original incluido sin alteraciones, tanto en encabezado como en avatar.

The header now contains the exact PO-provided Spanish identity, privacy and internal-use notices; no visible DEV wording. Blue/red/yellow from the logo are used for buttons and notice accents. The New conversation button has a clear disabled/pending state and remounts the input only after a successful reset. Placeholder, AI disclaimer and processing status are in Spanish. A visible live status and spinner remain on screen while the request runs; reduced-motion preferences are respected.

El encabezado muestra los avisos exactos de la PO. El acceso sigue siendo directo sin credenciales: el aviso de uso privado expresa la restriccion de distribucion, no una autenticacion tecnica. El boton reinicia la interfaz tras confirmar el reset. No hay cambios en app.py, sesiones, cuotas, RBAC, identidades, agentes o framework v42.

Validation / Validacion: one focused case TC-WEB-06 using `tests/mvp/run_mvp_tests.py --target visual`. Native Chrome UI checks used only the second user-provided window, with a 1280x752 desktop window and 400x544 responsive viewport. Header/avatar images, exact notices, Spanish labels, processing status, readable wrapping and reachable input passed. New conversation removed the old transcript; a new supported-topic answer rendered successfully, with the old Colombian test prompt absent. Two synthetic UI requests total, no extra agent campaign. The unchanged backend only returns a successful answer after verifying v42; the earlier cross-user isolation evidence is reused instead of rerunning it.

Una sola comprobacion de interfaz; dos consultas sinteticas separadas por Nueva conversacion. La vista movil es emulada, no un dispositivo fisico. No se repitieron UAT ni suites completas. Los controles de datos y el backend no cambiaron. No se guardan capturas que incluyan otras pestanas o datos del navegador.

Evidence / Evidencia: [UI observations](../../docs/validation/mvp/testing/iteration-1/evidence/pilot-v3-observation.json) and [automated resource/log checks](../../docs/validation/mvp/testing/iteration-1/evidence/run-visual.json). The latter validates public HTTPS resources, identical original/downloaded logo hashes, deployed Spanish bundle text, unchanged backend and absence of the synthetic prompts/answer fragments in the new revision console logs (last 300 lines). No deletion of old Foundry conversations is claimed.
