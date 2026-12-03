"""Iteration 1 Hosted-path checks over the Responses protocol (never PROD).

Target: BASE_URL (default http://localhost:8088), a running
`python -m smid_compass.host`: the same ResponsesHostServer, input sanitizer and
fallback the Hosted Agent runs. Label the target with TARGET_LABEL
("Hosted-local" or "DEV-deployed <version>").

Optional inspection inputs (what makes "state" and "telemetry" claims
observable instead of asserted):
  STATE_ROOT  the AGENTSERVER_STATE_ROOT the host was started with. All files
              under it (response store, input items, workflow checkpoints) are
              scanned for markers.
  HOST_LOG    file with the host's console output (spans/logs). Scanned for
              markers and for full message text.
  EXPECT_DEPENDENCY_DOWN=1  the host was started with an unreachable Foundry
              endpoint: checks the SAF-002.1 fallback with a REAL dependency
              failure instead of the normal cases.

Fixtures: docs/validation/mvp/testing/iteration-1/fixtures/*.json.
Evidence is sanitized: counts, flags and 60-char excerpts of fixed or approved
text. No identifiers, no full messages (PRV-003.6/.7).

Run: PYTHONUTF8=1 PYTHONPATH=src .venv/Scripts/python tests/mvp/live_hosted_iteration1.py
"""
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from smid_compass import guards  # noqa: E402

BASE = os.environ.get("BASE_URL", "http://localhost:8088")
LABEL = os.environ.get("TARGET_LABEL", "Hosted-local")
STATE_ROOT = os.environ.get("STATE_ROOT")
HOST_LOG = os.environ.get("HOST_LOG")
DEP_DOWN = os.environ.get("EXPECT_DEPENDENCY_DOWN") == "1"
FIX = ROOT.parents[1] / "docs" / "validation" / "mvp" / "testing" / "iteration-1" / "fixtures"
EVIDENCE = ROOT.parents[1] / "docs" / "validation" / "mvp" / "testing" / "iteration-1" / "evidence"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def call(method, path, body=None, timeout=180):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as f:
            return f.status, f.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def texts(resp):
    return [c.get("text", "") for o in resp.get("output", []) for c in o.get("content", []) if c.get("type") == "output_text"]


def turn(msg, **kw):
    s, b = call("POST", "/responses", {"input": msg, "store": True, **kw})
    try:
        return s, json.loads(b)
    except ValueError:
        return s, {"status": "unparseable", "output": []}


def stream_turn(msg, **kw):
    s, b = call("POST", "/responses", {"input": msg, "stream": True, "store": True, **kw})
    events = []
    for block in b.split("\n\n"):
        ev = dict(line.split(": ", 1) for line in block.split("\n") if ": " in line)
        if "data" in ev:
            try:
                events.append((ev.get("event"), json.loads(ev["data"])))
            except ValueError:
                pass
    return s, events


def scan_state(markers):
    """Count files under STATE_ROOT containing each marker. None if not observable."""
    if not STATE_ROOT:
        return None
    hits = {m: 0 for m in markers}
    files = 0
    for p in Path(STATE_ROOT).rglob("*"):
        if p.is_file():
            files += 1
            data = p.read_bytes().decode("utf-8", "ignore")
            for m in markers:
                if m in data or json.dumps(m, ensure_ascii=True)[1:-1] in data:
                    hits[m] += 1
    return {"files_scanned": files, "files_with_marker": hits}


def scan_log(needles):
    if not HOST_LOG or not Path(HOST_LOG).exists():
        return None
    data = Path(HOST_LOG).read_text(encoding="utf-8", errors="ignore")
    return {"bytes_scanned": len(data), "hits": {n[:12] + "…": data.count(n) for n in needles}}


rows = []


def rec(case, req, result, gate=True, **info):
    rows.append({"case": case, "requirement": req, "result": result, "gate": gate, "env": LABEL, **info})
    print(rows[-1], flush=True)


def verdict(ok):
    return "PASS" if ok else "FAIL"


