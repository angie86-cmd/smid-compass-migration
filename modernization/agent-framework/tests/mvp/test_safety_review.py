"""D-8 and D-6 follow-up. No Azure.

TC-I1-64: what each agent of the real workflow receives (the cause of D-8: the SafetyAgent had no input of its own).
TC-I1-67: failures of the checkpoint store (retry bound of the storage client; safe reply through the real host).
TC-I1-68: what the real host writes to its checkpoints after an identifier was sent (local state files stand in for
the Foundry state store, which cannot be read in Azure DEV; supporting evidence for TC-I1-40, not a replacement).
"""

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
# Short path: Windows MAX_PATH breaks the host's state file names. Shared with test_hosted_fallback when both run.
os.environ.setdefault("AGENTSERVER_STATE_ROOT", tempfile.mkdtemp(prefix="as"))

from smid_compass.mvp_runner import MVP_WORKFLOW_YAML_PATH  # noqa: E402


def declarative():
    try:
        from agent_framework.declarative import WorkflowFactory
    except Exception as exc:  # declarative extra / .NET not installed
        raise unittest.SkipTest(f"declarative stack unavailable: {type(exc).__name__}")
    return WorkflowFactory


def fake_agents(route, received, draft="DRAFT", needs_web=False):
    """The real Agent class (the host rejects anything else) on a fake model client that records what it is sent."""
    from agent_framework import Agent, BaseChatClient, ChatResponse, Message

    class Client(BaseChatClient):
        STORES_BY_DEFAULT = False

        def __init__(self, name, reply):
            super().__init__()
            self.agent_name, self.reply = name, reply

        def _inner_get_response(self, *, messages, stream, options, **kwargs):
            received[self.agent_name] = [(str(m.role), m.text) for m in messages]

            async def go():
                return ChatResponse(messages=[Message(role="assistant", contents=[self.reply])])

            return go()

    web = json.dumps({"status": "verified", "findings": "WEB-FINDINGS", "sources": "SAIME: https://example.invalid/x"})
    replies = {"SMID-RouterAgent": json.dumps({"route": route, "needs_web": needs_web, "reason": "ROUTER-REASON"}), "SMID-PassGuide": draft,
               "SMID-WebAgent": web,
               "SMID-WorkshopGuide": draft, "SMID-SafetyAgent": "REVIEWED", "OutOfScopeAgent": "REDIRECT"}
    return {n: Agent(client=Client(n, r), name=n, default_options={"store": False}) for n, r in replies.items()}


def mvp_workflow(route, received=None, needs_web=False):
    return declarative()(agents=fake_agents(route, {} if received is None else received, needs_web=needs_web)).create_workflow_from_yaml_path(MVP_WORKFLOW_YAML_PATH)


def reply_texts(body):
    return [c.get("text") for o in body.get("output", []) for c in o.get("content", []) if c.get("type") == "output_text"]


class ReviewInputTests(unittest.TestCase):
    QUESTION = "Perdí mi pasaporte\n\n[Answer language: Spanish]"

    def run_workflow(self, route):
        received = {}
        workflow = mvp_workflow(route, received)

        async def go():
            async for _ in workflow.run(self.QUESTION, stream=True):
                pass

        asyncio.run(go())
        return received

    def test_safety_agent_receives_only_the_draft_as_its_input(self):
        for route in ("passport", "workshop"):
            self.assertEqual(self.run_workflow(route)["SMID-SafetyAgent"], [("user", "DRAFT")], route)

    def test_answering_agents_receive_the_question_not_the_router_json(self):
        for route, name in (("passport", "SMID-PassGuide"), ("workshop", "SMID-WorkshopGuide"), ("out_of_scope", "OutOfScopeAgent")):
            self.assertEqual(self.run_workflow(route)[name], [("user", self.QUESTION)], route)

    def test_a_later_turn_carries_the_earlier_turns_as_data_and_the_safety_agent_still_only_the_draft(self):  # FUN-001.2
        from starlette.testclient import TestClient
        from smid_compass.host import build_server
        declarative()
        received = {}
        with TestClient(build_server(workflow=lambda request: mvp_workflow("passport", received), notice=False)) as client:
            first = client.post("/responses", json={"input": "primera pregunta", "agent_session_id": "s9911"}).json()
            client.post("/responses", json={"input": "segunda pregunta", "previous_response_id": first["id"], "agent_session_id": "s9911"})
        (role, text), = received["SMID-PassGuide"]
        self.assertEqual(role, "user")
        self.assertTrue(text.startswith("segunda pregunta\n\n[Earlier in this conversation"), text)
        self.assertIn("User: primera pregunta", text)
        self.assertIn("Assistant: REVIEWED", text)
        self.assertEqual(received["SMID-SafetyAgent"], [("user", "DRAFT")])


