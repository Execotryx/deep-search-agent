# Deep Search Agent

A proposed standalone research workflow for Codex. Deep Search will trace claims to original evidence, look for independent observations, check counterevidence and return a cited answer with a structured evidence packet.

**Current status** — research and an active implementation proposal. The agent and plugin have yet to be implemented.

## Architecture

A thin Codex agent loads one entry skill, which selects from five methods bundled with Deep Search. The entry skill can also run directly. It owns the investigation through the final answer.

Deep Search and Research Investigator share this architecture. Each is independently installable and usable. A user can ask Research Investigator to request a search through the host when Deep Search is available. That request uses the same public interface as any caller. Neither package has to import, install or call the other.

The [active proposal](openspec/changes/add-deep-search-agent/proposal.md) supersedes the optional reviewer arrangement explored in the original study. The evaluation uses two configurations of Deep Search.

## Implementation plan

Start with the [design](openspec/changes/add-deep-search-agent/design.md), [implementation checklist](openspec/changes/add-deep-search-agent/tasks.md) and [review record](openspec/changes/add-deep-search-agent/review.md).

| Capability | Acceptance criteria |
|---|---|
| [Codex search](openspec/changes/add-deep-search-agent/specs/codex-search/spec.md) | Standalone installation, public requests, local methods and permissions |
| [Adaptive retrieval](openspec/changes/add-deep-search-agent/specs/adaptive-retrieval/spec.md) | Original sources, counterexamples, coverage and stopping |
| [Run accounting](openspec/changes/add-deep-search-agent/specs/run-accounting/spec.md) | Budgets, retries, incomplete attempts and recovery |
| [Evidence packets](openspec/changes/add-deep-search-agent/specs/evidence-packets/spec.md) | Observations, lineage, validation and disclosure |
| [Search evaluation](openspec/changes/add-deep-search-agent/specs/search-evaluation/spec.md) | Paired comparisons, controls and decision criteria |

The [example request](openspec/changes/add-deep-search-agent/examples/request.json) and [expected response](openspec/changes/add-deep-search-agent/examples/timing.json) show the proposed interface. They use synthetic inputs.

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
