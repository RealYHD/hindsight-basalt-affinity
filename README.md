# hindsight-basalt-affinity

A [Hindsight](https://github.com/vectorize-io/hindsight) LLM-request extension
that stamps Basalt's native `x-session-id` header on Hindsight's LLM calls,
keyed by operation type, so Basalt routes each operation class back to the
slot already holding its K/V state instead of re-picking by prompt prefix.

## Why

Basalt (v0.12) picks a slot for a request from a session header when one is
present, and falls back to longest-shared-prefix matching otherwise. Hindsight
already knows which operation a call belongs to (retain, reflect,
consolidation, …) but sends no affinity hint to local OpenAI-compatible
backends — its cache-affinity allowlist only covers cloud hosts. This
extension closes that gap with one stable session id per operation type,
e.g. `hindsight-retain`.

It changes nothing else: the server's LLM, model, and credentials are used
as configured. Only a header is added.

## Install

Copy `basalt_affinity.py` somewhere the Hindsight service user can import
it — the Hindsight venv's `site-packages` is the simplest — then point the
LLM-request extension at it:

```bash
HINDSIGHT_API_LLM_REQUEST_EXTENSION=basalt_affinity:BasaltAffinityExtension
```

Restart `hindsight-api.service`. Verify with a retain/reflect round-trip
and confirm the Basalt log shows the expected slot with high prompt reuse.

## Configuration

Collected from `HINDSIGHT_API_LLM_REQUEST_*` environment variables:

| Variable | Default | Meaning |
| --- | --- | --- |
| `HINDSIGHT_API_LLM_REQUEST_OPERATIONS` | all known operations | Comma-separated operations to pin (e.g. `retain,reflect`). Unlisted or unknown operations get no header. |
| `HINDSIGHT_API_LLM_REQUEST_PREFIX` | `hindsight` | Session-id prefix; ids look like `<prefix>-<operation>`. |

## Design notes

- Stable per-operation ids (not per-run) so an operation class keeps its
  slot across runs. One session may hold several slots in Basalt, and the
  picker prefers a session's own slot whose conversation the prompt
  continues.
- Fails open: any surprise returns `None` and the call goes out exactly
  as before.
- No network, no state, no dependency beyond the `hindsight_api` package
  itself.

## Development

```bash
# Uses the Hindsight venv (tests import hindsight_api.extensions)
python -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).
