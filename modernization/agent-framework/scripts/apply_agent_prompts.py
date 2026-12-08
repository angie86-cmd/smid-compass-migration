"""Create new versions of the existing DEV prompt agents from agents/<name>.instructions.md.

  python scripts/apply_agent_prompts.py          # shows which agents differ (no write)
  python scripts/apply_agent_prompts.py --apply  # creates the next version of each agent that differs

IMPORTANT: the flow invokes the versions pinned in src/smid_compass/config.py, not the latest one. A new
version has no effect until it is pinned there and the Hosted Agent is redeployed (TC-I1-60 checks it).
Only the instructions change; model, tools and guardrail policy are copied from the current latest version.
Previous versions stay in Foundry (rollback: pin the old number and redeploy). Needs `az login`. DEV only.
"""
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

PROJECT = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass"
AGENTS = Path(__file__).resolve().parents[1] / "agents"


def api(method, path, body=None):
    token = subprocess.run(["az", "account", "get-access-token", "--resource", "https://ai.azure.com", "--query", "accessToken", "-o", "tsv"],
                           capture_output=True, text=True, shell=(sys.platform == "win32")).stdout.strip()
    req = urllib.request.Request(f"{PROJECT}{path}?api-version=v1", method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"authorization": "Bearer " + token, "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def main():
    for file in sorted(AGENTS.glob("*.instructions.md")):
        name = file.name.split(".")[0]
        current = api("GET", f"/agents/{name}")["versions"]["latest"]
        definition = dict(current["definition"])
        new = file.read_text(encoding="utf-8")
        same = definition["instructions"].replace("\r\n", "\n").strip() == new.strip()
        print(f"{name}: latest version {current['version']}; instructions {'identical' if same else 'DIFFER'}")
        if same or "--apply" not in sys.argv:
            continue
        definition["instructions"] = new
        created = api("POST", f"/agents/{name}/versions", {"definition": definition, "metadata": current.get("metadata", {})})
        print(f"{name}: created version {created['version']}")


if __name__ == "__main__":
    main()
