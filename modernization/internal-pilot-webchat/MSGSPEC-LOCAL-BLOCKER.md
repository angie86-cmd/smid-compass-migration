# Local msgspec blocker / Bloqueo local de msgspec

Separate from DEV RBAC / Independiente del RBAC DEV.

On 15.12.2026, the mandatory local unit run before commit `01d76a5` reported 24 passing and 17 failing case groups. Importing installed `msgspec._core` failed because Windows application control blocked its DLL. Several modules could not load; the runner consequently reported `catalog references no unittest` for affected case groups. Evidence: [run-pilot-ci.json](../../docs/validation/mvp/testing/iteration-1/evidence/run-pilot-ci.json).

La politica de control de aplicaciones de Windows bloqueo la DLL instalada de `msgspec._core`. Esto impidio importar varios modulos de pruebas locales. No demuestra un defecto del contenedor Azure ni explica el 403 de Foundry, que identifica un permiso RBAC ausente.

No workstation policy, dependency, agent code or local Docker image was changed. Do not rerun the full suite as part of the urgent RBAC unblock. Resolve separately through the approved workstation policy/dependency process; do not disable application control. No cambios de politica o dependencias; resolver por separado mediante el proceso autorizado del equipo.
