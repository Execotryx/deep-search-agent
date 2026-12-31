# Prospective geographic comparison · 29 December 2026

The [repair plan](../openspec/changes/add-deep-search-agent/evidence-binding.md) precedes this test. W01–360 and all their publications are development material. The [200 questions](web_binding.json) W361–560 comprise 50 new families with three geographically open topics and one localized comparison each. Each asks whether two original research abstracts on its topic explicitly name different study countries. Related broad disciplines recur. Exposure in training data is unknown.

## Freeze before searching

Save the questions, runtime and evaluation code and digests, model identifier and digest, options, prior publication exclusion list and order generated with Random(183) sampling C, D0 and D without replacement within each question. Stop policy changes before the first search. Do not backfill, substitute, retry failed searches or change the review key after scoring.

Use one native web search per topic, restricted to PubMed, with up to three concurrent requests. Keep the first six distinct numeric PMIDs and titles, drop previously ranked papers, preserve order, short lists and failures, and discard snippets. Use the same ranked list and one-query/two-open budget in all arms. Only the selected records can be inspected. Fetch an exact PMID live from Europe PMC at its first use, share that capture within the wave and charge each arm separately. No prefetch. Failures and metadata-only opens count.

C opens ranks 1 and 2. D0 keeps rank 1 and the 1.0.2 selector. D uses the current title-only first selector and applies first-report evidence to the second choice. Use Ollama lfm2.5-thinking:1.2b-q8_0 at temperature 0, seed 183, context 4,096 and 128 output tokens, the same chooser and reader prompts, and identical release checks. C ignores the suggestion. Preserve all assignments, charged opens, inference calls, tokens, elapsed times, source hashes and packets.

## Independent grading procedure

Use the [first forward test](web_generalization.md) rules. Review abstracts by topic and numeric PMID without policy, rank, verdict or scores. Use independent place-name highlights and targeted passage checks. The abstract must establish primary work on the requested subject, population, outcome, setting and method. Allow direct paraphrases and explicit model estimates of the target variable. Reject incidental settings, named organizations, names of data sources, comparisons, titles and introductory context alone. Record literal country names and aliases. Never infer countries from cities, author addresses or demonyms. One reviewer, no independent adjudicator. Close the opened key before scoring. Only after every trial, inspect remaining candidates for open topics to estimate pair availability. Keep those records and labels out of trials.

## Report

Publish all 600 assignments. Compare supported different-country claims on 150 open questions, both types of unsupported decision separately on all 200, localized false positives on 50, unknown decisions, eligible pairs opened, unused pairs, and cost. Use the same adverse missingness rule and paired family bootstrap as earlier with 10,000 resamples of the 50 groups and seed 183. Report paired gains and losses. Audit availability anywhere, at rank one and at D's first choice. Lock rank one with C's stored first abstract and suggestion for an offline retrieval-only comparison. Do not pool with the earlier development waves. This is exploratory. More abstentions alone do not establish a better policy.
