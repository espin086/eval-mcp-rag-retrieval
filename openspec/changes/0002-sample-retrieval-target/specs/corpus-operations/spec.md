## ADDED Requirements

### Requirement: Sync uploads and waits for ingestion

`mcp-eval corpus sync --env <env>` SHALL upload new or changed documents and their sidecars,
start a Knowledge Base ingestion job, and wait for it to finish.

#### Scenario: Unchanged corpus
- **WHEN** nothing changed since the last sync
- **THEN** the command SHALL upload nothing and report that ingestion was skipped

#### Scenario: Ingestion failure
- **WHEN** the ingestion job fails or exceeds the configured wait
- **THEN** the command SHALL exit `1` with the job's failure reason and SHALL NOT report success

#### Scenario: Offline test
- **WHEN** the sync runs in a test with boto3 stubbed
- **THEN** the sequence of calls SHALL be upload, start job, poll until a terminal state

### Requirement: CRUD operations for freshness cases

The tool SHALL provide create, update and delete of a named document so 0001's freshness and
deletion-integrity cases can be exercised.

#### Scenario: Update changes the revision
- **WHEN** a document is updated and ingestion completes
- **THEN** a retrieval for it SHALL return the new revision

#### Scenario: Delete removes it
- **WHEN** a document is deleted and ingestion completes
- **THEN** it SHALL NOT appear in any retrieval result

### Requirement: Safe by default

Corpus commands SHALL act only on the named environment and SHALL require confirmation for deletes.

#### Scenario: Scope
- **WHEN** `corpus sync` runs
- **THEN** it SHALL touch only the documents bucket and ingestion job of the named environment, and SHALL refuse an environment not declared in configuration

#### Scenario: Destructive actions
- **WHEN** a delete is requested
- **THEN** the command SHALL require an explicit `--confirm` for that document and SHALL list what it will remove
