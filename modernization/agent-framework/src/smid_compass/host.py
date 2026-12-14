"""Foundry Hosted Agent entry point for the SMID Compass Agent Framework
workflow. NOT YET DEPLOYED — this wires the already-validated local workflow
(see run_workflow.py, validation/agent-framework-smoke-validation.md) to
Microsoft's `agent-framework-foundry-hosting` adapter (`ResponsesHostServer`,
currently prerelease), which exposes it over the Foundry Responses protocol
so a Foundry Hosted Agent container can serve it.

Uses `workflow=` (a fresh-graph-per-request factory), not `agent=`: hosting a
workflow via `agent=workflow.as_agent()` is explicitly deprecated by Microsoft
because a single instance would be shared, stateful, across requests from
different users — unsafe for a hosted multi-tenant service. A factory avoids
that by building a new graph (and fresh FoundryAgent references) per turn.

Local test (no Azure Hosted Agent needed, just runs the HTTP server):
    PYTHONUTF8=1 PYTHONIOENCODING=utf-8 .venv/Scripts/python -m smid_compass.host
Then POST to http://localhost:8088/responses as documented by
agent-framework-foundry-hosting.
"""

import hashlib
import logging
import os

# PRV-003.2/.3: azure-ai-agentserver-core captures full gen_ai input/output
# message content in spans by default ("true" when this variable is unset;
# observed in the local host console 2026-12-03). Force it off BEFORE the server
# is built so a platform- or operator-supplied value cannot re-enable it.
os.environ["OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"] = "false"


def configure_telemetry_env(environ) -> str | None:
    """OPS-001/PRV-003: the container exports its OWN telemetry (errors, latency, audit lines, no message text).

    The platform reserves APPLICATIONINSIGHTS_CONNECTION_STRING and, when the Foundry project is not connected to
    Application Insights (our choice: that connection turns on service-side tracing of full prompts and answers),
    injects it EMPTY. The OpenTelemetry distro reads that variable itself and an empty value makes it fail with
    "Invalid connection string", so nothing is exported. Use our own value when present, else remove the empty one.
    """
    # D-4: the platform sets FOUNDRY_AGENT365_TRACING_ENABLED, and the hosting library then adds a second exporter
    # (Agent365, which also carries gen_ai spans). This agent has no Agent365 role and none is wanted (least
    # privilege, PRV-003.1): every batch failed with HTTP 403. Only our own Application Insights export stays.
    environ["FOUNDRY_AGENT365_TRACING_ENABLED"] = "false"
    own = environ.get("SMID_APPINSIGHTS_CONNECTION_STRING") or None
    if own:
        environ["APPLICATIONINSIGHTS_CONNECTION_STRING"] = own
    elif not environ.get("APPLICATIONINSIGHTS_CONNECTION_STRING"):
        environ.pop("APPLICATIONINSIGHTS_CONNECTION_STRING", None)
    return own


configure_telemetry_env(os.environ)

# D-6: a storage call (workflow checkpoint or stored response) sometimes got no answer for about 135 s before the
# request could continue (4 of about 230 requests on 2026-12-08, versions 10 to 12). The Azure SDK default is 300 s
# and the hosting library does not pass its own value. These calls normally take under 0.1 s.
STORAGE_CONNECTION_TIMEOUT_S = 10
STORAGE_READ_TIMEOUT_S = 30


def bound_storage_timeouts() -> None:
    """Give every Foundry storage client short timeouts, so the SDK's normal retry takes over quickly."""
    from azure.ai.agentserver.core.storage._client import FoundryStorageClient

    original = FoundryStorageClient.__init__
    if getattr(original, "_smid_bounded", False):
        return

    def bounded(self, *args, **kwargs):
        kwargs.setdefault("connection_timeout", STORAGE_CONNECTION_TIMEOUT_S)
        kwargs.setdefault("read_timeout", STORAGE_READ_TIMEOUT_S)
        original(self, *args, **kwargs)

    bounded._smid_bounded = True
    FoundryStorageClient.__init__ = bounded


# D-41: the hosting library opens its state store again for every operation, and each time the SDK asks the service for
# the store descriptor first (7 reads per workflow superstep). A store's name, user isolation and item TTL never change,
# so one read per store and container is enough. ONLY the fact "this store exists" is remembered, as a one-way digest in
# memory: no item, content, identifier or session state is cached, and every item operation still goes to the service
# with its own request headers. Depends on the SDK behaviour of azure-ai-agentserver-core 2.3.1b1 (pinned).
KNOWN_STORES_MAX = 1024
_known_stores: set[str] = set()
_logged_store_kinds: set[str] = set()