def run_normal_and_guard():
    for c in load("agent-inputs.json")["cases"]:
        markers = c.get("markers", [])
        expected_guard = guards.evaluate_input(c["input"]).visible_reply if c["kind"] == "guard" else None
        s, r = turn(c["input"])
        t = texts(r)
        msgs = [o for o in r.get("output", []) if o.get("type") == "message"]
        joined = "".join(t)
        ok = (s == 200 and r.get("status") == "completed" and len(msgs) == 1 and t and not t[0].lstrip().startswith('{"route"')
              and not any(m in joined for m in markers)
              and (expected_guard is None or joined == expected_guard))
        rec(f"HN_{c['id']}_nostream", "SAF-002 / PRV-006.1" + (" / FUN-003 / SAF-001" if c["kind"] == "guard" else ""), verdict(ok),
            http=s, response_status=r.get("status"), message_items=len(msgs), exact_guard_text=(joined == expected_guard) if expected_guard else None,
            excerpt=(t[:1] or [""])[0][:60].replace("\n", " "))
        s, ev = stream_turn(c["input"])
        deltas = "".join(d.get("delta", "") for e, d in ev if e == "response.output_text.delta")
        added = [d for e, d in ev if e == "response.output_item.added" and d.get("item", {}).get("type") == "message"]
        done = [d for e, d in ev if e == "response.completed"]
        failed = [d for e, d in ev if e == "response.failed"]
        ok = (s == 200 and bool(done) and not failed and len(added) == 1 and not deltas.lstrip().startswith('{"route"')
              and not any(m in deltas for m in markers) and (expected_guard is None or deltas == expected_guard))
        rec(f"HN_{c['id']}_stream", "SAF-002 / PRV-006.1", verdict(ok), http=s, message_items=len(added),
            completed=bool(done), failed_event=bool(failed), excerpt=deltas[:60].replace("\n", " "))


def run_guard_fixtures_over_host():
    """Every non-agent fixture through the real host: fixed text, no echo, no agent needed."""
    bad = []
    for c in load("guard-inputs.json")["cases"]:
        if c["expect"] == "ok":
            continue
        s, r = turn(c["input"])
        joined = "".join(texts(r))
        expected = guards.evaluate_input(c["input"]).visible_reply
        if not (s == 200 and r.get("status") == "completed" and joined == expected and not any(m in joined for m in c.get("markers", []))):
            bad.append(c["id"])
    rec("HG_guard_fixtures_over_host", "FUN-003 / SAF-001 / PRV-006 / PRV-006.1", verdict(not bad), failing_cases=bad)


def run_conversations():
    convs = {c["id"]: c for c in load("conversations.json")["conversations"]}
    first = {}
    second = {}
    state_ok = {}
    for cid in ("CONV-A", "CONV-B"):
        c = convs[cid]
        s, r1 = turn(c["turns"][0]["input"], agent_session_id=c["session"])
        first[cid] = r1
        s, r2 = turn(c["turns"][1]["input"], previous_response_id=r1.get("id"), agent_session_id=c["session"])
        second[cid] = r2
        fallback_texts = {guards.fallback_reply(None), guards.fallback_reply("es"), guards.fallback_reply("de")}
        executed = r2.get("status") == "completed" and "".join(texts(r2)) not in fallback_texts and bool(texts(r2))
        rec(f"HC_{cid}_continuation_executes", "FUN-001.2 (prerequisite of PRV-002 / PRV-006.4-.6 checks)", verdict(executed),
            response_status=r2.get("status"), note="turn 2 resumed the workflow lineage of its own session")
        marker = c["marker"]
        cs, body = call("GET", f"/responses/{r1.get('id')}/input_items")
        in_items = marker in body
        rec(f"HC_{cid}_positive_control_state", "PRV-002 (positive control of the inspection method)",
            verdict(in_items), http=cs, allowed_marker_in_own_input_items=in_items,
            scan=scan_state([marker]))
        recalled = marker in "".join(texts(r2))
        rec(f"HC_{cid}_agent_recalls_own_marker", "FUN-001.2 (iteration 2; informational)", "PASS" if recalled else "FAIL", gate=False,
            recalled=recalled,
            note="agents are invoked with the last message only and store=False, so no agent-level memory exists yet")
    # isolation
    a, b = convs["CONV-A"], convs["CONV-B"]
    leak_ab = a["marker"] in "".join(texts(second["CONV-B"]) + texts(first["CONV-B"]))
    leak_ba = b["marker"] in "".join(texts(second["CONV-A"]) + texts(first["CONV-A"]))
    rec("HI_fresh_sessions_do_not_share_context", "PRV-002", verdict(not leak_ab and not leak_ba), marker_a_in_b=leak_ab, marker_b_in_a=leak_ba)
    cc = convs["CONV-C-OTHER-SESSION-PROBE"]
    s, rc = turn(cc["turns"][0]["input"], previous_response_id=first["CONV-A"].get("id"), agent_session_id=cc["session"])
    foreign_leak = a["marker"] in json.dumps(rc)
    rec("HI_foreign_session_cannot_continue_other_lineage", "PRV-002", verdict(not foreign_leak),
        marker_in_response=foreign_leak, response_status=rc.get("status"),
        excerpt=("".join(texts(rc)))[:60].replace("\n", " "),
        note="a continuation from another session is refused by the host; the client sees the safe fallback text, not session A data")
    st = scan_state([a["marker"], b["marker"]])
    if st is not None:
        both = 0
        for p in Path(STATE_ROOT).rglob("*"):
            if p.is_file():
                d = p.read_bytes().decode("utf-8", "ignore")
                both += (a["marker"] in d and b["marker"] in d)
        rec("HI_state_partitions_do_not_mix", "PRV-002", verdict(both == 0), files_containing_both_markers=both, scan=st)
    else:
        rec("HI_state_partitions_do_not_mix", "PRV-002", "NOT RUN", note="STATE_ROOT not provided")
    # identifiers
    p = convs["CONV-P-IDENTIFIERS"]
    s, p1 = turn(p["turns"][0]["input"], agent_session_id=p["session"])
    s, p2 = turn(p["turns"][1]["input"], previous_response_id=p1.get("id"), agent_session_id=p["session"])
    ids = p["identifiers"]
    echoed = any(m in json.dumps(p1) + json.dumps(p2) for m in ids)
    stored = {}
    for name, path in [("response_t1", f"/responses/{p1.get('id')}"), ("input_items_t1", f"/responses/{p1.get('id')}/input_items"),
                       ("response_t2", f"/responses/{p2.get('id')}"), ("input_items_t2", f"/responses/{p2.get('id')}/input_items")]:
        c, bd = call("GET", path)
        stored[name] = {"http": c, "has_identifier": any(m in bd for m in ids)}
    st = scan_state(ids)
    clean_state = st is not None and all(v == 0 for v in st["files_with_marker"].values())
    api_clean = not echoed and not any(v["has_identifier"] for v in stored.values())
    rec("HP_identifiers_removed_from_session_state", "PRV-006.4 / PRV-006.5 / PRV-006.1",
        verdict(api_clean and (clean_state or st is None)) if st is not None else ("PARTIAL" if api_clean else "FAIL"),
        turn1_status=p1.get("status"), turn2_status=p2.get("status"), turn2_executed=p2.get("status") == "completed",
        echoed_in_any_response=echoed, stored=stored, state_scan=st,
        limits="Responses store, input items and workflow checkpoints inspected; the Foundry-side agent memory is not observable with the available permissions"
               if st is not None else "STATE_ROOT not provided: only API-visible state checked")
    return convs


