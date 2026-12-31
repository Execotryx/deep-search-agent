# Which study site supports this measurement?

* **Author:** Execotryx
* **Date:** 2026-12-30

## Overview

A paper can describe two study populations and measure the requested outcome in only one. The [current reader](.agents/skills/deep-search/scripts/deepsearch/support.py#L250) chooses a site for each country, pools subject evidence across the abstract and gives every country the same citations. A researcher can therefore receive a plausible comparison backed by the wrong population.

The [proposal](openspec/changes/add-deep-search-agent/linked-evidence.md#hypothesis-for-review) is to offer a country only when a reviewer can trace the measurement to that study site in the original abstract. Keep the existing criteria for indirect measures and the same search budget.

## Analysis

**The previous misses have several causes.** In the [1.0.8 trial](docs/role-evidence.md#live-comparison-on-unseen-questions), adaptive policy D opened 14 eligible pairs and supported four different-country answers. It also issued one unsupported different-country and one unsupported same-country decision. Among papers in the ten unused pairs, eight lacked acceptable site evidence and nine lacked required wording. Three failed both checks. A stronger link cannot supply missing words and may discard valid implicit connections.

**Two problems block release.** First, a stronger but unrelated site mention can displace the one tied to the measurement. Second, the [wording check](.agents/skills/deep-search/scripts/deepsearch/support.py#L361) tests the first country's evidence and credits every country. Once citations differ, that can make the result depend on country order.

Consider an invented abstract. “We recruited the Ash cohort in Ghana and the Pine cohort in Kenya. We measured sleep duration in the Ash cohort.”

| Change to the example | Countries supported for sleep duration |
| --- | --- |
| Original wording, in either site order | Ghana only |
| Change the measured cohort to Pine | Kenya only |
| Say “in both cohorts” | Ghana and Kenya, still one publication |
| Say “in one cohort” without identifying it | Neither |
| Keep the original but restrict the question to Kenya | Neither. The restriction cannot transfer the Ash result to Pine. |

**How to preserve evidence across sentences**

1. **Separate the checks.** Split the abstract once and retain each site mention and observation. A background clause can define a place without establishing where sampling occurred. Keeping candidates until their roles are clear costs memory.
2. **Use a common reference.** Connect the measurement to its site through a study action, an explicit setting or an unambiguous reference to the same place or sample. Check competing populations before filtering to a requested country. Require all subject constraints within the connected evidence. Rank only complete matches. Limit the references followed to avoid trying every sentence combination. Some implicit links will remain unresolved.
3. **Filter before calling the model.** Check the proposed word against each country's own methods or findings. A definition alone cannot qualify. Only if at least one country qualifies, ask once whether the replacement maps back to the original word. This adds local checks and avoids per-country model calls.

The ideal result is one reproducible proof per offered country. Preserve the original country match and character positions for the site, measurement, connecting passages and any local definition. A reviewer should be able to recover each passage from the authorized capture. Two distinct primary reports must each pass. Different countries answer the open question, a shared country provides partial evidence, and missing support on either side means `unknown`.

## Goals vs. Non-Goals

* **In-Scope Goals** — Reuse the common reader, evidence packet and final verifier. Preserve the existing offset conventions and both v1 schemas. Keep at most four question-only suggestions, one recorded reciprocal substitution and no new model calls during verification.
* **Out-of-Scope Non-Goals** — No changes to proxy eligibility, selectors or search limits. No topic exceptions, inferred countries, extra model pass or retuning on previous waves.

## Alternatives Weighed

| Alternative | Reason to keep it as a control or set it aside |
| --- | --- |
| Leave 1.0.8 unchanged | Essential baseline. It can still assign one population's outcome to another. |
| Accept more site mentions without linking them | In a [separate replay](openspec/changes/add-deep-search-agent/linked-evidence.md#research-investigator-challenge) of 4,655 entries before model selection, approved matches rose from 392 to 402 and entries with unapproved options from 73 to 75. Both unsupported decisions remained possible. |
| Require one sentence or adjacent sentences | This loses a [documented nonadjacent reference](tests/test_support.py#L37) and cannot distinguish unrelated clauses in a single sentence. |
| Broaden synonyms or change ranking first | Either changes a separate cause of misses. Neither establishes which population supplied a measurement. |

## Key Decisions & Staging for Next Steps

1. **Test the proposed boundary.** Pair each positive with an invented change to the place, population, outcome or study role. Include repeated locations, negation, competing definitions, units, natural ranges and recommendations. Reverse country order with a suggestion that qualifies for only one site. Verify offsets and both comparison types.
2. **Isolate the effect.** Compare 1.0.8, separate extraction alone and extraction plus linking on identical captures and recorded suggestions. Count approved options gained and lost, unapproved options and usable pairs. Record overlapping site, subject and link failures separately from checks skipped, missing captures, model abstentions and final refusals. Keep diagnostics outside the plugin.
3. **Decide before freezing.** Specify which indirect references qualify and how many lost valid options are acceptable for fewer unsupported ones. Keep the baseline if the added rules show no defensible benefit. Pin one reader revision through selection, model input and verification. Preserve old keys, archives and interrupted attempts separately. Roll back the whole reader between runs if needed.
4. **Test generalization once.** Follow the [paired protocol](evaluation/web_roles.md). Use 68 families, with 204 open and 68 country-restricted questions. Freeze questions, code, settings, order and publication exclusions before search. One shared search per question and two charged opens per policy give 272 searches, 816 assignments and up to 1,632 charged opens. Preserve failures and audit remaining open-question candidates after the trial.

Fixed C takes the first two papers. D0 can change the second and D can change both. [The first paper's accepted countries affect the next choice](.agents/skills/deep-search/scripts/deepsearch/abstracts.py#L101). Log both ranks and repeat the offline comparison with the first rank fixed. Lock the blinded review keys before comparing policies. Report eligible pairs opened, supported answers, unsupported shared and distinct decisions, abstentions and costs separately for open and restricted questions. Distinguish charged opens from provider requests and record model calls, tokens and timing.

All seven EGM reviewers completed the [hypothesis review](openspec/changes/add-deep-search-agent/linked-evidence.md#hypothesis-for-review). The replay findings were added during review and were available to only part of the group.

## Refined evidence rules for review

A country qualifies only for a specific observation. Check the countries and study groups in the unfiltered abstract first. If the question names one country, restrict the completed proofs at the end. A place in a citation, background population, comparison, range or recommendation is never itself a study site.

| Evidence in the abstract | Proposed decision |
|---|---|
| An author reports a measurement in a named country. A second clause attributes a different measurement to another country. | Keep the first country for that measurement. Use each clause's own source offsets. |
| The report identifies one study setting or sample and gives results separately. | Retain the setting when there is one compatible study population and no competing observation or site. Distance between sentences alone proves nothing. |
| A named site is located in a country and the authors later measure the outcome at that same named site. | Require the same distinctive name in an affirmative study statement and a unique mapping. Include both passages. A city alone is insufficient. |
| Two or more populations are present and a result names one. | Require a unique explicit reference such as a cohort name. Reject ambiguous repeated names, proximity, “there” and “one group”. |
| The outcome explicitly covers every listed site or both of two cohorts. | Apply it to exactly that set. A statement of common coverage cannot bridge competing or missing groups. |
| Only a proposed alternative word provides the outcome. | Check the term in each site's own methods or results before the existing reciprocal check. A definition, recommendation or another site's words cannot qualify. |
| Measurement wording varies or describes a proxy. | Keep the existing eligibility standard. Allow transparent surface variants within the measured subject. Preserve mandatory modifiers, methods and outcomes. Never treat mere topic similarity as an observation. |

**What could disprove the change.** Require the invented examples to survive changes in country order and to fail when the connecting name, study role or outcome is removed. Compare with 1.0.8 and unrestricted site extraction on the same earlier papers. Investigate every lost previously supported D pair. Reject a change that increases unapproved options without any reduction in unsupported comparisons, or that recovers no eligible pairs while losing valid ones. Report whatever the unseen comparison shows without tuning.

These refinements follow the first seven reviews. For the forward test use the [68-family protocol](evaluation/web_linked.md) with 272 new questions, 816 assignments and up to 1,632 charged opens.

## Round 2 consensus

**The rules need three clarifications before implementation.** Keep separate setting and result statements for one compatible sample. Require each offered country to support the full observation, including its method and modifiers.

1. **Count competing groups before filtering.** Include groups without a named location and groups sharing a site. If Ash spans Ghana and Kenya, measuring an unspecified Ash subset establishes neither country. Require a unique site for the observation or explicit coverage of the identified set.
2. **Apply “both” or “all” to the action it describes.** Interviewing both groups and monitoring only Ash supports monitoring in Ash alone. Two cohorts at one named site can form a distinct set within a larger study. When membership is ambiguous, abstain. Even in a single cohort, sensor data on activity and diary data on sleep cannot prove sensor-measured sleep.
3. **Check wording on each observation before choosing a proof per country.** Keep the existing missing-word rule and single reciprocal check. Reverse both site and passage order in tests. Verify the original connecting passages and distinguish missing replay inputs from failed checks.

The [68-family protocol](evaluation/web_linked.md) governs the forward run. Test these clarifications on invented and matched examples before freezing.

**Review status** — All seven fresh reviews completed with all assigned readings. They covered design, codebase details, simplicity, comprehension, implementation readiness, maintainability and inventive alternatives.
