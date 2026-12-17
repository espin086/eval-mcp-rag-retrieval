## ADDED Requirements

### Requirement: Precision, recall, MRR and NDCG

The framework SHALL compute, per case and in aggregate, `P@k = |R∩G|/k`, `R@k = |R∩G|/|G|`,
reciprocal rank (`0` when nothing relevant is returned) and `NDCG@k` with gain `2^rel − 1` and
discount `log2(i+1)`, comparing document identifiers.

#### Scenario: Known answer for precision and recall
- **WHEN** `G = {a, b}` and the top 5 is `[a, x, b, y, z]`
- **THEN** `P@5` SHALL be `0.4` and `R@5` SHALL be `1.0`

#### Scenario: Reciprocal rank
- **WHEN** the first relevant document is at rank 3
- **THEN** the case reciprocal rank SHALL be `1/3`
- **AND WHEN** no relevant document is returned
- **THEN** it SHALL be `0`

#### Scenario: NDCG with graded relevance
- **WHEN** relevances in rank order are `[3, 2, 0, 1]` with `k = 4`
- **THEN** `NDCG@4` SHALL equal `DCG/IDCG` computed with gains `[7, 3, 0, 1]` to six decimal places

#### Scenario: Short result lists
- **WHEN** fewer than `k` results are returned
- **THEN** the precision denominator SHALL still be `k`

#### Scenario: Duplicate chunks of one document
- **WHEN** two chunks of the same document are returned
- **THEN** document-level metrics SHALL count the document once at its best rank

### Requirement: Undefined metrics are excluded, not zeroed

A metric that is undefined for a case SHALL be excluded from its average rather than counted as zero.

#### Scenario: No-evidence cases
- **WHEN** a case has empty `expected_documents`
- **THEN** it SHALL be excluded from recall, MRR and NDCG averages and the report SHALL state the
  number of cases each average covers

### Requirement: Operational metrics

The framework SHALL report p50, p95 and p99 latency and the error rate per target and suite.

#### Scenario: Percentiles
- **WHEN** latencies `[10, 20, 30, 40, 100]` ms are recorded
- **THEN** p50 SHALL be `30` ms using the linear-interpolation definition documented in
  `docs/evaluation-methodology.md`
