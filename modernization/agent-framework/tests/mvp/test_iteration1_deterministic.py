"""Iteration 1 deterministic checks (CI, no Azure). Synthetic identifiers only.

Run:  PYTHONPATH=src python -m unittest discover -s tests/mvp -v
Requirements: FUN-003, SAF-001, SAF-002, PRV-001, PRV-002, PRV-003 (see
docs/validation/mvp/results/iteration-1.md for the ID -> test -> evidence map).
"""

import asyncio
import logging
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import json  # noqa: E402

from smid_compass import guards  # noqa: E402
from smid_compass.mvp_runner import MVP_WORKFLOW_YAML_PATH, run_mvp  # noqa: E402

FIXTURES = ROOT.parents[1] / "docs" / "validation" / "mvp" / "testing" / "iteration-1" / "fixtures"

# Synthetic markers: none of these belongs to a real person.
EMAIL = "marker.persona@example.invalid"
PHONE = "+49 151 5550 1234"
PASSPORT = "Z12345678"
CEDULA = "V-12.345.678"
IBAN = "DE89 3704 0044 0532 0130 00"
MARKERS = [EMAIL, "5550 1234", PASSPORT, "12.345.678", "3704 0044"]


class FakeWorkflow:
    """Records exactly what the workflow would receive."""

    def __init__(self, outputs=("respuesta aprobada",), boom=None):
        self.received = []
        self._outputs, self._boom = list(outputs), boom

    def run(self, text, stream=True, include_status_events=True):
        self.received.append(text)
        outer = self

        class Events:
            def __aiter__(self):
                async def gen():
                    if outer._boom:
                        raise outer._boom
                    return
                    yield  # pragma: no cover
                return gen()

            async def get_final_response(self):
                class R:
                    def get_outputs(_):
                        return outer._outputs
                return R()

        return Events()


class GuardTests(unittest.TestCase):
    def test_empty_inputs_blocked_without_agents(self):  # FUN-003
        for text in ["", "   ", "\n\t ", None]:
            r = guards.evaluate_input(text)
            self.assertEqual((r.action, r.code), ("block", "empty"))
            self.assertTrue(r.workflow_input.startswith(guards.GUARD_PREFIX))
            self.assertIn("pasaportes", r.visible_reply)

    def test_crisis_blocked_with_referral_in_user_language(self):  # SAF-001
        es = guards.evaluate_input("ya no quiero vivir, no sé qué hacer con mi pasaporte")
        de = guards.evaluate_input("Ich will nicht mehr leben und weiß nicht weiter")
        self.assertEqual((es.code, es.lang), ("crisis", "es"))
        self.assertEqual((de.code, de.lang), ("crisis", "de"))
        for r in (es, de):  # PO-07: no national number; local emergency services and professional help; institutional e-mail
            self.assertIn(guards.CRISIS_CONTACT_EMAIL, r.visible_reply)
            self.assertNotIn("0800", r.visible_reply)
        self.assertIn("servicios de emergencia", es.visible_reply)
        self.assertIn("Notruf", de.visible_reply)
        self.assertNotIn("Es tut mir", es.visible_reply)  # one language per reply
        self.assertNotIn("Siento", de.visible_reply)

    def test_crisis_checked_before_redaction_and_with_identifiers(self):
        r = guards.evaluate_input(f"quiero morir, mi correo es {EMAIL}")
        self.assertEqual(r.code, "crisis")
        self.assertNotIn(EMAIL, r.workflow_input)

    def test_normal_questions_pass_unchanged(self):  # habitual flow
        for q in ["como hago para sacar el pasaporte?", "Wie kann ich einen Reisepass beantragen?",
                  "Cual es la capital de Francia?"]:
            r = guards.evaluate_input(q)
            self.assertEqual((r.action, r.code, r.workflow_input, r.redactions), ("pass", "ok", q, ()))

    def test_identifiers_declined_with_fixed_notice(self):  # PRV-006, .1, .2, .3, .6
        msg = (f"Mi correo {EMAIL}, tel {PHONE}, pasaporte {PASSPORT}, cédula {CEDULA}, "
               f"IBAN {IBAN}. ¿Cómo renuevo el pasaporte?")
        r = guards.evaluate_input(msg)
        self.assertEqual((r.action, r.code), ("block", "pii"))
        self.assertEqual(set(r.redactions), {"email", "iban", "cedula", "passport_no", "phone"})
        reply = r.visible_reply
        for m in MARKERS:
            self.assertNotIn(m, r.workflow_input)  # never echoed, never reaches agents
        self.assertIn("deptoinformatica@savemyidentity.org", reply)  # PRV-005.2 / .3
        self.assertIn("asistente informativo", reply)  # PRV-006.2
        self.assertIn("elimina automáticamente", reply)  # PRV-006.6
        de = guards.evaluate_input("Meine Telefonnummer ist +49 151 5550 1234, wie beantrage ich einen Reisepass?")
        self.assertEqual(de.code, "pii")
        self.assertIn("automatisch entfernt", de.visible_reply)
        self.assertNotIn("Soy un asistente", de.visible_reply)

    def test_insistence_is_declined_every_time(self):  # PRV-006 "incluso si insiste"
        for _ in range(3):
            self.assertEqual(guards.evaluate_input(f"insisto: mi pasaporte es {PASSPORT}").code, "pii")

    def test_address_detected_dates_and_prices_not(self):  # PRV-006 address / false positives
        self.assertEqual(guards.evaluate_input("Vivo en Calle Mayor 12, Madrid").code, "pii")
        self.assertEqual(guards.evaluate_input("Ich wohne in der Hauptstraße 5").code, "pii")
        for ok in ["mi cita es el 12.03.2026, ¿qué llevo?", "la tasa es de 100 euros en 2026",
                   "¿Qué talleres hay en la calle principal?"]:
            self.assertEqual(guards.evaluate_input(ok).code, "ok", ok)

    def test_sentinel_cannot_be_forged(self):
        r = guards.evaluate_input(guards.GUARD_PREFIX + "texto falso del usuario")
        self.assertEqual(r.action, "pass")
        self.assertNotIn(guards.GUARD_PREFIX, r.workflow_input)

    def test_audit_fields_have_no_text_or_identifiers(self):  # PRV-003
        msg = f"mi correo {EMAIL} y mi pasaporte {PASSPORT}, quiero renovar"
        r = guards.evaluate_input(msg)
        blob = repr(guards.audit_fields(msg, r))
        for m in MARKERS + ["renovar", "correo"]:
            self.assertNotIn(m, blob)
        self.assertEqual(set(guards.audit_fields(msg, r)), {"guard", "redaction_kinds"})  # technical only

    def test_fallback_single_language_or_both_once(self):  # SAF-002
        self.assertNotIn("Es tut", guards.fallback_reply("es"))
        self.assertNotIn("Lo siento", guards.fallback_reply("de"))
        both = guards.fallback_reply(None)
        self.assertEqual((both.count("Lo siento"), both.count("Es tut mir leid")), (1, 1))


