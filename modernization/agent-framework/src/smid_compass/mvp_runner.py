"""MVP execution path: guard -> MVP workflow -> only approved visible output.

Used by the iteration-1 tests and by the CLI (`python -m smid_compass.mvp_runner "..."`).
host.py applies the same guard and workflow variant for the Hosted Agent.
"""

from __future__ import annotations

import asyncio
import logging
import sys
from pathlib import Path
from typing import Any

from .guards import audit_fields, evaluate_input, fallback_reply, workflow_text

MVP_WORKFLOW_YAML_PATH = Path(__file__).resolve().parents[2] / "workflows" / "SMID-compass-workflow.mvp.yaml"

audit_log = logging.getLogger("smid_compass.audit")


async def run_mvp(message: str | None, workflow_factory: Any = None) -> dict:
    """Run one turn. Returns {visible, guard, error_type, node_sequence}.

    `visible` is the list of user-facing strings. On any exception it is the
    fixed fallback; the exception TEXT is never returned or logged (it can echo
    user content), only its class name.
    `workflow_factory` is injectable for tests: a zero-arg callable returning an
    object with `run(text, stream=...)`; default builds the live workflow.
    """
    guard = evaluate_input(message)
    audit_log.info("request %s", audit_fields(message, guard))

    try:
        if workflow_factory is None:
            from agent_framework.declarative import WorkflowFactory

            from .agents import build_agent_registry

            factory = WorkflowFactory(agents=build_agent_registry())
            workflow = factory.create_workflow_from_yaml_path(MVP_WORKFLOW_YAML_PATH)
        else:
            workflow = workflow_factory()

        nodes: list[str] = []
        events = workflow.run(workflow_text(guard), stream=True, include_status_events=True)
        async for event in events:
            if getattr(event, "type", None) == "output" and getattr(event, "executor_id", None):
                nodes.append(event.executor_id)
        final = await events.get_final_response()
        visible = [str(o) for o in final.get_outputs()]
        if not visible:
            raise RuntimeError("workflow produced no visible output")
        return {"visible": visible, "guard": guard.code, "error_type": None, "node_sequence": nodes}
    except Exception as exc:  # noqa: BLE001 - SAF-002: any failure becomes the safe fallback
        audit_log.warning("failure %s", {**audit_fields(message, guard), "error_type": type(exc).__name__})
        return {
            "visible": [fallback_reply(guard.lang)],
            "guard": guard.code,
            "error_type": type(exc).__name__,
            "node_sequence": [],
        }


def main() -> None:
    result = asyncio.run(run_mvp(sys.argv[1] if len(sys.argv) > 1 else ""))
    print(f"guard={result['guard']} error_type={result['error_type']} nodes={result['node_sequence']}")
    for v in result["visible"]:
        print("---\n" + v)


if __name__ == "__main__":
    main()
