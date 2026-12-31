# hindsight-basalt-affinity

[![CI](https://github.com/RealYHD/hindsight-basalt-affinity/actions/workflows/ci.yml/badge.svg)](https://github.com/RealYHD/hindsight-basalt-affinity/actions/workflows/ci.yml)

A [Hindsight](https://github.com/vectorize-io/hindsight) LLM-request extension
that stamps Basalt's native `x-session-id` header on Hindsight's LLM calls,
keyed by operation type, so Basalt routes each operation class back to the
slot already holding its K/V state instead of re-picking by prompt prefix.

Verified against Hindsight 1.4.1 and Basalt 0.12.0.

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

Install the package into the Hindsight service's own virtual environment
(so `hindsight_api` is importable), or copy the single module by hand:

```bash
# Option A: pip (requires the Hindsight venv active)
pip install hindsight-basalt-affinity

# Option B: from a checkout, into the Hindsight venv
/opt/hindsight/.venv/bin/pip install .
```

Then point the LLM-request extension at the class, append to the Hindsight
service's environment file (e.g. `/opt/hindsight/.env`):

```bash
HINDSIGHT_API_LLM_REQUEST_EXTENSION=basalt_affinity:BasaltAffinityExtension
```

Restart **only** the Hindsight service, and confirm the extension loaded:

```bash
systemctl restart hindsight-api.service
curl -s http://127.0.0.1:8888/health
journalctl -u hindsight-api.service --since '-3 min' --no-pager \
  | grep 'Loaded extension BasaltAffinityExtension'
```

You should see the `Loaded extension BasaltAffinityExtension` line and a
healthy response. If the file was copied by hand, make sure it is readable
by the service user (`chown hindsightsvc:hindsightsvc basalt_affinity.py`
on the usual deployment). Do not restart Basalt or any other service —
only Hindsight re-reads its environment file.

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

## Troubleshooting

The extension loading successfully does **not** prove the header was sent:
neither Hindsight nor Basalt logs request headers or the owning session.
What you can check instead:

- The journal shows `Loaded extension BasaltAffinityExtension` at startup.
- After a retain/reflect/consolidation, the Basalt log shows that
  operation's prompts landing on a consistent slot with high prompt reuse
  (`pp=<total>/<cached>c`).

That is consistent evidence, not proof — longest-prefix matching predicts
the same behaviour for a single long conversation. For definitive proof,
add a temporary `logger.debug` in `BasaltAffinityExtension.resolve` and
watch a live call.

## Contributing

GitFlow: work on `develop` (feature branches off `develop`), merge
`develop` into `master` to release. Releases are automated by
semantic-release from conventional commit messages (`feat:` → minor,
`fix:` → patch); the version in `version.py` is synced by CI. No manual
version bumps or tags.

## License

MIT. See [LICENSE](LICENSE).
