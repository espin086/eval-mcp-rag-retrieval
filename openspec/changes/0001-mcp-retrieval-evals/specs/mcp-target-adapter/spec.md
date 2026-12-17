## ADDED Requirements

### Requirement: Targets are configuration

A target in `configs/targets.yaml` SHALL declare the MCP transport and endpoint, the tool name
and argument mapping, the principals it can act as, and the identity normalization rule.
Credentials SHALL be read by reference from the environment, never from the file.

#### Scenario: A target is resolved by name
- **WHEN** `--target staging` is given and `staging` is declared
- **THEN** the runner SHALL use that target's endpoint and tool mapping

#### Scenario: Unknown target
- **WHEN** `--target nope` is given
- **THEN** the CLI SHALL exit `2` listing the declared targets

### Requirement: Normalized results

The adapter SHALL call the server's retrieval tool through the official Python MCP SDK and
return, per query, an ordered list of `(rank, document_id, chunk_id, score, text, source_path,
revision)` plus the call latency and any error.

#### Scenario: A well-formed response is normalized
- **WHEN** the server returns ranked passages with identifiers, paths and revisions
- **THEN** each SHALL become one normalized result with ranks starting at 1

#### Scenario: Missing fields are reported, not invented
- **WHEN** a response lacks a `document_id`
- **THEN** the adapter SHALL derive it from `source_path` using the target's rule, and if that is
  impossible SHALL mark the result `unidentified` and count it in `metrics.json`

#### Scenario: Server errors are data
- **WHEN** a call fails or times out
- **THEN** the case SHALL be recorded with the error and counted in the error rate; the run
  SHALL continue

### Requirement: Contract tests against a fake server

The adapter SHALL be tested against an in-process fake MCP server so no network is needed.

#### Scenario: Offline contract suite
- **WHEN** `pytest -m "not network"` runs
- **THEN** adapter behavior SHALL be exercised against the fake server only
