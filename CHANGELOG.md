# Changelog

## 0.1.0 — unreleased

- Initial scaffold: `BasaltAffinityExtension`, a Hindsight LLM-request
  extension that stamps a stable `x-session-id` per operation type
  (retain, reflect, consolidation, mental_model_delta_ops).
- `OPERATIONS` allowlist and `PREFIX` config, fail-open behaviour.
- Unit tests for pinning, allowlist, prefix, and unknown operations.
