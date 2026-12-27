# Search evaluation

## Purpose

Determine whether adapting the next search to provenance improves decisions under a fixed budget.

## ADDED Requirements

### Requirement: Separate navigation, protocol and model evidence

The evaluation SHALL classify results as graph simulation, scripted protocol test or empirical model evaluation and identify the corpus, environment and version. Offline controls MUST run without inference, external research packages or paid APIs.

#### Scenario: Reproduce the original graph study

- **WHEN** running the preserved three-open diagnostic over all 120 orders per bundle
- **THEN** the report distinguishes 10,368 versus 7,200 weak-origin hits in 12,000 orders and 9,600 versus 8,064 control hits in 11,520 orders
- **AND** it reports the linear-chain tie and labels the figures navigation outcomes only

#### Scenario: A plausible but invalid protocol response

- **WHEN** a local scripted provider returns invalid data after a completion event
- **THEN** the result records whether the client or the local validator rejected it without inferring model reliability

### Requirement: Matched comparison

The primary comparison SHALL pair fixed search with evidence capture (C) and adaptive search with identical capture (D) for each question. It MUST hold source pool, initial order within a pair, model, tools, budget, output format and final reader constant. Evaluation MUST use the standalone bundle, isolate runs, randomize condition order and hide gold labels from retrieval and synthesis.

#### Scenario: Same questions and resources

- **WHEN** the evaluator generates a paired trial
- **THEN** only the routing policy changes between C and D and each starts without the other's notes
- **AND** the manifest identifies question family, seed, repeat, arm and resource settings

#### Scenario: Ranking interventions

- **WHEN** the suite varies the starting rank of a decisive source
- **THEN** C and D receive the same ordering within each pair
- **AND** results for high-ranked originals, copied evidence and linear chains remain separately visible

#### Scenario: Gold information exposed

- **WHEN** the agent can read scoring labels from fixture paths or metadata
- **THEN** the trial is invalidated and preserved in the run accounting

### Requirement: Include discrimination controls

The suite SHALL include repeated weak origins, independent measurements, sufficient single records, unknown origins, conflicting versions, dead ends, unreachable evidence and questions with no answer. It MUST distinguish missing evidence from faulty use of retrieved evidence.

#### Scenario: Blanket abstention

- **WHEN** a policy abstains on every case
- **THEN** its correct acceptance on independent controls is zero and it cannot qualify for advancement

#### Scenario: Evidence found but ignored

- **WHEN** a decisive observation was retrieved but the answer omits or misrepresents it
- **THEN** the evaluator records a use failure separately from retrieval failure

### Requirement: Predeclare the decision rule

Before confirmatory runs the evaluator SHALL freeze the holdout families, meaningful improvement, acceptance tolerance, sample plan, uncertainty procedure and missing-data rule. The primary metric SHALL be false corroboration among assigned weak-origin questions. Advancement MUST require improvement over C and preservation of correct acceptance on independent controls.

#### Scenario: Missing policy definition

- **WHEN** a confirmatory plan omits a meaningful gain, control tolerance, sample target, independent family count, decision bounds or missing-outcome rule
- **THEN** the evaluator refuses to label any result confirmatory

#### Scenario: Missing and repeated runs

- **WHEN** an assigned run crashes or has additional repeats
- **THEN** the report retains the original assignment, counts failures and aggregates repeats per question before estimating paired differences by family
- **AND** it shows how an adverse treatment of missing answers changes the decision

#### Scenario: Attrition reverses an apparent gain

- **WHEN** C falsely corroborates three of ten weak questions and D falsely corroborates one of ten with three additional missing D outcomes
- **THEN** the reported reduction is 20 percentage points before adverse assignment and negative 10 points after it
- **AND** the apparent improvement cannot qualify D for advancement

#### Scenario: Equality at the threshold

- **WHEN** either required lower confidence bound equals its predeclared boundary
- **THEN** the evaluator returns inconclusive and cannot advance D

#### Scenario: Exploratory evidence only

- **WHEN** only a calibration pilot or graph simulation has been run
- **THEN** the outcome remains exploratory and cannot qualify the policy for advancement
