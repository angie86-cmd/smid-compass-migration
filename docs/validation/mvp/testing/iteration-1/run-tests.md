# Running the iteration 1 tests / Cómo ejecutar las pruebas de la iteración 1

All commands run from `modernization/agent-framework/`. Never run against PROD; use synthetic data only (the fixtures). Python 3.11 with the project `.venv` (`pip install -r requirements.txt`).

```
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8 PYTHONPATH=src      # PowerShell: $env:PYTHONUTF8=1 ...
```

## 1. Local, deterministic (no Azure, no network) — run first
```
.venv/Scripts/python -m unittest discover -s tests/mvp -v
```
Runs 26 tests: guard fixtures (positives and negative controls), runner, boundary middleware, YAML variant, and the Hosted fallback with injected failures (real `ResponsesHostServer`, stub workflow). Needs nothing but the dependencies. Expected: `OK`.

## 2. Local with live DEV agents (DEV-runner) — needs `az login` on the DEV tenant
```
.venv/Scripts/python tests/mvp/live_dev_iteration1.py
```
Runs `mvp_runner` (guard + MVP workflow YAML) against the live DEV agents. **This is not the Hosted Agent.** Writes `evidence/dev-runner.json`.

## 3. Hosted-local (real host process, live DEV agents) — needs `az login`
On Windows keep `AGENTSERVER_STATE_ROOT` **short** (for example `C:\as1`): the host's state files have ~170-character names, and a long root exceeds MAX_PATH (260). Symptom: every guard-path request returns the fallback text and the host log shows `Output cannot be paired before a core checkpoint is acknowledged`.
```
mkdir C:/as1
AGENTSERVER_STATE_ROOT=C:/as1 .venv/Scripts/python -m smid_compass.host > host.log 2>&1 &     # :8088
STATE_ROOT=C:/as1 HOST_LOG=host.log .venv/Scripts/python tests/mvp/live_hosted_iteration1.py
```
`STATE_ROOT` and `HOST_LOG` make state and telemetry claims observable (scan of the response store, input items and workflow checkpoints; scan of the console). Without them those cases report PARTIAL or NOT RUN. Writes `evidence/hosted-local.json`.

Continuation needs `agent_session_id` in the request body when run locally (see results, finding F-3); the hosted platform supplies it.

### Real dependency failure (SAF-002.1)
Stop the host and start it with an unreachable endpoint, then run the runner in dependency-down mode:
```
AGENTSERVER_STATE_ROOT=C:/as2 FOUNDRY_PROJECT_ENDPOINT=https://dependency-down.invalid/api/projects/none .venv/Scripts/python -m smid_compass.host &
EXPECT_DEPENDENCY_DOWN=1 TARGET_LABEL="Hosted-local (real dependency failure)" .venv/Scripts/python tests/mvp/live_hosted_iteration1.py
```
Writes `evidence/hosted-dependency-down.json`. Delete `C:/as1`, `C:/as2` afterwards (they hold synthetic test data).

## 4. Deployed DEV (isolated version of this branch) — not available yet
Prerequisites: authorization to create an isolated version, an agent name different from `smid-compass-agent-framework` (v5 must stay untouched), its own identity and minimal RBAC. Then:
```
BASE_URL=<deployed responses endpoint> TARGET_LABEL="DEV-deployed <version>" .venv/Scripts/python tests/mvp/live_hosted_iteration1.py
```
`STATE_ROOT` is not available there; state and telemetry must be inspected through `azd ai agent sessions/monitor` and Application Insights. Cases that need that inspection stay NOT RUN until it is done.

## 5. Azure configuration checks (read-only)
```
az rest --method get --url https://management.azure.com/subscriptions/<sub>/resourceGroups/rg-smid-compass-dev/providers/Microsoft.OperationalInsights/workspaces/log-smid-compass-dev?api-version=2022-10-01
az rest --method get --url .../workspaces/log-smid-compass-dev/tables/AppTraces?api-version=2022-10-01
az rest --method get --url https://management.azure.com/subscriptions/<sub>/resourceGroups/rg-smid-compass-dev/providers/Microsoft.Insights/components/appi-smid-compass-dev?api-version=2020-02-02
```
Apply nothing: the retention fix is in `terraform/main.tf` and needs authorization to apply.

## Evidence rules / Reglas de evidencia
Evidence files hold counts, flags, status codes and 60-character excerpts of fixed or approved text only. No identifiers, no full messages, no tokens. The marker names that appear in scan results are the synthetic fixture values with their hit counts.
