"""D-41: the store-descriptor cache of host.py, with the real SDK client and only its HTTP send replaced (no Azure)."""
import asyncio
import base64
import json
import os
import unittest
from importlib.metadata import version
from pathlib import Path
from unittest import mock

from azure.ai.agentserver.core.storage import FoundryStateStore, FoundryStorageNotFoundError
from azure.ai.agentserver.core.storage._client import FoundryStorageClient

from smid_compass import host

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://fake.invalid/api/projects/one"


class Response:
    def __init__(self, body):
        self.body = json.dumps(body)

    def text(self):
        return self.body


class FakeService:
    """Records every request and keeps stores and items the way the storage API would."""

    def __init__(self):
        self.stores, self.items, self.requests, self.fail = {}, {}, [], None

    async def send(self, client, request):
        path = request.url.split("/storage/", 1)[1].split("?")[0]
        project = request.url.split("/storage/", 1)[0]
        self.requests.append((request.method, path))
        if self.fail:
            raise self.fail
        name, _, key = path.removeprefix("state_stores").strip("/").partition("/items")
        store = (project, name)
        if request.method == "POST" and path == "state_stores":
            body = json.loads(request.content)
            encoded = base64.urlsafe_b64encode(body["name"].encode()).decode().rstrip("=")  # the SDK's path segment
            self.stores[(project, encoded)] = body
            return Response(body)
        if store not in self.stores:
            raise FoundryStorageNotFoundError("store not found")
        if not path.count("/items"):
            return Response(self.stores[store])
        if request.method == "PUT":
            self.items[(*store, key)] = json.loads(request.content)
        if (*store, key) not in self.items:
            raise FoundryStorageNotFoundError("item not found")
        return Response({"key": key.strip("/"), "value": self.items[(*store, key)].get("value"), "etag": "e"})

    def descriptor_reads(self):
        return sum(1 for method, path in self.requests if method == "GET" and path.startswith("state_stores/") and "/items" not in path)


class Credential:
    async def get_token(self, *scopes, **kwargs):
        raise AssertionError("no token is needed: the HTTP send is replaced")

    async def close(self):
        pass


class StoreCacheTests(unittest.TestCase):
    def setUp(self):
        host.cache_store_lookups()
        host._known_stores.clear()
        host._logged_store_kinds.clear()
        self.service = service = FakeService()

        async def send(client, request):
            return await service.send(client, request)

        for patch in (mock.patch.dict(os.environ, {"FOUNDRY_HOSTING_ENVIRONMENT": "1", "FOUNDRY_PROJECT_ENDPOINT": ENDPOINT}),
                      mock.patch.object(FoundryStorageClient, "_send_storage_request", send)):
            patch.start()
            self.addCleanup(patch.stop)

    def open(self, name, **options):
        options.setdefault("user_isolation", True)
        return FoundryStateStore.get_or_create(name, Credential(), **options)

    def test_the_descriptor_is_read_once_per_store(self):
        async def run():
            for _ in range(7):
                await (await self.open("checkpoints/scope-a")).aclose()

        asyncio.run(run())
        # first use: not found, created; then the one-time TTL audit read. Nothing for the six later uses.
        self.assertEqual(2, self.service.descriptor_reads())
        self.assertEqual(3, len(self.service.requests))

    def test_stores_projects_and_isolation_modes_do_not_share_entries(self):
        async def run():
            await self.open("checkpoints/scope-a")
            before = len(self.service.requests)
            for name, options in (("checkpoints/scope-b", {}), ("checkpoints/scope-a", {"user_isolation": False}),
                                  ("checkpoints/scope-a", {"endpoint": "https://fake.invalid/api/projects/two"})):
                count = len(self.service.requests)
                await self.open(name, **options)
                self.assertGreater(len(self.service.requests), count, (name, options))
            return before

        asyncio.run(run())
        self.assertEqual(4, len(host._known_stores))

    def test_only_digests_are_remembered_and_items_are_always_read_from_the_service(self):
        async def run():
            store = await self.open("checkpoints/scope-a")
            await store.set_item("k", {"text": "uno"})
            first = await (await self.open("checkpoints/scope-a")).get_item("k")
            await store.set_item("k", {"text": "dos"})
            second = await (await self.open("checkpoints/scope-a")).get_item("k")
            return first.value, second.value

        first, second = asyncio.run(run())
        self.assertEqual(({"text": "uno"}, {"text": "dos"}), (first, second))
        self.assertEqual(2, sum(1 for method, path in self.service.requests if method == "GET" and "/items/" in path))
        for entry in host._known_stores:
            self.assertRegex(entry, r"^[0-9a-f]{64}$")

    def test_the_audit_line_gives_the_ttl_and_no_name(self):
        with self.assertLogs("smid_compass.audit", "INFO") as logs:
            asyncio.run(self.open("checkpoints/scope-secret", item_ttl_seconds=2592000))
        self.assertIn("kind=checkpoints item_ttl_seconds=2592000 user_isolation=True", logs.output[0])
        self.assertNotIn("scope-secret", "".join(logs.output))

    def test_a_failed_lookup_is_not_remembered(self):
        self.service.fail = OSError("unreachable")
        with self.assertRaises(OSError):
            asyncio.run(self.open("checkpoints/scope-a"))
        self.assertEqual(set(), host._known_stores)

    def test_a_store_deleted_behind_the_cache_is_recreated_on_the_next_use(self):
        async def run():
            store = await self.open("checkpoints/scope-a")
            self.service.stores.clear()
            with self.assertRaises(FoundryStorageNotFoundError):
                await (await self.open("checkpoints/scope-a")).set_item("k", {"text": "uno"})
            store = await self.open("checkpoints/scope-a")
            await store.set_item("k", {"text": "uno"})

        asyncio.run(run())

    def test_the_cache_is_bounded(self):
        async def run():
            for n in range(host.KNOWN_STORES_MAX + 1):
                await self.open(f"checkpoints/scope-{n}")

        asyncio.run(run())
        self.assertLessEqual(len(host._known_stores), host.KNOWN_STORES_MAX)

    def test_nothing_is_cached_outside_foundry(self):
        import tempfile

        with tempfile.TemporaryDirectory() as root, mock.patch.dict(os.environ, {"AGENTSERVER_STATE_ROOT": root}):
            os.environ.pop("FOUNDRY_HOSTING_ENVIRONMENT")
            asyncio.run(self.open("checkpoints/scope-a"))
        self.assertEqual(set(), host._known_stores)

    def test_the_sdk_version_the_cache_was_written_for_is_the_pinned_one(self):
        pinned = "azure-ai-agentserver-core==2.3.1b1"
        self.assertIn(pinned, (ROOT / "constraints.txt").read_text(encoding="utf-8").split())
        self.assertEqual(pinned.split("==")[1], version("azure-ai-agentserver-core"))


if __name__ == "__main__":
    unittest.main()
