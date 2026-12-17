## ADDED Requirements

### Requirement: Two corpora, kept separate

The sample target SHALL hold documents from two sources: the public MultiHop-RAG articles,
fetched at run time and never committed, and fictional synthetic documents committed under
`datasets/synthetic/corpus/`.

#### Scenario: Benchmark data is not in git
- **WHEN** the repository tree is checked
- **THEN** no benchmark article or query file SHALL be tracked, and `.gitignore` SHALL exclude the fetch directory

#### Scenario: Fetch is explicit
- **WHEN** `mcp-eval dataset fetch multihop-rag` runs
- **THEN** it SHALL download to a local cache directory, record the source revision and a content hash in a lock file, and print the dataset's license and attribution notice

#### Scenario: Offline tests use a fixture
- **WHEN** tests run with `-m "not network"`
- **THEN** they SHALL use a hand-written fixture of at most ten articles and SHALL NOT fetch anything

### Requirement: Synthetic documents declare their metadata

Every synthetic document SHALL have a sidecar declaring `document_id`, `revision`, `status`
(`current` or `superseded`) and `allowed_groups`.

#### Scenario: A complete sidecar validates
- **WHEN** the corpus validator reads a document with all four fields
- **THEN** it SHALL pass

#### Scenario: A missing field is rejected
- **WHEN** a sidecar lacks `allowed_groups`
- **THEN** validation SHALL fail naming the file and the field

#### Scenario: Superseded documents point at their replacement
- **WHEN** a document has `status: superseded`
- **THEN** its sidecar SHALL name the `superseded_by` document, which SHALL exist in the corpus

### Requirement: Synthetic content is fictional and secret-free

Synthetic documents SHALL be fictional and SHALL contain no secrets.

#### Scenario: No real or sensitive content
- **WHEN** the synthetic corpus is scanned with the dataset secret patterns from 0001
- **THEN** no match SHALL be found, and each document SHALL carry a notice that it is fictional
