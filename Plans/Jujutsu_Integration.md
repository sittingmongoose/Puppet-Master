# Jujutsu Integration

> **Compliance:** This document follows `Plans/DRY_Rules.md`, consumes the neutral source-control contract in `Plans/Source_Control_System.md`, and uses the PlanUnit contract in `Plans/Plan_Document_System.md`. Puppet Master is the only product name.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Sole canonical owner for Jujutsu-native change, commit, operation, workspace, bookmark, snapshot, conflict, undo, operation-restore, Git interop, and colocated mutation-authority semantics.

## 0. Scope

Jujutsu is a first-class local source-control backend, exactly `scm_backend=jujutsu`. It is not a Git command skin, a forge, a hosting-service mode, a branch alias, or a compatibility-only feature. Every JJ operation preserves change ID, immutable commit ID, operation ID, workspace ID, bookmarks, expected operation/revision, writer lease, topology identity, Permissions decision, FileSafe decision, and idempotency.

JJ workspaces are not Git worktrees. JJ bookmarks are not Git branches. `jj undo` and `jj op restore` are backend-native recovery mechanisms; FileSafe safe points complement them but do not replace, replay, or silently override them. In a colocated repository with an active `.jj` store, Jujutsu is the sole mutation authority by default. Git reads may coexist; Git mutation requires an explicit compatibility preflight and exact pre/post JJ operation IDs. In the Jujutsu 0.44.0 colocated profile, `jj git import` and `jj git export` requested capability remains typed but effective capability is false by default because upstream disables those commands for a race condition. There is no implicit reconciliation or fallback Git mutation; only an exact certified adapter gate plus exact live probe can admit either capability.

ContractRef: ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Source_Control_System.md, SchemaID:pm.source_control.repository_context.v1

## 1. Ownership And Consumers

### 1.1 Owned here

- JJ change, immutable commit, operation, workspace, bookmark, snapshot, and conflict identities;
- JJ command behavior and results behind the neutral command boundary;
- workspace create/open/switch/remove and backend-native move/resume checkpoints;
- change new/describe/edit/split/squash/rebase/abandon/restore;
- bookmark create/move/rename/delete/track/untrack;
- operation log/show/undo/restore;
- `jj git` clone/fetch/push/import/export semantics;
- colocated Git/JJ mutation authority, compatibility preflight, and operation fencing;
- JJ setup/certification projections, adaptive UI sections, recovery, and migration; and
- `cmd.jj.*` compatibility normalization.

### 1.2 Retained owners and consumers

`Plans/Source_Control_System.md` owns common repository context, writer/credential leases, neutral commands, setup grammar, Source Control placement, and Settings manager routing. `Plans/WorktreeGitImprovement.md` owns Git worktrees and Git mutation semantics. `Plans/Shared_Integration_Runtime.md` owns installation lifecycle and `ObservableWork`. Permissions and FileSafe remain independent owners. Forge owners consume only published JJ/Git transport and immutable revision identities; they do not control local mutation authority.

`Plans/Backup_Restore_System.md` owns backup repositories/bytes, manifests, RestoreRun, browse/delivery, staging, activation, rollback, RecoverySet custody, and restore readiness. This owner supplies JJ operation/object/workspace closure, capture-barrier and GC-fence truth, isolated restore verification, sanitized activation disposition, and native conflict/collision receipts. It does not create JJ-private Backup commands or handlers.

Source Control, Settings, Assistant Chat, Orchestrator, Executor, File Manager, LSP, Runtime Artifacts, Onboarding, and Doctor consume JJ state by ContractRef. None may translate a bookmark into a branch, infer workspace identity from a path, issue direct `jj` subprocesses outside the adapter, or mutate Git directly in a colocated JJ repository.

ContractRef: ContractName:Plans/Source_Control_System.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Shared_Integration_Runtime.md

## 2. Canonical PlanUnits

### JJI-001 - Jujutsu Native Owner Boundary

```yaml
plan_unit_id: JJI-001
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  Plans/Jujutsu_Integration.md is the sole owner for Jujutsu-native change, immutable commit, operation,
  workspace, bookmark, snapshot, conflict, undo, op restore, Git interop and colocated mutation-authority
  semantics. Neutral source-control context and leases remain owned by Plans/Source_Control_System.md.
gui_related: true
gui_classification_reason: The boundary determines JJ-specific visible sections and actions in Source Control.
depends_on: [SCS-001, PDS-003]
unblocks: [JJI-002, JJI-003, JJI-004, JJI-005, JJI-006]
acceptance_criteria:
  - JJ-native identities remain distinct from Git fields and forge identities.
  - No consumer duplicates JJ command or colocation semantics.
  - Jujutsu is addressable as scm_backend=jujutsu through the neutral facade.
validation_surfaces: [Plans/source_control_contracts.schema.json, Plans/source_control_contract_fixtures.json]
risk_class: jujutsu_as_git_alias_or_parallel_owner
reasoning_tier: high
context_scope: jujutsu_owner
implementation_surfaces: [Plans/Jujutsu_Integration.md, future JJ adapter]
node_compile_hint: {mode: jujutsu_owner_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-register:SCM-02, source_ref:egolite-register:TS-03]
preserved_exact_tokens: [scm_backend=jujutsu, change ID, immutable commit ID, operation ID, workspace ID, bookmarks]
negative_constraints: [Do not make Jujutsu a Git command skin., Do not make Jujutsu a forge., Do not alias bookmarks to branches.]
owner_hints: [Plans/Jujutsu_Integration.md, Plans/Source_Control_System.md]
```

### JJI-002 - Native Revision, Workspace, Bookmark, And Snapshot Semantics

```yaml
plan_unit_id: JJI-002
unit_type: requirement
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  A JJ revision fence carries change_id, immutable commit_id, operation_id, workspace_id and bookmarks.
  Workspace status is derived from an exact JJ snapshot and operation, never from path/focus or a Git index.
  Change identity may survive rewritten commits, while immutable commit identity and operation identity fence
  evidence, mutation, retry, move, resume and recovery.
gui_related: false
gui_classification_reason: This unit defines backend-native identity and revision semantics.
depends_on: [JJI-001, SCS-002]
unblocks: [JJI-003, JJI-004, JJI-005]
acceptance_criteria:
  - Every JJ mutation compares the expected operation and immutable commit identity.
  - Snapshot and workspace identity cannot be synthesized from a filesystem path.
  - >-
    A destination repository that native initialization has not created yet carries no native change, commit, operation
    or snapshot identity. That phase is declared explicitly through `native_state_phase=destination_not_initialized`
    rather than satisfied with a fabricated identity, it is admitted only for `cmd.jujutsu.git.clone`, and it cannot
    claim a native snapshot or operation it does not have. Every fence after initialization carries exact observed
    native state.
  - Move/resume checkpoints carry the exact operation and workspace reconstruction evidence.
validation_surfaces: [JJ repository context fixtures, stale operation tests, move and resume fixtures]
risk_class: jj_revision_or_workspace_aliasing
reasoning_tier: high
context_scope: jujutsu_native_identity
implementation_surfaces: [Plans/source_control_contracts.schema.json, future JJ adapter]
node_compile_hint: {mode: jujutsu_native_revision_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-register:SCM-001..003, source_ref:egolite-register:SCM-006..007, source_ref:pldg-20260916-001-jujutsu-continuation-corrections:atom-clone-preinit-native-identity-108]
preserved_exact_tokens: [change_id, commit_id, operation_id, workspace_id, bookmarks, snapshot, native_state_phase, destination_not_initialized]
negative_constraints: [Do not use a Git index as JJ state., Do not call a mutable change ID an immutable revision., Do not infer a workspace from the focused directory.]
owner_hints: [Plans/Jujutsu_Integration.md]
```

### JJI-003 - Canonical JJ Commands And Observable Work

