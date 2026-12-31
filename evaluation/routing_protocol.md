# Forward check of adaptive study selection

Freeze this file, the search adapter, the question list, trial code, scorer, audit and runtime before searching. The earlier 80 questions and all replay diagnostics are development data. Use the 48 new questions W81–W128 in web_validation.json exactly once. Each of 12 new families has three open topics followed by one localized topic. The task asks whether two primary abstracts on the topic explicitly name different study countries. Unseen refers to this project and its routing development. Model training exposure is unknowable.

## Retrieval and assignment

For each topic in order call web_search.mjs once using the host's live search, restricted to PubMed. Keep the first six distinct numeric PubMed links and public titles in returned order. Discard snippets. Before assignment remove from all policies any of the 476 distinct PMIDs in the first 80 rankings. Record any exclusions and do not backfill. Retain empty, failed and short searches.

Share one ranking per question. Assign C (fixed), D0 (1.0.2 adaptive) and D (revised adaptive) in successive random permutations using Python Random(183). C opens ranks one and two. D0 and D open rank one, then use the inspected abstract, task and remaining titles with the same local model suggestion procedure. Only their ordering rule differs. Exact PMID lookups through Europe PMC supply abstract text, shared on first access. Charge each policy one query and up to two opens. Allow one selection call and one reading call with the same LFM version, options, prompts, evidence checks and time of access for shared documents. Fixed routing ignores the selection recommendation. No substitution on read failure and no trial retries.

## Assessment

Review opened records by question and numeric PMID without policy or outcome fields. For an eligible primary study, list country names or unambiguous country abbreviations occurring verbatim in the abstract as locations of the relevant study. Exclude reviews, unrelated work, affiliations, background, adjectives, title-only locations, and countries inferred from place names. Treat country aliases as the same site. Freeze the opened labels before scoring. This is one reviewer, without independent adjudication.

After the trials, fetch and label the remaining open-topic abstracts separately for an availability audit. Enumerate all eligible two-document pairs and the subset including rank one. These extra reads never enter selection, answers or trial budgets. Distinguish a pool without a pair, a rank-one constraint, a routing miss and a pair opened but unused. Keep unavailable abstracts visible.

Report supported different-country answers out of 36 open questions, unsupported positives on 12 localized questions and overall, missed reachable pairs, shared-site errors, missingness and resource use. Compare D with each baseline by paired wins and losses, family, and routing changes. Treat missing outcomes adversely to D in the sensitivity comparison. Retain all assigned questions. Treat results as descriptive. No promotion decision, tuning, replacement questions or reruns based on forward outcomes.
