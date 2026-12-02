# Shard 025: Addendum — Project Plan Package and Git (2026-12-02)

Source: `Plans/Project_Output_Artifacts.md`

Source lines: L3552-L3609

Source SHA256: `421b15f4a52376e82f59683d0bb56e35c107ad23ae4cf887ba69794e6b3319c6`

---

## Addendum — Project Plan Package and Git (2026-12-02)

### POA-052 - Keep The Managed Project Plan Package Out Of Code Commits

```yaml
plan_unit_id: POA-052
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: |-
  The Project Plan Package stays canonical in seglog under §§1 and 8. The workspace tree at .puppet-master/project/** is a regenerable staging projection. Teammates and other computers obtain Project-owned plan content through the existing Project Sync and Backbone contract, using its selection and verified currentness rules. A Git checkout supplies code. A Project without Git uses the same store, materialization and exports.

  When Puppet Master binds a Project to a Git working tree, it records a Git-root-relative exclusion for the bound workspace's .puppet-master/project/** in the repository's local .git/info/exclude, resolving the actual Git metadata location for linked worktrees. It preserves existing rules, avoids duplicate entries on rebind and edits the tracked .gitignore only at the person's request. Puppet Master's automatic staging and commit selection omit the managed package, including when an exclusion fails, is overridden or the paths are already tracked. If the local exclusion cannot be made effective, Puppet Master discloses that status.

  When an existing repository already tracks managed plan files, Puppet Master shows one plain notice offering the one-time action "Stop tracking Puppet Master's plan files". Until the person acts, Puppet Master keeps the workspace staging projection current from seglog and reports any refresh failure. Only explicit consent authorizes removing the managed entries from the bound Git index. The action preserves all on-disk files and unrelated index entries and leaves the tracking removal for ordinary user review and commit.

  A person can explicitly export the plan, requirements or the whole Project Plan Package to a destination they choose outside the managed staging tree. Puppet Master writes the requested files from the resolved canonical revision and carries the source revision and its timestamp in the export, so a stale copy is recognizable. A destination inside the code repository follows its ordinary Git rules. The export is a user-owned snapshot.
gui_related: true
gui_classification_reason: The existing Project needs a tracking notice, a consent action, and a user-selected export destination.
split_recommended: false
depends_on: [POA-006, POA-007, POA-008, PSB-002, M-011]
unblocks: []
acceptance_criteria:
  - A clean bind and rebind leave one local package exclusion, including in a linked worktree, and preserve the tracked .gitignore and sibling paths.
  - Automatic staging and commits omit managed plan files even if already tracked or the local exclusion is ineffective. The person can see an exclusion or refresh failure.
  - An already-tracked package gets one notice. Without consent its index entries survive and its files remain current. Consent removes only the managed plan entries from the index and preserves working files and unrelated staged changes.
  - An explicit single-document or package export contains the selected files and identifies the source revision and time. A repo destination outside the managed tree follows the user's Git rules.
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
node_compile_hint: {mode: project_plan_package_git_and_export, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2614
  - /mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md#A11
preserved_exact_tokens:
  - seglog
  - .puppet-master/project/**
  - .git/info/exclude
  - .gitignore
  - Stop tracking Puppet Master's plan files
negative_constraints:
  - Never automatically untrack or delete files from an existing checkout.
  - Do not expand the Git exclusion beyond the managed package tree, create a new store, add a setting or add a service.
  - Do not treat an exported or tracked copy as canonical.
owner_hints: [Plans/Project_Output_Artifacts.md, Plans/WorktreeGitImprovement.md, Plans/Project_Sync_and_Backbone.md, Plans/MiscPlan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2614, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Project_Sync_and_Backbone.md#PSB-002, ContractName:Plans/MiscPlan.md#M-011
