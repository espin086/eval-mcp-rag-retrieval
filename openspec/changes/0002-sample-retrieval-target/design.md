# 0002 — Design

## Architecture

```mermaid
flowchart LR
    subgraph Build[Corpus build, offline]
        HF[MultiHop-RAG on Hugging Face] --> L[Loader]
        SYN[Synthetic ADRs] --> L
        L --> DOCS[(S3 documents bucket)]
        L --> CASES[Golden-format cases]
    end
    subgraph AWS[Operator-deployed, Terraform]
        DOCS --> KB[Bedrock Knowledge Base]
        KB --> VEC[(S3 Vectors index)]
        APIGW[API Gateway, IAM auth] --> FN[Lambda]
        FN -->|Retrieve| KB
    end
    CLI[mcp-eval run] --> MCP[Sample MCP server, stdio]
    MCP -->|SigV4| APIGW
    CASES --> CLI
```

## Decisions

### D1. S3 Vectors as the store

Chosen for near-zero idle cost on a small corpus. Consequences: **semantic search only** (hybrid
needs an OpenSearch-based store), a limited set of regions, and filterable metadata limits that
constrain the authorization design (D5). The store sits behind the Knowledge Base, so moving to
another supported store later changes Terraform, not the API contract or the cases.

### D2. Embeddings and chunking

Amazon Titan Text Embeddings V2 with 1,024 dimensions; the vector index dimension and distance
metric are Terraform variables validated against the model. Chunking is the Knowledge Base
default (fixed size) and is a recorded setting, because 0001's "chunking change triggers a
baseline comparison" depends on it being declared. Model access must be enabled in the account;
that is an operator prerequisite, not Terraform.

### D3. Corpus composition

Two sources, kept apart. (1) The 609 MultiHop-RAG articles, fetched by script, never committed.
(2) About twelve fictional policy and ADR documents under `datasets/synthetic/corpus/`, each with
a sidecar metadata file declaring `document_id`, `revision`, `status` (`current` or `superseded`)
and `allowed_groups`. Synthetic documents carry the governance cases; benchmark documents carry
the retrieval-accuracy cases.

### D4. Identity and revision

`document_id` is the S3 object key; `revision` is the S3 object version ID (versioning on).
Both come back in every result so 0001's freshness and forbidden-document checks work unchanged.

### D5. Authorization in the reference target

The API is IAM-authenticated (SigV4), so only the runner role can call it. The caller states a
principal in a request field; the Lambda converts it to a Knowledge Base metadata filter on
`allowed_groups`. This is a **test double of entitlement**, not an identity system: the trust is
the IAM boundary, and the design says so in the README of the target. Whether S3 Vectors metadata
filtering supports the needed filter shape through the KB Retrieve API is verified in task C1
before the Lambda is written; if it does not, restricted documents are placed in a separate
index and the Lambda picks the index per principal.

### D6. The MCP bridge

An MCP server is the system 0001's adapter evaluates, so the sample target includes one: a small
stdio server exposing a single `retrieve` tool that signs and forwards to API Gateway and
returns the normalized result list. It lives under `mcp_server/` as a thin adapter; the request
signing and response mapping are pure `core/` functions tested against known answers.

### D7. API contract

`POST /retrieve` with `query`, `top_k` and `principal`; response `results[]` of `rank`,
`document_id`, `chunk_id`, `score`, `text`, `source_path`, `revision`, plus `latency_ms`. Errors
are JSON with a code, never a stack trace. The API Gateway type (HTTP or REST API) is decided in
task C2 by the one feature that matters here, IAM authorization with a usage plan or throttle.

### D8. Benchmark conversion

Each benchmark query becomes one case: `expected_documents` from its evidence list, `category`
`multi-document`, `query_group` from the query ID, `split` by a deterministic hash of the query
ID so reruns are identical. Queries with no evidence become `no-evidence` cases scored by
abstention (0001 D5). The loader does not assume field names: task A1 inspects the real files
and records them in `docs/evaluation-methodology.md` before the converter is written.

### D9. Operations and cost

Documents and ingestion are driven by a script, not Terraform (jobs are runs, not
infrastructure). Terraform adds tags, a budget alarm and a documented `destroy`. The estimate for
the full sample (609 articles, 2,556 queries per run) is dollars per month or less; the only
non-trivial line is the Bedrock judge from 0001. Rates are the US East example rates and must be
rechecked with the AWS Pricing Calculator before deploying.

## Risks and open questions

- **Dataset license:** the repository README states ODC-BY, but not whether that covers the data
  or the source articles. Confirmed in A1 before anything is distributed.
- **Provider support:** the Terraform AWS provider added S3 Vectors and the Knowledge Base
  integration in v6.27.0, and community examples disagree on resource names; pin and verify in C3.
- **Filtering** (D5) may not work as hoped through Retrieve.
- **No hybrid search:** a later hybrid-vs-semantic comparison needs an OpenSearch-backed target.
- **Region:** S3 Vectors and the chosen embedding model must both be available in one region.
