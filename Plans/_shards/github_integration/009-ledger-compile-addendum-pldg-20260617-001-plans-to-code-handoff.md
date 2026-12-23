# Shard 009: Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

Source: `Plans/GitHub_Integration.md`

Source lines: L1878-L1933

Source SHA256: `5ad6bdf75f8f1c8d62674fa5e02be746936ddb31733988b4ddf5552fa75acaae`

---

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### GI-031 - Optional GitHub Promotion For Plans-To-Code Execution

```yaml
plan_unit_id: GI-031
unit_type: requirement
status: accepted
owner_doc: Plans/GitHub_Integration.md
canonical_text: >-
  GitHub integration is an optional promotion/output layer for plans-to-code execution. When configured, it handles auth, remote state, push, pull request creation, PR status, and GitHub Actions checks after local Executor/source-control receipts establish local truth. Local source-control/worktree state remains execution truth and local-only project completion must not require GitHub. GitHub receipts consume repo_id, branch/head state, baseline/head commits, changed files, PR refs, Action/check refs, conflicts, merge/promotion result, and rollback context from Executor and WorktreeGitImprovement.
  GitHub optional promotion records PR and GitHub Actions evidence only when configured.
  Every push and every pull request create or update passes the W-096 managed-path admission before its effect, including when the source already exists or this invocation made no commit. The push inspects the range for its receiving ref. The pull request inspects its own range against the proposed PR base, even after a successful push. An H-016 promotion records the exact W-096 reference in evidence_refs. A standalone push and the Forge review command bind their own typed results by the W-096 rule.
gui_related: true
gui_classification_reason: PR, status, checks, and promotion results are user-visible GitHub/source-control surfaces.
depends_on: [GI-030, W-072, EP-100, W-096]
unblocks: [EP-103, RAP-029, POA-048]
acceptance_criteria:
  - Local source-control truth is established before GitHub promotion output.
  - GitHub is not required for local-only completion.
  - PR and GitHub Actions status are recorded only when configured and authenticated.
  - "Push a branch whose new commits change a managed plan file and later revert it. The push is blocked before anything leaves the computer. The block names the file and offers the two W-096 choices. Choose Leave out the plan-file changes. The rebuilt range pushes and the working files are unchanged. A build that inspects only the last commit or the final tree fails this item."
  - "Create a pull request from a branch that is already published and carries a managed plan change against the proposed base. The request is blocked before the host is called, although no push was needed. Updating an existing pull request with such a change is blocked in the same way."
  - "Push a branch and open a pull request whose range leaves the managed plan files as they are on the base, and push a reviewed tracking removal. All pass."
  - "Each attempted push and pull request resolves exactly one managed_path_admission_record of its own. An H-016 promotion receipt carries it in evidence_refs as pm.w096.admission/<record_id>. A denied record never stands beside a result that reports the push or pull request as done."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future GitHub promotion receipt validation
risk_class: github_required_for_local_completion
reasoning_tier: standard
context_scope: plans_to_code_github_promotion
implementation_surfaces: [Plans/GitHub_Integration.md, Plans/GitHub_API_Auth_and_Flows.md, Plans/Executor_Protocol.md, Plans/WorktreeGitImprovement.md]
node_compile_hint: {mode: github_optional_promotion, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0038
  - pldg-20260617-001-plans-to-code-handoff:atom-0039
  - pldg-20260617-001-plans-to-code-handoff:dec-0015
  - "Plans/Decision_Log.md#DL-2617"
preserved_exact_tokens:
  - "GitHub optional"
  - "PR"
  - "GitHub Actions"
  - "local source-control truth"
  - "merge_or_promotion_receipt"
  - "managed_path_admission_record"
  - "pm.w096.admission/<record_id>"
negative_constraints:
  - Do not require GitHub for local-only project completion.
  - "Do not push or create or update a pull request before the W-096 admission of that exact range."
owner_hints:
  - Plans/GitHub_Integration.md
  - Plans/GitHub_API_Auth_and_Flows.md
  - Plans/Executor_Protocol.md
```

ContractRef: ContractName:Plans/GitHub_Integration.md, ContractName:Plans/GitHub_API_Auth_and_Flows.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/WorktreeGitImprovement.md#W-096
