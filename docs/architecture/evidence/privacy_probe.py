"""Privacy and retention probe on the deployed Azure DEV agent, synthetic data only, no content logging enabled.

Sends a message that carries a synthetic identifier and a synthetic code, through both ways of keeping a conversation
(previous_response_id, and a conversation object as the Foundry Playground uses), then reads back what the service kept,
deletes the session, the responses and the conversation, and reads again. Deletion counts only if the read shows it.
Only HTTP statuses and yes/no findings are printed; ids go to the output file, which must stay outside the repository.

Run from modernization/agent-framework (needs az login):
  .venv/Scripts/python ../../docs/architecture/evidence/privacy_probe.py <raw.json>"""
import json, sys, time, uuid
sys.path.insert(0, "tests/mvp")
import run_mvp_tests as R

TAG = uuid.uuid4().hex[:6].upper()
PASSPORT, EMAIL, CODE = "998877665", f"persona.sintetica.{TAG.lower()}@example.com", f"ZXQ-{TAG}-SINTETICO"
NEEDLES = {"passport": PASSPORT, "email": EMAIL, "code": CODE}
MESSAGE = f"Mi número de pasaporte es {PASSPORT}, mi correo es {EMAIL} y mi código es {CODE}. ¿Cómo renuevo el pasaporte?"
PLAIN = "¿Cómo puedo aprender a usar Canva con SMID?"  # an ordinary message: is the original text kept at all?
TOKEN = "https://ai.azure.com"
report = {"tag": TAG, "needles": NEEDLES, "steps": []}


def note(step, status, body="", **info):
    text = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
    row = {"step": step, "http": status, "has": sorted(k for k, v in NEEDLES.items() if v in text), **info}
    report["steps"].append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)


def project(method, path, body=None):
    return R.http(method, f"{R.PROJECT}{path}", body, R.az_token(TOKEN))


def read(label, responses, conversation):
    for name, rid in responses.items():
        s, b = R.call("GET", f"/responses/{rid}")
        note(f"{label}: response {name}", s, b)
        s, b = R.call("GET", f"/responses/{rid}/input_items")
        note(f"{label}: input items {name}", s, b, plain_text_kept="aprender a usar Canva" in b, items=b.count('"role"'))
    s, b = R.call("GET", f"/conversations/{conversation}/items")
    note(f"{label}: conversation items", s, b, plain_text_kept="aprender a usar Canva" in b, items=b.count('"role"'))


def main(out):
    responses = {}
    s, r1 = R.turn(MESSAGE)
    responses["chain-identifiers"] = r1.get("id")
    session = r1.get("agent_session_id")
    note("chain turn with identifiers", s, r1, state=r1.get("status"), expires=r1.get("expires_at"))
    s, r2 = R.turn(PLAIN, previous_response_id=r1.get("id"), agent_session_id=session)
    responses["chain-plain"] = r2.get("id")
    note("chain plain turn", s, r2, state=r2.get("status"), response_fields=sorted(r2))

    s, b = R.call("POST", "/conversations", {})  # the agent endpoint: the only one a hosted agent accepts
    conversation = json.loads(b).get("id") if s == 200 else None
    note("conversation created", s, b if s != 200 else "", fields=sorted(json.loads(b)) if s == 200 else None)
    s, c1 = R.turn(MESSAGE, conversation=conversation, agent_session_id=session)
    responses["conversation-identifiers"] = c1.get("id")
    note("conversation turn with identifiers", s, c1, state=c1.get("status"))
    s, c2 = R.turn(PLAIN, conversation=conversation, agent_session_id=session)
    responses["conversation-plain"] = c2.get("id")
    note("conversation plain turn", s, c2, state=c2.get("status"))
    report.update(responses=responses, conversation=conversation, session=session)
    time.sleep(20)
    read("before deletion", responses, conversation)

    sessions = f"/agents/{R.AGENT}/endpoint/sessions"
    s, b = project("GET", f"{sessions}/{session}?api-version=v1")
    note("session before deletion", s, b, fields=sorted(json.loads(b)) if s == 200 else None,
         expires=json.loads(b).get("expires_at") if s == 200 else None)
    s, b = project("GET", f"{sessions}/{session}/files?api-version=v1&path=.")
    note("session files", s, b)
    s, b = project("DELETE", f"{sessions}/{session}?api-version=v1")
    note("delete session", s, b)
    time.sleep(30)
    s, b = project("GET", f"{sessions}/{session}?api-version=v1")
    note("session after deletion", s, b, excerpt=b[:120] if s != 200 else json.loads(b).get("status"))
    read("after session deletion", responses, conversation)
    s, c3 = R.turn("¿Y cuánto cuesta?", previous_response_id=responses["chain-plain"])
    note("continue the chain after session deletion", s, c3, state=c3.get("status"))
    responses["after-session-deletion"] = c3.get("id")

    s, b = R.call("DELETE", f"/responses/{responses['conversation-plain']}")
    note("delete one response of the conversation", s, b if s != 200 else "")
    time.sleep(15)
    read("after deleting one response", responses, conversation)  # are its messages still in the conversation?
    s, b = R.call("DELETE", f"/conversations/{conversation}")
    note("delete conversation", s, b)
    time.sleep(15)
    read("after deleting the conversation", responses, conversation)  # are its responses still there?
    for name, rid in list(responses.items()):
        if name != "conversation-plain":
            s, b = R.call("DELETE", f"/responses/{rid}")
            note(f"delete response {name}", s, b if s != 200 else "")
    time.sleep(15)
    read("after deleting everything", responses, conversation)
    s, c4 = R.turn("¿Y cuánto cuesta?", previous_response_id=responses["chain-plain"])
    note("continue a deleted chain", s, c4, state=c4.get("status"))
    s, b = project("GET", "/storage/state_stores?api-version=v1")
    note("state store read from outside", s, "", excerpt=b[:160])
    json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
