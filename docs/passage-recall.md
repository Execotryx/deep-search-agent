# Where the study-country reader lost evidence

**The repair recovered six of the previous 12 misses. The gain did not carry over to the new questions.** On 240 new questions, both adaptive policies used five of ten eligible pairs. Revised adaptive made seven unsupported comparisons, including four same-country decisions. Earlier adaptive made four. I would keep the revision experimental. The [matched-reader check](passages/ablation.csv) found the previous reader would have offered a valid pair on the same five revised-adaptive cases.

## Frozen live comparison

Of the [240 questions](../evaluation/web_passages.json), 180 allowed different countries and 60 required a specific country. The common question asks whether two primary research abstracts explicitly give different study countries for the requested topic. A supported same-country decision is partial. Any decision requires direct evidence of both study sites and the requested work. Unknown means no comparison was issued. All 720 assignments returned packets.

| Policy | Supported different / 180 | Eligible opened | Unused | Supported same | Unsupported different | Unsupported same | Unknown / 240 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed C | 1 | 5 | 4 | 2 | 2 | 3 | 232 |
| Earlier adaptive D0 | 5 | 10 | 5 | 2 | 2 | 2 | 229 |
| Revised adaptive D | 5 | 10 | 5 | 2 | 3 | 4 | 226 |

