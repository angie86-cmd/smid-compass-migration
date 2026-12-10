"""Create new versions of the DEV prompt agents from agents/<name>.instructions.md.

  python scripts/apply_agent_prompts.py          # shows which agents differ (no write)
  python scripts/apply_agent_prompts.py --apply  # creates the next version of each agent that differs

IMPORTANT: the flow invokes the versions pinned in src/smid_compass/config.py, not the latest one. A new
version has no effect until it is pinned there and the Hosted Agent is redeployed (TC-I1-60 checks it).
What this script owns, per agent: instructions, tools, tool_choice, output format and the guardrail policy (every
agent carries the SMID one). The model (GPT-6.1-terra since 2026-12-10, which accepts no temperature: none is set) is copied from the current latest version (a new agent copies PassGuide's).
Previous versions stay in Foundry (rollback: pin the old number and redeploy). Needs `az login`. DEV only.
"""
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

PROJECT = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass"
AGENTS = Path(__file__).resolve().parents[1] / "agents"
TEMPLATE_AGENT = "SMID-PassGuide"  # model and guardrail policy for every agent; also the base of a new agent

JSON_FORMAT = lambda name, schema: {"format": {"type": "json_schema", "name": name, "strict": True, "schema": schema}}  # noqa: E731
OBJECT = lambda props: {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}  # noqa: E731

# Least privilege (SEC-001, Product Owner decision 2026-12-09): the tools below are EXACTLY what each agent holds. Only the web
# agent searches the web; the agents that answer or review hold none, so web text reaches them only as labelled data.
DESIRED = {
    "SMID-RouterAgent": {
        "tools": [],
        "text": JSON_FORMAT("smid_router_output", OBJECT({
            "route": {"type": "string", "enum": ["passport", "workshop", "out_of_scope"]},
            "needs_web": {"type": "boolean"},
            "reason": {"type": "string"}})),
    },
    "SMID-WebAgent": {
        "tools": [{"type": "web_search"}], "tool_choice": "required",
        "text": JSON_FORMAT("smid_web_output", OBJECT({
            "status": {"type": "string", "enum": ["verified", "unverified"]},
            "findings": {"type": "string"},
            "sources": {"type": "string"}})),
    },
    "SMID-SafetyAgent": {"tools": []},  # a reviewer must copy, not create (D-8)
    "SMID-PassGuide": {"tools": "file_search_only"},
    "SMID-WorkshopGuide": {"tools": "file_search_only"},
    "OutOfScopeAgent": {"tools": []},
}


def api(method, path, body=None):
    token = subprocess.run(["az", "account", "get-access-token", "--resource", "https://ai.azure.com", "--query", "accessToken", "-o", "tsv"],
                           capture_output=True, text=True, shell=(sys.platform == "win32")).stdout.strip()
    req = urllib.request.Request(f"{PROJECT}{path}?api-version=v1", method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"authorization": "Bearer " + token, "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def latest(name):
    try:
        return api("GET", f"/agents/{name}")["versions"]["latest"]
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def wanted_definition(name, current, instructions, template):
    """The definition this agent should have, built from its current one (or the template's, for a new agent)."""
    definition = dict((current or template)["definition"])
    wish = DESIRED[name]
    definition["instructions"] = instructions
    definition["rai_config"] = template["definition"]["rai_config"]
    for key in ("temperature", "tool_choice", "text"):
        if key in wish:
            definition[key] = wish[key]
    if wish["tools"] == "file_search_only":  # keep the guide's own knowledge-base binding, drop anything else (least privilege)
        definition["tools"] = [t for t in definition.get("tools", []) if t.get("type") == "file_search"]
    else:
        definition["tools"] = wish["tools"]
    if current is None:  # new agent: nothing of the template's guide-specific settings carries over
        definition["tools"] = [] if wish["tools"] == "file_search_only" else wish["tools"]
        for key in ("tool_choice", "text", "temperature", "top_p"):
            if key not in wish:
                definition.pop(key, None)
    return definition


def same(a, b):
    norm = lambda d: {**d, "instructions": d["instructions"].replace("\r\n", "\n").strip()}  # noqa: E731
    return norm(a) == norm(b)


def main():
    template = latest(TEMPLATE_AGENT)
    for file in sorted(AGENTS.glob("*.instructions.md")):
        name = file.name.split(".")[0]
        current = latest(name)
        definition = wanted_definition(name, current, file.read_text(encoding="utf-8"), template)
        if current and same(current["definition"], definition):
            print(f"{name}: latest version {current['version']}; definition identical")
            continue
        print(f"{name}: latest version {current['version'] if current else 'none (new agent)'}; definition DIFFERS")
        if "--apply" not in sys.argv:
            continue
        created = api("POST", f"/agents/{name}/versions", {"definition": definition, "metadata": (current or {}).get("metadata", {})})
        print(f"{name}: created version {created['version']}")


if __name__ == "__main__":
    main()
