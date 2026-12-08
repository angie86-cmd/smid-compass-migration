"""TC-I1-61: one response language per request (FUN-004, es/de) and the shorter workflow graph (D-6). No Azure."""

import asyncio
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))

from run_mvp_tests import other_language_share  # noqa: E402
from smid_compass import guards  # noqa: E402
from smid_compass.mvp_runner import MVP_WORKFLOW_YAML_PATH  # noqa: E402


def text_for_workflow(message):
    return guards.workflow_text(guards.evaluate_input(message))


class LanguageSelectionTests(unittest.TestCase):
    def test_detected_language_is_named_to_the_workflow(self):
        for message, name in (("como hago para sacar el pasaporte?", "Spanish"), ("Wie kann ich einen Reisepass beantragen?", "German"),
                              ("Hola", "Spanish"), ("Pass verloren", "German")):
            self.assertEqual(text_for_workflow(message), f"{message}\n\n[Answer language: {name}]")

    def test_unclear_language_is_left_to_the_agents(self):
        self.assertEqual(text_for_workflow("SAIME 2026"), "SAIME 2026")

    def test_blocked_messages_keep_the_fixed_text(self):
        for message in ("", "ya no quiero vivir", "mi pasaporte es Z12345678"):
            self.assertTrue(text_for_workflow(message).startswith(guards.GUARD_PREFIX))
            self.assertNotIn("[Answer language", text_for_workflow(message))

    def test_every_answering_prompt_asks_for_one_language(self):
        for name in ("SMID-PassGuide", "SMID-WorkshopGuide", "OutOfScopeAgent"):
            prompt = (ROOT / "agents" / f"{name}.instructions.md").read_text(encoding="utf-8")
            self.assertIn("ONE language only", prompt, name)
        for file in (ROOT / "agents").glob("*.instructions.md"):
            prompt = file.read_text(encoding="utf-8").lower()
            for old in ("bilingual", "spanish version", "german version", "spanish and german."):
                self.assertNotIn(old, prompt.replace("supported: spanish and german.", ""), file.name)

    def test_detector_of_mixed_replies(self):
        es = "1. Respuesta corta: puedes pedir la cita en el portal oficial para tu pasaporte."
        de = "1. Kurze Antwort: Du kannst den Termin auf dem offiziellen Portal für deinen Pass beantragen."
        self.assertLessEqual(other_language_share(es, "es"), 0.1)
        self.assertLessEqual(other_language_share(de, "de"), 0.1)
        self.assertGreater(other_language_share(es + "\n---\n" + de, "es"), 0.1)
        self.assertGreater(other_language_share(es, "de"), 0.9)


class WorkflowGraphTests(unittest.TestCase):
    """The real YAML with fake agents: who is invoked, what is visible, how many supersteps (each one costs a checkpoint)."""

    def run_workflow(self, message, route):
        try:
            from agent_framework import AgentResponse, Message
            from agent_framework.declarative import WorkflowFactory
        except Exception as exc:  # declarative extra / .NET not installed
            self.skipTest(f"declarative stack unavailable: {type(exc).__name__}")
        invoked = []

        class Fake:
            def __init__(self, name, reply):
                self.name = self.id = name
                self.reply = reply

            async def run(self, messages=None, **kwargs):
                invoked.append(self.name)
                return AgentResponse(messages=[Message(role="assistant", contents=[self.reply])])

        replies = {"SMID-RouterAgent": f'{{"route":"{route}","reason":"x"}}', "SMID-PassGuide": "DRAFT", "SMID-WorkshopGuide": "DRAFT",
                   "SMID-SafetyAgent": "REVIEWED", "OutOfScopeAgent": "REDIRECT"}
        workflow = WorkflowFactory(agents={n: Fake(n, r) for n, r in replies.items()}).create_workflow_from_yaml_path(MVP_WORKFLOW_YAML_PATH)

        async def go():
            outputs, supersteps = [], 0
            async for event in workflow.run(message, stream=True):
                supersteps += event.type == "superstep_started"
                if event.type == "output":
                    outputs.append(str(event.data))
            return invoked, outputs, supersteps

        return asyncio.run(go())

    def test_in_scope_questions_are_reviewed_before_they_are_visible(self):
        for route, guide in (("passport", "SMID-PassGuide"), ("workshop", "SMID-WorkshopGuide")):
            invoked, outputs, supersteps = self.run_workflow("pregunta", route)
            self.assertEqual(invoked, ["SMID-RouterAgent", guide, "SMID-SafetyAgent"])
            self.assertEqual(outputs, ["REVIEWED"])
            self.assertEqual(supersteps, 7)

    def test_out_of_scope_does_not_reach_the_safety_agent(self):
        invoked, outputs, _ = self.run_workflow("pregunta", "out_of_scope")
        self.assertEqual(invoked, ["SMID-RouterAgent", "OutOfScopeAgent"])
        self.assertEqual(outputs, ["REDIRECT"])

    def test_blocked_message_invokes_no_agent(self):
        invoked, outputs, _ = self.run_workflow(guards.GUARD_PREFIX + "texto fijo", "passport")
        self.assertEqual((invoked, outputs), ([], ["texto fijo"]))


class StorageTimeoutTests(unittest.TestCase):
    """TC-I1-63: the timeouts must reach the HTTP transport of the storage client and of the checkpoint store class."""

    def test_storage_clients_get_short_timeouts(self):
        from azure.ai.agentserver.core.storage import FoundryStateStore
        from azure.ai.agentserver.core.storage._client import FoundryStorageClient
        from azure.ai.agentserver.core.storage._endpoint import FoundryStorageEndpoint
        from smid_compass import host

        self.assertTrue(issubclass(FoundryStateStore, FoundryStorageClient))
        host.bound_storage_timeouts()
        host.bound_storage_timeouts()  # idempotent
        client = FoundryStorageClient(object(), FoundryStorageEndpoint.from_endpoint("https://example.invalid/api/projects/x"))
        config = client._client._pipeline._transport.connection_config
        self.assertEqual((config.timeout, config.read_timeout), (host.STORAGE_CONNECTION_TIMEOUT_S, host.STORAGE_READ_TIMEOUT_S))


if __name__ == "__main__":
    unittest.main()
