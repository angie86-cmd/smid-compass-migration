"""TC-I1-29: regressions for the UAT defects of 2026-12-08 (D-4, D-5, D-7). No Azure."""

import os
import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))

from run_mvp_tests import LABEL_RE  # noqa: E402


def distro_kwargs(environ):
    """What the hosting library asks the OpenTelemetry distro for, in a hosted environment with `environ`."""
    from azure.ai.agentserver.core import _tracing

    with mock.patch.dict(os.environ, environ, clear=True), mock.patch("microsoft.opentelemetry.use_microsoft_opentelemetry") as distro:
        _tracing._setup_distro_export(resource=None, span_processors=[], metric_readers=[], log_record_processors=[],
                                      connection_string="InstrumentationKey=00000000-0000-0000-0000-000000000000")
    return distro.call_args.kwargs


class Agent365ExportTests(unittest.TestCase):
    PLATFORM = {"FOUNDRY_HOSTING_ENVIRONMENT": "hosted", "FOUNDRY_AGENT365_TRACING_ENABLED": "true"}

    def test_platform_setting_alone_enables_the_second_exporter(self):  # control: reproduces D-4
        self.assertTrue(distro_kwargs(self.PLATFORM).get("enable_a365"))

    def test_host_configuration_leaves_only_azure_monitor(self):
        from smid_compass.host import configure_telemetry_env

        environ = dict(self.PLATFORM)
        configure_telemetry_env(environ)
        kwargs = distro_kwargs(environ)
        self.assertNotIn("enable_a365", kwargs)
        self.assertTrue(kwargs["enable_azure_monitor"])


class OutputContractTests(unittest.TestCase):
    def test_only_the_json_agent_has_a_response_object(self):
        from smid_compass.mvp_runner import MVP_WORKFLOW_YAML_PATH

        found = []

        def walk(node):
            if isinstance(node, dict):
                if node.get("kind") == "InvokeAzureAgent" and "responseObject" in node.get("output", {}):
                    found.append(node["agent"]["name"])
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(yaml.safe_load(MVP_WORKFLOW_YAML_PATH.read_text(encoding="utf-8")))
        self.assertEqual(found, ["SMID-RouterAgent"])


class LanguageLabelTests(unittest.TestCase):
    def test_detector(self):
        for text in ("SPANISH:\n1. Hola", "texto\n\n**GERMAN:**\n1. Hallo", "### German\nHallo"):
            self.assertTrue(LABEL_RE.search(text), text)
        for text in ("Cursos para personas Spanish speaking", "1. Respuesta corta", "Germany: consulado de Venezuela"):
            self.assertFalse(LABEL_RE.search(text), text)

    def test_prompts_do_not_ask_for_labels(self):
        for file in (ROOT / "agents").glob("*.instructions.md"):
            self.assertIsNone(LABEL_RE.search(file.read_text(encoding="utf-8")), file.name)


class CheckpointCredentialTests(unittest.IsolatedAsyncioTestCase):
    async def test_checkpoint_operations_reuse_one_credential(self):
        from agent_framework_foundry_hosting import _state_store
        from smid_compass.checkpoints import SharedCredentialCheckpointProvider

        store = SharedCredentialCheckpointProvider().get_store_for_scope(scope=None, context_id="ctx", platform_context=None)
        with mock.patch.object(_state_store.FoundryStateStore, "get_or_create", new=mock.AsyncMock()) as opened:
            await store._get_store()
            await store._get_store()
        first, second = (call.kwargs for call in opened.call_args_list)
        self.assertIsNotNone(first["credential"])
        self.assertIs(first["credential"], second["credential"])
        self.assertTrue(first["user_isolation"])


class CredentialTests(unittest.TestCase):
    def test_one_credential_per_process(self):
        from smid_compass import agents

        self.assertIs(agents._shared_credential(), agents._shared_credential())


if __name__ == "__main__":
    unittest.main()
