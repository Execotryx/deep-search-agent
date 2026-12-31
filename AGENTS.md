# Deep Search maintenance

The [observation comparison](evaluation/web_observation.md) reserves W1329–1648. Treat all questions and ranked publications through this wave as seen. Retain the 1.0.10 freeze and first captures. Challenge topic-independent grammar with controls, separate observations and source-defined terms across fields. No topic lists or hardcoded synonym pairs. Compare the two selectors with first-paper proofs fixed and compare readers on identical inputs. Review issued passages independently of matching offsets.

The [linked evidence comparison](evaluation/web_linked.md) reserves W1057–1328. Treat all waves through W1328 and their ranked papers as seen. Preserve the frozen 1.0.9 code and first attempts. Test linked observations with swapped countries, competing cohorts including unlocated groups, measurement methods, site roles and ambiguous references. Verify the wording and original offsets for each country before selecting its proof. Compare selector and reader effects separately.

The [study role comparison](evaluation/web_roles.md) reserves W801–1056. Treat these questions and all earlier waves as seen for future experiments. Keep the frozen 1.0.8 sources, assignments and rankings intact. Test country roles, modifiers, measurement units, negation and article-local definitions with independent positive and negative examples. Verify original offsets, including definitions, after any changes to the reader.

The [passage comparison](evaluation/web_passages.md) extends the seen set through W800. Preserve the 1.0.7 frozen run when testing changes. Keep wording suggestions question-only, bounded to a single reciprocal substitution and recorded. Require a literal site and measured subject in each source before declaring either a shared or a distinct country. Test both acceptance and refusal on unrelated examples.

If a live provider fails, preserve all original attempts. [Direct PubMed repetition](evaluation/web_pubmed.py) uses a new directory, the full frozen assignment list, separate evidence captures and a post-trial audit. A repeat using the same web rankings measures sensitivity to source availability and formatting. Never pool it with a first pass or count it as a new set of questions.

The [evidence binding test](evaluation/web_binding.md) extends the seen set through W560. Use [the current investigation](openspec/changes/add-deep-search-agent/evidence-binding.md) for the study-country checks. Run the three-arm comparison on a new frozen set only. Preserve both site and subject offsets in geographic evidence packets and validate those offsets against each authorized capture. Keep country recognition separate from determining what a study measured.

See the [routing protocol](evaluation/routing_protocol.md), [first follow-up](evaluation/routing_transfer.md), [adaptive first open](evaluation/web_generalization.md) and [release check](evaluation/web_release.md). Keep the 1.0.2 selector in evaluation only. Test ranking and evidence acceptance separately with invented examples. Freeze new questions, code, assignments and settings before search. Exclude previously ranked publications. Archive the first pass before changing anything.

In geographic trials, C uses ranks one and two, D0 adapts only the second open and D can also adapt the first. Use a common reader and record both ranks. Score different-country and same-country errors separately. Run `evaluation.web_diagnostics` offline on complete matched groups with both review keys and the locked-first diagnostic.

For live web tests follow [the paired protocol](evaluation/web_protocol.md). Keep public search rankings shared across arms, skip snippets and use checked PMID opens. Save original trials before retesting. Keep blind location reviews, post-trial availability audits and model inputs separate. Never count a replay as unseen.

The opt-in live evaluation runs with local Ollama on pinned public abstracts. Keep keys and publication metadata outside the plugin. Check frozen revisions, arm parity, captured spans and unsupported acceptances when changing the pair reader. Preserve first attempts separately from retests.

Use the active OpenSpec change in `openspec/changes/add-deep-search-agent`. Keep the agent thin and all six skills self-contained. Change runtime code under `.agents/skills/deep-search/scripts`. Bundle only local resources. Keep both v1 schemas byte-identical to the contracts. Never ship answer keys, evaluation labels, run journals or external research packages in the plugin.

Keep controlled admission transactional and hosted totals advisory. Test disclosure, recovery, scope and support independently. Preserve the original research archive. Run `uv run pyright` after Python changes, `uv run pytest`, the example checks and strict OpenSpec validation. Run the archived controls when changing routing, packaging or protocol behavior. Record changes in a dated Markdown file under docs using dd-MM-yyyy-HH-mm-ss.
