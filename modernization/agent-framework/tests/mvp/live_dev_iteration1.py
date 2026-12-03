"""Iteration 1 live checks against the DEV Foundry agents (opt-in; never PROD).

Run:  PYTHONPATH=src PYTHONUTF8=1 .venv/Scripts/python tests/mvp/live_dev_iteration1.py
Needs `az login` on the DEV tenant. Fixtures: docs/validation/mvp/testing/iteration-1/fixtures/agent-inputs.json.
Writes docs/validation/mvp/testing/iteration-1/evidence/dev-runner.json
containing metadata only (case id, guard, nodes, counts, flags, 60-char excerpt):
no full messages and no identifiers (PRV-003).
"""

import asyncio, json, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from smid_compass.mvp_runner import run_mvp  # noqa: E402

FIX = ROOT.parents[1] / "docs" / "validation" / "mvp" / "testing" / "iteration-1"
CASES = json.loads((FIX / "fixtures" / "agent-inputs.json").read_text(encoding="utf-8"))["cases"]
MARKERS = sorted({m for c in CASES for m in c.get("markers", [])})


async def main():
    rows = []
    for case in CASES:
        cid, msg, kind = "L_" + case["id"], case["input"], case.get("route", case["kind"])
        r = await run_mvp(msg)
        joined = "\n".join(r["visible"])
        rows.append({
            "case": cid, "kind": kind, "guard": r["guard"], "error_type": r["error_type"],
            "visible_count": len(r["visible"]), "node_sequence": r["node_sequence"],
            "router_json_visible": any(v.lstrip().startswith('{"route"') for v in r["visible"]),
            "marker_in_output": any(m in joined for m in MARKERS),
            "excerpt": joined[:60].replace("\n", " "),
        })
        print(rows[-1])
    import subprocess
    from smid_compass.config import AGENT_VERSIONS
    sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    out = {"path": "local mvp_runner (guard + MVP workflow YAML) calling live DEV agents; NOT the Hosted Agent",
           "code_commit_base": sha, "agent_versions": AGENT_VERSIONS, "date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "environment": "DEV (smid-compass-dev-a5bc33, project smid-compass)", "rows": rows}
    p = FIX / "evidence" / "dev-runner.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", p)

asyncio.run(main())
