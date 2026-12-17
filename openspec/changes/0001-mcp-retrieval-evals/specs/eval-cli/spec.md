## ADDED Requirements

### Requirement: Commands

The package SHALL provide a `mcp-eval` console script with `validate`, `run` and `compare`, built
on Typer as a thin adapter over `core/`.

#### Scenario: Version
- **WHEN** `mcp-eval --version` runs
- **THEN** it SHALL print the package version and exit `0`

#### Scenario: Run options
- **WHEN** `mcp-eval run --target staging --suite golden --judge off` runs
- **THEN** it SHALL run deterministic metrics only and write the run artifacts

#### Scenario: Usage errors
- **WHEN** a required option is missing or a value is invalid
- **THEN** the exit code SHALL be `2` with a one-line fix

### Requirement: Exit codes mean one thing

The CLI SHALL use exit code `0` for a passing decision, `1` for a blocking decision, `2` for usage errors and `3` for tool failures.

#### Scenario: Codes
- **WHEN** a decision is passing, blocking, or the tool itself failed
- **THEN** the exit codes SHALL be `0`, `1` and `3` respectively

### Requirement: No secrets on the command line

The CLI SHALL NOT accept credential values as arguments.

#### Scenario: Credentials
- **WHEN** a target needs a token
- **THEN** it SHALL be read from the environment variable named in the target file, and no option
  SHALL accept the value
