# Compatibility record · 28 December 2026

Environment for this branch was Linux, Python 3.12.16, SQLite through Python, jsonschema 4.26.0, Codex CLI 0.172.0-alpha.2 and OpenSpec CLI 2.4.2. The release is version 0.1.0.

| Surface | Verified behavior | Evidence |
|---|---|---|
| Clean checkout | 54 implementation tests and seven original contract example tests passed. The release rebuilt byte-for-byte on the same toolchain. | [Suite](../tests), [original checks](../openspec/changes/add-deep-search-agent/check_examples.py) and [release builder](../scripts/package.py) |
| Installed plugin | Codex installed and enabled the ZIP contents through a temporary local marketplace with an empty profile. All 21 bundled files matched. All six skills appeared in the provider request. | [Smoke test](../scripts/smoke.py) and [sanitized observation](checks/codex.json) |
| Direct invocation | The CLI loaded the entry body after explicit invocation and forwarded the packet schema. The loopback provider emitted the previously computed controlled answer. The CLI returned it and the installed checker accepted it. | First request in the [observation](checks/codex.json) |
| Named loader | Absent from the plugin-only request. After a separate installation into the temporary Codex profile, the named description appeared in the next provider request. The script does not invoke a child agent. | Second request in the [observation](checks/codex.json) |
| Offline controlled execution | The installed Python runner answered the plain and structured timing questions, rejected a bad packet, identified a truncated turn and preserved an interrupted debit on recovery. | [Smoke test](../scripts/smoke.py) |
| Removal | Removing the plugin and marketplace removed the plugin cache and preserved unrelated files and the local database. No user profile was changed. | [Smoke test](../scripts/smoke.py) |
| Native web search | Search and open events with missing payloads were tested using scripted responses. Counts remain advisory. | [Reproduction archive](../deep-search-checks.zip) and [event checks](../tests/test_contracts.py) |
| Live model and real web retrieval | Unverified. No paid inference or external search service was used in these tests. | No empirical run |
| Named-agent delegation, Codex desktop, other operating systems and client versions | Unverified | No client or delegation claim |

## Reproduce from a clean checkout

Use the [README commands](../README.md#verify-the-implementation). To repeat the isolated check with Git, export the staged tree with `git checkout-index --all --prefix="$temporary_directory/repo/"` into an empty absolute path. Run the tests from that directory. The smoke script creates its own home, Codex home, marketplace and work directory. Its provider binds to loopback and has no API credentials. The optional named loader is installed only after verifying the plugin by itself. The application receives synthetic data, and the saved observation contains only outcomes and version information.
