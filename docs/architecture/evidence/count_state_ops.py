"""Evidence for performance-root-cause-d6-d41-d38.md: count state-store operations per turn with the real host and the real
workflow, fake agents and no Azure. Read-only measurement (SDK methods are wrapped only inside this process).
Run from modernization/agent-framework:  .venv/Scripts/python ../../docs/architecture/evidence/count_state_ops.py"""
import collections, os, sys, tempfile
sys.path.insert(0, "src"); sys.path.insert(0, "tests/mvp")
os.environ["AGENTSERVER_STATE_ROOT"] = tempfile.mkdtemp(prefix="as")
import test_safety_review as sr
from azure.ai.agentserver.core.storage import FoundryStateStore
from starlette.testclient import TestClient
from smid_compass.host import build_server
count = collections.Counter()
def wrap(name, fn, classm=False):
    async def w(*a, **k):
        count[name] += 1
        return await fn(*a, **k)
    return w
orig = FoundryStateStore.get_or_create.__func__
async def goc(cls, *a, **k):
    count["get_or_create (GET store)"] += 1
    return await orig(cls, *a, **k)
FoundryStateStore.get_or_create = classmethod(goc)
for m in ("get_item", "set_item", "create_item", "delete_item", "list_keys"):
    setattr(FoundryStateStore, m, wrap(m, getattr(FoundryStateStore, m)))
def turn(client, text, **kw):
    count.clear()
    r = client.post("/responses", json={"input": text, "store": kw.pop("store", True), **kw}).json()
    return r, dict(count)
for label, route, web, q in [("privacy (no model)", "workshop", False, "¿Qué código te di?"), ("workshop", "workshop", False, "quiero aprender canva"),
                             ("passport+web", "passport", True, "quiero sacar pasaporte")]:
    with TestClient(build_server(workflow=lambda request: sr.mvp_workflow(route, needs_web=web), notice=False)) as client:
        r, c = turn(client, q, agent_session_id="local-measurement-session")
        total = sum(c.values()); print(label, r.get("status"), "total", total, c, "| output items:", len(r.get("output") or []))
        r2, c2 = turn(client, q, previous_response_id=r["id"], agent_session_id=r.get("agent_session_id") or "local-measurement-session"); print("   2nd turn", r2.get("status"), "total", sum(c2.values()), c2, "| error:", str(r2.get("error"))[:200], "| output items:", len(r2.get("output") or []))
        r3, c3 = turn(client, q, store=False); print("   store=false", r3.get("status"), "total", sum(c3.values()), c3)
