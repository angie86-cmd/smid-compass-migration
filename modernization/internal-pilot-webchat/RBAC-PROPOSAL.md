# Approved RBAC change / Cambio RBAC aprobado

Applied on 15.12.2026 after the PO authorized resolving the 403 with minimal DEV permissions, and explicitly confirmed acceptance of the temporary agents/write risk. Aplicado con autorizacion de la PO; riesgo temporal aceptado y revision en enero.

The existing custom role was extended with exactly agents/write and endpoints/interact/action. Current executable definition: [role.json](role.json). The assignment remains exclusive to Container App identity c6dbe979-19b9-41b9-9ec4-6771a83b27d3 within the Foundry smid-compass DEV project. No Owner, Contributor, wildcard, ARM management permission or new role assignment.

The actual service rejected explicit v42 session creation because agents/write was missing. Microsoft documents that this permission also allows agent creation/version changes. Endpoint Responses additionally uses interact/action; Foundry Agent Consumer covers this latter operation only. UserIdentityImpersonation was already present for per-browser delegated isolation. Se documenta el requisito observado del servicio sin afirmar que agents/write sea exclusivo de sesiones.

Official source / Fuente oficial: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/hosted-agent-permissions

No agent modification was performed. January action: review the API and reduce agent write if a narrower supported permission becomes available. No se modifico ningun agente; revisar y reducir privilegios en enero.
