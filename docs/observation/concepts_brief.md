# Choosing studies and verifying what they measured across fields

* **Author** Execotryx
* **Date** 2026-12-31

## Overview

A country can be right while the claim about the study is wrong. On [W1268](../linked-evidence.md#reader-failures-on-the-new-set), the word *family* described income. The study measured individual meals. A reader asking where researchers studied family meals needs a reason to trust the connection between those words.

The [proposal](../../openspec/changes/add-deep-search-agent/observation-transfer.md) concerns two decisions in Deep Search. Which two primary research papers should it open? Does each abstract identify a country where researchers measured the requested subject under the stated conditions? Test the decisions separately, then compare them together on unfamiliar research subjects.

Fixed policy C opens the first two results. D0 keeps the first and can change the second. D can change either. With the same reader on 204 questions that named no country, C and D0 each gave [two supported different-country answers](../linked-evidence.md#first-pass-on-unseen-questions). D gave one. Keep D experimental.

## Analysis

### What the previous trial can tell us

An **eligible pair** consists of two publications that independent review credited with different study countries for the topic, accounting for country aliases. A **directly usable pair** also supplies both approved countries to the 1.0.9 reader before wording suggestions. A **supported answer** is a released decision that passes review. The [selection records](selection.csv) count each question once, however many pairs its ranking contains.

Of those 204 open questions, 151 had no eligible pair in the ranking. The other 53 break down as follows.

| On those 53 questions | Directly usable pair somewhere | No directly usable pair | Total |
|---|---|---|---|
| D opened an eligible pair | 1 | 10 | 11 |
| D missed every eligible pair | 11 | 31 | 42 |
| Total | 12 | 41 | 53 |

W1083 was the only question where D opened an eligible pair and the ranking offered direct proof. D used it. On the other ten eligible pairs D opened, the model already voted for different countries each time. Better final voting alone cannot supply missing evidence.

Of the 12 rankings with direct proof, D lost eight opportunities on the first open and three on the second. **Seven of the eight first choices already used rank one.** On [W1181](selection.csv#L95), D used rank two and only ranks three and four could work together. Restoring rank one would recover none of the eight. On [W1173](selection.csv#L89) D promoted rank six, making success possible, then missed rank four. These limits assume fixed captures, reader and wording. What titles alone could predict remains open.

### Blocker for a claim of improvement

The [scorer](../../evaluation/web_score.py#L43-L56) checks a country label against a reviewed paper. A paper can contain both a valid observation and a misleading reference to the same country. [All 81 cited site and subject spans](../linked-evidence.md#data-cost-and-reproducibility) matched their source text, including spans on unsupported decisions.

Keep the blind review of eligible countries. Separately, have a reviewer check the actual cited evidence for every issued decision, without policy, rank or score. Verify original character ranges, including definitions, and judge whether those passages connect the outcome, population, method, setting and modifiers to the stated site. Record offset failures and meaning errors separately. Retain disputed labels and report a sensitivity check. Crediting the disputed valley would tie D with C on different-country answers while leaving the family-meals error.

### Major risks and experiments

| Tension | Experiment | Cost and reason to stop |
|---|---|---|
| Evidence spans several sentences, but pooling words can mix observations. | **Inversion.** Start from each affirmative measured outcome. Attach each requirement through local wording or a clear reference to the same observation. Reuse [site and group links](../../.agents/skills/deep-search/scripts/deepsearch/attribution.py#L117-L183). Choose citations only after the links hold. | More checks and possible losses on implicit references. Stay within existing clauses and explicit links. Measure lost valid proofs alongside rejected false matches. |
| Keeping rank order protects useful papers, but sometimes both useful papers rank lower. | **Preliminary action.** Check each visible title once for the requested subject and a plausible study site. Test whether a later paper preserves the relevant details and has a plausible partner. Reassess after opening the first paper. Preserve provider order on ambiguity. | Sparse titles hide valid studies. Count gains and displaced opportunities for each open. Drop the extra comparison if it adds no value over the simpler rule. |
| Two papers can share a paraphrase or a misleading related term. | **Segmentation.** Keep wording eligibility separate from proof. Retain the current one-sided check. An optional offline contrast could try one shared replacement only when both papers lack the same single term and meet all other conditions. Require one reverse check and separate evidence for the replacement in each measured role. | Both papers could repeat the same mistake. Require additional supported pairs on fixed captures before considering more inference. |

The [wording probe](wording.jsonl) cost 48 calls and 7,550 tokens. Four of 46 papers passed the reverse check. Joining those records to the [reviewed papers](prior-blockers.csv) and [rankings](selection.csv) gives **zero additional answerable rankings**. W1082 still lacked a second proof, W1221 and W1309 each had one approved paper, and W1298 already had a direct pair. This calculation covers the recorded proposals only. The 204 reviewed question–paper entries span 115 questions.

The ideal result is a decision justified by the same original passages a reader can inspect. It needs no extra search, topic dictionary or new service. If the relationship remains ambiguous, return `unknown`.

## Goals vs. Non-Goals

* **In scope** — Apply one rule across fields. Preserve negation, named and unlocated groups, shared settings, methods, units, aliases and article-defined terms. Require two distinct reports and proof on both sides for shared and different countries. Keep one query and at most two charged opens per policy.
* **Out of scope** — Field-specific rules, hardcoded synonyms, weaker attribute checks, external language packages, extra opens and changes to the v1 contracts. Keep review keys, field labels, diagnostics, unopened abstracts and search snippets outside inference.

## Alternatives Weighed

* **Use the next result unconditionally.** With D's first paper fixed this gained three eligible pairs on the latest wave and lost 18 across the preceding five. Keep it as a [diagnostic](../../openspec/changes/add-deep-search-agent/observation-transfer.md#baseline-checks-and-competing-explanations).
* **Add a separate semantic reader.** The [existing reader](../../.agents/skills/deep-search/scripts/deepsearch/support.py#L349-L395) already finds sites, candidate passages and definitions. Test the connection between a modifier and its noun there first. A second parser would duplicate rules and complicate replay.
* **Accept wider topical matches or request more votes.** Neither establishes who or what was measured. Use the existing bounded, question-only wording check and replay its recorded suggestions during verification.

## Key Decisions & Staging for Next Steps

1. **Start with reversible examples.** For *daily rainfall*, accept “measured daily rainfall and adjusted for temperature” and withhold judgment on “measured rainfall and adjusted for daily temperature.” Repeat with *daily attendance*, moving “daily” from attendance to staffing. Keep the site fixed, then swap sites, cohorts and instruments independently. Include valid rewordings and ambiguous references.
2. **Separate effects offline.** [D uses the first paper’s proofs](../../.agents/skills/deep-search/scripts/deepsearch/abstracts.py#L101-L104) when choosing its partner. Compare readers on identical captures. Compare first choices on identical titles and second choices with identical first-paper evidence and tie rules. Label “rank one then D” separately from “D then earliest remaining.” Preserve original provider ranks before the [model’s alphabetical sort](../../evaluation/live.py#L89-L100).
3. **Keep compatibility testable.** Retain one ordered proof per literal label and the existing packet format. Record the winning and displaced ranks, deciding signal, failed requirement, offered choices, wording requests, raw vote and release reason in evaluation files keyed to the run and capture. Check the [32-label boundary](../../evaluation/live.py#L113-L141), prompt fit in 4,096 tokens and evidence at either end of a long abstract. Report overflow, inaccessible text, missing runs and abstentions separately. Track calls, tokens and time by stage. The last wave used 1,652 calls and 1,053,720 tokens.
4. **Set the decision rule before discovery.** Hold out entire subjects. Freeze a primary field per family and flag overlaps. Verify three open questions and one local control per family against the [numbering rule](../../evaluation/web_score.py#L37-L40). More than 272 fresh questions is a floor. At the last observed rate, 276 questions would yield roughly 12 directly usable rankings across all fields. Choose the minimum worthwhile gain, error limits, field allocation and affordable sample size using simulated whole families. Treat sparse or conflicting results as inconclusive. A gain in one field alone cannot establish transfer.
5. **Run one matched comparison after those choices are fixed.** Freeze questions, assignments, model, grading, reader and selector revisions. Exclude all earlier questions through W1328 and all 7,492 previously ranked publication IDs. Follow the [shared search and capture protocol](../../evaluation/web_linked.md#L5-L9). Use one reader across C, D0 and D. Preserve first attempts and failures. Stop on revision mismatch, retain interrupted records as seen and restore the frozen bundle for future runs. Keep replays separate.
6. **Report what changed.** Lock opened reviews before the post-trial audit. Preserve both keys. Run [paired diagnostics](../../evaluation/web_diagnostics.py#L35-L142) on complete groups. Report supported different-country answers per open question, paired wins and losses against both baselines, family-based uncertainty by field and overall, supported shared decisions, both kinds of unsupported decisions, local-control errors and unknowns. Keep the integrated live result distinct from the offline component comparisons.

### Independent review

All seven reviewers returned reports and confirmed reading their assigned persona, the [proposal through the wording probe](../../openspec/changes/add-deep-search-agent/observation-transfer.md#L1-L75) and required standards. The research challenge was appended after the review.

| Reviewer | Status | Main contribution |
|---|---|---|
| `egm-design` | completed | Cost and sparse outcomes |
| `egm-codebase-details` | completed | Auditing cited observations |
| `egm-zoom-out` | completed | Limits of rank preservation and wording recovery |
| `egm-comprehension` | completed | Distinct denominators and failure reasons |
| `egm-implementation-readiness` | completed | Stable proofs, replay and rollback |
| `egm-structural` | completed | Reader and selector coupling |
| `egm-inventive-catalyst` | completed | Three experiments and their costs |
