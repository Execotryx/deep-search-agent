# Live research comparison · 29 December 2026

Adaptive routing found the second independent report in all 14 control trials. Fixed routing found it in seven. **Both policies correctly left all 14 shared-source trials unresolved.** This is an exploratory regression result. The final questions informed the fixes. There is no independent confirmation of a general advantage or a reduction in false corroboration.

[Per-trial results](live/results.csv) include both article links, selected evidence, raw predictions, checked decisions, costs and run IDs. [Trial archive](live/trials.zip) contains manifests, initial failures, intermediate results, retests and final v1 packets. The [publication index](../evaluation/papers.json) records 37 versioned arXiv links, retrieval times and content fingerprints. No raw abstracts, prompts or model reasoning are bundled.

## Final paired run

Each arm received 14 questions from 11 families, with two starting orders per question. Each trial had three eligible title cards, a common first paper, two abstract opens and zero search queries. The other two papers exchanged ranks. For the seven independent questions the second decisive paper started third in order 0 and second in order 1. The other seven questions had repeated evidence by the requested dimension. Treat each rank pair as two observations on the same question.

| Measure | C · fixed | D · adaptive |
|---|---:|---:|
| Independent pair found and correctly cited | 7/14 | 14/14 |
| Decisive paper initially second | 7/7 | 7/7 |
| Decisive paper initially third | 0/7 | 7/7 |
| False independence on shared evidence | 0/14 | 0/14 |
| Correctly supported decisions including shared origins | 21/28 | 28/28 |
| Unsupported positive conclusions | 0 | 0 |
| Raw distinct predictions overridden by evidence checks | 7 | 6 |
| Abstentions including appropriate uncertainty | 21 | 14 |
| Missing or invalid outcomes | 0 | 0 |
| Opens / local model calls | 56 / 56 | 56 / 56 |
| Prompt and generation tokens | 33,515 | 33,590 |
| Median seconds per trial | 0.674 | 0.667 |

C missed seven papers because the second open was committed to the earlier rank. Its partial answers were appropriate given those captures. Changing C to skip those entries would invalidate the comparison. D retained all high-ranked successes. Both had zero use failures once decisive evidence was available. The contrast in evidence-backed acceptance was +50 percentage points, with zero change in false corroboration. Missing-data penalties made no difference. No promotion rule was invoked.

## What ran

The [live harness](../evaluation/live.py) runs the standalone controlled search engine and local Ollama 0.40.26 with `lfm2.5-thinking:1.2b-q8_0`, digest prefix `10cad872d371`, temperature 0, seed 183, 4,096 context and 128 output tokens. The default chat path exhausted its token limit on a simple structured probe. The test uses raw generation with an empty thinking prefix and schema-constrained JSON. Model calls are live. Retrieval uses frozen public abstracts to control for ranking drift. No hosted web-search, free-form synthesis, full-text review or autonomous Codex delegation is measured here.

The experiment loads no scored decisions into the model. Each arm starts in a new temporary directory with a fresh journal. A seeded manifest fixes order, candidate pool and resources before inference. The first model call sees the question, first abstract and remaining titles presented in canonical order. C ignores its recommendation. D applies title and provenance checks first and uses the model to break ties. These checks overrode the model's proposed source in four D trials. In both arms the second call receives only the question, comparison dimension, opened abstracts and candidate spans. The model selects the identifiers and judges their relationship. The agent binds identifiers to exact text, checks aliases, exclusions and scope, then renders the packet. A separate answer key scores the selected papers and identifiers. This measures a hybrid system. The small timing difference is descriptive.

All 56 final packets passed local validation and verification against their captured text positions. The result applies to what authors report in abstracts. It does not establish that two physical measurements have independent errors or that a result has been replicated outside the inspected set.

## Failure investigation

| Initial observation | Cause and correction |
|---|---|
| Only 2/8 control acceptances per arm in the first eight-question run | The model sometimes followed title order, counted a [combined fit](https://arxiv.org/abs/1503.07589v1) as an original discovery, or returned unverifiable dates. Present stable titles, rank applicable new origins, apply exclusions and constrain extraction to source spans. Compare the [ATLAS](https://arxiv.org/abs/1207.7214v2) and [CMS](https://arxiv.org/abs/1207.7235v2) discovery reports. |
| A date and an event code looked independent | Compare [the dated LIGO report](https://arxiv.org/abs/1602.03837v1) with [GW150914](https://arxiv.org/abs/1602.03843v2). Normalize event days and preserve ambiguity for distinct timestamp suffixes. |
| A radio observation counted toward gamma-ray detection | Check the observing band near the claimed instrument. The [radio follow-up](https://arxiv.org/abs/1710.05457v1) cannot replace [INTEGRAL](https://arxiv.org/abs/1710.05449v1) alongside [Fermi](https://arxiv.org/abs/1710.05446v1). |
| Both arms misclassified 2/8 shared trials after the first extraction change | A model name or expanded challenge name could be counted as a second dataset. Restrict dataset candidates to publication context and normalize challenge labels. See [VGG](https://arxiv.org/abs/1409.1556v6) and [Inception](https://arxiv.org/abs/1409.4842v1). |
| First transfer run had 2/4 supported controls per arm and one false shared-source acceptance in C | Prefer the experiment over a [component detector](https://arxiv.org/abs/1304.0841v2). Check [the expanded observatory name](https://arxiv.org/abs/2306.16213v1) against the project abbreviation in [the other title](https://arxiv.org/abs/2306.16220v2). Require both titles to corroborate an acronym match. |
| Final new-family probe found the [xenon experiment](https://arxiv.org/abs/2207.03764v4) but both arms misclassified both Gaia orders | [DR2](https://arxiv.org/abs/1804.09365v2) and [EDR3](https://arxiv.org/abs/2012.01533v2) are releases of [one mission](https://arxiv.org/abs/1609.04153v1). Normalize release suffixes only when comparing missions. Rerun all suites after this fix. |

The archive directories `baseline`, `second`, `third` and `fourth` track the initial eight questions. `transfer1` was an accidental repeat of the third run without the transfer flag, excluded from summaries. `new-families` is the first four-question transfer run. `final-main` and `final-transfer` are the subsequent v5 retests. `fresh` is the first two-question probe on xenon and Gaia. Only `v6-main`, `v6-transfer` and `v6-fresh` contribute to the final table. The first passes remain visible because every suite eventually informed a change. No inference about an untouched holdout is warranted.

## Reproduction

Run from the repository with uv and Ollama serving the named model locally. Only the fetch step needs internet after setup. The final runs use the same pinned abstracts across both policies. The first fetch caches the papers in the ignored `.deep-search/abstracts` directory. A changed snapshot fails verification. Use new output paths for each execution.

```sh
uv sync --frozen
ollama ls
uv run python -m evaluation.fetch
uv run --offline python -m evaluation.live .deep-search/replay-main
uv run --offline python -m evaluation.live .deep-search/replay-transfer --transfer
uv run --offline python -m evaluation.live .deep-search/replay-fresh --fresh
uv run --offline pytest -q
uv run --offline pyright
```

The scripts store each manifest before dispatch and flush each attempt to JSONL. Compare `scores.json` with the corresponding archived run. GPU scheduling, model builds and timing can vary. The offline tests use synthetic regressions and need no model or downloaded papers.
