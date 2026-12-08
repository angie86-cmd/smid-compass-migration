# SMID Compass MVP implementation plan

> **Working note:** We use AI-assisted agile development. Because this is an MVP, each sprint lasts at most two days. Track each sprint as **Not completed** or **Completed**.

Use the [MVP specification](../specs/mvp/requirements.md) as the source of truth. Implement and verify one end-to-end flow at a time. Link changes and evidence to the applicable requirement IDs.

| Sprint | Status | Implementation | Completion criteria |
| --- | --- | --- | --- |
| 1 — Privacy, safety, and transparency | Not completed | Implement privacy and AI notices, personal data handling, session isolation, telemetry controls, and safe fallback behavior. Added on 2026-12-08 (Product Owner): one response language per request for Spanish and German (FUN-004), to correct latency defect D-6. | Verify critical controls in DEV with synthetic data. Check what reaches the response, agent memory, telemetry, and web search. Record evidence for each verified control and document any gaps. |
| 2 — User flows and web search | Not completed | Add French and English to the one-response-language-per-request behavior (Spanish and German moved to sprint 1). Handle multiple questions, follow-ups, supported topics, and out-of-scope requests. Add verifiable citations and a fallback for unavailable sources. | Core flows pass in all four languages. Mixed requests are handled as specified. Citations support the relevant claims, and failed verification is disclosed. |
| 3 — Evaluation and release readiness | Not completed | Establish a baseline with the current model in DEV. Measure quality, latency, errors, token usage, and estimated cost under the approved load profiles. Compare an alternative using the same cases only if the baseline warrants it. | Document the model decision, verification evidence, and any release blockers. Record outstanding PROD checks in the [release review](../validation/mvp/release-readiness.md). Run PROD load checks only in an authorized window with synthetic traffic and a stop criterion. |

**Change record, 2026-12-08:** FUN-004 (Spanish and German) moved from sprint 2 to sprint 1. The prototype generated both languages in every answer as a deliberate choice for the project submission to Founderz; the operational MVP no longer needs it and it added latency and tokens.
