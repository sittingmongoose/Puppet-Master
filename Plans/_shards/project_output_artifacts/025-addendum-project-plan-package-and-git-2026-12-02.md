# Shard 025: Addendum — Project Plan Package and Git (2026-12-02)

Source: `Plans/Project_Output_Artifacts.md`

Source lines: L3583-L3650

Source SHA256: `bc12c58dccd06aa013d6d38232e755a17615b0e8b906b0990c4ffabed63fef7c`

---

## Addendum — Project Plan Package and Git (2026-12-02)

### POA-052 - Keep The Managed Project Plan Package Out Of Code Commits

```yaml
plan_unit_id: POA-052
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: |-
  The Project Plan Package stays canonical in seglog under §§1 and 8. The workspace tree at .puppet-master/project/** is a regenerable staging projection. Teammates and other computers obtain Project-owned plan content through the existing Project Sync and Backbone contract, using its selection and verified currentness rules. A source-control checkout supplies code. With no source-control backend, the Project uses seglog, materialization and export only.

  Bind by the inspected authoritative backend. On an admitted Git writer route, record Git-root-relative exclusions for the W-096 managed paths in the common Git directory's info/exclude (the .git/info/exclude location resolved by git rev-parse --git-path info/exclude). Preserve other rules and deduplicate Puppet Master's entries on rebind across linked worktrees. Use each bound linked worktree's own index for index operations. Edit the tracked .gitignore only at the person's request and disclose an ineffective local exclusion. W-096 owns commit, merge, finalization and promotion admission independently of the local exclusion. On a Jujutsu-authoritative route, JJI-002, JJI-004 and the Jujutsu managed-path addendum govern snapshot and publication exclusion or disclosure before effect when unavailable. Git index actions require an admitted Git writer and retain the colocation fence.

  The package exclusion covers materialized wizard evidence under `.puppet-master/project/evidence/`, while the evidence tracking rule applies to the sibling `.puppet-master/evidence/`.

  When the admitted Git worktree still tracks managed plans, show one notice offering "Stop tracking Puppet Master's plan files" through cmd.source_control.stop_tracking_managed_plans and W-096's pending status, preflight and receipt. Remote clients and headless callers read the same owner status. Keep the workspace staging projection current from seglog while the files remain tracked and report refresh failure.

  A person can explicitly export the plan, requirements or the whole Project Plan Package from an exact approved revision resolved in seglog. Resolve a single plan.md or requirements.md logical document from that revision. If packaged under POA-011 and the Document Packaging Policy, resolve the packaging manifest, reassemble the source shards in manifest order and verify the source digest. Deliver the complete standalone Markdown or requested rendering at the chosen destination with provenance for that approved revision. The whole package selects the complete artifact manifest of that revision, including optional artifacts when present and authorized.

  Reuse POA-051 and OP-049 History selected-row export (cmd.history.export_selected) for an exact plan or requirements document row when export_format and the evidence redaction profile match. Reuse History bundle export (cmd.history.export_bundle) for a selected row set only when it represents the exact approved package manifest, export_format and requested profile. The artifact owner can use the returned export and manifest as the source for delivery when they match the approved revision and selection. History's row operands do not carry a chosen destination or guarantee an entire package. For the chosen-destination operation, cmd.project.plan_package.export is the one artifact-owner route for the three selections. It also produces the export directly from the immutable seglog selection when no exact History operand exists. It uses export_format for direct rendering, with POA-051 manifest and disclosure rules. Neither a filtered History view nor an Assistant Plan or execution-report export substitutes for the requested artifact.

  The export request binds Project identity, approved revision and hash, selection, export_format, explicit destination outside the managed paths, permission and idempotency. Use the History format values zip+manifest, JSON, rendered Markdown, rendered HTML and rendered PDF. Bind export_format to the request digest and existing idempotency result so an exact replay returns the original result and a format change requires a new request identity. Validate the selection, manifest, destination and authority before writing. Exported copies identify the approved source revision and its timestamp. The result shows the chosen destination, approved revision, export time and success or typed refusal. Refuse a missing or stale revision, a denied or unsafe destination, unapproved overwrite, or a failed write without claiming a complete export. A destination inside the code repository follows its ordinary Git rules. The export is a user-owned snapshot.
gui_related: true
gui_classification_reason: The existing Project needs a tracking notice, a consent action, and a user-selected export destination.
split_recommended: false
depends_on: [POA-006, POA-007, POA-008, POA-051, PSB-002, W-096, JJI-004, JJI-023, OP-049]
unblocks: []
acceptance_criteria:
  - Git bind and rebind leave one common exclude entry per managed rule across linked worktrees. Index actions stay in the selected worktree and require the W-096 consent route. Preserve the tracked .gitignore and sibling evidence by default.
  - An inspected Jujutsu binding uses its native exclusion or discloses unavailability before effect. No-source-control binding performs no source-control setup.
  - Each explicit selection resolves the requested approved revision at the chosen destination and reports its revision, time and outcome. A direct single-document export with no History operand reconstructs packaged source in manifest order and verifies its digest before delivery. An exact History selection can reuse the existing producer. A repo destination outside the managed paths follows the user's Git rules.
  - "Approve revision 1 of a plan and then write revision 2. An export of revision 1 matches the digest of revision 1 and names its revision and time. Damage one stored part and export again. The export is refused with its reason, and nothing is written at the destination."
  - Project sync supplies plan contents to another authorized computer without tracking the staging tree in Git. Local and headless materialization still use seglog when Git or a remote connection is absent.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-project-output-fixtures
  - python3 scripts/pm-plans-verify.py validate-projects-refresh-contracts
  - python3 scripts/pm-plan-index.py validate
  - Future Git binding, tracked-package consent, export provenance, and Project sync fixtures
risk_class: plan_package_accidental_commit_or_stale_export
reasoning_tier: high
context_scope: project_plan_package_git_and_export
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
  - Plans/WorktreeGitImprovement.md
  - Plans/Project_Sync_and_Backbone.md
  - Plans/Jujutsu_Integration.md
  - Plans/project_system_contracts.schema.json
node_compile_hint: {mode: project_plan_package_git_and_export, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2617
  - /mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md#A11
preserved_exact_tokens:
  - seglog
  - .puppet-master/project/**
  - .git/info/exclude
  - git rev-parse --git-path info/exclude
  - cmd.project.plan_package.export
  - .gitignore
  - Stop tracking Puppet Master's plan files
negative_constraints:
  - Never automatically untrack or delete files from an existing checkout.
  - Apply exclusion only to the W-096 managed paths. Do not create a store, setting or service.
  - Do not treat an exported or tracked copy as canonical.
owner_hints: [Plans/Project_Output_Artifacts.md, Plans/WorktreeGitImprovement.md, Plans/Project_Sync_and_Backbone.md, Plans/MiscPlan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2617, ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/Project_Sync_and_Backbone.md#PSB-002, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/Orchestrator_Page.md#OP-049, ContractName:Plans/Document_Packaging_Policy.md#7
