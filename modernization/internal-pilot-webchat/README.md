# Internal DEV pilot / Piloto interno DEV

**NO-GO, 15.12.2026.** The web channel is deployed but chat is blocked. El canal web esta desplegado pero el chat esta bloqueado.

The PO request dated 15.12.2026 explicitly authorizes this temporary exception to the Foundry Publish architecture, deployment and push on `feature/internal-pilot-webchat`. No agent code, prompts, versions, DNS, certificates, PROD or Linktree were changed. La solicitud de la PO autoriza esta excepcion temporal; el agente v42 sigue congelado.

## Observed state / Estado observado

- URL: https://compass-dev.savemyidentity.org (restricted UI works; chat unavailable / interfaz restringida disponible, chat no disponible).
- Existing registry / registro existente: `smidcompassdeva5bc33.azurecr.io`.
- Image / imagen: `smid-compass-chat:pilot-v1`, digest `sha256:02f513c45bb34d04d8f7b93ddea56c8f842e76770f7b5a6e5d9c90708b969e59`.
- ACR Task `dt1h`: Succeeded. Earlier `dt1g` failed on an unused TypeScript import, corrected before the successful build. No local Docker images used.
- Revision / revision: `smid-compass-chat-dev--pilot-v1`; Healthy, Provisioned, RunningAtMaxScale. Resources remain 0.25 vCPU / 0.5 GiB; scale is 1 replica.
- System identity / identidad: `c6dbe979-19b9-41b9-9ec4-6771a83b27d3`.
- `AcrPull` at registry scope; custom role `SMID DEV internal pilot chat` (`d1f99e43-6b4f-486f-9a8d-0f820fdd359c`) at the existing `smid-compass` project scope. Exact permissions: [role.json](role.json). No agent write, publish or delete permission.
- ACR uses system identity, administrator credentials were not enabled. HTTPS binding unchanged; ingress target port is now 8080.
- Secrets `session-secret` and `member-hashes` are Container App secrets, referenced by environment variables. No secrets in the image or repository. Access logging disabled; no telemetry exporter configured. Existing agent telemetry is unchanged.

## Blocking evidence / Evidencia del bloqueo

Managed identity can read agent metadata (HTTP 200). Creating a session with explicit `version_indicator.agent_version = "42"` returns HTTP 403, `UserError`: the service requires `Microsoft.CognitiveServices/accounts/AIServices/agents/write`. This was diagnosed inside the deployed container, without conversation content or token output. That permission was deliberately not granted: it would broaden the web identity to agent modifications. Stopped without an alternate API or architecture.

La identidad puede leer metadatos (200), pero la creacion de sesiones fijadas en v42 exige `agents/write` (403). No se concedio ese permiso de modificacion. Trabajo detenido conforme a la instruccion de la PO; no se valida el piloto ni se recomienda distribuir acceso.

| Check / Comprobacion | Result / Resultado |
|---|---|
| 1 HTTPS | PASS, valid TLS / TLS valido |
| 2 Restricted access / Acceso restringido | PASS: authorized 200; anonymous and wrong credentials 401; foreign origin 403 |
| 3 Hosted Agent v42 | FAIL: web returns 503; session creation receives upstream 403 |
| 4 Session isolation / Aislamiento | BLOCKED by check 3 / bloqueado por comprobacion 3 |
| 5 Content-free logs / Logs sin contenido | BLOCKED: no successful conversation to validate / sin conversacion correcta para validar |

Evidence / Evidencia: [run-pilot.json](../../docs/validation/mvp/testing/iteration-1/evidence/run-pilot.json). Exactly five integration cases, through the existing runner: `tests/mvp/run_mvp_tests.py --target pilot`. No UAT or Azure multiagent regression campaign was run.

The required local CI unit command was also run before commit: 24 case groups passed, 17 failed. The Windows application control policy blocks the installed `msgspec._core` DLL, preventing several test modules from importing; some groups therefore report `catalog references no unittest`. This environment blocker was not repaired. La suite unitaria local obligatoria no esta verde: Windows bloquea la DLL de msgspec. No se modifico el Agent Framework.

## Member access / Acceso de miembros

Do not distribute yet (NO-GO). Once unblocked and validated, assign one individual account to each member, never a shared password. Open the URL and enter its username/password in the browser's HTTP authentication prompt. No Microsoft account required. Use a private browser window, close it on departure, especially on shared computers. Browser history stays in React memory only; Foundry retains its existing server-side state under existing policies. New conversation creates a new session; it does not delete prior Foundry state.

No distribuir todavia. Una cuenta individual por miembro, sin compartir claves. Abrir la URL e introducir usuario y clave en el dialogo del navegador; no se necesita cuenta Microsoft. Usar ventana privada y cerrarla al terminar. Nueva conversacion no borra el estado anterior en Foundry.

PO-only credential file outside Git / Archivo privado para la PO fuera de Git:
`C:\Users\angie\.codex\private\smid-internal-pilot\member-access.json` (20 pseudonymous accounts). Do not attach this file to issues or logs. `provision_secrets.py` generates new credentials and invalidates prior sessions if deliberately rerun; it is not part of container startup.

## Rollback and Terraform / Reversion y Terraform

Previous Hello World revision / revision anterior: `smid-compass-chat-dev--o8wcwk5`, image `mcr.microsoft.com/k8se/quickstart:latest`, target port 80. The old revision is retained. [rollback.ps1](rollback.ps1) restores its template in a new revision and port 80 atomically, preserving the existing domain/certificate and current secrets. Run only if rollback is wanted; it has not been executed. It does not remove identity, roles or secrets. No claim of data deletion is made.

Reconcile in Terraform before the next apply: system identity; ACR identity registry entry; AcrPull assignment; custom role plus project assignment; two secret references; container image digest and env references; port 8080; revision suffix; scale 1/1. No Terraform apply was executed. Reconciliar todos estos cambios antes del siguiente apply; ningun apply ejecutado.

January / Enero: resolve the session-creation RBAC requirement with PO/platform review, without changing frozen v42; complete checks 3-5; repair the local DLL policy through the approved workstation process; reconcile Terraform; replace temporary member credentials with the agreed durable access policy and define pilot end/revocation. Until then, NO-GO.

## Upstream attribution / Atribucion

React chat components and their dependencies reused from [Microsoft Azure sample](https://github.com/Azure-Samples/get-started-with-ai-agents), commit `abf8f3dabb2c30c004e9851dde0dc10f98aee6b3`. MIT license retained in [LICENSE.microsoft](LICENSE.microsoft). The sample backend, infrastructure and deployment tooling are not used. Only App.tsx is replaced to connect the existing chat components to the adapter; unused upstream source modules are omitted from this checkout (removed after the successful image build; they were not imported or bundled into the deployed UI).

Protocol references / Referencias: [sessions](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/manage-hosted-sessions), [user isolation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/isolate-sessions-per-user), [permissions](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-permissions).
