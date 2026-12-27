# Adaptive retrieval

## Purpose

Choose what to look up next from evidence gaps and explain why an investigation stopped.

## ADDED Requirements

### Requirement: Search for missing evidence

The workflow SHALL identify each material claim, its scope and the observation that could settle it. Each retrieval SHALL be associated with an unresolved claim and a purpose such as resolving identity, finding an original, checking independence, challenging a claim or checking coverage.

#### Scenario: An apparent version conflict

- **WHEN** a changelog describes version 2 and a test describes version 1
- **THEN** the workflow keeps the versions distinct and seeks evidence for the requested version

#### Scenario: A causal claim exceeds the measurements

- **WHEN** a comparison varies both caching and batching
- **THEN** the workflow seeks measurements varying each alone before attributing the change to either

### Requirement: Trace relevant references selectively

The workflow SHALL prioritize a reference that can fill a named gap, retain other promising primary candidates and skip known cycles. It MUST reconsider the next hop after an intermediary contributes no new observation. A shared citation alone SHALL NOT establish authority or independence.

#### Scenario: Copies refer to one experiment

- **WHEN** three pages cite the same measured result
- **THEN** the workflow seeks the original experiment and, for a replication claim, a distinct measurement
- **AND** it does not count the three pages as three replications

#### Scenario: A chain distracts from a known original

- **WHEN** opening A then intermediary B reveals another summary C but a matching primary record R is still available and one open remains
- **THEN** the workflow spends that open on R

#### Scenario: A circular reference

- **WHEN** A cites B and B refers back to the same version of A
- **THEN** the second reference does not trigger a repeat open and the workflow considers another route

### Requirement: Test counterevidence and coverage

The workflow SHALL reserve a query for a material dispute when feasible, look for corrections or incompatible observations and preserve unresolved disagreements. An exhaustive list MUST have an explicit universe, inclusion criteria and a checked coverage reference.

#### Scenario: A later correction

- **WHEN** the original report has a correction applying to the requested version
- **THEN** both records remain linked and the answer states which finding the correction changes

#### Scenario: A list has no known denominator

- **WHEN** the search finds qualifying examples without an authoritative index or reconciled enumeration
- **THEN** it labels the result partial and explains what remains uncounted

### Requirement: Bounded termination

The workflow SHALL retire a claim when supported or refuted within scope, blocked, or unchanged after two distinct consecutive unproductive approaches. It MUST pursue other viable claims within the remaining budget. The result SHALL give a stop reason and a next check for each open material gap.

#### Scenario: New URLs yield no new evidence

- **WHEN** a search by result and a search by method add only copies of the same experiment
- **THEN** the workflow marks the replication question unresolved and proceeds to any other viable claims
- **AND** it does not conclude that no replication exists

#### Scenario: Retry is not a new approach

- **WHEN** a timed-out query is retried using the same evidence route
- **THEN** the retry consumes budget but does not count as a second distinct approach

#### Scenario: Positive progress resets the count

- **WHEN** a new source resolves the version or supplies a relevant new observation after a fruitless approach
- **THEN** the no-progress count resets for that claim alone

#### Scenario: Narrow question settled

- **WHEN** a versioned original record directly answers a question about its own contents with no outstanding conflict
- **THEN** the workflow can stop without spending the remaining budget on duplicates
