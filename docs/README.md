# Docs

This directory holds planning, specifications, and validation documentation for SMID Compass.

## Current milestone / Hito actual — December 2026

**Internal pilot rollout: GO, activated December 15, 2026.** Azure DEV hosted v42 and web revision pilot-v3. December development is closed; January 2027 focuses on feedback, outstanding UAT, latency, permissions, retention and Terraform reconciliation.

**ES:** Piloto interno activo desde el 15 de diciembre de 2026. En enero se revisarán el feedback, UAT pendiente, latencia, permisos, retención y reconciliación Terraform.

- [Internal pilot rollout record](https://github.com/angie86-cmd/smid-compass-migration/blob/4eb0c9bb3784d98bd98dad1c672f3b7948e5f887/modernization/internal-pilot-webchat/README.md)
- [PO decision and consolidated UAT](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/uat/consolidated-iterations-1-2.md)
- [Latest technical results](https://github.com/angie86-cmd/smid-compass-migration/blob/fa60d97b172062cf0f4bb9fee3f60b2b5cd93706/docs/validation/mvp/testing/iteration-1/results.md)

The implementation branches remain separate from main; the documents below retain the planning and validation history. / Las ramas de implementación siguen separadas de main; se conserva el historial documental.

## MVP and pilot

- [MVP and Linktree pilot plan](plans/compass-mvp-pilot.md)
- [DEV baseline assessment](validation/mvp-baseline.md)
- [MVP scope and use cases](specs/mvp/scope-and-use-cases.md)
- [Draft MVP requirements](specs/mvp/requirements.md)
- [Testing strategy and governance](validation/testing-strategy.md) (iteration 1 alignment: [strategy-alignment.md](validation/mvp/testing/iteration-1/strategy-alignment.md))
- [MVP test plan](validation/mvp/test-plan.md)
- [MVP test cases](validation/mvp/test-cases.md)
- [MVP traceability](validation/mvp/traceability.md)
- [MVP verification records](validation/mvp/results/record-template.md)
- [MVP release review](validation/mvp/release-readiness.md)
- [DEV user checklist](../modernization/agent-framework/validation/pruebas-de-usuario.md)

## Migration history

- [architecture/target-migration-architecture-v1.md](architecture/target-migration-architecture-v1.md) — approved parity-focused target architecture for the nonprofit DEV reconstruction.
- [plans/nonprofit-migration-plan-v1.md](plans/nonprofit-migration-plan-v1.md) — the current phased migration plan.
- [migration-plan.md](migration-plan.md) — superseded by `plans/nonprofit-migration-plan-v1.md`; kept for history.
- [decisions.md](decisions.md) — architecture decision log.