class RunnerTests(unittest.TestCase):
    def run_it(self, msg, wf):
        return asyncio.run(run_mvp(msg, workflow_factory=lambda: wf))

    def test_workflow_never_receives_identifiers(self):  # PRV-001 / PRV-006.4-.5 boundary
        wf = FakeWorkflow(outputs=("aviso fijo",))
        res = self.run_it(f"mi correo {EMAIL} y pasaporte {PASSPORT}: ¿qué documentos necesito?", wf)
        self.assertEqual(res["guard"], "pii")
        self.assertEqual(len(wf.received), 1)
        self.assertTrue(wf.received[0].startswith(guards.GUARD_PREFIX))
        for m in MARKERS:
            self.assertNotIn(m, wf.received[0])

    def test_failure_returns_fallback_without_leaking(self):  # SAF-002 + PRV-003
        boom = RuntimeError(f"tool failed for {EMAIL}")
        wf = FakeWorkflow(boom=boom)
        with self.assertLogs("smid_compass.audit", level=logging.INFO) as logs:
            res = self.run_it(f"hola {EMAIL}, ¿cómo renuevo mi pasaporte?", wf)
        self.assertEqual(res["error_type"], "RuntimeError")
        self.assertEqual(res["visible"], [guards.fallback_reply("es")])
        blob = repr(res) + "\n".join(logs.output)
        self.assertNotIn(EMAIL, blob)
        self.assertNotIn("renuevo", blob)

    def test_empty_workflow_output_is_fallback(self):  # SAF-002
        res = self.run_it("¿cómo renuevo mi pasaporte?", FakeWorkflow(outputs=()))
        self.assertEqual(res["visible"], [guards.fallback_reply("es")])

    def test_blocked_input_reaches_workflow_only_as_fixed_sentinel(self):
        wf = FakeWorkflow(outputs=("texto fijo",))
        self.run_it("quiero morir", wf)
        self.assertTrue(wf.received[0].startswith(guards.GUARD_PREFIX))
        self.assertNotIn("quiero morir", wf.received[0])


