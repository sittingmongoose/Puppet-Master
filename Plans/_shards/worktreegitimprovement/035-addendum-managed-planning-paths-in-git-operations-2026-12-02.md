# Shard 035: Addendum — Managed planning paths in Git operations (2026-12-02)

Source: `Plans/WorktreeGitImprovement.md`

Source lines: L8068-L8144

Source SHA256: `4d8cf4a066fa5336473080248dfbda62f7fbe239608ae1006cb1d53ce9e2d2df`

---

## Addendum — Managed planning paths in Git operations (2026-12-02)

### W-096 - Managed Planning Paths At Git Effect Boundaries

```yaml
plan_unit_id: W-096
unit_type: invariant
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: |-
  This is the common managed-path rule for Puppet Master Git writers. Resolve the paths for the exact Project and repository binding. The managed set is .puppet-master/project/** (the entire package projection, POA-052), .puppet-master/plans/** and its configured unit-plan outputs (M-062), and the interview outputs .puppet-master/interview/requirements-complete.md (M-062 and MiscPlan §9.1.14), .puppet-master/interview/test-strategy.md and its machine-readable companion .puppet-master/interview/test-strategy.json (N2-044 and N2-067), and .puppet-master/interview/gui-testing-plan.md when that fallback is used (N2-057). Apply the same managed-path rule to both test-strategy files. OSI-034 reads the JSON from the bound working tree when present, independent of Git tracking or commit state. For each managed logical Markdown or text path, including configured locations, include its adjacent <path>.docset/** subtree under the Document Packaging Policy and POA-011. Derive that exact sibling from the logical path when binding and inspecting; the pointer file need not have changed. A live working-tree planning writer must declare its other exact managed paths to this same rule before emitting them. .puppet-master/start-chain/ and the old .puppet-master/requirements/ writer are retired staging routes. Sibling evidence, unrelated interview/research outputs, root state files and explicit exports outside the managed set follow their ordinary rules.

  Under the admitted writer lease and index currentness fence, every Puppet Master-made commit selects its staged changes with managed paths excluded, including previously staged entries. The fence covers greenfield baselines, tier commits, the Source Control Commit action, and commits made by merge or finalization. Check the selected staged delta against pinned HEAD, the pinned empty-tree baseline when HEAD is unborn, or the amended commit's parent for an amend. Unstage only managed entries staged by Puppet Master. Preserve the person's working files and index, including staging outside the commit's selection, and preserve a reviewed tracking removal for this exact Git state. If safe selection is unavailable, refuse. A local exclude supplies no admission.

  Apply the same admission before any change makes commits reachable or publishes them. It covers Assistant Merge §W.8.3 with or without a pre-merge test in every strategy (squash, merge commit, or rebase then --ff-only), §W.9.2 and §W.9.3, project-scope cmd.git.worktree.merge, cmd.source_control.branch.merge (SCS-107), cmd.source_control.remote.sync local reconciliation under SCS-025 and W-073, and H-016 and W-072 finalization. It also covers every GI-031 push and PR create or update, cmd.git.push, cmd.source_control.remote.publish, cmd.forge.review.create, cmd.forge.review.merge and its cmd.source_control.pr.merge alias, and the §W.8.6 cmd.chat.worktree.pr auto-push before the PR operation. Pin the receiving ref for a push and the proposed PR base for a PR. For a new ref use the verified promotion baseline. A published branch still needs the PR-base inspection. For cmd.forge.review.merge (including cmd.source_control.pr.merge), inspect the review's exact outgoing range (the FGI-004 review_revision head_revision against the pinned current target) before dispatching the merge request, bind the existing confirmation.expected_revision_ref to that exact inspected head with no new provider field so the Forge owner submits the merge conditioned on that head, and refuse when the selected provider cannot condition the merge on the inspected head so Puppet Master cannot hold admission before the target advances.

  Check the prospective squash tree. For a history-preserving update, including a fast-forward or merge commit, inspect every newly reachable commit for managed changes, including an edit reverted later in that history. Inherited unchanged paths pass. cmd.source_control.branch.merge inspects the incoming commits before it starts, so a merge that stops at conflicts has passed this check already, and its preview carries the person's answer, so that they see what Leave out leaves over before they press Merge (SCS-107); the commit that finishes it is checked as pm_commit. Let native Git execute its normal hooks. The final fence inspects the exact commit Git produced after the hooks ran under the writer lease, before the target ref advances. For history-preserving merges this includes the exact candidate's newly reachable history. Advance the target ref only after admission, and refuse if the writer cannot enforce that order. Keep the person's files and index throughout.

  A carried managed change blocks before effect and offers one exact recovery decision: "Leave out the plan-file changes" (default) or "Keep them as my own files" (explicit). Leave-out preserves working files and source history, rebuilds without the carried changes, and rechecks the rebuilt identity and any required test gate. Keep binds express human consent to the reviewed candidate or range and exact paths at both the commit and ref update boundaries. Keep excludes every other managed entry and later regenerations still follow the managed-path rule. Refuse when the reviewed consent no longer matches or either choice cannot be applied safely. Revalidate the exact identity, writer lease and currentness before effect. Tests, test overrides, grants and default choices supply no consent.

  Publish a reviewed tracking removal as reviewed_tracking_removal with ordinary publication authority. Its consent_ref resolves directly to the completed stop_tracking_managed_plans_result operation_receipt_ref, which supplies the exact removed paths, prior blobs, preview binding and observed HEAD. The deletion commit descends from that HEAD under its exact commit authority, and the push range carries that deletion commit for the bound target and covers only those deletions. Inspect every outgoing commit for other managed changes.

  Issue one W-096 managed_path_admission_record per attempted boundary in Plans/git_adapter_command_contracts.schema.json. It binds the boundary kind, its own result kind and ID, requested target, observed destination OID, inspected identity, inspected and carried paths, decision, consent and outcome. The inspection identity is a candidate commit, outgoing range or prospective tree. A recovery records a distinct rebuilt identity of the same kind. An early refusal records the requested destination, reason and only observed identities. Resolve the exact pm.w096.admission/<record_id> reference from H-016 evidence_refs. A successful finalization or promotion agrees with the admission outcome and the admitted or recovered commit or range head. Skipped finalization and not_applicable promotion need no record.

  The existing result owns each effect. For records without an evidence-reference list, join from the admission record by the exact boundary kind and result identity: source_control_operation_receipt (Plans/source_control_contracts.schema.json#/$defs/operation_receipt, receipt_id) for cmd.git.commit, WorktreeMergeResultV1 (receipt_ref resolving its source_control_contracts operation_receipt) for cmd.git.worktree.merge, git_command_receipt (command_instance_id, with the branch_merge boundary) for cmd.source_control.branch.merge, ChatWorktreeMergeResultV1 (exact merge_ref and receipt_ref resolving its UICommandResponse dispatch receipt and ACD-619 merged or merge_failed payload), ChatWorktreePrResultV1 (exact optional pr_ref and receipt_ref resolving its UICommandResponse dispatch receipt and ACD-620 pr_created or pr_failed payload, binding only the PR operation), GitRemotePublicationResultV2 (operation_id, including the §W.8.6 auto-push as a GI-031 push carried out through the Git adapter's remote publication under SCS-024), source_control_command_result_v2 (operation_id) and forge_command_result (operation_id, covering both pr_create_or_update and forge_review_merge). Resolve exactly one record per attempted boundary, with separate records for the §W.8.6 auto-push and PR creation. Do not report an admitted effect when the resolved record denies it.

  Source Control owns "Stop tracking Puppet Master's plan files". The pending tracking state is part of the authorized Source Control status projection for desktop, remote Clients and headless callers. It carries the exact binding, Git worktree, HEAD and index generation, managed paths still tracked, exclusion/refresh status and current availability or refusal reason. POA-052 consumes that projection for the notice. No notice, bind, rebind, refresh, automation grant or headless request implies consent.

  The single Source Control route cmd.source_control.stop_tracking_managed_plans takes the SCS-024 git_command_scope, exact selection from that status, and an explicit human confirmation ref bound to the preview_id of an immutable stop_tracking_managed_plans_preview. Under the Git writer lease and existing permission and FileSafe checks, preflight the bound worktree's own index, validate selected paths and review current HEAD, index and disk before making any change. Refuse the entire request on stale selection, missing or mismatched consent, invalid path, conflict, denied authority or an unsupported or unavailable writer. If a selected path has no index entry, it is unavailable. If the index blob matches neither HEAD nor disk, refuse and name the path, including when HEAD or disk is absent. A version absent from HEAD, the index or disk has a null blob OID. Never discard a staged-only version to perform tracking removal. JJI-004 still fences colocation.

  A successful action stages only the reviewed tracking removals in that index and preserves all files on disk and unrelated staged entries. It returns the affected paths and their prior blobs, observed HEAD, bound preview ref, post-index generation and operation receipt and refreshes the pending tracking projection. The person can review and commit the staged removal through the normal commit route. A refusal returns the exact reason and affected path where applicable with no partial change. An interrupted write with an unverified effect returns effect_unknown and uses existing reconciliation before retry. Replays return the same receipt under the existing idempotency and return-context rules. The native handler is unavailable until its owner evidence exists.
gui_related: true
gui_classification_reason: Defines the Source Control action and the choices shown when a merge or promotion carries plan changes.
split_recommended: false
depends_on: [W-022, W-072, SCS-024, JJI-004, M-011, M-062]
unblocks: []
acceptance_criteria:
  - "cmd.source_control.branch.merge of a branch that carries .puppet-master/project/plan.md is blocked before anything changes, with the two choices, while its preview carries no answer, and its branch_merge record says blocked. A branch without managed paths merges and has one admitted record. Wrong: the merge stops at a conflict elsewhere and the plan file stands in the working folder."
  - Automatic and user-initiated commits check pre-staged managed changes, including on tracked and re-included paths. Preserve the person's index and working files and permit their reviewed tracking removal.
  - Every named ref update or publication checks the exact effect identity under the lease. History-preserving updates inspect an intermediate edit even when later reverted. Squash checks the prospective tree and the exact post-hook commit before advancing the target. Tests and overrides leave that inspection in place.
  - Keep is scoped to the reviewed candidate and paths at commit and ref update. A reviewed tracking removal carries only authorized deletions. Each admission is bound to the applicable boundary result.
  - Stop tracking requires current file and index identities and explicit human consent. A staged-only blob yields a path-specific refusal with no index change, including when HEAD or disk is absent. In linked worktrees only the selected worktree's index changes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm_git_adapter_commands.py
  - Future Git commit, finalization, promotion and stop-tracking native owner fixtures
risk_class: plan_package_accidental_commit
reasoning_tier: high
context_scope: git_managed_planning_paths
implementation_surfaces: [Plans/WorktreeGitImprovement.md, Plans/plans_to_code_handoff.schema.json, Plans/git_adapter_command_contracts.schema.json, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: git_managed_planning_paths, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2617
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 19 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a branch can be merged into the current one in the app, with a preview first.'
preserved_exact_tokens:
  - .puppet-master/project/**
  - .puppet-master/plans/**
  - .puppet-master/interview/test-strategy.json
  - managed_path_admission_record
  - pm.w096.admission/<record_id>
  - stop_tracking_managed_plans_preview
  - Leave out the plan-file changes
  - Keep them as my own files
  - Stop tracking Puppet Master's plan files
  - cmd.source_control.stop_tracking_managed_plans
  - cmd.forge.review.merge
  - cmd.source_control.branch.merge
  - cmd.source_control.pr.merge
negative_constraints:
  - Never use the ignore file as evidence of a safe commit or promotion.
  - Never assume consent or overwrite a staged-only version.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Source_Control_System.md, Plans/FileSafe.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2617, ContractName:Plans/Source_Control_System.md#SCS-024, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/FileSafe.md, ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/MiscPlan.md#M-062, ContractName:Plans/newtools.md#N2-044, ContractName:Plans/newtools.md#N2-057, ContractName:Plans/newtools.md#N2-067, ContractName:Plans/orchestrator-subagent-integration.md#OSI-034, ContractName:Plans/Forge_Integrations.md#FGI-004