class StorageFailureTests(unittest.TestCase):
    """The host's storage timeouts rely on the SDK's retry. This fixes how often it retries, so the worst case is known."""

    def attempts(self, method):
        from azure.core.exceptions import ServiceResponseTimeoutError
        from azure.core.pipeline.transport import AsyncHttpTransport
        from azure.core.rest import HttpRequest
        from azure.ai.agentserver.core.storage._client import FoundryStorageClient
        from azure.ai.agentserver.core.storage._endpoint import FoundryStorageEndpoint

        calls = []

        class Stalling(AsyncHttpTransport):
            async def send(self, request, **kwargs):
                calls.append(request.method)
                raise ServiceResponseTimeoutError("stalled")

            async def open(self): pass
            async def close(self): pass
            async def __aexit__(self, *a): pass
            async def sleep(self, seconds): pass  # retry back-off

        class Token:
            async def get_token(self, *scopes, **kwargs):
                from azure.core.credentials import AccessToken
                return AccessToken("t", 4102444800)

        client = FoundryStorageClient(Token(), FoundryStorageEndpoint.from_endpoint("https://example.invalid/api/projects/x"), transport=Stalling())

        async def go():
            with self.assertRaises(ServiceResponseTimeoutError):
                await client._send_storage_request(HttpRequest(method, "https://example.invalid/api/projects/x/storage/item"))

        asyncio.run(go())
        return len(calls)

    def test_a_stalled_checkpoint_write_is_retried_and_then_reported(self):
        self.assertEqual(self.attempts("PUT"), 4)   # checkpoint saves: worst case 4 x 30 s read timeout
        self.assertEqual(self.attempts("POST"), 1)  # creations are not repeated: they fail at the first timeout

    def test_checkpoint_failure_gives_the_safe_reply(self):
        from azure.core.exceptions import ServiceResponseTimeoutError
        from starlette.testclient import TestClient
        from agent_framework_foundry_hosting._state_store import FoundryCheckpointStore
        from smid_compass import guards
        from smid_compass.host import build_server
        declarative()
        saves = []

        async def failing_save(store, checkpoint):
            saves.append(1)
            raise ServiceResponseTimeoutError("INTERNAL-STORE-DETAIL")

        with mock.patch.object(FoundryCheckpointStore, "save", failing_save):
            for stream in (False, True):
                with TestClient(build_server(workflow=lambda request: mvp_workflow("passport"), notice=False)) as client:
                    r = client.post("/responses", json={"input": "como saco el pasaporte para mi hijo", "stream": stream})
                self.assertEqual(r.status_code, 200)
                if stream:
                    events = [json.loads(line[6:]) for line in r.text.splitlines() if line.startswith("data: {")]
                    self.assertEqual(events[-1]["type"], "response.completed")
                    body = events[-1]["response"]
                else:
                    body = r.json()
                    self.assertEqual(body["status"], "completed")
                self.assertEqual(reply_texts(body), [guards.fallback_reply("es")])
                self.assertNotIn("INTERNAL-STORE-DETAIL", r.text)
                self.assertNotIn("response.failed", r.text)
        self.assertTrue(saves, "the host did not try to save a checkpoint: the case proves nothing")


class CheckpointContentTests(unittest.TestCase):
    IDENTIFIERS = ("Z55443322", "persona.sintetica@example.org")
    MARKER = "TALLER-MARCADOR-6120"

    def test_checkpoints_hold_the_allowed_marker_but_no_identifier(self):
        from starlette.testclient import TestClient
        from agent_framework_foundry_hosting._state_store import FoundryCheckpointStore
        from smid_compass.host import build_server
        declarative()
        saved, original = [], FoundryCheckpointStore.save

        async def spy(store, checkpoint):
            from agent_framework._workflows._checkpoint_encoding import encode_checkpoint_value
            saved.append(json.dumps(encode_checkpoint_value(checkpoint.to_dict()), default=str))  # exactly what is stored
            return await original(store, checkpoint)

        with mock.patch.object(FoundryCheckpointStore, "save", spy):
            with TestClient(build_server(workflow=lambda request: mvp_workflow("workshop"), notice=False)) as client:
                first = client.post("/responses", json={"input": f"que talleres hay? {self.MARKER}", "agent_session_id": "s6120"}).json()
                second = client.post("/responses", json={"input": f"mi pasaporte es {self.IDENTIFIERS[0]} y mi correo {self.IDENTIFIERS[1]}",
                                                         "previous_response_id": first["id"], "agent_session_id": "s6120"}).json()
        self.assertEqual(reply_texts(first), ["REVIEWED"])  # the workflow really ran, no fallback
        self.assertEqual((second["status"], len(reply_texts(second))), ("completed", 1))
        self.assertNotIn("no puedo responder", reply_texts(second)[0])
        files = [p.read_bytes().decode("utf-8", "ignore") for p in Path(os.environ["AGENTSERVER_STATE_ROOT"]).rglob("*") if p.is_file()]
        self.assertTrue(any(self.MARKER in c for c in saved), "positive control: checkpoints must be readable")
        for identifier in self.IDENTIFIERS:
            self.assertFalse(any(identifier in c for c in saved + files), identifier)


if __name__ == "__main__":
    unittest.main()
