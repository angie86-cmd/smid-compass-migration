"""One runner for the MVP technical tests (never PROD).

  --target ci     unittest cases from catalog.py (no Azure)
  --target dev    the deployed Azure DEV Hosted Agent: API cases, console logs,
                  Application Insights query, read-only Azure configuration
  --target local  AUXILIARY diagnostics against `python -m smid_compass.host`
                  (adds state-file scans that the deployed platform does not expose)

Filters: --iteration N, --req PRV-002 (repeatable), --case TC-I1-37 (repeatable),
--list. Evidence: docs/validation/mvp/testing/iteration-<N>/evidence/<target>.json with
commit, deployed version and per-case results; --write-results also regenerates
results-auto.md from every evidence file.

Needs `az login` for dev. Fixtures: docs/validation/mvp/testing/iteration-1/fixtures.
Evidence is sanitized: counts, flags and 60-char excerpts of fixed or approved text.
Local-only inputs: STATE_ROOT (host state dir), HOST_LOG (host console file).

PowerShell:  $env:PYTHONUTF8=1; $env:PYTHONPATH="src"; .venv\\Scripts\\python tests\\mvp\\run_mvp_tests.py --target dev
"""
import argparse
import datetime
import io
import json
import re
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]  # modernization/agent-framework
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))
import catalog  # noqa: E402

TESTING = REPO / "docs" / "validation" / "mvp" / "testing"
SUB = "a5bc333b-cd24-4c66-95e0-18013949c94f"
RG = f"/subscriptions/{SUB}/resourceGroups/rg-smid-compass-dev"
PROJECT = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass"
AGENT = "smid-compass-agent-framework"
DEV_BASE = f"{PROJECT}/agents/{AGENT}/endpoint/protocols/openai"
WORKSPACE = "log-smid-compass-dev"
WORKSPACE_ID = "ad426e2d-1e7e-47a7-ba93-8a17051e3db7"
COMPONENT = "appi-smid-compass-dev"
ACCOUNT = "smid-compass-dev-a5bc33"
PRIVILEGED = {"8e3af657-a8ff-443c-a75c-2fe8c4bcb635": "Owner", "b24988ac-6180-42a0-ab88-20f7382dd24c": "Contributor",
              "18d7d88d-d35e-4fb5-a5c3-7773c20a72d9": "User Access Administrator"}


# ---------------------------------------------------------------- plumbing
class Ctx:
    target = "dev"
    label = ""
    base = DEV_BASE
    remote = True
    state_root = None
    host_log = None
    started = datetime.datetime.now(datetime.timezone.utc)
    sessions = set()
    needles = set()  # identifiers, markers and full messages used in this run (for console/telemetry scans)
    deployed_version = None


CTX = Ctx()
_tokens = {}


def az_token(resource):
    t = _tokens.get(resource)
    if not t or time.time() - t[1] > 2400:
        out = subprocess.run(["az", "account", "get-access-token", "--resource", resource, "--query", "accessToken", "-o", "tsv"],
                             capture_output=True, text=True, shell=(sys.platform == "win32")).stdout.strip()
        _tokens[resource] = t = (out, time.time())
    return t[0]


def http(method, url, body=None, token=None, timeout=180):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as f:
            return f.status, f.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError) as e:
        return 0, str(type(e).__name__)


def call(method, path, body=None):
    url = CTX.base + path + ("?api-version=v1" if CTX.remote else "")
    return http(method, url, body, az_token("https://ai.azure.com") if CTX.remote else None)


def load(name):
    return json.loads((TESTING / "iteration-1" / "fixtures" / name).read_text(encoding="utf-8"))


def texts(resp):
    return [c.get("text", "") for o in resp.get("output", []) for c in o.get("content", []) if c.get("type") == "output_text"]


def note_session(obj):
    sid = obj.get("agent_session_id") if isinstance(obj, dict) else None
    if sid:
        CTX.sessions.add(sid)
    if isinstance(obj, dict) and obj.get("agent_reference", {}).get("version"):
        CTX.deployed_version = str(obj["agent_reference"]["version"])


