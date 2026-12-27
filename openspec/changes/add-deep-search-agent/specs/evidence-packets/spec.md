# Evidence packets

## Purpose

Give any reader a verifiable account of each conclusion, its provenance and the questions left open.

## ADDED Requirements

### Requirement: Versioned result

A successful investigation SHALL return a self-contained answer with inline evidence references and a packet conforming to the version 1 contract. It MUST identify scope, source restrictions, mode, budget use, stop reason, method use, claims and gaps. Partial results MUST remain visibly partial in both representations.

#### Scenario: Joint change and unresolved attribution

- **WHEN** the caller asks if caching alone halved runtime and the only measurements are 8 seconds with both features off and 4 seconds with both on
- **THEN** the answer may report a twofold speedup for the observed pair with a citation
- **AND** the packet separates this from the unresolved effect of caching alone and names the missing comparisons

#### Scenario: Same data, narrower question

- **WHEN** the question asks only how the two recorded runtimes differ
- **THEN** the comparison can be complete with no unresolved causal claim or gap

### Requirement: Consistent claim and result states

A complete packet MUST contain only supported or refuted claims, a sufficient stop and no gaps. A partial packet MUST identify a gap, an unresolved or conflicted claim with a next check and a non-sufficient stop. A refutation MUST cite contrary evidence. Failure to find support alone cannot refute a claim.

#### Scenario: False completion

- **WHEN** a result is marked complete while a material effect remains unresolved
- **THEN** the local check rejects that combination even when the remaining citations resolve

#### Scenario: Missing evidence

- **WHEN** no allowed source contains the requested observation
- **THEN** the workflow returns a partial answer with a next check and no invented source or refutation

### Requirement: Check the material actually accessed

Each decisive observation SHALL identify its source, exact locator, retrieval time, source date or version when known, conditions, capture method and permitted evidence. A snippet, inaccessible record or activity event MUST NOT establish a substantive finding. An abstract can establish only what the abstract reports.

#### Scenario: Full text inaccessible

- **WHEN** the available abstract reports an effect without a subgroup analysis
- **THEN** the agent can attribute the reported effect to the authors and leaves the subgroup unresolved

#### Scenario: Citation without supporting content

- **WHEN** a result links an unavailable page as sole support
- **THEN** validation declines the positive finding and reports the missing evidence

### Requirement: Track dependence per claim

For each claim the packet MUST connect supporting and contrary observations to their origins and explain the independence dimension. It SHALL distinguish shared, independent, single and unknown origins. Multiple URLs, authors or publications alone MUST NOT establish independence.

#### Scenario: One source mixes original and copied data

- **WHEN** a paper repeats run E1 and also measures E2 independently
- **THEN** the repeated observation retains E1 and the new observation can carry E2
- **AND** using the same dataset remains visible when assessing independence of data collection

#### Scenario: Unknown lineage

- **WHEN** two reports have no traceable experimental origin
- **THEN** the replication claim remains unresolved even if both URLs are valid

#### Scenario: Contradictory results

- **WHEN** two applicable observations conflict without an explanation
- **THEN** the packet links both and the answer discloses the conflict without declaring a winner

### Requirement: Referential integrity

Every material answer citation MUST resolve to one claim in the current run. Each observation MUST resolve to its accessible source. A claim MUST list exactly one provenance path for each linked observation and no extra paths. Paths MUST start with the observation's source, use only recorded sources and distinguish a traceable origin from unknown lineage.

#### Scenario: Two IDs for the same origin

- **WHEN** both supporting paths end at the same run E1 but the claim labels them independent
- **THEN** the local check rejects the claim even when the JSON has valid types

#### Scenario: A paper corrects its earlier result

- **WHEN** a correction supersedes the earlier figure for the same scope
- **THEN** the report keeps the superseded observation with its scope and cites the correction for the current finding
- **AND** if applicability is uncertain, it reports a conflict with both observations

### Requirement: Validate before release

The workflow MUST reject malformed packets, unsupported versions, duplicate record identifiers, unresolved references, inadmissible observations and inconsistent terminal states before trusted use. A critical claim MUST receive a separate support check against captured or reopened evidence. Passing a structural test alone cannot verify interpretation.

#### Scenario: Provider sends a malformed final answer

- **WHEN** a provider reports success but its final object lacks required fields
- **THEN** the workflow records an invalid result with a useful diagnostic and withholds the malformed packet

#### Scenario: Structurally correct overclaim

- **WHEN** a citation resolves to the two-feature timing comparison but the answer credits only caching
- **THEN** the support check requires correction or marks the attribution unresolved before release

#### Scenario: Result disagrees with durable records

- **WHEN** a shape-valid result claims two opens against a one-open limit, uses an unapproved source or changes the question
- **THEN** the runner withholds trusted output and records the mismatch

#### Scenario: Instruction-only client

- **WHEN** no local validator can run
- **THEN** the workflow labels the result unchecked outside the candidate packet and never presents it as mechanically validated

### Requirement: Minimal retained evidence

The workflow SHALL respect storage and disclosure restrictions independently of read permission. It MUST exclude secrets, private reasoning and unrelated session content from all saved or shared outputs, and mark unavailable captures explicitly.

#### Scenario: Reading is allowed but redistribution is prohibited

- **WHEN** a restricted source is read for an authorized task
- **THEN** the exported result omits prohibited content and identifies any resulting verification gap without claiming exact replay

#### Scenario: The question itself is confidential

- **WHEN** a required packet field would expose private information to an unauthorized recipient
- **THEN** the workflow withholds the packet and returns a safe diagnostic that does not repeat the restricted value
