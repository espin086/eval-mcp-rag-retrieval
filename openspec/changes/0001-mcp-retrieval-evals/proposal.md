---
change: 0001-mcp-retrieval-evals
status: proposed
issue: https://github.com/espin086/eval-mcp-rag-retrieval/issues/1
---

# 0001 — MCP retrieval evaluation framework

Planning-only. This change must merge before any of its tasks is implemented
(`CONTRIBUTING.md`). Closes #1.

## Outcome

Someone can point the framework at an enterprise MCP server and get a measured, repeatable answer
to "did we retrieve the correct context?", plus a pass or fail decision a release can depend on:

```
mcp-eval validate --suite golden                                   # schema + dataset integrity
mcp-eval run --target staging --suite golden --judge off           # deterministic metrics only
mcp-eval run --target staging --suite golden --judge bedrock       # adds Bedrock LLM-as-a-judge
mcp-eval compare --baseline baseline.json --candidate candidate.json
```

Each run writes `manifest.json`, `metrics.json`, `decision.json`, `report.md` and restricted
per-query results. `run` and `compare` exit `0` on a passing decision and `1` on a blocking one.

## Why

The enterprise context platform serves architecture decisions, policies and coding standards to
coding agents over MCP. A missed or superseded standard changes the code an agent writes, and
today nothing measures that. Changing the embedding model, the chunking strategy or the vector
database is a blind change. The framework makes retrieval quality a release requirement.

AWS supports retrieve-only RAG evaluation over precomputed retrieval results, so the existing
vector database stays where it is; no migration into Bedrock Knowledge Bases is needed. Bedrock
judges meaning (context relevance, context coverage) but does not use expected document
passages as ground truth, so a deterministic layer against a golden dataset is also required.

## What changes

New capabilities, each a spec delta in `specs/`:

| Capability | Question it answers |
|---|---|
| `golden-dataset` | What is the correct context for each query, and who may see it? |
| `mcp-target-adapter` | How do we call a server and normalize what comes back? |
| `retrieval-metrics` | How accurate and how well ranked is the retrieval? |
| `governance-checks` | Did it leak, return stale content, or keep deleted content? |
| `bedrock-evaluation` | Is the retrieved context relevant and sufficient, as judged by a model? |
| `regression-analysis` | Is a difference real or sampling noise? |
| `reporting-and-decision` | What artifacts does a run leave, and what blocks a release? |
| `eval-cli` | How does a developer drive all of it? |
| `evaluation-infrastructure` | What AWS resources exist, and how are they managed? |
| `ci-quality-gates` | Which evaluation runs on which trigger? |

Design decisions are in [design.md](design.md); the ordered, test-named work is in
[tasks.md](tasks.md).

## Relied on

- `docs/` and `.claude/rules/` of the project-template (layering: `core/` pure, adapters thin;
  settings declared once; cloud changes only through Terraform and never applied by CI).
- No context-lake pages and no earlier change: this is the first change in this repository.

## Non-goals

- Agent evaluation (tool selection, query formulation) and generation evaluation (did the agent
  apply the standards). The layers stay independent; only retrieval ships in V1.
- Migrating the vector database or ingestion pipeline into Bedrock Knowledge Bases.
- Evaluating the quality of the ingestion pipeline's source documents.
- Judge providers other than Bedrock. The provider interface is designed so another can be added
  later; none is built.
- Step Functions orchestration and ECS Fargate execution. Both are optional Terraform switches,
  off by default, and not part of the MVP.
- Any production AWS resource or real dataset. This PR creates none; the plan's example policy
  documents (ADR-0042 and similar) are fictional.
