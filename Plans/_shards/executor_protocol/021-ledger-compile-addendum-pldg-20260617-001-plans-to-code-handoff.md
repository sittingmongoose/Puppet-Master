# Shard 021: Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

Source: `Plans/Executor_Protocol.md`

Source lines: L6365-L6684

Source SHA256: `c4d91a5d9ef2bbc5521e6ccf7670d4a246363f8763ad4d889e7d1f59c4877809`

---

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### EP-099 - Executor Intake For WorkNode Requests

```yaml
plan_unit_id: EP-099
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
    WorkNode requests become runnable only after Executor intake validates graph integrity, source-control requirements, test bindings, model routing, authority requirements, readiness prerequisites, and scheduler metadata. ExecutorIntakeReport is the boundary artifact proving that a WorkNodeRequest was accepted, rejected, or blocked. The strict runtime contract packet defines non-executable WorkGraph draft and WorkNodeRequest shapes before dispatch; Executor owns runnable dispatch, ready-state evaluation, capacity-aware scheduling, retry/backoff, blocked-state recovery, and failure-class recovery after explicit runtime enablement and accepted intake.
gui_related: false
gui_classification_reason: Intake, scheduling, retry, and blocked recovery are runtime protocol behavior, not visual presentation.
depends_on: [PNC-013, SP-231, PNC-014]
unblocks: [EP-100, EP-101, EP-102, GRS-030]
acceptance_criteria:
  - WorkNodeRequest records cannot bypass Executor intake.
  - ExecutorIntakeReport validates graph integrity, source-control/test/model/authority metadata, readiness prerequisites, and scheduler metadata.
  - PlanCompile remains unable to dispatch runnable WorkNodes directly.
  - The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: executor_intake_bypass
reasoning_tier: high
context_scope: executor_worknode_request_intake
implementation_surfaces: [Plans/Executor_Protocol.md, Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: executor_intake_boundary, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0016
  - pldg-20260617-001-plans-to-code-handoff:atom-0042
  - pldg-20260617-001-plans-to-code-handoff:dec-0005
preserved_exact_tokens:
  - "ExecutorIntakeReport"
  - "WorkNodeRequest"
  - "readiness prerequisites"
  - "Executor intake"
  - "not runnable WorkNodes"
negative_constraints:
  - Do not let WorkNodeRequest bypass Executor intake.
  - Do not let PlanCompile directly dispatch worker execution.
owner_hints:
  - Plans/Executor_Protocol.md
  - Plans/Plan_To_Node_Compilation.md
```

### EP-100 - Source-Control And Model Preflight Execution Context

