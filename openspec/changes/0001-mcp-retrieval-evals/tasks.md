# 0001 — Tasks

Implementation starts only after this planning PR merges (`CONTRIBUTING.md`). One coherent
commit per task; 1–3 related tasks per PR; each task under two hours and named by the test that
proves it. Every scenario in `specs/` gets a test whose name states it. Each commit that changes
user-visible behavior adds a `CHANGELOG.md` `[Unreleased]` line.

Schedule assumes one experienced engineer, existing MCP staging access and a part-time domain
reviewer: MVP (waves A and B) about 2 weeks, enterprise pilot (all waves) about 4 weeks, subject
to infrastructure access and labeling availability.

## Wave A — Foundation and retrieval engine (days 1–5)

- [ ] **A1. Contracts** — Pydantic models in `core/contracts/`: `EvalCase`, `NormalizedResult`,
      `CaseResult`, `RunManifest`, `Decision`. JSON Schemas generated into `datasets/schemas/`.
      Test: `tests/unit/test_contracts.py::test_valid_case_round_trips`,
      `::test_unknown_category_rejected`, `::test_schema_files_match_models`.
- [ ] **A2. Dataset loader and `validate`** — load cases, check uniqueness, composition,
      split rules, secret patterns; `mcp-eval validate`.
      Test: `tests/unit/test_dataset.py::test_duplicate_case_id_fails`,
      `::test_category_counts_checked`, `::test_synthetic_cannot_be_heldout`,
      `::test_credential_like_value_blocked_without_echo`.
- [ ] **A3. Metrics: precision, recall, MRR** — pure functions, known-answer fixtures.
      Test: `tests/unit/test_metrics.py::test_precision_recall_known_answer`,
      `::test_reciprocal_rank_zero_when_missing`, `::test_short_list_uses_k_denominator`.
- [ ] **A4. Metrics: NDCG@k, duplicates, exclusions** — graded gains, collapse of duplicate
      chunks, exclusion of undefined cases with counts.
      Test: `tests/unit/test_metrics.py::test_ndcg_graded_known_answer`,
      `::test_duplicate_chunks_count_document_once`,
      `::test_no_evidence_case_excluded_from_recall_average`.
- [ ] **A5. Operational metrics** — p50/p95/p99 (linear interpolation) and error rate.
      Test: `tests/unit/test_latency.py::test_percentiles_known_answer`,
      `::test_error_rate`.
- [ ] **A6. Fake MCP server and adapter** — in-process fake; adapter over the official MCP SDK;
      normalization and identity rule; errors recorded as data.
      Test: `tests/contract/test_adapter.py::test_wellformed_response_normalized`,
      `::test_missing_document_id_derived_from_path`, `::test_unidentified_counted`,
      `::test_server_error_recorded_and_run_continues`.
- [ ] **A7. Targets config** — `configs/targets.yaml` loader, credentials by env reference,
      declared as settings once.
      Test: `tests/unit/test_targets.py::test_unknown_target_lists_declared`,
      `::test_credentials_read_from_named_env_only`.
- [ ] **A8. Runner and `run --judge off`** — orchestrates dataset, adapter, metrics; writes
      per-query results. Test: `tests/unit/test_runner.py::test_run_writes_per_query_results`,
      `::test_heldout_not_loaded_for_dev_split`.
- [ ] **A9. CLI shell** — `mcp-eval` console script, exit codes `0/1/2/3`, `--version`.
      Test: `tests/test_cli.py::test_version`, `::test_usage_error_exits_2`,
      `::test_blocking_decision_exits_1`.
- [ ] **A10. Layering** — architecture tests cover the new packages.
      Test: `tests/architecture/test_layering.py` (existing) passes with `core/` free of I/O and
      `boto3` imported only under `bedrock/`; `::test_boto3_only_in_bedrock_package`.

## Wave B — Governance, reporting and regression (week 2)

- [ ] **B1. Governance checks** — unauthorized results, forbidden hits, freshness, deletion
      integrity, restricted output. Test: `tests/unit/test_governance.py::test_unauthorized_result_blocks`,
      `::test_forbidden_document_hit_blocks`, `::test_stale_revision_fails`,
      `::test_deleted_document_must_be_absent`, `::test_violation_output_has_ids_not_text`.
- [ ] **B2. Decision rules** — `thresholds.yaml` loader, ordered rules, single blocking flag.
      Test: `tests/unit/test_decision.py::test_unauthorized_blocks_alone`,
      `::test_all_rules_pass_not_blocking`, `::test_rule_records_inputs_and_verdict`.
- [ ] **B3. Artifacts** — `manifest.json`, `metrics.json`, `decision.json`, atomic writes.
      Test: `tests/unit/test_artifacts.py::test_manifest_pins_inputs`,
      `::test_partial_write_leaves_no_complete_decision`.
