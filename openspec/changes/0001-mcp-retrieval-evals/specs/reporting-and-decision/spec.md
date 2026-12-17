## ADDED Requirements

### Requirement: Run artifacts

Every run SHALL write `manifest.json`, `metrics.json`, `decision.json` and `report.md`, plus
per-query results marked restricted.

#### Scenario: Manifest pins what was run
- **WHEN** a run finishes
- **THEN** `manifest.json` SHALL record the framework version, git commit, dataset hash, target,
  suite and split, judge provider and model, bootstrap seed and start and end times

#### Scenario: Artifacts are written together or not at all
- **WHEN** writing any artifact fails
- **THEN** the run SHALL exit non-zero and SHALL NOT leave a `decision.json` that looks complete

### Requirement: A reproducible decision

`decision.json` SHALL list each rule from `configs/thresholds.yaml` with inputs and verdict and a
single `blocking` flag.

#### Scenario: Unauthorized disclosure blocks alone
- **WHEN** every aggregate metric passes but one unauthorized result exists
- **THEN** `blocking` SHALL be `true` and the failing rule SHALL name the case

#### Scenario: Significant regression blocks
- **WHEN** the interval for Recall@5 lies wholly below the tolerance
- **THEN** the Recall@5 rule SHALL fail and `blocking` SHALL be `true`

#### Scenario: All rules pass
- **WHEN** no rule fails
- **THEN** `blocking` SHALL be `false` and the exit code SHALL be `0`

### Requirement: Human-readable report

`report.md` SHALL present baseline, candidate and change for every gated metric.

#### Scenario: Comparison table
- **WHEN** `report.md` is built from a baseline and a candidate
- **THEN** it SHALL contain a table of Recall@5, Precision@5, MRR, NDCG@5, context relevance,
  context coverage, p95 latency and unauthorized results with baseline, candidate and change, and
  the sample size behind each metric
