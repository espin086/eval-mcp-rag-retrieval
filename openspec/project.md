# eval-mcp-rag-retrieval

## What this is

An evaluation framework for MCP-based context retrieval systems: deterministic information
retrieval metrics, Amazon Bedrock LLM-as-a-judge evaluations and CI/CD quality gates. Built from
`espin086/project-template`. The plan is change `0001-mcp-retrieval-evals`.

## Where things live

| Thing | Path |
|---|---|
| Design decisions, rules, templates (shared across projects) | `context-lake/` (optional folder, empty in the template) |
| Specs and changes for this repo | `openspec/` |
| Agent harness (hooks, agents, skills, rules) | `AGENTS.md`, linked `.agents/` skills/rules, Claude-specific runtime in `.claude/` |
| Package | `src/eval_mcp_rag_retrieval/` (`core/` pure; `cli/`, `rest/`, `mcp_server/` and `tui/` adapters) |
| Gates | `.github/workflows/{ci,pr-gates,claude-review,codeql}.yml` |
| Release | `.github/workflows/release.yml`, `docs/RELEASING.md` |
| Settings, doctor, secrets (planned) | `src/<pkg>/{settings,config,doctor}.py`, `secrets/` — change 0003 |
| Cloud deployment, GCP or AWS (planned) | `src/<pkg>/cloud/`, `deploy/terraform/<target>/` — change 0004; rule `.claude/rules/cloud-deploy.md` |

## The one architectural rule

Logic in `core/` is pure and tested against known answers. Adapters hold no logic.
`tests/architecture/test_layering.py` enforces it.

Contribution sequence: GitHub issue → OpenSpec planning PR merged by maintainer → small
implementation PRs. See CONTRIBUTING.md. Current path-only gate limitations and the planned
stronger verification are recorded in change 0002.