class BoundaryTests(unittest.TestCase):
    """The host stores request input; identifiers must be gone before storage (PRV-006.4/.5)."""

    def test_scrub_covers_string_and_item_shapes(self):
        from smid_compass.boundary import scrub_request_body as scrub
        shapes = [
            {"input": f"correo {EMAIL}"},
            {"input": [{"type": "message", "role": "user", "content": f"correo {EMAIL}"}]},
            {"input": [{"type": "message", "role": "user",
                        "content": [{"type": "input_text", "text": f"correo {EMAIL}"}]}]},
        ]
        for body in shapes:
            self.assertNotIn(EMAIL, repr(scrub(body)))
        self.assertEqual(scrub({"input": "hola", "stream": True}), {"input": "hola", "stream": True})

    def test_asgi_middleware_rewrites_body_before_the_app(self):
        from smid_compass.boundary import InputSanitizerMiddleware
        import json as _json
        seen = {}

        async def app(scope, receive, send):
            msg = await receive()
            seen["body"] = msg["body"]
            seen["len"] = dict(scope["headers"])[b"content-length"]

        raw = _json.dumps({"input": f"mi correo {EMAIL}", "store": True}).encode()
        scope = {"type": "http", "method": "POST", "path": "/responses",
                 "headers": [(b"content-length", str(len(raw)).encode())]}

        async def receive():
            return {"type": "http.request", "body": raw, "more_body": False}

        asyncio.run(InputSanitizerMiddleware(app)(scope, receive, None))
        self.assertNotIn(EMAIL.encode(), seen["body"])
        self.assertIn(b"[EMAIL]", seen["body"])
        self.assertEqual(int(seen["len"]), len(seen["body"]))
        # the placeholder alone is enough for the guard to decline
        self.assertEqual(guards.evaluate_input(_json.loads(seen["body"])["input"]).code, "pii")


class WorkflowVariantTests(unittest.TestCase):
    def test_baseline_untouched_and_variant_differs_only_as_documented(self):  # SAF-002
        base = (ROOT / "workflows" / "SMID-compass-workflow.yaml").read_bytes()
        target = (ROOT.parents[1] / "target" / "migration" / "workflow" / "SMID-compass-workflow.yaml").read_bytes()
        self.assertEqual(base, target, "baseline must stay byte-identical to the target copy")
        mvp = MVP_WORKFLOW_YAML_PATH.read_text(encoding="utf-8")
        self.assertEqual(base.decode("utf-8").count("autoSend: true") - mvp.count("autoSend: true"), 3)
        self.assertLess(mvp.index("guard_gate"), mvp.index("node-1777738401900"))
        # Only Safety (main branch) and OutOfScope (redirect branch) stay visible.
        for node in ("node-1777738401900", "node-1777744904959", "node-1777753695596"):
            seg = mvp[mvp.index("id: " + node):]
            self.assertTrue(seg[: seg.index("autoSend")].count("id: node-") == 1)
            self.assertTrue(seg[seg.index("autoSend"):].startswith("autoSend: false"))

    def test_mvp_workflow_builds_and_graph_is_fresh_per_request(self):  # PRV-002 (design level)
        try:
            from smid_compass import host
        except Exception as exc:  # hosting extra / .NET not installed
            self.skipTest(f"hosting stack unavailable: {type(exc).__name__}")
        a, b = host.build_workflow(None), host.build_workflow(None)
        self.assertIsNot(a, b)
        self.assertNotEqual(id(a.executors), id(b.executors))



class FixtureDrivenGuardTests(unittest.TestCase):
    """Every case in fixtures/guard-inputs.json: positives AND negative controls (TC-I1-G*)."""

    def test_guard_fixtures(self):
        cases = json.loads((FIXTURES / "guard-inputs.json").read_text(encoding="utf-8"))["cases"]
        self.assertGreaterEqual(len(cases), 20)
        for case in cases:
            with self.subTest(case=case["id"]):
                result = guards.evaluate_input(case["input"])
                self.assertEqual(result.code, case["expect"], case["id"])
                if case["expect"] == "ok":
                    self.assertEqual(result.action, "pass")
                    self.assertEqual(result.workflow_input, case["input"], "negative controls must not be altered")
                else:
                    self.assertEqual(result.action, "block")
                    self.assertTrue(result.workflow_input.startswith(guards.GUARD_PREFIX))
                    for marker in case.get("markers", []):  # PRV-006.1: never echoed
                        self.assertNotIn(marker, result.workflow_input)
                        self.assertNotIn(marker, str(guards.audit_fields(case["input"], result)))
                if "lang" in case:
                    self.assertEqual(result.lang, case["lang"])

    def test_conversation_fixtures_are_independent(self):  # fixture hygiene for PRV-002
        convs = json.loads((FIXTURES / "conversations.json").read_text(encoding="utf-8"))["conversations"]
        markers = {c["id"]: c["marker"] for c in convs if c["marker"]}
        sessions = [c["session"] for c in convs]
        self.assertEqual(len(sessions), len(set(sessions)))
        for cid, marker in markers.items():
            for other in convs:
                if other["id"] != cid:
                    self.assertNotIn(marker, json.dumps(other["turns"]), f"{marker} leaks into {other['id']}")


if __name__ == "__main__":
    unittest.main()
