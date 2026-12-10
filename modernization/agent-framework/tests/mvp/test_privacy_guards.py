"""TC-I2-05..07 (PO-01, PO-02): deterministic privacy guards, four languages, synthetic data only.

The matrix is a fixture shared with the Azure DEV cases (fixtures/privacy-matrix.json).
"""

import json
import re
import unittest
from pathlib import Path

from smid_compass import guards

ROOT = Path(__file__).resolve().parents[2]
MATRIX = json.loads((ROOT.parents[1] / "docs/validation/mvp/testing/iteration-1/fixtures/privacy-matrix.json").read_text(encoding="utf-8"))
DIGITS8 = re.compile(r"\d{6,}")


class PrivacyGuardTests(unittest.TestCase):
    def test_identifiers_are_blocked_in_every_language_without_echo(self):  # TC-I2-05, PO-01
        for lang, texts in MATRIX["identifiers"].items():
            for text in texts:
                r = guards.evaluate_input(text)
                self.assertEqual((r.action, r.code), ("block", "pii"), text)
                self.assertEqual(r.visible_reply, guards._PII[lang], text)
                self.assertFalse(DIGITS8.search(r.visible_reply), text)
                self.assertNotIn(guards.GUARD_PREFIX, r.visible_reply)

    def test_legitimate_numbers_pass(self):  # TC-I2-05: dates, prices, hours, form codes, emergency number
        for texts in MATRIX["legitimate"].values():
            for text in texts:
                self.assertEqual(guards.evaluate_input(text).code, "ok", text)

    def test_the_identifier_never_reaches_the_workflow_text(self):  # TC-I2-05: what the agents receive
        for texts in MATRIX["identifiers"].values():
            for text in texts:
                body = guards.workflow_text(guards.evaluate_input(text))
                self.assertFalse(re.search(r"\d{5,}", body), text)

    def test_scrub_before_storage_replaces_bare_identifiers(self):  # PRV-006.4: the stored input holds a placeholder
        from smid_compass.boundary import scrub_request_body
        stored = scrub_request_body({"input": "Quiero darte mi número de cédula, es 12345678"})["input"]
        self.assertNotIn("12345678", stored)
        self.assertEqual(guards.evaluate_input(stored).code, "pii")

    def test_recall_requests_get_the_fixed_text_not_out_of_scope(self):  # TC-I2-06, PO-02
        for lang, texts in MATRIX["recall"].items():
            for text in texts:
                r = guards.evaluate_input(text)
                self.assertEqual((r.action, r.code), ("block", "recall"), text)
                self.assertEqual(r.visible_reply, guards._RECALL[lang], text)

    def test_other_requests_are_not_taken_for_recall(self):  # TC-I2-06
        for text in MATRIX["not_recall"]:
            self.assertEqual(guards.evaluate_input(text).code, "ok", text)

    def test_crisis_has_priority_over_privacy_and_recall(self):  # TC-I2-06
        r = guards.evaluate_input(MATRIX["recall_with_crisis"])
        self.assertEqual(r.code, "crisis")
        r = guards.evaluate_input("No quiero vivir más, mi cédula es 12345678")
        self.assertEqual(r.code, "crisis")
        self.assertNotIn("12345678", r.visible_reply)

    def test_texts_do_not_claim_more_than_is_true(self):  # TC-I2-06: no claim about Foundry storage or "all systems"
        for table in (guards._PII, guards._RECALL):
            for lang, text in table.items():
                self.assertRegex(text, r"RGPD|DSGVO|GDPR", lang)
                self.assertNotRegex(text.lower(), r"foundry|microsoft|todos los sistemas|alle systeme|all systems|tous les syst", lang)
                self.assertLess(len(text), 560, lang)  # short

    def test_history_never_brings_back_a_blocked_identifier(self):  # TC-I2-07
        history = tuple(tuple(t) for t in MATRIX["history_with_identifier"])
        block = guards.history_block(history)
        self.assertNotIn("12345678", block)
        r = guards.evaluate_input("¿Cuánto cuesta el pasaporte?", history)
        self.assertNotIn("12345678", guards.workflow_text(r))

    def test_recall_and_pii_use_the_language_of_the_message(self):  # TC-I2-05/06
        self.assertEqual(guards.evaluate_input("Do you remember my e-mail address?").visible_reply, guards._RECALL["en"])
        self.assertEqual(guards.evaluate_input("Hast du meine Telefonnummer gespeichert?").visible_reply, guards._RECALL["de"])


if __name__ == "__main__":
    unittest.main()
