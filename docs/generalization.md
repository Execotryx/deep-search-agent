# Generalization of adaptive routing · 29 December 2026

**The three earlier errors no longer pass on replay. The final live test still produced unsupported claims.** On 96 fresh questions, revised adaptive routing opened seven usable pairs and supported four answers. Fixed routing opened five and supported two. Earlier adaptive routing opened six and supported one. All policies made at least one unsupported different-country claim. Revised adaptive also made two unsupported same-country claims. Evidence for a general advantage remains inconclusive.

[Final comparison](#final-forward-comparison) · [First comparison](#first-forward-comparison) · [Reproduction](#reproduce-the-scores-offline) · [Fix plan](../openspec/changes/add-deep-search-agent/routing-repair.md)

## What caused the earlier failure

The earlier [40-question test](routing-validation.md) contained ten open topics with a qualifying pair, but only four pairs were reachable while rank one was mandatory. Among 30 open questions the revised selector found none. The three unsupported different-country answers had a second cause. The reader had located genuine country strings but treated partial vocabulary overlap as evidence of the whole research claim.

| Previous error | Why the original reader released it | Development replay on the old ranking |
|---|---|---|
| W137 · acoustic monitoring of bats in urban parks | [Birds in parks](https://pubmed.ncbi.nlm.nih.gov/37127732/) and [bats in other settings](https://pubmed.ncbi.nlm.nih.gov/42866263/) each supplied only part of the question. | Abstained. |
| W162 · dust storms from station records | [Weather inputs](https://pubmed.ncbi.nlm.nih.gov/31978777/) passed a method check that missed “from”. Distance to a country and feedback from the first text displaced a qualifying title. | Opened 1 and 3. The [China](https://pubmed.ncbi.nlm.nih.gov/15859404/) and [Mongolia](https://pubmed.ncbi.nlm.nih.gov/36745629/) studies supplied an eligible pair. |
| W163 · Saharan dust transport measured with lidar | The [experiment name](https://pubmed.ncbi.nlm.nih.gov/29714234/) supplied keywords without explicit evidence for the requested process. This is a borderline reading. | Abstained. |

The [OpenSpec plan and research-investigator challenge](../openspec/changes/add-deep-search-agent/routing-repair.md) record the rival predictions and primary references. [HANS](https://aclanthology.org/P19-1334/) informed tests that preserve words while changing the subject. [SciFact](https://aclanthology.org/2020.emnlp-main.609/) and [Evidence Inference](https://aclanthology.org/2020.bionlp-1.13/) informed the separation of retrieval, scope and evidence use. [Selective QA](https://aclanthology.org/2020.acl-main.503/) motivated reporting abstentions alongside errors. None of these papers validates this project's ranking rule.

The challenge ruled out a ranking-only explanation. The prior adaptive baseline made the same two errors on W137 and W163. All 40 first abstracts and selection suggestions matched across policies. The two adaptive selectors differed on only three second opens. On W162, removing either distance or feedback in isolation still picked rank 5. Removing both selected rank 3. These tests establish a failure mechanism on that ranking, with little evidence for a general change of weights.

## Changes and development checks

The new selector can replace the first result using only public titles, retaining search order when there is no clear reason to move. For the second open it distinguishes complete phrases, single new countries and multi-term support. It limits feedback from the first article to relevant material on otherwise tied unnamed candidates. The shared reader checks topic components in each inspected abstract, masks project-name shortcuts, retains exact country spans and returns partial answers for missing evidence. The [invented contrasts](../tests/test_scope.py) use unrelated subjects. No benchmark ID, per-topic exception, answer label or unopened abstract enters a decision.

On the [106 previous open questions](generalization/development.csv) a fresh local model run with saved rankings and captures found 23 eligible pairs, used 17 and made zero unsupported different-country or same-country claims. The eligible first-open count rose from 27 to 30 with no losses. W17, W62 and W74 remained supported. Six eligible pairs were unused (W14, W29, W49, W57, W90 and W126). The previous versions had supported 19 answers in aggregate. Movement toward abstention has a cost. This was development work, excluded from every live comparison.

## First forward comparison

[Protocol](../evaluation/web_generalization.md) · [Questions](../evaluation/web_generalization.json) · [Trials](generalization/results.csv) · [Availability](generalization/availability.csv) · [First-open effects](generalization/opportunities.csv) · [Diagnostics](generalization/diagnostics.json) · [Archive](generalization/trials.zip)

W169–264 used the first frozen repair. “Supported” means a valid different-country answer on an open question. “Unknown” counts only decisions without a country relation. A same-country conclusion is a separate partial answer. Error counts include all 96 questions.

| Policy | Eligible opened | Supported / 72 | Unused eligible | Wrong different | Wrong same / same answers | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| Fixed C | 6 | 3 | 3 | 1 | 2 / 4 | 88 |
| Earlier adaptive D0 | 8 | 4 | 4 | 3 | 1 / 1 | 88 |
| Revised adaptive D | 11 | 4 | 7 | 2 | 2 / 2 | 88 |

Thirty of 72 open questions had an eligible pair in the retained pool. Sixteen had one involving rank one. D changed its first selection on 11 open questions, gaining five reachable pairs (W173, W213, W225, W241, W257) and losing W171. Of 20 reachable after its actual first open, D retrieved 11. Nine second choices failed, and seven more eligible pairs were lost in verification. With rank one locked, D's ordering applied to C's saved first abstract and selection suggestion retrieved seven pairs. The four additional captures yielded two supported answers (W173, W257) and two unused pairs (W225, W241). The locked calculation diagnoses retrieval only.

D gained W173, W257 and W263 relative to C, and lost W171 and W194. Against D0 it gained W173, W177 and W257 and lost W189, W198 and W245. Paired supported-answer differences in percentage points were +1.39 [−4.17, +6.94] versus C and 0 [−6.94, +6.94] versus D0. Unsupported different-country differences were +1.04 [0, +3.12] and −1.04 [−3.12, 0]. All policies had zero false different-country claims on 24 localized controls. This does not erase same-country errors.

### Why the first repair still failed

- **Country role.** On W194 the [working hours study](https://pubmed.ncbi.nlm.nih.gov/38281025/) mentioned a country in background and a longitudinal study name. D and D0 credited the dataset as a site. The protocol required an explicit population or site statement in the abstract. A more permissive rule would credit both policies.
- **Lost qualifiers.** On W258 all three treated farmers as sufficient evidence for smallholders. The [paper title](https://pubmed.ncbi.nlm.nih.gov/32595234/) included the modifier, but the abstract did not. D0 also accepted [unspecified farm size](https://pubmed.ncbi.nlm.nih.gov/25156252/) on W171.
- **Secondary and incidental material.** D treated a [medical case setting](https://pubmed.ncbi.nlm.nih.gov/34334302/) as a study of plantations on W220 and a [historical overview](https://pubmed.ncbi.nlm.nih.gov/16317438/) as original farm research on W256. C and D0 also made the W256 error. C used a [literature analysis](https://pubmed.ncbi.nlm.nih.gov/36421971/) on W260.
- **False abstentions.** D missed supported paraphrases such as consumption for demand (W187), participation for behaviour (W189), modules for panels (W197), seasonal variation for variability (W217) and elders for older adults (W225). The reader also rejected location wording on W197, W218, W225 and W241. A case may have several blockers.

### Separate acceptance correction

After archiving W169–264, I changed only the release checks. Short constrained phrases now need their modifiers. A named data source cannot supply the site by itself. Secondary accounts are screened in the title and abstract. Requiring specific empirical verbs rejected valid research across domains, so I dropped that condition. The selectors, prompts and grading rules remain the same.

The [changed decisions](generalization/acceptance.csv) apply the new checks to the original stored answers without new inference. Twelve decisions became unknown, including ten unsupported decisions and two supported answers (C on W171 and D0 on W198). The W220 setting error remained. This retrospective diagnostic does not replace the live scores. A second forward test follows.

## Final forward comparison

[Protocol](../evaluation/web_release.md) · [Questions](../evaluation/web_release.json) · [Corrected trial table](generalization/release/corrected/results.csv) · [Availability](generalization/release/availability.csv) · [First-open effects](generalization/release/opportunities.csv) · [Diagnostics](generalization/release/corrected/diagnostics.json) · [First-pass archive](generalization/release/trials.zip)

W265–360 tested the revised release check across 24 further families. The first comparison and this one used different questions and verifiers. Comparing raw error rates across the two cannot isolate the effect of that change.

| Policy | Eligible opened | Supported / 72 | Unused eligible | Wrong different | Wrong same / same answers | Unknown |
|---|---:|---:|---:|---:|---:|---:|
| Fixed C | 5 | 2 | 3 | 1 | 1 / 3 | 90 |
| Earlier adaptive D0 | 6 | 1 | 5 | 2 | 2 / 3 | 90 |
| Revised adaptive D | 7 | 4 | 3 | 1 | 2 / 3 | 88 |

Of 72 open questions, **52 had no eligible pair in the retained search results**. Ten of the remaining 20 were reachable from rank one. D changed the first open on 12 open questions. It gained two opportunities and lost none. Among its 12 reachable questions, D missed the second selection on five (W266, W298, W318, W349, W351). Of seven eligible pairs opened, it used four. The locked-first diagnostic would have retrieved six. Replacing the first choice helped on W302, where the [German](https://pubmed.ncbi.nlm.nih.gov/29177128/) and [US](https://pubmed.ncbi.nlm.nih.gov/42607636/) playground studies matched the question. On W349, a better first choice still left the second open unresolved.

D gained W270, W302 and W338 against C and lost W314. Against D0 it gained W302, W337 and W338 with no losses. Two wins against D0 came from the same family, nest boxes. D and C each made one unsupported different-country claim, on the same question. D0 also made one on a localized control (W328). D and C made none on the 24 localized controls.

| Paired difference, percentage points | Supported / open | Unsupported different / all |
|---|---:|---:|
| D minus C | +2.78 [−2.78, +8.33] | 0 [0, 0] |
| D minus D0 | +4.17 [0, +11.11] | −1.04 [−3.12, 0] |

Intervals use 10,000 paired resamples of 24 entire families with seed 183. The zero-width interval reflects identical observed errors in the two arms. It says nothing about equality on future questions. There were no missing assignments. Adverse treatment of missing outcomes leaves both waves' differences unchanged. [Per-family comparisons](generalization/release/corrected/scores.json) include ties and all controls.

### Remaining failures

| Cases | What the trace shows |
|---|---|
| W271 · all three made a false different-country claim | The [Portuguese abstract](https://pubmed.ncbi.nlm.nih.gov/25344018/) reports dates for growth stages and temperature. It does not establish harvest dates. Two of three tokens could still satisfy a longer phrase. The [Spanish paper](https://pubmed.ncbi.nlm.nih.gov/21909652/) did measure harvest dates. |
| W296 and W309 · D made two unsupported same-country claims | [Canada](https://pubmed.ncbi.nlm.nih.gov/35995639/) occurred in introductory context and a tax agency name. The [pika study](https://pubmed.ncbi.nlm.nih.gov/41845197/) concerned an animal's response to an upward treeline shift. I did not credit it as direct measurement of the shift. D0 also made the W309 error. |
| W314, W325 and W331 · D opened usable pairs and abstained | The reader did not link resort staff with hotel employees, farming with farmers, or water pricing with tariffs and affordability. These are judgment calls. All three results are retained as missed use in the review key. |
| Other policies | C's false shared-site result on W352 came from a [background country](https://pubmed.ncbi.nlm.nih.gov/43017282/). D0 used a [national broadcaster](https://pubmed.ncbi.nlm.nih.gov/40871740/) on W284 and credited the [Philippines](https://pubmed.ncbi.nlm.nih.gov/26894553/) in a multinational report for a question limited to Zanzibar (W328). |

Sensitivity to the reviewer matters. Accepting W271 as a broad phenology question adds one success and removes one false different-country claim for **each** policy. Accepting W309 as a treeline study would remove one same-country error from both adaptive policies. Neither change would alter the relative supported-answer counts. The original key remains in force.

**Scorer correction.** The independent evaluator initially treated Turkey and Türkiye as distinct. The two names occurred on the localized W316 control for D0 and D. After the first pass I normalized those aliases and Republic of Ireland/Ireland in the offline scorer and added tests. Only the retrieval and missed-use flags on those two rows changed. No policy decisions, keys, open-question results, availability tables or error counts changed. The [original table](generalization/release/results.csv), [original diagnostics](generalization/release/diagnostics.json) and first-pass archives remain intact. The table above uses the corrected data.

## Design, cost and verification

- The project had never used these topics or ranked publications before the respective freezes. There were 96 public searches per test, each with up to six titles from PubMed. The second test also excluded all first-test publications. Unseen here describes the project history. Pretraining exposure is unknown. Related disciplines and repeated records within a wave can reduce effective sample size.
- Each question asked whether two primary research abstracts on a topic explicitly named different study countries. One of every four topics was geographically constrained. Each policy received the same ranking, one query and two opens. C used ranks 1 and 2. D0 used rank 1 and the 1.0.2 ordering. D could also change the first open. D0 is the long-standing baseline. The 1.0.4 failure was diagnosed separately on its earlier rankings.
- All arms used Ollama 0.40.26 with `lfm2.5-thinking:1.2b-q8_0`, identical prompts within each comparison, temperature zero, seed 183, 4,096 context and 128 output tokens per call. C ignored the model's suggestion. The [search adapter](../evaluation/web_search.mjs) retained titles and PMIDs without snippets. Only a selected PMID triggered a Europe PMC request. Each first capture was reused within its wave. The policy still paid for each open. Missing abstracts suppressed inference where necessary. The host's internal query accounting is opaque.
- Both sets had 288 assignments and 576 charged opens. The first had 564 ranked entries from 545 publications, one prior paper excluded and 285 unique trial lookups (284 abstracts). The second had 567 from 543, two prior papers excluded and 288 unique trial lookups (286 abstracts). All 192 searches completed. Short rankings were retained without backfill. Summed search time was 242.02 and 221.75 seconds respectively, with up to three concurrent requests.
- One reviewer used numeric PMID order, title and abstract context with country-name highlights and targeted passage checks. No rank, policy, verdict or score was in the review view. Records without a detected country were treated as having none. This method can miss aliases and may misread ambiguous topics. No independent adjudication was available. Opened labels were saved before scoring. The separate post-trial audits obtained 201 and 200 further abstracts covering 203 and 202 question–paper combinations. These audit results were never inputs to selection.
- I checked assignments, ranking and public input digests, source hashes, budget records and the exact positions of 137 and 138 cited spans. Both original archives reproduced the associated tables and summary files on extraction before the scorer correction. I reran the offline analysis after the correction and compared every row. The new reader also preserved all 106 previous development decisions when applied to the saved model outputs. Replays and audits are excluded from the live inference totals.

| Test | Arm | Model calls | Model tokens | Median trial seconds |
|---|---|---:|---:|---:|
| First | C | 190 | 122,347 | 1.351 |
| First | D0 | 190 | 122,749 | 1.263 |
| First | D | 190 | 122,887 | 1.300 |
| Final | C | 189 | 119,972 | 1.330 |
| Final | D0 | 190 | 121,353 | 1.264 |
| Final | D | 190 | 122,373 | 1.341 |

Trial time excludes shared web search. Order was randomized within each question. Shared lookups and model caching limit timing comparisons.

### Reproduce the scores offline

Extract each archive into a fresh directory. These commands use the current offline scorer, including the alias correction. They do not run inference, fetch sources or change the preserved archives.

```powershell
uv run --offline python -m zipfile -e docs/generalization/trials.zip .deep-search/check-first
uv run --offline python -m zipfile -e docs/generalization/release/trials.zip .deep-search/check-final
foreach ($dir in ".deep-search/check-first", ".deep-search/check-final") {
    uv run --offline python -m evaluation.web_audit $dir --validation
    uv run --offline python -m evaluation.web_diagnostics $dir
}
```

The archives include frozen code, assignments, rankings, keys, stored locked-first choices, model decisions and evidence packets. Raw abstracts and transcripts are omitted. The saved inputs support rescoring. Re-running selection from the full texts depends on acquiring the same source versions.

## Decision

Keep this selector experimental. It found more usable pairs in both new tests, but a handful of family-specific wins does not establish a reliable advantage. The next change worth testing is to require a quoted passage for each requested variable and its relation to the study site, with separate review of ambiguous paraphrases. Preserve the query and open budgets and measure both unsupported answers and lost coverage. Neither forward set is unseen any longer.
