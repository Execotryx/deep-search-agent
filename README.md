# Deep Search Agent

Deep Search traces claims to original observations, checks independence and counterevidence, and returns a cited answer plus a v1 evidence packet. The [entry skill](.agents/skills/deep-search/SKILL.md) selects among five local methods. It works independently of other research packages.

## Use in Codex

Open this project in a trusted Codex session. Ask directly with `$deep-search`, or explicitly delegate to the optional [deep_search agent](.codex/agents/deep_search.toml) when project agents are supported. Any authorized caller can supply the same question or [request](.agents/skills/deep-search/references/request.json).

> Use $deep-search to check whether the reported speedup was independently replicated. Trace copies to their original measurements and return a brief answer with the evidence packet.

The default is brief, with six queries, twelve opens and no extra cutoff. An omitted scope uses authorized defaults, preferring supplied material. An empty scope permits no retrieval. Neither a requested source nor a document grants permission. Literal zero budgets are honored. Native search is advisory. Hidden counters stay unknown. Hard limits require the controlled runner.

## Try the offline example

Install uv and Python 3.11 or newer. Run from the repository root.

```sh
uv sync --frozen
uv run python -B .agents/skills/deep-search/scripts/search.py run --timing --request .agents/skills/deep-search/references/request.json
```

The synthetic log records a change from 8 s to 4 s when caching and batching changed together. The summary cites that same run. The answer is partial because neither feature was varied alone. Ask a narrower question to get a complete answer.

```sh
uv run python -B .agents/skills/deep-search/scripts/search.py run --timing --question "How did the recorded runtime change with both changes enabled?"
```

See [controlled mode](.agents/skills/deep-search/references/controlled.md) for custom fixture preparation, private storage, validation and recovery. The offline reader processes prepared evidence. The Codex skill handles general research with authorized host tools. In instruction-only mode without local validation it labels results unchecked.

## Install the standalone plugin

Build into a new directory. For a distributed copy, extract the marketplace ZIP and use its root in place of `dist/marketplace`. Keep the marketplace available for plugin updates. Only the controlled runner and validator need Python with `jsonschema[format]>=4.26,<5` in the interpreter used by Codex.

```sh
uv run python tools/package_plugin.py dist/marketplace
codex plugin marketplace add ./dist/marketplace
codex plugin add deep-search@deep-search-local
```

Start a new session and invoke `$deep-search:deep-search` for the installed plugin. The named loader is project-local. To install it separately, copy the loader and the six matching skill directories into the same relative paths in the target project. Preserve unrelated files. To uninstall the plugin, run

```sh
codex plugin remove deep-search@deep-search-local
codex plugin marketplace remove deep-search-local
```

Remove separately copied project files only if you installed them. Retain private run records according to their original policy.

## Verification

The [cross-domain comparison](docs/observation-transfer.md) covers version 1.0.10. Across 320 new questions in eight fields, revised adaptive D opened 21 eligible pairs and supported six of 240 open questions. Earlier adaptive D0 supported six and fixed C supported five. D made one unsupported decision. Its small advantage over C disappeared when social and economic life was omitted. Keep D experimental. See the [protocol](evaluation/web_observation.md) and [first-pass archive](docs/observation/trials.zip).

The [linked evidence comparison](docs/linked-evidence.md) covers version 1.0.9. Rechecking earlier D selections recovered two of ten missed pairs and prevented both unsupported decisions. On 272 unseen questions, C and D0 each supported two of 204 open topics. D supported one and made two unsupported decisions. The revised reader offered the same valid pairs on these selections as 1.0.8. Keep D experimental. See the [protocol](evaluation/web_linked.md) and [first-pass archive](docs/linked/trials.zip).

The [study role comparison](docs/role-evidence.md) covers version 1.0.8. Rechecking the earlier documents recovered three of five misses, blocked all seven unsupported decisions and lost one valid pair. On 256 new questions the earlier adaptive policy supported six of 192 open questions, fixed five and revised adaptive four. Revised adaptive opened 14 eligible pairs and missed ten. Its two unsupported decisions also occurred under both alternatives. Keep the revised selector experimental.