- [ ] **B4. Report** — `report.md` comparison table with sample sizes.
      Test: `tests/unit/test_report.py::test_table_has_every_gated_metric`,
      `::test_low_power_warning`.
- [ ] **B5. Paired bootstrap** — grouped, seeded, known-answer.
      Test: `tests/unit/test_bootstrap.py::test_constant_difference_gives_point_interval`,
      `::test_reproducible_with_seed`, `::test_groups_resampled_whole`.
- [ ] **B6. `compare` command** — pairing by case ID, `--intersect`, significance in decision.
      Test: `tests/test_cli.py::test_compare_mismatched_cases_exits_2`,
      `::test_compare_significant_regression_blocks`.

## Wave C — AWS integration (weeks 2–3)

- [ ] **C1. Verify Bedrock facts** — confirm against current AWS documentation: the
      `CreateEvaluationJob` retrieve-only request shape, input JSONL format, supported judge
      models and regions, and built-in metric names; record findings in
      `docs/evaluation-methodology.md` and amend design D7 in a planning amendment if they differ.
      Test: `tests/test_docs.py::test_bedrock_assumptions_documented`.
- [ ] **C2. JSONL builder** — results to Bedrock input; reference answer only when present.
      Test: `tests/unit/test_bedrock_dataset.py::test_one_line_per_case_in_rank_order`,
      `::test_reference_answer_only_when_present`.
- [ ] **C3. Job client** — submit, poll, read results, with boto3 stubbed; failure is
      `unavailable`. Test: `tests/unit/test_bedrock_job.py::test_request_contains_configured_resources`,
      `::test_failed_job_marks_judge_unavailable`, `::test_judge_off_never_imports_boto3`.
- [ ] **C4. Provider seam** — `JudgeProvider` protocol; Bedrock implements it; report keeps
      judged scores separate. Test: `tests/unit/test_judge_provider.py::test_second_provider_needs_no_runner_change`.
- [ ] **C5. Terraform module** — buckets, KMS, roles, OIDC trust, CloudWatch; optional switches
      off. Test: `tests/architecture/test_terraform.py::test_module_variables_match_spec`,
      `::test_trust_policy_scoped_to_repository`, `::test_optional_parts_default_off`.
- [ ] **C6. Environments** — `infra/envs/dev` and `prod`; `fmt` and `validate` clean.
      Test: `tests/architecture/test_terraform.py::test_envs_exist_and_call_module`;
      CI job `terraform` runs `fmt -check` and `validate`.

## Wave D — Dataset (week 3, gated on the domain reviewer)

- [ ] **D1. Dataset guide** — authoring and review rules in `docs/evaluation-methodology.md`;
      case template and access-policy example using the fictional policy corpus.
      Test: `tests/unit/test_dataset.py::test_example_case_validates`.
- [ ] **D2. First 25 architecture cases** with reviewer sign-off recorded in the case file.
      Test: `mcp-eval validate --suite golden` in CI.
- [ ] **D3. Remaining 75 cases** by category, 20 stratified to `heldout`.
      Test: `tests/unit/test_dataset.py::test_golden_composition_is_100_with_20_heldout`.
- [ ] **D4. CRUD and authorization fixtures** — change scripts, entitlement policy.
      Test: `tests/unit/test_governance.py::test_crud_case_requires_post_ingestion_check`.

## Wave E — Automation and production readiness (weeks 3–4)

- [ ] **E1. Workflows** — `evaluate.yml`, `nightly.yml`, `terraform.yml`; OIDC, no stored keys,
      forks get no secrets, summaries carry IDs only.
      Test: `tests/architecture/test_workflows.py::test_no_long_lived_aws_keys`,
      `::test_terraform_workflow_never_applies`, `::test_fork_prs_get_no_cloud_credentials`.
- [ ] **E2. Calibration** — run the pilot, measure variability, set `thresholds.yaml` and the
      abstention threshold; document in an ADR under `docs/adr/`.
      Test: `tests/unit/test_decision.py::test_thresholds_file_has_every_gated_metric`.
- [ ] **E3. Observability** — CloudWatch metrics for run duration, error rate and decision;
      reuses the template telemetry. Test: `tests/test_telemetry.py::test_run_emits_decision_metric`.
- [ ] **E4. Docs and runbook** — `docs/architecture.md`, `docs/evaluation-methodology.md`,
      `docs/runbook.md`; README status updated. Test: `tests/test_docs.py` runbook-command check.
- [ ] **E5. Release gate** — held-out suite wired into the production release workflow.
      Test: `tests/architecture/test_workflows.py::test_release_requires_heldout_decision`.
