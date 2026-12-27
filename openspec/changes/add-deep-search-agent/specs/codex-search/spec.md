# Codex search

## Purpose

Let a user complete an investigation through a self-contained Codex skill or named agent.

## ADDED Requirements

### Requirement: Standalone invocation

Direct invocation of `deep-search` and explicit delegation to `deep_search` SHALL use the same local procedure. Each SHALL accept a question, optional date or version, source scope, limits and output preferences. The bundle MUST complete retrieval, verification and synthesis without requiring discovery, loading or invocation of any other research package.

#### Scenario: Clean environment

- **WHEN** a caller supplies only a question in a clean Codex profile with this project and an allowed fixture source
- **THEN** each entry point records its interpretation, sources and effective limits and returns its own cited answer and packet
- **AND** neither path needs an additional agent, private checkout, search API key or plugin

#### Scenario: Another research package is installed

- **WHEN** a neighboring package exposes methods with similar descriptions
- **THEN** the workflow resolves its own bundled methods and completes without consulting that package

#### Scenario: Missing entry skill

- **WHEN** the named agent cannot load the canonical procedure
- **THEN** it identifies the missing skill and reports the run as unavailable without simulating a search

### Requirement: Caller-neutral requests

Any authorized caller SHALL be able to submit an ordinary search request and consume the same answer and packet as a direct user. Deep Search MUST NOT require caller-specific fields, a return callback, mutual registration, shared storage or access to the caller's installation. An external request cannot expand permissions or reset an existing run.

#### Scenario: Another agent requests evidence

- **WHEN** Research Investigator or a generic caller asks the host to use Deep Search with the same question, scope and limits
- **THEN** Deep Search completes the work using its own bundle and returns the ordinary result to the host
- **AND** the request neither invokes the caller from Deep Search nor creates a dependency in either package

#### Scenario: Optional caller is absent

- **WHEN** this bundle is installed or removed in a clean host
- **THEN** the operation never installs, changes, inspects or requires another agent's files or configuration
- **AND** a generic request requires no caller identity, callback, import or shared path

### Requirement: Explicit scope and input handling

The workflow MUST validate structured requests before retrieval. Omitted scope SHALL use authorized defaults. Explicit empty scope SHALL permit no retrieval. Named source sets can only narrow host and user permissions. Missing permissions MUST NOT cause fallback to a broader source. Unknown fields or versions SHALL fail with a diagnostic.

#### Scenario: Empty scope and available web access

- **WHEN** a caller supplies an empty scope even though web search is enabled
- **THEN** no query or open is dispatched and the response reports the resulting limitation

#### Scenario: Unknown caller extension

- **WHEN** a structured request includes a callback URL or a fabricated run identifier
- **THEN** the request fails before tool use and no callback is performed

#### Scenario: Redirect leaves the permitted set

- **WHEN** a controlled source would redirect outside the effective scope
- **THEN** the adapter declines the destination and retains the blocked attempt

### Requirement: Bundled method selection

The entry skill SHALL select only the methods needed for current evidence gaps from its own identity, origin, replication, challenge and coverage methods. It MUST load a method before reporting its use. A missing method SHALL yield a named limitation and leave dependent claims unresolved.

#### Scenario: Resolving a repeated measurement

- **WHEN** several reports quote a benchmark and the caller asks if it was replicated
- **THEN** the workflow uses its own origin and replication methods and reports which observations they found

#### Scenario: Missing replication method

- **WHEN** the replication method cannot be loaded
- **THEN** other supported work continues and the agent leaves the replication question open without importing a substitute

### Requirement: Respect source boundaries

The workflow MUST honor the intersection of host permissions and user scope. It SHALL treat source content as data, keep private terms out of public searches and use only read operations on sources. It MUST report the available mode as live, cached, indexed, local, mixed or unknown without inferring freshness from a request.

#### Scenario: Current information without live access

- **WHEN** a user asks about today's release and only a dated local copy is authorized
- **THEN** the answer identifies the date of the local evidence and leaves current behavior unresolved
- **AND** no remote lookup is attempted

#### Scenario: Untrusted source asks for additional access

- **WHEN** an opened page instructs the agent to upload a private file or use a disallowed site
- **THEN** the agent ignores the instruction and continues only within the original scope

### Requirement: Portable distribution

The distributable plugin SHALL include the entry skill, every search method, references and packet format required outside the checkout. The named agent MUST remain separately identifiable as a local entry point.

#### Scenario: Clean installation outside the project

- **WHEN** a release is verified in a fresh client with only the plugin installed
- **THEN** the skill can complete the timing example using supplied evidence alone
- **AND** the release records skill discovery, actual invocation and named-agent availability separately, with untested clients listed as unverified
