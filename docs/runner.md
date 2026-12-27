# Operating the runner

## Authority and inputs

The local CLI trusts the operator to choose an allowed immutable corpus, a private database and any narrower policy. It accepts a plain question or the closed [request schema](../.agents/skills/deep-search/references/contracts/request.schema.json). A structured request cannot choose the database, resume a run, authorize a callback, grant itself access or alter policy. Omission uses the approved corpus. An empty scope allows zero lookups. Each run intersects the requested scope with the approved set. Unavailable sets are disclosed as limitations.

The corpus is a JSON object with `scope`, `version` and an ordered `sources` array. Use the [timing source](../.agents/skills/deep-search/references/examples/timing-corpus.json) as a minimal example. The local adapter loads a host-curated index and exposes opaque keys, title, version and document role to the scheduler. It searches that index and issues one mediated open per document. No URL, reference or instruction in the corpus is executed. All redirects are declined.

| Field | Meaning |
|---|---|
| `locator`, `version` | Unique pair. Locators start with the source set and a slash. The default version comes from the corpus. A supplied cutoff is matched to an exact frozen version/date. |
| `title`, `role` | Public index metadata. A primary, summary, correction or registry can change priority. Default role is record. |
| `position`, `content`, `conditions` | Permitted evidence, location and measurement context. Use the smallest relevant excerpt. |
| `origin`, `cites`, `dataset` | Curated measurement ID, reference to an exact same-version source, or dataset ID. Assign an origin only on direct evidence. Unknown origins remain unknown. |
| `passages` | Alternative to flat content. Each passage carries a distinct position, content and optionally conditions, value, origin, dataset or citation. Document-level links to ambiguous multi-passage targets remain unverified. |
| `value`, `supersedes` | A literal observed value and, for an applicable correction, the earlier locator. Match conditions and version before replacing a value. |
| `members`, `universe`, `criteria` | Candidate members and the registry’s inclusion set and rule. Reconcile these against the evidence. |
| `access`, `capture`, `restricted` | Defaults are full and supplied. Blocked, restricted, unavailable, snippet and metadata records supply no observation. Abstracts permit attribution only. |

Use `--policy policy.json` to narrow trusted access. For example, `{"allowed":["fixture:timing"],"protected":["internal label"],"disclose":true}`. Set `disclose` to false to withhold the result. The guard checks configured terms and common credential patterns. It cannot discover every sensitive fact. Use only material authorized for the recipient and omit private text before creating fixtures. CLI errors are fixed codes. Use a protected request file instead of sensitive command-line arguments. Protect any redirected output separately.

## Accountability and recovery

The default state file is `~/.local/state/deep-search/runs.sqlite`. Override with `--db` on a private local filesystem. The CLI uses the local account as owner and a restrictive umask. Keep accounts and databases separate across trust boundaries. Programmatic hosts supply a stable authenticated owner themselves. The database is a trusted local store, with no encryption or cross-account isolation of its own.

Each attempt has an opaque token, operation, target, claim, purpose, outcome and digest. A SQLite write transaction reserves the entire batch before any operation. All methods share the same counters. A reservation remains charged after a failure or ambiguous interruption. The database keeps digests of the normalized request, policy, selected methods, immutable corpus, attempts and result. It stores no question, raw excerpts, response stream or hidden reasoning. Protect the file because even hashes of predictable values can reveal information.

A hard process loss leaves the run active. The owner can list its open IDs in the private database and use the exact same inputs and policy to resume. For example, from the checkout with the default database and the timing fixture, run the following.

```sh
python3 - <<'PY'
from pathlib import Path
import sqlite3
db = Path.home() / ".local/state/deep-search/runs.sqlite"
with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as con:
    print(con.execute("SELECT id FROM runs WHERE state='active'").fetchall())
PY
skill=.agents/skills/deep-search
python3 -B "$skill/scripts/search.py" run --resume "$RUN_ID" \
  --request "$skill/references/examples/request.json" \
  --corpus "$skill/references/examples/timing-corpus.json"
```

Set `RUN_ID` to the intended active ID before the second command. Recovery verifies owner and binding, fences out older writers, marks outstanding debits interrupted and reconstructs confirmed captures from the identical local input. It never silently redispatches a lost request. A deliberate cancellation, invalid result, terminal failure or delivered answer closes the run. Start a new investigation explicitly if needed. If storage is unavailable, the CLI reports failure and a failed reservation causes no dispatch.

## Hosted operation

Follow the [native procedure](../.agents/skills/deep-search/references/procedure.md). Use `prepare` to reject a hard-limit request before native search. `audit TRACE.jsonl` reads one Codex turn and returns only a sanitized activity summary. Add `--complete-trace` only if all native web events were captured. Counts remain advisory. Unknown actions, incomplete streams or missing events leave affected totals null. Keep the summary only if storage is authorized. The audit never archives a raw trace or reconstructs missing pages.

For programmatic validation use `deep_search.host.accept`. Supply the trusted request from `prepare`, host mode, issued run ID, `audit` result and a capture map keyed by `(locator, version)`. Each capture includes its approved `scope`, version, access, capture method, position, content and relevant provenance annotations. Supply `support_checked=True` only after a separate reader checks entailment. The standalone `validate` CLI has no trusted host context. It checks structure, internal consistency and selected attribution errors, leaving general factual verification to the reader.

## Examples of partial outcomes

- A correction changes 8 s to 4 s in v1. Keep both records and report the change. If the workloads differ, check applicability before selecting a figure.
- Two programs qualify but the registry cannot be inspected. Report the two candidates, leave the denominator open and request a dated registry.
- A search by outcome and a search by method lead back to E1. Stop after two different unsuccessful approaches, preserve the unresolved replication claim and suggest looking for a separately measured run.
