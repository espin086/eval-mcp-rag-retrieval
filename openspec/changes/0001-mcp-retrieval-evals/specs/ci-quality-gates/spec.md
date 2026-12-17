## ADDED Requirements

### Requirement: Trigger-to-evaluation mapping

GitHub Actions SHALL run the evaluation named for each trigger.

| Trigger | Evaluation |
|---|---|
| Pull request | Offline tests and dataset schema validation |
| Trusted staging deployment | Retrieval smoke tests |
| Ingestion completed on main | Freshness and CRUD validation |
| Nightly | Full deterministic and Bedrock evaluation |
| Embedding model or chunking change | Baseline comparison |
| Production release | Held-out regression suite |

#### Scenario: Pull requests need no cloud
- **WHEN** a pull request from a fork runs
- **THEN** no AWS credential or MCP target SHALL be available to it and the offline suite SHALL pass

#### Scenario: Nightly run
- **WHEN** the nightly workflow runs
- **THEN** it SHALL authenticate through OIDC, run `mcp-eval run --judge bedrock`, upload the
  restricted artifacts to the results bucket and the non-restricted ones to the workflow

### Requirement: The gate is the decision

A CI gate SHALL pass or fail exactly as `decision.json` says.

#### Scenario: A blocking decision fails the job
- **WHEN** `decision.json` has `blocking: true`
- **THEN** the workflow job SHALL fail and the release SHALL NOT proceed

### Requirement: No leakage through CI

Workflows SHALL NOT print or publish retrieved enterprise text.

#### Scenario: Logs and comments
- **WHEN** a workflow summarizes a run
- **THEN** it SHALL publish metrics and case or document IDs only, never retrieved text