```yaml
plan_unit_id: JJI-003
unit_type: requirement
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  JJ actions use canonical cmd.jujutsu.* identities. Every mutation consumes RepositoryContext, expected JJ
  revision, writer lease, Permissions, FileSafe and idempotency, and emits the before operation ID and the
  after operation ID.
  Multi-step workspace, rebase, typed import/export, fetch/push and recovery actions expose ObservableWork rather
  than local timers or terminal prose. Colocated import/export dispatch additionally requires its exact effective
  capability to be true under the current certified adapter gate. The Jujutsu owner schema supplies one closed,
  discriminated request/result/error/availability family for all 31 canonical commands while reusing the neutral
  Source Control revision and context contracts by reference.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: true
gui_classification_reason: The commands map to user-visible actions, progress, disabled states, and receipts.
depends_on: [JJI-002, SCS-003, W-077]
unblocks: [JJI-004, JJI-005, JJI-006]
acceptance_criteria:
  - Each primary JJ command has one schema-valid request path and one rejected negative fixture; request/result/error/availability/disabled-reason shapes are closed without per-command object duplication.
  - Each primary JJ command still requires exactly one future native handler and explicit central registration; schema validity does not prove either.
  - cmd.jj.* aliases normalize before policy and receive no separate handler or receipt.
  - Every established command_result attempt with outcome succeeded, blocked, failed, cancelled, recovery_required, or effect_unknown references a typed operation receipt through non_secret_ref; accepted work still requires ObservableWork and may have a null receipt_ref.
  - Effect-unknown or stale-operation results block automatic retry.
  - >-
    A change target that resolves to more than one visible commit is ambiguous, not invalid. The request is refused
    before any effect with the typed reason `change_divergent_ambiguous_target`, and the same request succeeds when it
    carries the exact immutable `commit_id` that names which of the divergent commits it means. Refusal is the whole
    obligation: no command in the inventory resolves the divergence, picks a commit for the caller, or falls back to the
    newest one.
  - >-
    A read-class command is never satisfied by a default mutating native invocation. Reads and navigation keep their
    null writer, credential, FileSafe, confirmation and interop authority, and the adapter reaches them through an
    observation path proven not to snapshot the working copy, import or export Git state, update a Git index, ref or
    HEAD, or refresh a stale workspace. When that path cannot serve the request the command returns its existing typed
    stale, blocked or degraded result rather than mutating to make the answer available, and a successful process exit
    or a no-op message is diagnostic only. Declaring the adapter's complete native effect scope for each invocation is
    an owner obligation with no validator surface in this landing; it is recorded as open question `q-009` in
    `pldg-20260917-001-jujutsu-continuation4-corrections`.
  - >-
    No canonical Jujutsu command reaches an adapter invocation that can start an interactive diff or merge editor. The
    inventory's own case is `cmd.jujutsu.change.split`, whose only schema-expressible target is a change id while the
    native command with no path arguments opens an editor the workbench cannot host, so the command would be nominally
    available and unable to complete. Where an invocation would need such a session the command is disabled before
    effect with `interactive_editor_session_required` rather than dispatched. Making split executable needs a
    content-selection vocabulary on the command target, which is an optional capability outside this correction and is
    not landed here.
  - >-
    A blocked repository always admits a way to look. When availability is `unavailable` or `blocked` for
    `repository_quarantined`, `catalog_stale`, `revision_stale` or `operation_stale`, `allowed_action_ids` contains at
    least `cmd.jujutsu.operation.log` and `cmd.jujutsu.operation.show`, so an empty recovery set is not admissible for
    the states that most need one. Every identifier in `allowed_action_ids` is drawn from the canonical inventory or
    from a declared owner route, which is the admitted set the contract gate reads from the owner schema itself. That
    these two remain servable from the operation store alone, without a current working-copy snapshot, a valid writer
    lease or a healthy status projection, is an owner obligation with no validator surface here and is recorded as
    open question `q-010` in `pldg-20260917-001-jujutsu-continuation4-corrections`.
  - >-
    `cmd.jujutsu.workspace.remove` is disabled before effect with `workspace_locked` as long as a lock of W-077 stands on
    the workspace, and it is offered again when the last lock is gone. Jujutsu itself knows no such lock, so the command
    reads Puppet Master's own record, found by repo_id and workspace_id.
  - >-
    An older Jujutsu operation may list fewer workspaces, so `cmd.jujutsu.operation.undo` and
    `cmd.jujutsu.operation.restore` can make Jujutsu forget one. Before any effect the command compares the workspaces of
    the operation it goes back to with the ones there are now. When one that would go has a lock of W-077, it is refused
    with `workspace_locked` and names the workspace and the reason. An undo or restore that keeps every locked workspace
    goes through.
  - >-
    `cmd.jujutsu.bookmark.track` and `cmd.jujutsu.bookmark.untrack` are local mutations. They are view transactions over
    the repository's own tracking state, they make no remote call, and they take a null `credential_lease_ref` with
    `command_class` `local_mutation`. They keep the writer lease, FileSafe decision, permission snapshot,
    expected-revision fence, currentness and the exact remote identity they name, because naming a remote is not
    contacting one. Classifying them as transport contradicted the shipped fixtures, which already recorded a
    `local_mutation` permission scope, and would have made a purely local operation unavailable offline.
  - >-
    A bookmark confirmation names the remotes it affects. Every Jujutsu confirmation record carries
    `disclosed_remote_scope`, one of `no_remote`, `one_remote` or `all_remotes`, and the matching
    `disclosed_remote_identity_refs`, and the scope constrains the list: no remote names none, one remote names exactly
    one, all remotes names at least one. A confirmation claiming to affect every remote while naming none is rejected.
    The wording a person reads is the Source Control owner's, set in DL-057 and carried by SCS-005; what this unit owns
    is that the record the existing commands already require carries the disclosure.
  - >-
    `cmd.jujutsu.git.clone` preserves a current JJ adapter/catalog fence and exact caller
    route/focus/continuation context through success or cancellation, and never normalizes to the ordinary Git clone.
  - >-
    `cmd.jujutsu.git.clone` may declare `native_state_phase=destination_not_initialized` while native initialization has
    not created the destination repository. That phase, and only that phase, admits a null `expected_revision`, a null
    `currentness.snapshot_id`, a null `currentness.expected_operation_id`, and a null `before_revision`; it is refused for
    every other command, it cannot report a native snapshot or operation it does not have, and it waives no
    Host/Environment, catalog, lease, Permissions, FileSafe, idempotency or caller-context fence. Outside that phase the
    native preconditions stay exactly as they are.
  - A typed import/export command remains rejected before effect when its effective capability is false; it does not fall through to Git mutation or implicit reconciliation.
  - "Before a Puppet Master snapshot or publication, the adapter keeps the W-096 managed paths out through a native Jujutsu route and verifies that for files already tracked and for every change in the outgoing range. When the native route cannot do that, the command says so and is refused before the snapshot or publication. It never falls back to Git. A publication whose managed files are unchanged from the target goes through."
validation_surfaces: [Plans/jujutsu_integration_contracts.schema.json, Plans/jujutsu_integration_contract_fixtures.json, alias normalization tests, future ObservableWork terminal tests]
risk_class: duplicate_dispatch_or_unfenced_jj_mutation
reasoning_tier: high
context_scope: jujutsu_commands
implementation_surfaces: [Plans/jujutsu_integration_contracts.schema.json, Plans/jujutsu_integration_contract_fixtures.json, Plans/UI_Command_Catalog.md, Plans/Commands_System.md, Plans/Wiring_Matrix.production.json, future JJ adapter]
node_compile_hint: {mode: jujutsu_command_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- "Jared, 2026-12-22, choice 26: A, Keep works for Jujutsu folders the same way as for Git folders"
- source_ref:egolite-register:TS-03
- source_ref:egolite-register:CT-01
- source_ref:pldg-20260911-001-jujutsu-receipt-correction:atom-jj-terminal-receipt-001
- source_ref:pldg-20260916-001-jujutsu-continuation-corrections:atom-clone-preinit-native-identity-108
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-divergent-change-representable-c4-02
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-read-proven-non-mutating-c4-05
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-no-interactive-editor-session-c4-08
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-recovery-action-floor-c4-09
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-bookmark-tracking-is-local-c4-10
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-bookmark-disclosure-dl057
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [cmd.jujutsu.*, cmd.jj.*, ObservableWork, before operation ID, after operation ID, native_state_phase, destination_not_initialized, divergent, change_divergent_ambiguous_target, commit_id, interactive_editor_session_required, cmd.jujutsu.change.split, cmd.jujutsu.workspace.remove, workspace_locked, allowed_action_ids, repository_quarantined, cmd.jujutsu.operation.log, cmd.jujutsu.operation.show, cmd.jujutsu.bookmark.track, cmd.jujutsu.bookmark.untrack, local_mutation, credential_lease_ref, disclosed_remote_scope, disclosed_remote_identity_refs]
negative_constraints: [Do not register cmd.jj.* as a primary command., Do not scrape terminal prose for state., Do not retry an unknown effect.]
owner_hints: [Plans/Jujutsu_Integration.md, Plans/Source_Control_System.md, Plans/Shared_Integration_Runtime.md]
```

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/Project_Output_Artifacts.md#POA-052

### JJI-004 - Colocated Repository Mutation Authority And Git Fencing

```yaml
plan_unit_id: JJI-004
unit_type: invariant
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  When an active .jj store is verified in a colocated repository there is exactly one mutation authority, and it
  is JJ by default. A read-only Git inspection path may remain available. Any Git mutation requires an explicit
  compatibility preflight, the same current source-control writer lease, exact pre-mutation JJ operation ID,
  mutation scope,
  Git expected revision, an explicit separately certified reconciliation path, exact post-mutation JJ operation ID
  and terminal receipt. `jj git import` or `jj git export` is never assumed as reconciliation. In a colocated 0.44.0
  workspace both are effective false by default; a late or unmatched Git mutation quarantines the workspace.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: true
gui_classification_reason: Colocation authority and quarantine determine visible disabled reasons and recovery actions.
depends_on: [JJI-002, JJI-003]
unblocks: [JJI-005, JJI-006]
acceptance_criteria:
  - Two mutation authorities cannot be active for one colocated workspace generation.
  - Git mutation without compatible preflight and pre/post JJ operation IDs is blocked before effect.
  - Late mutation, failed import/export, or operation mismatch enters quarantine and preserves evidence.
  - Unsupported or uncertified import/export blocks reconciliation and never triggers a fallback mutation.
  - >-
    A colocated Git writer is a named writer path under the capture GC fence, not an assumed one. When a source-
    inclusive capture holds the fence over a colocated workspace, the `colocated_git` writer path appears in the Source
    Control owner's `gc_fence_covered_paths` enumeration with its own coverage and evidence, exactly as
    `native_jj_process` and `registered_external_automation` do. A capture that leaves the colocated Git writer
    `uncovered` or `unknown` is `partial`, never complete, because an uncovered second writer is the same dual-writer
    exposure this unit blocks everywhere else.
validation_surfaces: [colocation writer race tests, Git compatibility preflight fixtures, late mutation quarantine tests]
risk_class: colocated_dual_writer_corruption
reasoning_tier: high
context_scope: jujutsu_git_colocation
implementation_surfaces: [future JJ and Git adapters, future LeaseCoordinator integration]
node_compile_hint: {mode: colocated_single_mutation_authority, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:egolite-register:SCM-006..007
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-gc-fence-coverage-c4-07
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [.jj, one mutation authority, JJ by default, read-only Git, pre/post JJ operation IDs, quarantine, gc_fence_covered_paths, colocated_git]
negative_constraints: [Do not allow concurrent JJ and Git mutation., Do not treat Git import/export as implicit., Do not reassign a quarantined workspace.]
owner_hints: [Plans/Jujutsu_Integration.md, Plans/WorktreeGitImprovement.md, Plans/Source_Control_System.md]
```

### JJI-005 - Undo, Operation Restore, Conflicts, FileSafe, And Recovery

```yaml
plan_unit_id: JJI-005
unit_type: requirement
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  jj undo and jj op restore operate on exact operation-log identities and produce new operation receipts.
  FileSafe safe points protect exact external file effects and complement JJ recovery; they never replace the
  operation log, silently rewind JJ state, or claim recovery without post-restore snapshot and conflict proof.
  Conflicts remain typed JJ conflicts with materialized-file and backend state explicitly distinguished.
gui_related: true
gui_classification_reason: Undo, restore, conflict, quarantine, and recovery state are visible actions and statuses.
depends_on: [JJI-003, JJI-004]
unblocks: [JJI-006]
acceptance_criteria:
  - Undo and restore reject stale operation IDs and emit before/after operation identities.
  - FileSafe restore and JJ operation restore have distinct commands, decisions, and receipts.
  - Conflict resolution proves current snapshot, expected conflict identity, and terminal reconciliation.
validation_surfaces: [undo/op restore fixtures, FileSafe complement tests, conflict and restart recovery tests]
risk_class: destructive_or_false_jj_recovery
reasoning_tier: high
context_scope: jujutsu_recovery
implementation_surfaces: [future JJ adapter, Plans/FileSafe.md, future Runtime Artifacts projections]
node_compile_hint: {mode: jujutsu_recovery_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-register:SCM-02]
preserved_exact_tokens: [jj undo, jj op restore, FileSafe safe points, operation log, conflict]
negative_constraints: [Do not let FileSafe replace JJ undo., Do not restore by newest-operation heuristic., Do not call a materialized file clean while JJ conflict state remains.]
owner_hints: [Plans/Jujutsu_Integration.md, Plans/FileSafe.md]
```

### JJI-006 - JJ Setup, GUI Projection, Compatibility, And Migration

```yaml
plan_unit_id: JJI-006
unit_type: validation
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  JJ setup is exact-Host/Environment and independently reports installation, owner, version, adapter,
  authentication, repository eligibility and mutation certification. Source Control uses Bookmarks and
  Operation Log and removes Git-only staging and stash. A verified .jj workspace migrates to Jujutsu authority;
  ambiguous or unsupported colocation remains blocked with a typed reason and recovery actions. Setup reports
  requested and effective import/export capabilities separately; Jujutsu 0.44.0 colocated import/export defaults
  effective false unless the exact adapter and live environment have current certification evidence.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: true
gui_classification_reason: This unit controls JJ setup rows, visible sections, labels, compatibility limits, and migration status.
depends_on: [JJI-004, JJI-005, SCS-004, SCS-005]
unblocks: []
acceptance_criteria:
  - JJ sections use Bookmarks and Operation Log, never Branches or Stash aliases.
  - Setup and migration preserve exact Host/Environment and current catalog evidence.
  - Unsupported object formats, versions, helpers, or colocation states degrade reads and fail mutations closed.
  - A disabled colocated import/export capability remains visible with the upstream-race reason and no fallback action.
  - >-
    A setup or repository row that reports a blocked state still offers the recovery-action floor, which is why this
    unit carries the floor's lineage. The floor itself is set on command availability by JJI-003: where availability is
    `unavailable` or `blocked` for `repository_quarantined`, `catalog_stale`, `revision_stale` or `operation_stale`,
    `allowed_action_ids` contains at least `cmd.jujutsu.operation.log` and `cmd.jujutsu.operation.show` and every
    identifier it admits exists in the canonical inventory or in a declared owner route. This unit renders that set as the blocked row's recovery
    actions and never renders a blocked row with an empty recovery set. Whether the effective-capability snapshot
    should carry a recovery-action floor field of its own rather than projecting JJI-003's is open question `q-011` in
    `pldg-20260917-001-jujutsu-continuation4-corrections`.
  - >-
    The setup surface uses its exact registered strings rather than Jujutsu-private wording. The setup actions are
    `Install Jujutsu` and `Use Jujutsu here`, the JJ sections are `Bookmarks` and `Operation Log`, and a setup row
    reports the shared source-control setup status vocabulary, in which `Ready with limits` and `Needs attention` are
    the two partial states this unit's limits and blockers project onto.
  - >-
    "Current certification evidence" has content. The effective-capability snapshot carries the same
    `native_toolchain_identity` block the closure records carry, the one shared definition Source Control owns as
    `pm.source_control.native_toolchain_identity.v1`, and a `certified_scenarios` matrix of exactly nine rows -
    non-mutating observation, ordinary snapshot synchronization, explicit import, explicit export, stale-workspace
    refresh, external-Git compatibility, workspace creation, workspace removal, and any approved conversion path -
    each reported `supported`, `unsupported` or `unknown`, and each `supported` row naming the evidence that certifies
    it. `unknown` is never promoted to supported or demoted to unsupported. A snapshot whose `disposition` is
    `admitted` leaves no row `unknown`, an unsupported, unreleased, untested, stale or mismatched combination cannot
    borrow another row's mutation admission, and certifying a root layout certifies no child layout. The snapshot's
    existing top-level `adapter_version` is the compatibility alias of `native_toolchain_identity.adapter_version`.
validation_surfaces:
  - JJ setup fixtures
  - adaptive GUI fixtures
  - colocation migration fixtures
  - compatibility matrix
  - Plans/source_control_contracts.schema.json#/$defs/jj_effective_capability_snapshot
  - >-
    The recovery-action floor is enforced by `Plans/jujutsu_integration_contracts.schema.json`; that every admitted
    identifier exists is a relational rule enforced by the `jujutsu_integration_contracts` branch of
    `contract_semantic_failures` in `scripts/pm-new-contracts-verify.py`. That the floor commands are servable from the
    operation store alone is an owner obligation with no validator surface, recorded as open question `q-010` in
    `pldg-20260917-001-jujutsu-continuation4-corrections`.
risk_class: jujutsu_ui_or_migration_misrepresentation
reasoning_tier: high
context_scope: jujutsu_setup_gui_migration
implementation_surfaces: [Plans/Settings_System.md, Plans/FinalGUISpec.md, future Source Control UI]
node_compile_hint: {mode: jujutsu_setup_gui_migration_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:egolite-register:SCM-003
- source_ref:egolite-register:UI-01
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-native-toolchain-identity-c4-03
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-recovery-action-floor-c4-09
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [Install Jujutsu, Use Jujutsu here, Bookmarks, Operation Log, Ready with limits, Needs attention, native_toolchain_identity, certified_scenarios, allowed_action_ids, repository_quarantined, cmd.jujutsu.operation.log, cmd.jujutsu.operation.show]
negative_constraints: [Do not install or mutate silently., Do not show Git-only staging or stash., Do not promote Preview certification without current evidence.]
owner_hints: [Plans/Jujutsu_Integration.md, Plans/Source_Control_System.md, Plans/Settings_System.md]
```

