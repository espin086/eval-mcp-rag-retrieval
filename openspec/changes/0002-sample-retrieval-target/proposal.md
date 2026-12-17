---
change: 0002-sample-retrieval-target
status: proposed
depends_on: [0001-mcp-retrieval-evals]
issue: https://github.com/espin086/eval-mcp-rag-retrieval/issues/4
---

# 0002 — Sample retrieval target and benchmark dataset

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`), and it builds on 0001. Closes #4.

## Outcome

`mcp-eval` has a real system to measure, with ground truth, at near-zero fixed cost. Someone can
stand up a small knowledge base, expose it as an MCP server, and score it:

```
mcp-eval dataset fetch multihop-rag          # download the public benchmark (never committed)
mcp-eval dataset build multihop-rag          # convert it into golden-format cases
mcp-eval corpus sync --env dev               # upload documents, start ingestion, wait for it
mcp-eval sample-server                       # MCP server (stdio) that calls the deployed API
mcp-eval run --target sample --suite multihop --judge off
```

The infrastructure is Terraform that an operator plans and applies with their own AWS identity:
an S3 documents bucket, an **S3 Vectors** index, an Amazon Bedrock Knowledge Base over them, a
Lambda that calls the Knowledge Base Retrieve API, and an API Gateway in front. No OpenSearch.

## Why

0001 specifies how to measure retrieval but nothing to measure. A public benchmark with labeled
evidence documents (MultiHop-RAG: 609 news articles, 2,556 queries, evidence spanning 2 to 4
documents) supplies ground truth for the multi-document and no-evidence categories without
waiting for the domain reviewer. A few fictional policy documents supply what no benchmark has:
superseded documents, restricted documents and documents that are updated or deleted.

S3 Vectors is chosen over OpenSearch Serverless because the idle cost is near zero. The
trade-off, recorded in the design, is that it supports semantic search only, not hybrid.

## What changes

| Capability | Question it answers |
|---|---|
| `sample-corpus` | Which documents are in the target, and where does each come from? |
| `benchmark-cases` | How does a public benchmark become golden-format cases? |
| `knowledge-base-stack` | Which AWS resources exist, and what do they cost and how are they removed? |
| `retrieval-api` | What does the API return, and who may call it? |
| `sample-mcp-server` | How does an MCP client reach it? |
| `corpus-operations` | How do documents get created, updated and deleted, and when is ingestion done? |

See [design.md](design.md) and [tasks.md](tasks.md).

## Relied on

- Change `0001-mcp-retrieval-evals`: the case schema (`golden-dataset`), the target adapter
  (`mcp-target-adapter`) and the infrastructure module conventions (`evaluation-infrastructure`).
- No context-lake pages.

## Non-goals

- Production use. This is a reference target for measuring the framework.
- OpenSearch, hybrid search, reranking, or Aurora as the vector store.
- Generation: only the Retrieve API is used, never RetrieveAndGenerate.
- Deploying anything. This PR creates no AWS resource; CI never applies Terraform.
- Committing the benchmark data. It is fetched at run time, and its license terms are confirmed
  first (task A1).
- Replacing the human-reviewed golden set from 0001; benchmark cases are a separate suite.
