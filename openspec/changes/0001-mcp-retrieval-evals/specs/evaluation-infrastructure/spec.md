## ADDED Requirements

### Requirement: One reusable Terraform module

`infra/modules/evaluation` SHALL provision an encrypted, versioned input bucket and results
bucket, a KMS key, a Bedrock evaluation role, a runner role and CloudWatch logging, with
`dev` and `prod` environments under `infra/envs/`.

#### Scenario: Module inputs
- **WHEN** the module is called
- **THEN** it SHALL accept `project_name`, `environment`, `github_repository`, `enable_encryption`,
  `enable_versioning`, `enable_cloudwatch`, `enable_step_functions`, `artifact_retention_days`
  and `tags`

#### Scenario: Static validation
- **WHEN** `terraform fmt -check` and `terraform validate` run on each environment
- **THEN** both SHALL pass without AWS credentials

### Requirement: Short-lived credentials only

The runner role SHALL be assumable only through GitHub OIDC for the configured repository, and
no long-lived AWS key SHALL exist in the repository or in GitHub secrets.

#### Scenario: Trust policy is scoped
- **WHEN** the trust policy is rendered
- **THEN** it SHALL restrict `sub` to the configured repository and SHALL NOT allow `*`

### Requirement: Least privilege and retention

Buckets SHALL block public access, use the module's KMS key and expire results after the retention period.

#### Scenario: Buckets
- **WHEN** the module is planned with defaults
- **THEN** public access SHALL be blocked, encryption SHALL use the module's KMS key, and results
  SHALL expire after `artifact_retention_days`

#### Scenario: Optional parts are off
- **WHEN** `enable_step_functions` is not set
- **THEN** no state machine and no ECS resources SHALL be planned

### Requirement: CI never applies

The Terraform pipeline SHALL NOT run `terraform apply`.

#### Scenario: Pipeline permissions
- **WHEN** the Terraform workflow runs
- **THEN** it SHALL run `fmt`, `validate` and `plan` only; apply SHALL be an operator action
