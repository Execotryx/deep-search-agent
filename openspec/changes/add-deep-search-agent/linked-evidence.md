# Study location and observation links

Author Execotryx · 2026-12-30

## Hypothesis for review

The reader should verify the study site and the measured subject separately, then require evidence connecting them. The change must retain the existing eligibility rules, one live search, two charged opens, bounded question-only wording substitutions and source offsets for both shared and different-country claims. Use one common reader with the three existing policies. A valid pair means two distinct primary abstracts with direct evidence of the requested subject and explicit different study countries. The country must locate the study population, observation or collection. A species range, a demonym or a policy target is insufficient.

## What to challenge

In the [last comparison](../../../docs/role-evidence.md), D opened 14 eligible pairs, answered four and issued two unsupported comparisons. Eight papers from the ten misses lacked a location passing all evidence checks. Nine lacked one or more required words and three belong to both groups. One further paper had an introductory modifier removed. The question is whether to change eligibility decisions, site and observation extraction, the connection between them, or none of those. Prefer a small, testable repair that requires no topic-specific exceptions. Test alternative explanations and distinguish improvements on previous documents from generalization.

## Evaluation boundary

Preserve the [original protocol](../../../evaluation/web_roles.md), all earlier records and their frozen keys. Test invented counterexamples, compare options on identical sources and run all three policies once on more than 256 new questions after freezing questions, code, settings, assignment order and publication exclusions. Keep open and local outcomes, costs and unsupported decisions distinct. The independent review and research will inform the implementation plan.

## Forensic replay and competing explanations

The 32 frozen v1.0.8 file hashes matched. All 24 charged paper texts matched the recorded digests. Replaying the recorded wording hints gave 15 missing paper options over the ten unused pairs. Five misses had neither side available and five had one. The model still proposed a distinct relation on nine of the ten. The independent release check properly refused all ten with missing anchors. Improving the final prompt cannot restore an option that was never offered.

- Only site evidence failed in the Tanzanian half of W806, W807, the Egyptian half of W829, W907 and W974. This corrects the earlier emphasis on species wording in W806. Both terms for whale sharks were already in eligible subject passages. The site sentence itself used a scientific name and telemetry.
- Site and wording failed together in the Australian half of W815, the Australian half of W829 and W835. W806's Australian paper, W815's Panamanian paper, W849's Nicaraguan paper, both W911 papers and W926 lacked required wording. W849's Chinese paper used the gradient term only before the actions the reader retained.
- W859 accepted the animal's regional description in the clause about dispersal. W1008 matched a recommendation introduced by findings. Neither country occurrence identified a sample or experiment. Both failures appeared in all three policies.
- A separate invented test exposed the risk of assembling evidence from unrelated populations. With two direct statements on prices in Peru and Chile, the Chile proof cited the Peru statement. With a business survey in France and a second survey on prices in Spain, the reader transferred the Spanish outcome to France.

## External research

[Huang et al.](https://aclanthology.org/2021.acl-short.126/) motivate checking a small number of connected sentences for document relations. [MultiVerS](https://arxiv.org/abs/2112.01640) provides a counterpoint. Deciding with full context and choosing the evidence together can preserve important qualifiers. [Geographic information extraction research](https://doi.org/10.1371/journal.pone.0244918) separates relevant places from incidental names. [Stanford's information retrieval text](https://nlp.stanford.edu/IR-book/html/htmledition/stemming-and-lemmatization-1.html) distinguishes spelling and inflection handling from semantic equivalence. [CheckList](https://aclanthology.org/2020.acl-main.442/) motivates behavioral tests with controlled changes. None of these papers tested this agent.

## Research-investigator challenge

**Bisociation.** A reader of scientific prose interprets who or what the authors observed. A database join pairs a site and measurement using a common identifier. The same repeated place in two sentences can supply both an explicit textual reference and a link to a study action. Predict that changing only the second place must break the proof. Homonyms, references to prior reports and recommendations involving that same place would break the analogy. Keep action and scope checks even when words match.

**Trisociation.** Connect discourse role, reference identity and measurement coverage for a passage naming a site before the methods. Removing discourse role admits a proposed future survey. Removing identity lets an outcome in a different town prove this one. Removing measurement coverage lets the same town's temperature prove a question about rainfall. Test all three removals in invented contrasts, require original source positions, then test cross-wave opportunity costs. Separate subject evidence can extend across sentences only with a defensible study connection.

**Negative control.** Relaxing one condition in memory to admit locations in any retained action or result sentence lifted direct approved matches from 392 to 402 across 4,655 readable entries, but also increased unapproved entries from 73 to 75. It restored only one of D's ten pairs and left both unsupported claims available. Do not adopt this relaxation. Direct options are measured before model interpretation and do not count as live answers.

## Implementation plan after the two EGM rounds

Follow the [refined rules](../../../concepts_brief.md) with the counterexamples from round two. The eligibility test is a single supported observation with the requested method and population. Establish that observation before using a shared setting. Treat the same label in multiple countries as ambiguous, check competing unlocated populations and qualify “both” by its local action and named set. A repeated name can establish identity only inside one report. An explicit restriction in the question never resolves an ambiguity in the paper.

1. Exercise the boundary on invented contrasts with swapped orders and changed roles. The unmodified reader failed 25 of the first 29 such checks. Keep site occurrences separate until their evidence and any proposed wording have been checked. Anchor each citation to original text. Keep title scoring and prompt budgets unchanged.
2. Retain a single compatible study setting across sentences. Resolve unambiguous references by name. Reject transfer across groups, locations, outcome clauses, recommendations and species ranges. Limit normalization to transparent surface forms and function words. Do not infer missing measurements or relax the single reciprocal hint.
3. Compare old, relaxed and linked checks on earlier waves and fixed selections. Inspect losses, measured failures and costs. Pin one reader for the [68-family forward test](../../../evaluation/web_linked.md). Use the offline fixed-first comparison, matched-source options and blinded audit to distinguish reader from routing effects.
