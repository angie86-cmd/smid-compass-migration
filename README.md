# SMID Compass Migration

## Abstract

**SMID Compass — AI Guidance for Identity & Opportunity** is a multilingual generative AI initiative developed for [Save My Identity (SMID)](https://savemyidentity.org/), a nonprofit organization supporting the Venezuelan migrant community. It addresses a practical social challenge: during periods of crisis, demand for migration and identity-related guidance increases rapidly, while reliable information is dispersed across multiple sources and volunteer capacity is limited. The solution aims to improve digital inclusion, provide accessible guidance around the clock, reduce repetitive inquiries and preserve institutional knowledge.

Built on **Microsoft Foundry and Microsoft Agent Framework**, SMID Compass uses a specialized multi-agent architecture that classifies requests, routes them to domain-specific agents, retrieves information from curated documents through Retrieval-Augmented Generation (RAG), consults official sources through controlled web search when needed, and applies safety validation before delivering user-facing responses. Its initial scope covers Venezuelan passport procedures, identity-related migration guidance and SMID workshops in Spanish, German, English and French. Privacy-by-design, session isolation, AI guardrails, human oversight and GDPR and EU AI Act requirements are integral to the design.

The project combines AI product development, cloud architecture, responsible AI, automated testing, requirements traceability and sustainable nonprofit operations. Its Social Return on Investment (SROI) business case projects **over 200 volunteer hours potentially freed per year** in a web-pilot adoption scenario. The functional solution has been migrated and modernized in the nonprofit Azure DEV environment. The internal pilot rollout began in December 2026.

<details>
<summary>Resumen en español</summary>

**SMID Compass — AI Guidance for Identity & Opportunity** es una iniciativa multilingüe de IA generativa de Save My Identity (SMID) para facilitar el acceso a orientación confiable sobre migración, identidad, pasaportes venezolanos y talleres de la organización. Busca mejorar la inclusión digital, preservar el conocimiento institucional, reducir consultas repetitivas y ampliar la capacidad del voluntariado, especialmente durante situaciones de crisis.

La solución utiliza Microsoft Foundry y Microsoft Agent Framework, una arquitectura multiagente especializada, RAG sobre documentación curada, búsqueda web controlada, validación de seguridad, aislamiento de sesiones y privacidad desde el diseño. Integra requisitos del RGPD y del Reglamento de IA de la UE, supervisión humana, pruebas automatizadas y trazabilidad. Ofrece orientación en español, alemán, inglés y francés.

El caso de negocio de retorno social (SROI) estima un potencial ahorro de más de 200 horas de voluntariado al año en un escenario de piloto web. La solución funcional está migrada y modernizada en Azure DEV de la organización. El rollout del piloto interno comenzó en diciembre de 2026.

</details>

## Repository Purpose

This repository documents the end-to-end transition of SMID Compass from its original private Azure tenant into an institutionally governed, reproducible solution within Save My Identity's nonprofit Azure environment.

It covers the preservation of the original implementation, cross-tenant cloud migration, application and knowledge reconstruction, modernization of agent orchestration, product engineering and validation, and controlled rollout. The repository provides a version-controlled record of architectural decisions, requirements, infrastructure, deployment artifacts and acceptance evidence.

## AI Product Strategy

The product strategy for SMID Compass was established in July 2026 through a business case combining community needs, market insights, technology assessment, financial sustainability and social impact.

The strategy connects six key dimensions:

| Strategic dimension | Approach |
|---|---|
| Customer Value | Address recurring community needs and improve access to reliable information through a specialized AI service. |
| Product Positioning | Focus on domain-specific knowledge, multilingual accessibility and curated information sources. |
| Business Viability | Evaluate adoption scenarios, operating costs, cloud funding opportunities and social return on investment. |
| AI Economics & Architecture | Balance response quality, model capabilities, latency, resource consumption and cost-to-serve. |
| Product Adoption | Introduce the product through an internal pilot, user feedback, iterative improvements and a controlled public rollout. |
| Responsible AI | Integrate privacy, security, safety, human oversight and regulatory requirements throughout the product lifecycle. |

The initial product scope prioritizes two core use cases: Venezuelan passport and identity-related guidance, and access to SMID workshops and digital education.

During the business case analysis, Microsoft Foundry on Azure was selected based on a comparative evaluation of technical capabilities, operating costs, maintainability and governance across cloud platforms and open-source alternatives.

The **USD 2,000 annual Microsoft Azure nonprofit credit grant** serves as the reference funding amount for the social return scenarios. The web-pilot scenario estimates 210 volunteer hours potentially freed and €4,192 in annual social value. The strategy evaluates adoption, AI resource consumption and the social value generated relative to the available funding.

Read the full [SMID Compass — AI Product Strategy](docs/product/ai_product_strategy.md) for the adoption scenarios, SROI model, business case assumptions and product success metrics (English and Spanish).

<details>
<summary>Estrategia de producto de IA — Resumen en español</summary>

La estrategia de producto de SMID Compass se estableció en julio de 2026 mediante un caso de negocio que integra las necesidades de la comunidad, el análisis del mercado, la evaluación tecnológica, la sostenibilidad financiera y el impacto social.

| Dimensión estratégica | Enfoque |
|---|---|
| Valor para el usuario | Atender las necesidades recurrentes de la comunidad y mejorar el acceso a información confiable mediante un servicio especializado de IA. |
| Posicionamiento | Conocimiento especializado, accesibilidad multilingüe y fuentes de información seleccionadas. |
| Viabilidad | Evaluar escenarios de adopción, costes operativos, financiamiento en la nube y retorno social de la inversión. |
| Economía y arquitectura de IA | Equilibrar la calidad de las respuestas, las capacidades de los modelos, la latencia, el consumo de recursos y el coste del servicio. |
| Adopción del producto | Introducir el producto mediante un piloto interno, opiniones de usuarios, mejoras iterativas y un despliegue público controlado. |
| IA responsable | Integrar la privacidad, la seguridad, la supervisión humana y los requisitos regulatorios durante todo el ciclo de vida del producto. |

El alcance inicial prioriza dos casos de uso: orientación sobre pasaportes e identidad venezolana, y acceso a los talleres y la formación digital de SMID.

Durante el análisis del caso de negocio se seleccionó Microsoft Foundry en Azure mediante una evaluación comparativa de las capacidades técnicas, los costes operativos, la mantenibilidad y la gobernanza de plataformas en la nube y alternativas de código abierto.

Los **2.000 USD anuales en créditos de Microsoft Azure para organizaciones sin fines de lucro** son el importe de referencia del financiamiento para los escenarios de retorno social. El escenario de piloto web estima 210 horas de voluntariado potencialmente liberadas y 4.192 € de valor social anual.

Consulta la [estrategia de producto completa](docs/product/ai_product_strategy.md) para conocer los escenarios de adopción, el modelo de SROI, los supuestos del caso de negocio y los indicadores de éxito.

</details>

## Migration and Modernization Strategy

### Strategic Objectives

The migration was undertaken to transfer SMID Compass from a privately managed Azure environment into Save My Identity's nonprofit tenant, establishing institutional ownership, sustainable operating costs, controlled access and a maintainable technology foundation. The objective was not simply to relocate resources, but to enable the nonprofit to operate, govern and progressively extend its own AI platform.

The strategy addressed four priorities: **business continuity**, by preserving a working reference implementation; **risk reduction**, by separating tenant migration from functional modernization; **operational sustainability**, through nonprofit cloud resources, Infrastructure as Code and cost controls; and **controlled delivery**, through evidence-based validation and staged rollout decisions.

### Migration Approach and Architectural Decisions

A **parity-first, rebuild-and-validate approach** was selected instead of combining the tenant transfer with a redesign. Azure identities, resource identifiers and agent-service references are tenant-specific, so the target environment was reconstructed using new identities, resource mappings and least-privilege access controls. The original implementation was retained as an immutable reference while the target environment was established independently.

Infrastructure was provisioned declaratively with Terraform, using AzureRM and AzAPI where appropriate. Application-layer resources, including knowledge files, vector stores, agent definitions and workflow configurations, were restored through version-controlled manifests and supported service interfaces. This separation made the infrastructure reproducible without forcing application artifacts into unsuitable provisioning mechanisms.

Functional parity was established before modernization began. This created a validated reference against which subsequent architecture, safety, retrieval and conversational changes could be evaluated independently. The modernization phase then addressed the transition from Foundry declarative workflows to Microsoft Agent Framework and introduced the capabilities required for the operational MVP.

### Execution Framework and Decision Gates

| Workstream | Approach and deliverable | Decision gate / outcome |
|---|---|---|
| Source preservation and discovery (Phase 0) | Inventory and preserve the original infrastructure, model deployments, agents, prompts, knowledge mappings, guardrails and workflow definitions. | Immutable source baseline established at `source-snapshot-v1`. |
| Target architecture and feasibility (Phases 1–2) | Define migration boundaries, assess tenant permissions, service availability, regional support, model versions and quotas. | Target architecture approved; nonprofit preflight passed; Sweden Central selected. |
| Cloud foundation (Phases 3–4) | Reconstruct the DEV environment with Terraform, including Foundry, model deployments, managed identities, RBAC, observability and budget controls. | Infrastructure deployed and validated before application restoration. |
| Knowledge and application reconstruction (Phases 5–7) | Re-upload source documents, recreate vector stores, map new resource references, restore agent configurations and reproduce workflow routing. | Knowledge, six source agents and workflow restored; deviations and historical limitations documented. |
| Functional parity and baseline (Phases 8–9) | Compare restored behavior against the original implementation using controlled end-to-end tests, then freeze the validated configuration. | Six of six parity smoke tests passed on November 13, 2026; modernization can proceed from a validated baseline. |
| Agent architecture modernization (Phase 11) | Transition orchestration to Microsoft Agent Framework, deploy the Hosted Agent in DEV, introduce controlled Web Search, multilingual context, privacy and safety improvements, and model evaluation. | Modernized DEV architecture deployed; versioned candidates, automated tests and UAT evidence maintained. |
| Controlled pilot and release progression | Validate the web delivery channel, collect internal user feedback and monitor service behavior before broader exposure. | Internal DEV pilot activated December 15, 2026; public production rollout remains a separate decision. |

### Governance, Risk and Release Management

Migration and modernization are governed through versioned architecture decisions, requirements, acceptance criteria, traceability, automated regression testing and Product Owner review. The validated source and parity baselines, version-pinned deployments and retained rollback options support controlled recovery. Data protection, safety, access management, telemetry and cost controls are assessed as part of operational readiness.

The original migration plan proposed an initial PROD parity pilot (Phase 10) followed by modernization promotion. The executed rollout followed a different sequence: the parity milestone was validated in DEV, modernization proceeded in DEV, and the first operational pilot was deployed internally in DEV on December 15, 2026. Production deployment is therefore a future, independently authorized release gate rather than a completed migration activity.

Detailed planning and evidence: [Migration Plan v1](docs/plans/nonprofit-migration-plan-v1.md) · [Target Migration Architecture v1](docs/architecture/target-migration-architecture-v1.md) · [Nonprofit Preflight](docs/preflight/nonprofit-preflight.md) · [Parity Validation](docs/validation/phase-8-parity-validation.md) · [Agent Framework Modernization](modernization/agent-framework/README.md).

## Current Project Status — December 16, 2026

**Internal pilot rollout: ACTIVE / GO (2026-12-15).** Migration to the nonprofit Azure tenant and Microsoft Agent Framework modernization are complete in DEV. The functional pilot was presented at the SMID General Assembly on December 15. December development is closed; the next phase focuses on internal feedback and January 2027 improvements.

| Item | Current status |
|---|---|
| Nonprofit migration and parity | Complete; validated |
| Active DEV pilot | Hosted Agent v42, GPT-6.1-terra (2026-10-26), Global Standard |
| Web deployment | Azure Container Apps, revision `smid-compass-chat-dev--pilot-v3`; delivery commit `4eb0c9b` |
| Access | Direct HTTPS chat without a Microsoft account; distribution limited to internal SMID participants |
| Rollout verification | PASS: direct access, v42 response, session isolation (previous accepted backend evidence), content-free application log checks, branded responsive UI and new conversation |
| Rollback | Web pilot-v2; v41 hosted-agent rollback; historical GPT-4.1-mini baseline v23 |
| Embeddings | text-embedding-3-small, unchanged |
| Languages | Spanish, German, English, French |
| Capabilities | Passport and workshop guidance, RAG/File Search, controlled Web Search, bounded conversational memory, privacy guards and safety review |
| Latest consolidated PO UAT | Round 7, v42: 14 PASS, 1 FAIL, 3 NOT RUN across 18 steps |
| MVP iterations 1 and 2 | Conditional acceptance for internal pilot only; formal acceptance remains pending |
| PROD / public rollout | Separate release decision pending; Linktree not activated |

The internal pilot is a controlled DEV deployment, not a public production release. The latest implementation and evidence remain in their respective development branches; this README records the deployed state without merging code.

### Current DEV Architecture and Agent Responsibilities

The deployed Microsoft Agent Framework v42 orchestrates six specialized prompt agents, pinned to their GPT-6.1-terra versions:

| Agent | Version | Responsibility |
|---|---:|---|
| SMID-RouterAgent | 12 | Intent classification and routing |
| SMID-PassGuide | 29 | Venezuelan passport guidance using File Search |
| SMID-WorkshopGuide | 13 | SMID workshop guidance using File Search |
| SMID-WebAgent | 7 | Controlled Web Search for current information and official sources |
| SMID-SafetyAgent | 15 | Safety review and response protection |
| OutOfScopeAgent | 9 | Out-of-scope requests |

`smid-compass-agent-framework` v42 is the deployed orchestrator. Web Search is restricted to SMID-WebAgent. The historical source inventory below is preserved separately.

### Model Selection and Cost Management

GPT-6.1-terra is the selected DEV model. The evaluation compares model quality, safety, throughput and estimated cost; operational savings remain subject to workload measurement. The Terra deployment was imported into DEV Terraform state on December 11 (follow-up plan: No changes); the previous model remains available as a historical rollback baseline. Billing references use official Microsoft Azure rates.

See [Model Evaluation](docs/architecture/model-evaluation.md) and the [latest technical results](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/testing/iteration-1/results.md).

### Next Steps — January 2027

- Collect internal pilot feedback and monitor consumption, response quality and latency.
- Review D-47 (privacy-notice consistency, R7-01.2), complete outstanding UAT and regressions, and prioritize latency improvements (D-6/D-41).
- Review pilot permissions, retention, sustainable consumption controls and Terraform reconciliation before the next apply.
- Prepare formal MVP acceptance and a separate public rollout decision after reviewing pilot evidence.

### Project Documentation

- [Latest internal pilot rollout and technical evidence](https://github.com/angie86-cmd/smid-compass-migration/blob/4eb0c9bb3784d98bd98dad1c672f3b7948e5f887/modernization/internal-pilot-webchat/README.md)
- [Consolidated UAT and Product Owner decision, December 15](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/uat/consolidated-iterations-1-2.md)
- [Latest technical test results](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/testing/iteration-1/results.md)
- [MVP implementation plan](docs/plans/compass-mvp-implementation.md)
- [Testing strategy](docs/validation/testing-strategy.md)
- [Release readiness](docs/validation/mvp/release-readiness.md)

## Source Architecture (Historical Snapshot)

Historical source components:

- Microsoft Foundry resource: smid-compass-resource
- Microsoft Foundry project: smid-compass
- Region: Sweden Central
- Application Insights
- Log Analytics Workspace

Model deployments:
- gpt-4.1-mini
  - version: 2025-04-14
  - deployment type: Global Standard
- text-embedding-3-small
  - version: 1
  - deployment type: Global Standard

Historical source agents (before Web Search modernization):
- SMID-RouterAgent
- SMID-PassGuide
- SMID-WorkshopGuide
- OutOfScopeAgent
- SMID-SafetyAgent
- smid-compass-agent (legacy prototype; migration decision pending)

Workflow:
- SMID-compass-workflow

Guardrail:
- SMID-Guardrails-Policy

Knowledge/Data:
- PDF files uploaded directly to Microsoft Foundry agents
- No external Azure AI Search resource identified
- No external Storage account identified for this project
- No Foundry IQ Knowledge Base configured
- No Memory configured
- No additional Services configured
- No MCP/API tools configured
- No Fine-tuning configured
- No Evaluations requiring migration identified

## Historical Migration Milestone — November 2026

Historical status refresh: **2026-11-13**

Source snapshot: **COMPLETE** — frozen at `source-snapshot-v1`

Target Migration Architecture v1: **COMPLETE / APPROVED**

Nonprofit tenant preflight: **COMPLETE / PASSED**

Terraform DEV foundation: **COMPLETE / VALIDATED**

Application-layer restoration status:
- Phase 5 knowledge reconstruction: **COMPLETE**
- 10 Agent Service files uploaded and mapped to new target IDs
- 3 target vector stores created with source-parity memberships and static 800/400 chunking
- `LOPNA 2015.pdf` reproduces its historical source ingestion failure in the legacy vector store (expected parity condition)
- Phase 6 agent reconstruction: **COMPLETE** — six prompt agents live and enabled/active in nonprofit DEV (`SMID-RouterAgent` v2, `SMID-PassGuide` v1, `SMID-WorkshopGuide` v1, `SMID-SafetyAgent` v1, `OutOfScopeAgent` v1, `smid-compass-agent` v1)
- Phase 7 workflow reconstruction: **COMPLETE** — `SMID-compass-workflow` live, enabled/active, routing verified to match source exactly
- Phase 8 parity validation: **COMPLETE — PARITY SMOKE TEST PASSED** — see [docs/validation/phase-8-parity-validation.md](docs/validation/phase-8-parity-validation.md)
- Phase 9 baseline freeze: **COMPLETE (documentation)** — nonprofit parity baseline validated; Git tag `nonprofit-parity-v1` to be created manually

### Phase Completion and Technical Evidence

- Phase 0 — Source preservation: **COMPLETE**
- Phase 1 — Target architecture: **COMPLETE**
- Phase 2 — Nonprofit preflight: **COMPLETE**
- Phase 3 — Terraform foundation: **COMPLETE**
- Phase 4 — DEV infrastructure deployment: **COMPLETE**
- Phase 5 — Knowledge reconstruction: **COMPLETE**
- Phase 6 — Agent reconstruction: **COMPLETE**
- Phase 7 — Workflow reconstruction: **COMPLETE**
- Phase 8 — Parity validation: **COMPLETE / PARITY SMOKE TEST PASSED**
- Phase 9 — Freeze nonprofit parity baseline: **COMPLETE**

The migration-to-parity milestone is complete. At the November parity milestone, the next technical work was **Modernization v2 — Microsoft Agent Framework migration in DEV** (Phase 11), since implemented as described above. The validated parity baseline is the reference point for that work and must remain unmodified until modernization explicitly branches from it.

Historical phase at 2026-11-13: **Parity baseline freeze; modernization was the next engineering phase**.

Phase 4 infrastructure validation was completed in November 2026. Validation confirmed:
- correct nonprofit tenant and subscription context
- `gpt-4.1-mini` deployment: version `2025-04-14`, GlobalStandard, capacity 50
- `text-embedding-3-small` deployment: version `1`, GlobalStandard, capacity 120
- `SMID-Guardrails-Policy` present with expected Prompt/Completion filters and Prompt-side Jailbreak protection
- Foundry project system-assigned managed identity present
- required Foundry User RBAC assignments present
- Application Insights and Log Analytics healthy and linked
- DEV budget present at 50 EUR/month with enabled 50%, 80%, and 100% actual-spend notifications

Phase 5 completed on **2026-11-06**. Live results:
- `smid-passguide`: 3/3 completed
- `smid-workshopguide`: 2/2 completed
- `smid-compass-agent-legacy`: 7 completed / 1 failed, where the failed membership is `LOPNA 2015.pdf`, matching the historical source failure
- all target File Search memberships use static chunking with `max_chunk_size_tokens: 800` and `chunk_overlap_tokens: 400`
- current Foundry live behavior required Agent Service `file_id` attachments; Dataset `data_source` attachments were rejected on this deployment
- the Embajada PDF required an ASCII-safe upload filename (`EmbajadaBerlin_ascii.pdf`) because the live Files API returned HTTP 500 for the original non-ASCII multipart filename; file content remained byte-identical

Phase 6 completed on **2026-11-13**. Live results:
- all six agents created via `POST {PROJECT_ENDPOINT}/agents?api-version=v1`, no additional authentication/feature-flag/preview-header required
- `SMID-RouterAgent`, `SMID-PassGuide`, `SMID-WorkshopGuide`, `SMID-SafetyAgent`, `OutOfScopeAgent`, `smid-compass-agent` all live, `enabled`/`active`
- `SMID-RouterAgent` is at **target runtime version 2**, not 1 — a version-2 definition was created locally via `POST /agents/SMID-RouterAgent?api-version=v1` to correct a UTF-8 extraction defect in the initial version-1 instructions text (mojibake on non-ASCII arrow characters, introduced by local tooling, not by the API). Version 2 was verified field-for-field identical to the prepared manifest. This is a target-side runtime/versioning artifact only — it does not reflect, and is not expected to match, the source agent's version number (source `SMID-RouterAgent` was version 9). No source version numbers are reused or expected to match target version numbers for any of the six agents.
- all intentional source asymmetries preserved exactly: `OutOfScopeAgent` has no RAI guardrail association; `SMID-SafetyAgent` has no `temperature`/`top_p`/`tool_choice`/`text` fields (absent, not defaulted by the platform)
- no unexpected schema normalization observed on any agent

Phase 7 completed on **2026-11-13**. Live results:
- `SMID-compass-workflow` created via the same `POST {PROJECT_ENDPOINT}/agents?api-version=v1` endpoint, using `kind: workflow` and the required preview header `Foundry-Features: WorkflowAgents=V1Preview` (value independently confirmed against the current Foundry TypeSpec, not assumed)
- live identity: `SMID-compass-workflow:1`, version `1`, `enabled`/`active`, `draft: false`
- the live `definition.workflow` string matched `target/migration/workflow/SMID-compass-workflow.yaml` exactly (byte-for-byte), and all five referenced agents (`SMID-RouterAgent` v2, `SMID-PassGuide` v1, `SMID-WorkshopGuide` v1, `SMID-SafetyAgent` v1, `OutOfScopeAgent` v1) resolved correctly
- routing preserved exactly, including that `OutOfScopeAgent` bypasses `SMID-SafetyAgent`, and that `SMID-SafetyAgent` still receives answer-only input (the known `<route> | <answer>` mismatch), per the migrate-first/modernize-later strategy
- no modernization performed; Microsoft Foundry declarative workflows are scheduled for retirement on 2026-12-01, but this does not invalidate the parity restoration — migration to Microsoft Agent Framework remains deferred to the later modernization phase, after the nonprofit parity baseline is validated

Phase 8 completed on **2026-11-13**. A migration parity smoke validation — not exhaustive product QA — proving the nonprofit migration works end-to-end before modernization. Result: **PARITY SMOKE TEST PASSED**, all 6 tests passed (Passport/Workshop/Out-of-scope × Spanish/German). Full evidence: [docs/validation/phase-8-parity-validation.md](docs/validation/phase-8-parity-validation.md). Key verified facts:
- Router classifies correctly in both Spanish and German.
- Passport routes to `SMID-PassGuide`, Workshop routes to `SMID-WorkshopGuide`, both with successful File Search execution against their migrated vector stores.
- `SMID-SafetyAgent` executes after the passport/workshop paths; `OutOfScopeAgent` bypasses it, exactly as in source.
- The workflow reaches `End` successfully in all 6 cases, with no migrated-resource reference errors.
- `SMID-PassGuide`/`SMID-WorkshopGuide`/`SMID-SafetyAgent` bilingual (ES+DE) responses and `OutOfScopeAgent`'s single-input-language responses both match their respective source instructions exactly.
- Invocation mechanism: `POST openai/v1/conversations` then `POST openai/v1/responses` with `agent_reference: {type: "agent_reference", name: "SMID-compass-workflow"}` and header `Foundry-Features: WorkflowAgents=V1Preview`.
- During Phase 8, the live workflow was observed at version 3 (Phase 7 had observed version 1); versions 2 and 3 contain comment-only differences, with the functional workflow YAML remaining equivalent to the validated parity definition. This is target-side versioning behavior with no functional parity impact; it was not modified or downgraded.

Phase 9 completed (documentation) on **2026-11-13**: the source-parity migration is reconstructed, end-to-end parity smoke validation passed, validation evidence is stored in the repository, and this repository state represents the validated nonprofit parity baseline. The Git tag `nonprofit-parity-v1` marking this baseline is to be created manually (not created by this update).

At the November 13 parity milestone, Modernization v2 was the next engineering objective. The deployed modernization and internal pilot are recorded in the current project status above.

See [docs/architecture/target-migration-architecture-v1.md](docs/architecture/target-migration-architecture-v1.md), [docs/plans/nonprofit-migration-plan-v1.md](docs/plans/nonprofit-migration-plan-v1.md), [target/migration/README.md](target/migration/README.md), and [docs/preflight/nonprofit-preflight.md](docs/preflight/nonprofit-preflight.md).

## Repository Rules

Files under source/ represent the original tenant and should not be edited to make them suitable for the target environment.

Target-specific or cleaned configurations must be created separately later.

Terraform state and secrets must never be committed.

## License & Intellectual Property

The project uses a hybrid licensing policy: rights are reserved for software, infrastructure and internal materials unless an applicable license expressly provides otherwise. Creative Commons licenses are available for specifically approved and marked public-facing documentation and educational materials. No repository-wide Creative Commons or open-source license is granted. Third-party terms continue to apply.

See [LICENSE](LICENSE) and the [hybrid licensing policy](docs/governance/licensing-policy.md) for scope, approval and attribution requirements.
