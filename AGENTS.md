# AGENTS.md

Instructions for coding agents and contributors. This file points to the existing documents; it does not restate them.

## Where things are
- Requirements (source of truth): [docs/specs/mvp/requirements.md](docs/specs/mvp/requirements.md); scope: [scope-and-use-cases.md](docs/specs/mvp/scope-and-use-cases.md).
- Iterations and acceptance criteria: [docs/plans/compass-mvp-implementation.md](docs/plans/compass-mvp-implementation.md). An iteration stays "Not completed" until its criteria are met with evidence.
- Testing strategy and flow: [docs/validation/testing-strategy.md](docs/validation/testing-strategy.md). Case catalog and fixtures: [docs/validation/mvp/testing/](docs/validation/mvp/testing/iteration-1/test-cases.md). Traceability: [docs/validation/mvp/traceability.md](docs/validation/mvp/traceability.md). Release gate: [release-readiness.md](docs/validation/mvp/release-readiness.md).
- Application code and tests: `modernization/agent-framework/` (tests in `tests/mvp/`). Infrastructure: `terraform/`.

## Rules
- Never change PROD. Azure DEV changes only within what the Product Owner has authorized; Terraform is applied only by the Product Owner or with explicit authorization.
- Synthetic data only in tests, fixtures and evidence. No secrets or personal data in the repository, logs or evidence.
- Technical tests are automated and are the agent's responsibility; the Product Owner runs UAT only. Add a case to the catalog (`tests/mvp/catalog.py` and `test-cases.md`) before or with the code it covers.
- Removal or deletion of data counts as proven only by inspecting state, never by a response that says so.
- Documentation is bilingual (Spanish and English). Keep KISS, DRY, YAGNI: reuse the existing runner and fixtures; no new test framework.
- Architecture is final: native Foundry capabilities only (UAT in Foundry Playground, release with Foundry Publish, users reach the published chat link). No own frontend in any iteration; do not propose one ([scope](docs/specs/mvp/scope-and-use-cases.md)).
- Do not push, merge or deploy without authorization.

## Running tests
"CI" in these documents means the automated unit suite. There is **no CI pipeline** yet (no `.github/workflows`), so nothing runs it automatically; run it before every commit.

```
cd modernization/agent-framework
.venv/Scripts/python tests/mvp/run_mvp_tests.py --target ci          # unit tests, no Azure
.venv/Scripts/python tests/mvp/run_mvp_tests.py --target dev         # deployed Azure DEV (needs az login)
```
Filters: `--iteration`, `--req`, `--case`. Details: [run-tests.md](docs/validation/mvp/testing/iteration-1/run-tests.md).