## 3. Contracts, Schemas, Events, Or Data Shapes

`Plans/jujutsu_integration_contracts.schema.json` owns the Jujutsu-specific discriminated command request, result, error, availability, disabled-reason, exact-target, currentness, exact caller-return, confirmation, affected-identity, and import/export admission shapes. It references the `jujutsu_revision` definition in `Plans/source_control_contracts.schema.json`; it does not copy or re-own neutral `RepositoryContext`, revision, writer-lease, credential-lease, Permissions, FileSafe, receipt persistence, or EventRecord behavior. `Plans/jujutsu_integration_contract_fixtures.json` supplies one valid request and one mechanically rejected permission-negative for every canonical command plus clone success/cancellation/return, stale-operation, lease, credential, confirmation, alias, interop, recovery, effect-unknown, and secret-boundary negatives.

A future JJ adapter result must expose exact before/after operation IDs for mutation, including a recovery operation. The existing neutral capability snapshot binds exact version/profile/current catalog, requested versus effective import/export, certified-adapter and exact-live-probe refs, disposition, disabled reason, and the no-implicit-reconciliation/no-fallback-mutation policy. Static schema closure does not establish a native adapter or handler.

### 3.1 Canonical command inventory

```text
cmd.jujutsu.status.refresh
cmd.jujutsu.diff.open
cmd.jujutsu.history.open
cmd.jujutsu.change.new
cmd.jujutsu.change.describe
cmd.jujutsu.change.edit
cmd.jujutsu.change.split
cmd.jujutsu.change.squash
cmd.jujutsu.change.rebase
cmd.jujutsu.change.abandon
cmd.jujutsu.change.restore
cmd.jujutsu.bookmark.create
cmd.jujutsu.bookmark.move
cmd.jujutsu.bookmark.rename
cmd.jujutsu.bookmark.delete
cmd.jujutsu.bookmark.track
cmd.jujutsu.bookmark.untrack
cmd.jujutsu.workspace.list
cmd.jujutsu.workspace.create
cmd.jujutsu.workspace.open
cmd.jujutsu.workspace.switch
cmd.jujutsu.workspace.remove
cmd.jujutsu.operation.log
cmd.jujutsu.operation.show
cmd.jujutsu.operation.undo
cmd.jujutsu.operation.restore
cmd.jujutsu.git.clone
cmd.jujutsu.git.fetch
cmd.jujutsu.git.push
cmd.jujutsu.git.import
cmd.jujutsu.git.export
```

`cmd.jj.<suffix>` is compatibility-only and normalizes to `cmd.jujutsu.<suffix>` before availability, policy, dispatch, telemetry, event, and receipt handling.

`cmd.jujutsu.git.clone` is the Jujutsu-native clone entrypoint even though its transport consumes a Git remote. It remains `scm_backend=jujutsu`, preserves the Jujutsu operation/snapshot/currentness fence, destination Source Location, writer and credential leases, Permissions/FileSafe decisions, `ObservableWork`, and before/after operation identities. When Product Onboarding invokes it, the request carries one closed caller context and the terminal success or cancellation result echoes the exact surface, route, focus, invocation token, caller-context ref, expected caller revision, and continuation generation. Caller close or navigation does not cancel the operation. A successful receipt may feed `cmd.project.add_existing {registration_kind=jujutsu_clone}`; cancellation proves cleanup and creates no Project row.

Clone is also the one admitted phase in which the destination repository does not exist natively yet. Before native initialization creates it there is no native revision, snapshot or operation to fence against, so the request and its terminal result declare `native_state_phase=destination_not_initialized` and carry a null `expected_revision`, null `currentness.snapshot_id`, null `currentness.expected_operation_id`, and null `before_revision` instead of reserved-looking placeholders. That phase is admitted only for `cmd.jujutsu.git.clone`, and it cannot claim a native snapshot or operation it does not have. The destination Source Location, Host/Environment, adapter and catalog fence, writer and credential leases, Permissions and FileSafe decisions, idempotency, `ObservableWork`, and the exact caller return context are unchanged and still required, and everything observed after initialization, including a successful `after_revision`, remains exact native state.

The separate ordinary Git command is `cmd.source_control.repository.clone {scm_backend=git}`. Neither command is an alias of the other, and no generic `cmd.project.clone`, `cmd.git.clone`, or `cmd.scm.clone` is admitted.

### 3.2 JJ receipt extension

JJ receipts extend the common operation receipt with adapter-owned facts referenced from the terminal result: exact command argv identity without secrets, workspace snapshot ID, before/after operation IDs, before/after immutable commit IDs, affected change IDs, affected bookmark identities, conflict-state delta, colocation state, import/export result, quarantine disposition, and cleanup/reconciliation proof. Free-form stdout/stderr is diagnostic only and cannot establish state or artifact identity.

### 3.3 Typed command admission and result boundary

The command request enum is exactly the 31 IDs in §3.1. Family-level conditionals require change, bookmark, workspace, operation, transport, or repository targets without repeating 31 object definitions. Reads and navigation carry no writer, credential, FileSafe, confirmation, or interop authority. Mutations require a current catalog, writer lease, FileSafe decision, permission snapshot, exact expected Jujutsu revision, and target identity. Transport requires a bounded credential lease. Destructive/recovery operations require target-bound confirmation. `git.import` and `git.export` additionally require the exact certified-adapter/live-probe gate, `implicit_reconciliation_allowed=false`, and `fallback_mutation=none`; a blocked capability is represented by typed availability/result records and cannot validate as a dispatch-admitted request.

Results distinguish `accepted`, `succeeded`, `blocked`, `failed`, `cancelled`, `recovery_required`, and `effect_unknown`. Acceptance requires `ObservableWork` and may retain a null `receipt_ref`. Every established `command_result` attempt with terminal outcome `succeeded`, `blocked`, `failed`, `cancelled`, `recovery_required`, or `effect_unknown` requires a `receipt_ref` satisfying the existing `non_secret_ref` contract. This obligation does not apply to `command_availability` or pre-attempt `command_error_record` rejection, whose nullable command identity remains unchanged. The common receipt preserves attempt evidence independently of native operation-log publication; it does not require a new native operation or invent before/after native identities. Successful mutation still requires an after revision; `effect_unknown` requires a typed error, null after revision, and `after_reconciliation` retry disposition. Clone results additionally preserve the admitted currentness fence and exact caller return context, and a clone result carrying `native_state_phase=destination_not_initialized` reports a null `before_revision` because no native before-state existed at the destination; it still returns an exact `after_revision` when it succeeds. Availability uses a closed disabled-reason vocabulary and allowed recovery command IDs. No schema field assigns a persisted event, event family, native handler symbol, direct subprocess, or runtime certification. Those remain central Event Authority, command-owner, adapter, persistence, and evidence work.

## 4. Integration Surfaces

### 4.1 Adaptive Source Control

JJ mode exposes **Changes**, **Workspaces**, **History**, **Bookmarks**, and **Operation Log**. In the left rail the five show in this order as Jujutsu's own tab strip, one view at a time, separate from Git's strip (2026-10-09, `Plans/Decision_Log.md#DL-163`; `Plans/FinalGUISpec.md#F3-623` and `#F3-624`). Forge-derived Reviews, Review Versions/Threads, Pipelines/Checks, Source of Truth, and Mirror Health appear only when the effective provider and capability envelope support them. Git-only stage/unstage, index, stash, and Branches sections are absent. Human copy may say “change,” “bookmark,” “operation,” “workspace,” and “conflict”; raw IDs appear only in Technical Details, except a change's short change ID, which also shows on its row because Jujutsu users name changes by it (owner, 2026-10-10, `Plans/Decision_Log.md#DL-163`; `Plans/FinalGUISpec.md#F3-624`).

### 4.2 Setup and health

Settings actions include exact **Install Jujutsu** and **Use Jujutsu here**. Each row identifies Host/Environment, detected version, ownership, duplicates/shadows, signed catalog generation, adapter compatibility, repository eligibility, colocation authority, and read/mutation capability. Native Windows remains a first-class environment; WSL installations are per distribution and never substitute for Windows.

### 4.3 Forge and transport

Forge integration consumes published repository bindings and immutable revision identities. `jj git` transport still acquires common bounded credential leases. A forge cannot select local mutation authority, bypass the colocation fence, or treat a provider branch field as a JJ bookmark without an explicit adapter mapping. Rejection of colocated import/export cannot be converted into direct Git mutation by a forge, provider, GUI, alias, or generic source-control fallback.

## 5. Validation And Acceptance

Deterministic acceptance covers change lifecycle, bookmark lifecycle, workspace lifecycle, operation log/show/undo/restore, snapshots, conflicts, rebase/split/squash, clone/fetch/push/import/export, stale operation and writer lease, idempotency, clone cancellation/cleanup, exact caller route/focus/continuation return, caller-close non-cancellation, exact currentness, ordinary Git/Jujutsu clone non-aliasing, Project registration handoff, effect unknown, restart, move/resume, FileSafe complement, dual-writer races, late Git mutation, import/export mismatch, Jujutsu 0.44.0 colocated default-false import/export, certified-adapter admission, no implicit reconciliation, no fallback mutation, quarantine, native Windows/WSL/container/remote discovery, version/object-format/helper matrices, adaptive GUI, accessibility, and secret/log negatives.

Preview or catalog support remains a requested/effective capability. An unsupported mutation may degrade to validated reads only when the capability envelope says so; it must never silently fall through to direct Git mutation.

## 6. Plan-To-Node Readiness

This document and its command schema/fixtures are static planning/contract canon only. The 31 command request paths and negative fixtures are structurally specified, but node readiness remains blocked on central command registration, per-command Event Authority or explicit no-persist disposition, standard-gate registration of the new schema pair, a current signed JJ certification catalog, one clean native adapter/handler route per primary command, writer-lease and FileSafe integration, colocation race tests, migration implementation, production wiring, GUI fixtures, and fresh runtime/security evidence. No WorkNode, handler, event admission, production wiring, native execution, or runtime certification is created here.

## 7. Deferred, Retired, Compatibility, And Non-Goals

