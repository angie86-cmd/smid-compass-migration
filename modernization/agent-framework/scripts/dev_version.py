"""Show, pin or release the Hosted Agent version that serves the DEV endpoint (rollback).

  python scripts/dev_version.py show        # versions and which one the endpoint serves
  python scripts/dev_version.py pin 5       # route 100% of traffic to version 5 (rollback)
  python scripts/dev_version.py latest      # back to "@latest" (the normal state)

Changes only the endpoint's version selector of the existing DEV agent; no image,
no infrastructure. Needs `az login`. Never points at PROD. Verified 2026-12-03:
pin 5 served v5 behaviour, latest served v6 again.
"""
import json
import subprocess
import sys
import urllib.error
import urllib.request

AGENT_URL = ("https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass/agents/"
             "smid-compass-agent-framework")


def request(method, path="", body=None):
    token = subprocess.run(["az", "account", "get-access-token", "--resource", "https://ai.azure.com", "--query", "accessToken", "-o", "tsv"],
                           capture_output=True, text=True, shell=(sys.platform == "win32")).stdout.strip()
    req = urllib.request.Request(f"{AGENT_URL}{path}?api-version=v1", method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"content-type": "application/json", "authorization": "Bearer " + token})
    try:
        return json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:300]}")


def selector(agent):
    return agent["agent_endpoint"]["version_selector"]["version_selection_rules"][0]["agent_version"]


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "show"
    agent = request("GET")
    if cmd == "show":
        versions = request("GET", "/versions").get("data", [])
        print("endpoint serves:", selector(agent), "| latest:", agent["versions"]["latest"]["version"])
        print("versions:", ", ".join(f"{v['version']}({v['status']})" for v in versions))
        return
    if cmd not in ("pin", "latest") or (cmd == "pin" and len(argv) < 3):
        sys.exit(__doc__)
    target = argv[2] if cmd == "pin" else "@latest"
    endpoint = json.loads(json.dumps(agent["agent_endpoint"]))
    endpoint["version_selector"]["version_selection_rules"][0]["agent_version"] = target
    result = request("PATCH", body={"agent_endpoint": endpoint})
    print("endpoint now serves:", selector(result))


if __name__ == "__main__":
    main(sys.argv)
