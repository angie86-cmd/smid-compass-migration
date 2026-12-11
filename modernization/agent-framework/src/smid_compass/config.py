"""Configuration and Foundry agent identity for the SMID Compass Agent Framework
modernization. Values here match the live nonprofit DEV agents validated in
Phase 6/Phase 8 (see ../../../docs/validation/phase-8-parity-validation.md).
Agent prompts/instructions/tools are NOT duplicated here — the real agents are
invoked live in Foundry by name and version.
"""

import os

FOUNDRY_PROJECT_ENDPOINT = os.environ.get(
    "FOUNDRY_PROJECT_ENDPOINT",
    "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass",
)

# Live nonprofit DEV agent name -> version, as validated in Phase 6/8.
# Do not recreate these agents; this is a reference to the existing live resources.
# These pins are what the flow invokes: a new prompt version has no effect until pinned here and redeployed
# (agents/*.instructions.md, scripts/apply_agent_prompts.py, TC-I1-60).
AGENT_VERSIONS = {
    "SMID-RouterAgent": "11",
    "SMID-PassGuide": "29",
    "SMID-WorkshopGuide": "10",
    "SMID-WebAgent": "7",
    "SMID-SafetyAgent": "15",
    "OutOfScopeAgent": "9",
}