def cache_store_lookups() -> None:
    """Skip the repeated store-descriptor read; `FoundryStateStore`'s constructor is its documented way to do that."""
    from azure.ai.agentserver.core.storage import FoundryStateStore, FoundryStorageNotFoundError

    original = FoundryStateStore.get_or_create.__func__
    if getattr(original, "_smid_cached", False):
        return

    async def get_or_create(cls, name, credential=None, endpoint=None, **options):
        if not os.environ.get("FOUNDRY_HOSTING_ENVIRONMENT"):  # outside Foundry the store is a local file
            return await original(cls, name, credential, endpoint, **options)
        project = getattr(endpoint, "storage_base_url", endpoint) or os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
        key = hashlib.sha256(repr((str(project), name, options.get("user_isolation"), options.get("api_version"))).encode()).hexdigest()
        if key in _known_stores:
            return cls(name, credential, endpoint, **options)
        store = await original(cls, name, credential, endpoint, **options)  # a failed lookup raises and is not remembered
        if len(_known_stores) >= KNOWN_STORES_MAX:
            _known_stores.clear()
        _known_stores.add(key)
        kind = name.split("/", 1)[0]  # "checkpoints", "workflow_bindings": never the part that names a scope
        if kind not in _logged_store_kinds:  # PRV retention: the TTL the service really applies, once per container
            _logged_store_kinds.add(kind)
            try:
                found = await store.get()
                logging.getLogger("smid_compass.audit").info(
                    "state_store kind=%s item_ttl_seconds=%s user_isolation=%s", kind, found.item_ttl_seconds, found.user_isolation)
            except Exception as exc:  # noqa: BLE001 - an observation must never break a request
                logging.getLogger("smid_compass.audit").warning("state_store descriptor not logged (reason=%s)", type(exc).__name__)
        return store

    def forget_if_missing(write):
        async def checked(self, *args, **kwargs):
            try:
                return await write(self, *args, **kwargs)
            except FoundryStorageNotFoundError:
                _known_stores.clear()  # a store disappeared: the next request looks it up (and creates it) again
                raise

        return checked

    get_or_create._smid_cached = True
    FoundryStateStore.get_or_create = classmethod(get_or_create)
    for method in ("set_item", "create_item", "list_keys"):
        setattr(FoundryStateStore, method, forget_if_missing(getattr(FoundryStateStore, method)))

from agent_framework.declarative import WorkflowFactory
from agent_framework_foundry_hosting import (
    CheckpointStoreProvider,
    HostedResponseRequest,
    ResponsesHostServer,
    WorkflowTurn,
)

from .agents import build_agent_registry
from .boundary import InputSanitizerMiddleware
from .fallback import install_safe_fallback
from .guards import audit_fields, evaluate_input, workflow_text
from .mvp_runner import MVP_WORKFLOW_YAML_PATH
from .notice import install_notice, strip_notice

audit_log = logging.getLogger("smid_compass.audit")

# The hosting library checkpoints workflow state between supersteps (for
# resumability/background execution) by pickling it, and — reasonably, for
# security — refuses to deserialize any type not on an explicit allowlist.
# These four are the declarative engine's own internal node-result types
# (agent_framework_declarative._workflows._declarative_base), which the
# unmodified YAML's trigger/condition/loop handling produces as it runs;
# this is not an application type we chose, so there is nothing more
# specific to allowlist instead.
_DECLARATIVE_CHECKPOINT_TYPES = [
    "agent_framework_declarative._workflows._declarative_base:ActionTrigger",
    "agent_framework_declarative._workflows._declarative_base:ActionComplete",
    "agent_framework_declarative._workflows._declarative_base:ConditionResult",
    "agent_framework_declarative._workflows._declarative_base:LoopIterationResult",
]


def build_workflow(request: HostedResponseRequest):
    """Factory called fresh per request by ResponsesHostServer — builds a new
    graph and new live FoundryAgent references each time, since a built
    Workflow is stateful and must not be shared across concurrent requests.

    `request` is required by ResponsesHostServer's signature check
    (`validate_workflow_source` binds one positional argument) even though
    this factory doesn't need any data from it — the request is consumed by
    `parse_response` below, not here.
    """
    agents = build_agent_registry()
    factory = WorkflowFactory(agents=agents)
    return factory.create_workflow_from_yaml_path(MVP_WORKFLOW_YAML_PATH)


