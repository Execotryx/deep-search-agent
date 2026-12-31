# Study location and measurement roles · 30 December 2026

## Question and evidence

How can the shared reader use more of the pairs already opened while rejecting unrelated mentions, under one search and two opens? The [prior trial](../../../docs/passage-recall.md) supplies 240 development questions. Rechecking the original v1.0.7 files, capture digests and D's stored choices shows all five unused pairs lacked an approved option before decoding. All seven unsupported decisions had two offered options. None was created by optional substitution. The five unused pairs were the same documents as D0 up to order. Changing retrieval cannot correct these exact decisions.

The five misses span multiword paraphrases (W565), a hyphenated term mistaken for policy and a separate setting heading (W574), the scope of negation and a residential population description (W590), measurements expressed in units (W633), and an abbreviation plus a debatable ownership proxy (W734). Three wrong distinct claims involved separate outcomes (W593), a missing outcome (W655) and mismatched country roles (W712). Four wrong shared claims involved background prevalence (W570), program origin (W592), a missing population modifier (W596) and a review and exposure context (W776).

## External research and challenge

- [NLM structured abstracts](https://www.nlm.nih.gov/bsd/policy/structured_abstracts.html) distinguish section functions. [Geographic extraction research](https://doi.org/10.1371/journal.pone.0244918) distinguishes meaningful study sites from other places. A heading can also introduce context. Check the content and role at the exact mention.
- [SciFact](https://aclanthology.org/2020.emnlp-main.609/) links decisions to evidence sentences. [HANS](https://aclanthology.org/P19-1334/) shows why matching words can be misleading. Preserve separated compatible methods and results while rejecting missing constraints and unrelated outcomes.
- [MeasEval](https://aclanthology.org/2021.semeval-1.38/) distinguishes quantities and units from measured entities and properties. [Schwartz and Hearst](https://pubmed.ncbi.nlm.nih.gov/12603049/) motivate resolving definitions within the source. A number could describe the site instead of the outcome. A local definition does not prove a different phrase means the same thing.

I used research-investigator with bisociation and trisociation in one context. These papers guide design and do not evaluate this system.

**Bisociation.** Under a reading of the grammar, an author predicates a result of a population and place, with an abbreviation, qualification or negation limiting the assertion. Under a database join, a source record can support an answer only when the requested fields connect to the same study. Each frame constrains a different part of W712. The common feature is the role of the country at its occurrence. Moving an identical name from the sample to a parent’s birthplace should change the result even if lexical coverage is unchanged. A genuine multinational sample wrongly rejected after the move would challenge an overly strict single-country rule. Restrict sites when the question specifies a particular country and test unrestricted alternatives.

**Trisociation.** For a report with a site in Methods and a quantity in Results, connect provenance (primary work and actual site), relevance (all material parts of the query) and measurement (a reported observation with context). Without provenance, a birthplace or review counts. Without relevance, an adjacent topic meets the same unit or geographic constraint. Without measurement interpretation, reported values expressed in units or locally defined terms disappear. Test each removal on invented contrasts, then on previously judged studies. Reject any extra mechanism that adds no useful distinction.

Competing approach tested with the same live LFM model. Question-only technical alternatives included remote work for flexible hours, transit time for distance, and broader safety gear for a car seat. One plural wording elicited child restraint systems, the singular did not, and the reverse probe failed. This challenges both indiscriminate expansion and a decision based solely on the model's agreement. Do not use a handcrafted list of expected paraphrases.

## Implementation and test plan

1. Preserve title scoring and comparable reader costs. Interpret explicit study settings, sampling, clauses, scope and locally supported measurements. Reuse the same proof for both decisions and keep evidence offsets on the original text.
2. Use invented counterexamples and compare options in the 3,308 readable case–publication entries across four earlier waves. Compare both gains and losses. Re-run the live reader on identical earlier documents. Keep the original keys and disclose ambiguous cases.
3. Freeze more than 240 questions from distinct new families before discovery. Exclude all earlier ranked publication IDs. Retain the same three selectors, LFM model, budgets and live PubMed adapter. Share only charged captures, log all failures and keep the unused candidates out until the post-trial audit. Close blinded review keys before scoring.
4. Report paired differences, error types, eligible pairs, matched-document reader comparison, limitations, counterexamples and verification artifacts. Do not select an implementation using the forward scores.
