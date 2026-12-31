# Adaptive search validation · 29 December 2026

**The three original misses are fixed on replay. A benefit on new questions was not demonstrated.** Revised adaptive routing recovered 14 of 14 reachable pairs on the original rankings, up from 11. On the 48 new questions it tied both other policies on supported answers. After one correction, the final version found none of four reachable pairs on another 40 new questions. The previous selector found one. Keep the new rules experimental.

[Trial results](routing/results.csv) · [Available pairs](routing/availability.csv) · [Reader checks](routing/eligibility.csv) · [Trial archive](routing/trials.zip) · [Earlier evaluation](web-research.md)

## What failed in the original three cases

All three were second-open errors. Before changing the code, I supplied the old reader with each eligible alternative in a separate diagnostic. It accepted all four pairs and recognized the same-country control for pottery. The diagnostic packets are in `first/before.json`. None were scored as trial successes.

| Question and first study | Why the earlier selector missed | What changed on replay |
|---|---|---|
| W17 · [Cycling in Germany](https://pubmed.ncbi.nlm.nih.gov/21275202/) | [Rank 2](https://pubmed.ncbi.nlm.nih.gov/28193281/) and rank 4 matched two query terms each. The model broke the tie for Minneapolis. The abstract named no country. | The first study's network vocabulary favored [rank 4, Finland](https://pubmed.ncbi.nlm.nih.gov/27516181/). [Rank 6, Poland](https://pubmed.ncbi.nlm.nih.gov/42374686/) was also eligible. |
| W62 · [Pottery in Japan](https://pubmed.ncbi.nlm.nih.gov/23575637/) | [Rank 4](https://pubmed.ncbi.nlm.nih.gov/34777611/) matched three terms and named Russia only in its title. The model's rank 2 suggestion was about dating. | At [rank 6, China](https://pubmed.ncbi.nlm.nih.gov/30451924/), the topic and location were closer in the title. The inspected text supplied the country and residue evidence. |
| W74 · [Wind power in South Korea](https://pubmed.ncbi.nlm.nih.gov/32350845/) | The model broke a two-term tie for [rank 4, UK](https://pubmed.ncbi.nlm.nih.gov/27011356/). Small turbines alone did not establish an onshore setting. | [Rank 6, Norway](https://pubmed.ncbi.nlm.nih.gov/39890630/) had stronger proximity between topic and country. Its abstract established the setting. |

The revised ordering scores each distinct matching term by the reciprocal of its distance to the nearest new country. An alias or multiword country takes one position. It downranks reviews and known-only origins and uses vocabulary from the inspected abstract to break ties. A model suggestion breaks residual ties. The final version also rewards a complete topic phrase. Titles guide retrieval only. No benchmark identifier, title, country preference, rank exception, unopened passage or review label enters the rule.

On the 80-question final replay, 20 second opens changed relative to the original adaptive policy. All 11 earlier successes were retained. Fixed routing found 5 of 14. Both policies made zero unsupported positive claims. Identical first passages and saved model suggestions reproduced the previous selector's 80 choices. Replays reused source captures with new local inference and fetched newly selected documents if necessary.

## Two distinct live tests

Each question asked whether two primary abstracts explicitly name different study countries for a specified topic. This measures geographic coverage alone. It cannot establish independent measurement errors, replication or general research quality.

| Attempt | Policy | Eligible pairs opened | Supported answers on open questions | Unsupported positives on all questions |
|---|---|---:|---:|---:|
| W81–128 first attempt | Fixed C | 4 | 4 / 36 | 4 / 48 |
| | Previous adaptive D0 | 5 | 4 / 36 | 6 / 48 |
| | Revised adaptive D | 5 | 4 / 36 | 7 / 48 |
| W81–128 development replay after correction | C | 4 | 3 / 36 | 2 / 48 |
| | D0 | 5 | 5 / 36 | 2 / 48 |
| | D | 6 | 5 / 36 | 0 / 48 |
| W129–168 final unseen attempt | C | 0 | 0 / 30 | 1 / 40 |
| | D0 | 1 | 1 / 30 | 2 / 40 |
| | D | 0 | 0 / 30 | 3 / 40 |

All three policies had zero false different-country claims on each wave's localized questions (12 and 10). Fixed routing also made one unsupported **same-country** claim on W164. These errors are tracked separately. No assigned trials were missing. Adverse missing-case scoring therefore gives the same differences.

### First wave and correction

The [first protocol](../evaluation/routing_protocol.md) and [48 questions](../evaluation/web_validation.json) were frozen before search. Of the 36 open questions, 9 had a pair including rank one, 7 had pairs only below rank one and 20 had no observed pair. The audit found one metadata-only record. D and C each won once against the other (W125 and W117 respectively). D and D0 had the same successes despite nine different second opens.

D missed W91, W99, W110 and W117 in selection. The titles favored a tourism paper without the requested travel-cost approach, a faculty survey instead of public opinion, an elections paper, and a digital divide paper lacking a country. On W93, D opened the [correct Chinese study](https://pubmed.ncbi.nlm.nih.gov/28096384/) but rejected the location in its findings. Unsupported claims on W85, W86, W91, W99, W111, W118 and W123 reflected overreliance on a country, a background statistic or one aspect of a multi-part topic.

I made one further correction. The selector gives a complete phrase priority over a partial hit with a country. The common reader requires substantive overlap for longer topics and methods, checks additional subjects after a conjunction and distinguishes results from introductory context. I discarded a minimum title overlap rule after it lost valid matches written in different words. The replay recovered W93 and opened the right [W99 survey](https://pubmed.ncbi.nlm.nih.gov/36968749/). The review filter still suppressed that original survey because it mentioned a literature review used to design questions. The stricter reader also rejected a valid first-sentence location for C on W126. These are development observations.

### Final wave and failure review

The [second protocol](../evaluation/routing_transfer.md) and [40 questions](../evaluation/web_transfer.json) were frozen before their first search. I stopped policy changes at that point. Of 30 open questions, **4 were reachable from rank one**, 6 had a pair only among lower ranks and 20 had no eligible pair in the retained set. D changed 32 second opens compared with C and three compared with D0 (W151, W156 and W162). D won no question against either policy. D0 alone won W162 in the atmospheric dust family. All other families tied on supported answers.

| Reachable topic | D's second open | What the audit showed |
|---|---|---|
| W151 · protected areas | 2 | The [visitor survey](https://pubmed.ncbi.nlm.nih.gov/37659363/) at rank 4 used night-sky terminology. It had no literal topic overlap. The reader also rejected the country in the [first paper](https://pubmed.ncbi.nlm.nih.gov/36231962/) because it preceded the study description. |
| W153 · shoreline change | 6 | The title favored South Australia. A state name alone did not satisfy the country rule. [Ghana](https://pubmed.ncbi.nlm.nih.gov/37817997/) at rank 5 would pass the text checks. Rank 3 was also eligible but the reader missed the country wording. |
| W161 · airborne mineral dust | 4 | A US location in the title did not carry through to the abstract. [Japan](https://pubmed.ncbi.nlm.nih.gov/22444053/) at rank 3 used aerosol chemistry terminology. [Mali](https://pubmed.ncbi.nlm.nih.gov/25243921/) at rank 5 lacked a country cue in the title. |
| W162 · dust storms from station records | 5 | Two terms matched at ranks 3 and 5. The closer country mention displaced [Mongolia](https://pubmed.ncbi.nlm.nih.gov/36745629/), chosen by D0. The [Mediterranean study](https://pubmed.ncbi.nlm.nih.gov/31978777/) mentioned meteorological parameters without establishing station records. [Iceland](https://pubmed.ncbi.nlm.nih.gov/28102779/) at rank 4 also qualified. |

The [reader checks](routing/eligibility.csv) intersect the eligible spans with the final reader's candidates, review, scope and site checks. They give an upper bound before the model selects a span. Three of four final reachable questions could pass these checks. There was no extra model attempt.

Two more unsupported D answers concerned W137 and W163. A study of [birds in parks](https://pubmed.ncbi.nlm.nih.gov/37127732/) supplied acoustic and habitat vocabulary for a question about bats. A [lidar methods study](https://pubmed.ncbi.nlm.nih.gov/29714234/) named a Saharan dust experiment but did not explicitly establish the requested transport analysis. The latter is a judgment call. Crediting it would add one success and remove one unsupported claim for both adaptive policies, leaving their paired difference unchanged.

**Decision.** The new selector explains and repairs the original decisions, but the live evidence does not justify promoting it. With only four reachable final questions and three changed choices versus D0, the effect remains uncertain. The next useful test would independently adjudicate applicability and separate matching of the requested population or method from detecting the location. Avoid tuning distance weights against these questions.

## Design, costs and verification

- The two waves covered 22 new families. Native live PubMed search returned 287 records (281 distinct) and 237 records (226 distinct). No publication overlapped earlier waves or the original 80 rankings. Four searches returned five items. I retained them, with no backfill. Unseen means unused in this project's development before each freeze. Pretraining exposure is unknown. Repeated publications within a wave and related questions within a family limit independence.
- The local model was Ollama 0.40.26 with `lfm2.5-thinking:1.2b-q8_0`, temperature 0, seed 183, context 4,096 and up to 128 generated tokens per call. Each question had one shared ranking. C opened the first two entries. D0 used the 1.0.2 selector. D used the revised selector. All three used the same reader within a wave, the same first open and the same selection prompt. C ignored the suggestion. Suggestions matched across arms on every new question.
- The 88 shared searches took about 270 seconds. There were 528 live trial opens and 526 model calls. Two W132 opens returned metadata only, so those policies skipped final reading. The runner made separate live Europe PMC lookups by PMID per policy and checked content hashes. The original protocol misstated access reuse. A timestamped correction in `first/access-note.md` predates trial execution. Search-provider internals remain opaque.
- One reviewer assessed abstracts by question and sorted publication ID without policy or outcome fields. I froze the opened labels before scoring and audited the remaining open-topic candidates separately with 109 and 87 extra fetches. The final audit covered 88 question–paper entries because W157 and W159 reused one publication. Labels require a relevant primary study with a verbatim country name or abbreviation. An inferred country, a program name, a background statistic, a different population or a related method alone does not qualify. No independent adjudicator was used.
- The archive contains the frozen source snapshots and digests, assignments, search rankings, review keys, per-family scores, traces and evidence packets. It omits raw abstracts and model transcripts. I checked every assigned run against its manifest, rankings, source versions and captured evidence positions. Nine batches totaling 728 runs and two availability tables reproduced from the archive. Model calls for replays and diagnostic probes are separate from live costs.

For offline reproduction, extract [trials.zip](routing/trials.zip) under `.deep-search/verification` and run from the repository root.

```powershell
$d = ".deep-search/verification"
uv run --offline python -m evaluation.web_score "$d/runs/live" "$d/first/live-key.json"
uv run --offline python -m evaluation.web_score "$d/runs/final-validation" "$d/first/audit-key.json"
uv run --offline python -m evaluation.web_score "$d/runs/transfer" "$d/transfer/live-key.json"
uv run --offline python -m evaluation.web_audit "$d/first" --validation
uv run --offline python -m evaluation.web_audit "$d/transfer" --validation
```

Use `first/replay-key.json` for each of the original three `replay-*` and three `final-*` batches named wave, reserve and extension. The scorer regenerates tables and checks packets. Repeating network requests can yield different rankings or texts.