```yaml
plan_unit_id: EP-100
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  Executor intake and dispatch must establish a source-control execution context and model-resolution context before mutation-capable work starts. The execution context preserves repo_id, worktree_id, worktree_path, branch_ref, branch_head_state, baseline_commit_oid, head_commit_oid, safe_point_id, changed_files, conflict_refs, dirty_state_policy, conflict_policy, merge_policy, github_policy, rollback_available, rollback_ref, and restore_command_or_action. Model routing preserves requested_lane, requested_model_profile, effective_model_profile, fallback_used, fallback_reason, and capability_checks. PlanCompile does not own source control; source control, worktrees, safe points, snapshots, rollback, FileSafe, and GitHub promotion apply after Executor accepts WorkNode requests.
  This PlanUnit is the source-control execution contract, and GitHub optional promotion cannot replace local execution truth. Recovery/fresh-attempt preflight conditionally validates the closed safe_point, historical_commit, and worktree_head baseline targets; an exact baseline receipt and verified postcondition precede successor-attempt dispatch.
gui_related: false
gui_classification_reason: Execution preflight and model receipt fields are backend runtime contracts.
depends_on: [EP-099, MS-111, W-072, F2-189]
unblocks: [EP-102, POA-048, RAP-029]
acceptance_criteria:
  - Mutation-capable WorkNodes have repo/worktree/baseline/safe-point context before risky execution.
  - Historical recovery accepts only a full immutable commit OID and preserves the source dirty worktree; worktree-head recovery performs no mutation and requires exact OID plus state digest.
  - Safe-point retry consumes FileSafe/Contracts/storage owner results and preserves blocked/recovery anchors on refusal, verified rollback, recovery-required, or unavailable recovery material.
  - Model resolution receipts are captured before dispatch and visible to receipt consumers.
  - GitHub is optional promotion/output and local source-control/worktree state remains execution truth.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: unsafe_execution_context
reasoning_tier: high
context_scope: executor_preflight_context
implementation_surfaces: [Plans/Executor_Protocol.md, Plans/WorktreeGitImprovement.md, Plans/FileSafe.md, Plans/Models_System.md, Plans/GitHub_Integration.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: source_control_and_model_preflight, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0024
  - pldg-20260617-001-plans-to-code-handoff:atom-0035
  - pldg-20260617-001-plans-to-code-handoff:atom-0038
  - pldg-20260617-001-plans-to-code-handoff:dec-0015
preserved_exact_tokens:
  - "source-control execution contract"
  - "worktrees"
  - "snapshots"
  - "safe points"
  - "branch_head_state"
  - "head_commit_oid"
  - "changed_files"
  - "conflict_refs"
  - "rollback_ref"
  - "rollback"
  - "FileSafe"
  - "GitHub optional"
  - "PR"
  - "GitHub Actions"
  - "local source-control truth"
  - "requested_model_profile"
  - "effective_model_profile"
negative_constraints:
  - Do not make PlanCompile own source-control mutation.
  - Do not require GitHub for local-only project completion.
  - Do not substitute branch names, moving refs, current HEAD, another worktree, or a newer safe point for the commanded baseline.
owner_hints:
  - Plans/Executor_Protocol.md
  - Plans/WorktreeGitImprovement.md
  - Plans/FileSafe.md
  - Plans/GitHub_Integration.md
  - Plans/GitHub_API_Auth_and_Flows.md
```

### EP-101 - Automated Test Binding Intake

```yaml
plan_unit_id: EP-101
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  Executor intake must validate WorkNode test_binding fields before dispatch: required capabilities, required harnesses, generated/reused tests, generated_test_ids, reused_test_ids, completion commands, browser/session requirements, emulator requirements, visual evidence requirements, flake policy, expected artifacts, and test_gap_policy. WorkNode completion cannot depend on human eyeballing. If automatic verification is unavailable, Executor blocks the WorkNode or requests test-harness work rather than marking it complete.
  Executor test intake preserves generated_test_ids, reused_test_ids, browser_session_required, visual_evidence_required, browser/GUI/device sessions, and manual_only_acceptance_not_allowed before completion is accepted.
  Intake runs request_carry_check (Plans/Plan_To_Node_Compilation.md#PNC-042) and refuses a request with a finding, and one whose check has no accepted check_acceptance_receipt for its present SHA-256 (Plans/Plan_To_Node_Compilation.md#PNC-043).
gui_related: true
gui_classification_reason: Browser/session requirements, emulator requirements, screenshots, and visual evidence are user-visible verification surfaces.
depends_on: [EP-099, ATS-003, ATS-004]
unblocks: [EP-102, GRS-030, RAP-029]
acceptance_criteria:
  - Test binding is validated during Executor intake before runnable dispatch.
  - Manual-only acceptance is not sufficient for WorkNode completion.
  - Test gaps become blockers or harness work.
  - A request that lacks a carried field, and one whose check changed after the acceptor's yes, are refused before dispatch. The mended request and the newly accepted check pass.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: unverified_execution_completion
reasoning_tier: high
context_scope: executor_test_binding
implementation_surfaces: [Plans/Executor_Protocol.md, Plans/Automated_Testing_System.md, Plans/Runtime_Artifacts_Panel.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: executor_test_binding_intake, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0029
  - pldg-20260617-001-plans-to-code-handoff:atom-0033
  - pldg-20260617-001-plans-to-code-handoff:atom-0034
  - pldg-20260617-001-plans-to-code-handoff:dec-0012
  - pldg-20260617-001-plans-to-code-handoff:dec-0013
preserved_exact_tokens:
  - "test_binding"
  - "reused_test_ids"
  - "browser_session_required"
  - "visual_evidence_required"
  - "test_gap_policy"
  - "100% automated"
  - "no human intervention"
  - "test capability blocker"
  - "test-harness WorkNode"
negative_constraints:
  - Do not make manual visual inspection a required completion step.
  - Do not silently allow unverifiable WorkNodes.
owner_hints:
  - Plans/Executor_Protocol.md
  - Plans/Automated_Testing_System.md
```

