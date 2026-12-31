# Can revised routing support more answers without making unsupported claims?

**Subsequent review.** The tables preserve the original key. On the direct PubMed repeat both adaptive policies used [a narrative review](https://pubmed.ncbi.nlm.nih.gov/42661766/) on W425. Excluding it changes D's supported count from six to five and D0's from five to four, with one unsupported different-country comparison each. See the [follow-up](passage-recall.md) for the investigation and the separate 240-question trial.

**Keep revised adaptive routing experimental.** Version 1.0.6 withheld all three previous errors while retaining all four previously supported different-country answers in the 96-question replay. On 200 unseen questions it produced the most supported answers, with no unsupported comparisons observed. It also left 193 decisions unknown. A direct PubMed repeat gave the same ordering. The small differences are consistent with sampling variation.

## Live results

There were 150 open questions and 50 localized controls. A positive answer needs two qualifying papers explicitly naming different study countries. A same-country decision is a partial answer that can still be wrong. The two error columns and the unknown count cover all 200 questions. A pair is unused when both eligible reports were opened but the reader did not establish the comparison.

| Source and policy | Supported different / 150 | Eligible pairs opened | Unused | Supported same | Unsupported different | Unsupported same | Unknown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Europe PMC · fixed C | 2 | 11 | 9 | 3 | 0 | 2 | 193 |
| Europe PMC · earlier adaptive D0 | 3 | 14 | 11 | 0 | 0 | 0 | 197 |
| Europe PMC · revised adaptive D | **5** | 13 | 8 | 2 | 0 | 0 | 193 |
| PubMed repeat · C | 3 | 14 | 11 | 5 | 0 | 2 | 190 |
| PubMed repeat · D0 | 5 | 19 | 14 | 1 | 0 | 0 | 194 |
| PubMed repeat · D | **6** | 18 | 12 | 2 | 0 | 0 | 192 |

All 600 assignments per run returned a packet. Missing-assignment scoring therefore gives the same contrasts. No policy made a false different-country claim on any of the 50 controls. The **same two fixed-policy errors** occurred on controls in both runs. Network errors led to abstentions. See [first-pass results](binding/results.csv), [repeat results](binding/pubmed/results.csv) and the [outage account](#interruption-and-full-repeat).

### Paired differences

Percentage points for D minus the comparator, with descriptive 95% percentile intervals from 10,000 paired resamples of 50 topic families, seed 183. Wins and losses refer to supported different-country answers.

| Comparison | D wins / losses | Supported difference | Unsupported same difference |
|---|---:|---:|---:|
| First pass vs C | 4 / 1 | +2.00 [−0.67, +4.67] | −1.00 [−2.50, 0] |
| First pass vs D0 | 2 / 0 | +1.33 [0, +3.33] | 0 [0, 0] |
| Repeat vs C | 4 / 1 | +2.00 [−0.67, +4.67] | −1.00 [−2.50, 0] |
| Repeat vs D0 | 2 / 1 | +0.67 [−1.33, +3.33] | 0 [0, 0] |

Every unsupported different-country contrast was zero. Resampling no observed errors always produces zero, so those intervals cannot bound future error risk. The shared reader and common retrieval pool also limit causal interpretation. [Original diagnostics](binding/diagnostics.json) and [repeat diagnostics](binding/pubmed/diagnostics.json) include every interval and the assignment checks.

## Why the last three claims were unsupported

The [previous test](generalization.md#final-forward-comparison) had **one unsupported different-country answer and two unsupported same-country decisions**. The latter were partial answers, but they still asserted agreement. They must be counted as errors. The model proposed either a different or shared country relation on 89 of D's 95 readable pairs. Its output alone offered little protection. The [investigation and plan](../openspec/changes/add-deep-search-agent/evidence-binding.md) record the competing explanations and counterexamples before implementation.

| Case | Evidence in the old capture | Result with the new reader |
|---|---|---|
| W271 · grape harvest dates and temperature | [Portugal](https://pubmed.ncbi.nlm.nih.gov/25344018/) supplied grapevine phenology and calendar dates, but never specified harvest. [Spain](https://pubmed.ncbi.nlm.nih.gov/21909652/) did. All three policies selected ranks 1 and 2. | Withheld the comparison. Only the Spanish report remained usable. |
| W296 · gender pay gap in Canada | The selected [Canada mention](https://pubmed.ncbi.nlm.nih.gov/35995639/) was in the opening motivation. A separate mention named a tax agency. Neither put the sample in Canada under the explicit wording rule. The earlier reader accepted topical background. | Withheld the comparison. D's second open changed from rank 2 to rank 1 because the first text no longer supplied a supported site. |
| W309 · alpine treeline shifts | The [first study](https://pubmed.ncbi.nlm.nih.gov/29080270/) measured a shift. A [second study](https://pubmed.ncbi.nlm.nih.gov/41845197/) analyzed changes in an animal population during a shift. Its location was genuine, but the shift was context. Both adaptive policies made the same error. | Withheld the comparison. Only the first report kept its evidence. |

### Challenge and repair

I used research-investigator with multiple working hypotheses and strong inference. The overlap between policies ruled out routing alone. As [SciFact-Open](https://arxiv.org/abs/2210.13777) illustrates, partial support can be hard to detect when moving to open retrieval. [MultiVerS](https://aclanthology.org/2022.findings-naacl.6/) and [research on geographic extraction](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0244918) motivated checking a place name's role alongside its supporting passages. [CheckList](https://aclanthology.org/2020.acl-main.442/) motivated [invented contrasts](../tests/test_support.py). I challenged three possible shortcuts.

1. **Ask the model to verify the study.** On 10 invented controls and six real abstracts, a yes/no probe accepted eight of nine negatives and seven of seven positives in both label orders. Asking for a free-form outcome sometimes returned a number alone. These probes used a single local model.
2. **Demand all words or an adjacent full match.** An adjacent-sentence prototype recognized only 40 of 267 eligible earlier abstracts. Methods, study sites and results often appeared in different places. The final reader can cite separate sentences. It screens for missing qualifiers, background-only or negated evidence and names of institutions or data sources. Each affirmative comparison records an exact country span and source-relative offsets for the site and subject evidence. These are checkable lexical and structural heuristics. They cannot establish entailment in general.
3. **Preselect two named countries.** On 49 earlier pair-bearing topics with such a title choice, this retrieved 24 eligible pairs versus 21 under the earlier conditional rule with a deterministic title tie-break. It lost two eligible pairs in the earliest group. I kept the conditional second open. Geographic feedback in D now depends on supported first-paper evidence. A country inside a named organization gets no geographic bonus on the second title. No topic IDs, preferred nations, learned thresholds or unopened texts enter the selector.

A permissive adjudicator might count the Canadian data or the habitat paper. I retained the original direct-study rule. Even crediting both same-country calls would leave the earlier supported different-country count unchanged. W271 would benefit all three policies equally under a broader scope.

### Development cost and counterevidence

On [the replay](binding/development.csv) of W265–360, the four previously supported different-country answers remained supported. Seven second choices changed after including the separate [W284 recovery](binding/recovery.csv). One new W284 choice had no local abstract because the prior audit did not inspect unopened localized controls. I preserved the cache miss, fetched that one [study](https://pubmed.ncbi.nlm.nih.gov/31766554/) and repeated W284 separately. It remained unknown. The 96 completed comparisons contained four supported positives, one supported same-country decision and 91 unknowns. The model made 191 calls including the incomplete attempt. This is seen data.

There was a real recall cost on earlier material. Across 587 candidate entries in the 98 earlier open pools with at least one eligible pair, the previous passage checks recognized eligible sites on 149 of 267 qualifying entries and offered unsupported candidates on 15. The revised checks recognized 115 and offered nine unsupported candidates. The number of pools with a pair passing both site checks fell from 51 to 35. This is an upper bound before selection and model choice. Those numbers argue against inferring a general improvement from eliminating three replay errors.

To isolate the effect of the reader, I held both the selected documents and model replies fixed across [576 old assignments](binding/held-fixed.csv). The new checks withheld all ten unsupported different-country claims and nine of ten unsupported same-country claims. They also withheld three of 18 supported different-country claims (W171, W198, W245) and one of six supported same-country claims (W216). All other decisions stayed unchanged. D0 on W284 still accepted [Japan's national broadcaster](https://pubmed.ncbi.nlm.nih.gov/40871740/) as a study site. A rule can catch named agencies and still mistake possession for geography. These are repeated decisions across policies and two waves, so the counts are not independent.

## How the new comparison was run

The [protocol](../evaluation/web_binding.md) and [200 questions](../evaluation/web_binding.json) were frozen before the first search. Each question asks whether two original research abstracts on a topic explicitly name different study countries. There were 50 new families, each containing three geographically open topics and one localized control. For example, a family covered the accumulation rate of beach litter, cigarette butts on urban beaches, plastic on recreational beaches and litter on beaches in Greece. This tests a specific research task. Neither unrelated research tasks nor the model's training exposure were tested.

- I issued 200 native web searches restricted to PubMed, once per topic with three requests at a time. All succeeded. Removing four previously seen entries without replacement left 1,171 ranked records, 1,130 unique PMIDs, none among the 2,071 earlier publications. Sixteen result lists had fewer than six papers. Provider times totaled 502.9 seconds across concurrent searches.
- I randomized policy order by question using seed 183. Each policy saw the same ranked titles with a budget of one search and two opens. The first request for a paper fetched an exact PMID from Europe PMC. Reuse within this wave avoided repeated downloads while every open was charged. No unopened text entered the runs. Fixed C took ranks 1 and 2. Earlier adaptive D0 took rank 1 and used the 1.0.2 second selector. Revised adaptive D could change both choices. **All three used the same revised reader.** The comparison estimates selection differences under this reader.
- Ollama ran `lfm2.5-thinking:1.2b-q8_0` at temperature 0 with seed 183, context 4,096 and a 128-token cap. C ignored the title suggestion. The [archive](binding/trials.zip) records the full model digest, 27 frozen inputs, assignments, rankings, timing and source hashes. Raw abstracts are omitted.
- I reviewed topic and PMID together, with country-name highlights and targeted passage checks, before inspecting policy results. Papers without an explicit country were ineligible. The key requires primary research on all material constraints and a stated study location. It allows paraphrase and model estimates. City names, demonyms and affiliations cannot supply missing countries. I froze the opened key before adding the post-trial availability labels. This was a single review and place-name screening can miss aliases. It is independent of the decision fields, with no second adjudicator.

### Interruption and full repeat

At the first outage, Europe PMC returned HTTP 503 even on the service endpoint. I paused after 243 assignments, then again after 282 when the endpoint failed a second time. The original process finished after two successful checks a minute apart. All failures remained charged. The first pass had 551 unique opens, including 460 readable abstracts, 82 HTTP errors, four timeouts, two other URL errors and three records without abstract text. Pausing may have affected the requests in progress. Failed records can affect all three selectors and diminish the measured number of available pairs.

Before inspecting outcomes, I recorded a separate repeat at 15:27:49 UTC with [a direct PubMed adapter](../evaluation/web_pubmed.py). The [NCBI request guidance](https://www.ncbi.nlm.nih.gov/home/about/policies/) informed its request spacing. It opened the exact PMID, validated a single matching citation and extracted only abstract sections. The repeat used new live opens, a new cache, all 600 original assignments and a separate audit. Of 590 unique opens, 586 were readable. Three contained no abstract and one failed the single-article check. It shared the first pass's frozen search, policy code, model, budgets and order. Both runs used the same eligibility criteria. I reused a judgment for the same topic and paper only when the text matched after normalizing capitalization, punctuation and whitespace and the country labels appeared literally. I reviewed differing passages separately. Neither run saw keys, decisions or captures from the other. The new adapter is a response to an incident, outside the original plan. The two runs are correlated and represent **200 unique questions**.

The source comparison exposed an ingestion bug. A broad markup expression removed everything from a less-than sign to the next greater-than sign. I independently refetched two records and reproduced both stored hashes with the old parser. The lost spans of 404 and 565 characters included [the district in Nepal](https://pubmed.ncbi.nlm.nih.gov/34985305/) and [the measured site in southwest China](https://pubmed.ncbi.nlm.nih.gov/36904694/). The [parser tests](../tests/test_pubmed.py) cover numeric comparisons with and without spaces, markup and entities. The repaired Europe PMC adapter recovered both sites on those two captures. This change followed the frozen runs. It did not alter the labels, scores or shipped reader.

## Where opportunities were lost

The independent availability review covered all 897 entries on the 150 open topics. After the runs I checked an additional 451 unique PMIDs for the first pass and 421 for the repeat. A blocked record cannot contribute a verified pair. A pool with no observed pair can still have relevant work outside the first six records.

| Stage of D | [First pass](binding/opportunities.csv) | [Repeat](binding/pubmed/opportunities.csv) |
|---|---:|---:|
| Open questions | 150 | 150 |
| An eligible pair anywhere in the results | 41 | 48 |
| An eligible pair including rank one | 21 | 29 |
| An eligible pair including D's first choice | 22 | 31 |
| Opened with first choice locked to rank one, offline estimate | 13 | 17 |
| Actually opened an eligible pair | 13 | 18 |
| Released a supported different-country comparison | 5 | 6 |

On the repeat, D lost 102 questions to limited availability, 17 to its first choice, 13 to its second and 12 after opening an eligible pair. The corresponding first-pass counts were 109, 19, 9 and 8. The audit lists [all first-pass pairs](binding/availability.csv) and [all repeat pairs](binding/pubmed/availability.csv). Locking the first choice reuses C's first paper and recorded model suggestion in D's second selector. This only estimates retrieval.

- **First choice.** D changed the first open on 34 of 150 open questions. On the first pass that made one additional pair reachable (W377) and lost none. On the repeat it made W377, W427 and W511 reachable while losing W433. Only W377 led to a new supported answer, using [Pakistan](https://pubmed.ncbi.nlm.nih.gov/33686362/) and [Indonesia](https://pubmed.ncbi.nlm.nih.gov/36698571/). D also beat both alternatives on W467, where they opened eligible pairs but could not use the first paper.
- **Second choice.** D0 opened one more eligible pair than D on both runs. On W421 in the repeat, D gave more weight to the proximity of a place name to flood terminology than to the housing constraint. It selected [flood hazards](https://pubmed.ncbi.nlm.nih.gov/31136697/) over [housing prices](https://pubmed.ncbi.nlm.nih.gov/30196214/). On W490, C used the [Philippines study](https://pubmed.ncbi.nlm.nih.gov/21515117/). The adaptive policies chose a tied [Tanzanian trial](https://pubmed.ncbi.nlm.nih.gov/33241924/) where enrollment was stated in a separate sentence and the reader failed to recognize it as sampling.
- **Using an opened pair.** Every missed eligible pair for D had at least one paper rejected by the reader's checks. On the repeat, eight of 12 misses involved missing literal subject terms (W362, W383, W419, W427, W451, W501, W502, W546). Examples include income for earnings and an acronym for small enterprises. Four others failed the passage checks (W490, W509, W511, W554). Examples include splitting a sentence at “St.” in a [town name](https://pubmed.ncbi.nlm.nih.gov/25551522/) and discarding an early [mapping result](https://pubmed.ncbi.nlm.nih.gov/36904694/) when a later sentence contained a stronger research cue. The model might still have failed without the checks.
- **Residual false claims.** On W488 the [first paper](https://pubmed.ncbi.nlm.nih.gov/2312218/) described lake ice as background and the [second](https://pubmed.ncbi.nlm.nih.gov/36851521/) as a sampling condition. Neither established an investigation of ice cover. On W504 a [New Zealand survey](https://pubmed.ncbi.nlm.nih.gov/40111413/) studied rescue organizations. Free-roaming cats appeared in its recommendations. C asserted same-country agreement on both pairs. Both adaptive policies avoided those second papers. These counterexamples expose a remaining weakness in the shared reader.

### A check on the trade-off

After scoring, I compared candidate sites from the archived 1.0.5 and current readers on every open-topic entry, before model choice. In the [first pass](binding/site-checks.csv), the number of entries offering an ineligible candidate fell from 32 to 16 while recognition of eligible sites fell from 75 to 69 of 149. In the [repeat](binding/pubmed/site-checks.csv), the corresponding changes were 35 to 16 and 88 to 81 of 170. The number of topics on which two eligible sites survived rose from 12 to 15 and from 16 to 17 respectively. These are offline candidate checks, separate from final claims.

The key accepts studies of actual household biogas use as evidence on adoption and studies of small and medium enterprises for small businesses. A stricter interpretation of the [stove study](https://pubmed.ncbi.nlm.nih.gov/27785914/) on W465 would remove a supported answer from all three policies and add an unsupported one to each. Excluding the mixed enterprise sizes in W377 would cost D one additional answer. The recorded labels remain unchanged. I did not tune on these cases.

For a future test, the clearest priority is evaluating whether the reported measurement addresses the requested outcome, including paraphrases and abbreviations, separately from detecting its location. Compare that change on fixed passages before further first-title changes. Any new policy comparison needs new questions.

## Cost and reproduction

Each row covers 200 charged searches and 400 charged opens. One live discovery request was shared by all policies for a given question. Search time is excluded from the median. The order was randomized, repeated opens were cached, the first pass was paused twice and the two processes overlapped. These medians describe observed runs and cannot establish a speed advantage.

| Source | Policy | Decisions with an unavailable open | Model calls | Tokens | Median seconds |
|---|---|---:|---:|---:|---:|
| Europe PMC | C | 47 | 307 | 198,334 | 1.453 |
| Europe PMC | D0 | 47 | 307 | 198,060 | 1.127 |
| Europe PMC | D | 47 | 308 | 197,083 | 1.334 |
| PubMed | C | 3 | 393 | 254,302 | 1.655 |
| PubMed | D0 | 4 | 392 | 254,331 | 1.347 |
| PubMed | D | 4 | 393 | 254,292 | 1.582 |

The [first-pass archive](binding/trials.zip) contains 600 assignments plus 97 development attempts. The [repeat archive](binding/pubmed/trials.zip) contains the 600 assigned repeats and the adapter. I checked all 1,200 live assignments and 306 observation spans against the captured texts, plus 35 spans in development. Each decision asserting a country relationship has both site and subject offsets. An unconfirmed mention keeps only its exact location and an explicit warning.

From the repository root, the following commands regenerate the scores and availability tables from the archived packets, rankings and review keys. Use fresh output directories. Rechecking the passage text itself requires the separate original captures, which remain outside the archives.

```powershell
uv run --offline python -m zipfile -e docs/binding/trials.zip .deep-search/check-binding
uv run --offline python -m zipfile -e docs/binding/pubmed/trials.zip .deep-search/check-pubmed
foreach ($run in @(".deep-search/check-binding", ".deep-search/check-pubmed")) {
    uv run --offline python -m evaluation.web_audit $run --validation
    uv run --offline python -m evaluation.web_diagnostics $run
}
```

Both archives reproduced the five scored outputs byte for byte. The frozen copies contain the original Europe PMC parser. The runtime files in the packaged agent match both frozen versions.
