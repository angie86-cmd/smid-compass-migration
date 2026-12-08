"""D-6: one credential for the workflow checkpoint store.

The hosting library opens the Foundry state store for every checkpoint operation
without a credential, so each operation builds a new DefaultAzureCredential and
fetches a new token (about 78 token requests and 3.5 s per request in Azure DEV,
2026-12-08). `FoundryStateStore.get_or_create` accepts a credential; this passes
one shared instance, whose token cache is then reused. What is stored, where, and
the user isolation are unchanged (isolation comes from the call id, not the
credential). Relies on a private method of a pinned prerelease library, so it
fails loudly if that shape changes.
"""

from __future__ import annotations

from functools import lru_cache

from agent_framework_foundry_hosting import CheckpointStoreProvider, _state_store
from azure.identity.aio import DefaultAzureCredential

if not hasattr(_state_store.FoundryCheckpointStore, "_get_store"):
    raise RuntimeError("D-6: FoundryCheckpointStore._get_store not found; the library changed shape.")


@lru_cache(maxsize=1)
def _shared_credential() -> DefaultAzureCredential:
    return DefaultAzureCredential()


class _SharedCredentialCheckpointStore(_state_store.FoundryCheckpointStore):
    async def _get_store(self):
        return await _state_store.FoundryStateStore.get_or_create(
            _state_store._store_name(self.DEFAULT_ROOT_SCOPE, self._scope, self.context_id),
            user_isolation=True,
            credential=_shared_credential(),
        )


class SharedCredentialCheckpointProvider(CheckpointStoreProvider):
    def get_store_for_scope(self, *, scope, context_id, platform_context):
        return _SharedCredentialCheckpointStore(
            context_id, platform_context, allowed_checkpoint_types=self._allowed_checkpoint_types, scope=scope
        )