### EP-102 - Failure Signatures, Loop Breakers, And Plan Changes

```yaml
plan_unit_id: EP-102
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  Executor repair loops preserve failure_signature records with kind, normalized_key, attempt_count, last_safe_point_id, last_repair_worknode_id, overseer_reviewed, auditor_reviewed, repeated_failure_policy, escalation_lane, user_escalation_allowed, and last evidence refs. Repeated failures escalate internally through normal repair, Auditor classification, Overseer graph/work/model/source-control/test-harness repair, High-Effort/Auditor deep repair, and only then critical user escalation unless explicit HITL policy requires earlier intervention. If Plans change during execution, PlanChangeDetected pauses affected lanes, a PlanDiffImpactReport classifies nodes as unaffected, needs_recompile, invalidated, or already_safe, and Executor resumes only after graph patching/replan work and currentness gates. The ledger phrase create replan WorkNodes is disposed for this phase as future runtime-enabled replan work only; current Plans-to-code contracts do not create replan WorkNodes.
  Failure signatures expose failure_signature.kind, and external-effect preflights preserve network_access_policy, secret_access_policy, and destructive_command_policy before risky repair or execution continues. Overseer review and High-Effort Worker escalation remain internal repair routes before critical user escalation.
  The configurable repeated_failure_policy default is a repair-loop policy keyed to the same target and normalized defect signature: when the same defect signature appears in two consecutive failed verification cycles, Executor must adjust the repair strategy before another repair. failure_signature.attempt_count still counts repair attempts; the verification threshold counts failed cycles for the same target and signature, so multiple attempts within one cycle cannot satisfy it. If the repeated defect signature persists into the third failed cycle, Executor escalates to a high-end adjudicator or a root-cause replan before further repair. Both are internal ladder steps: the high-end adjudicator is the High-Effort/Auditor deep-repair step, and a root-cause replan is Overseer graph/work repair. Neither is critical user escalation unless an authority policy requires earlier user intervention.
  The repair_strategy value set, in the order Settings supplies through planning.verification.repair-strategies, is patch, replan, split_node, merge_node, widen_context, rollback, escalate_capability, assign_specialists, manual, authority_blocked. Settings orders the enabled strategies; Executor consumes that order subject to write authority, verification requirements and the internal escalation ladder. Settings order never moves manual ahead of the internal ladder or the verification gates: manual hands the decision to the user only for a true product blocker, or where explicit HITL policy requires earlier intervention.
gui_related: false
gui_classification_reason: Loop-breaker and PlanChangeDetected policy is runtime orchestration behavior.
depends_on: [EP-099, EP-100, EP-101, GRS-029, PS-116]
unblocks: [GRS-030, POA-048]
acceptance_criteria:
  - Failure signatures are normalized and counted across repair attempts.
  - The repeated_failure_policy default requires strategy adjustment after two consecutive failed verification cycles with the same defect signature for one target, and high-end adjudication or root-cause replan on the third failed cycle.
  - Settings supplies the ordered ten-value repair_strategy set; failure_signature.attempt_count does not substitute for the failed-cycle threshold.
  - manual is used only for a true product blocker or where explicit HITL policy requires earlier intervention; Settings order does not bypass the internal escalation ladder or verification gates.
  - Repeated failures route internally before user escalation in default mode.
  - Plan changes pause affected lanes and require impact classification before resume.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future failure_signature and PlanDiffImpactReport validation
risk_class: infinite_repair_loop
reasoning_tier: high
context_scope: executor_repair_loop_breakers
implementation_surfaces: [Plans/Executor_Protocol.md, Plans/Goal_Runtime_System.md, Plans/Permissions_System.md, Plans/Project_Output_Artifacts.md]
node_compile_hint: {mode: executor_loop_breaker_policy, create_worknodes: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0044
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0045
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0046
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0100
  - pldg-20260617-001-plans-to-code-handoff:atom-0046
  - pldg-20260617-001-plans-to-code-handoff:atom-0047
  - pldg-20260617-001-plans-to-code-handoff:atom-0048
  - pldg-20260617-001-plans-to-code-handoff:dec-0020
  - pldg-20260617-001-plans-to-code-handoff:dec-0021
  - pldg-20260617-001-plans-to-code-handoff:corr-0009
preserved_exact_tokens:
  - "repair-loop policy"
  - "same defect signature"
  - "two consecutive failed verification cycles"
  - "repeated defect signature"
  - "third failed cycle"
  - "high-end adjudicator"
  - "patch"
  - "replan"
  - "split_node"
  - "merge_node"
  - "widen_context"
  - "rollback"
  - "escalate_capability"
  - "assign_specialists"
  - "manual"
  - "authority_blocked"
  - "failure_signature"
  - "normalized_key"
  - "attempt_count"
  - "repeated_failure_policy"
  - "escalation_lane"
  - "Auditor classification"
  - "Overseer review"
  - "High-Effort Worker"
  - "critical user escalation"
  - "PlanChangeDetected"
  - "PlanDiffImpactReport"
  - "needs_recompile"
  - "invalidated"
  - "currentness gate"
negative_constraints:
  - Do not jump to user decision because a low-quality agent got stuck.
  - Do not create replan WorkNodes in this design-only phase.
owner_hints:
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
  - Plans/Planning_Ledger_System.md
```