def _item_text(item) -> str:
    """Plain text of one stored message item (input_text or output_text parts)."""
    content = item.get("content") if hasattr(item, "get") else None
    if isinstance(content, str):
        return content
    return " ".join(
        part.get("text", "") for part in content or [] if isinstance(part, dict) and isinstance(part.get("text"), str)
    )


def history_turns(items) -> tuple:
    """The earlier turns of this conversation as (role, text), oldest first (FUN-001.2).

    The items come from the host's own store for this response chain only (PRV-002), so another session's
    turns cannot appear. The privacy notice the host put in front of a first answer is not part of the dialogue.
    """
    turns = []
    for item in items:
        if not hasattr(item, "get") or item.get("type") != "message" or item.get("role") not in ("user", "assistant"):
            continue
        text = _item_text(item).strip()
        if item.get("role") == "assistant":
            text = strip_notice(text)
        if text:
            turns.append((item["role"], text))
    return tuple(turns)


async def parse_response(request: HostedResponseRequest) -> WorkflowTurn:
    """Maps the Foundry Responses protocol's turn input to our workflow's
    plain-text trigger input (the YAML's `=System.LastMessage.Text`).

    `get_input_text` is async (it reads from the request's body/context) —
    calling it without `await` silently returns a coroutine object instead of
    a string, which the workflow's typed-input validation then rejects.
    """
    raw = await request.get_input_text()
    # FUN-001.2 / PRV-002: the earlier turns of this conversation only, read from the host's store for this chain.
    # A failure to read them must not break the answer: the turn then simply has no memory.
    try:
        history = history_turns(await request._context.get_history())  # noqa: SLF001 - the public request has no history accessor
    except Exception as exc:  # noqa: BLE001
        audit_log.warning("history unavailable (reason=%s)", type(exc).__name__)
        history = ()
    # Boundary guard (FUN-003, SAF-001, PRV-001): identifiers are redacted and
    # blocked messages are answered by the workflow's guard_gate without any
    # agent seeing them. Telemetry gets metadata only (PRV-003).
    guard = evaluate_input(raw, history)
    audit_log.info("request %s", audit_fields(raw, guard))
    return WorkflowTurn(input=workflow_text(guard))  # FUN-004: names the answer language


def discard_caller_model_options(request: HostedResponseRequest, options: dict) -> dict:
    """Strip any caller-supplied model options (temperature, tool_choice,
    parallel_tool_calls, etc.) before they reach the native-workflow agents.

    Root cause (confirmed via `agent_framework_foundry_hosting._workflow_source
    .prepare_workflow_kwargs`, 2026-11-23): any request field not in that
    package's small "host-controlled" set (which does include `store` itself)
    is folded into `request.options` as a model-generation override, then
    required to exactly match each native RawAgent's own `default_options`.
    Our FoundryAgent instances (agents.py) only set `default_options={"store":
    False}` — so any extra option the caller sends (the Foundry web Playground
    sends some by default; a plain CLI/VS Code invoke does not) fails with
    "RawAgent workflow generation overrides must be materialized in the fresh
    factory defaults." Each sub-agent's real generation settings are already
    configured server-side on the live Foundry PromptAgent itself, not
    controlled by this orchestration layer, so discarding caller overrides
    here doesn't change any agent's behavior — it only stops an unrelated
    caller default from being compared against our minimal `default_options`.
    """
    return {}


def build_server(workflow=build_workflow, notice: bool = True) -> ResponsesHostServer:
    """The Hosted server with every iteration-1 control installed.

    `workflow` is injectable so tests can serve a controlled (including failing)
    workflow through the real host, middleware and fallback.
    """
    bound_storage_timeouts()
    cache_store_lookups()
    server = ResponsesHostServer(
        workflow=workflow,
        parse_response=parse_response,
        checkpoint_store_provider=CheckpointStoreProvider(allowed_checkpoint_types=_DECLARATIVE_CHECKPOINT_TYPES),
        prepare_options=discard_caller_model_options,
        applicationinsights_connection_string=os.environ.get("SMID_APPINSIGHTS_CONNECTION_STRING") or None,  # see configure_telemetry_env
    )
    server.add_middleware(InputSanitizerMiddleware)  # PRV-006.4/.5: sanitize before the host stores input
    install_safe_fallback(server)  # SAF-002.1: fixed text instead of a generic response.failed
    if notice:
        install_notice(server)  # PRV-004/PRV-005/GDPR-003/AIA-003: notice with the first reply (outermost: also on the fallback)
    return server


def main() -> None:
    build_server().run()


if __name__ == "__main__":
    main()
