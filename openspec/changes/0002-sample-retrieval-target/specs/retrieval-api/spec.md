## ADDED Requirements

### Requirement: Retrieve endpoint

The API SHALL expose `POST /retrieve` taking `query`, `top_k` and `principal`, and return ranked
results with `rank`, `document_id`, `chunk_id`, `score`, `text`, `source_path` and `revision`,
plus `latency_ms`.

#### Scenario: Well-formed request
- **WHEN** a valid request is posted
- **THEN** the response SHALL be `200` with at most `top_k` results ordered by descending score and ranks starting at 1

#### Scenario: Validation errors
- **WHEN** `query` is empty or `top_k` is outside 1 to 50
- **THEN** the response SHALL be `400` with a JSON error code and no stack trace

#### Scenario: Backend failure
- **WHEN** the Knowledge Base call fails
- **THEN** the response SHALL be `502` with a JSON error code, and the failure SHALL be logged without the query text

### Requirement: Only authorized callers

Calls SHALL be authenticated with AWS IAM (SigV4), and only the runner role SHALL be allowed.

#### Scenario: Unsigned request
- **WHEN** a request has no valid signature
- **THEN** the gateway SHALL reject it before the Lambda runs

#### Scenario: Throttling
- **WHEN** the call rate exceeds the configured limit
- **THEN** the gateway SHALL return `429`

### Requirement: Principal filtering

The Lambda SHALL restrict results to documents whose `allowed_groups` include a group of the
stated principal.

#### Scenario: Entitled principal
- **WHEN** a principal in a document's allowed group queries for it
- **THEN** the document MAY appear in the results

#### Scenario: Unentitled principal
- **WHEN** a principal outside every allowed group queries for a restricted document
- **THEN** the document SHALL NOT appear in the results

#### Scenario: Unknown principal
- **WHEN** the principal is not declared
- **THEN** the response SHALL be `403` and no retrieval SHALL occur

### Requirement: Pure mapping

Mapping a Knowledge Base response to the API response SHALL be a pure function.

#### Scenario: Known-answer mapping
- **WHEN** a recorded Knowledge Base response is mapped
- **THEN** `document_id` SHALL be the S3 object key and `revision` SHALL be the object version ID

### Requirement: No text in logs

The API SHALL NOT log queries or retrieved text.

#### Scenario: Logging
- **WHEN** a request is handled
- **THEN** logs SHALL contain request ID, principal, `top_k`, result count and latency, and SHALL NOT contain the query or retrieved text
