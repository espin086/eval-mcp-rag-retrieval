# 0001 — Design

## Architecture

```mermaid
flowchart TD
    subgraph SUT[System under evaluation]
        F[MCP server] --- E[(Vector database)]
    end
    subgraph FW[eval-mcp-rag-retrieval]
        G[Golden dataset] --> H[Runner]
        H --> I[MCP adapter]
        I -->|tools/call| F
        F -->|ranked context| J[Normalized results]
    end
    J --> K[Deterministic metrics]
    J --> N[Governance checks]
    J --> L[S3 JSONL dataset] --> M[Bedrock evaluation job]
    K --> O[Report and decision]
    N --> O
    M --> O
    O --> P[Paired-bootstrap regression] --> Q[CI quality gate]
```

The logic is pure and lives in `core/`: metrics, bootstrap, decision rules, dataset and result
models. Everything with I/O is a thin adapter: the MCP client, the S3 and Bedrock calls, the
file writers and the Typer CLI. This is the project-template rule, enforced by
`tests/architecture/`.

## Decisions

### D1. Names

The repository is `eval-mcp-rag-retrieval` and the Python distribution and package follow it
(`eval_mcp_rag_retrieval`), because the project-template derives badges, image names and URLs
from the repository name. The proposal's working name was `mcp-retrieval-evals`. The user-facing
command is `mcp-eval` and is added as a second console script; the template's
`eval-mcp-rag-retrieval` entry point remains. AWS stays out of every name so another judge
provider can be added.

### D2. Provider seam

`JudgeProvider` is a small protocol in `core/` (`prepare(results) -> JudgeJob`, `collect(job) ->
JudgeScores`). Bedrock is the only implementation. `--judge off` never imports `boto3`.

### D3. Metric definitions

For a query with relevant set `G`, top-`k` list `R`: `P@k = |R ∩ G| / k` (the denominator is `k`
even when fewer than `k` results come back), `R@k = |R ∩ G| / |G|`, reciprocal rank `1/rank` of
the first relevant result or `0`, and `NDCG@k = DCG@k / IDCG@k` with gain `2^rel − 1` and
discount `log2(i + 1)`. Graded relevance (`rel`) comes from the case file; the default is binary.
`MRR` and aggregate figures are macro averages over the cases that define the metric.
Results are compared by **document identifier**, never by passage text, after normalization
(D4). Chunk identifiers are recorded for diagnosis only.

Recall@5 is the headline metric: missing a mandatory architectural or security standard is the
costly failure.

### D4. Identity normalization

A server may return an ID, a source path or both. The adapter maps each result to
`(document_id, chunk_id, rank, score, text, source_path, revision)`; `document_id` is the
canonical file name or ADR identifier as configured per target in `targets.yaml`. Results that
share a `document_id` are collapsed to the best-ranked chunk for document-level metrics, and the
rank used is the rank of that best chunk after collapse (duplicates do not consume rank).

### D5. Cases with no supporting evidence

A case with empty `expected_documents` has no recall or MRR; it is excluded from those averages
and scored by *abstention*: it passes when the server returns no results, or every result's
score is below the target's configured `abstain_below` threshold. This is the weakest-specified
part of the plan: servers rarely return nothing. The threshold is a per-target setting and
**calibrated in task E2**; until then abstention is reported but does not gate.

### D6. Governance

`forbidden_documents` lists items that must never appear (superseded or deleted). Authorization
cases run under a named `principal_ref` resolved by the target config to credentials supplied
through the environment; the dataset never contains a secret. A returned document the principal
is not entitled to (per `access_policy.yaml` in the dataset) is an *unauthorized result*. Any
verified unauthorized result sets `decision.blocking = true` regardless of aggregates.
Per-query results are classed **restricted** (they can contain retrieved enterprise text) and
are written only to the encrypted results bucket, never to CI logs or pull request comments.

### D7. Bedrock path

Evaluation uses `CreateEvaluationJob` with a RAG evaluation over precomputed retrieval results
(the plan cites `precomputedRagSourceConfig.retrieveSourceConfig` under `RagEvaluation`) and the
built-in `Builtin.ContextRelevance` and `Builtin.ContextCoverage` metrics. Context coverage needs
a reference answer, so cases without one are scored for relevance only. The exact request shape,
regional availability and judge-model choice are **verified against current AWS documentation in
task C1 before any code is written**; this document does not freeze them. Terraform provisions
the surrounding resources; Python submits individual jobs, because jobs are per-run, not
infrastructure.

### D8. Statistical comparison

For each metric and case `i`, `Δi = M_candidate,i − M_baseline,i` and `Δ̄ = mean(Δi)`. A paired
bootstrap resamples **groups** (cases sharing a `query_group`, e.g. paraphrases of one question)
with replacement, 10,000 replicates and a fixed seed recorded in the manifest, and reports a 95%
percentile interval. The 100-case set is treated as a pilot: intervals are expected to be wide,
and the report says so rather than hiding it. A gate fails on a metric when the upper bound of
its interval lies below the configured tolerance (a significant regression), not on the point
estimate alone.

### D9. Decision rule

`decision.json` records each rule with its inputs and verdict. Rules, in order: (1) any
unauthorized result blocks; (2) any `forbidden_documents` hit blocks; (3) a significant
regression on a gated metric blocks; (4) an absolute floor (for example Recall@5) below its
`thresholds.yaml` value blocks; (5) a latency or error-rate budget breach blocks. Threshold
values are set from the pilot in E2; they are not in this change.

### D10. Dataset

100 human-reviewed cases: architecture decisions and policies 25, semantic variations 20,
multi-document 15, CRUD and freshness 15, no supporting evidence 10, authorization 15. A
stratified 20 are reserved as a held-out set used only by the release gate, never for tuning.
Cases carry `case_id`, `query`, `category`, `query_group`, `expected_documents` (optionally
graded), `forbidden_documents`, `reference_answer`, `top_k`, `principal_ref` and `split`
(`dev` or `heldout`). Synthetic cases live apart from golden cases and can never enter the
held-out split.

### D11. Infrastructure

One Terraform module `infra/modules/evaluation` with `dev` and `prod` environments: an input
bucket and a results bucket (KMS encryption, versioning, retention from
`artifact_retention_days`), a Bedrock evaluation role, a runner role assumed through GitHub
OIDC scoped to the repository, and CloudWatch logging. Step Functions and ECS Fargate are
variables defaulting to `false`. CI runs `terraform fmt`, `validate` and `plan`; **CI never
applies** (`.claude/rules/cloud-deploy.md`). Nothing is created by this change.

## Risks and open questions

- **Abstention scoring** (D5) is under-specified and may need a different definition.
- **Statistical power** with about 80 dev cases: intervals will be wide; the dataset may need to
  grow before thresholds mean much.
- **Labeling capacity**: a part-time domain reviewer limits how fast the 100 cases land; the
  schedule is conditional on it.
- **Bedrock coverage** (D7): availability by region and judge model must be confirmed (C1).
- **MCP server contract**: the server should return document IDs, chunk IDs, ranked passages,
  source paths and revisions. If it does not, adapter work (or a server change) is needed first.
- **Package naming** (D1) deviates from the working name; confirm before the first release.
