# Linked study evidence in Deep Search 1.0.9

**The repair helped on earlier papers and did not generalize to the new selections.** D recovered two earlier pairs and withheld the two earlier unsupported claims. On the new set, D answered one open question, compared with two each for fixed C and earlier adaptive D0. Keep D experimental. C had the best observed combination of supported answers and errors. Very few decisions separate these policies.

## First pass on unseen questions

The [frozen protocol](../evaluation/web_linked.md) used [272 new questions](../evaluation/web_linked.json) in 68 families, up from 256 questions in 64 families. Each asked whether two primary research abstracts on the topic explicitly identified different study countries. Each family contributed three open questions and one local control. All arms used the same 1.0.9 reader and local `lfm2.5-thinking:1.2b-q8_0` model with temperature 0, seed 183, 4,096 context and 128 output tokens. C used the first two ranks. D0 held rank one and used the earlier adaptive second choice. D could adapt either choice.

| Policy | Eligible pairs opened | Supported different / 204 | Unused pairs | Supported same | Unsupported different | Unsupported same | Unknown / 272 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed C | 16 | 2 | 14 | 3 | 0 | 0 | 267 |
| Earlier adaptive D0 | 9 | 2 | 7 | 1 | 1 | 0 | 268 |
| Revised adaptive D | 11 | 1 | 10 | 3 | 1 | 1 | 266 |

The [locked grades](linked/results.csv) include all 816 assignments. Open questions produced 202, 201 and 202 abstentions respectively. All same-country decisions occurred among the 68 local controls. These are partial outcomes. C, D0 and D abstained on 65, 67 and 64 local controls respectively. No policy asserted different countries on a local control. All arms returned all packets, including when an open failed.

