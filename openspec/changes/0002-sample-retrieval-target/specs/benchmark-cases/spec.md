## ADDED Requirements

### Requirement: Benchmark queries become golden-format cases

`mcp-eval dataset build multihop-rag` SHALL convert each benchmark query into a case that
validates against the 0001 schema.

#### Scenario: Evidence becomes expected documents
- **WHEN** a query lists evidence from three articles
- **THEN** the case SHALL list those three articles' `document_id`s in `expected_documents` and SHALL have category `multi-document`

#### Scenario: Queries without evidence become no-evidence cases
- **WHEN** a benchmark query has no supporting evidence
- **THEN** the case SHALL have empty `expected_documents` and category `no-evidence`

#### Scenario: Output validates
- **WHEN** the built suite is checked with `mcp-eval validate`
- **THEN** it SHALL pass with no schema errors

### Requirement: Deterministic splits and groups

The converter SHALL assign `split` and `query_group` from the query's identity, not from random
state.

#### Scenario: Reruns are identical
- **WHEN** the converter runs twice on the same input
- **THEN** both outputs SHALL be byte-identical

#### Scenario: Split ratio
- **WHEN** a suite of at least 100 queries is built
- **THEN** about 20 percent SHALL be `heldout`, assigned by a hash of the query identity

### Requirement: Field names are verified, not assumed

The converter SHALL fail when a required source field is missing rather than guess.

#### Scenario: Unknown schema fails loudly
- **WHEN** the downloaded files lack a field the converter requires
- **THEN** the build SHALL fail naming the missing field and the file, and SHALL NOT produce a partial suite

### Requirement: The benchmark suite is separate from the golden suite

Benchmark-derived cases SHALL live in their own suite and SHALL NOT be mixed into the golden suite.

#### Scenario: Suites do not mix
- **WHEN** `--suite golden` runs
- **THEN** no benchmark-derived case SHALL be loaded, and the report SHALL name the suite it scored
