# Shard 035: Addendum — Managed planning paths in Git operations (2026-12-02)

Source: `Plans/WorktreeGitImprovement.md`

Source lines: L7841-L7899

Source SHA256: `21b1abb433a0a431aa5887223eb6a3c2996e22dbbccead6295e2486d6c039373`

---

## Addendum — Managed planning paths in Git operations (2026-12-02)

### W-096 - Managed Planning Paths At Git Effect Boundaries

```yaml
plan_unit_id: W-096
unit_type: invariant
status: accepted
owner_doc: Plans/WorktreeGitImprovement.md
canonical_text: |-
  This is the common managed-path rule for Puppet Master Git writers. Resolve the paths for the exact Project and repository binding. The managed set is .puppet-master/project/** (the entire package projection, POA-052), .puppet-master/plans/** and its configured unit-plan outputs (M-062), and the interview outputs .puppet-master/interview/requirements-complete.md (M-062 and MiscPlan §9.1.14), .puppet-master/interview/test-strategy.md and its machine-readable companion .puppet-master/interview/test-strategy.json (N2-044 and N2-067), and .puppet-master/interview/gui-testing-plan.md when that fallback is used (N2-057). Apply the same managed-path rule to both test-strategy files. OSI-034 reads the JSON from the bound working tree when present, independent of Git tracking or commit state. A live working-tree planning writer must declare its other exact managed paths to this same rule before emitting them. .puppet-master/start-chain/ and the old .puppet-master/requirements/ writer are retired staging routes. Sibling evidence, unrelated interview/research outputs, root state files and explicit exports outside the managed set follow their ordinary rules.

  Under the admitted Git writer lease and index currentness fence, every Puppet Master-made commit stages with the managed paths excluded and checks the actual staged delta against the pinned HEAD immediately before committing, including previously staged entries. This applies to greenfield baselines, automatic tier commits, the Source Control Commit action and commits made by merge or finalization. The writer unstages only managed entries it staged itself, preserves their working files and preserves the person's unrelated staged changes, including staging outside the commit's selection. It preserves a staged tracking removal the person reviewed for this exact Git state. A managed entry staged earlier by the person stays staged unless they separately authorize a change to it. Use a safe commit selection or refuse before committing if that preservation cannot be guaranteed. An effective local exclude is never proof that the staged delta is safe.

  For Assistant Merge in §W.9.2, plans-to-code finalization (H-016 and W-072), and every Puppet Master-controlled promotion including GI-031, inspect the candidate commit delta against the pinned destination. Before promotion, inspect managed paths in every commit in the outgoing range, including a change later reverted within that range. Pin the receiving ref for a push and the proposed PR base for a pull request. For a new ref, use the verified promotion baseline. An already published source branch still requires the PR-base check. Inherited unchanged tracked files do not block. Evaluate a candidate without changing the actual target or publishing. A carried managed change blocks before the effect and offers one recovery decision: "Leave out the plan-file changes" (default) or "Keep them as my own files" (explicit). Leave-out preserves working files and source history, rebuilds a candidate or outgoing range without the carried changes, and rechecks it and any required test gate. Keep requires express consent to the exact paths and candidate or range and preserves the person's ownership of that selection. If either choice cannot be applied safely, report the block. Revalidate the exact delta or range, writer lease and currentness before the effect. A test override, automation grant, or the default highlighted choice supplies no consent. Record the pinned target, inspected candidate_commit_ref or outgoing_range, paths, decision, consent when kept, outcome and any block or refusal reason in managed_path_admission on the existing source_control_finalization_receipt or merge_or_promotion_receipt for each applicable boundary. On recovery, also record the distinct rebuilt recovered_commit_ref or recovered_range. The finalization commit_ref identifies the rebuilt commit, and any recorded promotion head identifies the rebuilt range head.

  Source Control owns "Stop tracking Puppet Master's plan files". The pending tracking state is part of the authorized Source Control status projection for desktop, remote Clients and headless callers. It carries the exact binding, Git worktree, HEAD and index generation, managed paths still tracked, exclusion/refresh status and current availability or refusal reason. POA-052 consumes that projection for the notice. No notice, bind, rebind, refresh, automation grant or headless request implies consent.

  The single Source Control route cmd.source_control.stop_tracking_managed_plans takes the SCS-024 git_command_scope, exact selection from that status, and an explicit human confirmation ref bound to the preview_id of an immutable stop_tracking_managed_plans_preview. Under the Git writer lease and existing permission and FileSafe checks, preflight the bound worktree's own index, validate selected paths and review current HEAD, index and disk before making any change. Refuse the entire request on stale selection, missing or mismatched consent, invalid path, conflict, denied authority or an unsupported or unavailable writer. If HEAD, index and on-disk bytes are all different for a selected managed file, refuse and name the path in the authorized result. Never discard a staged-only version to perform tracking removal. JJI-004 still fences colocation.

  A successful action stages only the reviewed tracking removals in that index and preserves all files on disk and unrelated staged entries. It returns the affected paths, post-index generation and operation receipt and refreshes the pending tracking projection. The person can review and commit the staged removal through the normal commit route. A refusal returns the exact reason and affected path where applicable with no partial change. An interrupted write with an unverified effect returns effect_unknown and uses existing reconciliation before retry. Replays return the same receipt under the existing idempotency and return-context rules. The native handler is unavailable until its owner evidence exists.
gui_related: true
gui_classification_reason: Defines the Source Control action and the choices shown when a merge or promotion carries plan changes.
split_recommended: false
depends_on: [W-022, W-072, SCS-024, JJI-004, M-011, M-062]
unblocks: []
acceptance_criteria:
  - Automatic and user-initiated commits check pre-staged managed changes, including on tracked and re-included paths. Preserve the person's index and working files and permit their reviewed tracking removal.
  - Squash, finalization and promotion block carried changes before effect, including an intermediate outgoing commit with a reverted plan change. An unchanged inherited path passes. Each exact recovery selection and refusal is reflected in the applicable receipt.
  - Stop tracking requires current file and index identities and explicit human consent. Three distinct HEAD, index and disk versions yield a path-specific refusal with no index change. In linked worktrees only the selected worktree's index changes.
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
source_lineage: [Plans/Decision_Log.md#DL-2614]
preserved_exact_tokens:
  - .puppet-master/project/**
  - .puppet-master/plans/**
  - .puppet-master/interview/test-strategy.json
  - managed_path_admission
  - stop_tracking_managed_plans_preview
  - Leave out the plan-file changes
  - Keep them as my own files
  - Stop tracking Puppet Master's plan files
  - cmd.source_control.stop_tracking_managed_plans
negative_constraints:
  - Never use the ignore file as evidence of a safe commit or promotion.
  - Never assume consent or overwrite a staged-only version.
owner_hints: [Plans/WorktreeGitImprovement.md, Plans/Source_Control_System.md, Plans/FileSafe.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2614, ContractName:Plans/Source_Control_System.md#SCS-024, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/FileSafe.md, ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/MiscPlan.md#M-062, ContractName:Plans/newtools.md#N2-044, ContractName:Plans/newtools.md#N2-057, ContractName:Plans/newtools.md#N2-067, ContractName:Plans/orchestrator-subagent-integration.md#OSI-034
