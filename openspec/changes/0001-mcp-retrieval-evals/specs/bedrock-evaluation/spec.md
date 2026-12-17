## ADDED Requirements

### Requirement: Retrieve-only evaluation over precomputed results

With `--judge bedrock` the framework SHALL convert normalized results into the JSONL input of an
Amazon Bedrock retrieve-only RAG evaluation job, upload it to the input bucket, submit the job
with `CreateEvaluationJob`, wait for it, and read `Builtin.ContextRelevance` and
`Builtin.ContextCoverage` from the results bucket. No Bedrock Knowledge Base SHALL be required.

#### Scenario: JSONL is built from results
- **WHEN** a run has normalized results for N cases
- **THEN** the builder SHALL emit N JSON lines, each with the query and the retrieved passages in
  rank order, and the reference answer only when the case has one

#### Scenario: Offline request construction
- **WHEN** the job request is built in a test with boto3 stubbed
- **THEN** it SHALL contain the configured buckets, role ARN, model and metric names, and no
  network call SHALL be made

#### Scenario: Coverage needs a reference answer
- **WHEN** a case has no `reference_answer`
- **THEN** it SHALL be scored for context relevance only and excluded from the coverage average

### Requirement: The judge is optional and replaceable

The judge SHALL be optional and SHALL sit behind a provider interface so it can be replaced.

#### Scenario: Judge off
- **WHEN** `--judge off` is given
- **THEN** `boto3` SHALL NOT be imported and no AWS call SHALL occur

#### Scenario: Provider seam
- **WHEN** a second provider implements the `JudgeProvider` protocol
- **THEN** the runner SHALL use it with no change to metrics, reporting or the decision rules

### Requirement: Failures do not look like passes

A failed or timed-out judge SHALL be reported as unavailable and SHALL NOT be treated as a pass.

#### Scenario: Job fails or times out
- **WHEN** the Bedrock job ends in a failed state or exceeds the configured wait
- **THEN** the run SHALL record `judge: unavailable` with the reason, and a gate that requires the
  judge SHALL fail rather than skip it

### Requirement: Judge scores are never ground truth

Model-judged scores SHALL be reported separately from deterministic metrics and SHALL NOT replace them.

#### Scenario: Reporting
- **WHEN** the report shows Bedrock scores
- **THEN** it SHALL label them model-judged and keep them apart from the deterministic metrics