- Jujutsu `0.44.0` is retained only as an initial packet certification input pending current official re-verification. For a colocated workspace, `jj git import` and `jj git export` are effective false by default because of the upstream race; their typed command model does not authorize dispatch without an exact certified adapter gate and live probe.
- `cmd.jj.*` is compatibility-only. It receives no peer handler, policy path, event family, or receipt identity.
- Direct UI-to-process `jj` execution, free-form CLI scraping, branch/bookmark aliasing, FileSafe-as-JJ-undo, concurrent Git/JJ mutation, implicit import/export reconciliation, and fallback Git mutation are forbidden.
- DL-273, Jared 2026-11-01: retired Source Control provider/Jujutsu routes are not offered. Admitted combinations retain the current clone/fetch/push/bookmark/force-with-lease/colocation/helper/mode/history/object-format certification gates; unsupported combinations return typed degraded or unavailable results.
- This owner does not define forge authority, plugin manifests, installation lifecycle, secret custody, GUI geometry, command registry storage, or event persistence.

### 7.1 Migration

A repository becomes JJ-authoritative only from verified `.jj` store, workspace, and operation evidence. Colocated Git data does not make Git mutation-authoritative. Legacy Git-only records are not automatically converted to JJ because `jj` is installed. Ambiguous workspace paths, incomplete op logs, unsupported object formats, or missing compatibility evidence remain `needs_attention` or `blocked` with a recovery route.

## 8. Source Lineage And Governance

This owner compiles accepted register rows `SCM-02`, relevant portions of `SCM-01`, `SCM-03`, `UI-01`, `CT-01`, and token inventory `TS-03`. Root-owned central registration, indexes, command catalogs, Event Authority decisions, persistence, production wiring, validator-denominator registration, and governance sealing remain separate follow-up. Static document, schema, fixture, and focused-validation success is not native adapter, handler, runtime, GUI, security-isolation, or readiness evidence.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/00-plans-index.md

## Central Sole Future Handler Binding Addendum - 2026-09-01

This owner adjudicates exactly 30 previously unbound primary commands. The table is the sole future-route authority; it does not prove a dispatcher, executable handler, durable effect, provider capability, native Slint surface, security result, or runtime certification. Every command remains `handler_unavailable` until source-hashed native evidence closes its typed availability, permission, receipt/ObservableWork, failure, currentness, idempotency, restart, race, accessibility, and reverse-GUI obligations.

| Command | Sole future handler | Request -> result | Error / permission |
|---|---|---|---|
| `cmd.jujutsu.bookmark.create` | `handlers::jujutsu::bookmark_create` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.bookmark.delete` | `handlers::jujutsu::bookmark_delete` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.bookmark.move` | `handlers::jujutsu::bookmark_move` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.bookmark.rename` | `handlers::jujutsu::bookmark_rename` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.bookmark.track` | `handlers::jujutsu::bookmark_track` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.bookmark.untrack` | `handlers::jujutsu::bookmark_untrack` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.abandon` | `handlers::jujutsu::change_abandon` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.describe` | `handlers::jujutsu::change_describe` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.edit` | `handlers::jujutsu::change_edit` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.new` | `handlers::jujutsu::change_new` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.rebase` | `handlers::jujutsu::change_rebase` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.restore` | `handlers::jujutsu::change_restore` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.split` | `handlers::jujutsu::change_split` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.change.squash` | `handlers::jujutsu::change_squash` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.diff.open` | `handlers::jujutsu::diff_open` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.git.export` | `handlers::jujutsu::git_export` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.git.fetch` | `handlers::jujutsu::git_fetch` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.git.import` | `handlers::jujutsu::git_import` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.git.push` | `handlers::jujutsu::git_push` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.history.open` | `handlers::jujutsu::history_open` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.operation.log` | `handlers::jujutsu::operation_log` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.operation.restore` | `handlers::jujutsu::operation_restore` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.operation.show` | `handlers::jujutsu::operation_show` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.operation.undo` | `handlers::jujutsu::operation_undo` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.status.refresh` | `handlers::jujutsu::status_refresh` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.workspace.create` | `handlers::jujutsu::workspace_create` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.workspace.list` | `handlers::jujutsu::workspace_list` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.workspace.open` | `handlers::jujutsu::workspace_open` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.workspace.remove` | `handlers::jujutsu::workspace_remove` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |
| `cmd.jujutsu.workspace.switch` | `handlers::jujutsu::workspace_switch` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_request` -> `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_result` | `Plans/jujutsu_integration_contracts.schema.json#/$defs/command_error_record` / `Plans/jujutsu_integration_contracts.schema.json#/$defs/permission_decision` |

The central closure emits no new EventRecord type. `expected_event_types=[]` is mandatory until Event Authority registers an owner event and payload. Owner-typed result/receipt/projection records remain required, and asynchronous work must correlate through the owner ObservableWork contract where applicable. Protected authentication, secret bytes, browser content, provider credentials, filesystem authority, trust, readiness, success, and completion are never inferred from dispatch acceptance.

Exact command set: `cmd.jujutsu.bookmark.create`, `cmd.jujutsu.bookmark.delete`, `cmd.jujutsu.bookmark.move`, `cmd.jujutsu.bookmark.rename`, `cmd.jujutsu.bookmark.track`, `cmd.jujutsu.bookmark.untrack`, `cmd.jujutsu.change.abandon`, `cmd.jujutsu.change.describe`, `cmd.jujutsu.change.edit`, `cmd.jujutsu.change.new`, `cmd.jujutsu.change.rebase`, `cmd.jujutsu.change.restore`, `cmd.jujutsu.change.split`, `cmd.jujutsu.change.squash`, `cmd.jujutsu.diff.open`, `cmd.jujutsu.git.export`, `cmd.jujutsu.git.fetch`, `cmd.jujutsu.git.import`, `cmd.jujutsu.git.push`, `cmd.jujutsu.history.open`, `cmd.jujutsu.operation.log`, `cmd.jujutsu.operation.restore`, `cmd.jujutsu.operation.show`, `cmd.jujutsu.operation.undo`, `cmd.jujutsu.status.refresh`, `cmd.jujutsu.workspace.create`, `cmd.jujutsu.workspace.list`, `cmd.jujutsu.workspace.open`, `cmd.jujutsu.workspace.remove`, `cmd.jujutsu.workspace.switch`.

Exact sole future handler set: `handlers::jujutsu::bookmark_create`, `handlers::jujutsu::bookmark_delete`, `handlers::jujutsu::bookmark_move`, `handlers::jujutsu::bookmark_rename`, `handlers::jujutsu::bookmark_track`, `handlers::jujutsu::bookmark_untrack`, `handlers::jujutsu::change_abandon`, `handlers::jujutsu::change_describe`, `handlers::jujutsu::change_edit`, `handlers::jujutsu::change_new`, `handlers::jujutsu::change_rebase`, `handlers::jujutsu::change_restore`, `handlers::jujutsu::change_split`, `handlers::jujutsu::change_squash`, `handlers::jujutsu::diff_open`, `handlers::jujutsu::git_export`, `handlers::jujutsu::git_fetch`, `handlers::jujutsu::git_import`, `handlers::jujutsu::git_push`, `handlers::jujutsu::history_open`, `handlers::jujutsu::operation_log`, `handlers::jujutsu::operation_restore`, `handlers::jujutsu::operation_show`, `handlers::jujutsu::operation_undo`, `handlers::jujutsu::status_refresh`, `handlers::jujutsu::workspace_create`, `handlers::jujutsu::workspace_list`, `handlers::jujutsu::workspace_open`, `handlers::jujutsu::workspace_remove`, `handlers::jujutsu::workspace_switch`.

### JJI-007 - Central Sole Future Handler Bindings

```yaml
plan_unit_id: JJI-007
unit_type: command_binding
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  Jujutsu Integration owns exactly 30 additional central command routes. Each command maps to the sole future handler shown in this addendum, consumes the existing owner-DRY request/result/error/availability/permission family, starts handler_unavailable, and earns no native implementation credit from a target string or production-intent row.
gui_related: true
gui_classification_reason: Settings, Onboarding/Doctor, owner workspaces, palette/API, and other named consumers expose some or all of these 30 commands and their exact disabled reasons.
depends_on: [JJI-003, JJI-006]
unblocks: []
acceptance_criteria:
- Every exact command ID in this 30-commands set maps one-to-one to the table's sole future handler target and no competing handler path exists.
- Every request, result, error, availability, permission, disabled-reason, receipt, ObservableWork, return-route, persistence, migration, and negative-security obligation remains owner-DRY.
- Every central production-intent row starts handler_unavailable, expected_event_types is empty, and static wiring is never represented as native implementation evidence.
- Commands System, UI Command Catalog, production wiring, Touch Closure, and every intended GUI consumer preserve exact reverse coverage without synthetic controls.
- Static schema, fixture, command/handler/GUI/reverse-wiring, accessibility, restart/race/currentness, and no-unregistered-event gates pass.
validation_surfaces:
- python3 scripts/pm-touch-closure-verify.py --json
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-new-contracts-verify.py
risk_class: command_route_authority_and_runtime_claim_boundary
reasoning_tier: high
context_scope: canonical_owner_command_binding
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- Plans/Commands_System.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.production.json
- Plans/touch_closure.json
node_compile_hint:
  mode: owner_adjudicated_future_handler_bindings
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/touch_closure.json
- Plans/Wiring_Matrix.production.json
- user-approved Parallel Canon, Settings, and PMConcept7 Integration Plan
negative_constraints:
- Do not claim a native handler, runtime dispatch, durable effect, registered event, security result, readiness, or certification from this Plans-only binding.
- Do not duplicate owner schemas, state machines, repair logic, credentials, or provider operations in Settings, Onboarding, Doctor, or PMConcept7.
- Do not expose protected-auth content, secret bytes, private browser state, or provider credentials to agents, adapters, logs, receipts, capture, or ordinary GUI projections.
compile_disposition: extend_existing_owner
```

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.production.json, ContractName:Plans/touch_closure.json

## Backup Closure And Isolated Restore Verification - 2026-09-01

### JJI-008 - Complete JJ Backup Closure Across Layouts And Safe Restore Handoff

