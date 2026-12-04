"""Create a new version of the existing DEV prompt agent SMID-SafetyAgent from agents/SMID-SafetyAgent.instructions.md.

  python scripts/apply_safety_prompt.py          # shows what would change (no write)
  python scripts/apply_safety_prompt.py --apply  # creates the next version; the workflow uses the latest

Only the instructions change; model, tools and guardrail policy are copied from the current latest version.
The previous version stays in Foundry (rollback: create a version from its definition, or pin it in the Foundry portal).
Needs `az login`. DEV only; never PROD.
"""
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

PROJECT = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass"
NAME = "SMID-SafetyAgent"
FILE = Path(__file__).resolve().parents[1] / "agents" / f"{NAME}.instructions.md"


def api(method, path, body=None):
    token = subprocess.run(["az", "account", "get-access-token", "--resource", "https://ai.azure.com", "--query", "accessToken", "-o", "tsv"],
                           capture_output=True, text=True, shell=(sys.platform == "win32")).stdout.strip()
    req = urllib.request.Request(f"{PROJECT}{path}?api-version=v1", method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"authorization": "Bearer " + token, "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def main():
    current = api("GET", f"/agents/{NAME}")["versions"]["latest"]
    definition = dict(current["definition"])
    new = FILE.read_text(encoding="utf-8")
    print(f"latest version {current['version']}; instructions {'identical' if definition['instructions'] == new else 'DIFFER'}; tools {definition.get('tools')}")
    if "--apply" not in sys.argv or definition["instructions"] == new:
        return
    definition["instructions"] = new
    created = api("POST", f"/agents/{NAME}/versions", {"definition": definition, "metadata": current.get("metadata", {})})
    print("created version", created["version"])


if __name__ == "__main__":
    main()