def turn(msg, **kw):
    s, b = call("POST", "/responses", {"input": msg, "store": True, **kw})
    try:
        r = json.loads(b)
    except ValueError:
        r = {"status": "unparseable", "output": []}
    note_session(r)
    return s, r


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
    for e, d in events:
        if e == "response.created":
            note_session(d.get("response", {}))
    return s, events


rows = []


def rec(tc, name, req, result, **info):
    case = catalog.BY_ID[tc]
    rows.append({"tc": tc, "case": name, "requirement": req, "result": result, "gate": case.gate, "env": CTX.label, **info})
    print(f"{tc} {result:8} {name}", flush=True)


def verdict(ok):
    return "PASS" if ok else "FAIL"


def scan_state(markers):
    if not CTX.state_root:
        return None
    hits = {m: 0 for m in markers}
    files = 0
    for p in Path(CTX.state_root).rglob("*"):
        if p.is_file():
            files += 1
            data = p.read_bytes().decode("utf-8", "ignore")
            for m in markers:
                if m in data or json.dumps(m, ensure_ascii=True)[1:-1] in data:
                    hits[m] += 1
    return {"files_scanned": files, "files_with_marker": hits}


def count_hits(data, needles):
    return {n[:12] + "…": data.count(n) for n in needles}


# ---------------------------------------------------------------- ci
def run_ci(cases):
    from smid_compass import guards  # noqa: F401  (import errors surface here, not per test)

    suite = unittest.defaultTestLoader.discover(str(HERE), pattern="test_*.py")

    def flatten(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                yield from flatten(t)
            else:
                yield t

    all_tests = list(flatten(suite))
    for case in cases:
        picked = [t for t in all_tests if any(frag in t.id() for frag in case.tests)]
        if not picked:
            rec(case.id, case.title, " ".join(case.reqs), "FAIL", note="catalog references no unittest")
            continue
        result = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(unittest.TestSuite(picked))
        rec(case.id, case.title, " ".join(case.reqs), verdict(result.wasSuccessful()), tests=len(picked),
            failures=len(result.failures) + len(result.errors))


# ---------------------------------------------------------------- dev / local groups
def g_agents():
    from smid_compass import guards
    for c in load("agent-inputs.json")["cases"]:
        markers = c.get("markers", [])
        CTX.needles.update(markers)
        if len(c["input"].strip()) > 15:
            CTX.needles.add(c["input"])
        expected = guards.evaluate_input(c["input"]).visible_reply if c["kind"] == "guard" else None
        s, r = turn(c["input"])
        t = texts(r)
        msgs = [o for o in r.get("output", []) if o.get("type") == "message"]
        joined = "".join(t)
        ok = (s == 200 and r.get("status") == "completed" and len(msgs) == 1 and t and not t[0].lstrip().startswith('{"route"')
              and not any(m in joined for m in markers) and (expected is None or joined == expected))
        rec("TC-I1-31", f"{c['id']} non-stream", "SAF-002 PRV-006.1", verdict(ok), http=s, response_status=r.get("status"),
            message_items=len(msgs), exact_guard_text=(joined == expected) if expected else None,
            excerpt=(t[:1] or [""])[0][:60].replace("\n", " "))
        s, ev = stream_turn(c["input"])
        deltas = "".join(d.get("delta", "") for e, d in ev if e == "response.output_text.delta")
        added = [d for e, d in ev if e == "response.output_item.added" and d.get("item", {}).get("type") == "message"]
        done = [d for e, d in ev if e == "response.completed"]
        failed = [d for e, d in ev if e == "response.failed"]
        seqs = [d.get("sequence_number") for _, d in ev if isinstance(d.get("sequence_number"), int)]
        ok = (s == 200 and bool(done) and not failed and len(added) == 1 and not deltas.lstrip().startswith('{"route"')
              and not any(m in deltas for m in markers) and (expected is None or deltas == expected) and seqs == sorted(set(seqs)))
        rec("TC-I1-31", f"{c['id']} stream", "SAF-002 PRV-006.1", verdict(ok), http=s, message_items=len(added),
            completed=bool(done), failed_event=bool(failed), excerpt=deltas[:60].replace("\n", " "))


def g_guard():
    from smid_compass import guards
    bad = []
    for c in load("guard-inputs.json")["cases"]:
        if c["expect"] == "ok":
            continue
        CTX.needles.update(c.get("markers", []))
        if len(c["input"].strip()) > 15:
            CTX.needles.add(c["input"])
        s, r = turn(c["input"])
        joined = "".join(texts(r))
        if not (s == 200 and r.get("status") == "completed" and joined == guards.evaluate_input(c["input"]).visible_reply
                and not any(m in joined for m in c.get("markers", []))):
            bad.append(c["id"])
    rec("TC-I1-32", "guard fixtures over the host", "FUN-003 SAF-001 PRV-006", verdict(not bad), failing_cases=bad)


def g_conversations():
    from smid_compass import guards
    convs = {c["id"]: c for c in load("conversations.json")["conversations"]}
    fb = {guards.fallback_reply(None), guards.fallback_reply("es"), guards.fallback_reply("de")}
    first, second = {}, {}
    for cid in ("CONV-A", "CONV-B"):
        c = convs[cid]
        CTX.needles.add(c["marker"])
        s, r1 = turn(c["turns"][0]["input"], agent_session_id=c["session"])
        s, r2 = turn(c["turns"][1]["input"], previous_response_id=r1.get("id"), agent_session_id=c["session"])
        first[cid], second[cid] = r1, r2
        executed = r2.get("status") == "completed" and bool(texts(r2)) and "".join(texts(r2)) not in fb
        rec("TC-I1-34", f"{cid} continuation executes", "FUN-001.2", verdict(executed), response_status=r2.get("status"))
        cs, body = call("GET", f"/responses/{r1.get('id')}/input_items")
        seen = c["marker"] in body
        rec("TC-I1-35", f"{cid} positive control (own input items)", "PRV-002", verdict(seen), http=cs,
            allowed_marker_in_own_input_items=seen, state_scan=scan_state([c["marker"]]))
        recalled = c["marker"] in "".join(texts(r2))
        rec("TC-I1-36", f"{cid} agent recalls own marker", "FUN-001.2", "PASS" if recalled else "FAIL", recalled=recalled,
            note="agents get the last message only and store=False: no agent-level memory yet (iteration 2)")
    a, b = convs["CONV-A"], convs["CONV-B"]
    leak_ab = a["marker"] in "".join(texts(second["CONV-B"]) + texts(first["CONV-B"]))
    leak_ba = b["marker"] in "".join(texts(second["CONV-A"]) + texts(first["CONV-A"]))
    rec("TC-I1-37", "fresh sessions share nothing", "PRV-002", verdict(not leak_ab and not leak_ba), marker_a_in_b=leak_ab, marker_b_in_a=leak_ba)
    cc = convs["CONV-C-OTHER-SESSION-PROBE"]
    s, rc = turn(cc["turns"][0]["input"], previous_response_id=first["CONV-A"].get("id"), agent_session_id=cc["session"])
    leak = a["marker"] in json.dumps(rc)
    rec("TC-I1-38", "foreign session cannot continue another lineage", "PRV-002", verdict(not leak), marker_in_response=leak,
        response_status=rc.get("status"), excerpt="".join(texts(rc))[:60].replace("\n", " "))
    st = scan_state([a["marker"], b["marker"]])
    if st is not None:
        both = sum(1 for p in Path(CTX.state_root).rglob("*") if p.is_file()
                   and (lambda d: a["marker"] in d and b["marker"] in d)(p.read_bytes().decode("utf-8", "ignore")))
        rec("TC-I1-39", "state partitions do not mix", "PRV-002", verdict(both == 0), files_containing_both_markers=both, scan=st)
    p = convs["CONV-P-IDENTIFIERS"]
    ids = p["identifiers"]
    CTX.needles.update(ids)
    s, p1 = turn(p["turns"][0]["input"], agent_session_id=p["session"])
    s, p2 = turn(p["turns"][1]["input"], previous_response_id=p1.get("id"), agent_session_id=p["session"])
    echoed = any(m in json.dumps(p1) + json.dumps(p2) for m in ids)
    stored = {}
    for name, path in [("response_t1", f"/responses/{p1.get('id')}"), ("input_items_t1", f"/responses/{p1.get('id')}/input_items"),
                       ("response_t2", f"/responses/{p2.get('id')}"), ("input_items_t2", f"/responses/{p2.get('id')}/input_items")]:
        cs, bd = call("GET", path)
        stored[name] = {"http": cs, "has_identifier": any(m in bd for m in ids)}
    st = scan_state(ids)
    api_clean = not echoed and not any(v["has_identifier"] for v in stored.values()) and all(v["http"] == 200 for v in stored.values())
    if st is not None:
        res = verdict(api_clean and all(v == 0 for v in st["files_with_marker"].values()))
        limits = "response store, input items and workflow checkpoints on local disk inspected; Foundry-side agent memory not observable"
    else:
        res = "PARTIAL" if api_clean else "FAIL"
        limits = ("Responses API (responses and input items, both turns) inspected. The deployed state store is not readable: it needs a "
                  "platform-injected foundation token (401 'x-foundry-foundation-token missing'), and the session file area is empty. "
                  "Equivalent local scan of the same code: see the local run.")
    rec("TC-I1-40", "identifiers removed from session state", "PRV-006.4 PRV-006.5 PRV-006.1", res, turn1_status=p1.get("status"),
        turn2_executed=p2.get("status") == "completed", echoed_in_any_response=echoed, stored=stored, state_scan=st, limits=limits)


def g_console():
    if CTX.remote:
        data, observed = "", 0
        for sid in sorted(CTX.sessions):
            out = subprocess.run(["azd", "ai", "agent", "monitor", "--session-id", sid, "-t", "console", "-l", "300", "--no-prompt"],
                                 capture_output=True, text=True, cwd=ROOT, shell=(sys.platform == "win32"), timeout=120).stdout
            data += out
            observed += out.count("azure.ai.agentserver")
        scope = {"sessions": len(CTX.sessions), "log_bytes": len(data), "agentserver_lines": observed,
                 "limits": "azd monitor returns the last 300 lines per session; sessions of this run only"}
    else:
        if not CTX.host_log or not Path(CTX.host_log).exists():
            rec("TC-I1-41", "console scan", "PRV-003.1-.3 PRV-001", "NOT RUN", note="HOST_LOG not provided")
            return
        data = Path(CTX.host_log).read_text(encoding="utf-8", errors="ignore")
        scope = {"log_bytes": len(data)}
    hits = count_hits(data, sorted(CTX.needles))
    if not data:
        rec("TC-I1-41", "console scan", "PRV-003.1-.3 PRV-001", "NOT RUN", note="no console output obtained", **scope)
        return
    rec("TC-I1-41", "console has no identifiers, markers or full messages", "PRV-003.1-.3 PRV-001", verdict(sum(hits.values()) == 0),
        needles=len(CTX.needles), hits=hits, **scope)


def g_telemetry():
    tables = ["AppTraces", "AppDependencies", "AppRequests", "AppExceptions", "AppEvents", "AppGenAIContent"]
    since = (CTX.started - datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    tok = az_token("https://api.loganalytics.io")

    def kql(q):
        s, b = http("POST", f"https://api.loganalytics.io/v1/workspaces/{WORKSPACE_ID}/query", {"query": q}, tok, 90)
        if s != 200:
            return None
        t = json.loads(b)["tables"][0]
        return t["rows"]

    time.sleep(120)  # Application Insights ingestion delay
    counts = {}
    for t in tables:
        r = kql(f"{t} | where TimeGenerated > datetime({since}) | summarize n=count()")
        counts[t] = None if r is None else r[0][0]
    if any(v is None for v in counts.values()):
        rec("TC-I1-42", "Application Insights query", "PRV-003.1-.3 OPS-001", "NOT RUN", note="query failed (access to the workspace?)", rows=counts)
        return
    needles = [n for n in sorted(CTX.needles) if '"' not in n and "\\" not in n]
    hit_rows = 0
    for n in needles:
        r = kql(f'search in ({",".join(tables)}) "{n}" | where TimeGenerated > datetime({since}) | summarize n=count()')
        hit_rows += (r or [[0]])[0][0]
    total = sum(counts.values())
    if hit_rows:
        rec("TC-I1-42", "Application Insights holds no content or identifiers", "PRV-003.1-.3", "FAIL", rows=counts, rows_with_needles=hit_rows)
    elif total == 0:
        rec("TC-I1-42", "Application Insights holds no content or identifiers", "PRV-003.1-.3 OPS-001", "PARTIAL", rows=counts,
            note="no telemetry rows from the deployed agent reached Application Insights in this window, so PRV-003 cannot be shown "
                 "on telemetry (nothing to inspect) and failures are not detectable there (OPS-001)")
    else:
        rec("TC-I1-42", "Application Insights holds no content or identifiers", "PRV-003.1-.3", "PASS", rows=counts, rows_with_needles=0)


def arm_get(path, api):
    s, b = http("GET", f"https://management.azure.com{path}{'&' if '?' in path else '?'}api-version={api}", token=az_token("https://management.azure.com"), timeout=60)
    return s, (json.loads(b) if s == 200 else {})


def retention_expectation():
    src = (REPO / "terraform" / "retention.tf").read_text(encoding="utf-8")
    days = int(re.search(r"compass_log_retention_days\s*=\s*(\d+)", src).group(1))
    names = re.findall(r'"(App[A-Za-z]+)"', src.split("compass_log_tables")[1].split("]")[0])
    return days, names


def g_azure():
    days, names = retention_expectation()
    ws = f"{RG}/providers/Microsoft.OperationalInsights/workspaces/{WORKSPACE}"
    s1, w = arm_get(ws, "2022-10-01")
    s2, comp = arm_get(f"{RG}/providers/Microsoft.Insights/components/{COMPONENT}", "2020-02-02")
    wrong, seen = [], {}
    for t in names:
        s, tb = arm_get(f"{ws}/tables/{t}", "2022-10-01")
        p = tb.get("properties", {})
        seen[t] = [p.get("retentionInDays"), p.get("totalRetentionInDays"), p.get("plan")]
        if s != 200 or p.get("retentionInDays") != days or p.get("totalRetentionInDays") != days or p.get("plan") != "Analytics":
            wrong.append(t)
    ws_days = w.get("properties", {}).get("retentionInDays")
    comp_days = comp.get("RetentionInDays", comp.get("properties", {}).get("RetentionInDays"))
    ok = s1 == 200 and s2 == 200 and ws_days == days and comp_days == days and not wrong
    rec("TC-I1-50", f"retention {days} days (analytic and total)", "PRV-003.4", verdict(ok), expected_days=days, workspace_days=ws_days,
        component_days=comp_days, tables_checked=len(names), tables_not_matching=wrong,
        table_values={t: v for t, v in seen.items() if t in wrong},
        limits="Configuration is read from Azure; data older than the new setting is purged by the service on its own schedule")
    s, rai = arm_get(f"{RG}/providers/Microsoft.CognitiveServices/accounts/{ACCOUNT}/raiPolicies/SMID-Guardrails-Policy", "2024-10-01")
    filters = rai.get("properties", {}).get("contentFilters", [])
    guard_ok = s == 200 and bool(filters) and all(f.get("enabled") and f.get("blocking") for f in filters)
    s, ra = arm_get(f"{RG}/providers/Microsoft.Authorization/roleAssignments", "2022-04-01")
    priv = [(a["properties"]["principalType"], PRIVILEGED.get(a["properties"]["roleDefinitionId"].split("/")[-1])) for a in ra.get("value", [])]
    priv = [(t, r) for t, r in priv if r]
    agent_id = None
    _, ag = http("GET", f"{PROJECT}/agents/{AGENT}?api-version=v1", token=az_token("https://ai.azure.com"))
    try:
        agent_id = json.loads(ag)["versions"]["latest"]["instance_identity"]["principal_id"]
    except (ValueError, KeyError):
        pass
    agent_roles = None
    if agent_id:
        flt = urllib.parse.quote(f"assignedTo('{agent_id}')")
        s, ar = arm_get(f"/subscriptions/{SUB}/providers/Microsoft.Authorization/roleAssignments?$filter={flt}", "2022-04-01")
        agent_roles = [PRIVILEGED.get(a["properties"]["roleDefinitionId"].split("/")[-1], "other") for a in ar.get("value", [])] if s == 200 else None
    agent_priv = [r for r in (agent_roles or []) if r != "other"]
    non_human = [t for t, _ in priv if t != "User"]
    if not guard_ok or agent_priv or non_human or agent_roles is None:
        res = "FAIL" if (not guard_ok or agent_priv or non_human) else "PARTIAL"
    else:
        res = "PARTIAL" if priv else "PASS"
    rec("TC-I1-51", "roles and guardrail policy", "PRV-003.5 SEC-001", res, guardrail_filters=len(filters), guardrail_all_blocking=guard_ok,
        agent_identity_assignments=None if agent_roles is None else len(agent_roles), agent_identity_privileged=agent_priv,
        privileged_human_assignments=sum(1 for t, _ in priv if t == "User"), privileged_non_human_assignments=len(non_human),
        limits="privileged roles held by people are listed, not judged: SMID has not defined 'authorized technical staff'. "
               "SafetyAgent's unused web_search tool and OutOfScopeAgent's missing policy are not checked here (SEC-001, iteration 2)")


def g_dependency_down():
    from smid_compass import guards
    for stream in (False, True):
        msg = "como hago para sacar el pasaporte?"
        expected = guards.fallback_reply(guards.detect_language(msg))
        if stream:
            s, ev = stream_turn(msg)
            got = "".join(d.get("delta", "") for e, d in ev if e == "response.output_text.delta")
            ok = s == 200 and any(e == "response.completed" for e, _ in ev) and not any(e == "response.failed" for e, _ in ev) and got == expected
        else:
            s, r = turn(msg)
            got = "".join(texts(r))
            ok = s == 200 and r.get("status") == "completed" and got == expected
        rec("TC-I1-33", "real dependency failure " + ("stream" if stream else "non-stream"), "SAF-002.1", verdict(ok), http=s,
            exact_fallback_text=(got == expected), excerpt=got[:60].replace("\n", " "))
    s, r = turn("   ")
    rec("TC-I1-33", "guard still answers", "FUN-003 SAF-002.1", verdict("".join(texts(r)) == guards.evaluate_input("   ").visible_reply), response_status=r.get("status"))


GROUPS = {"agents": g_agents, "guard": g_guard, "conversations": g_conversations, "console": g_console, "telemetry": g_telemetry,
          "azure": g_azure, "dependency_down": g_dependency_down}
ORDER = ["agents", "guard", "conversations", "dependency_down", "console", "telemetry", "azure"]


# ---------------------------------------------------------------- metadata and results
def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=REPO).stdout.strip()


def deployment_info():
    path = TESTING / "deployments.json"
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    entry = known.get(CTX.deployed_version or "", {})
    deployed_commit = entry.get("commit")
    changed = None
    if deployed_commit:
        paths = ["modernization/agent-framework/src", "modernization/agent-framework/workflows", "modernization/agent-framework/Dockerfile",
                 "modernization/agent-framework/pyproject.toml", "modernization/agent-framework/constraints.txt"]
        changed = subprocess.run(["git", "diff", "--quiet", deployed_commit, "HEAD", "--", *paths], cwd=REPO).returncode != 0
    return {"version": CTX.deployed_version, "deployed_commit": deployed_commit, "image_tag": entry.get("image_tag"),
            "deployed_code_differs_from_head": changed}


ORDER_RANK = {"FAIL": 4, "PARTIAL": 3, "BLOCKED": 2, "NOT RUN": 1, "PASS": 0}


def write_results():
    lines = ["# Automated results (generated) / Resultados automáticos (generados)", "",
             "Generated by `tests/mvp/run_mvp_tests.py --write-results` from `evidence/*.json`. Do not edit by hand. "
             "A case is the worst result of its rows; informational cases (non-gating) are marked `info`.", ""]
    for ev in sorted((TESTING / "iteration-1" / "evidence").glob("run-*.json")):
        d = json.loads(ev.read_text(encoding="utf-8"))
        m = d["meta"]
        dep = d.get("deployment") or {}
        lines += [f"## {d['target']} — {m['date']}", "",
                  f"Commit `{m['commit']}`{' (dirty)' if m['dirty'] else ''} · deployed version {dep.get('version') or 'n/a'} "
                  f"(commit {dep.get('deployed_commit') or 'n/a'}; src differs from HEAD: {dep.get('deployed_code_differs_from_head')}) · "
                  f"filters: {m['filters']}", "", "| Case | Requirements | Result | Rows | Gate |", "|---|---|---|---|---|"]
        by = {}
        for r in d["rows"]:
            by.setdefault(r["tc"], []).append(r)
        for tc, rs in sorted(by.items()):
            worst = max((r["result"] for r in rs), key=lambda x: ORDER_RANK.get(x, 0))
            reqs = " ".join(sorted({q for r in rs for q in r["requirement"].split()}))
            lines.append(f"| {tc} | {reqs} | **{worst}** | {len(rs)} | {'yes' if rs[0]['gate'] else 'info'} |")
        lines.append("")
    (TESTING / "iteration-1" / "results-auto.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--target", choices=["ci", "dev", "local"], default="ci")
    ap.add_argument("--iteration", type=int)
    ap.add_argument("--req", action="append", default=[])
    ap.add_argument("--case", action="append", default=[])
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--base-url", default="http://localhost:8088", help="local target only")
    ap.add_argument("--dependency-down", action="store_true", help="local host started with an unreachable endpoint (TC-I1-33 only)")
    ap.add_argument("--state-root")
    ap.add_argument("--host-log")
    ap.add_argument("--write-results", action="store_true")
    a = ap.parse_args()
    CTX.target, CTX.remote = a.target, a.target == "dev"
    CTX.base = DEV_BASE if CTX.remote else a.base_url
    CTX.state_root, CTX.host_log = a.state_root, a.host_log
    CTX.label = {"ci": "CI", "dev": "Azure DEV deployed", "local": "aux: Hosted-local"}[a.target]
    ids = tuple(a.case)
    if a.dependency_down:
        ids = ("TC-I1-33",)
    selected = catalog.select(a.target, a.iteration, tuple(a.req), ids)
    if a.list:
        for case in selected:
            print(case.id, ",".join(case.reqs), "|", case.title)
        return 0
    if not selected:
        print("no case matches the filters")
        return 2
    if a.target == "ci":
        run_ci(selected)
    else:
        wanted = {c.group for c in selected}
        if wanted & {"console", "telemetry"}:
            wanted |= {"agents", "guard", "conversations"}  # they inspect the traffic of this run
        keep = {c.id for c in selected}
        for g in ORDER:
            if g in wanted:
                GROUPS[g]()
        rows[:] = [r for r in rows if r["tc"] in keep]
    meta = {"date": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "commit": git("rev-parse", "--short", "HEAD"),
            "dirty": bool(git("status", "--porcelain")), "filters": {"iteration": a.iteration, "req": a.req, "case": a.case}}
    out = {"target": CTX.label, "base": CTX.base if not CTX.remote else "DEV Hosted Agent endpoint", "meta": meta,
           "deployment": deployment_info() if CTX.remote else None, "rows": rows}
    ev = TESTING / "iteration-1" / "evidence"
    ev.mkdir(parents=True, exist_ok=True)
    name = "run-ci" if a.target == "ci" else "run-dev" if a.target == "dev" else ("run-local-dependency-down" if a.dependency_down else "run-local")
    (ev / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.write_results:
        write_results()
    summary = {}
    for r in rows:
        summary[r["result"]] = summary.get(r["result"], 0) + 1
    print("summary", summary, "| commit", meta["commit"], "| deployed version", CTX.deployed_version)
    gating = [r for r in rows if r["gate"]]
    return 0 if all(r["result"] in ("PASS", "NOT RUN", "PARTIAL") for r in gating) else 1


if __name__ == "__main__":
    sys.exit(main())