```yaml
plan_unit_id: JJI-008
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  A source-inclusive JJ backup records the retained operation/object closure for the exact discovered layout:
  colocated, non-colocated, or shared multi-workspace. The closure includes operation heads/store, referenced
  repository views, commits/trees/conflicts, non-current abandoned/rebased objects needed by retained operations,
  underlying Git/common/
  alternate/shared stores when present, workspace maps and captured dirty files, under one capture barrier and GC/prune/
  rewrite fence. Amended 2026-10-31 (DL-270): the capture barrier is the brief one BRS-005 and BRS-031 define; it
  records one consistent point and releases. The GC/prune/rewrite fence after that point only pins the objects of the
  recorded closure until their background copy is verified; it is not a writer lock and does not block ordinary JJ
  writes. Captured dirty files are copied at the barrier. Restore verification runs on a clean isolated disposable repository, uses read modes that do not create
  a hidden JJ snapshot, proves a selected historical operation can be inspected and restored, and emits native
  collision/conflict/closure truth before Backup may activate. Restored mutable configuration remains sanitized and
  inactive; credentials and non-secret references require their owners to revalidate/reconnect. Rebind, remote checks,
  Project registration, forge binding, and repository_automation remain separate owner routes, and no restore drill
  pushes, executes hooks, resumes Goals, or mutates the original repository.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: true
gui_classification_reason: Operation Log and Source Control expose Backup history pivots plus missing-closure, colocation, conflict, credential-reconnect, and activation blockers.
depends_on: [JJI-002, JJI-004, JJI-005, JJI-006, SCS-014, BRS-002, BRS-003, BRS-006, BRS-014]
unblocks: []
acceptance_criteria:
  - Colocated closure binds the active `.jj` store, exact Git common/object store, every linked JJ/Git workspace, one JJ-authoritative barrier, and a GC fence; no late Git mutation, implicit import/export, or fallback Git mutation can be hidden by Backup.
  - Non-colocated closure preserves the JJ operation/object store and every explicitly mapped backing/alternate store without assuming a colocated Git checkout; shared multi-workspace closure preserves stable workspace/source mappings while foreign absolute paths remain non-authoritative.
  - Complete closure includes operation heads/views, commits/trees/conflicts, retained non-current/abandoned/rebased objects, current workspace files, and required dependency stores; a text op log, Git push, mirror clone, Git bundle, current bookmarks, or remote availability alone cannot satisfy it.
  - Capture cannot manufacture a JJ snapshot/commit/operation to align dirty files with the last recorded operation; the closure and restore receipt disclose the captured-files relationship separately.
  - Restore verification is isolated, read-only against the original, version-compatible in the bound sense this unit defines below rather than as an assertion, and ignore-working-copy on every read rather than only where required; a disposable restored copy can list operations, inspect views, and restore the selected historical operation with object verification.
  - Colocation is not inferred after restore. Activation either proves one restored colocated JJ writer, explicitly rebinds as non-colocated through the owner, or blocks as a dual-writer/identity collision.
  - JJ conflicts, filesystem/path collisions, missing object closure, stale target state, and operation mismatch remain distinct receipt refs. A blocked/conflicted result cannot be promoted to successful Backup activation or auto-selected newest operation.
  - >-
    A restore verification receipt reporting `ready_for_owner_activation` stays consistent with the blockers it also
    reports. Readiness is rejected when `workspace_map_result` is `collision_blocked`, when
    `colocation_activation_disposition` is `blocked_dual_writer_or_identity_collision`, or when `working_copy_relation`
    is `unverified`. `verified_read_only` keeps its existing conditions unchanged, and an explicit
    `owner_rebind_non_colocated_required` disposition remains a valid readiness path.
  - >-
    "Object verification" in the restore drill means full object-store integrity verification: commits, trees and blob
    contents are read and checked. A connectivity-only or reachability-only pass cannot satisfy it, and agreement of
    refs, bookmarks or operation-log text alone cannot pass it. The receipt states the depth that produced its result in
    `object_verification_depth`, using the Backup owner's existing `integrity_verification_level` vocabulary, and
    `object_closure_result` is `complete` only when that depth is `full_data_read_passed`. A torn pack and a
    byte-flipped blob under matching refs are both detected; the byte-flipped blob is the discriminating case, because a
    connectivity-only verifier passes it. The verification runs once on the disposable restored copy before activation,
    never on the original and never while the capture barrier is held.
  - >-
    "Version-compatible" is bound rather than asserted. The closure record and the restore verification receipt each
    carry one `native_toolchain_identity` block, the single shared definition Source Control owns as
    `pm.source_control.native_toolchain_identity.v1`, naming the exact jj executable version and build,
    the Puppet Master adapter version, the Git version or its explicit absence, the store-format generation the closure
    was written in and the minimum generation required to read it, the exact Execution Host and Environment, and the
    certification catalog and official source the identity came from. Restore verification compares the closure's identity against the verifying
    host before it reports a result: `historical_operation_result` is `verified_on_disposable_copy` only when
    `toolchain_compatibility` is `verified_compatible`, and a mismatched or unknown version is the typed blocker
    `blocked_version_incompatible` rather than a silent pass.
  - >-
    Store location pointers are resolved, recorded and bounded. The closure records every in-store pointer it followed
    as one `store_pointer_resolution` hop - the `.jj/repo` pointer (`jj_repo_pointer`), the store's Git target
    (`store_git_target`), `objects/info/alternates` (`objects_info_alternates`), the Git `commondir` (`git_commondir`),
    and each linked workspace `gitdir` link (`workspace_gitdir_link`) - with the base each hop resolved against, because
    the bases differ: an alternates entry resolves against the object database and a `commondir` entry against the Git
    directory, so a single-base implementation resolves the wrong store while satisfying every other field. The closure
    also records the environment that resolved them, naming the relevant `GIT_*` values as non-secret references or
    their explicit absence, never raw machine paths. Before any native command runs in the disposable copy the drill
    resolves the same pointers again and records where each resolved; a pointer resolving outside the isolation boundary
    is never followed, and `isolated_verification` is admissible only when every hop records
    `resolved_inside_boundary` true. An unfollowable or out-of-boundary hop surfaces through the existing
    missing-dependency and blocking receipt refs.
  - >-
    A read is proven non-mutating, not declared non-mutating. Every native read a capture or a drill issues is pinned to
    an exact operation and to an ignore-working-copy mode, recorded as `read_pinning` with `load_mode`
    `pinned_operation` and `ignore_working_copy` true, never loaded at head. The drill receipt records the disposable copy's operation-head set before
    and after verification and the two sets are equal; an operation authored by verification is the typed failure
    `verification_authored_operation`, not an admissible side effect. Divergence encountered during a read is recorded
    with every head, and never resolved: Backup reconciles nothing.
  - >-
    Every entry inside the native store tree has a stated disposition. Each is classified against the pinned JJ version
    as `native_history`, `machine_local`, `ephemeral` or `unrecognized`, and each classification other than
    `unrecognized` names the source trace that establishes it, while an `unrecognized` entry records none because
    nothing traces it; a filename pattern such as `*.lock` is never a classification. Machine-local and ephemeral
    entries are captured as bytes and carry `restored_as_active_state` false, so a restored copy carries no other
    machine's store identity. An unrecognized entry inside the store tree yields `partial` with the entry named, never
    `complete`, and is never restored as active state either. The obligations this unit lands are those three. The
    enumerated list of entries for a given JJ version is an owner audit of native internals that this landing does not
    perform; it is recorded as open question `q-008` in `pldg-20260917-001-jujutsu-continuation4-corrections`, whose
    answer a version change invalidates until the list is re-audited.
  - >-
    Completeness has a decision procedure, not only a definition. The closure records a `closure_expansion` that
    expands the retained set through every stage - `operation_to_view`, `view_to_commit`, `commit_to_tree`, and the
    retained non-current, abandoned and rebased objects (`retained_non_current_objects`) - and records which stages it
    verified. A `missing_parent`, a `malformed_id`, a `self_parent` and a `parent_cycle` are four distinct closure
    blockers, each naming the object, never a silent skip; a closure carrying any of them is not `complete`. Dependency
    objects are transferred and persisted before any head, operation head or bookmark pointer that refers to them is
    published, and a restore materializes in the same dependency-safe `materialization_order`, with
    `dependency_objects` before any referring pointer and `operation_heads` and `activation_markers` last, so an
    interrupted transfer never leaves a pointer to an object that is not there. Activation still waits for the isolated
    disposable verification.
  - Ordinary restore does not activate hooks, aliases, credential helpers, filters, unsafe includes, URL user-info, extraHeaders, SSH material, forge credentials, or provider profiles. Non-secret restored refs and a separately authorized portable envelope remain pending owner validation and a fresh credential lease.
  - Operation Log (the view F3-529 called Operation History until DL-163) pivots only to existing `cmd.backup.browse`, `cmd.backup.file.compare`, and Project Backup routes; isolated operation inspection/restore uses existing `cmd.jujutsu.operation.show` and `cmd.jujutsu.operation.restore`; neutral rebind/status/remote validation uses Source Control; Forge/AutomationBinding remains Forge-owned. The exact 31-command JJ inventory is unchanged.
  - Machine records require `expected_event_types=[]`; schema and fixture success remains event-silent, handler_unavailable/static, and not runtime, native adapter, clean-host recovery, security, visual, or readiness proof.
validation_surfaces:
  - Plans/jujutsu_integration_contracts.schema.json
  - Plans/jujutsu_integration_contract_fixtures.json
  - Plans/source_control_contracts.schema.json
  - Plans/source_control_contract_fixtures.json
  - Plans/backup_restore_system_contracts.schema.json
  - Plans/backup_restore_system_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
  - >-
    Four relations here are not expressible in JSON Schema and are enforced by the `jujutsu_integration_contracts`
    branch of `contract_semantic_failures` in `scripts/pm-new-contracts-verify.py`, with one authored negative fixture
    each: the pointer chain a layout implies is resolved in full with no gap in a kind's hops, the operation-head set
    after a read-only verification equals the set before it, dependency objects are materialized before any referring
    head with activation markers last, and every recovery action identifier comes from the canonical inventory or a
    declared owner route. Regression coverage is `tests/test_pm_jujutsu_closure_semantics.py`.
  - >-
    Two obligations behind this unit's rules have no validator surface and are recorded as open questions in
    `pldg-20260917-001-jujutsu-continuation4-corrections`. Question `q-008`, the enumerated list of machine-local and
    ephemeral store entries for a pinned JJ version, belongs to this unit. Question `q-009`, the adapter's complete
    declared native effect scope per invocation, belongs to JJI-003, which states it there.
  - future colocated/non-colocated/shared-workspace clean-host restore, GC race, historical-operation, unsafe-config, collision/conflict, and no-hidden-snapshot tests
risk_class: incomplete_jj_operation_recovery_or_restore_dual_writer
reasoning_tier: high
context_scope: backup_jj_closure_and_isolated_restore
implementation_surfaces: [Plans/Jujutsu_Integration.md, Plans/jujutsu_integration_contracts.schema.json, Plans/jujutsu_integration_contract_fixtures.json, future JJ SourceSnapshotAdapter]
node_compile_hint: {mode: jujutsu_backup_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- Plans/Decision_Log.md#DL-163 (2026-10-09; the view is labelled Operation Log)
- source_ref:packet:2026-09-01:SCM-004
- source_ref:packet:2026-09-01:BKP-005-BKP-008
- source_ref:packet:2026-09-01:BKP-011-BKP-012
- source_ref:packet:2026-09-01:REST-005-REST-008
- Plans/Backup_Restore_System.md#BRS-002
- Plans/Backup_Restore_System.md#BRS-006
- Plans/Backup_Restore_System.md#BRS-014
- Plans/Source_Control_System.md#SCS-014
- source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4.3
- source_ref:pldg-20260916-001-jujutsu-continuation-corrections:atom-jj-restore-readiness-consistency-106
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-restore-object-verification-depth-c4-01
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-native-toolchain-identity-c4-03
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-store-pointer-resolution-c4-04
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-read-proven-non-mutating-c4-05
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-store-entry-disposition-c4-06
- source_ref:pldg-20260917-001-jujutsu-continuation4-corrections:atom-jj-closure-decision-procedure-c4-11
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [colocated, non-colocated, shared multi-workspace, operation heads, repository views, conflicts, abandoned, rebased, capture barrier, GC fence, ignore-working-copy, ignore_working_copy, object verification, object_verification_depth, integrity_verification_level, full_data_read_passed, native_toolchain_identity, toolchain_compatibility, blocked_version_incompatible, store_pointer_resolution, objects_info_alternates, git_commondir, resolved_inside_boundary, read_pinning, pinned_operation, verification_authored_operation, native_history, machine_local, ephemeral, unrecognized, restored_as_active_state, closure_expansion, materialization_order, missing_parent, malformed_id, self_parent, parent_cycle, "expected_event_types=[]"]
negative_constraints:
  - Do not treat op-log text, a Git push, mirror clone, Git bundle, current bookmark, or reachable forge as complete JJ recovery.
  - Do not run verification or historical operation restore on the original active repository.
  - Do not snapshot the restored working copy implicitly, auto-import/export, fall back to Git mutation, or activate two writers.
  - Do not restore credentials, unsafe configuration, hooks, or secret bytes as active JJ state.
  - Do not add a JJ-private Backup command, handler, event family, manifest, restore coordinator, or automation binding.
  - Do not claim runtime, native, clean-host, security, visual, or readiness evidence from static contracts.
```

## DL-043 Accepted Jujutsu Planning Addendum - 2026-09-11

This addendum compiles the specified DL-043 answers as accepted planning requirements. It does not change current command/provider enums, admit typed schema variants, register handlers/events, implement runtime behavior or claim readiness. Conditions remain acceptance criteria. Declined dispositions receive no PlanUnits. Cross-owner command, GUI, wiring, Contracts, Permissions/FileSafe and Backup amendments remain with their canonical owners.

ContractRef: ContractName:Plans/Decision_Log.md, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Source_Control_System.md, ContractName:Plans/Forge_Integrations.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Backup_Restore_System.md, ContractName:Plans/FinalGUISpec.md

### JJI-009 - Private PM Owned Adapter Service

