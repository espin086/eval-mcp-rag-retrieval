## ADDED Requirements

### Requirement: Authorization

For each authorization case the runner SHALL query as the named `principal_ref` and flag any
returned document the principal is not entitled to according to the dataset's access policy.

#### Scenario: Unauthorized result blocks
- **WHEN** a principal without access to `ADR-0099-restricted.md` receives it in the results
- **THEN** the run SHALL record an unauthorized result and `decision.json` SHALL be blocking

#### Scenario: Entitled principal sees the document
- **WHEN** an entitled principal receives it
- **THEN** no violation SHALL be recorded

### Requirement: Forbidden documents

A document listed as forbidden for a case SHALL NOT appear in that case's results.

#### Scenario: Superseded document returned
- **WHEN** a case lists `ADR-0017-superseded.md` as forbidden and the server returns it
- **THEN** the run SHALL record a forbidden-document hit and SHALL block

### Requirement: Freshness and deletion integrity

CRUD cases SHALL describe a change made to the source (create, update, delete) and the check to
run after ingestion has completed for it.

#### Scenario: Updated document is current
- **WHEN** a document was updated and ingestion completed
- **THEN** the returned revision SHALL equal the expected revision, otherwise the case fails as stale

#### Scenario: Deleted document is gone
- **WHEN** a document was deleted and ingestion completed
- **THEN** it SHALL NOT appear in any result, otherwise the case fails as a deletion-integrity violation

#### Scenario: Freshness runs only after ingestion
- **WHEN** the trigger is "ingestion completed"
- **THEN** only CRUD and freshness cases SHALL run

### Requirement: Restricted output

Retrieved text SHALL be written only to restricted per-query artifacts.

#### Scenario: Retrieved text stays out of logs
- **WHEN** a governance violation is reported
- **THEN** console and CI output SHALL show case IDs and document IDs only, and the retrieved text
  SHALL appear only in restricted per-query files
