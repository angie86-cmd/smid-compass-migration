"""SAF-002.1 on the real Hosted server with controlled (injected) failures.

Label: Hosted-local with TEST DOUBLES. The real ResponsesHostServer, the real
input sanitizer and the real fallback run; only the workflow is a stub (no
Azure). Each case asserts the client-visible result, not just "no exception".

Run:  PYTHONPATH=src python -m unittest tests/mvp/test_hosted_fallback.py -v
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("PYTHONUTF8", "1")
# Keep host state out of ~/.agentserver. Keep the path short: Windows MAX_PATH (260)
# breaks the host's long state file names with deep temp directories.
os.environ["AGENTSERVER_STATE_ROOT"] = tempfile.mkdtemp(prefix="as")

from agent_framework import WorkflowBuilder, WorkflowContext, executor  # noqa: E402
from starlette.testclient import TestClient  # noqa: E402

from smid_compass import guards  # noqa: E402
from smid_compass.host import build_server  # noqa: E402

INTERNAL_DETAIL = "INTERNAL-DETAIL-SHOULD-NEVER-REACH-CLIENT"
OK_TEXT = "respuesta normal de prueba"
PARTIAL_TEXT = "PARTIAL-TEXT-ALREADY-STREAMED"


def _late_workflow():
    @executor(id="late_first")
    async def first(text: str, ctx: WorkflowContext[str, str]) -> None:
        await ctx.yield_output(PARTIAL_TEXT)  # the client already received this text
        await ctx.send_message("next")

    @executor(id="late_second")
    async def second(text: str, ctx: WorkflowContext[None, str]) -> None:
        raise RuntimeError(INTERNAL_DETAIL)  # fails after output was streamed

    return WorkflowBuilder(start_executor=first, name="stub-late").add_edge(first, second).build()


def _workflow(kind):
    if kind == "late_error":
        return _late_workflow()
    @executor(id=f"stub_{kind}")
    async def stub(text: str, ctx: WorkflowContext[None, str]) -> None:
        if kind == "executor_error":
            raise RuntimeError(INTERNAL_DETAIL)  # simulates a model/tool failure mid-workflow
        await ctx.yield_output(OK_TEXT)

    return WorkflowBuilder(start_executor=stub, name=f"stub-{kind}").build()


def factory_for(kind):
    if kind == "factory_error":
        def factory(request):
            raise RuntimeError(INTERNAL_DETAIL)  # simulates a failure while building the graph/agents
        return factory
    return lambda request: _workflow(kind)


def _texts(response_json):
    return [c.get("text") for o in response_json.get("output", []) for c in o.get("content", []) if c.get("type") == "output_text"]


def _sse(raw):
    events = []
    for block in raw.split("\n\n"):
        data = [line[5:].strip() for line in block.splitlines() if line.startswith("data:")]
        if data and data[0] != "[DONE]":
            events.append(json.loads(data[0]))
    return events


class HostedFallbackTests(unittest.TestCase):
    def post(self, kind, message, stream):
        with TestClient(build_server(workflow=factory_for(kind), notice=False)) as client:  # notice has its own tests
            r = client.post("/responses", json={"input": message, "stream": stream})
            return r

    def assert_fallback(self, texts, lang):
        self.assertEqual(texts, [guards.fallback_reply(lang)])
        self.assertNotIn(INTERNAL_DETAIL, json.dumps(texts))

    def test_control_normal_response_still_works(self):  # regression: no fallback when nothing fails
        r = self.post("ok", "como saco el pasaporte", stream=False)
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["status"], "completed")
        self.assertEqual(_texts(body), [OK_TEXT])

    def test_executor_failure_non_streaming(self):  # SAF-002.1
        r = self.post("executor_error", "como saco el pasaporte para mi hijo", stream=False)
        body = r.json()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(body["status"], "completed")
        self.assertIsNone(body.get("error"))
        self.assert_fallback(_texts(body), "es")
        self.assertNotIn(INTERNAL_DETAIL, r.text)

    def test_executor_failure_streaming(self):  # SAF-002.1
        r = self.post("executor_error", "como saco el pasaporte para mi hijo", stream=True)
        events = _sse(r.text)
        types = [e["type"] for e in events]
        self.assertEqual(types[-1], "response.completed")
        self.assertNotIn("response.failed", types)
        done = [e for e in events if e["type"] == "response.output_text.done"]
        self.assertEqual([e["text"] for e in done], [guards.fallback_reply("es")])
        seqs = [e["sequence_number"] for e in events]
        self.assertEqual(seqs, sorted(set(seqs)), "sequence numbers must be unique and increasing")
        self.assertEqual(_texts(events[-1]["response"]), [guards.fallback_reply("es")])
        self.assertNotIn(INTERNAL_DETAIL, r.text)

    def test_factory_failure_non_streaming_and_streaming(self):  # SAF-002.1 (failure before the graph exists)
        for stream in (False, True):
            r = self.post("factory_error", "wie bekomme ich einen Pass? ich bin neu und will das wissen", stream=stream)
            if stream:
                events = _sse(r.text)
                self.assertEqual(events[-1]["type"], "response.completed")
                self.assertNotIn("response.failed", [e["type"] for e in events])
                texts = [e["text"] for e in events if e["type"] == "response.output_text.done"]
            else:
                body = r.json()
                self.assertEqual(body["status"], "completed")
                texts = _texts(body)
            self.assert_fallback(texts, "de")
            self.assertNotIn(INTERNAL_DETAIL, r.text)

    def test_late_failure_during_streaming(self):  # SAF-002.1: failure AFTER text was already streamed
        r = self.post("late_error", "como saco el pasaporte para mi hijo", stream=True)
        events = _sse(r.text)
        types = [e["type"] for e in events]
        self.assertEqual(types[-1], "response.completed")
        self.assertNotIn("response.failed", types)
        self.assertEqual(types.count("response.created"), 1)
        self.assertEqual(types.count("response.output_item.added"), types.count("response.output_item.done"), "every item opened is closed")
        done = [e["text"] for e in events if e["type"] == "response.output_text.done"]
        self.assertEqual(done, [PARTIAL_TEXT, guards.fallback_reply("es")], "partial text closed, then the fixed fallback")
        seqs = [e["sequence_number"] for e in events]
        self.assertEqual(seqs, sorted(set(seqs)))
        self.assertEqual(_texts(events[-1]["response"])[-1], guards.fallback_reply("es"))
        self.assertNotIn(INTERNAL_DETAIL, r.text)

    def test_late_failure_non_streaming(self):  # same failure, no streaming: only the fallback is returned
        r = self.post("late_error", "como saco el pasaporte para mi hijo", stream=False)
        body = r.json()
        self.assertEqual(body["status"], "completed")
        self.assertEqual(_texts(body)[-1], guards.fallback_reply("es"))
        self.assertNotIn(INTERNAL_DETAIL, r.text)

    def test_blocked_input_reaches_stub_workflow_as_sentinel_through_host(self):  # host wiring; the guard text itself is covered in Hosted-local
        r = self.post("ok", "   ", stream=False)
        self.assertEqual(r.json()["status"], "completed")
        self.assertEqual(_texts(r.json()), [OK_TEXT])  # stub workflow receives the guard sentinel and answers

    def test_wrapper_fails_loudly_if_library_shape_changes(self):
        from smid_compass.fallback import install_safe_fallback

        class Bare:
            pass

        with self.assertRaises(RuntimeError):
            install_safe_fallback(Bare())


if __name__ == "__main__":
    unittest.main()
