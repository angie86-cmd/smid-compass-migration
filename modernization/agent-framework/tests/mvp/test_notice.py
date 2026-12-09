"""Privacy and AI notice in the first reply (PRV-004/.1, PRV-005/.1/.3, GDPR-003, AIA-003).

Label: Hosted-local with TEST DOUBLES (real host, real notice and fallback wrappers, stub workflow).

Run:  PYTHONPATH=src python -m unittest tests/mvp/test_notice.py -v
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_hosted_fallback as hf  # noqa: E402  (sets the short state root, defines the stub workflows)
from starlette.testclient import TestClient  # noqa: E402

from smid_compass import guards  # noqa: E402
from smid_compass.host import build_server  # noqa: E402
from smid_compass.notice import SEPARATOR  # noqa: E402

ELEMENTS = {
    "ai": r"inteligencia artificial|künstlichen Intelligenz|artificial intelligence|intelligence artificielle",
    "informational": r"asistente informativo|Informationsassistent|informational assistant|assistant informatif",
    "no_personal_data": r"no utiliza datos personales|verwendet keine personenbezogenen Daten|does not use personal data|n'utilise pas de données personnelles",
    "contact": re.escape(guards.CONTACT_EMAIL),
    "gdpr": re.escape(guards.GDPR_URL),
}


class NoticeTextTests(unittest.TestCase):
    def test_notice_carries_every_required_element_in_all_four_languages(self):  # TC-I1-27
        for lang in guards.SUPPORTED:
            text = guards.notice_reply(lang)
            for name, pattern in ELEMENTS.items():
                self.assertRegex(text, pattern, f"{lang}: {name}")

    def test_unknown_language_shows_both_once(self):
        text = guards.notice_reply(None)
        self.assertEqual(text.count(guards.CONTACT_EMAIL), 2)  # one per language


class NoticeHostTests(unittest.TestCase):
    def post(self, kind, body):
        with TestClient(build_server(workflow=hf.factory_for(kind))) as client:
            return client.post("/responses", json=body)

    def full(self, lang, answer):
        return guards.notice_reply(lang) + SEPARATOR + answer

    def test_first_reply_non_streaming(self):  # TC-I1-27
        for text, lang in (("como saco el pasaporte para mi hijo", "es"), ("wie bekomme ich einen Pass? ich bin neu und will das wissen", "de")):
            body = self.post("ok", {"input": text}).json()
            self.assertEqual(hf._texts(body), [self.full(lang, hf.OK_TEXT)])

    def test_first_reply_streaming_is_consistent_everywhere(self):  # TC-I1-27
        events = hf._sse(self.post("ok", {"input": "como saco el pasaporte para mi hijo", "stream": True}).text)
        full = self.full("es", hf.OK_TEXT)
        deltas = "".join(e["delta"] for e in events if e["type"] == "response.output_text.delta")
        self.assertEqual(deltas, full)
        self.assertEqual([e["text"] for e in events if e["type"] == "response.output_text.done"], [full])
        self.assertEqual([e["part"]["text"] for e in events if e["type"] == "response.content_part.done"], [full])
        self.assertEqual(hf._texts(events[-1]["response"]), [full])
        seqs = [e["sequence_number"] for e in events]
        self.assertEqual(seqs, sorted(set(seqs)))
        self.assertEqual(events[-1]["type"], "response.completed")

    def test_one_message_item(self):  # the notice is part of the first message, not a second one
        body = self.post("ok", {"input": "como saco el pasaporte para mi hijo"}).json()
        self.assertEqual(len([o for o in body["output"] if o["type"] == "message"]), 1)

    def test_continuation_has_no_notice(self):  # TC-I1-27
        with TestClient(build_server(workflow=hf.factory_for("ok"))) as client:
            first = client.post("/responses", json={"input": "como saco el pasaporte para mi hijo", "agent_session_id": "notice-test"}).json()
            second = client.post("/responses", json={"input": "y si pierdo la cedula", "previous_response_id": first["id"], "agent_session_id": "notice-test"})
            self.assertEqual(hf._texts(second.json()), [hf.OK_TEXT])

    def test_assistant_turn_in_input_has_no_notice(self):  # clients that resend the history
        body = self.post("ok", {"input": [
            {"role": "user", "content": "como saco el pasaporte"},
            {"role": "assistant", "content": "respuesta anterior"},
            {"role": "user", "content": "y la cedula"},
        ]}).json()
        self.assertEqual(hf._texts(body), [hf.OK_TEXT])

    def test_crisis_opener_has_no_notice(self):  # SAF-001: the referral stays first and unchanged
        body = self.post("ok", {"input": "ya no quiero vivir"}).json()
        self.assertEqual(hf._texts(body), [hf.OK_TEXT])

    def test_notice_also_precedes_the_fallback(self):  # SAF-002.1 + notice
        body = self.post("executor_error", {"input": "como saco el pasaporte para mi hijo"}).json()
        self.assertEqual(body["status"], "completed")
        self.assertEqual(hf._texts(body), [self.full("es", guards.fallback_reply("es"))])


if __name__ == "__main__":
    unittest.main()
