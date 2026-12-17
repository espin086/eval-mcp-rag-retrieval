## ADDED Requirements

### Requirement: Evaluation case schema

Every case SHALL validate against a published JSON Schema in `datasets/schemas/` with the fields
`case_id`, `query`, `category`, `query_group`, `expected_documents`, `forbidden_documents`,
`reference_answer` (optional), `top_k`, `principal_ref` and `split`.

#### Scenario: A valid case passes
- **WHEN** `mcp-eval validate --suite golden` reads a case with every required field
- **THEN** it SHALL report the case as valid and exit `0`

#### Scenario: A malformed case is rejected with its location
- **WHEN** a case omits `query` or uses an unknown `category`
- **THEN** validation SHALL exit `1` naming the file, the `case_id` and the offending field

#### Scenario: Duplicate identifiers are rejected
- **WHEN** two cases share a `case_id`
- **THEN** validation SHALL fail naming both files

### Requirement: Composition of the golden suite

The golden suite SHALL contain 100 cases in six categories: architecture 25, semantic
variation 20, multi-document 15, CRUD and freshness 15, no supporting evidence 10 and
authorization 15, and SHALL reserve 20 cases, stratified across categories, as `heldout`.

#### Scenario: Category counts are checked
- **WHEN** `validate` runs on the full golden suite
- **THEN** it SHALL fail if any category count differs from the declared composition

#### Scenario: Held-out cases never tune
- **WHEN** a run is started with `--split dev`
- **THEN** no `heldout` case SHALL be loaded, and only the release gate SHALL request `heldout`

#### Scenario: Synthetic cases cannot be held out
- **WHEN** a case under `datasets/synthetic/` has `split: heldout`
- **THEN** validation SHALL fail

### Requirement: Datasets hold no secrets

Cases SHALL reference principals by name (`principal_ref`) and SHALL NOT contain credentials,
tokens or real personal data.

#### Scenario: A credential-like value is blocked
- **WHEN** a case or access policy contains a string matching a configured secret pattern
- **THEN** validation SHALL fail and SHALL NOT print the value
