## ADDED Requirements

### Requirement: One retrieval tool over stdio

`mcp-eval sample-server` SHALL run an MCP server on stdio exposing a single `retrieve` tool that
forwards to the deployed API.

#### Scenario: Tool is listed
- **WHEN** an MCP client lists tools
- **THEN** it SHALL see `retrieve` with a schema for `query`, `top_k` and `principal`

#### Scenario: Call returns normalized results
- **WHEN** the tool is called and the API returns results
- **THEN** the tool result SHALL carry the same ranked fields the 0001 adapter expects

#### Scenario: API errors surface as tool errors
- **WHEN** the API returns `502`
- **THEN** the tool SHALL return an MCP error result with the code, and the server SHALL keep running

### Requirement: Credentials stay in the environment

The MCP server SHALL read AWS credentials only from the standard credential chain and its endpoint from a declared setting.

#### Scenario: Signing
- **WHEN** the server signs a request
- **THEN** it SHALL use the standard AWS credential chain, and no credential SHALL appear in arguments, logs or the target file

#### Scenario: Missing endpoint
- **WHEN** the API endpoint setting is absent
- **THEN** the server SHALL exit `3` with the name of the setting and how to set it

### Requirement: Works with the 0001 adapter

The sample server SHALL be usable as a `sample` target by the 0001 adapter without adapter changes.

#### Scenario: Contract test
- **WHEN** the 0001 adapter runs against the sample server with the API replaced by a fake
- **THEN** the `sample` target SHALL produce normalized results without any adapter change
