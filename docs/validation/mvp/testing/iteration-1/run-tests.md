# Running the iteration 1 tests / Cómo ejecutar las pruebas de la iteración 1

Flow and roles: [testing-strategy.md](../../../testing-strategy.md). One runner, [run_mvp_tests.py](../../../../../modernization/agent-framework/tests/mvp/run_mvp_tests.py), driven by the case catalog [catalog.py](../../../../../modernization/agent-framework/tests/mvp/catalog.py). Never PROD; synthetic data only (the [fixtures](fixtures/)). "CI" here means the automated unit suite: **there is no CI pipeline yet**, so nothing runs it automatically.

Setup (PowerShell, from `modernization\agent-framework`; Python 3.11 `.venv`, `pip install -r requirements.txt`):
```powershell
$env:PYTHONUTF8 = "1"; $env:PYTHONPATH = "src"
az login        # only for --target dev
```
Bash: `export PYTHONUTF8=1 PYTHONPATH=src` and `.venv/Scripts/python`.

## Targets / Entornos
| Command | What it runs | Needs |
|---|---|---|
| `.venv\Scripts\python tests\mvp\run_mvp_tests.py --target ci` | unit cases (guards, runner, middleware, Hosted fallback with test doubles, late failure during streaming) | nothing; ~5 s |
| `... --target dev` | the **deployed Azure DEV Hosted Agent**: agent inputs in both modes, guard fixtures, continuity and isolation, console logs, Application Insights query, read-only Azure configuration (retention, roles, guardrail) | `az login`, `azd`; ~25 min (the agents are slow; the telemetry check waits 2 min for ingestion) |
| `... --target local` | **auxiliary**: same API cases against a local host, plus state-file scans | a local host (below) |

Also: `python -m unittest discover -s tests/mvp` runs every unit test without the runner.

## Filters / Filtros
```powershell
... --target dev --list                        # what would run
... --target dev --iteration 1                 # whole iteration (regression of earlier iterations: omit the filter)
... --target dev --req PRV-002                 # by requirement (PRV-002 also selects PRV-002.1…)
... --target ci  --case TC-I1-25 --case TC-I1-26   # by Test Case ID
... --target dev --iteration 1 --write-results # also regenerate results-auto.md
```
Exit code 0 when no gating case FAILs. PARTIAL and NOT RUN do not fail the run but keep the case open.

Notes: the `ops` group (TC-I1-55) provokes a real failure with an oversized synthetic input (~1.4 MB) and waits 3 min for ingestion. The container exports telemetry through `SMID_APPINSIGHTS_CONNECTION_STRING` (set with `azd env set`, git-ignored; the platform reserves `APPLICATIONINSIGHTS_CONNECTION_STRING`). A filtered run (`--case`, `--req`) merges its rows into the existing evidence file.

Iteration 2 groups / Grupos de la iteración 2 (cases in [iteration-2/test-cases.md](../iteration-2/test-cases.md)): `memory` (TC-I2-10…12), `languages` (TC-I2-13), `privacy` (TC-I2-14), `style` (TC-I2-15), `institutional` (TC-I2-32…34; TC-I2-31 is a unit case), `web` (TC-I2-20…24, TC-I1-54), `latency` (TC-I2-30, informational). Privacy matrix and recall requests also run without Azure as TC-I2-05…07. **EN:** to see the first request of a conversation cold, wait for an idle period (about 25 minutes without traffic) and run `--case TC-I2-30` alone; its first row is then the cold request. **ES:** para medir la primera consulta en frío, dejar el servicio inactivo unos 25 minutos y ejecutar solo `--case TC-I2-30`; la primera fila es la consulta en frío.

Prompt agents: the flow invokes the versions **pinned** in `src/smid_compass/config.py`, not the latest. Change `agents/<name>.instructions.md`, run `scripts/apply_agent_prompts.py --apply`, pin the new numbers, redeploy, and run TC-I1-60. Groups `uat` (TC-I1-57…59, about 10 minutes: latency, labels, log errors) and `versions` (TC-I1-60).

## Evidence / Evidencia
Each run writes `evidence/run-<target>.json` with commit, dirty flag, deployed version, the commit that version was built from ([deployments.json](../deployments.json)), whether `src/` differs from HEAD, and one row per check. `--write-results` regenerates [results-auto.md](results-auto.md). Rows hold counts, flags, status codes and 60-character excerpts of fixed or approved text; no identifiers, no full messages, no tokens. Older evidence (`dev-runner.json`, `hosted-local.json`, `hosted-dependency-down.json`) comes from the retired runners and is kept as history.

## Deploying and rolling back (Azure DEV) / Despliegue y rollback
Deploy a new version of the existing agent (authorization required; record the commit in `deployments.json`):
```powershell
cd modernization\agent-framework
azd deploy --all --no-prompt
```
Rollback to the previous version and back, without a new image (verified 2026-12-03, v5 ↔ v6):
```powershell
.venv\Scripts\python scripts\dev_version.py show      # endpoint serves @latest; versions listed
.venv\Scripts\python scripts\dev_version.py pin 5     # 100% of traffic to v5
.venv\Scripts\python scripts\dev_version.py latest    # back to the newest version
```

## Auxiliary: local host / Auxiliar: host local
On Windows keep the state root **short** (for example `C:\as1`): the host's state files have ~170-character names and a long root exceeds MAX_PATH (260); every guard-path request would return the fallback.
```powershell
mkdir C:\as1
$env:AGENTSERVER_STATE_ROOT = "C:\as1"; .venv\Scripts\python -m smid_compass.host *> host.log     # :8088, needs az login
.venv\Scripts\python tests\mvp\run_mvp_tests.py --target local --state-root C:\as1 --host-log host.log
```
Real dependency failure (SAF-002.1, TC-I1-33), host started with an unreachable endpoint:
```powershell
$env:AGENTSERVER_STATE_ROOT = "C:\as2"; $env:FOUNDRY_PROJECT_ENDPOINT = "https://dependency-down.invalid/api/projects/none"
.venv\Scripts\python -m smid_compass.host
.venv\Scripts\python tests\mvp\run_mvp_tests.py --target local --dependency-down
```
Delete `C:\as1`, `C:\as2` afterwards (synthetic data). Local continuation needs `agent_session_id` (the runner sends it); the deployed platform supplies the session itself.

## UAT / Pruebas de aceptación
For the Product Owner: [uat/consolidated-iterations-1-2.md](../../uat/consolidated-iterations-1-2.md).
