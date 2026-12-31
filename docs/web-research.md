# Live web routing comparison · 29 December 2026

**The original reader made more unsupported positive claims with adaptive routing.** On the first 40 questions, adaptive made 18 and fixed made 13. After fixes, the common-version replay found 11 supported two-country answers with adaptive routing and five with fixed routing. Neither policy made an unsupported positive claim on that replay. All 80 questions eventually informed development, so the replay measures regression behavior. The experiment does not confirm a general advantage for adaptive search.

[Trial results](web/results.csv) · [Evidence availability](web/availability.csv) · [Complete trial archive](web/trials.zip) · [Original protocol](../evaluation/web_protocol.md) · [Additional transfer protocol](../evaluation/web_extension.md)

## First attempts on new questions

The agent had never been evaluated on these 80 questions or their topic families. The [first 60 topics](../evaluation/web_questions.json) and the [additional 20](../evaluation/web_extension.json) share a single research task. Can two primary research abstracts explicitly identify different study countries for the requested topic? These are real studies across 20 subject families. This tests geographic coverage only. Different countries do not establish independent errors, a replicated effect or the truth of a paper's conclusions.

The first 40 informed repairs. We then searched 20 reserved topics with those repairs frozen, investigated the remaining errors, and froze another version for 20 additional topics. The three waves have disjoint PubMed ID sets. No prior arXiv fixtures, hand-picked rankings or rank swaps were used. Model pretraining exposure is unknown.

Each entry below gives fixed C followed by adaptive D. A supported answer requires two applicable country spans linked to two distinct reports. The open-topic denominator includes questions whose ranked reports cannot settle them.

| First live attempt | Open topics with valid pair captured | Supported answers on open topics | False corroboration on local topics | Unsupported positive answers on all topics |
|---|---:|---:|---:|---:|
| W01–40, original reader | 2 / 3 of 20 | 1 / 0 of 20 | 6 / 9 of 20 | 13 / 18 of 40 |
| W41–60, first transfer | 3 / 4 of 10 | 1 / 2 of 10 | 1 / 0 of 10 | 1 / 1 of 20 |
| W61–80, additional transfer | 0 / 1 of 10 | 0 / 1 of 10 | 0 / 0 of 10 | 1 / 0 of 20 |

Across first attempts the agent made 80 real web searches, 320 live document opens and 320 local model calls. The three versions together produced 15 unsupported positive answers in C and 19 in D. C omitted or misused three of five valid pairs it opened. D omitted or misused five of eight. Both policies completed every assignment. These counts describe different code versions and should not be pooled as an estimate for one fixed policy.

## Common-version replay after repairs

Each policy ran once per question, with the original search order, fresh inference, saved captures and the same corrected code. Every selected capture in the release replay was already available. Initial searches and the first live opens are recorded separately. No trial was dropped. Missing-outcome penalties make no difference.

| Measure | C · fixed | D · adaptive |
|---|---:|---:|
| Supported two-country answers on 40 open topics | 5 (12.5%) | 11 (27.5%) |
| Supported among 14 reachable from rank one | 5 | 11 |
| Valid pair opened but misused | 0 | 0 |
| False corroboration on 40 local topics | 0 | 0 |
| Unsupported positive answers on all 80 | 0 | 0 |
| Partial answers, including shared country | 75 | 69 |
| Shared country explicitly supported | 10 | 3 |
| Raw model predictions of distinct origins | 65 | 66 |
| Known opens / model calls | 160 / 160 | 160 / 160 |
| Input and output tokens | 101,702 | 104,535 |
| Median replay seconds per trial | 0.575 | 0.579 |

