# Fix plan for study-country comparison · 29 December 2026

## Diagnosis and external evidence

The three errors had extractable country strings. The common reader let a few words stand for the requested relation. In W137 [birds in parks](https://pubmed.ncbi.nlm.nih.gov/37127732/) and [bats across urban and rural sites](https://pubmed.ncbi.nlm.nih.gov/42866263/) failed different parts of the question. In W162 [meteorological inputs](https://pubmed.ncbi.nlm.nih.gov/31978777/) did not establish the requested station records. In W163 the [name of a dust experiment](https://pubmed.ncbi.nlm.nih.gov/29714234/) supplied related terms without establishing an analysis of transport. The mask for mandatory methods missed “from”. An unrelated two-word topic could pass with zero hits.

[HANS](https://aclanthology.org/P19-1334/) motivates counterexamples that preserve vocabulary while changing what was studied. [SciFact](https://aclanthology.org/2020.emnlp-main.609/) separates retrieval from deciding whether an abstract supports a claim and identifying the supporting text. [Evidence Inference](https://aclanthology.org/2020.bionlp-1.13/) illustrates testing a specific outcome against evidence. [FActScore](https://aclanthology.org/2023.emnlp-main.741/) motivates checking separate assertions. [BEIR](https://arxiv.org/abs/2104.08663) motivates a lexical baseline and evaluation across domains. [Selective QA](https://aclanthology.org/2020.acl-main.503/) motivates reporting both risk and answer coverage under distribution shift. These studies use different tasks. They do not establish that a particular distance rule or a language model can verify this project's geographic answers.

## Challenge with research-investigator

Used multiple working hypotheses and strong inference in one context. Predictions preceded intervention. Observations use the [previous trial archive](../../../docs/routing/trials.zip) and synthetic controls.

| Rival and prediction | Discriminating result | Limitation |
|---|---|---|
| Ranking alone causes wrong positives. Changing ranker should remove them. | D0 also gave the identical unsupported W137 and W163 pairs. All six D passages passed both scope gates. The original reader kept accepting synthetic records when frogs changed to beetles or gauges changed to models. | All policies shared a reader. Selection still determines exposure. |
| Model instability or different documents explain policy differences. | The 40 first text hashes and model suggestions agreed across policies per question. D and D0 made only three different decisions. | One model and seed cannot estimate variance across models. |
| The first open is a binding constraint. | In the three earlier sets 22, 16 and 10 open questions had a pair anywhere. Only 14, 9 and 4 had one with rank one. Better second selection cannot recover the rest. | An oracle ceiling cannot predict a real selector's success. |
| Proximity alone caused W162. Removing it should recover Mongolia. | Removing distance alone still chose rank 5, as did removing feedback alone. Removing both chose eligible rank 3. Across the final 30 open questions those variants captured 0, 0 and 1 pair. | This one change cannot establish a universal ordering. Among reachable topics in the last wave, 5 of 11 named alternatives were eligible against 2 of 9 unnamed. Keep country cues conditional. |
| Ambiguous labels explain the deficit. | Crediting W163 would add one success to both adaptive selectors. A permissive reading of W162 could erase the deficit, but the abstract does not specify the requested stations. | Single-reviewer uncertainty remains. Freeze the next key before examining outcomes. |

## Implementation and evaluation order

1. Separate a topic into required subject, setting, method and conjunction clauses. Verify them independently in each inspected text before accepting either a shared or a different-country answer. Keep the original span and provenance checks. Skip unsupported cases with a reason. Test meaning-changing substitutions and valid controls without benchmark special cases.
2. Give the revised policy a title-only first choice and a second choice conditioned on the first abstract. Reward relevant, unambiguous sites. Prevent weak vocabulary feedback and distant mentions from overriding stronger scope. Preserve C and the earlier D0 selector. All three share the final verifier.
3. Replay old cases as development data. Check positive retention, selective abstention and the prior failures. Inspect sensitivity to fixing rank one. Keep this diagnostic separate from the three live policies.
4. Freeze 96 fresh topics across 24 families, source hashes, model, assignments and analysis before search. Use a single public search per question and two charged opens per arm. Record every attempt. Separately audit availability across the open-topic pool. Report supported and unsupported answers, missed retrieval, missed use, family effects, missingness, model and lookup cost. Stop tuning before search. Treat evidence as exploratory.
