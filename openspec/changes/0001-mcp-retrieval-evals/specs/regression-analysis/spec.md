## ADDED Requirements

### Requirement: Paired comparison

`mcp-eval compare` SHALL pair baseline and candidate results by `case_id` and compute
`Δi = candidate_i − baseline_i` and `Δ̄` for every shared metric.

#### Scenario: Mean difference
- **WHEN** per-case recall differences are `[0.0, 0.5, −0.25, 0.25]`
- **THEN** `Δ̄` SHALL be `0.125`

#### Scenario: Mismatched cases
- **WHEN** the two runs do not cover the same case IDs
- **THEN** compare SHALL exit `2` listing the difference, unless `--intersect` is given, in which
  case it SHALL compare the intersection and state its size

### Requirement: Grouped paired bootstrap

Confidence intervals SHALL come from a paired bootstrap that resamples whole `query_group`s with
replacement, using a seeded generator.

#### Scenario: Reproducible
- **WHEN** compare runs twice with the same inputs and seed
- **THEN** both intervals SHALL be identical, and the seed and replicate count SHALL be in the manifest

#### Scenario: Groups stay together
- **WHEN** a group has three paraphrases
- **THEN** a bootstrap replicate SHALL include all three or none of them

#### Scenario: Known interval
- **WHEN** every `Δi` is `+0.1`
- **THEN** the interval SHALL be `[0.1, 0.1]`

### Requirement: Significance is reported honestly

Reports SHALL state the sample size and warn when the comparison has low statistical power.

#### Scenario: A small sample
- **WHEN** the number of groups is below the configured minimum
- **THEN** the report SHALL print a low-power warning and the gate SHALL treat only a
  regression whose whole interval lies below the tolerance as significant
