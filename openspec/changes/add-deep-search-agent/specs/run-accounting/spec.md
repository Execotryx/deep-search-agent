# Run accounting

## Purpose

Keep the cost and outcome of each search attempt visible through retries, follow-ups and interruptions.

## ADDED Requirements

### Requirement: Shared retrieval budget

A run SHALL use one nonnegative integer limit per operation type. Defaults are six individual queries and twelve individual source opens. Each dispatched attempt, including a retry or failed operation, MUST cost one corresponding unit. All bundled methods, retries, restarts and follow-ups for that run SHALL share the same totals.

#### Scenario: Oversized query batch

- **WHEN** a caller proposes three queries with two query units left
- **THEN** a controlled runner rejects the entire batch before dispatch with no debit
- **AND** the caller can submit a smaller batch within the remaining allowance

#### Scenario: A failed open

- **WHEN** the last permitted open fails
- **THEN** the failure remains counted and a retry is declined
- **AND** the answer reports the inaccessible source without inferring what it contains

#### Scenario: Zero limits are intentional

- **WHEN** a caller sets both limits to zero with no evidence already supplied
- **THEN** the workflow dispatches nothing, reports a budget stop and leaves the claim unresolved

#### Scenario: Query limit depleted with a known source

- **WHEN** no query units remain but an allowed direct primary record is known and an open remains
- **THEN** the workflow can still inspect the record and finish if the result settles the question

### Requirement: Atomic admission

A controlled batch MUST be admitted as a whole against both limits. Each admitted operation receives an attempt ID and a durable debit before any dispatch. Rejected operations SHALL leave counters unchanged. A missing outcome after reservation SHALL remain charged even if dispatch cannot be established.

#### Scenario: Two requests for the last unit

- **WHEN** two requests race for the same final open
- **THEN** only one reservation succeeds and at most one open is dispatched

#### Scenario: Storage fails before reservation

- **WHEN** the runner cannot commit a reservation
- **THEN** it dispatches nothing and reports the storage failure

### Requirement: Honest enforcement reporting

A controlled runner SHALL reserve units durably before dispatch. A host whose operations cannot be mediated SHALL label the limits advisory and report unknown totals as unknown. A caller requiring hard limits MUST receive a refusal before search if the chosen mode cannot enforce them.

#### Scenario: Host does not expose all child actions

- **WHEN** hosted search exposes an incomplete activity trace
- **THEN** the response identifies advisory accounting and marks the affected totals unknown

#### Scenario: Hard limit requested on an opaque host

- **WHEN** no allowed adapter can enforce the requested hard limits
- **THEN** no retrieval starts and the response explains why the request cannot run in that mode

### Requirement: Preserve incomplete attempts

A durable run MUST identify each attempt before dispatch and preserve its terminal outcome or an explicit interruption. On resume it SHALL keep unresolved reservations charged and never silently repeat a request. Separate runs MUST remain isolated.

#### Scenario: Crash between request and response

- **WHEN** recovery finds a reserved attempt with no outcome
- **THEN** it marks the attempt interrupted and preserves the debit
- **AND** any authorized retry has a new attempt ID

#### Scenario: Duplicate result delivery

- **WHEN** the same completed response is delivered twice for one attempt
- **THEN** the stored evidence and spent units are unchanged by the duplicate

#### Scenario: Concurrent investigations

- **WHEN** two investigations use the same local source identifier
- **THEN** neither investigation can read the other's evidence or spend its budget through that identifier

#### Scenario: Old response after recovery

- **WHEN** a late response arrives for an interrupted attempt or a duplicate conflicts with a recorded outcome
- **THEN** the terminal attempt stays unchanged and the late result supplies no evidence or credit

#### Scenario: Resume with a different source policy

- **WHEN** recovery cannot verify run ownership, original inputs or continuing permission for the saved scope
- **THEN** it declines to resume and exposes no prior evidence to the requester

### Requirement: Honest completion

The runner MUST preserve a run outcome even for cancelled, failed and invalid responses. A provider completion event alone MUST NOT mark a run successful. Missing page content SHALL remain unavailable for replay unless separately captured under the source policy.

#### Scenario: Interrupted stream

- **WHEN** an event stream ends without a terminal result
- **THEN** the attempt is recorded as interrupted and a partial message cannot become a completed answer

#### Scenario: Search metadata only

- **WHEN** a completed search event contains a query and no page data
- **THEN** replay shows the activity and explicitly lacks page evidence
