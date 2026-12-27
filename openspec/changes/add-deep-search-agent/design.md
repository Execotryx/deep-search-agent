# Design

## Context

The [study](../../../deep-search-agent.md) tests navigation on synthetic graphs and CLI behavior with scripted responses. It motivates keeping alternative primary sources in view, recording evidence beyond tool events and checking final output locally. The repository currently ships only the study and reproduction kit.

The architectural reference is Research Investigator's small Codex loader, entry skill and selectively loaded methods. **The two products have no dependency on each other.** This change replaces the study's proposed investigator review with Deep Search's own support check and final answer.

## Goals / Non-Goals

- A single local bundle completes a scoped investigation in a clean host. The same call works for a person and for another agent.
- Keep an instruction-only path for normal Codex use and a controlled local path for reproducibility, enforceable budgets and validation.
- Avoid a second agent runtime, compulsory web provider, shared agent state and changes to other repositories. Offline checks must work without inference. Actual model use depends on the host.

## Decisions

### 1. Share the architecture, keep all behavior local

Use `.codex/agents/deep_search.toml` as a thin description and loader. Put the procedure in `.agents/skills/deep-search/SKILL.md`. Bundle five sibling skills with the same prefix. They have separate names so the entry can load only the method needed.

| Local method | Trigger | Evidence to return |
|---|---|---|
| `deep-search-identity` | Ambiguous entity, edition or release | Identifiers and applicable dates |
| `deep-search-origin` | A derivative claim | Citation path to the originating observation or blockage |
| `deep-search-replication` | Apparent corroboration | Which runs or datasets are independent and why |
| `deep-search-challenge` | Consequential disagreement | Corrections, adverse evidence and scope differences |
| `deep-search-coverage` | Exhaustive request | Universe, inclusion rule, checked members and gaps |

The entry owns the queue, budget, source restrictions, final support check and response. Resolve sibling names within this installation or plugin namespace. A global search for a similarly named skill would risk executing the wrong procedure. Package the full skill tree with a manifest and local resources. Keep the optional project agent separately installable. Do not copy or dynamically load any other project's methods.

### 2. Accept requests through the host

A person or an authorized caller invokes the same skill through ordinary Codex instructions. For example, “Use Deep Search to check whether the cited speedup was replicated. Return a brief answer and the evidence packet.” A caller can supply a [structured request](examples/request.json) as data. The host can also delegate to the named project agent. There is no RPC service, registration handshake, shared database, agent callback or reverse invocation. A caller such as Research Investigator may request the search when available. It retains its own behavior when Deep Search is absent. Tests use an anonymous caller.

The public contract is [request v1](contracts/request.schema.json) and [packet v1](contracts/packet.schema.json). A plain question maps to v1 with optional fields omitted. Each new investigation receives a fresh run ID. Continue an open run only under its existing owner and scope. No caller-supplied record can grant source permissions.

Request v1 has no caller identity or integration settings. The default output is brief. Both lengths contain the same evidence links. An omitted `as_of` imposes no extra cutoff. `limits`, if supplied, contains both counts, including literal zeros. Hard enforcement defaults to false. Use host-supplied source set names such as `fixture:timing` or `web:public`. These are opaque allowlist keys. Do not interpret them as commands, paths or arbitrary URLs.

When scope is omitted, prefer supplied material and use permitted public search only for public queries within the task. Add private sources only with authorization. Intersect any explicit scope with the caller's restrictions and available permissions. Preserve an empty intersection, report unavailable sets, and check references and redirects before following them. If a hosted tool cannot honor a mandatory restriction, skip that tool. An interrupted investigation resumes through its local owner, never through an untrusted request field. Apply disclosure limits to all result fields, including the question, locators, failure messages and examples. If the recipient cannot receive a required field, withhold the packet and provide a safe diagnostic.

Use an isolated installation test with an anonymous caller, a profile containing no other plugins and a decoy skill with a matching method name. Inspect loaded paths and the package manifest for foreign dependencies. Exercise install and removal with unrelated sentinel files and verify they remain unchanged. No external checkout is part of this test.

### 3. Choose the next action by the missing observation

For each claim, record a resolution criterion and a short public purpose for the next operation. Select an actionable critical gap before secondary ones. Resolve identities before comparing versions. Maintain candidates for direct originals, a relevant citation and disconfirming evidence. Mark visited references by canonical locator and version. Keep separately attributable observations within a document.

Prefer a gap-closing direct measurement over a chain of derivative summaries. When a reference can identify the original, follow it while retaining competing primary leads. Avoid a fixed depth or an unconditional citation-first strategy. The study's linear chains show why. Record an explicit reason for every stop. Compare conditions before treating different results as conflicting.

