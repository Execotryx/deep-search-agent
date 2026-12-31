# Study sites, subjects and measurements in Deep Search 1.0.8

**Revised adaptive D found more eligible pairs than fixed C but supported fewer answers.** Earlier adaptive D0 had the most supported answers and the most unsupported decisions. The differences are small and uncertain. Keep D experimental. The new reader prevented seven errors on old inputs and recovered three missed pairs. On the new D inputs, [comparison against 1.0.7](roles/ablation.csv) found one additional usable pair and two fewer pairs offering an unapproved option.

## Live comparison on unseen questions

Each [new question](../evaluation/web_roles.json) asked whether two primary studies explicitly name different study countries for the requested topic. Three questions per family were geographically open. A fourth required a particular country. Fixed C takes ranks 1 and 2. Earlier adaptive D0 chooses the second paper after reading rank 1. Revised adaptive D can change both. All used the same reader and two charged PubMed opens per question.

| Policy | Supported different / 192 | Eligible opened | Unused | Supported same | Unsupported different | Unsupported same | Unknown / 256 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed C | 5 | 9 | 4 | 3 | 1 | 1 | 246 |
| Earlier adaptive D0 | 6 | 14 | 8 | 2 | 1 | 3 | 244 |
| Revised adaptive D | 4 | 14 | 10 | 3 | 1 | 1 | 247 |

The [locked grades](roles/results.csv) count a supported same-country decision as partial evidence. All unsupported same-country decisions occurred among the 64 local controls. No policy claimed different countries on a local control. All 768 assignments returned packets. Missing outcomes could not reverse the comparisons.

D supported 2.08% of open questions, C 2.60% and D0 3.13%. D gained one answer over C and lost two. The paired difference was −0.52 percentage points, with a descriptive 95% interval from −2.08 to +1.04. D gained none over D0 and lost two, −1.04 points with an interval from −2.60 to 0. [Diagnostics](roles/diagnostics.json) use 10,000 paired resamples of 64 families with seed 183. The identical two error cases for D and C do not imply equal error rates on new topics.

