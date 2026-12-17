## ADDED Requirements

### Requirement: Terraform stack with S3 Vectors

`infra/modules/sample-target` SHALL provision a versioned, encrypted documents bucket, an S3
Vectors bucket and index, a Bedrock Knowledge Base using that index, an S3 data source, and the
IAM roles they need. It SHALL NOT provision OpenSearch.

#### Scenario: Vector store is S3 Vectors
- **WHEN** the module is planned
- **THEN** the Knowledge Base storage type SHALL be S3 Vectors and no OpenSearch resource SHALL exist

#### Scenario: Index matches the embedding model
- **WHEN** the embedding model or the index dimension variable is changed to a mismatching pair
- **THEN** `terraform validate` or `plan` SHALL fail with a message naming both values

#### Scenario: Static checks need no credentials
- **WHEN** `terraform fmt -check` and `terraform validate` run in CI
- **THEN** both SHALL pass without AWS credentials

### Requirement: Least privilege

Every role in the stack SHALL grant only the actions and resources it needs.

#### Scenario: Knowledge Base role
- **WHEN** the Knowledge Base role is rendered
- **THEN** it SHALL allow reading only the documents bucket, invoking only the chosen embedding model and querying and writing only the one vector index

#### Scenario: Buckets
- **WHEN** the module is planned
- **THEN** public access SHALL be blocked and encryption SHALL use a customer-managed key

### Requirement: Cost guard and teardown

The stack SHALL carry a budget alarm and consistent tags, and SHALL be removable completely with documented steps.

#### Scenario: Budget alarm
- **WHEN** the module is applied with a `monthly_budget_usd` value
- **THEN** a budget with an alert at 80 percent SHALL exist, and the module SHALL refuse a value of zero or less

#### Scenario: Tags
- **WHEN** resources are planned
- **THEN** every taggable resource SHALL carry `Project`, `Environment` and `Purpose=eval-sample-target`

#### Scenario: Teardown is documented and complete
- **WHEN** the runbook's destroy steps are followed
- **THEN** no resource tagged `Purpose=eval-sample-target` SHALL remain, including the vector index

### Requirement: Region and provider pins

The module SHALL pin its provider version and fail early in an unsupported region.

#### Scenario: Provider version
- **WHEN** the module declares its providers
- **THEN** the AWS provider constraint SHALL be no lower than the first release that supports S3 Vectors with Knowledge Bases, recorded in the design and checked by a test

#### Scenario: Unsupported region
- **WHEN** the region variable names a region where S3 Vectors or the embedding model is unavailable
- **THEN** a precondition SHALL fail the plan with the supported list