- D answered 0.49% of open questions. C and D0 each answered 0.98%. D gained one over C and lost two. D gained none over D0 and lost one. The paired D difference was −0.49 percentage points against each. Descriptive 95% intervals were −1.96 to +0.98 against C and −1.47 to 0.00 against D0. The [diagnostics](linked/diagnostics.json) use 10,000 paired family resamples, seed 183. These small counts do not establish a ranking.
- On W1083, both adaptive policies replaced rank 2 with rank 6 and supported [Samoa](https://pubmed.ncbi.nlm.nih.gov/16185792/) and [Australia](https://pubmed.ncbi.nlm.nih.gov/19596159/) for floodplain sedimentation. C opened a valid French paper but lacked the requested rate vocabulary.
- On W1161, C and D0 used [Finland](https://pubmed.ncbi.nlm.nih.gov/25608622/) and [Zimbabwe](https://pubmed.ncbi.nlm.nih.gov/7832719/) for backyard flock size. D selected a paper whose US references identified context and an agency. Its sample was listed by cities. On W1179, only C selected [Belgium](https://pubmed.ncbi.nlm.nih.gov/38881858/) alongside [Germany](https://pubmed.ncbi.nlm.nih.gov/33240682/) for camera observations of wild boar. Both adaptive policies chose a paper without an explicit country.

### Where questions were lost

| First obstacle on 204 open questions | C | D0 | D |
|---|---:|---:|---:|
| No eligible pair in the audited list | 151 | 151 | 151 |
| First paper could not form an eligible pair | 29 | 29 | 29 |
| A partner was available, second choice missed | 8 | 15 | 13 |
| Pair opened, no supported answer | 14 | 7 | 10 |
| Supported different-country answer | 2 | 2 | 1 |

[Post-trial review](linked/availability.csv) found a pair on 53 of 204 open topics. With rank 1 fixed, a partner existed on 24. D changed the first paper on 39 open questions, gaining three opportunities and losing three. With the first rank held fixed and D's second-choice rule applied offline, [10 pairs](linked/opportunities.csv) would have been opened. D opened 11. The extra pair, W1177, produced no usable site proof. Against C, D captured four pairs C missed but lost nine. Against D0 it gained four and lost two.

### Reader failures on the new set

The [matched reader comparison](linked/ablation.csv) applies frozen 1.0.8 and 1.0.9 to exactly the same captures, without model suggestions. Both readers offered a valid distinct option on exactly the same selected pairs, two for C, two for D0 and one for D. Both allowed unapproved options on zero, one and two selected pairs respectively. Across 1,420 readable question–paper entries, the number with approved direct options moved from 101 to 100 and the number with unapproved options from 24 to 22. This measures opportunity before model decisions. It does not reconstruct live routing under the old reader.

All ten D misses had at least one empty option list after recorded wording checks. The raw model proposed distinct on all ten. For seven pairs neither side could supply a usable option. A second model vote over the same choices would not fix this. The table describes what the reader actually rejected.

| D miss | Decisive evidence problem |
|---|---|
| W1105 | The Chilean study quantified sediment from roads without the production term. The suggested alternatives lacked an eligible match. |
| W1110 | The study mapped change over a northern region. The location grammar missed that preposition despite topic coverage. |
| W1115 | Seawater intrusion in India lacked the salinity term. The proposed related processes did not qualify. |
| W1126 | The Panama report used a compound forest term and introduced the community earlier. The reference list recognized Taiwan, which was absent from the reader vocabulary. |
| W1130 | Geographic prefixes in two lichen studies were outside the grammar. The indicators and air-quality terms were also incomplete in retained methods. |
| W1162 | One setting sentence listed villages without the full production topic. The second used chicken terminology. |
| W1177 | Both reports contained the topic. Parenthetical and hyphenated geographic descriptions prevented usable site matches. |
| W1205 | Both reports measured attitudes. The question asked for perceptions. Neither side passed directly, precluding the single reciprocal hint. |
| W1293 | Both reports described fish intake. The consumption term was missing in retained evidence. |
| W1297 | Both tax studies used abbreviated drink terminology and expressed sequencing differently. Several constraints failed the literal check. |

**Two unsupported decisions require separate interpretation.** D and D0 both used [W1085's second study](https://pubmed.ncbi.nlm.nih.gov/40188317/). The cited methods contained Jordan as part of a valley name. The locked review required a country explicitly bound to the studied area. The introduction also discusses the valley as a region of Jordan, so accepting this context is defensible. Crediting it alone would give D two supported answers, D0 three and C two, with no unsupported distinct claims. D would still have one unsupported shared decision. This is a sensitivity check, with the original labels preserved.

On W1268, only D selected [a study of main meals](https://pubmed.ncbi.nlm.nih.gov/28057479/) and credited Brazil for family meals. Family modified income, a covariate. It did not describe who ate together. The reader permitted words from different observations within a shared country. A country match can still hide a missing semantic relationship.

**Implication.** Keep an unknown result when a required relation is unproved. A future experiment should test whether the evidence identifies the measured outcome, its arguments and the role of each modifier. Test topic paraphrases on isolated questions with no country cues, and geography with the outcome held fixed. Use a fresh wave for any claim of improvement. Neither ranking changes nor broadening site recognition alone can recover most of these answers.

## How the evidence rule changed

In the previous 256-question trial, D opened 14 eligible pairs and used four. [Reconstruction](../openspec/changes/add-deep-search-agent/linked-evidence.md) matched all 32 frozen source hashes and all 24 paper captures in the ten misses and two unsupported comparisons. Five missed pairs had no admissible reader option on either side. Five had one usable side. The model still guessed a different-country relation on nine. The final check withheld each unsupported guess.

| Earlier question | What blocked or misled D | Matched replay |
|---|---|---|
| W806 | The site sentence used telemetry and a scientific name. The other paper lacked two requested concepts in the reader's vocabulary. | Tanzania recovered, one side still missing |
| W807 | The locality and nursery finding were separated in a report with several sites and fossil periods. | Unresolved |
| W815 | Both papers used different wording for behaviour and proximity. One also lacked an accepted site. | Unresolved |
| W829 | One lake was located in an introductory passage. The other paper changed the form of the salinity term. | Unresolved |
| W835 | A background location and related landscape change could not establish a measured stabilization effect. | Unresolved |
| W849 | A subject term was missing on one side and a modifier appeared only before the retained observations on the other. | Unresolved |
| W907 | A named province was located before the later observations. | [Thailand](https://pubmed.ncbi.nlm.nih.gov/38104843/) linked to the study, distinct from Malaysia |
| W911 | Diet descriptions did not explicitly match the feeding preference terms. | Unresolved |
| W926 | App use and ordering frequency used different language. | Unresolved |
| W974 | The old context cutoff removed the country of the participating households. | [India](https://pubmed.ncbi.nlm.nih.gov/38336419/) retained as the population site, distinct from Brazil |
| W859 | The location described a species' ecological role. | Unsupported distinct decision withheld |
| W1008 | A recommendation concerned Canada. | Unsupported shared decision withheld |

Two rounds of seven [EGM reviewers](../concepts_brief.md) challenged how the reader connected populations and observations. The [research challenge](../openspec/changes/add-deep-search-agent/linked-evidence.md#research-investigator-challenge) used bisociation to test what a name can identify and trisociation to test whether role, identity and measurement all survive controlled edits. Work on [evidence sentences](https://aclanthology.org/2021.acl-short.126/) and [full-document verification](https://arxiv.org/abs/2112.01640) supported testing both local evidence and competing explanations elsewhere in the abstract. No literature result establishes performance on this task.

[Clause and reference handling](../.agents/skills/deep-search/scripts/deepsearch/attribution.py) keeps site occurrences separate. [Proof selection](../.agents/skills/deep-search/scripts/deepsearch/support.py) checks each candidate's subject, measurement and any reciprocal wording before choosing its citations. A country requested in the question cannot erase evidence of a competing site. The question-only model hint still has one substitution and one reverse check. Transparent spelling, geographic coordination, a repeated locality and explicit population descriptions can now preserve evidence. Rules are English heuristics. They can miss unfamiliar references and cannot guarantee that a lexical match measures the intended outcome.

### Tests on previously seen data

The old reader failed 25 of the first 29 [invented contrasts](../tests/test_linked_evidence.py). New controls also check joint settings, assigned instruments, shared coverage, repeated locations and competing groups. An intermediate version lost three previously supported D answers by splitting study-wide settings and failing to recognize a country with coordinated regional modifiers. Restoring explicit common settings and repeated same-country evidence preserved all three without admitting the invented transfers.

| Direct checks on 4,655 readable prior question–paper entries | With an approved option | With an unapproved option | Valid D pair available out of 60 |
|---|---:|---:|---:|
| Frozen 1.0.8 | 392 | 73 | 25 |
| Relaxed site requirement | 402 | 75 | 26 |
| Linked 1.0.9 | 376 | 64 | 27 |

The first two columns can overlap. These are option counts before model suggestions. The new rule loses 16 approved entries on balance and removes nine entries with unapproved options. No previously available D pair was lost in this direct comparison. W337, W425, W465, W467 and W689 are differences from older historical releases already absent in the 1.0.8 direct baseline. They concern cavity wording, an identifiable review, two missing adoption or barrier concepts and missing recreational boating qualifiers.

The live LFM replay held the previous 19 D selections fixed, including 14 eligible pairs, three valid same-country decisions and two errors. Six eligible pairs were answered, all three valid shared decisions were retained and both errors became unknown. Eight misses remain. This is a development replay. All five earlier waves were already seen.

## Data, cost and reproducibility

The freeze at 17:16:17 UTC on 30 December 2026 pinned 45 files, the model digest, options, order and 5,959 prior IDs. The first search began at 17:16:25 UTC. One live PubMed web query per question produced 272 rankings without a search error. Removing 33 previously ranked hits left 1,594 entries and 1,533 unique IDs. The next trial must exclude the union of 7,492 ranked IDs. No freeze can establish whether the model has seen a paper during training. The questions are new to the project, and this is a narrow geographic comparison task.

Each arm was charged 272 queries and 544 opens. One shared first capture per ID via NCBI EFetch kept evidence identical across arms. No search snippets were read as evidence. Of 820 unique trial requests, 816 had text, three returned only metadata and one failed with a URL error on W1140. The 1,632 charged opens included 1,625 readable results, six metadata hits and one failure. The failures were preserved without retries. Only after the assignments, 552 additional audit entries used 548 unique requests, one with metadata only.

| Arm | Model calls | Tokens | Median seconds per assignment | Total assignment seconds |
|---|---:|---:|---:|---:|
| C | 552 | 349,784 | 1.632 | 473.738 |
| D0 | 550 | 351,859 | 1.288 | 381.981 |
| D | 550 | 352,077 | 1.541 | 443.563 |

Timing includes the first uncached open when applicable. Shared search, post-trial review and audit time are separate. Order varied within each matched group, and cache reuse influences timings.

One reviewer assessed original country contexts and targeted passages by question and publication ID without policy, rank, output or score. An independent place vocabulary highlighted candidates. Records with no highlighted place or no text received no site. This shortcut can overlook an unfamiliar country form. The 873 opened entries were locked before reviewing unused candidates. The extended key retained every opened decision and covered 1,425 entries including all 1,197 open-topic rankings. Both keys were saved before scoring. No intervention, selection change, answer rerun or tuning used the forward labels.

The [archive](linked/trials.zip) includes rankings, exclusions, keys, captures' digests, assignment records, packets, frozen files and development diagnostics. Full abstracts are excluded. All frozen hashes and 1,632 open references checked out. All 174 country mention offsets matched captured text. The 30 observations on the 15 issued decisions also reproduced all 81 reported site and subject spans, including the unsupported decisions. Correct offsets alone cannot prove the meaning of a claim. Abstentions label any remaining country mention unconfirmed.

For offline verification, extract the archive, enter its `frozen` directory and run the following with the repository's Python environment. Use a disposable copy because the commands regenerate score files.

```powershell
python -B -m evaluation.web_audit .. --validation
python -B -m evaluation.web_diagnostics ..
```

A clean extraction reproduced the availability table, opportunities table, results, scores and diagnostics byte for byte. The archive supports scoring without network calls. Checking source passages or repeating model inference requires the authorized captures kept outside the plugin.
