# Does the evidence repair work on new research subjects?

31 December 2026 · Deep Search 1.0.10 · W1329–1648

**Keep D experimental.** On 240 new questions without a country constraint, D opened more eligible pairs than either baseline. It gave six supported different-country answers, tying D0 and beating C by one. Excluding social and economic life puts D one answer behind both. The reader made modest gains on the same papers. Its one additional usable pair on D's selections concerned schooling among working children. The title changes also displaced two usable partners in a separate matched check.

## What failed before the change

[The previous trial](linked-evidence.md) had 53 rankings with an eligible pair. The reader could directly verify a pair anywhere on only 12 of them. D selected one such pair and used it. All ten of D's eligible but unanswered pairs came from the other 41 rankings. On the eleven remaining opportunities, D lost eight with its first choice and three with its second. The model voted for different countries on all ten misses, so asking for a stronger final vote would have left the evidence problem in place.

[Seven Goldfish reviews](observation/concepts_brief.md) challenged a return to rank one and a broader wording allowance. Seven of those eight first choices already used rank one. Across six prior waves only 27 of 515 eligible paper combinations had the same one-word gap in both reports, before any check of meaning or site. The [research-investigator challenge and OpenSpec plan](../openspec/changes/add-deep-search-agent/observation-transfer.md) combined bisociation, trisociation, external verification, Graph of Thoughts, multiple working hypotheses and strong inference. It separated study selection, wording, attribution and review noise. [HANS](https://aclanthology.org/P19-1334/) and [CheckList](https://aclanthology.org/2020.acl-main.442/) motivated moving the same words between roles in tests. [SciFact](https://aclanthology.org/2020.emnlp-main.609/) motivated a separate check of the cited rationale.

The [reader](../.agents/skills/deep-search/scripts/deepsearch/support.py) now checks adjustment clauses, coordinated modifiers, definitions where an abbreviation occurs, and study location syntax. [D's selector](../.agents/skills/deep-search/scripts/deepsearch/locations.py) checks coverage before promotion, distinguishes a credible site from an incidental name, and retains relationship words when comparing phrases. The [live host](../evaluation/live.py) leaves D's unresolved ties in search order. D0 retains the older ordering. No new subject-specific vocabulary, synonym tables, family switches, calls or opens were added. A single bounded question-only wording check remains available when one side already has support.

The [development study](observation/development.md) explains the rejected single-clause rule, positive and negative controls, performance and regressions. On the previous D selections the revision withheld both unsupported decisions but still missed all ten eligible pairs. On six seen waves it gained four directly usable rankings and lost four. Those questions did not enter the test below.

## First pass with live web search

The [protocol](../evaluation/web_observation.md) and [question list](../evaluation/web_observation.json) held out 80 research families in eight fields, up from 68 families in the preceding wave. Each family supplied three geographically open topics and one single-country control. The task asked whether two primary research abstracts on a topic explicitly identify different study countries. The policies saw the question and shared discovery results without field and family labels. A different country is a narrow comparison of study settings. It cannot establish independent replication.

An **eligible pair** comprises two distinct reports which the blinded review credited with different study countries for the requested topic. **Reachable** means a pair still existed after the first choice. **Captured** means the policy opened an eligible pair. A **direct** pair also has reviewed country options offered by the reader without model wording. A **supported answer** is a released different-country comparison that passes the locked paper-level key. The separate passage audit below tests whether the chosen citations convey the evidence.

| Policy | Reachable after first | Captured | Missed after capture | Supported / 240 | Valid shared | Unsupported different / shared | Unknown / 320 |
|---|---:|---:|---:|---:|---:|---:|---:|
| C, first two | 29 | 14 | 9 | 5 (2.08%) | 7 | 2 / 1 | 305 |
| D0, adaptive second | 29 | 17 | 11 | 6 (2.50%) | 5 | 1 / 1 | 307 |
| D, adaptive first and second | 41 | 21 | 15 | 6 (2.50%) | 6 | 1 / 0 | 307 |

The first four numeric columns use open topics. The last three cover all assignments. On the 80 controls there were zero different-country answers. C, D0 and D returned 6, 4 and 6 supported shared decisions, 1, 1 and 0 unsupported shared decisions, and 73, 75 and 74 unknowns respectively. On open questions the corresponding unknown counts were 232, 232 and 233. A policy abstaining on most questions has little exposure to error. The observed different-country precision of D is six out of seven releases.

D gained three supported answers and lost two relative to C. Against D0 it gained two and lost two. Paired differences on open questions were **+0.42 percentage points** against C (95% interval −1.67 to +2.92) and **0.00** against D0 (−1.67 to +1.67). The paired estimates use 10,000 family resamples with seed 183. Both intervals include zero and both gains fall below the one-point promotion threshold. Differences in unsupported decisions also include zero. See [diagnostics](observation/diagnostics.json) and [per-trial results](observation/results.csv).

### Where opportunities disappeared

Only 70 of the 240 open rankings contained an eligible pair under the recorded availability and review. Among those 70, D lost 29 on the first choice, 20 on the second, and 15 after opening an eligible pair. Six succeeded. D departed from rank one 61 times. It gained 13 reachable questions and lost one. Locking the first choice to rank one and using C's recorded suggestion for D's second choice gave 18 eligible pairs against 21 live. The paired capture advantage was +2.92 points against C (−1.25 to +7.08) and +1.67 against D0 (−1.25 to +5.00). These additional intervals are exploratory.

Only **23 of the 70** rankings had a directly usable pair. D's first choice preserved 13. Its second left six, all of which were released. Of the 15 eligible pairs D opened but missed, 13 had no direct alternative anywhere. For beach sand radioactivity (W1330) the selected ranks 1 and 4 both lacked required wording. Ranks 2 and 3 could have worked. For rock pigment analysis (W1642) [rank 4](https://pubmed.ncbi.nlm.nih.gov/35073338/) described paint components, while ranks 3 and 5 each offered a usable partner for rank 1. See [all ranks](observation/selection-forward.csv) and [the locked-first check](observation/opportunities.csv).

On the 30 papers in those 15 missed pairs, seven provided a direct country option. Eleven lacked a usable subject term, seven failed the site check, two failed both and three had the words and a site without the required link. Those are implementation stages. A term can be absent from an accepted clause while present in a title or background. The raw model said different on 12 of 15, shared on one and unknown on two. None of the 4, 9 and 13 assignments using wording suggestions in C, D0 and D produced a released decision.

Among 274 approved paper entries on open topics, 116 passed directly. If an oracle supplied every reviewed country on entries failing only the subject-term test, directly usable rankings would rise from 23 to 45. Supplying only site failures or only linkage failures would reach 32 in either case. This diagnostic uses withheld labels and assumes no false acceptances. It measures the number of opportunities under that assumption. See [paper-level failures](observation/forward-blockers.csv).

### Matched reader and selector checks

On the same 1,682 readable entries the [1.0.9 and 1.0.10 readers](observation/ablation.csv) offered at least one approved country on 170 and 175 respectively. Entries with an unapproved option fell from 25 to 19. Both can occur on the same paper. The number of directly usable open rankings rose from 21 to 23, gaining W1417 and W1551. On actual selections, the corresponding counts for C, D0 and D changed from 5, 6 and 5 to 5, 6 and 6. The six unsupported decisions across policies all had the same country options under 1.0.9.

The extra D answer pairs [research in Bangladesh](https://pubmed.ncbi.nlm.nih.gov/35774107/) with [a study of working children in Nigeria](https://pubmed.ncbi.nlm.nih.gov/16634973/). The review accepts educational attainment as a measure of schooling. A narrower question about current enrollment would lose this gain. That would bring D to five, tied with C and behind D0.

Across all 240 open rankings, the revision changed six first choices compared with 1.0.9. With 1.0.10 proofs fixed, either first-choice rule left 13 directly usable rankings, compared with nine for rank one. With 1.0.9 proofs the corresponding counts were 11, 11 and nine. The gain over rank one therefore cannot be attributed to the new first-choice changes.

A supplementary [second-choice replay](observation/second-choice.csv) held D's actual first paper, 1.0.10 first-paper evidence and recorded model suggestion fixed. The 1.0.9 title ordering and tie rule would have selected 22 eligible and eight directly usable pairs. Applying search-order ties alone gave 21 and seven. The full 1.0.10 ordering gave 21 and six and reproduced every actual second choice. W1542 changed on a tie between a [US report](https://pubmed.ncbi.nlm.nih.gov/29664190/) with the country in the legal context and a [Chinese study](https://pubmed.ncbi.nlm.nih.gov/35118678/). W1593 favored the closer wording of [rank 3](https://pubmed.ncbi.nlm.nih.gov/24834697/) over [a UK survey](https://pubmed.ncbi.nlm.nih.gov/38479151/) whose title described wellbeing. The study countries need explicit backing in the abstract. These are two lost opportunities under the locked key, with uncertainty over W1542. The replay cannot predict new model votes or establish a live advantage for old D.

### Generalization by field

Each field has 30 open questions and ten controls. Pool and direct count questions with at least one eligible or directly usable pair somewhere. The three policy columns count supported different-country answers. The last two columns give the signed difference in supported answers on the other seven fields if the row is omitted.

| Field | Pool | Direct | C | D0 | D | D minus C elsewhere | D minus D0 elsewhere |
|---|---:|---:|---:|---:|---:|---:|---:|
| Earth observation | 11 | 3 | 1 | 0 | 0 | +2 | 0 |
| Animal ecology | 14 | 4 | 0 | 1 | 1 | 0 | 0 |
| Land and food production | 8 | 2 | 0 | 0 | 0 | +1 | 0 |
| Built environment | 5 | 2 | 0 | 0 | 0 | +1 | 0 |
| Education and cognition | 3 | 1 | 1 | 1 | 0 | +2 | +1 |
| Social and economic life | 8 | 4 | 1 | 2 | 3 | −1 | −1 |
| Public services | 12 | 4 | 1 | 1 | 1 | +1 | 0 |
| Recreation and culture | 9 | 3 | 1 | 1 | 1 | +1 | 0 |

See [field results and intervals](observation/fields.csv). Each field has only ten families. A zero-width empirical interval when every family difference is zero conveys little about new subjects. Even in public services, D captured seven eligible pairs and supported one. There is no demonstrated cross-field advantage.

## Unsupported claims and citation audit

I reviewed the 55 distinct cited paper and passage combinations for 41 released decisions on 24 questions before scoring, with policy, rank and grade hidden. All 82 country observations and their 196 location, definition and subject spans reproduced at the recorded offsets. Six paper conflicts each affected one decision.

| Policy | Question and source | Why the decision failed |
|---|---|---|
| D | [W1369, hedgehog population density](https://pubmed.ncbi.nlm.nih.gov/31951621/) | Denmark was correct. The genetic study assessed associations with farmland, human population and road density. None gives hedgehog density. The reader combined an animal population with a density belonging to a different subject. |
| C | [W1350, hot spring temperatures](https://pubmed.ncbi.nlm.nih.gov/34932451/) | The cited country described prior disease reports. The temperature was for stagnant water in a pipe. The full abstract locates the park, so allowing measurements in the distribution system could add one to C and erase D's lead. |
| C | [W1370, hedgehog home ranges](https://pubmed.ncbi.nlm.nih.gov/31871637/) | Country in background distribution, with the study itself located by city. A city-to-country inference was excluded. |
| C | [W1544, early marriage](https://pubmed.ncbi.nlm.nih.gov/39475908/) | The shared-country evidence included a record marked retracted in discovery. The body alone did not flag it. |
| D0 | [W1331, radiation mapping](https://pubmed.ncbi.nlm.nih.gov/24787672/) | The national value is a reference for comparison. The abstract gives local study sites without an explicit country link. |
| D0 | [W1540, life satisfaction](https://pubmed.ncbi.nlm.nih.gov/38433616/) | Chile in the background and dataset name, plus nationality, did not meet the explicit site criterion. A looser reading could validate this shared decision. |

The [meaning audit](observation/meaning-review.json) flags four additional passages where stronger evidence was outside the citation. The [Philippines](https://pubmed.ncbi.nlm.nih.gov/31330018/) and [Australia](https://pubmed.ncbi.nlm.nih.gov/26063584/) appeared in a comparator or survey name. A [parental scale](https://pubmed.ncbi.nlm.nih.gov/34735182/) needed its definition, and D's [Ghana citation](https://pubmed.ncbi.nlm.nih.gov/36965432/) used an introduction where a participant sentence was available. The paper-level key is unchanged. Requiring the selected passages alone would call C's W1329 and D's shared W1596 into question even though their abstracts support them. The audit also records sensitivity to the use of bullying victimization as a proxy on W1503.

## Reproduction and limitations

- The [first-pass archive](observation/trials.zip) contains the 53-file freeze, 320 rankings, 19 exclusions, assignments, model settings, outcomes, keys, audits, evidence packets and summary files. The field reporting script was added separately after the freeze to implement the prespecified breakdown. The second-choice diagnostic is supplementary. No full abstracts or private run files are shipped in the plugin.
- The freeze was at 19:47:28 UTC on 30 December 2026. Live public web searches restricted to PubMed ran from 19:47:38 to 19:53:00 UTC. One query per question produced 1,889 retained entries, 1,756 unique publication IDs, zero search failures and zero overlaps with the 7,492 prior IDs. Future tests must exclude all 9,248. Broad topics and vocabulary can recur, and pretraining exposure is unknown.
- Ollama 0.40.26 ran `lfm2.5-thinking:1.2b-q8_0` with digest `10cad872d37138018c3ebbccb0b7fda797f2d09f3fb3de2960458def742b99ce`, temperature 0, seed 183, 4,096 context and 128 predicted tokens. All 960 assignments completed under their frozen order. Each was charged one shared query and two opens. Every policy received the first captured PubMed response for an ID. All 53 file hashes, 1,920 open references, 960 packets and 302 evidence mentions checked out.
- Of 976 distinct live fetches, 967 returned usable abstracts, six metadata only, two provider diagnostics and one HTTP error. Counting reuse, there were 1,901 successful opens, 15 metadata-only responses, three diagnostics and one HTTP error. No retry, replacement, tuning or second pass was counted.
- I used a separate country highlighter and reviewed candidate passages in context without seeing policies, ranks or answers. The opened key covered 1,090 question–publication combinations. The separate post-trial audit added 606 entries, with 602 usable, three metadata-only and one diagnostic. The extended key covered 1,696 entries including all 1,419 open-topic results. Both keys were locked before grading. Every earlier label was preserved. This was one model-assisted review, with no independent human adjudication. Records without text or a highlighted country received no country. Unusual forms can be overlooked. Only one comparison task, source and model were tested across domains.

| Policy | Model calls | Tokens | Median seconds | Total assignment seconds |
|---|---:|---:|---:|---:|
| C | 635 | 406,918 | 1.528 | 516.251 |
| D0 | 642 | 408,667 | 1.402 | 454.205 |
| D | 647 | 409,949 | 1.613 | 528.280 |

Timings include uncached opens and exclude discovery, review and audit. Cache reuse and order affect comparisons. Extract a disposable copy of the archive and run these commands from its `frozen` directory with the repository Python environment.

```powershell
python -B -m evaluation.web_audit .. --validation
python -B -m evaluation.web_diagnostics ..
python -B -m evaluation.web_fields ..
```

A clean extraction reproduced availability, opportunities, results, scores, diagnostics and field results byte for byte. The archive supports offline scoring. Checking the meaning of the passages or reconstructing proofs requires the original authorized captures.

**Decision.** Preserve this first pass. A future candidate should test whether it can identify the owner of each measured quantity and distinguish a study location from a comparator, with equivalent control examples across subjects. It should also test a separate publication-status check and compare any ranking change against unchanged title ordering. Those are follow-up hypotheses. This wave is now seen.