### EP-103 - Plans-To-Code Execution Receipt Chain

```yaml
plan_unit_id: EP-103
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  Executor contributes the execution side of the Plans-to-Code Handoff Matrix. A complete WorkNode execution flow emits worknode_dispatch_receipt, source_control_preflight_receipt, safe_point_receipt, worknode_change_receipt, test_run_receipt, auditor_verification_receipt, repair_attempt_receipt when needed, merge_or_promotion_receipt when applicable, worknode_completion_receipt, and finalization evidence. Each transition records source artifact, destination artifact, owner, validator, receipt, retry route, rollback route, and user escalation condition. Worker claims are never enough to certify code complete.
  The receipt chain preserves source_artifact, destination_artifact, retry_route, rollback_route, all WorkNodes terminal, all automated tests passed or dispositioned, and artifact-backed handoff evidence before code completion is certified. The source-control chain must preserve the same repo_id, worktree_id, worktree_path, branch_ref, branch_head_state, baseline_commit_oid, head_commit_oid, safe_point_id, changed_files, conflict_refs, rollback_available, rollback_ref, and restore_command_or_action through preflight, safe point creation, mutation/change, optional promotion, finalization, and completion certification.
  The attempt_receipt value of Plans/storage_value_registry.json is the one cross-surface receipt of an attempt. SP-043's key orchestrator.receipt.{run_id}.{attempt_id} finds it by run and attempt. A step that starts a workflow, that builds, publishes or starts an image, or that rolls out a workload writes its references into workflow_refs, docker_refs and kubernetes_refs of this receipt, and nowhere else. A workflow_refs entry holds two facts that are never worked out from each other: the attempt_id of the receipt is the attempt that started the workflow, and tested_revision_ref is the commit or diff the workflow ran on. A rerun has its own entry with its run_attempt.
  A run is certified complete only after every required verification, receipt, authority, and finalization gate clears. Unresolved validator failure, verifier unavailability, or an exhausted repair budget never yields certified complete; existing owner policy determines the disposition of the first two. An exhausted repair budget stops the run blocked with BlockedReasonCode budget_exhausted. When Settings planning.verification.repair-budget-exhaustion is ask_exception and the DL-081 route defined by EP-1120, GRS-1122 and HITL-1120 is installed and available for this run, the blocked stop requests approval from the project owner through that route. An approved completion uses completed_with_approved_verification_exception and records the approver and remaining risks. If the route is unavailable, the run stays blocked and issues no approval request. There is no degraded run state.
gui_related: false
gui_classification_reason: Execution receipts and certification handoffs are runtime/evidence contracts.
depends_on: [EP-099, EP-100, EP-101, EP-102, PNC-014, SP-231, SP-043]
unblocks: [GRS-030, POA-048, RAP-029, CV-289]
acceptance_criteria:
  - Every Executor handoff has artifact, owner, validator, receipt, retry, rollback, and escalation fields.
  - WorkNode execution receipts distinguish dispatch, preflight, safe point, change, test, audit, repair, promotion, and completion.
  - Code completion is certified from receipts, tests, source-control state, Auditor result, blockers, and final evidence, not worker prose.
  - A run with unresolved validator failure, verifier unavailability, or exhausted repair budget cannot be certified complete.
  - An exhausted repair budget stops the run blocked with budget_exhausted. ask_exception adds an owner approval request only when the installed DL-081 route is available for this run. Any approved exception remains distinct from clean certification.
  - "A run finalizes only through the W-096 managed-path admission. Its source_control_finalization_receipt, or its merge_or_promotion_receipt, names the record in evidence_refs as pm.w096.admission/<record_id>, and the committed head equals the admitted or rebuilt commit. A finalization that carries a managed plan change is blocked, and a run without one completes."
  - "A receipt with workflow_refs, docker_refs and kubernetes_refs passes the value schema of attempt_receipt, and a receipt without them passes as before. A workflow entry without tested_revision_ref is refused. Wrong: the schema refuses the references, or they stand in a second receipt."
  - The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: false_completion
reasoning_tier: high
context_scope: plans_to_code_execution_receipts
implementation_surfaces: [Plans/Executor_Protocol.md, Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/Contracts_V0.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: execution_receipt_chain, create_worknodes: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0049
  - pldg-20260617-001-plans-to-code-handoff:atom-0039
  - pldg-20260617-001-plans-to-code-handoff:atom-0040
  - pldg-20260617-001-plans-to-code-handoff:atom-0041
  - pldg-20260617-001-plans-to-code-handoff:atom-0043
  - pldg-20260617-001-plans-to-code-handoff:dec-0016
  - pldg-20260617-001-plans-to-code-handoff:dec-0017
  - pldg-20260617-001-plans-to-code-handoff:dec-0018
preserved_exact_tokens:
  - "certified complete"
  - "budget_exhausted"
  - "ask_exception"
  - "worknode_dispatch_receipt"
  - "source_control_preflight_receipt"
  - "safe_point_receipt"
  - "worknode_change_receipt"
  - "test_run_receipt"
  - "auditor_verification_receipt"
  - "repair_attempt_receipt"
  - "worknode_completion_receipt"
  - "Plans-to-Code Handoff Matrix"
  - "artifact-backed handoff"
  - "worker says done is insufficient"
  - "workflow_refs"
  - "docker_refs"
  - "kubernetes_refs"
  - "tested_revision_ref"
  - "branch_head_state"
  - "baseline_commit_oid"
  - "head_commit_oid"
  - "safe_point_id"
  - "changed_files"
  - "conflict_refs"
  - "rollback_ref"
negative_constraints:
  - Do not accept worker says done as code completion.
owner_hints:
  - Plans/Executor_Protocol.md
  - Plans/Project_Output_Artifacts.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Models_System.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/WorktreeGitImprovement.md#W-096