- D gained W886 over C by finding two studies of owl pellets. C alone used the multinational studies on W926. D and D0 selected a report on food delivery app use in place of the second multinational report.
- D0 won W907 with [Portugal](https://pubmed.ncbi.nlm.nih.gov/26379241/) and [Malaysia](https://pubmed.ncbi.nlm.nih.gov/34395099/). D also captured a valid pair but could not connect [Thailand](https://pubmed.ncbi.nlm.nih.gov/38104843/) to the site described later in the abstract.
- C and D0 won W933. D replaced rank 1 with rank 3, then opened a report on complementary cereals with only a background mention of Germany.

## Where the reader and selectors failed

| First failure on 192 open questions | C | D0 | D |
|---|---:|---:|---:|
| No eligible pair in the audited list | 143 | 143 | 143 |
| First paper cannot form an eligible pair | 30 | 30 | 29 |
| Eligible first paper, second misses | 10 | 5 | 6 |
| Eligible pair opened, no supported answer | 4 | 8 | 10 |
| Supported answer | 5 | 6 | 4 |

The [audit](roles/availability.csv) found 49 lists with an eligible pair. In only 14 did both papers of any such pair pass the reader's direct checks. All selectors started on a paper usable in such a pair on ten questions. D captured four of those pairs. Every eligible pair with a complete approved choice led to a supported answer. The bottleneck remained what the reader allowed the model to choose.

D changed the first paper on 41 open questions. It gained possible pairs on W815 and W827 and lost one on W1050. [Keeping rank 1 and applying D's second selector](roles/opportunities.csv) also captured 14 pairs. D exchanged W933 for W815. This is an offline selection check, with no new model answers. Moving the first open brought no net gain in pair capture.

### Ten unused D pairs

All ten were unknown at release. At least one side lacked a valid option before the model selected a country. Optional substitutions rescued none. These explanations are retrospective and did not change the frozen run.

| Question | What prevented use |
|---|---|
| W806 | [Tanzania](https://pubmed.ncbi.nlm.nih.gov/25832816/) switches to a scientific name. [Australia](https://pubmed.ncbi.nlm.nih.gov/29023767/) expresses seasonal habitat use through monthly detections and residency. |
| W807 | [Fossil shark nurseries](https://pubmed.ncbi.nlm.nih.gov/32444686/) are identified across sentences. The Chile and Peru result names the localities and age classes. The nursery interpretation follows. |
| W815 | [Panama](https://pubmed.ncbi.nlm.nih.gov/32266117/) uses American spelling and [Australia](https://pubmed.ncbi.nlm.nih.gov/22325578/) uses an adjective. The word “around” also became a required term. |
| W829 | [Salinity and inundation](https://pubmed.ncbi.nlm.nih.gov/21752428/) express changes in saline lake area. [Egypt](https://pubmed.ncbi.nlm.nih.gov/32778269/) is established by the region described before the objective. |
| W835 | [Shrub cover](https://pubmed.ncbi.nlm.nih.gov/29973403/) is linked to a stable dune state. The reader could not bind the opening region or match the phrasing. The model suggested consolidation. |
| W849 | [Orchidaceae](https://pubmed.ncbi.nlm.nih.gov/36440308/) did not match orchid. In [China](https://pubmed.ncbi.nlm.nih.gov/26555336/) the gradient is named before the measured relationship with elevation. |
| W907 | The Thai province appears first with its country, then by name in the study aim. The reader cannot follow the repeated place across the introduction and aim. |
| W911 | [Costa Rica](https://pubmed.ncbi.nlm.nih.gov/18494334/) reports what squirrels preferred. [India](https://pubmed.ncbi.nlm.nih.gov/38077515/) describes dietary choices. Neither matched the full feeding preference phrase. |
| W926 | [Usage frequency of delivery applications](https://pubmed.ncbi.nlm.nih.gov/42723859/) was accepted as an ordering proxy by the reviewer. The reader lacked “ordering” and the proposed words were unhelpful. |
| W974 | The [India study](https://pubmed.ncbi.nlm.nih.gov/38336419/) locates the households after “in response to”. The context filter cut off the location along with the household adversity clause. |

### Unsupported claims and sensitivity

All arms accepted [Australia on W859](https://pubmed.ncbi.nlm.nih.gov/16032438/) as a site. The phrase describes the disperser's natural range. It does not explicitly locate the feeding trials. All accepted [Canada on W1008](https://pubmed.ncbi.nlm.nih.gov/37040564/). The reader used a recommendation about future research, while the sample was described with a demonym. These decisions could be geographically plausible and still lack the required evidence.

D0 additionally accepted [a bibliometric analysis of soil mapping](https://pubmed.ncbi.nlm.nih.gov/30379273/) as a mapping study on W844, and [calls about examination results](https://pubmed.ncbi.nlm.nih.gov/40814490/) as a study of exam anxiety on W1012. The checks still confuse what a paper discusses with what its authors measure.

The [post-trial sensitivity check](roles/sensitivity.json) leaves the locked key intact. Allowing range and demonym evidence on W859 and W1008 adds one supported different-country answer per arm, reducing unsupported counts to 0, 2 and 0 for C, D0 and D. Requiring closer outcome matches on W835, W926 and W974 removes three D opportunities, giving 4 of 11 instead of 4 of 14. Neither alternative changes the ordering by supported answers.

### Isolating the reader

On the same opened documents the old and new checks respectively offered approved distinct pairs on 5 → 5 C cases, 6 → 6 D0 cases and 3 → 4 D cases. The gain was [W937](https://pubmed.ncbi.nlm.nih.gov/39431355/), where an explicit SETTING line names the study countries. Pairs with two visible options including at least one unapproved option changed from 2 → 2 for C, 6 → 4 for D0 and 4 → 2 for D. These are available options before model selection. There was no second live run on the holdout. Comparing the raw count of seven previous errors with two now cannot isolate the effect of the fix because the questions changed.

The most useful next test is to verify explicit connections between an observation, its study population and its place, including repeated place names and measured paraphrases. Test against closely related but wrong outcomes and preserve source positions. Neither more aggressive first-paper selection nor unrestricted synonym expansion is justified by these results.

## What failed on W561–800

The original [locked results](passage-recall.md) recorded five unused pairs and seven unsupported decisions for revised adaptive D. The reader had already opened both papers on all five misses. The previous adaptive policy had opened the same pairs up to order. The approved answer was unavailable among the options given to the model. On the seven errors the reader offered an unapproved site or subject match and the released decision used it. None depended on the question-only substitution. Changing title ranking alone cannot fix these particular reading decisions.

| Previous miss | What the old reader lost | On identical documents with the new reader |
|---|---|---|
| W565 | The [Saudi article](https://pubmed.ncbi.nlm.nih.gov/41105021/) uses a broader child restraint term. Its title supplies the car-seat wording. | Unknown. A local definition explains the abbreviation but does not establish equivalence to the specific requested device. |
| W574 | [Self-regulation](https://pubmed.ncbi.nlm.nih.gov/26616363/) triggered a rule for policy references. The other [study](https://pubmed.ncbi.nlm.nih.gov/18373992/) separated its setting from the outcome. | Recovered Australia and Canada. |
| W590 | The [Swedish study](https://pubmed.ncbi.nlm.nih.gov/29167653/) had a positive finding after a negative clause. The [Canadian study](https://pubmed.ncbi.nlm.nih.gov/23051005/) located the population by residence. | Recovered Sweden and Canada. |
| W633 | Both [Pakistan](https://pubmed.ncbi.nlm.nih.gov/34512136/) and [Spain](https://pubmed.ncbi.nlm.nih.gov/23359296/) reported the relevant travel distances in kilometres. | Recovered both. |
| W734 | [India](https://pubmed.ncbi.nlm.nih.gov/42975450/) used a locally defined abbreviation. [Canada](https://pubmed.ncbi.nlm.nih.gov/37470464/) reported household air conditioning as prevalence among individuals. | The first study passes. The reader abstains on the second. The old key accepts availability as a proxy for ownership, which is debatable. |

| Unsupported decision | Defect and effect of the change |
|---|---|
| W570, same | [US prevalence](https://pubmed.ncbi.nlm.nih.gov/26042818/) under an objective heading supplied the only explicit country. The heading alone no longer makes this a measured site. |
| W592, same | The [New Zealand reference](https://pubmed.ncbi.nlm.nih.gov/21721961/) identified where a program originated. Its intended effect could previously match a result. The purpose sentence is insufficient. |
| W593, different | [Road quality and livelihood outcomes](https://pubmed.ncbi.nlm.nih.gov/35637778/) were assembled into a claim about access and income. Missing material terms now prevent acceptance. |
| W596, same | [Urban expansion](https://pubmed.ncbi.nlm.nih.gov/36267378/) included roads. It did not meet the rural road constraint. |
| W655, different | [Work location](https://pubmed.ncbi.nlm.nih.gov/42081586/) was treated as evidence about flexible hours. Both options now fail the stricter check, including a valid first study. |
| W712, different | [Background and a parent's birthplace](https://pubmed.ncbi.nlm.nih.gov/42209203/) supplied Australia. The [second sample](https://pubmed.ncbi.nlm.nih.gov/30632911/) was in Sweden and mentioned Australia in a parental-origin comparison. Require the requested country at a study site. |
| W776, same | A [review](https://pubmed.ncbi.nlm.nih.gov/21159135/) was admitted. The [other study](https://pubmed.ncbi.nlm.nih.gov/23144261/) studied health following exposure. Rejecting the review blocks the decision. The other paper still passes individually. |

The [research and challenge](../openspec/changes/add-deep-search-agent/role-evidence.md) records the literature, bisociation, trisociation, a competing LFM wording test and the prospective plan. The implementation shares the evidence checks across all arms, both decision types and final verification. It uses original sentence and local definition offsets. No identifier, country-specific exception, benchmark vocabulary list or extra model call was added. The rules are approximations. An inferred measurement still needs the right entity, and a common word in a clause can be incidental.

## Development checks and cost of stricter evidence

On 19 original D assignments comprising the ten eligible pairs and all other released decisions, the live LFM reader used seven eligible pairs instead of five. It recovered three and lost one. On W689 the [US report](https://pubmed.ncbi.nlm.nih.gov/29776518/) described recreation in background, then measured life jacket use in sailors. The [Australian report](https://pubmed.ncbi.nlm.nih.gov/31847986/) also separated the qualification from its measured population. The stricter reader lost the pair. Both supported same-country decisions survived. All seven unsupported decisions became unknown. These development results do not count as a new trial.

Comparing available choices before decoding or optional wording substitutions across 3,308 previously judged readable question–publication entries showed a real trade-off. Among 673 eligible entries, approved matches fell from 308 to 287, with 19 gained and 40 lost. Entries with any unapproved option fell from 92 to 51, with 42 removed and one introduced. The two counts can overlap. Old keys were kept unchanged, including the [W782 caveat](passage-recall.md). The four older waves combined offered a usable pair on 21 of 46 eligible D openings, previously 22. These are option checks, not live answers.

| Prior wave | Eligible entries | Approved before → after | Any unapproved before → after | D pairs with an approved choice before → after |
|---|---:|---:|---:|---:|
| W169–264 | 127 | 50 → 47 | 10 → 4 | 5 → 5 |
| W265–360 | 113 | 58 → 53 | 13 → 8 | 3 → 3 |
| W361–560, direct PubMed | 219 | 107 → 96 | 19 → 12 | 9 → 6 |
| W561–800 | 214 | 93 → 91 | 50 → 27 | 5 → 7 |

## Protocol, costs and verification

The [prospective protocol](../evaluation/web_roles.md) froze 32 files including the 256 questions, 64 new families, source code and scoring rules at 19:37:05 UTC on 29 December 2026. Discovery began at 19:37:20 UTC. The questions were authored for this comparison and checked against the prior 800 topics. No earlier family label or exact topic was reused. Broad subject areas recur. Neither model pretraining nor every possible semantic overlap can be excluded. The benchmark tests one research question format. It does not establish general deep research performance.

All 256 native web searches restricted to PubMed returned results. The first six unique IDs per question were taken before exclusions. Ten appearances of the 4,519 previously ranked publications were dropped without replacement. There were 1,520 retained appearances of 1,440 unique publications. Of the lists, 243 had six records, 11 had five, one had four and one had three. Search took 607.61 aggregate request seconds with up to three concurrent searches. All policies saw the same results. Snippets supplied no evidence.

Each policy paid for 512 opens. Direct PubMed EFetch returned 760 readable unique abstracts and one metadata-only record during the policy trial. All three opened that record. First captures and failures were shared. The post-trial audit started after the final charged open, covering 524 more topic–publication entries from 515 unique IDs, with two metadata-only entries. Only nonlocalized questions had their remaining candidates audited.

| Policy | LFM calls | Recorded tokens | Median assignment seconds |
|---|---:|---:|---:|
| C | 519 | 323,353 | 1.525 |
| D0 | 520 | 323,875 | 1.336 |
| D | 521 | 324,462 | 1.511 |

All three used local Ollama `lfm2.5-thinking:1.2b-q8_0` (digest prefix `10cad872d371`), temperature zero, seed 183, context 4,096 and output limit 128. The randomized order and shared cache affect observed latency. The timings exclude common discovery and the later audit.

A single reviewer used titles for orientation, independent country highlights, targeted abstract passages and follow-up context in numeric PMID order. A country in a title, demonym, institution, city or background alone was insufficient. Ambiguous sites were left unapproved. Multiple supported countries were allowed within one report, but a comparison needed two publications. The opened key covered 826 entries. The expanded key retained them unchanged and covered 1,350 entries. Both were closed before scoring. A single review can miss evidence or admit a loose proxy. Country agreement cannot establish independent underlying datasets.

### Reproducing the scores

The [research archive](roles/trials.zip) contains the frozen files, original rankings and exclusions, packets, outcomes, both keys, availability audit, options on matched documents and development diagnostics. It omits full abstracts. Check publication IDs and capture hashes before attempting a new source review. Eight import and schema dependencies added for offline replay are identified separately in `replay-dependencies.json`. They were outside the 32-file freeze. The isolated archive reproduced the five scoring and diagnostic files byte for byte in an empty directory. Every one of 768 assignments, 178 observation spans, recorded support offsets and adaptive second choices was checked against the original captures and decisions.

With the project dependencies available, extract the archive into a fresh directory and run these commands in its `frozen` subdirectory. This rewrites derived results in the extracted copy. No network or model is required.

```sh
python -B -m evaluation.web_audit .. --validation
python -B -m evaluation.web_diagnostics ..
```

The trial archive SHA-256 is `98163fcc61bac288c52e6d4fd68941a80a17a4aaf4c38726b50736ba7e8dd63f`. The released reader replaces the trial's adjacent list slice with `itertools.pairwise`. The [parity check](roles/parity.json) found the same site options, locations, subject offsets, wording and conditions on all 4,655 readable development and trial entries and all 768 pair checks with recorded suggestions. No evidence rule, selector or grading criterion changed after the freeze.
