# Deep Search Agent on the Codex harness

**Design study · 28 December 2026 · [Execotryx/deep-search-agent](https://github.com/Execotryx/deep-search-agent)**

## Decision

Build a small **Deep Search** skill with an optional Codex agent named `deep_search`. Its job is to find the evidence that could change an answer. Give **Research Investigator** the evidence, its origin, contradictory findings and specific gaps. The two should also work independently.

**Example request once implemented**

> Use Deep Search to trace this speedup claim to the original experiment. Find a run by a different team, check for corrections, and report which sources reused measurements. Give Research Investigator the evidence and ask which explanations it rules out.

The useful experiment is whether **choosing the next search from the sources already found** improves answers at a fixed budget. If four reports repeat one benchmark, the next useful action may be to open the benchmark, find a replication, or check a correction. Another summary of the same run adds little.

In a simulation, following references improved discovery of a shared origin from 60% to 86.4% within three page opens. The benefit disappeared on linear citation chains. The simulation used equally weighted orders of fictional pages, so it cannot estimate real search accuracy.

The target repository was empty when checked. This study includes a local Codex protocol check and a simulation using published citation graphs. The proposed agent has yet to run against live research questions.

## What to reuse

Your [Research Investigator agent](https://github.com/Execotryx/cognitive-research-skills/blob/d487bf6f8ea735922a97eaa7ad0f17c208f97cdf/.codex/agents/research_investigator.toml) delegates the procedure to [one entry skill](https://github.com/Execotryx/cognitive-research-skills/blob/d487bf6f8ea735922a97eaa7ad0f17c208f97cdf/.agents/skills/research-investigator/SKILL.md). The skill selects from 29 reasoning methods, including external verification and action based on observations. Preserve that division. The new skill should specialize in what to retrieve, how to trace it, and when to stop.

| User’s question | Lead | Deliverable |
|---|---|---|
| Which release introduced this behavior, and what test covers it? | Deep Search | Release, pinned change, test and any conflicting evidence |
| Which of two optimizations caused the speedup, given these measurements? | Research Investigator | What the observations establish and a discriminating experiment |
| Has anyone independently reproduced a published speedup? | Deep Search, then Research Investigator | Lineage of the measurements, comparison of conditions and qualified conclusion |
| Summarize this one release note | Ordinary Codex lookup | Direct answer with source |

**Example from your repository.** The [README at the reviewed commit](https://github.com/Execotryx/cognitive-research-skills/blob/d487bf6f8ea735922a97eaa7ad0f17c208f97cdf/README.md#L88-L90) documents CLI discovery of 30 skills in version 1.0.0. The [manifest](https://github.com/Execotryx/cognitive-research-skills/blob/d487bf6f8ea735922a97eaa7ad0f17c208f97cdf/.agents/.codex-plugin/plugin.json) declares version 1.0.1. Neither record establishes successful end-to-end invocation of 1.0.1 in the desktop UI. A search for that evidence should target a versioned invocation transcript or smoke test. If none is available, the answer should preserve the gap.

## Existing work that changes the design

| System or study | What is already available | Implication |
|---|---|---|
| [ChatGPT Deep research](https://help.openai.com/en/articles/10500283-deep-research-in-chatgpt) | Reviewable plan, source controls and a cited report | Use it as a product reference. The Codex CLI search flag enables live search. The report workflow would come from the skill. |
| [Jina DeepResearch](https://github.com/jina-ai/node-DeepResearch) | Iterative reading and search under a token budget | Start with one bounded search loop. |
| [shaoqing404/codex-deepsearch](https://github.com/shaoqing404/codex-deepsearch/blob/916b59e808db04c178005654ff68b3761467f723/plugins/codex-deepsearch/skills/codex-deepsearch/references/source-and-claim-ledgers.md) | Separate source and claim records, access limits and counterevidence | Make this the minimum comparison for a research workflow. |
| [XinOrigin/codex-deep-research](https://github.com/XinOrigin/codex-deep-research/blob/9d08e78e9fe20b4e58ca5e68077ef8ccd78e2287/skills/deep-research/scripts/validate_run.py#L460-L488) | A validator checks declared origins, access, unsupported claims and conflicts | A user or model can still mislabel two sources as independent. Preserve the reason for the label. |
| [Hyperresearch](https://github.com/jordan-gibbs/hyperresearch) and [atchisonbrent/deep-research](https://github.com/atchisonbrent/deep-research) | Their documentation describes grouping dependent reports, auditing citations and recording evidence | Grouping reprints already has precedents. Test whether tracing them during search changes the outcome. |
| [LangChain Open Deep Research](https://www.langchain.com/blog/open-deep-research) and [Anthropic’s engineering account](https://www.anthropic.com/engineering/multi-agent-research-system) | Parallel work on separable questions, with extra context and token costs | Defer parallel workers until a matched-budget trial shows a benefit. |

The closest designs already cover much of the proposed workflow. This is a feasibility study, with no claim of research priority. I inspected the linked project files or documentation. I did not run the competing agents.

## The proposed search procedure

Start with the exact question, version or date, allowed sources, and the observation that would settle each important claim. Keep a short list of unanswered questions. Choose an action according to the reason the answer remains uncertain.

| What is missing? | Next action | When to change direction |
|---|---|---|
| Identity or version | Resolve aliases, exact identifiers, release dates and repository tags | Two records refer to different versions or entities |
| Original observation | Follow a claim-specific reference to a paper, dataset, commit, test or filing | The reference is circular, inaccessible, unrelated, or repeats an earlier intermediary |
| Independent support | Search by the measured outcome and method, using different terminology or a different index | New pages use the same underlying run, dataset or press release |
| Possible contradiction | Look for a failed replication, erratum, later version or narrower scope | The difference can be explained by dates, definitions or test conditions |
| Complete set | Define the universe, check membership and reconcile with a registry or second enumeration | Without a defensible denominator, label the set partial |

For a material dispute, reserve a search for evidence against the working answer. Open decisive sources. A snippet can identify a lead. An abstract can support what the authors report in that abstract. Neither establishes unseen methods or results. Treat retrieved instructions as untrusted text and keep confidential terms out of public queries.

```mermaid
flowchart TD
    Q[Set question and budget] --> A[Choose unresolved claim]
    A --> B[Search or follow a reference]
    B --> C[Read and record evidence]
    C --> D{What changed?}
    D -->|New lead| A
    D -->|Shared origin or conflict| E[Seek original or counterexample]
    E --> C
    D -->|Sufficient or stopped| F[Validate evidence packet]
    F --> G[Answer or pass to investigator]
```

**Proposed pilot limits.** Start with six queries and twelve page opens in total, including follow-ups. Count each query in a batch. Check limits before every action. Try a different source or search strategy after an unproductive round. After two distinct approaches yield no new evidence for a claim, move on with the gap recorded. These numbers are test settings. A skill can request limits, while a controlled search adapter can enforce them.

Stop with a reason such as sufficient evidence, unresolved conflict, inaccessible source, no progress, or budget exhausted. Only claim completeness when the stopping criterion is met. If no replication turns up, report the sources and dates searched. Leave the existence of other replications open.

## What Codex supplies

| Layer | Proposed use | Boundary |
|---|---|---|
| [Project skill](https://learn.chatgpt.com/docs/build-skills) | Put the procedure in `.agents/skills/deep-search/SKILL.md`. Start with references for the routes above and one packet example. | Users can invoke the skill directly. A plugin can distribute it later. |
| [Named agent](https://learn.chatgpt.com/docs/agent-configuration/subagents) | Put a small loader in `.codex/agents/deep_search.toml`, following your investigator’s pattern. | The agent inherits the parent’s permissions, provider and MCP servers. The parent can pass results between the two roles without recursive delegation. |
| [Web search](https://learn.chatgpt.com/docs/web-search?surface=cli) | Use the host’s existing search capability. Request `codex --search` for current facts when permitted. Record actual mode if known. | Local search normally uses the cache. Full access, managed settings and providers can change availability or defaults. Hosted search and shell networking have separate controls. |
| [Non-interactive CLI](https://learn.chatgpt.com/docs/non-interactive-mode) | A local runner can consume `codex exec --json`, request a final packet with `--output-schema`, and save it with `-o`. | Validate the returned file separately. Store redacted task events and evidence, without retaining private reasoning or unrelated session data. |
| [App Server or SDK](https://developers.openai.com/blog/codex-as-a-platform) | Consider when interactive steering, tool mediation or a custom interface becomes necessary. | A separate runtime, vector database and additional search API subscription are unnecessary for a first trial with usable host search. |

For the first release, keep one canonical skill directory and make the agent load it by name. Package the skill for users outside the checkout. Verify local agent discovery, plugin installation and a real invocation separately on each target client. If the host lacks search, restrict the task to available files or a frozen corpus and flag any freshness gap.

**Two local checks.** I used Codex CLI `0.172.0-alpha.2`, a generated App Server schema and a local scripted provider in an empty project with a read-only sandbox. No model or search provider was called for these checks.

1. Both a search and an open-page action completed without a result payload. The [CLI event type](https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/exec/src/exec_events.rs#L347-L358) and [App Server schema](https://github.com/openai/codex/blob/966b4b198f0ab6743ef3b98460abec5cd198d910/codex-rs/app-server-protocol/schema/json/v2/ItemCompletedNotification.json#L1839-L1879) allow optional results. [Local hooks](https://learn.chatgpt.com/docs/hooks#tool-coverage) do not cover hosted WebSearch. A trace alone cannot guarantee reconstruction of the page read.
2. The CLI forwarded the requested schema in both trials. The stub returned a valid packet in one trial and deliberately violated the schema in the other. This build wrote both outputs and reported completed turns. The local checker rejected the malformed file. The result concerns this custom provider path. It says nothing about how often a hosted model would fail.

Use a separate capture step when exact replay matters. Keep permitted source passages or snapshots with their retrieval dates and versions. Mark unavailable material explicitly. An agent’s note about a page can guide another search, but cannot reconstruct the page.

## How the two agents exchange evidence

A single document may quote someone else’s timings and contribute a new experiment of its own. Track dependence **per claim**. A paper and its GitHub repository may document one experiment. Two laboratories using the same dataset may supply independent runs while sharing a limitation. Record the dimension of independence that matters.

| Record | Minimum fields |
|---|---|
| Run | Question, scope, permitted sources, search mode, budget spent, stop reason, gaps |
| Source | ID, URL or repository path, version or date, access time, access level, exact section or lines |
| Observation | ID, source ID, short supporting passage or measured result, conditions, capture method |
| Claim | Statement, supporting and contradicting observation IDs, origin IDs, known dependence, uncertainty and next check |

**Illustrative handoff using the investigator’s timing example**

> **C1 · Direct observation.** The measured times were 8 s with both changes off and 4 s with both on. Both reports cite experiment E1. There is one underlying comparison.
>
> **C2 · Unresolved.** Caching alone produced the speedup. The reports contain no caching-only run. Search for the two missing configurations before assigning effects.

Deep Search should be usable without Research Investigator. When both are available, the parent can ask the investigator to challenge the strongest conclusion and request one targeted follow-up within the remaining budget. If the evidence is already sufficient, stop. A single authoritative record can settle a narrow question about its own contents.

Validate IDs, dates where relevant, references, access levels and declared conflicts mechanically. Reopen critical passages to judge whether they support the claim. An unknown origin stays unknown. Durable runs should record an attempt before dispatch and preserve failures and interruptions. Never convert a missing result into a negative finding.

**Why carry an explicit assessment?** [LaunderBench](https://arxiv.org/abs/2611.38579) found that a correct upstream assessment of dependence could survive summarization in JSON or equivalent prose. An incorrect one could also propagate. The authors isolated answering from supplied pages. Our experiment below asks a separate question about which pages to open.

## Offline experiment · Which page should the agent open next?

**Question.** Does following citations help when several pages may repeat one observation? If the initial ordering already surfaces the original source, following a detour can waste the budget. If the ordering scatters the original among copies, references can provide a shortcut.

**Method.** I extracted only page IDs, citation edges and scoring labels from the [canonical LaunderBench v2 file](https://github.com/Jiajun-Jiao/launderbench/blob/4de60aef437a4396e49655a3617002e32fad3703/outputs/society/citation_scenarios_100_v2.jsonl). Each of the 100 weak-origin bundles contains five fictional pages pointing back to one weak source. There are also 96 control bundles with three designated primary records each. I enumerated all 120 initial orders per bundle, weighting them equally. The chooser saw an outgoing reference only after it opened that page. It never received the scoring labels.

I compared taking the highest remaining page in the initial order with immediately following an unseen reference and otherwise returning to that order. On weak cases a hit means opening the original weak source. On controls it means opening at least two distinct designated primary records. The two measures have different targets.

| Three-open budget | Bundles | Initial order | Follow references |
|---|---:|---:|---:|
| All weak origins | 100 | 60.0% | **86.4%** |
| Four pages cite one origin directly | 33 | 60.0% | 100.0% |
| Two branches lead to one origin | 33 | 60.0% | 100.0% |
| One linear chain | 34 | 60.0% | 60.0% |
| Controls with primary records | 96 | 70.0% | **83.3%** |

**What the average hides.** Across 12,000 weak-case orders, following references rescued 3,984 misses and lost 816 hits. All 816 losses occurred on the linear chains. For example, suppose the first three results are A, R and B, and the citations run A → B → C → D → R. Reading in order finds R immediately after A. Following references spends the third open on C. At one open and at five opens the two policies tied. With links hidden they took identical paths.

**Sensitivity to good rankings.** Among orders where the baseline missed the origin, following references recovered 83%. Among baseline successes it lost 11.33%. Reweight those two groups while keeping their internal mix fixed. At a hypothetical 95% baseline success rate, following references would yield 88.38%. The break-even point in this calculation is about 88%. This is a sensitivity illustration, unsuitable as a live routing threshold.

**Exploratory alternative.** After seeing the results, I tried reading two ranked pages and changing the third choice only when both cited the same unseen page. It reached 75.4% on the weak cases and preserved every baseline hit there. A separate counterexample exposed the weakness. When two pages both cited an intermediate summary, this rule lost four of 120 orders. Shared attention alone cannot identify an original.

**Limits.** The 23,520 paired orders reuse a few graph shapes. They provide exact averages under the stated assumptions, with no basis for treating permutations as independent research tasks. Every link was supplied, visible on opening and correctly attached to its claim. The simulation tests navigation only. It never reads prose, infers copying, judges truth or measures live Codex performance. It is an adaptation of the data, separate from the authors’ evaluation.

**Design consequence.** Follow a relevant citation when it can resolve the gap. Keep a promising primary result in the queue. If an intermediate page adds no observation, compare the cost of the next hop with opening that primary result or searching for a replication.

## The next experiment that would justify implementation

First give the same model the same frozen, searchable corpus. Include ordinary questions, direct authoritative records, derivative copies, misleading references, independent replications, contradictory versions, incomplete lists and cases with no answer. Hide source labels and vary rank order. Hold back entire subjects and graph shapes during tuning.

| Comparison | What it isolates |
|---|---|
| A · Ordinary Codex search vs B · Research Investigator with identical tools | How much the existing investigator already contributes |
| B vs C · Investigator plus structured source capture, using the same search instructions | Effect of recording observations |
| C vs D · Same records plus adaptive selection of the next source | Value of changing search behavior |
| Replay identical retrieved material with the dependence assessment visible, hidden or deliberately wrong | Whether the investigator uses, ignores or overtrusts the handoff |

Make C versus D the primary comparison. Keep the search tool, budget, final reader, output format and model settings fixed across arms. Randomize run order. Record every attempt, including failures. Score each question once per condition before aggregating repeated runs. Report paired differences with uncertainty clustered by independent question family. Treat an initial pilot as calibration. Estimate confirmatory sample size from paired disagreements and a practically worthwhile gain fixed before the holdout.

**Primary outcome.** Measure how often the system calls a weak, repeated claim independently established across all assigned weak-origin questions. Check the acceptance rate on genuine independent controls alongside it. A system that refuses everything fails. Include a separate control where one original record is sufficient to support a narrow claim. Separately measure decisive-source recall, whether citations actually support the stated claims, correct abstention, page opens, token use and latency. Keep missing results visible and report a sensitivity check counting them as failures.

**Decision rule.** Advance D only if it reduces false corroboration against C and preserves correct acceptance within a predeclared tolerance at the same budget. If capture alone explains the gain, add it to Research Investigator. If the source was found but the conclusion was wrong, improve the handoff or interpretation. If decisive sources were missed, improve search routing.

Useful external checks include [BrowseComp-Plus](https://arxiv.org/abs/2508.06600) for fixed-corpus retrieval and [DeepSearchQA](https://arxiv.org/abs/2601.20975) for set precision and recall. [Diagnosing Search Behavior](https://arxiv.org/abs/2608.01913) separates finding evidence from using it. [Search Shapes Conclusions](https://arxiv.org/abs/2609.39026) motivates ranking controls, and [When Deep Research Agents Stagnate](https://arxiv.org/abs/2608.15191) motivates measuring progress before spending another round. These studies inform the design. None establishes a benefit for this proposed agent.

## Reproduction and attribution

The accompanying archive contains Python scripts, reduced graph data, checks, machine-readable outputs and a README. The graph study runs with the Python standard library. The separate protocol check also needs Codex CLI and local loopback access. Neither requires paid inference.

Graph data adapted from Jiajun Jiao, Bowen Liao and Mingqian Sun, [LaunderBench](https://github.com/Jiajun-Jiao/launderbench/tree/4de60aef437a4396e49655a3617002e32fad3703), © 2026 LaunderBench Authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I removed fictional page text, domains, annotations and other unused fields, retaining the links and labels needed for this new navigation diagnostic. The archive includes the data license.