A distinct approach changes the type of evidence sought, the source collection or the method of locating an original. Rewording the same query or retrying it does not qualify. Only a new applicable observation, resolved identifier, newly located original or material contradiction resets that claim's no-progress count. Reserve the last feasible query for a known material dispute before filling optional gaps.

For a partial answer, choose the first applicable reason in the following order. Record any other limitations in the relevant claim's assessment and in the gaps.

1. `unresolved_conflict` for conflicting applicable observations.
2. `limited` for an unavailable required method, disallowed scope or freshness shortfall.
3. `inaccessible` when a necessary identified source could not be read.
4. `scope_exhausted` when the allowed collection is known to have been fully inspected.
5. `no_progress` after two distinct unproductive approaches.
6. `budget` when every remaining viable action has exhausted its corresponding allowance.

Unknown coverage without a viable way to check the universe is a scope limitation. Sufficient evidence wins over coincidental depletion of the last unit.

### 4. Separate hosted activity from a controlled run

Hosted tools can omit results or hide internal requests. In hosted mode use the best available counters, indicate unknowns, and keep the result advisory. Never grant additional permissions to make a run appear complete.

In controlled mode use a local runner as the sole gateway to an allowlisted, immutable corpus. Give the agent opaque document IDs and results from individual queries or opens. Hold raw documents, reference answers and assignment metadata outside agent access. Refuse hard-limit requests when mediation cannot be guaranteed. Only the local adapter can report enforced accounting in v1. A source set may be limited to direct supplied evidence. No commercial search backend is necessary.

Use a durable local transaction to claim a run, reserve costs and create unique attempts before dispatch. Commit outcomes separately. Store redacted events keyed by run and attempt, retain interrupted debits and use a single active writer per run. A local transactional store simplifies crash handling compared with reconstructing charges from an optional event stream. Do not persist unrestricted prompts, credentials, private reasoning or raw client transcripts.

Count each requested query string and each distinct open operation, including reopens. Reading an already captured passage or directly supplied prompt text costs no additional retrieval. Accessing a fixture by ID counts as an open. Charge reservations conservatively after uncertain dispatch. When a batch cannot fit, refuse the batch, leaving smaller operations possible. Honor zero limits. Stop scheduling at known limits in both modes. Unknown hosted totals stay null.

Persist run ID, owner, permitted request fields, a stable identifier for the immutable input, corpus revision, limits and lifecycle state. When inputs cannot be stored, require authorized resupply and matching identity for recovery. Store each attempt's operation, public purpose, claim, debit, status and permitted evidence reference. In one transaction check the active writer, deduplicate by attempt key, verify both remaining counts and insert the entire reserved batch. On recovery fence off the prior writer, verify ownership, inputs and permissions, then close outstanding reservations as interrupted. Never accept late evidence for terminal attempts. Log conflicting deliveries as anomalies. A retry uses a fresh key.

Only a locally accepted result can finalize a durable run as complete or partial. Return unavailable, cancelled, failed or invalid outcomes as a diagnostic with a reason outside the evidence packet. A rejected request creates no retrieval. A storage failure must be surfaced even if a durable record cannot be written. Terminal runs are read-only. Continuing after finalization requires an explicit new investigation.

### 5. Check form, references and support separately

Run the requested schema through the CLI when available, then validate the returned object locally. The provider may require a smaller schema projection. The local contract remains authoritative. Check identifier uniqueness, foreign keys, permission and capture levels, per-claim provenance, counters and terminal state. Treat unsupported versions as invalid. The agent must then check each decisive passage or measurement against the exact interpretation, preserving dissent.

Give the [example request](examples/request.json) access only to the [synthetic corpus](examples/timing-corpus.json). The [expected packet](examples/timing.json) shows how two accounts of one run support the joint 8 s to 4 s change. The corpus is input. Never show expected packets to the agent during a scored run. Neither isolates caching. A correct answer cites the observed difference and identifies the two missing configurations. A replayable snapshot is optional and requires permission. An activity event alone cannot support a claim.

#### Packet acceptance

The packet is the public result. Its `answer` cites claim IDs in square brackets. The schema covers data shape and local state combinations. Use a second pass for the following checks, which require comparing values across records.