The [passage recall report](docs/passage-recall.md) covers version 1.0.7. It recovered six earlier misses on identical documents. On 240 new questions both adaptive policies supported five of 180 open questions and used half their eligible pairs. Fixed supported one, or two after checking an overlooked measurement. Revised adaptive made seven unsupported comparisons versus four for earlier adaptive. The old and new checks offered a valid pair on the same five revised-adaptive cases. Keep the revision experimental.

The following historical figures use their original keys. One paper credited in the direct PubMed repeat for both adaptive policies was a narrative review. The [sensitivity analysis](docs/passage-recall.md#why-the-previous-reader-missed-12-of-18) explains the effect.

The [study evidence report](docs/evidence-binding.md) traces the three errors from the last 96 questions and tests version 1.0.6 on 200 fresh questions. Revised adaptive routing supported 5 of 150 open topics, earlier adaptive 3 and fixed 2. After a Europe PMC outage, a separate direct PubMed repeat on the same rankings yielded 6, 5 and 3. Neither adaptive policy made an unsupported comparison in these runs. Fixed routing made two unsupported same-country decisions in each. Frequent abstentions and small paired differences keep the revised selector experimental.

The [generalization report](docs/generalization.md) explains three unsupported answers, the research and counterexamples that guided the repair, and two separate 96-question live comparisons. In the second test, revised adaptive routing supported 4 of 72 open questions, fixed routing 2 and earlier adaptive routing 1. Each made at least one unsupported different-country claim. Keep the revised selector experimental.

The [routing validation](docs/routing-validation.md) traces three missed evidence pairs and compares revised adaptive, earlier adaptive and fixed routing. The experimental selector recovered the original misses. Neither the 48-question first test nor the 40-question final test showed a gain in supported answers over earlier adaptive routing.

The [live web evaluation](docs/web-research.md) compares adaptive and fixed second opens on new research questions from public web search. It includes blind review by study location, first attempts, separate replays, and an audit of evidence that the two-open budget could reach.

The [live research comparison](docs/live-research.md) covers 14 questions, 37 published abstracts and 56 final trials with a local LFM model. Adaptive routing recovered seven independent pairs missed by fixed ordering. Both avoided false corroboration after fixes. The benchmark informed the fixes, so these are exploratory retests.

See the [compatibility matrix and offline controls](docs/verification.md), [design](openspec/changes/add-deep-search-agent/design.md), [implementation checklist](openspec/changes/add-deep-search-agent/tasks.md) and [proposal review](openspec/changes/add-deep-search-agent/review.md).

| Capability | Acceptance criteria |
|---|---|
| [Codex search](openspec/changes/add-deep-search-agent/specs/codex-search/spec.md) | Standalone installation, public requests, local methods and permissions |
| [Adaptive retrieval](openspec/changes/add-deep-search-agent/specs/adaptive-retrieval/spec.md) | Original sources, counterexamples, coverage and stopping |
| [Run accounting](openspec/changes/add-deep-search-agent/specs/run-accounting/spec.md) | Budgets, retries, incomplete attempts and recovery |
| [Evidence packets](openspec/changes/add-deep-search-agent/specs/evidence-packets/spec.md) | Observations, lineage, validation and disclosure |
| [Search evaluation](openspec/changes/add-deep-search-agent/specs/search-evaluation/spec.md) | Paired comparisons, controls and decision criteria |

The [example request](openspec/changes/add-deep-search-agent/examples/request.json) and [expected response](openspec/changes/add-deep-search-agent/examples/timing.json) show the v1 interface. They use synthetic inputs.

## Validate the proposal

Run from the repository root with OpenSpec CLI 2.4.2 on PATH. The example checks use Python 3 and the development package `jsonschema` with format support, tested with 4.26.0. No inference is needed.

```sh
openspec validate add-deep-search-agent --strict --no-interactive
openspec validate --all --strict --no-interactive
openspec status --change add-deep-search-agent
python3 -B openspec/changes/add-deep-search-agent/check_examples.py -v
```

With npm, an equivalent single validation command is `npx --yes @fission-ai/openspec@2.4.2 validate add-deep-search-agent --strict --no-interactive`.

## Original research

- [Design study](deep-search-agent.md) covers the evidence review, navigation simulation and Codex CLI findings.
- [Reproduction archive](deep-search-checks.zip) contains the Python scripts, reduced graph data, data license, results and instructions. Extract the archive and follow its README. The protocol probe uses a scripted local provider. The simulations do not measure live agent accuracy.
