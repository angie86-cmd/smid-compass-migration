"""Before/after measurement for D-41 on the deployed Azure DEV agent (synthetic messages, a few turns, not a campaign).
Each session: one warm-up turn (cold start, reported apart), then privacy, workshop and passport+web in one conversation.
Streaming, so the time to the first visible text is measured too. Session and response ids go only to the output file
given on the command line, which must stay outside the repository.

Run from modernization/agent-framework (needs az login):
  .venv/Scripts/python ../../docs/architecture/evidence/measure_turns.py <raw.json> [sessions]"""
import datetime, json, sys, time, urllib.request
sys.path.insert(0, "tests/mvp")
import run_mvp_tests as R

TURNS = [("warm-up", "Hola"), ("privacy", "¿Qué código te di?"), ("workshop", "Quiero aprender a usar Canva"),
         ("passport+web", "¿Cómo renuevo mi pasaporte venezolano en Alemania y cuánto cuesta?")]


def stream(body):
    req = urllib.request.Request(R.CTX.base + "/responses?api-version=v1", method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "Authorization": "Bearer " + R.az_token("https://ai.azure.com")})
    started, first, final, event = time.monotonic(), None, {}, None
    with urllib.request.urlopen(req, timeout=240) as f:
        for raw in f:
            line = raw.decode("utf-8").rstrip("\r\n")
            if line.startswith("event: "):
                event = line[7:]
            elif line.startswith("data: "):
                if event == "response.output_text.delta" and first is None:
                    first = time.monotonic() - started
                if event in ("response.completed", "response.failed", "response.incomplete"):
                    final = json.loads(line[6:]).get("response", {})
    return final, first, time.monotonic() - started


def main(out, sessions):
    R.az_token("https://ai.azure.com")  # outside the timed part
    rows = []
    for n in range(1, sessions + 1):
        previous = session = None
        for label, text in TURNS:
            body = {"input": text, "stream": True, "store": True}
            if previous:
                body.update(previous_response_id=previous, agent_session_id=session)
            at = datetime.datetime.now(datetime.timezone.utc).isoformat()
            r, first, total = stream(body)
            previous, session = r.get("id"), r.get("agent_session_id") or session
            row = {"run": n, "turn": label, "at": at, "status": r.get("status"), "version": (r.get("agent_reference") or {}).get("version"),
                   "first_text_s": round(first, 2) if first else None, "total_s": round(total, 2), "id": previous, "session": session,
                   "answer_start": "".join(R.texts(r))[:200]}
            rows.append(row)
            json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(n, label, row["status"], "v" + str(row["version"]), "first", row["first_text_s"], "total", row["total_s"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3)
