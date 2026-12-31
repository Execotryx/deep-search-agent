# What the reader and routing changes can recover

The [Goldfish review](concepts_brief.md) and [research challenge](../../openspec/changes/add-deep-search-agent/observation-transfer.md) distinguish four events. An approved pair exists somewhere in the ranking. The selector opens it. The reader offers an approved location from each paper. The model releases the comparison and the stated evidence justifies it. Each step can fail, and two questions may have different eligible pairs.

## Historical failure

On the preceding 204 geographically open questions, 53 rankings contained an eligible pair. Only 12 had an approved pair with direct evidence the 1.0.9 code could recognize. Revised adaptive D opened an eligible pair on 11 questions. These groups overlapped once. D used that one opportunity. The ten other eligible pairs it opened came from rankings with no acceptable direct proof anywhere. On the other eleven rankings where evidence was usable, eight first choices and three second choices ruled out the answer. Seven of the eight first choices had kept rank one. See the [selection table](selection.csv) and [previous study](../linked-evidence.md).

## Changes in 1.0.10

- [Reading](../../.agents/skills/deep-search/scripts/deepsearch/support.py) keeps control variables and separate observations from supplying a missing attribute. It retains shared grammatical modifiers and expands an article's abbreviation at its occurrence. It can use an explicit deployment as the study setting. Source coordinates still refer to original text. A word ending, proximity or reciprocal suggestion alone cannot verify semantic equivalence.
- [Location and title checks](../../.agents/skills/deep-search/scripts/deepsearch/locations.py) handle compound directional expressions, spatial prepositions and a longer proper name containing a country. Common noun and adjective endings can match their related verb or base. These English heuristics can merge unrelated senses or miss implicit references. They have no new topic vocabulary, hand-coded synonym pairs, publication IDs or field thresholds.
- D filters prospective replacements before ranking them, keeps a focused title with a credible location and considers the relationship between parts of a question when testing a phrase. The first study's accepted countries govern novelty in the second open. The [host](../../evaluation/live.py) retains provider order when the ranking and model suggestion leave a tie. The earlier D0 selector retains its previous behavior. All three policies share evidence checks.
- The bounded question-only wording procedure and the two-open limit are unchanged. The [wording probe](wording.jsonl) added zero answerable rankings on the prior wave. Trying a single shared substitution whenever both reports failed would have had at most 27 eligible paper combinations out of 515 before reciprocal and site checks. We kept the requirement for a directly supported report.

## Development comparisons

All 6,075 readable question–paper entries across six historical waves were already seen. Direct results below omit model wording. An approved option is a proposed literal country that appears in the retained paper-level review for the topic. A paper can have both an approved option and an unapproved one. A directly usable ranking must offer at least one reviewed different-country pair on separate primary reports. The counts measure opportunity before release.

| Reader | Approved entries | Entries with an unapproved option | Directly usable rankings out of 236 eligible | Directly usable on historical D selections |
|---|---:|---:|---:|---:|
| Frozen 1.0.9 | 476 | 86 | 73 | 28 |
| Require every noun group in one clause, rejected | 315 | 32 | 36 | 12 |
| Revised 1.0.10 | 482 | 83 | 73 | 27 |

With 1.0.10, 21 entries gained approved options and 15 lost them. Four gained an unapproved option and seven lost one. Four rankings gained a directly usable pair and four lost one. In the historical D selections, W338 lost a proof when the modifiers belonged to separate outcomes. The historical fixed selections gained one on W725. W1105 and W1177 now have directly usable options elsewhere in the prior ranking. **All ten actual 1.0.9 misses remain unresolved on the old D selections.** Replaying the recorded wording table removed one required country on W1085 and W1268, preventing both unsupported decisions. The earlier valley label remains disputed.

With the old first-paper proofs fixed, 1.0.10's title rule left 49 directly usable rankings reachable after the first open, compared with 48 for historical D and 43 for rank one. Replacing only the second choice on historical D first opens gave 70 eligible and 28 usable pairs. Replacing both choices gave 71 eligible and 28 usable pairs. With 1.0.10 proofs instead, the corresponding numbers for both choices were 71 and 27. Existing title votes were used only for the same first paper when available. An absent vote leaves the remaining tie in search order. This diagnostic does not simulate fresh votes or historical hosting conditions.

## Simplicity and performance checks

The [new tests](../../tests/test_observation.py) started with 16 failures among 20 contrasts. Later cases cover definitions, coordinated modifiers, ordering and prepositions. The first draft checked each phrase against every eligible passage, which both duplicated work and discarded observations described across sentences. The final version uses existing clause and group links. It preserves the original unit checks, one set of offsets per proof, v1 schemas and the two-open budget. A second simplification removed a separate title-only phrase parser and retained relationship words when comparing phrases.

The performance review moved coverage filtering before location checks, avoided evidence parsing on titles with no country and avoided repeated scoring of the leading title. On 60 open questions from the first 80 prior records, with the first-ranked abstract, no model calls and no supplied country feedback, median times across four repeats were 1.019 and 1.027 milliseconds for the old and new reader. Selecting and ranking titles cost 0.439 and 0.606 milliseconds respectively. The additional place checks cost about 0.17 milliseconds in this local diagnostic. No extra model pass or search operation was introduced. Live latency also includes inference and uncached network requests.