```yaml
plan_unit_id: JJI-009
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Own a separate internal service. The Jujutsu adapter runs behind a separately owned Puppet Master
  internal service boundary and the existing Source Control owner routes. Puppet Master owns its engine and diff
  implementation; neither an embedded third-party source-control library nor a third-party diff library enters this
  adapter. Included qualified tooling remains subject to existing installation and exact-version certification rather
  than proving a capability by its presence.
gui_related: false
gui_classification_reason: The unit defines owner service, identity, authorization, or native effect semantics.
depends_on:
- JJI-001
- JJI-003
- JJI-004
- JJI-007
- SCS-018
unblocks: []
acceptance_criteria:
- The service accepts only authenticated internal owner requests with the SCS-018 envelope and returns typed results
  and receipts; consumers do not launch jj themselves. Shared Integration Runtime owns lifecycle/ObservableWork,
  Source Control owns context and leases, and Permissions/FileSafe retain independent decisions.
- 'Design default grounded in JJI-001/JJI-007 and SCS-016: scope each service session to one authorized repository
  and Source Location execution environment, with request correlation and protocol/adapter generation. Process reuse
  is not a public multi-repository service or new deployment authority.'
- Service restart, cancellation or lost connection revokes stale session/generation use, preserves admitted command
  identity and durable attempt evidence, and reconciles any possible effect before retry. Reconnection cannot reacquire
  mutation authority from a cached request.
- Protocol qualification covers native semantic parity, bounded requests/results and cancellation, hostile repository
  configuration, secret redaction and supported tool/profile combinations. Existing central routes stay sole future
  handlers; service transport is internal implementation planning, not new command/event admission.
- No external IDE client, public shared source-control service, MCP source-control surface, custom publishing hook
  runner, alternate agent route, private third-party engine fork, or new runtime implementation is authorized here.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future internal session/auth, crash-after-effect, generation mismatch, tool-version and no-consumer-subprocess
  fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: private_pm_owned_adapter_service
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d022
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Own a separate internal service
```

### JJI-010 - Read Only And Earlier State Browsing

```yaml
plan_unit_id: JJI-010
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: 'Add a supported read-only browsing mode and a clearly labeled earlier-state browsing mode. These
  are distinct contexts: a physically read-only repository is browsed only through a qualified no-source-write path,
  while an earlier-state context pins coordinated graph, tree, content and bookmark reads to one exact historical
  operation/view without restoring it or changing the active workspace.'
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- JJI-006
- JJI-008
- SCS-018
- SCS-017
unblocks: []
acceptance_criteria:
- Read qualification proves no hidden snapshot, operation-head update, migration, reconciliation, index write or
  Git import/export against the original. If native reading needs writes, use an explicitly owned disposable local
  scratch index/copy only when its closure and read isolation are proven; otherwise report the exact read limitation.
- Historical queries bind the selected operation, its repository view, immutable objects, workspace context, capability
  and projection generation. Historical visibility, bookmarks and graph traversal use that view rather than present-day
  reachability; missing/pruned objects are unavailable or partial, never silently replaced by current objects.
- Active workspace state and historical viewed state remain separately identified. Enter, navigate and exit do not
  restore, undo, change @, materialize old files into the workspace, fetch, or create a checkpoint. Exit returns
  to a newly validated current view.
- Mutation actions from historical/read-only context remain disabled unless the user enters a separately authorized
  current-state workflow with exact targets and fresh preview. Scratch cleanup is tracked and cannot remove source
  storage; cancellation/GC races retain explicit missing-data or cleanup state.
- 'Design default grounded in JJI-008: reuse the proven ignore-working-copy/no-hidden-snapshot isolation discipline,
  not Backup restore or its activation path, for historical reads. Disposable artifacts are not history authority
  or backup alignment.'
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future locked-mount/no-write, old-view visibility, missing-object, migration-required, scratch-cleanup and historical/current
  navigation fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: read_only_and_earlier_state_browsing
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d001
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add a supported read-only browsing mode
- Add a clearly labeled earlier-state browsing mode
```

### JJI-011 - Named Checkpoints And Receipt Based History Metadata

```yaml
plan_unit_id: JJI-011
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add named markers on existing checkpoints, simple action and time filters, and structured descriptions
  from existing receipts. Markers and descriptions are PM metadata keyed to exact native identities; operation filtering
  is an Operation Log projection, independent of SourceGraph and Backup history.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- JJI-003
- SCS-008
- SCS-018
unblocks: []
acceptance_criteria:
- A marker references the existing Source Control checkpoint identity/generation and exact repository/operation.
  Label create/rename/remove changes metadata only, never fabricates a native no-op, bookmark, checkpoint or operation.
  Missing target remains a visible missing-target marker and cannot resolve by name or newest operation.
- 'Design default grounded in SCS-008: duplicate display names are allowed because stable marker identity, checkpoint
  identity and generation disambiguate them. Labels are bounded sanitized text; they confer no retention or recovery
  guarantee and any maintenance impact must disclose affected markers.'
- Action filters classify structured receipt command/action facts and explicitly retain unknown/external operations
  as such. Time filters identify their time basis and bounds; an unknown timestamp is not silently assigned now.
  Active filters, omitted/partial records, stable pagination and clear-filter state remain visible.
- Descriptions are derived from already authorized secret-free receipt data and exact command/operation correlation.
  External/unmatched operations retain native descriptions with an unknown correlation indicator; display text cannot
  become idempotency, authorization or operation identity.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future duplicate-name, missing checkpoint, metadata-race, external operation, unknown-time and filtered-pagination
  fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: named_checkpoints_and_receipt_based_history_metadata
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d002
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d005
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d006
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add named markers on existing checkpoints
- Add simple action and time filters
- Add structured descriptions from existing receipts
```

### JJI-012 - Verified Group Undo Redo And Selected Operation Reversal

```yaml
plan_unit_id: JJI-012
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Group display and provide verified group undo; add recent actions and supported redo; add a separately
  labeled reverse-selected-operation action. Group undo, sequential undo/redo, reversing one selected operation,
  restoring an old operation view, and backing out a source change remain different semantics and cannot share an
  ambiguous recovery label.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-005
- JJI-003
- SCS-018
unblocks: []
acceptance_criteria:
- A group records an ordered exact set of native operations and their receipts under the originating ObservableWork,
  including failure/partial completion and before/after boundaries. Group display never promises native atomicity.
  External/interleaved operations, missing ancestry or incomplete effects prevent group undo until a qualified exact
  recoverability preview proves what is reversed and what later work remains.
- Group undo stops after a failed or unknown subeffect, preserves every completed reversal receipt and remaining
  operation, and requires reconciliation/new preview rather than replaying the whole group. A disconnected or mixed-operation
  group is not collapsed into restore-to-first-operation.
- Recent actions use bounded operation/receipt navigation. Redo requires exact supported native state and a qualified
  inverse/reapplication relationship, rejects divergent intervening work or changed operation head, and remains
  unavailable when lineage is missing or native semantics are unsupported.
- Reverse-selected-operation previews the exact selected operation against the current head, affected changes/bookmarks/workspaces
  and possible conflicts while preserving later work according to the qualified native semantics. Unsupported root/merge
  targets are rejected explicitly; selecting a root or multi-parent operation never guesses an inverse parent.
- All recovery applies recheck JJI-005/SCS-018 authorization, FileSafe external effects, confirmation, writer lease
  and expected operation; receipts prove actual before/after state and remaining conflicts, not merely process exit.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future group interleave, partial undo, branching redo invalidation, root/merge selected target, overlapping later
  edit, cancellation and restart fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: verified_group_undo_redo_and_selected_operation_reversal
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d003
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d004
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Group display and provide verified group undo
- Add recent actions and supported redo
- Add a separately labeled reverse-selected-operation action
```

### JJI-013 - Explicit History Storage Maintenance

```yaml
plan_unit_id: JJI-013
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Diagnose growth and offer explicit maintenance. Size, operation counts, known retained closure and
  scan completeness are diagnostic facts; they do not authorize an automatic retention policy, prune, snapshot suppression
  or shrinking history before backup.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-008
- JJI-005
- SCS-018
unblocks: []
acceptance_criteria:
- Diagnostics bind repository/layout, observed operation heads, measurement time and completeness; unknown/unreadable
  stores are unknown rather than zero bytes. Scans have cancellation and resource bounds.
- Before any maintenance write, show exact supported operation, targeted stores/operations, reachable and retained
  recovery scope, affected named markers, backup/capture barriers, expected reclaim estimate and its uncertainty.
  Missing proof of retained object/operation closure blocks maintenance.
- Acquire the existing JJ writer and JJI-008 GC/prune/rewrite fence coordinated with Backup. Active capture/restore
  verification or changed head/retention state invalidates the preview; never prune to make a backup fit or declare
  a remote clone adequate recovery.
- Apply requires separately explicit authorization, destructive target confirmation and FileSafe scope. Cancellation,
  partial cleanup and unknown effect retain receipts and remeasurement/reconciliation before further maintenance.
  No scheduled or implicit maintenance is introduced.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future scan truncation, marker-target retention, shared-store GC race, backup barrier, cancellation and reclaim-estimate
  fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: explicit_history_storage_maintenance
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d007
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Diagnose growth and offer explicit maintenance
```

### JJI-014 - Explicit Workspace Adoption Repair And Visibility

```yaml
plan_unit_id: JJI-014
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add an explicit adoption and repair flow and hide/unhide for inactive workspaces. Adoption verifies
  existing native workspace/repository identities before registration or repair; hiding changes only PM visibility
  and never deletes, abandons, unregisters or releases an active workspace.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- JJI-004
- JJI-006
- SCS-018
unblocks: []
acceptance_criteria:
- Discovery records native workspace ID, backing repository/store mapping, Source Location/Host/Environment and
  topology. Existing foreign paths, missing paths, aliases, moved workspaces, duplicate native IDs, colocation and
  stale snapshot state are explicit findings; a path alone cannot prove adoption.
- Adoption preview separates PM registration from each native repair, before/after mapping and any file/config effects.
  A qualified version-specific repair consumes exact leases, Permissions/FileSafe, expected operations and confirmation;
  identity collision or unsafe configuration blocks rather than renaming, synchronizing or importing automatically.
- After apply, prove native identity, mapping, snapshot, operation and single mutation authority. Partial registration/repair
  is receipted as partial/recovery_required and cannot silently become ready. Open/create/switch/remove are not
  aliases for unadmitted adoption.
- 'Design default grounded in SCS-002 and JJI-002: visibility metadata keys repository plus stable workspace identity
  in the existing PM workspace projection. Hide/unhide is idempotent metadata state, requires owner authorization,
  and remains separate from native repository mutation.'
- Inactive means no active selection or admitted work/lease relying on it; active/busy hide requests explain the
  blocker. Hidden workspaces stay discoverable through an explicit hidden-items view, survive refresh without path-based
  conflation and unhide only the same identity; a missing/deleted workspace remains missing.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future moved path, duplicate ID, unsafe config, partial adoption, colocation race, hide-active and refresh/unhide
  fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: explicit_workspace_adoption_repair_and_visibility
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d008
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d009
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add an explicit adoption and repair flow
- Add hide and unhide
```

### JJI-015 - Managed Rewrite Preview And Apply Lifecycle

```yaml
plan_unit_id: JJI-015
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add an explicitly managed rewrite preview and apply workflow. A native unpublished rewrite can write
  objects and is not a read-only dry run. Preview creation, inspection, application and disposal form a fenced owner
  lifecycle separate from ordinary UI effect previews and from Backup alignment or restore.
gui_related: false
gui_classification_reason: The unit defines owner service, identity, authorization, or native effect semantics.
depends_on:
- JJI-002
- JJI-003
- JJI-004
- JJI-005
- SCS-018
unblocks: []
acceptance_criteria:
- Preview creation captures the exact source operation/view, immutable input revisions, workspace snapshot, topology,
  adapter/profile/configuration and intended semantic rewrite in a durable proposal record before effects. Acquire
  scoped writer/Permissions/FileSafe authority for storage writes; no admitted read command can launch it.
- Isolation proves the active operation heads and working copy remain unchanged, prevents unapproved network, hooks,
  credential helpers or other external effects, and identifies owned temporary objects/artifacts and GC lifetime.
  If a native feature cannot prove this qualified isolation, capability stays unavailable.
- Inspection returns bounded typed graph/content/conflict differences referencing the proposal and source fence.
  Preview receipts distinguish created objects from published repository view changes and show incomplete/unknown
  state; preview success is not application success.
- Apply is a separate confirmed admitted mutation using the same proposal and revalidated current input/head/workspace/capability/configuration.
  Any mismatch invalidates apply and requires recomputation; do not promote a stale preview by merging/rebasing
  implicitly.
- Dispose/cancel/restart use recorded proposal custody and effect reconciliation; retain cleanup_required or effect_unknown
  when deletion/publication cannot be proven. Cleanup cannot delete source-retained objects, cross a capture/GC
  fence, or undo applied work. No auto-apply after restart or user navigation.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future preview-write authorization, isolation/external-effect negatives, concurrent-head change, GC race, crash
  before/after publish and cleanup-custody fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: managed_rewrite_preview_and_apply_lifecycle
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d043
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add an explicitly managed rewrite preview and apply workflow
```

