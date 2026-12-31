"""Basalt slot-affinity extension for Hindsight.

Stamps Basalt's native ``x-session-id`` header on Hindsight's LLM calls,
keyed by operation type, so Basalt routes each operation class back to
the slot already holding its K/V state instead of re-picking by prefix.

Load with::

    HINDSIGHT_API_LLM_REQUEST_EXTENSION=basalt_affinity:BasaltAffinityExtension

Optional config (``HINDSIGHT_API_LLM_REQUEST_*``):

- ``OPERATIONS`` — comma-separated operations to pin (default: all known
  operations below). Unknown or unlisted operations get no header.
- ``PREFIX`` — session-id prefix (default ``hindsight``), so ids look
  like ``hindsight-retain``.

The header is added only; the server's LLM, model, and credentials are
unchanged (``LLMRequestOverrides`` with ``headers`` only). Fails open:
any surprise returns ``None`` and the call goes out as before.
"""

from __future__ import annotations

from hindsight_api.extensions.llm_request import (
    LLMRequestExtension,
    LLMRequestOverrides,
    LLMRequestTarget,
)

# Operations Hindsight attributes its LLM calls to. Keep in sync with
# ``hindsight_api/engine/llm_trace.py``.
KNOWN_OPERATIONS = (
    "retain",
    "reflect",
    "consolidation",
    "mental_model_delta_ops",
)


class BasaltAffinityExtension(LLMRequestExtension):
    """Return a stable ``x-session-id`` per operation type."""

    def __init__(self, config: dict[str, str]):
        super().__init__(config)
        prefix = str(config.get("prefix") or "hindsight").strip() or "hindsight"
        raw = str(config.get("operations") or "").strip()
        if raw:
            self._operations = {part.strip() for part in raw.split(",") if part.strip()}
        else:
            self._operations = set(KNOWN_OPERATIONS)
        self._prefix = prefix

    async def resolve(self, target: LLMRequestTarget) -> LLMRequestOverrides | None:
        try:
            operation = (target.operation or "").strip()
            if operation not in self._operations:
                return None
            return LLMRequestOverrides(
                headers={"x-session-id": f"{self._prefix}-{operation}"}
            )
        except Exception:
            return None
