# Verification and compatibility

## Reproduce from a clean checkout

Use Python 3.11 or newer, uv, the Codex CLI and OpenSpec CLI. Run from the project root. `uv sync --frozen` prepares dependencies. After those packages are cached, all checks can run offline. Codex tests bind a short-lived server on 127.0.0.1 with a disposable home. No credentials, remote queries, inference service or other research plugin is needed.

```sh
uv sync --frozen
uv run --offline pytest -q
uv run --offline pyright
uv run --offline python -B openspec/changes/add-deep-search-agent/check_examples.py -v
uv run --offline python tools/controls.py
uv run --offline python -m evaluation.pilot
openspec validate add-deep-search-agent --strict --no-interactive
openspec validate --all --strict --no-interactive
```

Each test uses a temporary directory outside the checkout. The installed invocation uses the qualified plugin name `$deep-search:deep-search` to avoid loading a project skill.

## Compatibility record

Windows, Python 3.15.3, Codex CLI 0.166.0, OpenSpec 1.14.0. The original proposal used OpenSpec 2.4.2.

| Surface | Result | Reproduction evidence |
|---|---|---|
| Project agent | Loader TOML and canonical path checked. Named delegation on a live host remains unverified. | [Method resolution](../tests/test_install.py) |
| Local marketplace | Fresh profile install, six installed skills compared with checkout, unrelated sentinel preserved on removal | [Plugin test](../tests/test_install.py) |
| CLI discovery and explicit skill selection | Scripted provider observed all six skill paths and entry instructions after an explicit skill mention | [Loopback test](../tests/test_install.py) |
| Installed invocation | Installed runner generated a timing packet outside the repo. Scripted provider returned it via the CLI. Also tested denied request and crash recovery. | [Installed invocation](../tests/test_install.py) |
| Controlled runner | Plain and structured calls, negative examples, scope, support review, redaction, routing and stops | [Search checks](../tests/test_search.py) |
| Accounting | Recovery, last-unit race, failures, late delivery and advisory hosted accounting | [Accounting checks](../tests/test_accounting.py) |
| Evaluation | Seeded calibration and synthetic decision tests | [Paired checks](../tests/test_evaluation.py) |
| Live local model on frozen research abstracts | Exploratory comparison with LFM 2.5 Thinking, 14 questions across 11 families | [Results and limitations](live-research.md) |
| Real hosted retrieval, desktop UI, macOS, Linux, other CLI versions | Unverified for this release | No cross-platform claim |

A scripted response exercises the client and the runner separately. It cannot show that a model would choose the right tools or reach the same conclusion.

## Preserved controls

[Control runner](../tools/controls.py) extracts the original ZIP in a temporary directory and compares parsed replay and policy JSON with the archive. The three-open navigation simulation visits all 120 orderings per bundle.

| Bundle | Follow hits | Ranked hits | Orders |
|---|---:|---:|---:|
| Weak | 10,368 | 7,200 | 12,000 |
| Independent control | 9,600 | 8,064 | 11,520 |
| Linear weak subset | 2,448 | 2,448 | 4,080 |

Both graph files matched. On Windows the wrapper selects the native CLI binary and supplies Windows system and temp variables to the extracted Linux probe. Without them the original probe timed out. The event logic and archive stay unchanged. The scripted protocol result matched the archived Linux 0.172.0-alpha.2 JSON except for the CLI version. Both responses completed and forwarded the schema. The local checker accepted the valid response and rejected the malformed one. Search activity had no results payload.

## Calibration and decision rule

The [pilot](../evaluation/pilot.py) is a deterministic scripted test. It prepares the complete manifest before dispatch and keeps scoring keys outside the input. Each paired arm starts with an empty private directory. C follows the fixed eligible order. D can prioritize matching originals, references and corrections. Both share cost, capture, stopping and reading code. The JSON output includes each assignment, validity, rank, resource fingerprint, elapsed time, operations, recall, citation support, use failures, abstention and decision. Unobservable token counts are null.

The 12 synthetic cases produced 24 assignments, no missing outcomes and no protocol failures. False corroboration was 0/1 for each arm. Both accepted 1/2 independent controls. Both missed the third-ranked independent measurement behind a copy with only two opens. Both accepted the reachable pair. D found the original in the weak case where C reached only the copy and a summary. Both left replication open. The two primary contrasts were zero under either missing-data treatment. No threshold or empirical gain follows from this pilot. More independent families and paired disagreements are needed to estimate useful thresholds.

For a future holdout, use [assign, freeze, run and report](../evaluation/compare.py). Keep the calibration families separate. Persist the plan, manifest and returned fingerprint before dispatch. Keep the key and family mapping with the scorer. The fingerprint checks consistency. The experiment owner must ensure the chronology of the freeze and prevent access to labels. See [synthetic plan checks](../tests/test_evaluation.py) for the required fields. Each primary question has one scored claim. Extra retries never increase its weight.

Average repeats per question, then questions within each outcome. Compare C minus D for false corroboration and D minus C for evidence-backed control acceptance. Missing outcomes contribute zero as assigned. Adverse scoring assigns missing weak D and control C a one. The ten-question regression changes +20 to −10 percentage points. Resample whole families with replacement, keeping both arms and repeats together. Use the lower percentile at floor((1 − confidence) × (resamples − 1)). A missing stratum, invalid draw, insufficient families, protocol failure, unaccounted assignment, zero D acceptance or equality at either threshold prevents advancement. Only strict improvement beyond the gain and strict preservation above negative loss under both treatments can recommend review. No automatic promotion.

## Interpreting partial results

- A dated applicable correction replaces the older figure but keeps its observation. Unclear applicability leaves both figures conflicted. Check the corrected record's version and conditions.
- A list of qualifying records without an index stays partial. Supply the universe, selection rule and index to check what is missing.
- Looking up the result and the method can yield only copies. After two unproductive approaches in an open collection the replication remains unknown. Seek a separately executed run.

These examples are executable in [the search suite](../tests/test_search.py).