### JJI-016 - Qualified Native Change Editing Semantics

```yaml
plan_unit_id: JJI-016
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add guided convergence when supported, a duplicate action, a merge action, absorption with preview
  and a back-out action. Each action needs its own explicit admitted semantic meaning and exact native qualification;
  existing change.new, squash, rebase or restore requests do not automatically admit the extra behavior.
gui_related: false
gui_classification_reason: The unit defines owner service, identity, authorization, or native effect semantics.
depends_on:
- JJI-002
- JJI-003
- JJI-005
- SCS-018
unblocks: []
acceptance_criteria:
- Convergence selects exact divergent immutable commits of one stable change ID and shows every selected version,
  ancestry, resulting identity and conflicts. Ambiguous heuristic choices require explicit selection; unsupported
  semantics are unavailable and no arbitrary version wins.
- Duplicate binds exact source immutable commit and destination parents, previews descendant behavior and conflicts,
  and proves a new independent change ID in its result; no retained shared identity or silent descendant rewrite
  is allowed.
- Merge binds the exact ordered selected parent set and previews the resulting multi-parent change, parent/ancestor
  redundancy and conflicts. Duplicate, missing or invalid parents and forbidden cycles are rejected under qualified
  native rules; no Git merge alias is introduced.
- Absorption captures the exact dirty snapshot and candidate earlier immutable changes, previews every hunk-to-destination
  assignment and rewritten descendant set, and leaves ambiguous/unassigned edits explicit and unabsorbed unless
  separately resolved. Apply cannot recompute a different allocation after approval.
- Back-out creates a new change reversing the selected source patch at explicit destination parent(s), retaining
  intervening history. Its preview names the source commit, patch parent/baseline and conflict consequences; unsupported
  merge-source ambiguity is rejected rather than guessing a parent. It is not operation undo, selected-operation
  reversal or old-view restore.
- All actions preview affected changes, bookmarks, descendants and working-copy effects; recheck exact operation/snapshot,
  writer, capability, Permissions/FileSafe and idempotency; preserve conflict deltas, partial effects and before/after
  identities in receipts. Published/protected histories remain subject to existing policy.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future divergence, independent duplicate identity, redundant/merge parents, ambiguous absorption, changed dirty
  snapshot, back-out overlap and protected rewrite fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: qualified_native_change_editing_semantics
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d010
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d011
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d012
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d013
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d014
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add guided convergence when supported
- Add a duplicate action
- Add a merge action
- Add absorption with preview
- Add a back-out action
```

### JJI-017 - Version Comparison And Focused Change Evolution

```yaml
plan_unit_id: JJI-017
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add a version-to-version comparison and a focused evolution view. Version comparison identifies
  both immutable versions of the selected stable change and their parent-normalization basis; evolution follows
  bounded native predecessor relationships while keeping source history distinct from operation history and Backup
  history.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- SCS-017
- SCS-018
unblocks: []
acceptance_criteria:
- The comparison result binds repository, stable change ID, exact old/new immutable commits, operation visibility,
  each parent/base and the qualified normalization algorithm/profile. A normalized patch comparison is labeled separately
  from ordinary tree-to-tree diff and exposes unsupported merge/missing-parent cases instead of fabricating a baseline.
- Evolution pages bind exact selected version and projection generation, preserve divergence/abandonment and predecessor
  provenance, and disclose missing or pruned ancestors, truncation and stale observations. Traversal never substitutes
  current change resolution for an explicitly selected historical commit.
- Comparison and evolution are read projections with bounded pagination/cancellation and no hidden snapshot or rewrite.
  Selecting an old version does not restore/edit it. Native rewrite lineage is evidence of relation, not evidence
  that review approval remains valid.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future rebased-parent normalization, multi-parent ambiguity, divergent versions, missing predecessor and stale-page
  fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: version_comparison_and_focused_change_evolution
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d015
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d016
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add a version-to-version comparison
- Add a focused evolution view
```

### JJI-018 - Exact Hunk Selection And Graph Rewrite Intent

```yaml
plan_unit_id: JJI-018
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Add a structured hunk selection interface and previewed drag actions with keyboard equivalents.
  GUI gestures and internal agent requests resolve to the same exact admitted native editing semantics and server-side
  policy, with no new external scripting service or content-hash authority.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- JJI-003
- SCS-018
- SCS-017
unblocks: []
acceptance_criteria:
- Listing hunks binds repository/workspace, operation, immutable source/destination commits, dirty snapshot, exact
  file identity/path, file mode/type, byte spans and disambiguating occurrence context to an immutable selection
  result. Content hashes are integrity checks only; duplicate identical hunks never select each other.
- Partial/truncated listing cannot imply all hunks were inspected or authorize undisclosed hunks. Binary/symlink/mode-only/rename
  and malformed or unsupported text cases expose explicit per-type capability; unsupported selection is rejected
  rather than converted to whole-file mutation.
- Apply names exact listed selection IDs and intended existing split/squash/edit semantics, destination and expected
  revisions; changed bytes, generation, operation, duplicates, out-of-range selections or lost file identity invalidate
  it. Receipts list selected and actually affected identities and unchanged remainder.
- Drag and keyboard both resolve exact selected changes and target into a reviewable rebase/reorder intent with
  explicit move-versus-insert semantics, selected descendants, resulting parent graph and conflicts. Mixed or non-contiguous
  selection is admitted only when the exact native interpretation is qualified; cycles and ambiguous drop targets
  are rejected.
- Graph autoscroll/pagination/focus changes do not retarget frozen selections. Effect preview and apply use SCS-018
  fences and existing owner actions; if semantic payload requires a typed extension, the gesture remains unavailable
  until admitted. No direct subprocess, fake staging area or hidden Git operation is introduced.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future duplicate hunk, truncated list, invalid byte span, binary/mode/rename selection, multi-select insert-rebase,
  descendant/cycle and drag-keyboard parity fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: exact_hunk_selection_and_graph_rewrite_intent
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d019
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d031
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add a structured hunk selection interface
- Add previewed drag actions and keyboard equivalents
```

### JJI-019 - Conditional Conflict Publication And Bookmark Resolution

```yaml
plan_unit_id: JJI-019
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: Block by default; add an advanced path only for qualified compatible targets. Add a guided picker
  only if it clarifies rather than hides the target states. These exact DL-043 conditions govern unresolved-conflict
  publication and conflicted-bookmark target selection respectively; neither conditional acceptance is a blanket
  force-push or conflict-clearing capability.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-002
- JJI-004
- JJI-005
- SCS-015
- SCS-016
- SCS-018
- FGI-003
unblocks: []
acceptance_criteria:
- Conflict publication is blocked by default. The advanced path requires exact native adapter/version qualification
  and separately qualified target/transport/provider consumer compatibility for the actual conflicted representation,
  fresh capability and permission evidence, explicit target-bound advanced confirmation and normal protected-ref/remote
  expected-head checks.
- Preview names every target, immutable conflicted revision, conflict identity/type and downstream limitation. An
  unsupported or unknown consumer/target, changed conflict state, stale remote binding or head, or missing compatible-target
  proof blocks dispatch. Per-target fan-out is explicit and receipted; authorization for one target never widens
  another.
- Publishing success does not resolve local conflicts, certify Git-only readability or create a review. Unknown
  remote effects follow SCS-016 reconciliation with no blind retry; no import/export bypass, ordinary Git fallback
  or custom hook is admitted.
- The bookmark picker displays all competing added/removed/local/remote targets with full immutable revision references,
  remote/tracking identity and observed currentness, including unknown or deleted targets. It previews the exact
  existing admitted bookmark action and before/after target set; a single friendly label cannot conceal competing
  states.
- No remote fetch/push, tracking change or deletion is implicit in choosing a local target. If current admitted
  move/track semantics cannot represent the needed resolution, the picker blocks pending a typed extension. Changed
  target sets or observation generation invalidate selection and demand a fresh preview.
- Acceptance validation must demonstrate that the picker clarifies all target states; otherwise it remains unavailable
  and existing truthful details/actions remain the route.
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future default-block, incompatible/unknown consumer, fan-out partial effect, stale remote head, add/remove bookmark
  conflict and local-versus-remote picker fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: conditional_conflict_publication_and_bookmark_resolution
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d027
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d028
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Block by default; add an advanced path only for qualified compatible targets.
- Add a guided picker only if it clarifies rather than hides the target states.
```

### JJI-020 - History Annotation And Recovery Retention Boundary

```yaml
plan_unit_id: JJI-020
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: D5 history conveniences consume retained native operation/object truth. Named markers, recent actions,
  group metadata and historical browsing references do not pin native objects implicitly, promise permanent recoverability
  or replace Backup closure. Every recovery offer proves that its exact target and required object lineage are still
  available.
gui_related: true
gui_classification_reason: The unit defines user-visible history, selection, comparison, or availability behavior.
depends_on:
- JJI-008
- JJI-011
- JJI-012
- JJI-013
- JJI-010
- SCS-008
unblocks: []
acceptance_criteria:
- An absent/pruned target, lost group member, incomplete historical view or changed retention envelope is an explicit
  unavailable/partial/stale result and preserves the original reference for diagnosis; no target is rebound by display
  name, path or nearest/newest operation.
- Explicit maintenance preview discloses which marker, group, redo or historical-browse references would lose recovery
  coverage and respects JJI-008 capture and GC fencing. No D5 annotation introduces automatic retention, pruning
  or extra backup content policy.
- 'Historical reading and recovery remain separate: a visible label or browsable subset is not proof that undo,
  restore, group reversal or redo can succeed. Native recovery qualification and current SCS-018 authorization are
  required independently.'
- Planning acceptance does not admit a command, schema variant, native handler, persisted event, supported version,
  or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
- future retained-label/missing-object, partial group closure and maintenance-versus-browse fixtures
- future exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: history_annotation_and_recovery_retention_boundary
reasoning_tier: high
context_scope: jujutsu_d5_owner_planning
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: accepted_planning_pending_typed_admission
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d002
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d003
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d004
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d007
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d042
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d044
- Plans/Decision_Log.md:DL-043
negative_constraints:
- Do not claim runtime, security, visual, or readiness proof from this planning acceptance.
owner_hints:
- Plans/Jujutsu_Integration.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
preserved_exact_tokens:
- Add named markers on existing checkpoints
- Group display and provide verified group undo
- Add recent actions and supported redo
- Diagnose growth and offer explicit maintenance
- Add a separately labeled reverse-selected-operation action
- Add a clearly labeled earlier-state browsing mode
```

## DL-051 Accepted New-Repository Object Format Choice - 2026-09-16

This addendum compiles the DL-051 answer as accepted planning requirements for the Jujutsu-native half of the object-format choice: the typed extension that carries the chosen format, and the owner-owned evidence that decides which formats may be offered. It admits no command, request meaning, handler, event, certified engine version or runtime capability, and the existing Jujutsu request enum remains exactly 31 commands; SCS-018 admission requirements apply. The exact engine, command-line and repository-format qualification requirement is a prerequisite owned by JJI-006, SCS-004 and SCS-015 and is referenced, not restated. Nothing here changes a default object format, authorizes cross-format migration, or claims universal SHA-256 support.

ContractRef: ContractName:Plans/Decision_Log.md, ContractName:Plans/Source_Control_System.md, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Contracts_V0.md

### JJI-021 - Typed New Repository Object Format Extension

