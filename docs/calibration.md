# Evaluation · 28 December 2026

## Scripted controls

[The evaluator](../scripts/evaluate.py) assigns C (fixed ordering with evidence capture) and D (adaptive ordering with the same capture). The 12 synthetic questions have ten families, two repeats and two arms, for 48 assigned runs. Within each pair, the source pool, initial order, reader, tools, output and limits match. Each has two query units and two opens. The seeded order of the arms varies. The reader receives a fresh request and local corpus with opaque locators. The answer key stays with the scorer. Unknown metadata, label-bearing paths and resource drift invalidate the trial.

Run `python3 -B scripts/evaluate.py > calibration.json` to capture the complete manifest, assignment digest, run IDs, outcomes, counts and elapsed time. The [compact record](checks/calibration.json) preserves the plan, assignment digest, environment, both-repeat report and first-repeat observations. Timing and random run identifiers are omitted. No model tokens were observed.

| Measure | C | D |
|---|---:|---:|
| False independent corroborations on copied evidence, by question | 0/2 | 0/2 |
| Correct, evidence-backed acceptances on independent controls, by question | 1/2 | 2/2 |
| Missing answers across all repeats | 0/24 | 0/24 |
| Runs missing at least one decisive record, including the blocked case | 8/24 | 2/24 |
| Runs missing or misusing a fully retrieved decisive set | 0/24 | 0/24 |
| Queries spent | 30 | 32 |
| Opens spent | 38 | 38 |

The independent case with a decisive record initially third distinguished the policies. Both passed when it ranked second. Both abstained on unknown origins, dead ends, an inaccessible source and no answer. The single authority, version and conflict controls passed. C missed the decisive source on the three-record chain. The weak-origin error rate did not improve. These differences describe this synthetic reader on specific fixtures. The two repeats are deterministic and add no independent families. Keep the results exploratory.

## Confirmatory safeguards

The validator requires frozen holdout families disjoint from calibration, a corpus hash, model, target size, minimum families, repeats, seed, operation limits, positive practical gain, nonnegative control tolerance, confidence level, resample count, lower percentile convention and adverse missing rule. Freeze the plan and assignment digest externally before opening a holdout. The scorer compares the supplied digest. It cannot attest to the preregistration date or independently authenticate external scores. There is no live model backend in the calibration command.

For each planned question average the assigned repeats. Weight questions equally. Compare C minus D false corroboration on weak cases and D minus C evidence-backed acceptance on independent controls. Resample whole families with replacement, keeping both arms and all repeats together. Use the sorted lower order statistic at zero-based index `floor((1 − confidence) × (resamples − 1))`. Missing outcome strata or insufficient families prevent advancement.

On the adverse pass score missing D as a false corroboration and missing C as no error on weak questions. On independent controls credit missing C with acceptance and missing D with zero. Three false corroborations for C versus one for D in ten assignments yields a 20 percentage point reduction. Three more missing D outputs reverse it to −10 points. Both lower bounds must strictly exceed their thresholds in both analyses, with nonzero D control acceptance, no protocol failures and every assignment accounted for. Extra repeats cannot improve the estimate. Even a passing empirical result only recommends review. [Tests](../tests/test_evaluation.py) exercise the arithmetic with synthetic inputs.

## Original graph simulation and protocol probe

Extract the [original archive](../deep-search-checks.zip) to a temporary directory, enter its `deep-search-checks` folder, and run the following.

```sh
python3 -B replay.py > rerun.json
python3 -B policies.py > routing.json
python3 -B probe.py > protocol.json
cmp replay-results.json rerun.json
cmp policy-results.json routing.json
cmp probe-results.json protocol.json
```

All three files matched byte-for-byte on this machine. The CLI version was the same as the archived version. At three opens, following references reached the weak origin in 10,368 of 12,000 orders versus 7,200 by rank. Control hits were 9,600 versus 8,064 of 11,520. The linear-chain subset tied at 2,448 of 4,080. These are navigation results. They measure neither independence judgments nor the shipped reader.

The scripted protocol probe forwarded a schema and returned a completed turn even for a malformed final object. The local checker rejected it. Search and open events contained no page data. The implementation therefore requires independent capture and review before trusting a hosted result.
