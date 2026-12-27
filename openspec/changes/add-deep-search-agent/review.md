# Review of the implementation proposal

**28 December 2026** · Five rounds of critique and revision. The same reviewer checked the proposal against counterexamples, schema mutations and the original research controls. These are specification checks. No proposed agent was run.

| Round | Finding | Correction and check |
|---|---|---|
| 1 · Independence and permissions | Omitted and empty source scopes could be conflated. A caller could assume a special interface or broaden access. | Defined an anonymous public request, explicit empty scope, allowlisted source sets and refusal of unknown fields. Added clean-install, decoy and removal scenarios. The request examples reject callbacks, wildcard scope and caller identity fields. |
| 2 · Contradictory outputs | The first schema accepted a complete result with gaps, unsupported claims without evidence and unknown costs under enforcement. | Added state constraints and separate local reference and support checks. The narrow timing question can be complete while causal attribution remains unresolved. The examples also demonstrate how a false independence label can pass a structural check. |
| 3 · Interruption and budget boundaries | Two requests could spend the last unit. A late response could change an interrupted attempt. A depleted query budget could incorrectly prevent a known source open. | Added atomic admission, explicit zero limits, isolated counters, terminal attempt handling, ownership checks and ordered stop reasons. Expanded example checks for blocked evidence and advisory versus enforced budgets. |
| 4 · Evaluation bias | A policy missing three out of ten answers could claim a 20-point improvement that becomes a 10-point loss under adverse assignment. | Required paired accounting, separate independent controls, family-level uncertainty and the adverse comparison. Recomputed the reversal and reran all three scripts in the original archive. Their outputs matched the saved results byte for byte. |
| 5 · Reproducibility and disclosure | The example packets referred to input records without supplying the records. A confidential question could also escape through the packet header. | Added the two-record synthetic corpus, checked source locations against the expected packet and specified withholding unsafe output. Verified the planning artifacts and a disposable archive merge. |

## Validation record

OpenSpec CLI 2.4.2 passed strict change and project validation on the initial draft and after each round. The final change covers five new capabilities, 26 requirements and 68 scenarios. All four planning artifacts are ready. All 19 implementation tasks remain open.

The [example checks](check_examples.py) validate both Draft 2020-12 contracts and exercise seven test groups. Run the [repository commands](../../../README.md#validate-the-proposal) for the current result. The checks do not implement provenance inference, field-level permission enforcement or crash recovery. Those behaviors have explicit acceptance scenarios.

A separate disposable copy was archived to check how the proposed deltas become five main specs. All five passed strict validation there. The repository retains the active change for implementation. No empirical performance claim or shipping decision follows from these checks.
