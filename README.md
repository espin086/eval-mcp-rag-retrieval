<p align="center">
  <img src="docs/assets/banner.svg" alt="eval-mcp-rag-retrieval: measure whether your MCP server retrieves the right context" width="100%">
</p>

**Measure whether your MCP server retrieves the right context, and block a release when it does not.**

[![CI](https://github.com/espin086/eval-mcp-rag-retrieval/actions/workflows/ci.yml/badge.svg)](https://github.com/espin086/eval-mcp-rag-retrieval/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Fespin086%2Feval-mcp-rag-retrieval%2Fbadges%2Fcoverage.json)](https://github.com/espin086/eval-mcp-rag-retrieval/actions/workflows/ci.yml)
[![CodeQL](https://github.com/espin086/eval-mcp-rag-retrieval/actions/workflows/codeql.yml/badge.svg)](https://github.com/espin086/eval-mcp-rag-retrieval/actions/workflows/codeql.yml)
[![License](https://img.shields.io/github/license/espin086/eval-mcp-rag-retrieval)](https://github.com/espin086/eval-mcp-rag-retrieval/blob/main/LICENSE)

## Why it matters

Coding agents write code from whatever context an MCP server hands them. If the server misses a
mandatory architecture decision or security standard, or returns a superseded one, the agent
produces code that breaks policy and nobody sees it until review. This project makes retrieval
quality a number that is measured on every change and a gate a release must pass.

## What you can do with it

| You want to | The framework gives you |
|---|---|
| Know whether retrieval is correct | Precision@K, Recall@K, MRR and NDCG@K against a human-reviewed golden dataset |
| Judge meaning, not just document IDs | Amazon Bedrock retrieve-only RAG evaluations for context relevance and coverage, with no move into Bedrock Knowledge Bases |
| Catch leaks and stale answers | Authorization, freshness and deletion-integrity tests; one verified unauthorized result blocks a release |
| Tell a real gain from noise | Paired bootstrap confidence intervals over per-query differences, with query variants grouped |
| Gate changes automatically | GitHub Actions: offline checks on pull requests, nightly full runs, held-out regression before release |

## See it in action

Planned commands (see the [OpenSpec change](openspec/changes/0001-mcp-retrieval-evals/proposal.md)):

```bash
mcp-eval validate --suite golden
mcp-eval run --target staging --suite golden --judge bedrock
mcp-eval compare --baseline baseline.json --candidate candidate.json
```

## Get started

This repository is the scaffold and the plan. Implementation lands in follow-up pull requests,
one per wave of [tasks](openspec/changes/0001-mcp-retrieval-evals/tasks.md).

```bash
git clone https://github.com/espin086/eval-mcp-rag-retrieval
cd eval-mcp-rag-retrieval
make install      # uv env from the lock file, pre-commit hooks
make check        # ruff, mypy, pytest, openspec validate
```

## How it works

Three layers stay independent so each can be benchmarked on its own: retrieval (did we fetch the
right context), agent (did it call the right tool with the right query) and generation (did it
apply what it fetched). Version 1 covers retrieval. A runner calls the MCP server through an
adapter, normalizes the ranked results, then scores them with deterministic metrics, Bedrock
judges and governance tests, and writes a report and a pass or fail decision.

**Built with**
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)
![MCP](https://img.shields.io/badge/MCP-000000?logo=modelcontextprotocol&logoColor=white)
![Typer](https://img.shields.io/badge/Typer-000000?logo=typer&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Ruff](https://img.shields.io/badge/Ruff-D7FF64?logo=ruff&logoColor=black)
![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit&logoColor=black)
![OpenSpec](https://img.shields.io/badge/OpenSpec-444444)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white)

## Status and roadmap

Planning stage: the repository holds the project-template scaffold and the OpenSpec change
`0001-mcp-retrieval-evals`. No evaluation code, AWS resources or datasets exist yet.

| Wave | Delivers |
|---|---|
| A | Contracts and schemas, MCP adapter, deterministic metrics, CLI |
| B | Reporting, paired-bootstrap regression and decision gate |
| C | Bedrock evaluation jobs, Terraform, GitHub OIDC |
| D | 100-case golden dataset, governance suites |
| E | GitHub Actions: pull request, nightly and release gates |

## For developers

### Read next

- [OpenSpec change 0001](openspec/changes/0001-mcp-retrieval-evals/proposal.md): proposal, design, specs and tasks
- [OpenSpec change 0002](openspec/changes/0002-sample-retrieval-target/proposal.md): sample target on Bedrock Knowledge Bases with S3 Vectors, plus the MultiHop-RAG benchmark
- [CONTRIBUTING](CONTRIBUTING.md), [CHANGELOG](CHANGELOG.md) and [SECURITY](SECURITY.md)
- [Runbooks](docs/runbooks/README.md), [Releasing](docs/RELEASING.md), [Observability](docs/OBSERVABILITY.md)

### Install paths for the template-provided package

The package currently ships the template's `hello` command as a placeholder. The adapters are
optional extras: `api` for `serve`, `mcp` for `mcp`, `tui` for `tui`, `all` for all three.

| Path | Command | Works |
|---|---|---|
| uv tool, from GitHub | `uv tool install "eval-mcp-rag-retrieval[all] @ git+https://github.com/espin086/eval-mcp-rag-retrieval"` | now |
| uvx, no install | `uvx --from "eval-mcp-rag-retrieval[mcp] @ git+https://github.com/espin086/eval-mcp-rag-retrieval" eval-mcp-rag-retrieval mcp` | now |
| pip, from GitHub | `pip install "eval-mcp-rag-retrieval[all] @ git+https://github.com/espin086/eval-mcp-rag-retrieval"` | now |
| uv tool or pip, from PyPI | `uv tool install "eval-mcp-rag-retrieval[all]"` | after the first PyPI release |
| Homebrew | `brew install espin086/tap/eval-mcp-rag-retrieval` | after a release with `BREW_TAP` set |
| Docker, from a registry | `docker run --rm espin086/eval-mcp-rag-retrieval --version` | after a release with registry secrets set |

### Layout

```
src/eval_mcp_rag_retrieval/   core/ (pure logic)  cli/ rest/ mcp_server/ tui/ (thin adapters)
tests/                        core, adapters, architecture, packaging and gate contracts
openspec/                     config.yaml, project.md, changes/, specs/
.claude/ .agents/             hooks, agents, skills and rules from project-template
.github/                      workflows, issue forms, pull request template
```
