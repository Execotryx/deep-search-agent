# Add a provenance-aware Deep Search agent for Codex

## Why

Several pages can present one experiment as independent corroboration. A search agent should use that discovery to decide what to open next and preserve the limits of the evidence for its reader.

## What Changes

- Deliver a standalone Codex agent and plugin. An entry skill selects from the bundled search methods and produces its own conclusions. Research Investigator can request a search like any caller. Both packages remain independently usable.
- Route bounded searches toward missing originals, independent measurements and counterevidence. Report remaining gaps on early termination.
- Produce a cited answer and a versioned evidence packet. Preserve failures, restrictions and uncertainty when exchanging findings.
- Test the proposed routing policy against the same evidence capture process without adaptive routing. Preserve the existing graph study as a separate navigation check.

## Capabilities

### New Capabilities

- `codex-search` — self-contained invocation, method selection, allowed sources and host limitations.
- `adaptive-retrieval` — claim selection, reference traversal, counter-search and termination.
- `run-accounting` — shared limits, attempt history and recovery across interruptions.
- `evidence-packets` — claim-level provenance, source access, validation and reporting.
- `search-evaluation` — controlled comparisons, negative controls and advancement criteria.

### Modified Capabilities

None. This repository has no implemented capabilities yet.

## Impact

The first implementation adds repository-local Codex entry points, offline fixtures and a small local runner. There is no dependency on another agent, plugin, skill collection or repository. Hosted search remains subject to existing permissions. Users can run the offline checks without a paid inference service.

The [design study](../../../deep-search-agent.md) and [original reproduction archive](../../../deep-search-checks.zip) remain unchanged. The standalone requirement supersedes the study’s optional investigator review and external comparison arms. The change excludes automatic publication, a persistent web index, parallel search workers and claims about live performance without a separate evaluation.
