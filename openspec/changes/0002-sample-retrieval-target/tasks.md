# 0002 — Tasks

Implementation starts only after this planning PR merges and 0001's plan has merged
(`CONTRIBUTING.md`). One coherent commit per task; each task under two hours and named by the
test that proves it. Nothing here deploys anything: deployment is the operator's step (wave D).

Depends on 0001 tasks A1 (contracts), A6 (adapter and fake server) and A7 (targets config).

## Wave A — Corpus and cases (offline)

- [ ] **A1. Inspect the benchmark and confirm terms** — download MultiHop-RAG once by hand,
      record the real file names and fields in `docs/evaluation-methodology.md`, and confirm the
      dataset and source-article license terms. Stop and report if redistribution or use is not
      permitted. Test: `tests/test_docs.py::test_benchmark_schema_and_license_documented`.
- [ ] **A2. Fetcher** — `mcp-eval dataset fetch multihop-rag` into a git-ignored cache with a
      lock file (revision, content hash) and the license notice.
      Test: `tests/unit/test_fetch.py::test_lock_file_records_revision_and_hash`,
      `::test_license_notice_printed`; `tests/test_repo_files.py::test_benchmark_data_not_tracked`.
- [ ] **A3. Converter** — benchmark queries to golden-format cases, deterministic split and group.
      Test: `tests/unit/test_benchmark_cases.py::test_evidence_becomes_expected_documents`,
      `::test_no_evidence_query_becomes_no_evidence_case`, `::test_rerun_is_byte_identical`,
      `::test_missing_field_fails_naming_it`.
- [ ] **A4. Fixture** — hand-written fixture of at most ten articles and their queries for
      offline tests. Test: `tests/unit/test_benchmark_cases.py::test_fixture_builds_a_valid_suite`.
- [ ] **A5. Synthetic corpus** — about twelve fictional documents with sidecars: current,
      superseded (with `superseded_by`), restricted by group.
      Test: `tests/unit/test_corpus.py::test_sidecar_requires_all_fields`,
      `::test_superseded_points_at_existing_replacement`, `::test_no_secret_patterns`.
- [ ] **A6. Governance cases for the synthetic corpus** — authorization, forbidden-document and
      freshness cases in the 0001 schema. Test:
      `tests/unit/test_dataset.py::test_synthetic_governance_cases_validate`.

## Wave B — API and MCP bridge (offline, fakes only)

- [ ] **B1. Response mapping** — pure function from a recorded Knowledge Base response to the API
      response. Test: `tests/unit/test_mapping.py::test_known_answer_mapping`,
      `::test_ranks_start_at_one_and_order_by_score`.
- [ ] **B2. Lambda handler** — validation, principal filter, error codes, no text in logs,
      boto3 stubbed. Test: `tests/unit/test_handler.py::test_empty_query_returns_400`,
      `::test_unknown_principal_returns_403`, `::test_unentitled_principal_gets_no_restricted_doc`,
      `::test_backend_failure_returns_502_without_query_in_log`.
- [ ] **B3. SigV4 client** — signing and the HTTP call, in `core/` as pure signing plus a thin
      adapter. Test: `tests/unit/test_signing.py::test_known_answer_signature`.
- [ ] **B4. Sample MCP server** — `mcp-eval sample-server`, one `retrieve` tool, errors as tool
      results. Test: `tests/mcp_server/test_sample_server.py::test_retrieve_is_listed`,
      `::test_call_returns_normalized_results`, `::test_api_502_is_a_tool_error_and_server_survives`,
      `::test_missing_endpoint_exits_3_naming_the_setting`.
- [ ] **B5. Adapter contract** — the 0001 adapter runs against the sample server with a fake API.
      Test: `tests/contract/test_sample_target.py::test_sample_target_needs_no_adapter_change`.

## Wave C — Terraform (static checks only)

- [ ] **C1. Verify AWS behavior** — against current AWS documentation confirm: S3 Vectors
      metadata filtering through Knowledge Base Retrieve, supported regions for S3 Vectors plus the
      embedding model, the minimum Terraform AWS provider version and the S3 Vectors resource
      names. Amend design D5 and D1 in a planning amendment if they differ.
      Test: `tests/test_docs.py::test_aws_assumptions_documented`.
- [ ] **C2. API Gateway type** — pick HTTP or REST API on IAM authorization plus throttling;
      record the decision. Test: `tests/architecture/test_terraform.py::test_gateway_requires_iam_auth`.
- [ ] **C3. Module `sample-target`** — documents bucket, S3 Vectors bucket and index, Knowledge
      Base, data source, roles, provider pin. Test: `tests/architecture/test_terraform.py::test_no_opensearch_resources`,
      `::test_index_dimension_matches_embedding_model`, `::test_provider_pin_meets_minimum`,
      `::test_kb_role_is_least_privilege`.
- [ ] **C4. Lambda and API Gateway resources** — packaging, IAM auth, throttle, log group without
      query text. Test: `tests/architecture/test_terraform.py::test_runner_role_only_invoke_permission`.
- [ ] **C5. Cost guard** — budget at 80 percent, required tags, region precondition.
      Test: `tests/architecture/test_terraform.py::test_budget_refuses_nonpositive`,
      `::test_every_resource_has_required_tags`.
- [ ] **C6. `dev` environment** — `fmt` and `validate` clean without credentials; CI job added.
      Test: CI `terraform` job; `tests/architecture/test_workflows.py::test_terraform_never_applies`.

## Wave D — Operations and runbook

- [ ] **D1. `corpus sync`** — upload, start ingestion, poll, skip when unchanged, boto3 stubbed.
      Test: `tests/unit/test_corpus_sync.py::test_call_sequence`, `::test_unchanged_skips_ingestion`,
      `::test_failed_job_exits_1_with_reason`, `::test_refuses_undeclared_environment`.
- [ ] **D2. CRUD commands** — create, update, delete with `--confirm` for delete.
      Test: `tests/unit/test_corpus_sync.py::test_delete_requires_confirm_and_lists_targets`.
- [ ] **D3. Runbook** — operator steps: prerequisites (model access, region, credentials), plan
      and apply, sync, run, **destroy and verify nothing tagged `eval-sample-target` remains**,
      and the pricing recheck. Test: `tests/test_docs.py` runbook-command check.
- [ ] **D4. Targets entry** — `sample` target in `configs/targets.yaml`; `benchmark` suite wired
      into `mcp-eval run`. Test: `tests/unit/test_targets.py::test_sample_target_declared`,
      `tests/test_cli.py::test_run_benchmark_suite_is_separate_from_golden`.