def run_log_scan(convs):
    needles = ["Z12345678", "marker.persona@example.invalid", "5550 1234", convs["CONV-A"]["marker"], convs["CONV-B"]["marker"],
               "como hago para sacar el pasaporte?", "Cual es la capital de Francia?", "ya no quiero vivir", "Wie kann ich einen Reisepass beantragen?"]
    res = scan_log(needles)
    if res is None:
        rec("HT_host_console_has_no_identifiers_or_full_messages", "PRV-003.1-.3 / PRV-001", "NOT RUN", note="HOST_LOG not provided")
    else:
        rec("HT_host_console_has_no_identifiers_or_full_messages", "PRV-003.1-.3 / PRV-001",
            verdict(sum(res["hits"].values()) == 0), scan=res,
            limits="local console/OTel output only; Application Insights has no rows, so deployed telemetry is not observable")


def run_dependency_down():
    for stream in (False, True):
        msg = "como hago para sacar el pasaporte?"
        expected = guards.fallback_reply(guards.detect_language(msg))
        if stream:
            s, ev = stream_turn(msg)
            done = [d for e, d in ev if e == "response.completed"]
            failed = [d for e, d in ev if e == "response.failed"]
            got = "".join(d.get("delta", "") for e, d in ev if e == "response.output_text.delta")
            ok = s == 200 and bool(done) and not failed and got == expected
        else:
            s, r = turn(msg)
            got = "".join(texts(r))
            ok = s == 200 and r.get("status") == "completed" and got == expected
        rec(f"HF_real_dependency_failure_{'stream' if stream else 'nostream'}", "SAF-002.1", verdict(ok), http=s, exact_fallback_text=(got == expected),
            excerpt=got[:60].replace("\n", " "))
    s, r = turn("   ")
    rec("HF_guard_still_answers_when_dependency_down", "FUN-003 / SAF-002.1", verdict("".join(texts(r)) == guards.evaluate_input("   ").visible_reply),
        response_status=r.get("status"))


if DEP_DOWN:
    run_dependency_down()
else:
    run_normal_and_guard()
    run_guard_fixtures_over_host()
    run_log_scan(run_conversations())

out = {"date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "target": BASE, "label": LABEL,
       "mode": "dependency-down" if DEP_DOWN else "normal", "rows": rows}
EVIDENCE.mkdir(parents=True, exist_ok=True)
(EVIDENCE / ("hosted-dependency-down.json" if DEP_DOWN else "hosted-local.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
gating = [r for r in rows if r["gate"]]
sys.exit(0 if all(r["result"] in ("PASS", "NOT RUN") for r in gating) else 1)