These are the [locked scores](passages/results.csv). My review missed explicit radon exhalation results in the [Argentinian study](https://pubmed.ncbi.nlm.nih.gov/36103787/) on W782. Its abstract discusses both emanation and measured exhalation from rocks including granite. The [separate correction](passages/sensitivity.json) gives **fixed C two supported answers from six eligible pairs, one unsupported different and three unsupported same**. Neither adaptive arm changes. The pair was already available elsewhere in this ranking. The original keys and all scores above remain unchanged.

- D beat C on four open questions and lost none under locked grading. The paired difference was +2.22 percentage points with a descriptive 95% interval of +0.56 to +4.44. Correcting W782 gives +1.67 points with an interval of 0 to +3.89. There were no missing outcomes to reverse in the adverse analysis.
- D beat D0 on W579 by bypassing a review and choosing studies in [Lithuania](https://pubmed.ncbi.nlm.nih.gov/32768765/) and [Denmark](https://pubmed.ncbi.nlm.nih.gov/34186315/). D0 beat D on W578 by retaining the [Austrian study](https://pubmed.ncbi.nlm.nih.gov/28651557/) and selecting a [Polish study](https://pubmed.ncbi.nlm.nih.gov/39528217/). Both disagreements belong to the same family. The family bootstrap returns zero for both endpoints. It gives no evidence of general equivalence.
- D made one unsupported different-country claim on 60 localized controls. Both other policies made zero. D also made three unsupported same-country decisions on localized controls, D0 one and C two. [Diagnostics](passages/diagnostics.json) include paired error intervals, adverse scores and costs.

### How opportunities were lost

The [audit](passages/availability.csv) found an eligible different-country pair in only **36 of 180** open rankings. The other 144 include unavailable abstracts. This measures the searched lists under the review rule, with no inference about the rest of the literature.

| Stage of first failure on 180 open questions | C | D0 | D |
|---|---:|---:|---:|
| No eligible pair found in the ranking | 144 | 144 | 144 |
| First paper could not participate in a pair | 15 | 15 | 14 |
| Eligible first paper, second choice missed | 16 | 11 | 12 |
| Eligible papers opened, no supported comparison | 4 | 5 | 5 |
| Supported different countries | 1 | 5 | 5 |

D changed the first choice on 33 open questions. This made W575 and W579 reachable and lost W651. [Keeping rank one](passages/opportunities.csv) and using D’s second selector with C’s recorded suggestion still captured ten pairs. It traded W579 for W581. This is an offline retrieval diagnostic.

### Why the new reader still failed

On D’s actual documents the old and new checks both offered eligible options in five cases and left at least one option out in the other five. All five failures were shared with D0. Across the three policies, the optional wording check added 20 calls on 15 assignments. No substitution survived. Suggestions included an antonym for a setting. The stricter review exclusion also withheld a valid mixed-method [Australian study](https://pubmed.ncbi.nlm.nih.gov/40279445/) on C’s W725 that reported its own survey alongside a literature review. The ablation measures available options, without rerunning selection or predicting hypothetical model verdicts.

| Unused D pair | Evidence the check missed |
|---|---|
| W565 | The [Saudi study](https://pubmed.ncbi.nlm.nih.gov/41105021/) uses child restraint systems. Two terms of the car-seat wording are absent. |
| W574 | The location filter treated self-regulation as a reference to regulations in [Australia](https://pubmed.ncbi.nlm.nih.gov/26616363/). The [Canadian setting](https://pubmed.ncbi.nlm.nih.gov/18373992/) was a separate sentence under a structured heading. |
| W590 | The [Swedish report](https://pubmed.ncbi.nlm.nih.gov/29167653/) uses other forms of the driving expression outside the retained passages. The [Canadian site](https://pubmed.ncbi.nlm.nih.gov/23051005/) accompanies a description of the population. |
| W633 | The [Pakistani](https://pubmed.ncbi.nlm.nih.gov/34512136/) and [Spanish](https://pubmed.ncbi.nlm.nih.gov/23359296/) studies report kilometers without the noun “distance.” Neither passes literally. |
| W734 | The [Indian report](https://pubmed.ncbi.nlm.nih.gov/42975450/) uses an abbreviation after the introduction. The [Canadian one](https://pubmed.ncbi.nlm.nih.gov/37470464/) describes prevalence of air conditioning. |

The unsupported decisions reveal a second limitation. A verified span can still bear the wrong relationship to the question. **None of the seven D errors used a rewrite.** The archived 1.0.6 support check could also offer an unapproved option alongside a second site on all seven selected pairs.

| Questions and policies | Reason for withholding credit |
|---|---|
| W593 · D and D0 | The [Vietnam study](https://pubmed.ncbi.nlm.nih.gov/35637778/) links road quality to off-farm participation. It reports income relationships separately. |
| W655 · D and D0 | [Remote work preferences](https://pubmed.ncbi.nlm.nih.gov/42081586/) do not establish preferences about flexible hours. |
| W712 · D | [Parental birthplace](https://pubmed.ncbi.nlm.nih.gov/42209203/) supplied a country. A [Swedish study](https://pubmed.ncbi.nlm.nih.gov/30632911/) also mentions Australia in a comparison. That satisfied the geographic word check even though the comparison was restricted to Australia. |
| W570 · D and D0, W592 · D, W759 · C | The geography comes from [introductory prevalence](https://pubmed.ncbi.nlm.nih.gov/26042818/), [where a program originated](https://pubmed.ncbi.nlm.nih.gov/21721961/) or [general flood context](https://pubmed.ncbi.nlm.nih.gov/36520296/). W592 is debatable if the named program suffices. The setting itself names Auckland. |
| W596 · C and D, W616 · C | [Urbanization and roads](https://pubmed.ncbi.nlm.nih.gov/36267378/) do not establish rural road development. A [media debate](https://pubmed.ncbi.nlm.nih.gov/21936268/) and [science capital](https://pubmed.ncbi.nlm.nih.gov/39950215/) do not directly test science education. |
| W776 · D and D0 | Both used an [exposure and symptoms study](https://pubmed.ncbi.nlm.nih.gov/23144261/). D also used a [review](https://pubmed.ncbi.nlm.nih.gov/21159135/). The key requires direct evidence on ash fall itself. |
| W727 · C | A [producer organization name](https://pubmed.ncbi.nlm.nih.gov/41964398/) and [recycling facility report](https://pubmed.ncbi.nlm.nih.gov/33706255/) do not establish two study sites and direct evidence on informal collection. W782 is addressed by the grading correction above. |

A future test should require that the subject, measured relationship and study population actually match the question, including any specified country. A measurement in units, a defined abbreviation and a geographic phrase each need their own interpretation. A single matching term cannot prove a requested relationship. The current results do not justify expanding the automatic substitution budget or promoting D. I left the reader frozen after discovery.

## Why the previous reader missed 12 of 18

The [original direct PubMed comparison](binding/pubmed/results.csv) credited revised adaptive routing with six supported answers among 18 eligible pairs. I checked both recorded abstract hashes for every pair. On **every miss**, at least one approved study country was absent from the reader’s allowed options before the model answered. All six successes had both options. Changing title scores would leave these particular documents unreadable by the same check.

I tested three competing explanations using research-investigator with multiple working hypotheses and strong inference. The [OpenSpec investigation and plan](../openspec/changes/add-deep-search-agent/passage-recall.md) records predictions, counterexamples and decisions. In a diagnostic that supplied every literal country to the live reader without the support restriction, the model picked both accepted sites for all 18. It also proposed 17 distinct and seven shared comparisons on 24 deliberately difficult negative pairs. Those 24 were selected for having country names on both sides. This estimates the risk on such cases only. The comparison must still be verified independently of the model’s relation field.

The original eligibility key also credited [a narrative review](https://pubmed.ncbi.nlm.nih.gov/42661766/) on W425 as a primary study. D and D0 both used it. C chose another paper. Keeping the original scorecard intact, a sensitivity check excluding that paper leaves D with **5 valid successes in 17 eligible pairs**, the same 12 misses and one unsupported distinct decision. Other debatable cases include actual stove use as adoption and samples containing small and medium businesses. This review changes no frozen labels.

### What changed

[MultiVerS](https://aclanthology.org/2022.findings-naacl.6/) examines jointly using document context and specific rationales. [Sentence boundary research](https://pmc.ncbi.nlm.nih.gov/articles/PMC5001746/) and [work on local abbreviation definitions](https://pubmed.ncbi.nlm.nih.gov/12603049/) highlight problems with punctuation and terminology. [HANS](https://aclanthology.org/P19-1334/) challenges inference from overlap alone. [Query drift research](https://cris.technion.ac.il/en/publications/query-drift-prevention-for-robust-query-expansion/) motivates testing an expanded interpretation against the original query. These are design leads. None validates this reader.

1. Preserve a literal country span. Recognize abbreviated names, directional prefixes, enrollment and early passive methods. Separate an affirmative measurement from a following negation. Allow a measured outcome with an explicit reference to the preceding sample. Keep site and subject positions separate. Exclude identifiable secondary reports, incidental context and national targets.
2. If only one document passes and exactly one term of a topic with at least three terms is absent in the other, the host can suggest up to four words from the question alone. Require the chosen word in a cited action or result and the original term back from the reverse question. Require the revised subject, method, location and exact site again. Save the suggestions and verify using the same table. No article text goes into the wording prompts. This costs at most two extra model calls, with no extra opens. The same model performs both directions. Reciprocity cannot independently confirm equivalence.
3. Keep the first selector and title scoring rules. Stronger support can affect the feedback D uses for the second title. Share the reader across all arms. Test invented contrasts, including incorrect rewrites, negated measurements, institutions and false sites. No special IDs, topic lists or exception dictionaries enter the runtime.

### Same-document checks

Each row links the original two papers. I repeated the final reader and checked actual release through the packet verifier. The four passage repairs and two wording repairs recovered six misses. The reader kept all five other credited successes, withheld W425 and withheld all 24 difficult negatives. That gives 11 answers on the original 18 pairs, or 11 of 17 after excluding W425. The 42 reader decisions cost 55 calls and 36,633 tokens, excluding selection. Removing the gate demonstrates what the model can do on these cases when the full list of names is available.

| Case | What prevented use of the pair | Final decision |
|---|---|---|
| [W362](https://pubmed.ncbi.nlm.nih.gov/39004056/) · [second report](https://pubmed.ncbi.nlm.nih.gov/34523423/) | Litter deposition versus accumulation | Recovered by reciprocal wording |
| [W383](https://pubmed.ncbi.nlm.nih.gov/23262409/) · [second](https://pubmed.ncbi.nlm.nih.gov/28318696/) | Thermal images versus imagery | Unknown. The proposed alternatives failed |
| [W419](https://pubmed.ncbi.nlm.nih.gov/32103743/) · [second](https://pubmed.ncbi.nlm.nih.gov/34151380/) | Organic agriculture versus farms | Unknown. Reverse check failed |
| [W427](https://pubmed.ncbi.nlm.nih.gov/36405769/) · [second](https://pubmed.ncbi.nlm.nih.gov/39993318/) | Income versus earnings, result refers back to the sample | Recovered by wording and passage checks |
| [W451](https://pubmed.ncbi.nlm.nih.gov/35389999/) · [second](https://pubmed.ncbi.nlm.nih.gov/33207674/) | Gender bias versus differences, Ecuador appears as an example | Unknown. Site role remains questionable |
| [W490](https://pubmed.ncbi.nlm.nih.gov/31429731/) · [second](https://pubmed.ncbi.nlm.nih.gov/33241924/) | Enrollment separates Tanzania from measured diversity | Recovered by sampling evidence |
| [W501](https://pubmed.ncbi.nlm.nih.gov/20305290/) · [second](https://pubmed.ncbi.nlm.nih.gov/19366332/) | Having a cat operationalizes ownership | Unknown. No verified equivalence |
| [W502](https://pubmed.ncbi.nlm.nih.gov/35883297/) · [second](https://pubmed.ncbi.nlm.nih.gov/38562997/) | Companion versus domestic, terminology in background | Unknown. Neither paper passes directly |
| [W509](https://pubmed.ncbi.nlm.nih.gov/26852186/) · [second](https://pubmed.ncbi.nlm.nih.gov/29435246/) | Hyphenated direction, positive outcome followed by negation of another | Recovered by site and clause checks |
| [W511](https://pubmed.ncbi.nlm.nih.gov/36685273/) · [second](https://pubmed.ncbi.nlm.nih.gov/36904694/) | Measurement precedes a later study cue, another site in the design statement | Recovered by early passive and design evidence |
| [W546](https://pubmed.ncbi.nlm.nih.gov/34855805/) · [second](https://pubmed.ncbi.nlm.nih.gov/43177900/) | Enterprise-size abbreviations and microbusinesses | Unknown. Scope equivalence is uncertain |
| [W554](https://pubmed.ncbi.nlm.nih.gov/25551522/) · [second](https://pubmed.ncbi.nlm.nih.gov/43023981/) | A town abbreviation split the sentence, observation described separately | Recovered by boundary and design checks |

Across 2,053 historical topic–abstract entries from W169–560 with readable text, the deterministic check offered at least one approved site on 211 → 215 of 459 eligible entries, by wave 49 → 50, 59 → 58, 103 → 107. Entries offering at least one unapproved site fell from 46 to 42. These counts include localized controls and use the original keys. They exclude optional rewrites. An attempted blanket requirement for adjacent compound evidence cut valid entries to 188. I discarded it. The final rule preserved the five earlier successes and avoided the prior shared errors on W488 and W504 in the same-document checks. Aggregate gains are modest. No conclusion about arbitrary question answering follows.

## Reproduction and limits

I used the [frozen local protocol](../evaluation/web_passages.md), with the 30 source and protocol files, model digest, order and 3,201 prior publication IDs recorded at 17:12:22 UTC on 29 December 2026 before discovery. The 60 new families and 240 topics were distinct from the previous 560 questions. Related research areas recur. The model’s training exposure is unknown. This is one reviewer’s assessment on one type of PubMed question. I reviewed topic and article evidence with the policy, ranking, model output and scores hidden. Place-name highlights and targeted passage checks can miss evidence, as the sensitivity analysis shows.

- I ran 240 native web searches restricted to PubMed. All completed. The first six unique results per topic, less 23 prior occurrences without replacement, gave 1,402 title and PMID entries covering 1,318 distinct papers. Search snippets were discarded. Every policy used the same rankings. The first actual request for each article used live NCBI EFetch. No abstracts were prefetched.
- C took ranks one and two. D0 kept rank one and used the earlier second selector. D could adapt both choices. All used Ollama 0.40.26 with LFM2.5-thinking 1.2B Q8_0, temperature zero, seed 183, 4,096 context and 128 output tokens. Assignment order was permuted within question. All used the same reader and verifier. C ignored the model’s ranking suggestion. There were 1,439 inference calls and 924,271 reported tokens.
- Each policy was charged one query and two opens per assignment. Of 1,440 charged opens, 1,428 had abstracts. Sharing reduced the requests to 706 distinct PMIDs, 702 readable, two metadata only, one network failure and one [book chapter](https://www.ncbi.nlm.nih.gov/books/NBK525264/) rejected by the article identity check. No failed requests were replaced. The post-trial audit of open questions added 493 topic–article entries on 486 other PMIDs. Of these entries 488 were readable, three lacked abstracts and two failed the article check. The opened key covers 774 topic–article combinations. The combined key covers 1,267.
- The paired intervals resample 60 complete families 10,000 times with seed 183. They omit grader uncertainty and web variability. Performance is descriptive. The three policies are compared within this wave. Development results and the new results should remain separate.

| Policy | Model calls | Reported tokens | Median seconds per assignment | Charged opens with abstracts |
|---|---:|---:|---:|---:|
| C | 482 | 307,612 | 1.563 | 475 |
| D0 | 477 | 308,122 | 1.478 | 476 |
| D | 480 | 308,537 | 1.533 | 477 |

Times exclude shared search and the audit. A policy may encounter a previously requested article, so latency comparisons depend on order.

The [archive](passages/trials.zip) contains the frozen sources, rankings, original and audit keys, trial manifest, all attempts and packets, the locked-first comparison, sensitivity calculation, development probes and site checks. It excludes full abstracts. I checked the frozen hashes, order, rankings, 720 packets and all 218 observation offsets against local captures, including the site and subject bounds for comparisons. Re-extraction reproduced five score and availability files byte for byte. To reproduce the locked scores from the matching checkout, extract to a new directory and run the following from the repository root.

```sh
uv run --offline python -m zipfile -e docs/passages/trials.zip .deep-search/verify-passages
uv run --offline python -m evaluation.web_diagnostics .deep-search/verify-passages
uv run --offline python -m evaluation.web_audit .deep-search/verify-passages --validation
```

For a live run on the saved titles the runner accepts `--passages`. A fresh fetch on these titles is a repeat. The titles, questions and their publications now count as seen.