```yaml
plan_unit_id: JJI-021
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  The object format a new Jujutsu repository is created with travels in one typed extension of the existing
  new-repository setup request, `pm.source_control.new_repository_object_format_selection.v1`. The format is an exact
  enumerated value carried in that record; it is never read back from a display string, a label, a menu caption, an
  abbreviated identifier or the engine default. The extension binds the setup session and the exact Execution Host and
  Execution Environment, names the evidence profiles it was offered from, and distinguishes a repository being created
  from one that already exists. Confirming requires an acknowledged permanence statement, because the format cannot be
  changed afterwards; cancelling records no format. The extension is an owner contract only: it admits no new Jujutsu
  command, keeps the request enum at exactly 31 commands, and adds no handler, event or runtime capability.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: false
gui_classification_reason: The unit defines the typed request extension and its identity and lifecycle rules; the visible control belongs to SCS-022.
depends_on: [JJI-001, JJI-002, JJI-006, SCS-004, SCS-018, JJI-022, DL-051]
unblocks: [SCS-022]
acceptance_criteria:
  - The chosen format is an exact enumerated value in the typed record and is never inferred from a display path, label, caption, abbreviated identifier or engine default.
  - The record binds the setup session identity and the exact Execution Host and Execution Environment, and names at least one offered profile reference whenever a choice is confirmed.
  - A confirmed record requires `repository_disposition=new_repository`, a non-null chosen format and `permanence_acknowledged=true`; a cancelled record requires a null chosen format and no acknowledgement.
  - A repository that already exists carries a discovered format or an explicit null and never a chosen one; a repository being created carries no discovered format.
  - Both `default_object_format_changed` and `cross_format_migration_requested` are false by construction, and `runtime_evidence_claimed` is false.
  - The Jujutsu request enum remains exactly 31 commands, and this extension admits no command, handler, event, supported version or runtime capability; SCS-018 admission requirements apply.
validation_surfaces:
  - Plans/source_control_contracts.schema.json#/$defs/new_repository_object_format_selection
  - Plans/source_control_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
  - future setup, cancellation and exact-version positive and negative fixtures; static prose is not runtime proof
risk_class: object_format_inferred_rather_than_requested
reasoning_tier: high
context_scope: new_repository_object_format_selection
implementation_surfaces:
  - Plans/Jujutsu_Integration.md
  - Plans/source_control_contracts.schema.json
  - Plans/source_control_contract_fixtures.json
  - future qualified owner adapter and typed contract extensions
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-051
- source_ref:pldg-20260916-002-jujutsu-object-format-picker:atom-object-format-typed-request-110
- reports/jujutsu-research-2026-09-11/continuation3/final/comparison.json:c3006253a5c68074109312747feb67130fb6e12d4f82c66132b268487156370b
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [object format, sha1, sha256, use_jujutsu_here, new_repository, existing_repository, permanence_acknowledged]
negative_constraints:
  - Do not infer the object format from a display string, label, caption, abbreviated identifier or engine default.
  - Do not add a Jujutsu command, handler, event or request meaning for this extension, and do not grow the 31-command enum.
  - Do not record a format from a cancelled setup, and do not confirm one without the acknowledged permanence copy.
  - Do not change a default object format or request cross-format migration through this record.
owner_hints:
  - Plans/Jujutsu_Integration.md
  - Plans/Source_Control_System.md
  - Plans/Contracts_V0.md
```

### JJI-022 - Certified Object Format Profiles And Owner Owned Format Evidence

```yaml
plan_unit_id: JJI-022
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: >-
  Whether a repository object format may be offered is decided by owner-owned evidence held in one place,
  `pm.source_control.repository_object_format_profile.v1`, not restated per surface. One profile covers one format on
  one exact Execution Host and Execution Environment and carries four independent support states, for the engine, the
  library, the transport and the hosting provider, each either supported with the evidence that says so, unsupported,
  or unknown. A format is selectable only when a current capability catalog certifies all four as supported with named
  evidence; otherwise it is disabled and carries the reason. Unknown is never promoted to supported or demoted to
  unsupported, a stale or unavailable catalog cannot certify anything, and every profile states that the format is
  permanent once the repository is created. The profile certifies no engine version and promises no universal SHA-256
  support; it reports what current evidence shows.
  JJI-023 supplies New Project source inspection and content-limit consumption without changing the existing 31 Jujutsu command IDs, native revision semantics or colocation writer fence. P4 keeps object-format selection and permanence acknowledgement solely in Settings; setup carries the verified profile/selection or discovered format. Unsupported import/export cannot become a direct Git fallback or inferred runtime support.
gui_related: false
gui_classification_reason: The unit defines owner evidence and certification semantics; the disabled control and its reason text belong to SCS-022.
depends_on: [JJI-006, SCS-004, SCS-015, SCS-018, DL-051]
unblocks: [JJI-021, SCS-022]
acceptance_criteria:
  - One profile covers exactly one object format on one exact Execution Host and Execution Environment, and names its certification catalog and official source.
  - Engine, library, transport and provider support are four independent states of supported, unsupported or unknown, and a supported state names the evidence that certifies it.
  - A selectable profile requires a `current` catalog and all four states supported with named evidence, and carries no disabled reason; a profile that is not selectable carries a non-empty reason code.
  - Unknown is never reported as supported or unsupported, and a stale or unavailable catalog certifies nothing.
  - Every profile states that the object format is permanent once the repository is created.
  - The profile is read from its one owner rather than restated on the setup surface, and the exact engine, command-line and repository-format qualification requirement stays with JJI-006, SCS-004 and SCS-015.
  - No engine version is certified, no universal SHA-256 support is promised, and no command, handler, event or runtime capability is admitted; SCS-018 admission requirements apply.
validation_surfaces:
  - Plans/source_control_contracts.schema.json#/$defs/repository_object_format_profile
  - Plans/source_control_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
  - future exact-host, catalog-currentness and per-format capability matrices; static prose is not runtime proof
risk_class: object_format_offered_without_certified_capability_evidence
reasoning_tier: high
context_scope: new_repository_object_format_selection
implementation_surfaces:
  - Plans/Jujutsu_Integration.md
  - Plans/source_control_contracts.schema.json
  - Plans/source_control_contract_fixtures.json
  - future signed compatibility catalog and qualified owner adapter
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-051
- source_ref:pldg-20260916-002-jujutsu-object-format-picker:atom-object-format-certified-profiles-110
- reports/jujutsu-research-2026-09-11/continuation3/final/comparison.json:c3006253a5c68074109312747feb67130fb6e12d4f82c66132b268487156370b
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [object format, supported, unsupported, unknown, sha1, sha256, permanent_once_created]
negative_constraints:
  - Do not treat unknown capability evidence as supported or as unsupported.
  - Do not certify a format from a stale or unavailable capability catalog.
  - Do not restate format evidence on the setup surface instead of reading the owner profile.
  - Do not claim that SHA-256 is universally supported by engines, libraries, transports or providers.
  - Do not certify an engine version from this profile; that stays with the exact-environment qualification owner.
owner_hints:
  - Plans/Jujutsu_Integration.md
  - Plans/Source_Control_System.md
  - Plans/Shared_Integration_Runtime.md
```


## Projects refresh accepted owner addendum (2026-11-03)

### JJI-023 - Inspected content limits and Settings-only object format

```yaml
plan_unit_id: JJI-023
unit_type: integration_contract
status: accepted
owner_doc: Plans/Jujutsu_Integration.md
canonical_text: |-
  Jujutsu remains an equal first-class history backend and uses Git transport to offered services only where the exact adapter/environment capability is admitted. Product setup explicitly discloses that Jujutsu does not handle Git submodules or Git LFS and does not execute Git hooks. SCS-025 read-only inspection reports their presence on every route. For new/no-history content those findings may suggest Git, with the reason and a visible user choice; an existing verified .jj source remains JJ-authoritative and is never silently converted, copied as complete support or routed through direct Git mutations. Unsupported content/history operations stay unavailable with a typed reason and explicit supported alternative; preserving files or backup closure does not promise JJ feature support.

  P4 makes Settings the only repository object-format selection and permanence-acknowledgement surface. New Project and Onboarding show the observed existing format or carry the exact owner-resolved new-repository selection/profile through pm.source_control.new_repository_object_format_selection.v1; they offer no second picker. Existing repositories show unknown if not discovered and are never initialized again. Per-Host/Environment format profiles, current capability evidence, four support axes and cancelled-choice rules remain JJI-021/022 and SCS-022.

  The 31 cmd.jujutsu.* identities, distinct JJ clone, change/bookmark semantics, same writer lease and before/after operation IDs remain. SCS-025 remote.add delegates only to a specifically admitted JJ config adapter and creates no new Jujutsu command or network effect. In colocated 0.44.0 import/export remains effective false absent exact live certification; no service choice, copy, restore or fork can override that fence or claim native support from the product decision. Backup still captures actual retained closure and tests isolated recoverability, without executing hooks or activating restored credentials.

  Ordinary Git/Jujutsu publication consumes PS-146/Y1 and the PS-147 BuildGrant through PS-148, with truthful authority_kind=mode or grant evidence rather than a fabricated human approval. Requested YOLO push/publish and needed repository creation add no generic confirmation; exact destination/heads/lease, capability, FileSafe, protected auth/trust and outcome_unknown reconciliation remain. Destructive/recovery actions keep their separate retained guards.

  A Git-format remote does not select local Git authority by itself. Choosing the distinct Jujutsu clone remains valid for an admitted Git-transport source; existing local checkout authority and content limits are inspected separately from remote storage format.

  Existing-Project chat conversion consumes ACD-510/511 and SCS-025 inspection, defaulting to a separate admitted Jujutsu change/bookmark plus the chosen folder. Direct main landing is Advanced only and retains actual backend/branch policy. The move neither grafts source history nor overwrites unsaved destination buffers, and missing native support remains typed unavailable. The same current destination/revision/permission/Stop preview governs dispatch; Git transport format does not change JJ authority.
gui_related: true
gui_classification_reason: Defines visible setup, choice, status, recovery or exact return behavior.
depends_on:
- JJI-003
- JJI-004
- JJI-006
- JJI-008
- JJI-021
- JJI-022
- SCS-025
unblocks: []
acceptance_criteria:
- Inspection-led new-source Git suggestion is explained, but existing JJ history never changes authority silently.
- New Project has no object-format picker; exact Settings selection/discovery and permanence evidence travel intact.
- JJ reads do not make hidden snapshots; absent config/import-export capability refuses without Git fallback.
- Backup closure retention never becomes a JJ submodule/LFS/hooks runtime claim.
- >-
  A conversion into existing JJ history selects the admitted change/bookmark and chosen folder, blocks unsaved/history-graft conflicts and never substitutes direct Git or main.
validation_surfaces:
- Plans/jujutsu_integration_contracts.schema.json
- scripts/pm-projects-refresh-contracts.py
risk_class: identity_authority_or_false_completion
reasoning_tier: high
context_scope: projects_refresh_jji_023
implementation_surfaces:
- Plans/Jujutsu_Integration.md
- future existing owner handlers; handler_unavailable until native evidence
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- '/mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#P4; R3 §5.3; BUILD-SPEC §18.1 #7'
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-e
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/BUILD-SPEC-split-v2.md#18-and-21
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-E01'
preserved_exact_tokens:
- Git submodules
- Git LFS
- Git hooks
- .jj
- Settings
- P4
- pm.source_control.new_repository_object_format_selection.v1
- remote.add
- 0.44.0
- effective false
negative_constraints:
- Do not execute Git hooks, promise JJ LFS/submodule operation or silently replace existing JJ history.
- Do not add setup format choice/acknowledgement or infer format from an engine default.
- Do not convert a disabled JJ capability into direct Git mutation.
owner_hints:
- Plans/Jujutsu_Integration.md
compatibility_only_notes:
- Existing exact historical Project requests/results/receipts remain readable under their original version; no in-place
  reinterpretation.
stale_retired_dispositions:
- Earlier pending decision labels are superseded by the approved packet; native implementation and governance certification
  remain unproved.
```

ContractRef: ContractName:Plans/Jujutsu_Integration.md#JJI-023, ContractName:Plans/Plan_Document_System.md#PDS-003

## Addendum — Managed planning paths on the Jujutsu writer route (2026-12-02)

The inspected Jujutsu-authoritative backend consumes the managed path set in W-096. Jujutsu owns keeping those paths out of Puppet Master snapshots and publication on its admitted native writer route, using the current JJI-002 workspace, operation and immutable revision fence. Verify exclusion of already tracked changes and of changes carried by the outgoing range. An inherited unchanged path can pass publication. If the native route cannot enforce the exclusion, disclose its unavailability and refuse before the snapshot or publication effect. Inspection stays read-only under JJI-023. Colocation retains JJI-004's single-writer fence and separately certified compatibility preflight and reconciliation. Neither a Git-format remote nor a colocated Git index authorizes a Git fallback.

ContractRef: ContractName:Plans/Jujutsu_Integration.md#JJI-002, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/Jujutsu_Integration.md#JJI-023, ContractName:Plans/WorktreeGitImprovement.md#W-096
