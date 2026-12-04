"""OPS-001 / PRV-003: the container's own telemetry connection (defect D-2).

Run:  PYTHONPATH=src python -m unittest tests/mvp/test_telemetry_config.py -v
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
os.environ["AGENTSERVER_STATE_ROOT"] = tempfile.mkdtemp(prefix="as")

from smid_compass.host import configure_telemetry_env  # noqa: E402

CS = "InstrumentationKey=00000000-0000-0000-0000-000000000000;IngestionEndpoint=https://example.invalid/"


class TelemetryEnvTests(unittest.TestCase):
    def test_own_connection_string_wins_over_the_empty_platform_value(self):  # TC-I1-28
        env = {"APPLICATIONINSIGHTS_CONNECTION_STRING": "", "SMID_APPINSIGHTS_CONNECTION_STRING": CS}
        self.assertEqual(configure_telemetry_env(env), CS)
        self.assertEqual(env["APPLICATIONINSIGHTS_CONNECTION_STRING"], CS)

    def test_empty_platform_value_is_removed_when_there_is_no_own_string(self):  # the "Invalid connection string" failure
        env = {"APPLICATIONINSIGHTS_CONNECTION_STRING": ""}
        self.assertIsNone(configure_telemetry_env(env))
        self.assertNotIn("APPLICATIONINSIGHTS_CONNECTION_STRING", env)

    def test_platform_value_is_kept_when_present_and_no_own_string(self):
        env = {"APPLICATIONINSIGHTS_CONNECTION_STRING": CS}
        configure_telemetry_env(env)
        self.assertEqual(env["APPLICATIONINSIGHTS_CONNECTION_STRING"], CS)

    def test_message_content_capture_stays_off(self):  # PRV-003.2/.3
        self.assertEqual(os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"], "false")


if __name__ == "__main__":
    unittest.main()