1. Match the originating question and cutoff, effective scope, allowed operations, run ID and any enforced counts against the trusted request and attempt history. The caller cannot set the verification level by writing a field.
2. Require unique IDs per collection. Resolve every cited claim, source and observation within the run. Each material claim appears in the answer. Supporting and contrary IDs are disjoint. Use only material applicable to the claim's conditions. An unresolved live disagreement requires both sides and the conflicted state. Retain superseded evidence separately with a dated explanation.
3. For each linked observation verify one path from its source to the recorded origin document. The `origin` value identifies a measurement or source event for the stated dimension. Null denotes unverified lineage. Count distinct events, never paths, articles or URLs. A single known observation is `single`. Repeated accounts of one event are `shared`. Multiple demonstrably distinct events are `independent` only with a documented basis. Collapse copies within each group. Use `unknown` when required lineage is missing or independence is uncertain.
4. Check support separately against actual content. A snippet, blocked target, metadata event or unavailable capture cannot be sole support. An unverified quotation needs a permitted reread. If a necessary check is impossible, downgrade that claim and expose the gap. The example [narrow answer](examples/complete.json) and a partial causal answer can use identical observations.

A local validator failure returns a diagnostic outside the packet. In instruction-only use without that validator, clearly label the answer and candidate packet as unchecked. A consumer requiring validated output must decline unchecked output or validate it itself. Never trust a producer's assertion of validation.

### 6. Measure the gain from routing

Use two isolated configurations of this package. C opens admissible candidates in a predeclared order and records their provenance. D has the same inputs and recording procedure but may use observations to change its next action. Both use the same final reader. Prepare calibration and holdout sets split by independent question family. Scoring happens outside the search context.

Compare paired false corroboration rates on repeated weak sources and correct acceptance on independent controls. Include single-original, unknown-lineage and no-answer cases. Report decisive-source recall, citation support, abstentions, missing outcomes, operations, tokens when observable and elapsed time. The graph study and protocol replay are regression controls. No empirical model gain is assumed.

#### Evaluation protocol

Preassign each question, family, frozen corpus version, ranking, arm order, repeat and seed before dispatch. Include the routing version and environment. Use the same candidate and query-generation rules, budgets, source controls, stopping tests and reader in both arms. C picks the next eligible action in fixed order. Only D can reprioritize from provenance. Hold the reader blind to arm, outcomes and gold labels. Score against a separate answer key. Treat leaked labels or mismatched budgets as protocol failures and keep the affected assignments visible.

- For each assigned weak question let F be 1 when the answer falsely declares independent support and 0 otherwise. Record missing answers separately. For each independent control let T be 1 only for correct, evidence-backed acceptance. An abstention earns no acceptance credit.
- Average the planned repeats within each question and weight questions equally within each outcome. Never add retries to the denominator. The contrasts are reduction in false corroboration (mean F for C minus D) and preservation of acceptance (mean T for D minus C).
- Also compute the adverse case for D. On weak questions assign missing D a 1 and missing C a 0. On controls assign missing D a 0 and missing C a 1. Thus three errors for C versus one observed error plus three missing for D in ten assignments changes a 20-point reduction to a 10-point increase.
- Freeze a positive practical gain, a nonnegative acceptable control loss, sample size, independent family minimum, repeat count, random seed and one-sided confidence level after calibration and before opening the holdout. Use paired family resampling with replacement, keeping every arm, question and repeat together. Freeze the number of resamples and lower percentile convention. Missing outcome strata, insufficient families or invalid resamples make the result inconclusive.
- Require the lower bound on reduction to exceed the practical gain and the lower bound on acceptance change to exceed the negative loss tolerance, both as assigned and under adverse missing outcomes. Equality is inconclusive. Require nonzero independent acceptance, valid blinding and all planned assignments accounted for. A favorable decision is a recommendation for review only. No configuration is promoted automatically.

A calibration plan may omit confirmatory thresholds. Estimate their feasibility from independent family variation and paired disagreements. Keep empirical and simulated reports separate. Do not select thresholds on the holdout.

## Risks / Trade-offs

- A correct-looking packet can carry a wrong attribution. Test corrupted origin labels and require a support check against evidence.
- A strict reference chase can miss a good ranked candidate. Include strong rankings and a shared intermediary in the fixture suite.
- A host may lack file writes or a validator. Report the resulting validation and durability limits explicitly.
- Real pages change. Keep snapshot permissions and retrieval dates with each observation and separate live runs from frozen trials.

## Migration Plan

Ship the self-contained local skill tree and optional named agent first. Verify discovery, scripted invocation, clean installation, validation and evaluation separately. Release notes distinguish scripted checks from any real client runs. Rollback removes only this package's registrations and files. Retain prior run records under their existing access rules. No other agent needs installation, migration or modification.