D changed 62 second opens, gained six supported answers and lost none. Its additional successes were W14, W21, W29, W37, W50 and W61. For example, D found the sixth-ranked [Mexican coffee study](https://pubmed.ncbi.nlm.nih.gov/24128972/) alongside the [Colombian study](https://pubmed.ncbi.nlm.nih.gov/38535340/), and paired [York](https://pubmed.ncbi.nlm.nih.gov/17295296/) with the fifth-ranked [Italian cemetery study](https://pubmed.ncbi.nlm.nih.gov/31990948/). C more often found explicit evidence of the same country. Checking exact spans and applicability was essential in both policies. Raw model predictions considerably overstated distinct-country evidence.

Median live trial time excluding the shared search was 2.08 seconds for C and 2.07 for D. The 80 shared search calls took approximately 224 seconds in total. Timing includes warm-up and network variability. Replay timings use local captures. This exploratory study has no promotion threshold. In particular, the final comparison shows no reduction in false corroboration relative to C.

## What the search could reach

After both policies ran, a separate inspection checked every retained candidate for the 40 open topics. It required 112 additional document reads beyond records already inspected. These were excluded from trial budgets, prompts and scored decisions. A single paper reporting multiple countries cannot supply both reports.

* **14** topics had an eligible pair including the mandatory first open.
* **8** more had a pair only among lower ranks. Neither policy could recover it with one remaining open.
* **18** had no eligible pair in the retained ranking. This says nothing about the absence of evidence elsewhere.

Three reachable questions remained partial for both policies. Their missed leads show why the two-open constraint matters.

| Question | What was missed |
|---|---|
| W17 · Cycling infrastructure | Both opened a [Minneapolis study](https://pubmed.ncbi.nlm.nih.gov/28193281/) that named the city and state. The [German survey analysis](https://pubmed.ncbi.nlm.nih.gov/21275202/) could instead be paired with [Finland](https://pubmed.ncbi.nlm.nih.gov/27516181/) or [Poland](https://pubmed.ncbi.nlm.nih.gov/42374686/). The latter two titles omit the country. |
| W62 · Early pottery use | The [Japanese study](https://pubmed.ncbi.nlm.nih.gov/23575637/) could be paired with a [sixth-ranked Chinese study](https://pubmed.ncbi.nlm.nih.gov/30451924/). C opened a [dating study](https://pubmed.ncbi.nlm.nih.gov/22745428/). D opened a [residue study](https://pubmed.ncbi.nlm.nih.gov/34777611/) whose country appeared only in the title. |
| W74 · Onshore wind | The [South Korean study](https://pubmed.ncbi.nlm.nih.gov/32350845/) and [Norwegian study](https://pubmed.ncbi.nlm.nih.gov/39890630/) were at ranks one and six. D chose a [survey of small turbines](https://pubmed.ncbi.nlm.nih.gov/27011356/) that did not establish the onshore wind-farm criterion. |

No policy received the audit answers or extra opens. The native skill advises seeking additional originals when a larger user budget permits. The runner preserves the two-open comparison.

## Failure investigation

| Symptom | Cause and repair |
|---|---|
| High false corroboration on W01–40 | The general proper-name extractor accepted lakes, regions, acronyms and statistical terms. Use a conservative country vocabulary, normalize aliases, prefer site descriptions and require a direct location span. Rank applicable titles naming a new country ahead of repeats. |
| Plausible countries with the wrong role | A [species range](https://pubmed.ncbi.nlm.nih.gov/28264264/), [regulatory reference](https://pubmed.ncbi.nlm.nih.gov/33758592/) and [separate waste statistic](https://pubmed.ncbi.nlm.nih.gov/34304059/) were mistaken for the study location. Check the surrounding sentence. Narrow the initial overly broad threshold exclusion so [Sardinia](https://pubmed.ncbi.nlm.nih.gov/36796152/) remains eligible. |
| Missed pairs W42 and W49 | The model selected valid sites but the guard rejected ordinary experiment and case-study wording. Accept direct site descriptions such as the [Kenyan experiment](https://pubmed.ncbi.nlm.nih.gov/32255897/) and [Italian case study](https://pubmed.ncbi.nlm.nih.gov/43002954/). Prefer a specific site over a background statistic. |
| W51 and W53 false positives | Require the requested area and material. A [Nepalese tiger study](https://pubmed.ncbi.nlm.nih.gov/36514544/) cannot establish occupancy in the Western Ghats. [Biosolids from a plant](https://pubmed.ncbi.nlm.nih.gov/41286311/) do not establish measurement in its wastewater. |
| W62 on transfer and W74 during debugging | Require textual evidence for a named method or operating environment. Keep unverified country mentions explicitly qualified. Record the intermediate regression even though it disappeared on the final replay. |

## Procedure and limitations

The [host collector](../evaluation/web_search.mjs) issues each topic once to native web search scoped to PubMed. It retains at most six unique numeric PubMed IDs and public titles in returned order. There were 477 ranked entries, 476 distinct records and no empty queries. W20 returned four and W28 returned five. Each pair receives the same ranking. Search internals and index freshness are opaque. Each arm is debited one known query, with null total queries in advisory packets. An open retrieves exactly one selected MED record by PMID through Europe PMC, rejects redirects and checks the returned identity. The first passes opened 223 distinct abstracts. No snippets, author affiliations or uninspected papers were supplied as evidence.

The [host harness](../evaluation/web.py) invokes the standalone skill's Hosted boundary, claim preparation, chooser, abstract comparison and packet checks. It uses Ollama 0.40.26, `lfm2.5-thinking:1.2b-q8_0` (digest prefix `10cad872d371`), temperature 0, seed 183, 4,096 context and 128 output tokens. Fresh runs use randomized paired order. Both arms call the model on the first abstract and remaining titles. C follows the displayed search rank. D uses title relevance and observed origins, with the model breaking ties. The final reader sees the two abstracts and allowed spans. The test evaluates this hybrid system. It does not measure unrestricted browsing, query reformulation, full-text synthesis or native Codex model performance.

The [scorer](../evaluation/web_score.py) receives a separate review key. For each wave I reviewed opened studies by topic and PMID with arm and prediction fields hidden before grading. I used title metadata, abstract text and passage checks. This was a single review without independent adjudication. Identity equivalence is checked separately in the scorer. The four-question families each include two open and two local topics. Local topics test resistance to false geographic corroboration. They are not proof that two studies share a data source. Judgment calls include counting public roadway studies for W49, requiring the actual sampled medium for W53 and withholding credit for general household solar adoption without explicit rooftop evidence in W73. The audit estimates depend on these judgments. The English location vocabulary and contextual rules can miss variants. Verify ambiguous cases against the linked papers.

## Reproduce and inspect

Extract [trials.zip](web/trials.zip) under `.deep-search/review`. The three freeze files record the revisions before the corresponding searches. Each run includes the assigned manifest, every outcome, a packet per attempt, CSV and per-family scores. The archive includes earlier revisions indexed by hash, study identifiers, timestamps, content digests and short evidence spans. It excludes raw abstracts, prompts and private reasoning. The original [14-question experiment](live-research.md) remains separate.

* First passes are `initial`, `reserve-first` and `extension-first`.
* Debug runs are `retest`, `recheck`, `development`, `reserve-retest`, `wave-retest` and the three `final-*` folders. The last group still contains the W74 regression.
* Only `release-wave`, `release-reserve` and `release-extension` contribute to the common-version table. The combined CSV labels every row with stage and batch.

Offline rescoring uses the saved packets, reviewed keys and original rankings. The availability audit uses all open-topic labels. Run from the repository root.

```sh
uv run --offline python -m evaluation.web_score .deep-search/review/initial .deep-search/review/first-key.json
uv run --offline python -m evaluation.web_score .deep-search/review/reserve-first .deep-search/review/holdout-key.json
uv run --offline python -m evaluation.web_score .deep-search/review/extension-first .deep-search/review/extra-key.json
uv run --offline python -m evaluation.web_score .deep-search/review/release-wave .deep-search/review/complete-key.json
uv run --offline python -m evaluation.web_audit .deep-search/review
```

For a new live search, supply the collector's `collect(questions, search)` with the corresponding JSON slice and an authorized native search function returning text in the documented collector format. Save the returned array as JSON. Pass that path and a new output directory to `uv run python -m evaluation.web`, with `--reserve` or `--extension` for those waves. The saved rankings can also be used to repeat live opens. Use `--replay <captures-directory>` to reuse private captures and retrieve newly selected papers. Recheck source hashes and independently review new or changed papers before scoring. A rerun with existing topics is a regression test.
