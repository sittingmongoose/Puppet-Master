# Backup And Restore System

> **Compliance:** This document follows `Plans/DRY_Rules.md`, uses the PlanUnit contract in `Plans/Plan_Document_System.md`, consumes retained owner contracts by reference, and names Puppet Master only.
> **PlanProfile:** New Plan Authoring Profile
> **Authority:** Sole canonical product owner for Project Backup, Full Server Backup, independent backup repositories and multi-destination attempts, backup destinations and policies, portable backup manifests, repository encryption and RecoverySet/Recovery Kit custody orchestration, verification and test restore, portable-secret envelope orchestration, restore preview and modes, browse/retrieve delivery, restore identity/source/credential resolution, recovery-point receipt projection, retention decisions, backup/restore commands, and backup/restore readiness. Storage retains physical persistence and internal recovery mechanics; Settings transfer, Project Move, Duplicate With History, update safe points, authentication/credentials, and security policy retain their named owners.

## 0. Scope

Puppet Master has four distinct products that must never collapse into one export/import flow:

1. Storage-owned internal recovery snapshots and recovery points for crash, migration, pre-copy, pre-update, and pre-restore safety;
2. Settings-owned one-time Project Settings copy/transfer;
3. portable verified Project Backup for one Project Vault plus selected adjacent source state; and
4. portable verified Full Server Backup for the Server Catalog, selected/all Project Vaults, and selected Server-global state.

Project Move and Duplicate Project With History are also distinct user semantics even where they reuse manifest, hashing, encryption, staging, transfer, import, verification, or recovery primitives.

Backup/Restore owns portable product orchestration and receipts, not storage-engine internals. Storage physically separates `recovery/`, `restore-points/`, and `backups/`, performs atomic persistence and internal recovery, and exposes recovery evidence. Project Sync and Backbone owns Project Move authority transfer. Security and credential owners decide whether a secret/profile adapter is portable and authorize access. Backup owns the separate encrypted container and its manifest, never ordinary secret custody.

Accepted scope does not imply executable readiness. Until exact central commands, Event Authority admissions, storage families, sole handlers, production wiring, and runtime evidence exist, affected actions remain disabled with an exact missing-contract reason.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Settings_System.md, ContractName:Plans/Project_Sync_and_Backbone.md, ContractName:Plans/Server_System.md

## 1. Ownership And Consumers

### 1.1 Owned here

`Plans/Backup_Restore_System.md` owns:

- the product separation and user semantics for Project Backup and Full Server Backup versus internal recovery, Settings transfer, Project Move, and Duplicate With History;
- `BackupDestination`, `DestinationFamilyProfile`, `BackupRepositoryBinding`, `BackupPolicy`, `BackupRun`, `BackupDestinationAttempt`, `BackupManifest`, `BackupRetentionDecision`, `BackupScheduleOccurrence`, `RetentionPreview`, `RestoreRun`, `RestorePreview`, `BackupBrowseOperation`, `RecoverySetPublicRecord`, `RecoveryKitDeliverySession`, `PortableSecretEnvelope`, and the legacy-compatible `RecoveryKeyRecord` product contracts;
- required receipts `BackupReceipt`, `BackupVerificationReceipt`, `RestorePreviewReceipt`, `RestoreReceipt`, and `RecoveryPointReceipt`;
- canonical inclusion/exclusion classifications, consistency boundaries, source-code inclusion modes, incremental/parent relationships, version/compatibility metadata, relative path/size/hash evidence, and destination capability requirements;
- backup and restore state machines, safe-point/quiesce rules, phase journals, crash convergence, cancellation, retry, quarantine, rollback, verification, test restore, browse/verify-only, and derived-state rebuild;
- restore modes and identity/source/credential readiness resolution, including the exact post-restore classifications `Ready`, `Download/Verify Required`, `External Reattachment Required`, and `Sign-in Required`;
- opt-in portable-secret envelope orchestration, selected-subject manifest, security-profile reference, recovery-key record, adapter portability evidence, redaction, and restore authorization boundary; and
- backup/restore commands, Event Authority candidates, compact UI/Settings projections, history/details, disabled reasons, and acceptance evidence.

### 1.2 Retained owners

| Domain | Retained owner | Boundary consumed here |
|---|---|---|
| Physical persistence, seglog/redb/Tantivy, internal recovery, journals, atomic replacement, storage migration | `Plans/storage-plan.md` | Backup orchestrates portable products and consumes physical snapshot/restore primitives and receipts. |
| Project Settings transfer and ordinary setting semantics | `Plans/Settings_System.md` | Settings copy remains a configuration transaction, not a backup or Project byte transfer. |
| Project/Vault/app-content movement and Project Move one-writer cutover | `Plans/Project_Sync_and_Backbone.md` | Move may reuse portable primitives but keeps its own preflight, authority transfer, reconnection, and cutover receipt. |
| Server Catalog, Server/Client/trust records and classifications | `Plans/Server_System.md` | Full Server Backup consumes exact inclusion classes; it does not redefine identity or trust. |
| Runtime topology, resource admission, truthful work | `Plans/Shared_Integration_Runtime.md` | Backup/restore use exact topology and `ObservableWork`; they do not create a peer governor. |
| Permissions, FileSafe, credential/auth/profile portability and secret custody | Their named owner docs | Backup stores only selected encrypted envelope bytes or external refs after explicit owner authorization. |
| Release/update safe point and update rollback | `Plans/Release_Supply_Chain.md` and update owner | Backup can create pre-update evidence but does not own update activation. |
| Commands, Event Authority, Contracts, storage registry, UI catalog/wiring | Central owner docs | This owner defines domain semantics and schemas; central owners register producers and handlers. |
| Settings and shared GUI | `Plans/Settings_System.md`, `Plans/FinalGUISpec.md` | They render Backup & Restore manager/projections without owning backup behavior. |

### 1.3 Consumers

Settings, Product Onboarding, Doctor, Server System, Project cards, Project Move, Duplicate With History, update/migration safe-point consumers, permanent native/web Clients, command palette, natural-language routing, API/automation, Usage, and Runtime Artifacts consume this owner. Consumers must not create backup-private variants of destinations, policies, manifests, verification, retention, restore modes, receipts, readiness classifications, or secret envelopes.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Automated_Testing_System.md

## 2. Canonical PlanUnits

### BRS-001 - Backup And Restore Authority And Four-Product Separation

```yaml
plan_unit_id: BRS-001
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Plans/Backup_Restore_System.md is the sole product owner for Project Backup, Full Server Backup, destinations,
  policies, manifests, verification, test restore, portable-secret envelope orchestration, restore preview and modes,
  readiness, retention, and required backup/restore receipts. Internal recovery snapshots/recovery points, Settings
  transfer, Project Backup, and Full Server Backup remain four distinct products. Project Move and Duplicate With
  History also retain distinct semantics. Storage owns physical persistence and internal recovery; Settings owns
  transfer; Project Sync owns Move; credential/security owners retain secret portability and custody decisions.
  BRS-032 owns the shared New Project/onboarding destination and first-policy setup; BRS-033 owns archive schedule pause and app-workflow backup/restore lineage. These consumers neither create another backup engine nor merge Project Backup with Full Server Backup.
gui_related: true
gui_classification_reason: The product split determines visible manager destinations, actions, labels, previews, and recovery choices.
depends_on: [PDS-003, PDS-005, SRV-001, SSYS-007, PSB-001]
unblocks: [BRS-002, BRS-003, BRS-004, BRS-005, BRS-006, BRS-007, BRS-008, BRS-009, BRS-010]
acceptance_criteria:
  - Owner maps route Project Backup, Full Server Backup, destination/policy, portable restore, verification, and receipts here.
  - Internal recovery, Settings transfer, Move, Duplicate With History, update, credentials, storage, commands, events, and GUI remain referenced owners.
  - No user flow or schema collapses the four products.
validation_surfaces: [python3 scripts/pm-plan-index.py validate, python3 scripts/pm-plans-verify.py run-gates]
risk_class: backup_product_or_owner_collapse
reasoning_tier: high
context_scope: backup_restore_owner_routing
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json]
node_compile_hint: {mode: backup_restore_owner_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:chat:server-remote-backup-owner-adjudication-2026-08-31
- source_ref:normalized-register:server-first-2026-08-31:B01-B03
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [internal recovery snapshot, Settings transfer, Project backup, Full Server backup]
negative_constraints: [Do not collapse the four products., Do not re-own physical storage or Project Move., Do not treat accepted scope as runtime readiness.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Settings_System.md, Plans/Project_Sync_and_Backbone.md]
```

### BRS-002 - Project And Full Server Backup Boundaries

```yaml
plan_unit_id: BRS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Project Backup is a portable verified backup of one Project Vault and, for every newly created normal policy, its
  Project files plus complete recoverable Git/Jujutsu object and operation closure. Advanced PM-data-only and selected-
  source scopes disclose every omitted dependency and never claim complete source/JJ recovery. Existing policies keep
  their prior scope until a human accepts a current scope preview; migration never silently expands cloud upload, and
  old snapshots retain their historical reduced-coverage labels. Included source closure covers dirty tracked files,
  approved untracked files, required LFS/submodule/alternate/shared-store objects, linked workspaces, actual JJ operation
  heads/views, and durable editor-buffer records without manufacturing a commit or operation. Full Server Backup adds
  the Server Catalog, selected or all Project Vaults, global settings/templates, trust metadata under policy,
  backup/update configuration, Integration Catalog and Installation manifests, auth/profile metadata, Runtime/Cluster/
  Registry connection definitions, and external-secret references. Exact included and excluded families are manifest
  data; one Project failure never mutates unrelated Projects.
  Full Server Backup includes canonical application chats, scratch notebook, Goal/GoalRun, Crew/coordination, Assistant Plan/Deep Plan/PlanRun and scheduled-message/task/window/consent/occurrence/Stop custody admitted by their owners, with the same coherence, caps and holds as counterparts. Visible no-project chat folders are included by default but may be explicitly excluded with coverage disclosure. After conversion, Project Backup includes full destination-owned history and linked destination records; original records remain under their own retention.
  Full Server Backup includes settings-home Everywhere values/history and admitted home metadata. Project restore changes only Project own values and cannot replace Everywhere or the Settings home. Canonical BuildGrant/CreatedResourceManifest/Stop/revocation and action/recovery evidence join the admitted coherent Project backup graph; restored evidence is historical and grants no current authority.
gui_related: true
gui_classification_reason: Backup type, selected Projects/data, source inclusion, exclusions, and Project isolation are visible preview and details behavior.
depends_on: [BRS-001, SRV-002]
unblocks: [BRS-003, BRS-004, BRS-005, BRS-006]
acceptance_criteria:
  - Project Backup contains exactly one project_id and one Project Vault consistency boundary.
  - A new normal Project policy defaults to PM Project data plus Project files plus complete Git/JJ history; an existing policy requires an explicit scope-review receipt before any expansion.
  - Offline or mutating required sources produce waiting or partial capture truth, never a complete-source badge, while the prior complete backup remains selectable.
  - Full Server Backup names exact Catalog revision, selected/all Project IDs and Vault boundaries, and Server-global family selection.
  - Manifests exclude binaries, live runtime, rebuildable state, ordinary secret bytes, and raw OS credential-store bytes by default.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future one- and multi-Vault boundary tests]
risk_class: incomplete_or_overbroad_backup_boundary
reasoning_tier: high
context_scope: project_and_full_server_backup_boundaries
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, future backup planner]
node_compile_hint: {mode: backup_boundary_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:BKP-001
- source_ref:packet:2026-09-01:BKP-005-BKP-008
- source_ref:packet:2026-09-01:BKP-011-BKP-012
- source_ref:normalized-register:server-first-2026-08-31:B04-B07
- source_ref:packet:backbone_v5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [Project Backup, Full Server Backup, Server Catalog, selected Projects, all Projects, PM data + files + Git/JJ history, Waiting for source]
negative_constraints: [Do not include raw OS keychain bytes., Do not include live PTYs processes ports or browser processes., Do not let one Project backup mutate another Project., Do not silently expand an existing policy., Do not manufacture Git commits or JJ operations., Do not claim complete JJ recovery from a text log Git push mirror clone or Git bundle alone.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Server_System.md, Plans/storage-plan.md]
```

### BRS-003 - Default Secret Exclusion And Portable Secret Envelope

```yaml
plan_unit_id: BRS-003
unit_type: security_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Ordinary Project and Full Server backups exclude secret bytes and CLI-profile roots by default. Normal restore creates
  non-secret profile placeholders and a readiness checklist rather than claiming credentials were restored. Advanced
  opt-in portable-secret backup uses a separate encrypted and authenticated PortableSecretEnvelope with explicit
  provider/secret selection, RecoveryKeyRecord, security-profile and KDF/AEAD metadata references, selected-subject
  manifest, adapter portability evidence, authorization and recovery-key custody refs, and ciphertext integrity proof.
  Raw values never enter ordinary manifests, events, logs, command history, URLs, Chat, Usage, or projections. External
  secret references are preferred. CLI-owned, OS-keychain, workload, cookie, hardware- and machine-bound identities
  remain excluded unless their owner adapter proves portability and authorizes export and restore.
  S11 admits no key, token, CLI-profile or pairing transfer in Settings copies, Saved setups or Starters. Any separately opted-in Full Server PortableSecretEnvelope remains its own human-only feature and is never implied by P1/N15 or account reuse.
gui_related: true
gui_classification_reason: Opt-in warnings, selection, recovery-key handling, excluded/placeholder state, and post-restore sign-in requirements are visible.
depends_on: [BRS-002, SSYS-008]
unblocks: [BRS-004, BRS-006, BRS-007]
acceptance_criteria:
  - No secret bytes or CLI-profile roots appear without separate advanced opt-in and owner adapter authorization.
  - The portable envelope is independently encryptable/removable and cannot be confused with the ordinary manifest.
  - Restore without the envelope produces placeholders and exact readiness classification, never false Ready.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future secret-redaction and adapter-portability tests]
risk_class: backup_secret_exposure_or_false_credential_readiness
reasoning_tier: high
context_scope: portable_secret_envelope
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, future security adapter registry]
node_compile_hint: {mode: portable_secret_envelope_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:normalized-register:server-first-2026-08-31:B07-B09
- source_ref:packet:backbone_v5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [PortableSecretEnvelope, RecoveryKeyRecord, KDF, AEAD, Sign-in Required]
negative_constraints: [Do not include secrets by default., Do not export unapproved CLI profiles or raw keychain bytes., Do not expose secret material in ordinary evidence surfaces.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Permissions_System.md, Plans/FileSafe.md, Plans/Multi-Account.md]
```

### BRS-004 - Destination, Policy, Manifest, Retention, And Verification

```yaml
plan_unit_id: BRS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  A BackupDestination identifies one admitted destination-family profile, non-secret locator, owning Server, auth/profile
  references, repository discovery/currentness, and evidenced capabilities. Each Project has an independently recoverable
  BackupRepositoryBinding; Full Server Backup uses a separate Catalog repository/set. Sharing a destination, credential,
  bucket, account, or RecoverySet does not merge repository authority, writer locks, retention, corruption fate, or
  recovery identity. BackupPolicy binds Project or Server scope, manual/automatic mode, an ordered non-empty list of
  repository/destination bindings, selected families, source inclusion, portable-secret option, schedule, retention,
  verification, and expected revision. One BackupRun records independent per-destination attempts; a failed destination
  cannot erase or turn successful copies green. BackupManifest records backup ID/type/time, Server and Project identities, app/storage/
  protocol versions and compatibility range, consistency boundaries, included/excluded families, relative object paths,
  sizes and hashes, encryption/security metadata refs, source Host/Environment, source-code inclusion mode, verification,
  and parent/incremental relationship. Retention is a durable decision with protected/held generations never deleted.
  BRS-032 extends only cmd.backup.policy.update with first-policy create-if-absent under absent-key CAS, exact Server/Project scope, destination/currentness and idempotency. Existing policy updates still compare the current revision; destination or policy acceptance alone is not a complete verified backup. The other 41 commands use v2 with the fields of v1.
gui_related: true
gui_classification_reason: Destination, policy, schedule/retention, selected data, storage use, verification, protection, and history are visible manager behavior.
depends_on: [BRS-002, BRS-003]
unblocks: [BRS-005, BRS-006, BRS-007, BRS-008]
acceptance_criteria:
  - Destination test verifies declared capabilities and write/read/delete or protection behavior without destructive guessing.
  - Each Project repository and the separate Catalog repository can be unlocked, verified, quarantined, retained, pruned, and restored without coupling an unrelated Project.
  - A multi-destination run preserves each attempt's immutable snapshot ID, upload state, failure, and evidence independently.
  - Manifest covers every included object with relative path, byte size, digest, family, and consistency boundary and names exclusions.
  - Retention cannot delete protected, held, active-parent, last-known-good, or recovery-required generations.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future offline partial-write protection and retention tests]
risk_class: destination_partial_write_or_manifest_omission
reasoning_tier: high
context_scope: backup_destination_policy_manifest
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, future destination adapter and retention service]
node_compile_hint: {mode: backup_destination_manifest_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:BKP-003
- source_ref:packet:2026-09-01:BKP-009
- source_ref:packet:2026-09-01:CLOUD-001-CLOUD-008
- source_ref:normalized-register:server-first-2026-08-31:B09-B11
- source_ref:packet:backbone_v5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [BackupDestination, BackupPolicy, BackupManifest, BackupRetentionDecision, incremental, parent]
negative_constraints: [Do not use absolute source paths as portable object paths., Do not delete protected or held backups., Do not call an unverified partial write complete., Do not collapse repository authority or multi-destination attempts into one scalar state., Do not make a remote backup backend canonical PM state.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md]
```

### BRS-005 - Backup State, Consistency, Safe Points, And Crash Convergence

```yaml
plan_unit_id: BRS-005
unit_type: recovery_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  BackupRun uses the superseding primary phases planned, waiting_for_source, waiting_for_unlock,
  acquiring_capture_barrier, capturing, staged, encrypting_uploading, committing_remote_snapshot,
  verifying_structure, verifying_data, completed, partial, failed, and cancelled. Capture completeness, every
  destination upload state, integrity verification level, and isolated restore-test status are independent axes; a
  committed snapshot is neither verified data nor restore-tested by implication. Destructive or migration/update-safe
  operations require a verified RecoveryPointReceipt before staging or activation. The Server coordinates a consistency fence across the Catalog and selected Vault generations,
  settles or journals in-flight mutation, records exact included generations, writes destination staging, verifies, and
  atomically publishes a completion marker. A durable phase journal makes restart converge to resume, complete,
  completed/partial, rollback/cleanup, quarantine, failed, or recovery_required. Missing evidence and destination
  disappearance never become success. Cancellation is phase-aware and cannot delete the last verified generation.
gui_related: true
gui_classification_reason: Backup phase, wait reason, determinate/indeterminate progress, cancellation, verification, quarantine, and recovery state are visible.
depends_on: [BRS-004, SIR-006, SIR-012]
unblocks: [BRS-006, BRS-007, BRS-009]
acceptance_criteria:
  - Multi-Vault Full Server consistency records exact Catalog and Vault generations under one manifest boundary.
  - Process death, ENOSPC, EIO, destination loss, and partial write at every phase converge without false completion.
  - Completed means capture scope and all required remote commits completed; verification and restore-test badges are derived only from their independent evidence axes.
  - A committed but unverified snapshot, a structurally verified but unread snapshot, and a snapshot without a restore drill remain visibly distinct.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future per-phase crash and consistency-fence tests]
risk_class: inconsistent_backup_or_false_completion
reasoning_tier: high
context_scope: backup_state_and_crash_convergence
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/storage-plan.md, future backup coordinator]
node_compile_hint: {mode: backup_crash_convergence_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:BKP-004-BKP-005
  - source_ref:packet:2026-09-01:BKP-009-BKP-010
  - source_ref:normalized-register:server-first-2026-08-31:B02-B11
  - source_ref:packet:B5/22_SECURITY_AND_FAILURE_TEST_MATRIX.md
preserved_exact_tokens: [planned, waiting_for_source, waiting_for_unlock, acquiring_capture_barrier, capturing, staged, encrypting_uploading, committing_remote_snapshot, verifying_structure, verifying_data, completed, partial, failed, cancelled, RecoveryPointReceipt, recovery_required]
negative_constraints: [Do not call an unverified backup verified., Do not activate destructive work without the BRS-023 recovery prerequisite., Do not infer success from missing journal or destination evidence., Do not inherit verification or drill evidence across snapshots., Do not collapse per-destination failure into aggregate success.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Shared_Integration_Runtime.md]
```

### BRS-006 - Restore Preview, Modes, Quarantine, Derived Rebuild, And Rollback

```yaml
plan_unit_id: BRS-006
unit_type: recovery_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  RestoreRun has exactly four mutating modes: as_new, in_place, selective, and server_full. Settings merge/replace is an
  orthogonal settings_strategy used only where the selected families support it. Browse, verify, download, extract,
  compare, export, and archive retrieval are separate read/delivery operations and never RestoreRun modes. Every mutating restore reads and verifies the manifest,
  checks compatibility, produces RestorePreviewReceipt, obtains approval, satisfies the BRS-023 verified recovery-point
  prerequisite or its narrowly validated emergency-consent alternative, stages into quarantine, verifies staged hashes
  and schema/storage compatibility, resolves identity, credentials, and source locations, quiesces the target, activates
  atomically where supported or through a journaled recoverable boundary otherwise, rebuilds derived state, performs
  post-restore verification, invalidates stale Client caches, and exposes rollback only when a real recovery point exists. Restore as New creates a new project_id and rewrites PM-internal identity-bearing refs; external forge host/account/repository identity remains only non-authoritative lineage until fresh owner rebind and remote validation; selective restore accepts only independently valid families;
  Read-only browse/retrieve never activates content. Restart uses the phase journal to resume, rollback, quarantine, or recovery_required.
gui_related: true
gui_classification_reason: Restore preview, mode selection, conflicts, approval, quarantine, progress, readiness, rollback, and verify-only state are visible workflows.
depends_on: [BRS-003, BRS-004, BRS-005]
unblocks: [BRS-007, BRS-008, BRS-009]
acceptance_criteria:
  - Browse/retrieve operations perform no activation and emit bounded read/delivery evidence independently of RestoreRun.
  - Every mode requires the BRS-023 pre-staging recovery prerequisite; emergency consent never creates a recovery point or rollback capability, and activation truth follows BRS-019.
  - All nineteen phases persist without requiring evidence from a future phase; completed and mutation-applied states retain their actual prerequisites and verification evidence.
  - as_new rewrites every PM-internal identity-bearing reference and cannot collide with an existing project_id.
  - Derived state is rebuilt from canonical restored bytes and is never trusted as portable authority.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, tests/test_pm_restore_phase_contracts.py, future native restore-mode and per-phase crash tests]
risk_class: destructive_restore_or_identity_collision
reasoning_tier: high
context_scope: restore_preview_modes_and_recovery
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/storage-plan.md, future restore coordinator]
node_compile_hint: {mode: restore_safety_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:REST-001-REST-009
- source_ref:normalized-register:server-first-2026-08-31:B12-B16
- source_ref:packet:B5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [as_new, in_place, selective, server_full, settings_strategy, Browse never activates]
negative_constraints: [Do not model browse or retrieve as a mutating restore mode., Do not restore without the BRS-023 recovery prerequisite., Do not activate unverified staged data., Do not trust portable derived indexes., Do not restore tsnet identity by default.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Server_System.md]
```

### BRS-007 - Required Receipts And Post-Restore Readiness

```yaml
plan_unit_id: BRS-007
unit_type: contract_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Required durable types are BackupReceipt, BackupVerificationReceipt, RestorePreviewReceipt, RestoreReceipt, and
  RecoveryPointReceipt. Receipts bind stable operation, backup, manifest, destination, Server, Project, Vault, policy,
  topology and generation identities; correlation/idempotency; phase/terminal status; exact included/excluded families;
  verification and test-restore evidence; started/completed timestamps; currentness; failure, quarantine, recovery and
  rollback refs; and redaction profile. RestoreReceipt classifies every restored integration/profile/connection as
  Ready, Download/Verify Required, External Reattachment Required, or Sign-in Required. A restored manifest or
  installation definition cannot by itself produce Ready. Receipts contain no raw secret, recovery credential, absolute
  source path, callback URL, session token, or protected-browser content.
gui_related: true
gui_classification_reason: Receipt drill-through, verification, failure/recovery, rollback, and readiness checklists are user-visible.
depends_on: [BRS-003, BRS-005, BRS-006]
unblocks: [BRS-008, BRS-010]
acceptance_criteria:
  - All five required receipt definitions exist in the machine schema with exact names and terminal rules.
  - Ready requires fresh post-restore evidence; absent or stale evidence resolves to one of the three non-ready classifications.
  - Receipt redaction rejects raw secret/callback/session/absolute-path fields.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future receipt/currentness and readiness tests]
risk_class: false_backup_or_restore_receipt
reasoning_tier: high
context_scope: backup_restore_receipts_and_readiness
implementation_surfaces: [Plans/backup_restore_system_contracts.schema.json, future receipt persistence and UI]
node_compile_hint: {mode: backup_restore_receipt_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:normalized-register:server-first-2026-08-31:B15
  - source_ref:normalized-register:server-first-2026-08-31:G08
preserved_exact_tokens: [BackupReceipt, BackupVerificationReceipt, RestorePreviewReceipt, RestoreReceipt, RecoveryPointReceipt, Ready, Download/Verify Required, External Reattachment Required, Sign-in Required]
negative_constraints: [Do not call a restored manifest Ready., Do not omit non-ready classifications., Do not include secret or machine-local path material in receipts.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Contracts_V0.md, Plans/storage-plan.md]
```

### BRS-008 - Canonical Backup Restore Commands, Events, And UI

```yaml
plan_unit_id: BRS-008
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Settings, Onboarding, Doctor, Server and Project cards, native/web UI, palette, natural-language routing, API, and
  automation use the exact 42 cmd.backup and cmd.restore IDs listed here. One owner-DRY discriminated schema now specifies
  typed request/result/error/availability records; action classes require exact target identity, currentness, preview,
  recovery point, approval, confirmation, destination generation, and policy revision where applicable. Runtime still requires
  ObservableWork, one sole handler, admitted event or explicit receipt-only effect, production wiring, accessibility and
  focus return, native/web parity, and regression evidence. Normal Data Backup and Retention shows Automatic Backups,
  explicit Server/Project scope, protected data, destination cards, Encryption enabled, Last complete remote backup,
  verification level/time, Recovery Kit status, Back Up Now, Restore, and Add Destination. Amended 2026-10-31 (DL-270): section 4.2 owns the exact overview list, which also shows the last verified backup and what a restore from it would lose (BRS-031); this unit's list is a summary and adds no fields. History/Browse, Destinations,
  Schedule/Retention/Holds, Recovery and Keys, and Advanced/Diagnostics own detailed work. Missing executable
  contracts disable the affected action without reverting accepted scope.
  What a backup covers is changed on the overview itself, by the switches under Protected data (section 4.2). A switch
  opens the review of what would be left out; only accepting that review sends cmd.backup.policy.update.
  Projects/New Project and Onboarding render BRS-031 owner status and route through 41 of those 42 commands: the
  Projects subset Plans/projects_refresh_command_bindings.json binds, which is the owner-wide 42 less this unit's
  history-completion route cmd.backup.history.complete, whose own named consumers are the Backup
  missing-repository-history completion surface, Settings Backup and Doctor rather than a Project surface; destination selection uses BRS-032, archive effects BRS-033. Every verify/test-restore action retains explicit depth/plan, snapshot and independent owner admission. No listed button or packet receipt becomes native handler evidence.
gui_related: true
gui_classification_reason: This unit defines all visible backup/restore actions, compact cards, advanced manager fields, progress, receipts, and disabled states.
depends_on: [BRS-004, BRS-005, BRS-006, BRS-007]
unblocks: [SSYS-012]
acceptance_criteria:
  - "The person turns off Version history on the backup page of tastebook. The review says that old commits can't be restored without it, with Keep it and Leave it out. Keep it leaves the switch on and the policy as it was; Leave it out changes the policy, and the next backup leaves the history out. Wrong: the switch acts at once, or the change can only be made in Details."
  - All 42 exact command IDs validate through one owner-DRY request/result/error/availability schema and action-specific negative fixtures.
  - Every listed command has one central command/UI row, sole handler, permission path, receipt/event disposition, and production wiring row before enablement.
  - Compact UI preserves the four-product distinction and does not imply secrets are included by default.
  - Native/web/palette/NL/API/automation routes share exact identity, handler, receipt, and currentness behavior.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future production wiring reverse coverage, future native web UI tests]
risk_class: backup_action_without_safety_or_wiring
reasoning_tier: high
context_scope: backup_restore_commands_events_and_ui
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: backup_restore_command_projection_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 5 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: what a backup covers is changed on the backup page itself, after a review.'
- source_ref:packet:2026-09-01:BGUI-001-BGUI-005
- source_ref:packet:2026-09-01:ACT-088-ACT-128
- source_ref:packet:2026-09-01:CMDX-001-CMDX-004
- source_ref:normalized-register:server-first-2026-08-31:B17-B18
- source_ref:normalized-register:server-first-2026-08-31:G05-G08
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [Data Backup and Retention, Automatic Backups On / Off, Last complete remote backup, Back Up Now, Restore, Add Destination, cmd.backup.server.create, cmd.restore.server_full]
negative_constraints: [Do not enable unregistered commands., Do not create Settings Doctor Files Projects Source-Control or JJ-local backup handlers., Do not combine backup products into one ambiguous action., Do not expose recovery-key output to models agents NL automation headless API capture logs or ordinary projections.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Commands_System.md, Plans/UI_Command_Catalog.md]
```

### BRS-009 - Shared Primitives, Migration, And DRY Boundary

```yaml
plan_unit_id: BRS-009
unit_type: migration_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Project Backup, Full Server Backup, internal recovery, Project Move, Duplicate With History, Settings transfer, and
  update/migration safe points may share hashing, manifests, compression, encryption, staging, verification, transfer,
  import, quarantine, and rollback primitives only through their canonical owners. One version-pinned
  BackupEngineAdapter is selected through governed release evidence; restic is the reference engine, while an already-
  integrated equivalent remains inadmissible until it proves the same format, encryption, snapshot, dedup, lock,
  repository, verification, restore, provenance, SBOM/license, platform, repair, and rollback capabilities. No second
  engine owner or bespoke crypto is installed by default. Product schemas, state machines,
  receipts, permissions, identities, and terminal claims remain distinct. Existing internal backup:{backup_id},
  restore-points, Sync bundles, Settings snapshots, and storage MigrationReceipt are not portable BackupReceipt or
  RestoreReceipt. Schema/storage migration is versioned, backup-before-mutation, resumable, idempotent, crash-safe,
  atomically activated and rollback-capable; each obsolete portable manifest version has explicit compatibility or
  blocked migration disposition. Serialized migration explicitly covers old optional-source policies, scalar
  backup_destination_id, the superseded aggregate BackupRun state, legacy restore-mode values, legacy key records,
  stable Settings routes, Doctor caches, command denominators, and evidence-level labels without manufacturing missing
  source closure, keys, verification, runtime execution, or provider readiness.
gui_related: false
gui_classification_reason: Shared primitive ownership and schema migration are backend governance and recovery contracts rather than GUI implementation work.
depends_on: [BRS-001, BRS-005, BRS-006]
unblocks: [BRS-010]
acceptance_criteria:
  - Shared primitives have one implementation/owner path while product records and receipts remain discriminated.
  - Internal recovery and storage migration receipts cannot validate as portable backup or restore receipts.
  - Every supported manifest/schema version has deterministic compatibility, migration, quarantine, or blocked behavior.
  - Legacy complete_unverified becomes completed plus an unverified integrity axis; unknown legacy states are quarantined/blocked rather than guessed.
  - Existing scalar destinations migrate as ordered singleton destination bindings, and existing policies retain scope until opt-in review.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, future cross-product type confusion and migration tests]
risk_class: backup_type_confusion_or_parallel_primitive
reasoning_tier: high
context_scope: backup_restore_dry_and_migration
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Project_Sync_and_Backbone.md]
node_compile_hint: {mode: backup_restore_dry_migration_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:MIG-007-MIG-014
  - source_ref:agent_reports/live_backup_reconciliation.md#10
  - source_ref:normalized-register:server-first-2026-08-31:B01-B16
  - source_ref:packet:B5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md
preserved_exact_tokens: [backup:{backup_id}, MigrationReceipt, Sync bundle, BackupReceipt, RestoreReceipt]
negative_constraints: [Do not reuse internal recovery identity as Full Server Backup., Do not call a Sync bundle Project Backup., Do not use Settings transfer as backup., Do not create parallel hashing staging scheduler encryption authentication or event services., Do not fabricate a RecoverySet key or retroactive source completeness/verification badge during migration.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Project_Sync_and_Backbone.md, Plans/Settings_System.md]
```

### BRS-010 - Backup Restore Acceptance And Proof Boundary

```yaml
plan_unit_id: BRS-010
unit_type: validation_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Backup/Restore acceptance covers one- and multi-Vault boundaries; destination offline, partial write, protection,
  retention/holds/prune and quarantine; included/excluded/encrypted secrets; source/JJ closure; every destination family;
  multi-destination partial failure; RecoverySet/Recovery Kit custody; verification and test restore; every restore mode;
  pre-restore recovery; identity/source/credential resolution; per-phase crash convergence and rollback; unrelated-
  Project isolation; readiness versus reauthentication; migration; performance; accessibility; native/web parity; and
  fresh recovery ordering; browse/retrieve/cold archive delivery; Doctor and Settings/GUI reverse routes; command/wiring. Static Plans, schemas, fixtures, validators, manifests, or concept UI are not runtime, backup-drill,
  recovery, security, performance, native-platform, readiness, or certification proof. Failures stay failures and
  unavailable lanes remain not_run with named residual risk.
gui_related: true
gui_classification_reason: Acceptance includes visible preview, selection, progress, attention, receipt history, rollback, accessibility, and native/web parity.
depends_on: [BRS-007, BRS-008, BRS-009]
unblocks: []
acceptance_criteria:
  - Positive fixtures validate and negative fixtures fail with the intended invariant.
  - Fresh end-to-end backup, destruction, restore, verification, restart, and rollback drills cover every supported mode before readiness is claimed.
  - Failed, missing, stale, quarantined, and not_run evidence remains explicit with named residual risk.
validation_surfaces: [Plans/backup_restore_system_contract_fixtures.json, Plans/Automated_Testing_System.md, future backup and restore drill receipts]
risk_class: static_backup_contract_promoted_to_recovery_readiness
reasoning_tier: high
context_scope: backup_restore_acceptance
implementation_surfaces: [Plans/Backup_Restore_System.md, future backup restore tests and evidence]
node_compile_hint: {mode: backup_restore_acceptance_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:TEST-001-TEST-003
  - source_ref:packet:2026-09-01:OWN-001-OWN-004
  - source_ref:normalized-register:server-first-2026-08-31:V01
  - source_ref:normalized-register:server-first-2026-08-31:V07-V12
preserved_exact_tokens: [failures stay failures, not_run, residual risk, no readiness claim, no certification claim]
negative_constraints: [Do not promote schema or fixture success to a backup drill., Do not hide incomplete restore evidence., Do not claim completeness readiness or certification from Plans-only work.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Automated_Testing_System.md]
```

### BRS-012 - RecoverySet, Recovery Kit, Key Slots, And Human Custody

```yaml
plan_unit_id: BRS-012
unit_type: security_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Every remote BackupRepositoryBinding is encrypted and authenticated by the admitted engine before bytes leave the
  trusted worker. RecoverySetPublicRecord is ordinary redacted metadata that groups repository IDs under an encryption
  domain and records engine key-slot IDs, protected scheduler key-attachment reference, kit confirmation, generation,
  and currentness; it is not Storage's unrelated boot recovery_set_id. The human Backup Recovery Key appears only in an
  audience-bound no-store RecoveryKit delivery session for Save, Copy, Print, or Test Saved Kit. Puppet Master has no
  escrow. Rotation adds/verifies a new engine key slot before removing the old slot; suspected compromise requires a new
  encryption domain and evidenced repository re-encryption, with historical-exposure warning. PortableSecretEnvelope
  remains a separately authorized feature for portable non-backup secrets and never supplies ordinary repository crypto.
  The New Project Recovery Kit actions Save/Copy/Print, acknowledge saved and Test Saved Kit use the existing human-only audience-bound no-store delivery with exact destination and return context. Later leaves Kit status incomplete and does not imply a recoverable backup. No fixed phrase format or credential transfer is introduced.
gui_related: true
gui_classification_reason: Recovery Kit handoff, masked human reveal, save/copy/print/test, confirmation, rotation, compromise warnings, and key status are visible protected workflows.
depends_on: [BRS-003, BRS-004, SIR-007]
unblocks: [BRS-013, BRS-014, BRS-015]
acceptance_criteria:
  - Remote payload and repository metadata are engine-encrypted before transport; destination credentials cannot decrypt repository contents.
  - Public records, commands, events, receipts, Doctor, logs, capture, Chat, Usage, and ordinary GUI contain no recovery credential.
  - Protected scheduler attachment and human kit copies have distinct custody refs; loss warnings state that PM cannot recover all-lost keys.
  - Key export/copy/print/test/rotate/reencrypt are human-only step-up actions and remain handler_unavailable until native protected-channel evidence exists.
  - tsnet node identity, keys, state, and enrollment are excluded; foreign-machine restore creates a new Server/connector identity unless a same-host takeover is explicitly fenced.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future key-slot rotation compromise re-encryption no-store and tsnet-exclusion tests]
risk_class: recovery_key_loss_exposure_or_identity_clone
reasoning_tier: high
context_scope: recovery_set_repository_encryption_and_human_custody
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, future RecoverySetKeyService]
node_compile_hint: {mode: recovery_set_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:KEY-001-KEY-007
- source_ref:packet:2026-09-01:TSX-backup-identity-boundary
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [RecoverySetPublicRecord, Backup Recovery Key, Recovery Kit, Save Recovery Kit, Copy Recovery Key, Print Recovery Kit, Test Saved Kit, no escrow]
negative_constraints: [Do not store or project raw recovery credentials., Do not reuse Storage boot recovery_set_id identity., Do not treat password rotation as compromise repair., Do not restore tsnet identity by default.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Permissions_System.md, Plans/Remote_Access_System.md]
```

### BRS-013 - Eleven Destination Families And Shared Authentication Consumption

```yaml
plan_unit_id: BRS-013
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'The closed MVP destination-family registry contains exactly aws_s3, s3_compatible, backblaze_b2, azure_blob,
  gcs, google_drive, onedrive, local_nas, sftp, webdav, and rest_server. Each family declares non-secret locator fields,
  engine/transport route, auth/profile reference kinds, list/read/write/commit/lock/delete/version/object-lock/archive/
  stream/resume capabilities, limitations, cost/archive notes, and runtime evidence status. Destination discovery and
  test are bounded, scoped, non-destructive: an approved random canary is confined to a PM scratch prefix; an existing
  repository is offered as Use existing and never initialized over. Backup consumes the existing AuthenticationBroker,
  Multi-Account/profile, CredentialBroker, OS-protected storage, and protected browser/session contracts with exact destination/Project/Server/Client/return
  identity. It creates no duplicate auth owner or cmd.auth_session family. Google/Microsoft production registrations,
  callback infrastructure, provider approvals, and shipped pinned engine/ transport provenance are Release Supply Chain
  prerequisites; family presence remains handler_unavailable/NOT_RUN proof. DL-259, Jared 2026-10-31: D2 A: onboarding
  offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible, SFTP and WebDAV backup choices, retaining
  their exact owner family/profile/locator identity. Azure Blob, Google Cloud Storage and REST-server destinations remain
  available in Settings > Backup & Restore, with a clear pointer. The Backup owner still supports all eleven registered
  families.
  BRS-032 reuses these eleven families with the same eight simple-flow choices and three Settings pointers. A NAS holding the Project files is not admitted as its loss-protection destination regardless of SSH/PM, SMB/NFS, connected-mount or same-device Server route; identity is owner-verified, not inferred from a display name or path string. Unknown backing-device identity stays an unresolved validation result.'
gui_related: true
gui_classification_reason: Destination chooser/cards, account and decrypt readiness, safe tests, Use existing, unsupported/cold-archive/cost notes, and auth return are visible.
depends_on: [BRS-004, BRS-012, MACS-001]
unblocks: [BRS-014, BRS-015]
acceptance_criteria:
- Exactly eleven family profiles validate and distinguish GCS from Drive, B2 from consumer Computer Backup, and Amazon
  S3 from generic compatible services.
- Capability fields support supported, unsupported, conditional, and not_run truth; no universal S3/object-lock/archive
  claim is inferred.
- Safe test never alters ACL/public access, creates billable resources, deletes an existing repository, or treats a missing
  mount as an empty repository.
- OAuth reuses canonical auth commands/protected browser and returns to the exact destination without exposing URL, code,
  token, browser content, or client secret.
- 'DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible,
  SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud
  Storage and REST-server destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup
  owner still supports all eleven registered families.'
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future real-provider auth capability wrong-account quota throttle and existing-repository tests]
risk_class: destination_capability_overclaim_or_duplicate_auth_owner
reasoning_tier: high
context_scope: destination_family_registry_and_auth_consumption
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, Plans/Multi-Account_Connection_Spec.md, Plans/Release_Supply_Chain.md]
node_compile_hint: {mode: destination_profile_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:CLOUD-001-CLOUD-008
- source_ref:packet:2026-09-01:ACT-080-ACT-092
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [Amazon S3, S3-compatible storage, Backblaze B2, Azure Blob Storage, Google Cloud Storage, Google Drive, Microsoft OneDrive, Folder / NAS share, SFTP server, WebDAV / Nextcloud, Self-hosted backup server, Use existing]
negative_constraints: [Do not create a duplicate auth owner., Do not expose OAuth protected content., Do not claim provider readiness from a registry row., Do not initialize over an existing repository.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Multi-Account_Connection_Spec.md, Plans/Multi-Account.md, Plans/Release_Supply_Chain.md]
```

### BRS-014 - Snapshot Browse, Retrieve, Compare, Export, And Archive Delivery

```yaml
plan_unit_id: BRS-014
unit_type: recovery_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  BackupBrowseOperation binds repository_id, immutable snapshot_id, capture_set_id, scope/coverage, path selection,
  destination, Project/Server, owning Host/Environment, initiating Client, authorization, FileSafe decision, currentness,
  return route/focus, and redacted result evidence. Browse and compare are bounded reads. File download delivers to the
  initiating Client; extract runs only on an explicitly selected authorized Host path; export creates a disclosed
  portable artifact without becoming a restore; archive retrieval requires capability, wait/fee projection, and human
  consent before a billable external effect. None selects latest after refresh, activates content, executes restored
  files, or mutates the Project. Files, Projects, Source Control, and JJ consume these Backup-owned routes only.
gui_related: true
gui_classification_reason: Snapshot tree, download/extract/compare/export, cold-retrieval consent/progress, FileSafe decisions, and exact back-navigation are user-visible.
depends_on: [BRS-006, BRS-012, BRS-013]
unblocks: [BRS-016]
acceptance_criteria:
  - Browse/retrieve actions remain distinct from the four mutating RestoreRun modes and cannot activate or execute content.
  - Archive retrieval reports waiting, external prerequisite, and cost-consent state without hard-coded prices.
  - Reverse navigation returns to the exact immutable snapshot and original Project/repository/filter/focus, never silently latest.
  - Client download and Host extract preserve topology and FileSafe containment; raw keys and foreign absolute paths never enter ordinary evidence.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future traversal symlink archive cost Client Host and reverse-route tests]
risk_class: browse_delivery_mutation_or_wrong_target
reasoning_tier: high
context_scope: snapshot_browse_and_delivery
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/FileManager.md, Plans/Project_System.md, Plans/Source_Control_System.md, Plans/Jujutsu_Integration.md]
node_compile_hint: {mode: backup_browse_delivery_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:REST-002-REST-005
  - source_ref:packet:2026-09-01:REST-009
  - source_ref:packet:2026-09-01:BGUI-003
negative_constraints: [Do not browse latest by implication., Do not activate or execute browsed content., Do not make Files Projects or SCM a backup handler., Do not start billable retrieval without consent.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/FileManager.md, Plans/FileSafe.md]
```

### BRS-015 - Scheduler, Retention, Prune, Verification, And Drill Policy

```yaml
plan_unit_id: BRS-015
unit_type: operational_policy
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  A newly created automatic policy uses versioned seed backup-policy-seed:2026-09-01-7-4-6: timezone-aware daily
  capture retaining seven daily, four weekly, and six monthly recovery points. It is editable and never overwrites an
  existing choice. The Server owns scheduler, unique occurrence ID, durable outbox, credentials, writer/maintenance
  authority, and catch-up after restart independent of Client lifetime. DST repeat/skip, missed-run coalescing,
  permitted hours, and minimum spacing yield at most one occurrence. RetentionPreview binds exact repository/policy
  revisions, candidate snapshot set/hash, holds/pins/last-known-good, reachability estimate, confidence, mutation lease,
  confirmation, and expiry. Prune uses engine reachability under a verified maintenance lease; ordinary writers do not
  gain destructive authority. Structural check, sampled/full data read, and isolated restore drill remain distinct
  evidence levels/timestamps/coverage and never inherit between snapshots.
  The simple retention label is Standard; Advanced edits timezone, local time, manual/automatic policy and actual counts using this existing seed, never More/Fewer presets. Archive pauses future Project automatic occurrences via BRS-033 without pruning, deleting or losing last-known-good; unarchive restores eligibility only through current policy, Stop and Backup dispatch rules, never an immediate hidden run.
gui_related: true
gui_classification_reason: Automatic Backups, schedule/timezone, 7/4/6 recommendation, missed state, holds, prune preview, verification badges, and drill progress are visible.
depends_on: [BRS-005, BRS-013, SIR-012]
unblocks: [BRS-016]
acceptance_criteria:
  - New-policy seed is exactly daily 7/4/6; existing policies are unchanged unless explicitly edited.
  - DST repeat/skip, sleeping/offline Host, duplicated signal, restart, and multiple Clients produce at most one occurrence ID and truthful missed/catch-up state.
  - Holds, active parents, last-known-good, recovery-required points, concurrent upload/restore, and unrelated Project repositories survive preview/prune rules.
  - Prune requires exact preview hash/currentness, policy/repository revisions, confirmation, and unexpired maintenance lease.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future DST catch-up hold lease prune corruption and isolated-drill tests]
risk_class: duplicate_schedule_or_destructive_prune
reasoning_tier: high
context_scope: server_owned_backup_operations
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/Server_System.md, Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: backup_operations_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:AUTO-001-AUTO-006
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [seven daily, four weekly, six monthly, timezone-aware, occurrence ID, coalesced catch-up, last known good]
negative_constraints: [Do not overwrite existing policy., Do not create one schedule per Client., Do not prune by object age., Do not inherit verification or restore-drill badges., Do not remove locks merely because an owner is temporarily unreachable.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Server_System.md, Plans/Shared_Integration_Runtime.md]
```

### BRS-016 - Serialized Supersession, Fresh Recovery, And Consumer Truth

```yaml
plan_unit_id: BRS-016
unit_type: migration_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  The v2 contract migration is explicit and receipt-backed: new-policy source/JJ defaults do not mutate old policies;
  scalar destinations become ordered singleton bindings; aggregate run state becomes a primary phase plus independent
  capture/upload/integrity/drill axes; legacy settings_merge/settings_replace become settings_strategy and
  verify_browse_only becomes a read-only operation; RecoveryKeyRecord becomes RecoverySetPublicRecord only after exact
  repository/key-slot verification; live-folder sync and text-log/Git-push claims never gain snapshot/history badges;
  tsnet identity stays excluded. Fresh Full Server recovery runs after safe local claim/bootstrap and before Product
  Onboarding, model-provider auth, or new Project creation, then starts in recovery-safe mode until identity/trust/profile
  readiness is reverified. Settings presents one Data Backup and Retention overview with explicit Server/Project scope.
  The existing 38-manager registry is preserved: storage-retention-recovery, server-backup-restore, and project-backup
  remain typed child/detail descriptors and compatibility routes beneath that one visible grouping, not three
  competing normal experiences and not a changed registry denominator. Doctor remains cached-first/read-only and projects separate destination,
  repository, snapshot, recovery-set, policy/source coverage, and restore axes with owner remediation only. GUI/concept/
  schema/fixture evidence remains static and handler_unavailable/NOT_RUN until source-hashed native proof exists.
gui_related: true
gui_classification_reason: Migration warnings, fresh-recovery order, Settings overview/routes, Doctor health axes, recovery-safe state, and truthful disabled/proof labels are visible.
depends_on: [BRS-009, BRS-012, BRS-013, BRS-014, BRS-015]
unblocks: []
acceptance_criteria:
  - Every legacy value has deterministic migrated, compatibility, quarantined, or blocked disposition; no inferred key, history completeness, verification, or provider readiness is created.
  - Fresh recovery needs no old Catalog or model-provider account and precedes normal Product Onboarding; foreign-machine restore uses new identity and re-pairing.
  - Doctor cannot unlock, decrypt, export, prune, restore, or execute; optional unused destinations/sources are non-degrading unless policy requires them.
  - Settings, Bootstrap, Onboarding, Doctor, Files, Projects, Source Control/JJ, notifications/status, palette, API, and accessibility consumers preserve exact object identity and reverse focus.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, future migration fresh-install Doctor Settings GUI semantic and native runtime tests]
risk_class: unsafe_migration_false_recovery_or_consumer_overclaim
reasoning_tier: high
context_scope: backup_v2_migration_and_consumers
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/Settings_System.md, Plans/Planning_Wizard.md, Plans/newtools.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: backup_v2_supersession_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:MIG-007-MIG-014
  - source_ref:packet:2026-09-01:BGUI-001-BGUI-005
  - source_ref:packet:2026-09-01:REST-001
negative_constraints: [Do not run Product Onboarding before the recovery choice., Do not require model-provider auth for recovery., Do not let Doctor mutate or access keys., Do not promote static evidence to runtime truth.]
owner_hints: [Plans/Backup_Restore_System.md, Plans/Settings_System.md, Plans/Planning_Wizard.md, Plans/newtools.md, Plans/FinalGUISpec.md]
```

## 3. Contracts, Schemas, Events, Or Data Shapes

### 3.1 Machine contracts and exact receipt names

`Plans/backup_restore_system_contracts.schema.json` is the Draft 2020-12 machine owner for:

- the closed eleven-row `DestinationFamilyProfile` registry, `BackupDestination`, `BackupRepositoryBinding`, `BackupPolicy`, `BackupRun`, `BackupDestinationAttempt`, `BackupManifest`, and `BackupRetentionDecision`;
- `RecoverySetPublicRecord`, protected/no-store `RecoveryKitDeliverySession`, `BackupScheduleOccurrence`, `RetentionPreview`, `BackupBrowseOperation`, `BackupHealthProjection`, and `BackupContractMigrationRecord`;
- `BackupVerificationPlan`, the owner-resolved depth/read-scope plan selectable by `cmd.backup.verify` as an alternative to a direct `verification_depth` (BRS-030);
- `BackupVerificationAdmission`, the owner-issued bounded record binding one verify target, depth, read scope, cost class, optional plan binding, target currentness, and producer authority, which every `cmd.backup.verify` request resolves and revalidates before effect (BRS-030);
- `PortableSecretEnvelope` and `RecoveryKeyRecord`;
- `RestoreRun` and `RestorePreview`; and
- exact required `BackupReceipt`, `BackupVerificationReceipt`, `RestorePreviewReceipt`, `RestoreReceipt`, and `RecoveryPointReceipt`.

`Plans/backup_restore_system_contract_fixtures.json` supplies positive and negative instances for v2 policy defaults/migration, independent repositories, multi-destination axes, destination families/capability truth, RecoverySet/key-slot custody, schedule/DST/catch-up, retention leases, browse no-mutation, migration truth, type discrimination, secret redaction, verification, recovery prerequisites, four-mode restore safety, readiness, and handler-unavailable evidence.

The schema root carries aggregate identity `x-schema-id = pm.backup_restore_system.contracts.v2`. Its v1 predecessor is accepted only through the explicit `BackupContractMigrationRecord` dispositions in BRS-009/BRS-016. The fixture envelope ID `pm.backup_restore_system.contract_fixtures.v2` is test-only; its `contract_schema_id` points to the aggregate owner and is never a runtime record discriminator.

### 3.2 Inclusion and exclusion classes

Canonical included-family tokens are extensible stable IDs, but the initial family set includes:

- Project: `project.settings`, `project.chat_attachments`, `project.memory`, `project.goal_planning_orchestration`, `project.todos_subagents`, `project.usage_receipts`, `project.artifacts_lineage`, `project.permissions_filesafe_policy`, `project.restore_point_history`, `project.required_blobs`, `project.files`, `project.source_git_jj_closure`, `project.source_dirty_tracked`, `project.source_approved_untracked`, `project.source_lfs_submodules`, `project.source_alternates_shared_stores`, `project.source_durable_editor_buffers`, and the compatibility token `project.source_filesafe_state`;
- Server: `server.catalog`, `server.global_settings_templates`, `server.trust_metadata`, `server.backup_update_configuration`, `server.integration_catalog`, `server.installation_manifests`, `server.auth_profile_metadata`, `server.connection_definitions`, `server.external_secret_references`; and
- optional separate envelope: `portable_secret.envelope`.

Default exclusions include `pm.binaries`, `derived.indexes_caches`, `runtime.live_processes_ptys_ports`, `runtime.browser_processes`, `tool_store.reconstructable_binaries`, `cli_profile.secret_payloads`, `cloud_auth.tokens`, `ssh.raw_private_material`, `tsnet.identity_keys_state_enrollment`, `toolchains_images.redownloadable`, `os_credential_store.raw_bytes`, `device.physical_geometry`, and `runtime.host_environment_state`. `source.git_recoverable_from_remote` is a legacy-policy exclusion only and is not a new normal Project-policy default.

Every manifest records reason-coded excluded families. An exclusion is never silently omitted.

### 3.3 Exact states and restore modes

Backup primary phases are exactly `planned`, `waiting_for_source`, `waiting_for_unlock`, `acquiring_capture_barrier`, `capturing`, `staged`, `encrypting_uploading`, `committing_remote_snapshot`, `verifying_structure`, `verifying_data`, `completed`, `partial`, `failed`, and `cancelled`. Each run separately records `capture_completeness`, each `BackupDestinationAttempt.upload_state`, `integrity_verification_level`, and `restore_test_status`.

Restore states are exactly `selecting_backup`, `reading_manifest`, `compatibility_check`, `previewing`, `waiting_for_approval`, `pre_restore_backup`, `staging`, `verifying_staged_data`, `resolving_identity`, `resolving_credentials`, `resolving_source_locations`, `quiescing`, `activating`, `rebuilding_derived_state`, `post_restore_verifying`, `complete`, `rollback_available`, `rolling_back`, `blocked`.

RestoreRun modes are exactly `as_new`, `in_place`, `selective`, and `server_full`. `settings_strategy = not_applicable|merge|replace` is orthogonal. `verify_browse_only`, legacy settings-mode values, and their old labels are migration inputs only; browse/retrieve use `BackupBrowseOperation`.

### 3.3.1 Phase-local evidence and emergency recovery prerequisite

`RestoreRun` is durable from `selecting_backup`, before a backup or manifest is necessarily known. Fields remain present but nullable/empty until their phase can produce authoritative evidence. Entering `reading_manifest` requires a selected backup; `compatibility_check` requires immutable manifest/snapshot/source identity; `previewing` requires selected families; `waiting_for_approval` requires the preview receipt; `pre_restore_backup` requires owner approval; `staging` requires the recovery prerequisite below. Staged verification precedes identity resolution, which precedes credential resolution, then source-location resolution, quiescence, and activation. No phase fabricates a later receipt to satisfy schema validation.

`mutation_applied` remains false through quiescence. When true, including on a `blocked` run or failed terminal receipt, it requires the original selection, preview/approval/recovery prerequisite, staged verification, identity/credential/source resolution, and recorded activation commit boundary. Complete additionally requires derived rebuild, post-restore verification, Client-cache invalidation, a terminal timestamp, and no failure claim. `blocked` before mutation may lack future evidence but must identify the failure. Phase journals and referenced owner receipts resolve the exact transition/retry history; timestamp/shape checks are not crash-recovery proof.

The normal prerequisite is a verified `RecoveryPointReceipt` for the exact target. Only when the owner verifies that this recovery point is unavailable may the existing Permissions/confirmation flow obtain explicit human consent to proceed without it. This is not a general opt-out, an agent/NL grant, or consent inferred from the original Restore click. The human sees the exact mode, Server/Project target, selected preview, verified reason recovery is unavailable, risk of losing the previous state, and lack of rollback. Refusal leaves the target unchanged.

The closed nested `emergency_recovery_consent` binds the existing human consent receipt, verified-unavailability evidence, human actor, authorization and validation receipts, `restore_run_id`, mode, exact Server/Project target set, idempotency key, preview/approval receipts, issue/validation/expiry times, intent `restore_without_pre_restore_recovery`, and scope `this_restore_only`. Validation requires `issued_at_utc <= validated_at_utc < expires_at_utc` and exact equality with the current request/run/receipt bindings; the request actor also matches. Before staging or a new mutation attempt, the owner resolves and revalidates the referenced human authority, currentness, preview, target, and unavailability evidence. A changed target, mode, preview, approval, expired/revoked authority, or new operation requires renewed explicit consent and never reuses the old binding.

`restore_recovery_prerequisite` is shared by run, mutating request, and mutation-applied receipt schemas: exactly one actual recovery receipt or validated emergency-consent binding is present. The preview and safety projection retain `recovery_point_required=true` as the normal default and explicitly expose `emergency_recovery_exception=verified_unavailability_and_scoped_human_consent_only`; a preview does not grant consent. Consent is a reference-bound value under the existing human authority, not a sixth Backup receipt family, secret, new command, or EventRecord. It cannot waive owner approval, destructive confirmation, currentness, target leases, quiescence, FileSafe, staged verification, or protected credentials. `cmd.restore.rollback`, `rollback_available`, and `rolling_back` still require a real verified recovery point and rollback reference; an emergency restore reports rollback unavailable.

Static oracles validate phase prerequisites, direct target/receipt joins, and time ordering. Runtime authority lookup, signed/authorized receipt resolution, crash recovery at every phase, activation atomicity, disk restoration, and rollback remain unproved until executable evidence exists.

### 3.3.2 Restore initial mode adjudication (FS-C01)

The selected concept (PMConcept7 Settings, Backup restore dialog) initializes the restore destination choice to `In place`. That initial GUI selection is preserved and supersedes the older packet's as-new initial default as the presented starting choice only. An initial choice authorizes nothing: `in_place` remains a destructive mutating mode, and no effect runs until the request binds an explicit Server/Project target, a current immutable preview receipt for the selected snapshot, the BRS-023 verified recovery-point prerequisite or its narrowly validated emergency-consent alternative, and explicit destructive confirmation. All four modes (`as_new`, `in_place`, `selective`, `server_full`) are retained with identical gating. This owner makes no claim that `in_place` is categorically safe or default-executable; any surface that presents it as consequence-free contradicts this owner.

### 3.4 Event Authority candidates

The candidate heading records the preparation stage. These event families were registered on 2026-11-18.

The following names were prepared as candidate event identities and are now individually registered `EventRecord`
families (DL-2150, DL-2151, DL-2370):

- `backup.state_changed`
- `backup.destination_changed`
- `restore.state_changed`

Each registered identity still emits only after its payload version’s producer completes owner adoption together with
the payload, retention, redaction and consumer contract its registering decision names. Until a producer is adopted, backup/restore
evidence is carried only by the typed receipts owned in section 3.1. Registration grants no producer adoption, native execution
proof, readiness clearance or governance seal, and append and checkpoint advance still require every existing schema, scope,
retention, original-source, receipt, permission and withdrawal check. `recovery_required` is a recovery state, not a registered
or emitting `EventRecord` identity; entering that state does not authorize an event emission.

ContractRef: SchemaID:pm.backup_restore_system.contracts.v2, ContractName:Plans/Contracts_V0.md, ContractName:Plans/event_family_registry.json



### W3E per-family Event Authority drafts - phase 1 (2026-11-05)

Newly authored owner contracts; each family below was prepared before admission and is now individually registered (2026-11-18). Existing handler gates, owner-adoption requirements and every append check remain in force.

### BRS-1400 - backup.destination_changed prepared owner contract

```yaml
plan_unit_id: BRS-1400
unit_type: contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'Newly authored owner contract for backup.destination_changed@1.0.0, prepared without admission before the 2026-11-18 registration,
  authorized only by deck 2 item 9.a A (DL-450). A committed BackupDestination configuration change, including an
  accepted create or removal disposition. A draft, sign-in, destination test or first-policy choice alone is not
  this fact.

  Search at base f9c5de6561dff0a53a48e530f2a5c6804a7e941d: exact literal name across 894 live Plans files found
  only this owner''s candidate list; no family-specific schema, producer/custody/checkpoint/withdrawal definition.
  The recorded per-family evidence is reports/event-authority-20261105/W3E-search.json. Reuse BRS-004, BRS-018,
  BRS-032, backup_restore_system_contracts.schema.json#/$defs/backup_destination, CV-317, CV-339, SP-236, SP-278,
  SP-286 and SP-337; no sibling supplies a binding.

  Original source_evidence_ref resolves Plans/event_payloads/w3e/backup_destination_changed.schema.json#/$defs/owner_fact,
  a newly authored closed immutable source manifest with original operation/fact IDs, actual Server/scope, complete
  existing-owner before/after records, original result and authority refs, and exact source schema/recipe. This
  object stays in owner-controlled SP-337 custody, not ordinary event bytes. Current source acceptance verifies
  genuine owner issuance and every independently required authority; rehashing a substituted snapshot is insufficient.
  Historical lookup authenticates retained provenance and does not reacquire expired live authority. Payload: Plans/event_payloads/w3e/backup_destination_changed.schema.json,
  logical schema_id pm.event_payload.backup.destination_changed.v1, version 1.0.0. Its closed root has required
  fields schema_id, schema_version, scope_kind, project_id, server_id, owner_operation_id, source_custody_ref, source_evidence_ref,
  backup_destination_id, destination_generation, prior_destination_ref, destination_ref, change_kind. Only the listed
  fields are permitted. Current payload/envelope/owner source scope and every subject identity must join exactly.
  This family is application-only with project_id=null. It has no fabricated thread/run/node/attempt; out-of-scope
  EventRecord joins are null. Server ID is actual owner/writer identity, not a URL/label, chosen UI context or an
  observed unverified identity. Read the original destination mutation receipt and exact before/after destination
  generations. Verify owning_server_id equals writer server_id; the prior ref is null only for evidenced absence.
  Source locator/profile/repository IDs are refs, never bucket credentials, absolute paths or Recovery Keys. Save
  once after destination CAS/readback; unchanged or failed acceptance emits nothing. Destination removal cannot
  imply deletion of repository snapshots or reset independent repository authority.

  Producer: the sole newly authored BackupCoordinator.destination_commit@1.0.0 method of the existing domain owner.
  It consumes the original accepted owner operation and immutable journal/observation/detection fact, never a caller
  success assertion. Revalidate schema, exact source/current generations, permission and writer lease before the
  existing domain effect; settle the original domain commit/readback and the ref-only canonical pending event intent.
  Before any append, require this family''s exact registry/version/scope and retention admission. Return missing_event_registration only while that exact registration is absent; leave existing command expected_event_types=[] and independent owner receipts unchanged on that refusal. Registration alone does not satisfy retention or the other existing append checks.
  No transport action or view refresh becomes an event source.

  For this family adopt SP-286 and CV-339 by name, including current strict full-value v2 resolver and SP-336/SP-347
  issuance rules. After domain source commit, store the exact semantic input and original owner result under SP-1400;
  append the exact EventRecord through CV-317/Case L-5 and SP-236. Resolve first full-value receipt custody before
  marking pending state settled or publishing event-backed terminal history. Use barrier durability where the existing
  authority/approval/outbox contract requires it. A late event refusal never undoes or fabricates an earlier independently
  settled domain action. Crash/retry starts by resolving the original source and pending intent, then the original
  append result; unavailable original evidence is recovery_required/unavailable, not a new operation. A
  recovery_required custody row leaves that state only as the W3E custody paragraph of Plans/storage-plan.md states.

  Identity: owner_operation_id is family-operation@1: plus lowercase SHA-256 of exact UTF-8 bytes "pm.w3e.owner_fact.v1\0"
  + hex(owner_method) + "\0" + hex(original_operation_id) + "\0" + hex(immutable_fact_id). hex is lowercase hexadecimal
  of exact UTF-8 bytes, no normalization; immutable_fact_id is the original accepted phase/journal entry ID, observation
  ID, detection ID or receipt fact, allocated once and durably preserved before use. Multiple facts in one operation
  use distinct original fact IDs, never clock/focus or retry counters. event_id is w3e@1: plus lowercase SHA-256
  of exact UTF-8 bytes "pm.event.backup.destination_changed.identity.v1\0" + scope_partition + "\0" + hex(server_id)
  + "\0" + hex(owner_operation_id). No numeric or timestamp value is serialized by this string-only identity recipe.

  Application idempotency_key is exactly CV-366 application@1:{hex(server_id)}:{hex(owner_operation_id)}. The Storage
  scope_partition is app. Adopt CV-317''s exact producer_semantic_digest fields and exclusions; sequence_id, observed_at_utc
  and persisted_at_utc come only from Storage and are excluded from caller semantic comparison. Preserve CV-366
  semantic hashes, SP-236 MessagePack physical bytes, CV-339 full-value bytes and SP-337 BLAKE3 addressing as distinct
  owner domains. Current number/format qualification uses the shared owner rule, never local number/timestamp code
  or a new 2^53 schema cap. An unrepresentable semantic digest route refuses before new event effects without narrowing
  the source schema.

  Idempotency/replay: same selected identity and semantic digest returns the immutable original result and first
  receipt; different semantic digest is idempotency_conflict; missing authoritative dedupe is dedupe_unavailable.
  Current writers/retries reject projector_replay_only as replay_only_not_appendable. Historical originals use their
  authenticated original schema/recipe even after live trust, state, route, source visibility or stricter format
  rules change, subject to current access/deletion/withdrawal checks. No original-provenance fallback to today''s
  recipe. Replay is only filtered derived history; it never dispatches a command, network test, notification, pairing,
  revocation, backup, restore, route activation, billing, timer or canonical write.

  Retention: retention_policy_ref=RP-AUTHORITY-INDEFINITE@1.0.0 (DL-453, E-CARDS-3 item 1.a, option A), kept permanently, application editions only, with no age or count expiry and no new count allowance; storage pressure refuses new history writes, and explicit application data deletion follows its existing authorized rules. Deleting the described object does not remove this separate history or keep the deleted content. Original source bodies, receipts and secrets keep their independent existing rules.
  The newly prepared custody/history/checkpoint values inherit this family assignment and cannot create a shorter
  lifetime or bypass dependency holds.

  Redaction/custody: BackupCoordinator on the actual Server holds the original accepted intent, complete before/after
  source, immutable owner result, pending event identity, source schema/recipe provenance and CV-339 original full-value
  append result. Events/history expose IDs, closed state codes, public fingerprints and access-checked non-secret
  refs only. No raw secret, password, recovery credential, QR/short code, callback/reusable URL, cookie, key, protected-auth
  browser content, absolute local path or original request content may enter payload, source manifest, logs or projection.
  Source values stay under their owner redaction and authorization; refs grant no access. Decode/recompute every
  source and digest from actual owner-held bytes and check all duplicated identity/currentness fields. Coherent
  BRS-031/033 capture includes pending/terminal custody, immutable source/result payloads, canonical EventRecord/commit
  frame, first receipt/dedupe and deletion/hold fences at one captured point. Do not copy derived history/checkpoints;
  rebuild after verified source restore. A missing member is disclosed, history stays unavailable and current effects
  stay fenced; restore never grants current authority.

  Consumer/checkpoint: newly authored projector.w3e.backup_destination_changed.history@1.0.0 and reader.w3e.backup_destination_changed.history@1.0.0
  serve Settings Backup & Restore Destinations and the shared New Project destination consumer. They project references
  to original history only, never recreate live domain authority. This exact family adopts SP-278 by name: use reader.storage.event_record_index@1.0.0
  with independently complete all-partition coverage, then filter exact event_type=backup.destination_changed, actual
  scope_partition and writer server_id. Verify actual source frame, schema, original custody and current read/deletion/withdrawal
  permission on every path. SP-1400 defines physical keys and exact closed values. Commit history rows plus checkpoint
  in one redb transaction with exact prior-value CAS; only proven nonmatches may skip. Persist the nine-field durable
  generic_read_token without redb_snapshot_id; each live read rejoins its own snapshot and verifies all ten live
  fields. Inclusive restart checks original last frame identity/end offset. Empty retained source, nonempty zero-match,
  stale and degraded stay distinct; unsupported/unavailable source never advances. Rebuild derives a fresh shadow
  generation from the actual CURRENT-selected survivors and atomically cuts over under owner maintenance exclusion;
  no source or receipt is repaired.

  Compatibility/withdrawal: no legacy writer or event alias is claimed for this newly authored family. Exact retained
  schema/version/recipe dispatch stays read-only; unknown versions are unavailable and never rewritten. Future changes
  require a versioned owner migration. A family withdrawal first fences its exact current append admission under
  writer exclusion, drains/resolves original pending appends and preserves original receipts; records a cutoff and
  invalidates reader/projection generation authority before ordinary disclosure/advance. A permitted historical-only
  reader must be separately bound to retained exact bytes and current access/deletion fences. Rebuild only after
  a complete admitted replacement source/generation is verified; atomic publication cannot reinterpret old payloads
  or reissue domain work. Source retention/deletion authority remains independent.

  Oracle plan: Plans/event_authority_w3e_oracle_plan.json#families/0 and ATS-1240/ATS-1241. Phase 2 (2026-11-13) runs the executable synthetic oracles of this family in scripts/pm_w3e_event_oracles.py; every refusal is one named single-predicate row of a generated Method B guard table (scripts/pm_w3e_table_*.py) proved by the gated shared scripts/pm_guard_isolation.py through scripts/pm-w3e-guard-proof.py, and rows no input can refuse first stay alone in their own table with a written proof. Numbers use the shared CV-1100/SP-1100 calls and timestamps the shared CV-1101 date_time with the owner profile of each field. At preparation before the 2026-11-18 registration, membership was ABSENT; native execution remains NOT_RUN.


  This family fixes its source authority_evidence roster to writer_fence, permission_or_service_authority, destination_mutation_receipt,
  reviewed_locator, repository_disposition. The owner, never a caller-supplied slot list, decides applicability
  from the exact original phase. writer_fence and permission_or_service_authority are always non-null genuine original
  evidence; other roles may be null only where that original phase has no such result. Verify every applicable role
  independently. No all-true flag, substituted receipt or matching hash supplies a missing role.


  Retention is decided above by the third retention sitting answers; Storage Case L-3 still supplies the hold and protection machinery, and original receipts and source records keep their own policies. No runtime Run
  is invented for a BackupRun or RestoreRun.


  change_kind is derived only from the genuine accepted create/update/remove owner result and joins the original
  source manifest. created proves original absence and a new record; updated proves exact changed before/after records;
  removed proves the original removal receipt, an existing before record and absent after record. On removed, destination_ref
  is null and the event generation is the last generation fenced by that original removal result, not a fabricated
  successor object. Removal does not delete a backup repository, revoke unrelated trust or erase historical receipts.
  No unchanged/failed result emits this event.

  Current membership (2026-11-18) — backup.destination_changed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: false
gui_classification_reason: Defines event data, source custody, replay and internal checkpoints; existing surfaces
  only.
depends_on:
- BRS-004
- BRS-018
- BRS-032
- CV-317
- CV-339
- SP-278
- SP-286
- SP-337
unblocks: []
acceptance_criteria:
- This exact family is registered; missing_event_registration refuses only an absent exact registration, and all other existing append checks still apply.
- Every stated join and refusal has a positive and a single-defect negative planned; native execution is NOT_RUN.
- Retention is unresolved where explicitly marked; no lifetime or deletion policy is inferred.
validation_surfaces:
- Plans/event_authority_w3e_oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_identity_custody_or_replay
reasoning_tier: high
context_scope: brs-1400_w3e_phase1
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- source_ref:decision:E-CARDS-2:9.a:A:2026-11-05
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/decision-answers/ANSWERS_E-CARDS-2_20261105.md
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/lanes/wave3/W3E-rows.jsonl
preserved_exact_tokens:
- prepared without admission
- RP-AUTHORITY-INDEFINITE@1.0.0
- SP-278
- SP-286
- CV-339
- SP-337
negative_constraints:
- Preparation itself grants no admission, registry family append, Decision Log entry or native execution claim.
- No independent number/timestamp implementation or retention decision.
```

### BRS-1401 - backup.state_changed prepared owner contract

```yaml
plan_unit_id: BRS-1401
unit_type: contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'Newly authored owner contract for backup.state_changed@1.0.0, prepared without admission before the 2026-11-18 registration, authorized
  only by deck 2 item 9.a A (DL-450). One original BackupRun phase change, not a repeated progress sample or a per-destination
  success extrapolated to the whole run.

  Search at base f9c5de6561dff0a53a48e530f2a5c6804a7e941d: exact literal name across 894 live Plans files found
  only this owner''s candidate list; no family-specific schema, producer/custody/checkpoint/withdrawal definition.
  The recorded per-family evidence is reports/event-authority-20261105/W3E-search.json. Reuse BRS-005, BRS-007,
  BRS-017, BRS-031, backup_restore_system_contracts.schema.json#/$defs/backup_run, CV-317, CV-339, SP-236, SP-278,
  SP-286 and SP-337; no sibling supplies a binding.

  Original source_evidence_ref resolves Plans/event_payloads/w3e/backup_state_changed.schema.json#/$defs/owner_fact,
  a newly authored closed immutable source manifest with original operation/fact IDs, actual Server/scope, complete
  existing-owner before/after records, original result and authority refs, and exact source schema/recipe. This
  object stays in owner-controlled SP-337 custody, not ordinary event bytes. Current source acceptance verifies
  genuine owner issuance and every independently required authority; rehashing a substituted snapshot is insufficient.
  Historical lookup authenticates retained provenance and does not reacquire expired live authority. Payload: Plans/event_payloads/w3e/backup_state_changed.schema.json,
  logical schema_id pm.event_payload.backup.state_changed.v1, version 1.0.0. Its closed root has required fields
  schema_id, schema_version, scope_kind, project_id, server_id, owner_operation_id, source_custody_ref, source_evidence_ref,
  backup_run_id, backup_id, backup_type, prior_state, state, phase_journal_ref, manifest_ref, verification_receipt_ref.
  Only the listed fields are permitted. Current payload/envelope/owner source scope and every subject identity must
  join exactly. Only actual Project Backup/in-place/selective/as_new Project operations use project scope; one Project
  per event. Full Server operations use application and null project_id; multi-Project content is referenced from
  the manifest, not multiplied into synthetic Project events. Server ID is actual owner/writer identity, not a URL/label,
  chosen UI context or an observed unverified identity. Select current BackupRun v2 and its immutable phase-journal
  entry. Enforce the BRS-005 phase order and actual restart-convergence receipt. completed requires complete capture,
  every destination committed and non-null manifest; partial/failed/cancelled preserve their failure evidence. Capture,
  destination upload, integrity level and restore test remain independent. Retrying a phase reuses its original
  journal entry; a genuinely new phase has its own accepted entry. Project Backup has its one actual Project; Full
  Server Backup is application scope even when it includes Projects. No synthetic runtime run_id is created.

  Producer: the sole newly authored BackupCoordinator.backup_phase_commit@1.0.0 method of the existing domain owner.
  It consumes the original accepted owner operation and immutable journal/observation/detection fact, never a caller
  success assertion. Revalidate schema, exact source/current generations, permission and writer lease before the
  existing domain effect; settle the original domain commit/readback and the ref-only canonical pending event intent.
  Before any append, require this family''s exact registry/version/scope and retention admission. Return missing_event_registration only while that exact registration is absent; leave existing command expected_event_types=[] and independent owner receipts unchanged on that refusal. Registration alone does not satisfy retention or the other existing append checks.
  No transport action or view refresh becomes an event source.

  For this family adopt SP-286 and CV-339 by name, including current strict full-value v2 resolver and SP-336/SP-347
  issuance rules. After domain source commit, store the exact semantic input and original owner result under SP-1401;
  append the exact EventRecord through CV-317/Case L-5 and SP-236. Resolve first full-value receipt custody before
  marking pending state settled or publishing event-backed terminal history. Use barrier durability where the existing
  authority/approval/outbox contract requires it. A late event refusal never undoes or fabricates an earlier independently
  settled domain action. Crash/retry starts by resolving the original source and pending intent, then the original
  append result; unavailable original evidence is recovery_required/unavailable, not a new operation. A
  recovery_required custody row leaves that state only as the W3E custody paragraph of Plans/storage-plan.md states.

  Identity: owner_operation_id is family-operation@1: plus lowercase SHA-256 of exact UTF-8 bytes "pm.w3e.owner_fact.v1\0"
  + hex(owner_method) + "\0" + hex(original_operation_id) + "\0" + hex(immutable_fact_id). hex is lowercase hexadecimal
  of exact UTF-8 bytes, no normalization; immutable_fact_id is the original accepted phase/journal entry ID, observation
  ID, detection ID or receipt fact, allocated once and durably preserved before use. Multiple facts in one operation
  use distinct original fact IDs, never clock/focus or retry counters. event_id is w3e@1: plus lowercase SHA-256
  of exact UTF-8 bytes "pm.event.backup.state_changed.identity.v1\0" + scope_partition + "\0" + hex(server_id) +
  "\0" + hex(owner_operation_id). No numeric or timestamp value is serialized by this string-only identity recipe.

  Application idempotency_key is exactly CV-366 application@1:{hex(server_id)}:{hex(owner_operation_id)}. Project
  key is project@1:{hex(server_id)}:{hex(project_id)}:{hex(owner_operation_id)} in Storage''s project~base64url
  partition, not a raw Project ID; the partition encoder is unchanged. Adopt CV-317''s exact producer_semantic_digest
  fields and exclusions; sequence_id, observed_at_utc and persisted_at_utc come only from Storage and are excluded
  from caller semantic comparison. Preserve CV-366 semantic hashes, SP-236 MessagePack physical bytes, CV-339 full-value
  bytes and SP-337 BLAKE3 addressing as distinct owner domains. Current number/format qualification uses the shared
  owner rule, never local number/timestamp code or a new 2^53 schema cap. An unrepresentable semantic digest route
  refuses before new event effects without narrowing the source schema.

  Idempotency/replay: same selected identity and semantic digest returns the immutable original result and first
  receipt; different semantic digest is idempotency_conflict; missing authoritative dedupe is dedupe_unavailable.
  Current writers/retries reject projector_replay_only as replay_only_not_appendable. Historical originals use their
  authenticated original schema/recipe even after live trust, state, route, source visibility or stricter format
  rules change, subject to current access/deletion/withdrawal checks. No original-provenance fallback to today''s
  recipe. Replay is only filtered derived history; it never dispatches a command, network test, notification, pairing,
  revocation, backup, restore, route activation, billing, timer or canonical write.

  Retention: Project editions take retention_policy_ref=RP-OPERATIONAL-2555D@1.0.0 under the Storage Project first-save anchor adapter (each entry starts its clock at its own saved state change), sharing the existing 2,000,000-entry seven-year Project allowance; application editions take retention_policy_ref=RP-OPERATIONAL-SECURITY-APPLICATION-2555D@1.0.0 in the one separate 2,000,000-entry application allowance app:operational_security (DL-455, E-CARDS-3 item 3.a, option A), seven years (220,752,000 seconds) from the original saved change, never restarted by retry, reprocessing or restore. The application policy object is defined on main (Plans/storage-plan.md third-sitting retention assignments) and arrives on this lane with the batch-3 rebase. Original source bodies, receipts and secrets keep their independent existing rules.
  The newly prepared custody/history/checkpoint values inherit this family assignment and cannot create a shorter
  lifetime or bypass dependency holds.

  Redaction/custody: BackupCoordinator on the actual Server holds the original accepted intent, complete before/after
  source, immutable owner result, pending event identity, source schema/recipe provenance and CV-339 original full-value
  append result. Events/history expose IDs, closed state codes, public fingerprints and access-checked non-secret
  refs only. No raw secret, password, recovery credential, QR/short code, callback/reusable URL, cookie, key, protected-auth
  browser content, absolute local path or original request content may enter payload, source manifest, logs or projection.
  Source values stay under their owner redaction and authorization; refs grant no access. Decode/recompute every
  source and digest from actual owner-held bytes and check all duplicated identity/currentness fields. Coherent
  BRS-031/033 capture includes pending/terminal custody, immutable source/result payloads, canonical EventRecord/commit
  frame, first receipt/dedupe and deletion/hold fences at one captured point. Do not copy derived history/checkpoints;
  rebuild after verified source restore. A missing member is disclosed, history stays unavailable and current effects
  stay fenced; restore never grants current authority.

  Consumer/checkpoint: newly authored projector.w3e.backup_state_changed.history@1.0.0 and reader.w3e.backup_state_changed.history@1.0.0
  serve Backup History and the one BRS-031 backup-status projection. They project references to original history
  only, never recreate live domain authority. This exact family adopts SP-278 by name: use reader.storage.event_record_index@1.0.0
  with independently complete all-partition coverage, then filter exact event_type=backup.state_changed, actual
  scope_partition and writer server_id. Verify actual source frame, schema, original custody and current read/deletion/withdrawal
  permission on every path. SP-1401 defines physical keys and exact closed values. Commit history rows plus checkpoint
  in one redb transaction with exact prior-value CAS; only proven nonmatches may skip. Persist the nine-field durable
  generic_read_token without redb_snapshot_id; each live read rejoins its own snapshot and verifies all ten live
  fields. Inclusive restart checks original last frame identity/end offset. Empty retained source, nonempty zero-match,
  stale and degraded stay distinct; unsupported/unavailable source never advances. Rebuild derives a fresh shadow
  generation from the actual CURRENT-selected survivors and atomically cuts over under owner maintenance exclusion;
  no source or receipt is repaired.

  Compatibility/withdrawal: no legacy writer or event alias is claimed for this newly authored family. Exact retained
  schema/version/recipe dispatch stays read-only; unknown versions are unavailable and never rewritten. Future changes
  require a versioned owner migration. A family withdrawal first fences its exact current append admission under
  writer exclusion, drains/resolves original pending appends and preserves original receipts; records a cutoff and
  invalidates reader/projection generation authority before ordinary disclosure/advance. A permitted historical-only
  reader must be separately bound to retained exact bytes and current access/deletion fences. Rebuild only after
  a complete admitted replacement source/generation is verified; atomic publication cannot reinterpret old payloads
  or reissue domain work. Source retention/deletion authority remains independent.

  Oracle plan: Plans/event_authority_w3e_oracle_plan.json#families/1 and ATS-1240/ATS-1241. Phase 2 (2026-11-13) runs the executable synthetic oracles of this family in scripts/pm_w3e_event_oracles.py; every refusal is one named single-predicate row of a generated Method B guard table (scripts/pm_w3e_table_*.py) proved by the gated shared scripts/pm_guard_isolation.py through scripts/pm-w3e-guard-proof.py, and rows no input can refuse first stay alone in their own table with a written proof. Numbers use the shared CV-1100/SP-1100 calls and timestamps the shared CV-1101 date_time with the owner profile of each field. At preparation before the 2026-11-18 registration, membership was ABSENT; native execution remains NOT_RUN.


  This family fixes its source authority_evidence roster to writer_fence, permission_or_service_authority, phase_journal_entry,
  capture_barrier, destination_attempt_set, verification_result. The owner, never a caller-supplied slot list, decides
  applicability from the exact original phase. writer_fence and permission_or_service_authority are always non-null
  genuine original evidence; other roles may be null only where that original phase has no such result. Verify every
  applicable role independently. No all-true flag, substituted receipt or matching hash supplies a missing role.


  Retention is decided above by the third retention sitting answers; Storage Case L-3 still supplies the hold and protection machinery, and original receipts and source records keep their own policies. No runtime Run
  is invented for a BackupRun or RestoreRun.

  Current membership (2026-11-18) — backup.state_changed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: false
gui_classification_reason: Defines event data, source custody, replay and internal checkpoints; existing surfaces
  only.
depends_on:
- BRS-005
- BRS-007
- BRS-017
- BRS-031
- CV-317
- CV-339
- SP-278
- SP-286
- SP-337
unblocks: []
acceptance_criteria:
- This exact family is registered; missing_event_registration refuses only an absent exact registration, and all other existing append checks still apply.
- Every stated join and refusal has a positive and a single-defect negative planned; native execution is NOT_RUN.
- Retention is unresolved where explicitly marked; no lifetime or deletion policy is inferred.
validation_surfaces:
- Plans/event_authority_w3e_oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_identity_custody_or_replay
reasoning_tier: high
context_scope: brs-1401_w3e_phase1
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- source_ref:decision:E-CARDS-2:9.a:A:2026-11-05
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/decision-answers/ANSWERS_E-CARDS-2_20261105.md
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/lanes/wave3/W3E-rows.jsonl
preserved_exact_tokens:
- prepared without admission
- RP-OPERATIONAL-2555D@1.0.0
- SP-278
- SP-286
- CV-339
- SP-337
negative_constraints:
- Preparation itself grants no admission, registry family append, Decision Log entry or native execution claim.
- No independent number/timestamp implementation or retention decision.
```

### BRS-1410 - restore.state_changed prepared owner contract

```yaml
plan_unit_id: BRS-1410
unit_type: contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'Newly authored owner contract for restore.state_changed@1.0.0, prepared without admission before the 2026-11-18 registration, authorized
  only by deck 2 item 9.a A (DL-450). One original mutating RestoreRun phase change; browse/retrieve/verify-only
  never becomes a RestoreRun mode.

  Search at base f9c5de6561dff0a53a48e530f2a5c6804a7e941d: exact literal name across 894 live Plans files found
  only this owner''s candidate list; no family-specific schema, producer/custody/checkpoint/withdrawal definition.
  The recorded per-family evidence is reports/event-authority-20261105/W3E-search.json. Reuse BRS-006, BRS-007,
  BRS-019, BRS-023, BRS-033, backup_restore_system_contracts.schema.json#/$defs/restore_run, CV-317, CV-339, SP-236,
  SP-278, SP-286 and SP-337; no sibling supplies a binding.

  Original source_evidence_ref resolves Plans/event_payloads/w3e/restore_state_changed.schema.json#/$defs/owner_fact,
  a newly authored closed immutable source manifest with original operation/fact IDs, actual Server/scope, complete
  existing-owner before/after records, original result and authority refs, and exact source schema/recipe. This
  object stays in owner-controlled SP-337 custody, not ordinary event bytes. Current source acceptance verifies
  genuine owner issuance and every independently required authority; rehashing a substituted snapshot is insufficient.
  Historical lookup authenticates retained provenance and does not reacquire expired live authority. Payload: Plans/event_payloads/w3e/restore_state_changed.schema.json,
  logical schema_id pm.event_payload.restore.state_changed.v1, version 1.0.0. Its closed root has required fields
  schema_id, schema_version, scope_kind, project_id, server_id, owner_operation_id, source_custody_ref, source_evidence_ref,
  restore_run_id, mode, prior_state, state, phase_journal_ref, restore_receipt_ref, preview_receipt_ref. Only the
  listed fields are permitted. Current payload/envelope/owner source scope and every subject identity must join
  exactly. Only actual Project Backup/in-place/selective/as_new Project operations use project scope; one Project
  per event. Full Server operations use application and null project_id; multi-Project content is referenced from
  the manifest, not multiplied into synthetic Project events. Server ID is actual owner/writer identity, not a URL/label,
  chosen UI context or an observed unverified identity. Resolve current RestoreRun v2 and the exact original phase
  entry. Apply manifest/compatibility/preview/approval, BRS-023 recovery point or narrowly validated emergency consent,
  quarantined staging, staged verification, identity/credential/source resolution and quiesce before activation;
  rebuild and post-verify before complete. Atomic activation or its owned journal governs uncertain outcome. as_new
  rewrites internal identities and grants no external forge/trust authority; server_full is application scope. Restore
  never revives sessions, credentials, public routes, Goals or schedules. Full restore keeps those paused and separately
  revalidated. Rollback is offered only with a real recovery point.

  Producer: the sole newly authored BackupCoordinator.restore_phase_commit@1.0.0 method of the existing domain owner.
  It consumes the original accepted owner operation and immutable journal/observation/detection fact, never a caller
  success assertion. Revalidate schema, exact source/current generations, permission and writer lease before the
  existing domain effect; settle the original domain commit/readback and the ref-only canonical pending event intent.
  Before any append, require this family''s exact registry/version/scope and retention admission. Return missing_event_registration only while that exact registration is absent; leave existing command expected_event_types=[] and independent owner receipts unchanged on that refusal. Registration alone does not satisfy retention or the other existing append checks.
  No transport action or view refresh becomes an event source.

  For this family adopt SP-286 and CV-339 by name, including current strict full-value v2 resolver and SP-336/SP-347
  issuance rules. After domain source commit, store the exact semantic input and original owner result under SP-1410;
  append the exact EventRecord through CV-317/Case L-5 and SP-236. Resolve first full-value receipt custody before
  marking pending state settled or publishing event-backed terminal history. Use barrier durability where the existing
  authority/approval/outbox contract requires it. A late event refusal never undoes or fabricates an earlier independently
  settled domain action. Crash/retry starts by resolving the original source and pending intent, then the original
  append result; unavailable original evidence is recovery_required/unavailable, not a new operation. A
  recovery_required custody row leaves that state only as the W3E custody paragraph of Plans/storage-plan.md states.

  Identity: owner_operation_id is family-operation@1: plus lowercase SHA-256 of exact UTF-8 bytes "pm.w3e.owner_fact.v1\0"
  + hex(owner_method) + "\0" + hex(original_operation_id) + "\0" + hex(immutable_fact_id). hex is lowercase hexadecimal
  of exact UTF-8 bytes, no normalization; immutable_fact_id is the original accepted phase/journal entry ID, observation
  ID, detection ID or receipt fact, allocated once and durably preserved before use. Multiple facts in one operation
  use distinct original fact IDs, never clock/focus or retry counters. event_id is w3e@1: plus lowercase SHA-256
  of exact UTF-8 bytes "pm.event.restore.state_changed.identity.v1\0" + scope_partition + "\0" + hex(server_id)
  + "\0" + hex(owner_operation_id). No numeric or timestamp value is serialized by this string-only identity recipe.

  Application idempotency_key is exactly CV-366 application@1:{hex(server_id)}:{hex(owner_operation_id)}. Project
  key is project@1:{hex(server_id)}:{hex(project_id)}:{hex(owner_operation_id)} in Storage''s project~base64url
  partition, not a raw Project ID; the partition encoder is unchanged. Adopt CV-317''s exact producer_semantic_digest
  fields and exclusions; sequence_id, observed_at_utc and persisted_at_utc come only from Storage and are excluded
  from caller semantic comparison. Preserve CV-366 semantic hashes, SP-236 MessagePack physical bytes, CV-339 full-value
  bytes and SP-337 BLAKE3 addressing as distinct owner domains. Current number/format qualification uses the shared
  owner rule, never local number/timestamp code or a new 2^53 schema cap. An unrepresentable semantic digest route
  refuses before new event effects without narrowing the source schema.

  Idempotency/replay: same selected identity and semantic digest returns the immutable original result and first
  receipt; different semantic digest is idempotency_conflict; missing authoritative dedupe is dedupe_unavailable.
  Current writers/retries reject projector_replay_only as replay_only_not_appendable. Historical originals use their
  authenticated original schema/recipe even after live trust, state, route, source visibility or stricter format
  rules change, subject to current access/deletion/withdrawal checks. No original-provenance fallback to today''s
  recipe. Replay is only filtered derived history; it never dispatches a command, network test, notification, pairing,
  revocation, backup, restore, route activation, billing, timer or canonical write.

  Retention: Project editions take retention_policy_ref=RP-OPERATIONAL-2555D@1.0.0 under the Storage Project first-save anchor adapter (each entry starts its clock at its own saved state change), sharing the existing 2,000,000-entry seven-year Project allowance; application editions take retention_policy_ref=RP-OPERATIONAL-SECURITY-APPLICATION-2555D@1.0.0 in the one separate 2,000,000-entry application allowance app:operational_security (DL-455, E-CARDS-3 item 3.a, option A), seven years (220,752,000 seconds) from the original saved change, never restarted by retry, reprocessing or restore. The application policy object is defined on main (Plans/storage-plan.md third-sitting retention assignments) and arrives on this lane with the batch-3 rebase. Original source bodies, receipts and secrets keep their independent existing rules.
  The newly prepared custody/history/checkpoint values inherit this family assignment and cannot create a shorter
  lifetime or bypass dependency holds.

  Redaction/custody: BackupCoordinator on the actual Server holds the original accepted intent, complete before/after
  source, immutable owner result, pending event identity, source schema/recipe provenance and CV-339 original full-value
  append result. Events/history expose IDs, closed state codes, public fingerprints and access-checked non-secret
  refs only. No raw secret, password, recovery credential, QR/short code, callback/reusable URL, cookie, key, protected-auth
  browser content, absolute local path or original request content may enter payload, source manifest, logs or projection.
  Source values stay under their owner redaction and authorization; refs grant no access. Decode/recompute every
  source and digest from actual owner-held bytes and check all duplicated identity/currentness fields. Coherent
  BRS-031/033 capture includes pending/terminal custody, immutable source/result payloads, canonical EventRecord/commit
  frame, first receipt/dedupe and deletion/hold fences at one captured point. Do not copy derived history/checkpoints;
  rebuild after verified source restore. A missing member is disclosed, history stays unavailable and current effects
  stay fenced; restore never grants current authority.

  Consumer/checkpoint: newly authored projector.w3e.restore_state_changed.history@1.0.0 and reader.w3e.restore_state_changed.history@1.0.0
  serve Restore History/preview/result Details and shared backup status. They project references to original history
  only, never recreate live domain authority. This exact family adopts SP-278 by name: use reader.storage.event_record_index@1.0.0
  with independently complete all-partition coverage, then filter exact event_type=restore.state_changed, actual
  scope_partition and writer server_id. Verify actual source frame, schema, original custody and current read/deletion/withdrawal
  permission on every path. SP-1410 defines physical keys and exact closed values. Commit history rows plus checkpoint
  in one redb transaction with exact prior-value CAS; only proven nonmatches may skip. Persist the nine-field durable
  generic_read_token without redb_snapshot_id; each live read rejoins its own snapshot and verifies all ten live
  fields. Inclusive restart checks original last frame identity/end offset. Empty retained source, nonempty zero-match,
  stale and degraded stay distinct; unsupported/unavailable source never advances. Rebuild derives a fresh shadow
  generation from the actual CURRENT-selected survivors and atomically cuts over under owner maintenance exclusion;
  no source or receipt is repaired.

  Compatibility/withdrawal: no legacy writer or event alias is claimed for this newly authored family. Exact retained
  schema/version/recipe dispatch stays read-only; unknown versions are unavailable and never rewritten. Future changes
  require a versioned owner migration. A family withdrawal first fences its exact current append admission under
  writer exclusion, drains/resolves original pending appends and preserves original receipts; records a cutoff and
  invalidates reader/projection generation authority before ordinary disclosure/advance. A permitted historical-only
  reader must be separately bound to retained exact bytes and current access/deletion fences. Rebuild only after
  a complete admitted replacement source/generation is verified; atomic publication cannot reinterpret old payloads
  or reissue domain work. Source retention/deletion authority remains independent.

  Oracle plan: Plans/event_authority_w3e_oracle_plan.json#families/10 and ATS-1240/ATS-1241. Phase 2 (2026-11-13) runs the executable synthetic oracles of this family in scripts/pm_w3e_event_oracles.py; every refusal is one named single-predicate row of a generated Method B guard table (scripts/pm_w3e_table_*.py) proved by the gated shared scripts/pm_guard_isolation.py through scripts/pm-w3e-guard-proof.py, and rows no input can refuse first stay alone in their own table with a written proof. Numbers use the shared CV-1100/SP-1100 calls and timestamps the shared CV-1101 date_time with the owner profile of each field. At preparation before the 2026-11-18 registration, membership was ABSENT; native execution remains NOT_RUN.


  This family fixes its source authority_evidence roster to writer_fence, permission_or_service_authority, phase_journal_entry,
  preview, approval, recovery_prerequisite, staged_verification, identity_resolution, credential_resolution, source_location_resolution,
  activation, derived_rebuild, post_restore_verification, cache_invalidation. The owner, never a caller-supplied
  slot list, decides applicability from the exact original phase. writer_fence and permission_or_service_authority
  are always non-null genuine original evidence; other roles may be null only where that original phase has no such
  result. Verify every applicable role independently. No all-true flag, substituted receipt or matching hash supplies
  a missing role.


  Retention is decided above by the third retention sitting answers; Storage Case L-3 still supplies the hold and protection machinery, and original receipts and source records keep their own policies. No runtime Run
  is invented for a BackupRun or RestoreRun.

  Current membership (2026-11-18) — restore.state_changed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.'
gui_related: false
gui_classification_reason: Defines event data, source custody, replay and internal checkpoints; existing surfaces
  only.
depends_on:
- BRS-006
- BRS-007
- BRS-019
- BRS-023
- BRS-033
- CV-317
- CV-339
- SP-278
- SP-286
- SP-337
unblocks: []
acceptance_criteria:
- This exact family is registered; missing_event_registration refuses only an absent exact registration, and all other existing append checks still apply.
- Every stated join and refusal has a positive and a single-defect negative planned; native execution is NOT_RUN.
- Retention is unresolved where explicitly marked; no lifetime or deletion policy is inferred.
validation_surfaces:
- Plans/event_authority_w3e_oracle_plan.json
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_identity_custody_or_replay
reasoning_tier: high
context_scope: brs-1410_w3e_phase1
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- source_ref:decision:E-CARDS-2:9.a:A:2026-11-05
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/decision-answers/ANSWERS_E-CARDS-2_20261105.md
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/lanes/wave3/W3E-rows.jsonl
preserved_exact_tokens:
- prepared without admission
- RP-OPERATIONAL-2555D@1.0.0
- SP-278
- SP-286
- CV-339
- SP-337
negative_constraints:
- Preparation itself grants no admission, registry family append, Decision Log entry or native execution claim.
- No independent number/timestamp implementation or retention decision.
```

## 4. Integration Surfaces

### 4.1 Canonical command families requiring central integration

Root integration must reconcile/register these exact IDs:

`cmd.backup.destination.add`, `cmd.backup.destination.update`, `cmd.backup.destination.test`, `cmd.backup.destination.remove`, `cmd.backup.policy.update`, `cmd.backup.project.create`, `cmd.backup.server.create`, `cmd.backup.cancel`, `cmd.backup.retry`, `cmd.backup.verify`, `cmd.backup.test_restore`, `cmd.backup.browse`, `cmd.backup.delete`, `cmd.backup.protect`, `cmd.backup.open_history`, `cmd.backup.open_details`, `cmd.restore.preview`, `cmd.restore.project_in_place`, `cmd.restore.project_as_new`, `cmd.restore.selective`, `cmd.restore.server_full`, `cmd.restore.cancel`, `cmd.restore.retry`, `cmd.restore.rollback`, `cmd.restore.open_details`.

The post-integration admission adds exactly these 17 Backup-owned primaries:

`cmd.backup.destination.discover`, `cmd.backup.retention.preview`, `cmd.backup.prune`, `cmd.backup.unlock`, `cmd.backup.file.download`, `cmd.backup.extract`, `cmd.backup.file.compare`, `cmd.backup.export`, `cmd.backup.archive.retrieve`, `cmd.backup.recovery_key.export`, `cmd.backup.recovery_key.copy`, `cmd.backup.recovery_key.print`, `cmd.backup.recovery_key.test`, `cmd.backup.recovery_key.acknowledge_saved`, `cmd.backup.recovery_key.rotate`, `cmd.backup.recovery_key.reencrypt`, `cmd.backup.history.complete`.

Destructive restore requests bind target identities/generations, manifest and preview receipt, expected policy/revision, idempotency/correlation, permission/FileSafe/confirmation, and the BRS-023 recovery prerequisite. Rollback still requires an actual `RecoveryPointReceipt`. Secret selection and recovery credentials use protected input channels and never ordinary command payload/history.

`Plans/backup_restore_system_contracts.schema.json` now defines one generic discriminated `BackupRestoreCommandRequest`, `BackupRestoreCommandResult`, `BackupRestoreCommandError`, and `BackupRestoreCommandAvailability` family over exactly these 42 IDs. The conditional request branches require currentness for every action; repository/destination/policy revisions; exact snapshot/capture-set/RecoverySet/run/preview identities; target Server/Project/Host/Environment/Client and family fields; protected-channel refs for unlock/key actions; retention candidate hash/lease/confirmation for prune; archive consent; and the BRS-023 recovery prerequisite plus approval, confirmation, and preview-currentness receipts for mutating restores. The `cmd.backup.verify` branch additionally requires exactly one depth selection — a direct `verification_depth` (`structural`, `sampled_data`, `full_data`) or an owner-resolved verification plan selector with plan revision and currentness — bound to the immutable `backup_id`/`snapshot_id` selection and a typed `BackupVerificationAdmission` record that the owner resolves and revalidates before effect (BRS-030). `verification_policy` (`required` versus `best_effort_with_unverified_terminal`) governs terminal handling only and never selects depth. Full Server secret portability remains explicit opt-in and reference-only through encrypted `PortableSecretEnvelope`; repository recovery uses redacted `RecoverySetPublicRecord` plus protected key-delivery refs. Raw keys, passwords, tokens, cookies, auth URLs/codes, callback/session material, protected-browser content, and foreign absolute paths are not ordinary command fields.

These are static owner contracts only. All 42 command-catalog rows and their consumer/reverse rows must agree centrally; Event Authority admissions, native sole handlers, executable production wiring, real destination adapters, backup bytes, restore/rollback/quarantine execution, protected key delivery, and raw runtime receipts remain absent. A schema-valid command therefore remains `handler_unavailable` when its exact native registration or runtime prerequisite is missing. `expected_event_types=[]` remains mandatory until Event Authority separately admits an exact event and payload.

### 4.2 Normal and advanced UI

Normal Data Backup and Retention overview is exactly:

- `Automatic Backups On / Off`
- explicit `Server` or `Project:{id}` scope and `Protected data`: each part the backup covers, such as project files and version history, with a switch for each part that can be left out. A switch changes nothing by itself. It opens the review of what would be missing (BRS-002), and the change counts only once the person accepts it;
- destination cards and `Encryption enabled`;
- `Last complete remote backup <receipt time>`, verification level/time, Recovery Kit status, and (BRS-031, DL-270) the last verified backup with its time and last event plus what a restore from it would lose; and
- `[Back Up Now] [Restore…] [Add Destination]`.

Detail areas are History and Browse; Destinations; Schedule/Retention/Holds; Recovery and Keys; and Advanced/Diagnostics. They contain destination capability/auth and independent decrypt readiness, the accepted Projects/data/source coverage in full (it is changed on the overview), schedule and retention, encryption and portable-secret selection, Recovery Kit custody, verification/test restore, history/failures/storage use, manifest/receipt drill-through, quarantine, rollback, and diagnostics. Project cards remain compact and show only relevant last-complete/attention state.

Truthful states include `Backup Needs Attention`, `Backing up`, `Waiting for source`, `Last complete remote backup`, `Structure verified`, `Full data read verified`, `Restore drill passed`, `Restore awaiting approval`, `Restore blocked`, `Rollback available`, and `Recovery required`. Account readiness and recovery-key unlock readiness are independent. Percent is shown only with a defendable denominator.

### 4.3 Central files intentionally not edited here

The parent/root lane must integrate:

- index/Crosswalk/DRY owner routing;
- exact command/UI catalog rows that consume the typed owner contracts without duplicating them;
- Event Authority entries and payload refs;
- receipt/event Contracts and storage value/retention/redaction/migration registrations;
- one sole handler and production wiring row per command plus reverse coverage;
- Settings manager/search and Onboarding/Doctor projections; and
- PlanUnit index/governance refresh only after live owner files and central integrations stabilize.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.production.json

## 5. Validation And Acceptance

| Matrix | Required positive coverage | Required negative/failure coverage |
|---|---|---|
| Product discrimination | all four products and distinct receipts/routes | internal recovery/Settings/Sync/MigrationReceipt accepted as portable backup |
| Boundaries | one Project, selected multi-Vault Full Server, exact global families | unrelated Project mutation, omitted family, inconsistent generations |
| Destination/policy | online, resumable, protected, retention and capability tests | offline, partial write, delete failure, immutable/hold violation, capacity exhaustion |
| Secrets | default exclusion, explicit selection, encrypted envelope, external refs | raw keychain/CLI profile/callback/session/log/event/Chat/Usage exposure |
| Backup state | full phase lifecycle, verification, cancel/retry | kill/ENOSPC/EIO at every phase, missing journal, false complete, last-good deletion |
| Restore modes and browse | four mutating modes as_new/in_place/selective/server_full; orthogonal settings strategy; separate browse/retrieve | identity collision, invalid family, browse activation, unverified activation |
| Safety/rollback | preview, approval, recovery point, quarantine, staged verify, derived rebuild | missing recovery point, corrupt/stale manifest, failed post-verify, rollback failure |
| Readiness | all four exact classifications with fresh evidence | restored manifest or definition alone labeled Ready |
| Commands/wiring | one handler, schema, permission, receipt/event, focus return, native/web parity | private handler, stale revision, missing confirmation, secret route, unexpected event |
| Performance/accessibility | bounded queues/caches, lazy history, old hardware, keyboard/focus/reduced motion | eager all-history hydration, clipped controls, fabricated determinate percent |

End-to-end acceptance includes a destructive test restore into isolated targets and verified recovery/rollback receipts. A manifest parse or hash-only check is not a successful restore drill.

## 6. Plan-To-Node Readiness

| Area | Canonical classification | Required before node-ready |
|---|---|---|
| Owner placement and PlanUnits | `specified` | Central owner map and PlanUnit index integration |
| Record/receipt schemas and fixtures | `specified_static` | Fixture validation plus Contracts/storage/event/command integration |
| Command request/result/error/availability schema | `specified_static` | Central catalog adoption plus native handler and production wiring |
| Commands/events/handlers/wiring | `blocked_integration_missing` | Central registration, sole handlers, production rows, reverse coverage |
| Destination families, engine/repository encryption, OAuth release gates, and portable-secret crypto | `specified_boundary_not_implemented` | Approved adapters/registrations/security profiles and real runtime evidence |
| Backup and restore runtime | `not_implemented_or_proven` | Full phase/failure/migration/restore drills with raw receipts |
| Readiness/certification | `blocked_runtime_certification_incomplete` | Governed runtime lifecycle and clean-room closure including PNC-019 |

All BRS PlanUnits are Plans-only. They create no WorkNodes, NodeSeeds, executable queues, implementation, backup generation, restore mutation, readiness, or certification.

## 7. Deferred, Retired, Compatibility, And Non-Goals

- The eleven destination families and the new-policy daily 7/4/6 seed are fixed here. Exact engine/transport version selection, provider-specific proven capability state, schedule widget vocabulary, RPO/RTO product claims, optional test-restore cadence, OAuth approvals/registrations, and crypto-suite release admission remain downstream implementation/security/release-owner integrations. The schema uses stable adapter, auth-owner, release-gate, and security-profile refs rather than inventing provider readiness.
- Internal `backup:{backup_id}`, `recovery/`, `restore-points/`, Sync bundles, Settings snapshots, storage `MigrationReceipt`, JSON/JSONL export, and concept fixtures are not Full Server Backup or Project Backup.
- Raw OS keychain/Credential Manager bytes, default CLI-profile payloads, cookies, machine-bound identities, live runtime, device geometry, and rebuildable indexes remain excluded by default. Derived indexes, Jujutsu history indexes included, are never captured in a backup (BRS-031, DL-270); BRS-021 rebuilds them from native history on restore, and correctness-critical rebuild in the isolated drill and complete native closure proof remain mandatory.
- Restore does not silently install tools, authenticate profiles, administer external secret systems, choose new source paths, or claim unavailable integrations Ready.
- Automatic writable multi-Server failover and live-database replication are rejected.
- Static schemas/fixtures and Plans do not authorize production deletion, restore, key rotation, backup retention, or governance seal.

## 8. Source Lineage And Governance

This owner compiles the user-authorized Full Server Backup/Restore scope normalized in the 2026-08-31 Server register, especially B01-B18, G01-G14, and V01/V07-V12. The earlier `Plans/Backup_Restore_System.md`/`BRS` proposal was not self-authorizing; this owner lane explicitly adjudicates it now while preserving Storage, Settings, Project Move, credentials/security, Commands, Events, and GUI boundaries.

Primary lineage:

- `08_UPDATES_BACKUP_RESTORE.md`
- `09_UPDATES_BACKUP_RESTORE_CONTRACT.md`
- `backbone_v5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md`
- `B5/09_UPDATES_BACKUP_RESTORE_CONTRACT.md`
- `04_STORAGE_AND_PROJECT_VAULT_MIGRATION.md`
- `B5/22_SECURITY_AND_FAILURE_TEST_MATRIX.md`
- `10_COMMAND_EVENT_RECEIPT_CENSUS.md`

This compile does not edit central commands/events/contracts/storage registries/wiring, generated shards/evidence, PlanUnit indexes, Spec Lock, auto decisions, or runtime implementation. Structural/schema success is not backup-drill, recovery, security, performance, native-platform, visual, readiness, completeness, or certification proof.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Decision_Policy.md, Gate:PNC-019

## Central Sole Future Handler Binding Addendum - 2026-09-01

This owner adjudicates exactly 41 primary commands that require future native Backup/Restore handlers: the earlier 24 bindings plus the 17 post-integration admissions below. `cmd.restore.preview` retains its already-adjudicated sole target `handlers::backup_restore::preview_restore`, making exactly 42 Backup/Restore primary commands overall. The table is the sole future-route authority; it does not prove a dispatcher, executable handler, durable effect, provider capability, protected key channel, native Slint surface, security result, or runtime certification. Every command remains `handler_unavailable` until source-hashed native evidence closes its typed availability, permission, receipt/ObservableWork, failure, currentness, idempotency, restart, race, accessibility, and reverse-GUI obligations.

| Command | Sole future handler | Request -> result | Error / permission |
|---|---|---|---|
| `cmd.backup.browse` | `handlers::backup_restore::backup_browse` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.cancel` | `handlers::backup_restore::backup_cancel` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.delete` | `handlers::backup_restore::backup_delete` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.destination.add` | `handlers::backup_restore::backup_destination_add` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.destination.remove` | `handlers::backup_restore::backup_destination_remove` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.destination.test` | `handlers::backup_restore::backup_destination_test` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.destination.update` | `handlers::backup_restore::backup_destination_update` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.open_details` | `handlers::backup_restore::backup_open_details` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.open_history` | `handlers::backup_restore::backup_open_history` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.policy.update` | `handlers::backup_restore::backup_policy_update` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.project.create` | `handlers::backup_restore::backup_project_create` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.protect` | `handlers::backup_restore::backup_protect` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.retry` | `handlers::backup_restore::backup_retry` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.server.create` | `handlers::backup_restore::backup_server_create` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.test_restore` | `handlers::backup_restore::backup_test_restore` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.verify` | `handlers::backup_restore::backup_verify` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.cancel` | `handlers::backup_restore::restore_cancel` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.open_details` | `handlers::backup_restore::restore_open_details` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.project_as_new` | `handlers::backup_restore::restore_project_as_new` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.project_in_place` | `handlers::backup_restore::restore_project_in_place` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.retry` | `handlers::backup_restore::restore_retry` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.rollback` | `handlers::backup_restore::restore_rollback` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.selective` | `handlers::backup_restore::restore_selective` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.restore.server_full` | `handlers::backup_restore::restore_server_full` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_error` / `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request/properties/permission_snapshot_ref` |
| `cmd.backup.destination.discover` | `handlers::backup_restore::backup_destination_discover` | `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_request_v2` -> `Plans/backup_restore_system_contracts.schema.json#/$defs/backup_restore_command_result_v2` | same owner error / permission; bounded read, exact family/profile/return context |
| `cmd.backup.retention.preview` | `handlers::backup_restore::backup_retention_preview` | same owner request -> result | same owner error / permission; exact repository/policy revision and candidate hash |
| `cmd.backup.prune` | `handlers::backup_restore::backup_prune` | same owner request -> result | same owner error / permission; exact preview hash, confirmation, maintenance lease |
| `cmd.backup.unlock` | `handlers::backup_restore::backup_unlock` | same owner request -> result | same owner error / human step-up; protected submission ref only |
| `cmd.backup.file.download` | `handlers::backup_restore::backup_file_download` | same owner request -> result | same owner error / FileSafe; exact snapshot/path/initiating Client |
| `cmd.backup.extract` | `handlers::backup_restore::backup_extract` | same owner request -> result | same owner error / FileSafe; exact snapshot/path/authorized Host target |
| `cmd.backup.file.compare` | `handlers::backup_restore::backup_file_compare` | same owner request -> result | same owner error / permission; immutable snapshot/current-file identities, or those of two snapshots when compare_with names the second (UCC-256) |
| `cmd.backup.export` | `handlers::backup_restore::backup_export` | same owner request -> result | same owner error / FileSafe; disclosed non-restore artifact |
| `cmd.backup.archive.retrieve` | `handlers::backup_restore::backup_archive_retrieve` | same owner request -> result | same owner error / consent; retrieval cost/wait and external effect |
| `cmd.backup.recovery_key.export` | `handlers::backup_restore::recovery_key_export` | same owner request -> protected no-store delivery result ref | same owner error / human step-up; no ordinary secret serialization |
| `cmd.backup.recovery_key.copy` | `handlers::backup_restore::recovery_key_copy` | same owner request -> protected no-store delivery result ref | same owner error / human step-up; initiating Client only |
| `cmd.backup.recovery_key.print` | `handlers::backup_restore::recovery_key_print` | same owner request -> protected no-store print-session ref | same owner error / human step-up; no spool/log/capture leak |
| `cmd.backup.recovery_key.test` | `handlers::backup_restore::recovery_key_test` | same owner request -> redacted test receipt | same owner error / human step-up; protected submission ref only |
| `cmd.backup.recovery_key.acknowledge_saved` | `handlers::backup_restore::recovery_key_acknowledge_saved` | same owner request -> redacted confirmation receipt | same owner error / human step-up; exact RecoverySet generation |
| `cmd.backup.recovery_key.rotate` | `handlers::backup_restore::recovery_key_rotate` | same owner request -> redacted key-slot rotation receipt | same owner error / human step-up; add/verify before remove |
| `cmd.backup.recovery_key.reencrypt` | `handlers::backup_restore::recovery_key_reencrypt` | same owner request -> redacted re-encryption receipt/ObservableWork | same owner error / human step-up; preview, confirmation, lease, new RecoverySet |
| `cmd.backup.history.complete` | `handlers::backup_restore::backup_history_complete` | same owner request -> result | same owner error / permission; current source authorization and large-download disclosure |

The central closure emits no new EventRecord type. `expected_event_types=[]` is mandatory until Event Authority registers an owner event and payload. Owner-typed result/receipt/projection records remain required, and asynchronous work must correlate through the owner ObservableWork contract where applicable. Protected authentication, secret bytes, browser content, provider credentials, filesystem authority, trust, readiness, success, and completion are never inferred from dispatch acceptance.

Exact 41-command future-handler set (the full 42 minus the retained existing `cmd.restore.preview` binding): `cmd.backup.browse`, `cmd.backup.cancel`, `cmd.backup.delete`, `cmd.backup.destination.add`, `cmd.backup.destination.remove`, `cmd.backup.destination.test`, `cmd.backup.destination.update`, `cmd.backup.open_details`, `cmd.backup.open_history`, `cmd.backup.policy.update`, `cmd.backup.project.create`, `cmd.backup.protect`, `cmd.backup.retry`, `cmd.backup.server.create`, `cmd.backup.test_restore`, `cmd.backup.verify`, `cmd.restore.cancel`, `cmd.restore.open_details`, `cmd.restore.project_as_new`, `cmd.restore.project_in_place`, `cmd.restore.retry`, `cmd.restore.rollback`, `cmd.restore.selective`, `cmd.restore.server_full`, `cmd.backup.destination.discover`, `cmd.backup.retention.preview`, `cmd.backup.prune`, `cmd.backup.unlock`, `cmd.backup.file.download`, `cmd.backup.extract`, `cmd.backup.file.compare`, `cmd.backup.export`, `cmd.backup.archive.retrieve`, `cmd.backup.recovery_key.export`, `cmd.backup.recovery_key.copy`, `cmd.backup.recovery_key.print`, `cmd.backup.recovery_key.test`, `cmd.backup.recovery_key.acknowledge_saved`, `cmd.backup.recovery_key.rotate`, `cmd.backup.recovery_key.reencrypt`, `cmd.backup.history.complete`.

Exact 41 sole future handler set: `handlers::backup_restore::backup_browse`, `handlers::backup_restore::backup_cancel`, `handlers::backup_restore::backup_delete`, `handlers::backup_restore::backup_destination_add`, `handlers::backup_restore::backup_destination_remove`, `handlers::backup_restore::backup_destination_test`, `handlers::backup_restore::backup_destination_update`, `handlers::backup_restore::backup_open_details`, `handlers::backup_restore::backup_open_history`, `handlers::backup_restore::backup_policy_update`, `handlers::backup_restore::backup_project_create`, `handlers::backup_restore::backup_protect`, `handlers::backup_restore::backup_retry`, `handlers::backup_restore::backup_server_create`, `handlers::backup_restore::backup_test_restore`, `handlers::backup_restore::backup_verify`, `handlers::backup_restore::restore_cancel`, `handlers::backup_restore::restore_open_details`, `handlers::backup_restore::restore_project_as_new`, `handlers::backup_restore::restore_project_in_place`, `handlers::backup_restore::restore_retry`, `handlers::backup_restore::restore_rollback`, `handlers::backup_restore::restore_selective`, `handlers::backup_restore::restore_server_full`, `handlers::backup_restore::backup_destination_discover`, `handlers::backup_restore::backup_retention_preview`, `handlers::backup_restore::backup_prune`, `handlers::backup_restore::backup_unlock`, `handlers::backup_restore::backup_file_download`, `handlers::backup_restore::backup_extract`, `handlers::backup_restore::backup_file_compare`, `handlers::backup_restore::backup_export`, `handlers::backup_restore::backup_archive_retrieve`, `handlers::backup_restore::recovery_key_export`, `handlers::backup_restore::recovery_key_copy`, `handlers::backup_restore::recovery_key_print`, `handlers::backup_restore::recovery_key_test`, `handlers::backup_restore::recovery_key_acknowledge_saved`, `handlers::backup_restore::recovery_key_rotate`, `handlers::backup_restore::recovery_key_reencrypt`, `handlers::backup_restore::backup_history_complete`.

### BRS-011 - Central Sole Future Handler Bindings

```yaml
plan_unit_id: BRS-011
unit_type: command_binding
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Backup/Restore System owns exactly 42 primary command routes. The already-bound cmd.restore.preview retains handlers::backup_restore::preview_restore; the other 41 map one-to-one to the sole future handlers shown in this addendum. Every route consumes the owner-DRY request/result/error/availability/permission family, starts handler_unavailable absent source-hashed native proof, uses expected_event_types=[], and earns no native implementation credit from a target string or production-intent row.
gui_related: true
gui_classification_reason: Settings, Bootstrap, Onboarding/Doctor, Files, Projects, Source Control/JJ, owner workspaces, palette/API, and other named consumers expose some or all of these 42 commands and their exact disabled reasons.
depends_on: [BRS-008, BRS-009, BRS-010]
unblocks: []
acceptance_criteria:
- Every exact command ID in the 42-command set maps one-to-one to its sole target and no competing handler path exists; the admitted delta is exactly 17.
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
- Plans/Backup_Restore_System.md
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

## Lossless backup architecture, recovery, and operations depth - 2026-09-02

### BRS-017 - Coordinator, Capture Barrier, Independent Repositories, And Durable Authority

```yaml
plan_unit_id: BRS-017
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  One PM BackupCoordinator owns capture scope, consistency, retention intent, repository authority, and restore semantics through one version-pinned BackupEngineAdapter. Restic is the reference encrypted snapshot/dedup engine; native object/SFTP/REST backends and bounded rclone transports are adapters, never a second coordinator, custom cryptosystem, canonical PM store, rclone-crypt wrapper, or live Project-Vault sync. Each Project has an independently recoverable repository/set and the Server Catalog has a separate set. Storage owners supply a flush/export/freeze CaptureBarrierService for seglog, non-rebuildable redb, replay watermarks, and CAS manifests; Tantivy and declared derived projections rebuild. Capture freezes an immutable staging generation, releases the application barrier before upload, and records Project create/remove/move races, bounded capacity failure, exact source Host/Environment mappings, dirty files, durable editor-buffer coverage, and the latest Git/JJ operation separately without manufacturing a commit or operation.
gui_related: true
gui_classification_reason: Capture coverage, waiting source/unlock, incomplete source, staging capacity, last complete result, and durable/transient-state disclosure are user-visible status and receipt truth.
depends_on: [BRS-002, BRS-004, BRS-005, BRS-009, SCS-014, JJI-008]
unblocks: []
acceptance_criteria:
  - One BackupCoordinator and one admitted BackupEngineAdapter own each operation; engine format/protocol/version, tool provenance, SBOM, license, platform checks, repair, update, and rollback remain release-gated and runtime-unproved.
  - Per-Project repositories and the separate Catalog repository keep independent lock, retention, prune, corruption, quarantine, and recovery boundaries even when credentials, buckets, accounts, or RecoverySet are shared.
  - A Full Server Capture Manifest names exact capture_set_id, repository_id, snapshot_id, schema version, consistency vector, source coverage, and Project snapshot refs; an arbitrary latest-of-each combination is incoherent and rejected.
  - Capture never copies open redb or seglog opportunistically; it closes/flushes the seglog boundary, exports non-rebuildable redb consistently, pins replay watermarks/CAS manifests, records rebuildable Tantivy/derived projections, freezes staging, and releases the barrier before network upload.
  - SourceSnapshotAdapter captures on the authorized owning Server, NAS, WSL, Apple Linux environment, container/Kubernetes environment, or SSH host, preserving source_location_id and workspace mappings; an offline required source waits or yields explicit partial status without replacing the previous complete recovery point.
  - Server-owned plan, scheduler occurrence, writer/maintenance lease, credential refs, and resumable outbox survive Client loss and update restart; Project Move preflights destinations and transfers or explicitly retains exactly one schedule/writer/prune authority.
  - The captured filesystem image, repository operation state, saved files, durable recoverable editor buffers, and unavailable process-only memory remain distinct; exact history never permits unsafe hooks/helpers/includes, active credentials, hidden commits, or hidden JJ operations.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json#/$defs/backup_architecture_admission_record, Plans/backup_restore_system_contract_fixtures.json, future crash/barrier/GC/source-host/move/staging-capacity/runtime tests]
risk_class: backup_capture_incoherence_or_duplicate_writer
reasoning_tier: high
context_scope: backup_coordinator_capture_and_repository_authority
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, future BackupCoordinator and BackupEngineAdapter]
node_compile_hint: {mode: static_backup_architecture_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:BKP-002-BKP-004
  - source_ref:packet:2026-09-01:BKP-010
  - source_ref:packet:2026-09-01:BKP-012
  - source_ref:packet:2026-09-01:OWN-002
  - source_ref:packet:2026-09-01:OWN-006
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_residue_2.md#2.1
preserved_exact_tokens: [BackupCoordinator, BackupEngineAdapter, CaptureBarrierService, SourceSnapshotAdapter, GitJJClosureValidator, restic, rclone, seglog, redb, Tantivy, CAS, capture_set_id, repository_id, snapshot_id, waiting_for_source, source_location_id]
negative_constraints:
  - Do not design new cryptography, add a second backup owner, use rclone sync on live Project Vaults, or make any remote repository canonical writable Project state.
  - Do not merge repository authority because a bucket, account, credential, or RecoverySet is shared.
  - Do not copy open storage files, hold the capture barrier during cloud upload, fabricate collected state, or claim transient process memory was backed up.
  - Do not treat this static PlanUnit or its fixtures as PROC-001/PROC-002 execution evidence.
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Release_Supply_Chain.md, Plans/Shared_Integration_Runtime.md]
```

### BRS-018 - Destination, Headless Authentication, Recovery Key, And Human Delivery Safety

```yaml
plan_unit_id: BRS-018
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'Destination setup records the service and non-secret exact bucket/container/drive/folder/prefix plus required region/endpoint before requesting sign-in, then authenticates/selects a profile, independently verifies the place, runs a bounded safe test, reviews encryption/scope/schedule/cost, and saves or explicitly chooses Use existing. Provider methods are capability- and engine-qualified: S3/B2/Azure/GCS use proven scoped credentials
  or workload attachments; Google Drive and OneDrive use PM-owned production OAuth registrations with PKCE/state and
  exact return; browser-only/container flows use a registered web callback or provider-supported device flow, never generic
  Google device/OOB or an end-user developer-console tutorial. SFTP/WebDAV/NAS/REST validate fingerprints, TLS, paths,
  mounts, protocols, auth, and one-writer behavior. Every remote payload is engine-encrypted/authenticated before egress.
  A Server-CSPRNG Backup Recovery Key with at least 256 bits belongs to a RecoverySet whose repositories retain independent
  master keys; human-only Save/Copy/Print/Test Saved Recovery Kit delivery is authenticated, audience-bound, no-store,
  Client-targeted, separate from browse authority, and never cloud escrow, agent context, URL, logs, browser storage,
  capture, or generic configuration. DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon
  S3, Backblaze B2, S3-compatible, SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator
  identity. Azure Blob, Google Cloud Storage and REST-server destinations remain available in Settings > Backup & Restore,
  with a clear pointer. The Backup owner still supports all eleven registered families.
  BRS-032 binds the reviewed locator and policy choice before sign-in. Discovering an existing repository offers Use existing and never reinitializes it; post-auth capabilities and non-destructive canary receipts still validate the actual place. Password/key inputs never enter the reviewed setup draft.'
gui_related: true
gui_classification_reason: Destination cards, official sign-in return, safe-test receipts, account/decryption readiness, Recovery Kit handoff, reminders, quota/throttle/archive states, and reconnect actions are visible.
depends_on: [BRS-012, BRS-013, SIR-032]
unblocks: []
acceptance_criteria:
- Safe tests mutate only a named random canary within an approved PM scratch prefix and clean it with a receipt; read-only
  tests do not mutate, and no test changes ACL/public access, creates billable resources, destroys a repository, or initializes
  over an unreachable/existing repository.
- Provider profiles keep locator/account/region/prefix separately from secret refs and prove the selected engine/transport
  method; rotation/refresh does not rewrite backup data, endpoint/TLS trust prevents credential exfiltration, and restored
  missing credentials project Reconnect destination.
- Google Drive prefers verified drive.file app-created/selected objects and proves rediscovery; OneDrive distinguishes
  personal/business/tenant and app-folder availability. A retiring shared rclone client, generic OOB flow, fake client
  ID, or universal scope claim is forbidden.
- Missing NAS mounts, changed SSH keys, redirected WebDAV origins, incompatible REST protocols, and partially synchronized
  folders fail safely rather than appearing empty or initializing a new set.
- Quota full, Retry-After throttling, unavailable, reauth, tenant restriction, user-deleted objects, provider versions/trash,
  cold retrieval delay/fees, and external archive prerequisites remain distinct; cloud drives are not advertised as ransomware-immutable
  and lifecycle age never deletes live deduplicated packs.
- The Recovery Kit contains engine/format version, RecoverySet/repository IDs, destination hints, recovery credential,
  and instructions but no cloud, forge, model, tailnet, OAuth, or connector credential. Test Saved Kit proves read-only
  unlock, while human acknowledgement remains a separate state.
- Key export sessions are short-lived, audience-bound, one-use where practical, creation/redemption authorized, revocable,
  and no-store; later export requires step-up and protected attachment. Scheduler unlock uses protected Server/OS/admin
  secret attachment and projects Unlock required when unavailable.
- Key-slot rotation adds and verifies every new engine slot before retiring an old slot; compromise uses a new encryption
  domain/repository or explicit copy/re-encryption and never claims to repair already exposed copies.
- 'DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible,
  SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud
  Storage and REST-server destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup
  owner still supports all eleven registered families.'
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json#/$defs/backup_destination_recovery_admission_record, Plans/backup_restore_system_contract_fixtures.json, future provider/OAuth/key-delivery/rotation/capture-isolation runtime tests]
risk_class: destination_credential_exfiltration_or_recovery_key_loss
reasoning_tier: high
context_scope: backup_destination_auth_encryption_and_human_custody
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, future destination adapters and RecoverySetKeyService]
node_compile_hint: {mode: static_destination_and_recovery_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:CLOUD-002-CLOUD-004
- source_ref:packet:2026-09-01:CLOUD-006-CLOUD-008
- source_ref:packet:2026-09-01:KEY-001-KEY-004
- source_ref:packet:2026-09-01:KEY-006-KEY-007
- source_ref:packet:2026-09-01:BGUI-002
- source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_residue_2.md#2.2
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [Use existing, Reconnect destination, Backup Recovery Key, RecoverySet, Save Recovery Kit, Copy Recovery Key, Print Recovery Kit, Test Saved Kit, PKCE, drive.file, Retry-After, Unlock required, no-store]
negative_constraints:
  - Do not place secrets on command lines, in URLs/history/telemetry/world-readable rclone files, route context, ordinary receipts, agent context, screenshot automation, browser storage, service-worker caches, or server file pickers presented as Client paths.
  - Do not conflate storage credentials, Backup Recovery Key, forge/model accounts, or tailnet enrollment.
  - Do not silently widen OAuth scopes, switch accounts, enable destinations, start billable archive retrieval, upload the Kit beside backups, or clone tsnet identity.
  - Do not claim a provider registration, callback, cloud account, encryption result, or key delivery is operational from schema-valid static evidence.
owner_hints: [Plans/Backup_Restore_System.md, Plans/Multi-Account_Connection_Spec.md, Plans/Permissions_System.md, Plans/Release_Supply_Chain.md]
```

### BRS-019 - Locate, Browse, Restore, Retention, And Durable Operational Safety

```yaml
plan_unit_id: BRS-019
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: 'Fresh or ordinary recovery follows one bounded order: locate the backup directly or through an untrusted
  Kit locator, validate locator/trust, authenticate its actual storage place, select an existing repository, and unlock
  through the protected owner credential (an accepted Kit may supply that credential; otherwise ask for the phrase only
  when required), load encrypted manifests, select an immutable snapshot, inspect exact coverage/compatibility, preview,
  and only then restore. SnapshotBrowser is paginated/read-only and treats text, diff, history, HTML, macros, hooks,
  symlinks, and artifacts as untrusted content. Restore as New, in place, selective, and Full Server modes retain dependency
  closure, current target revision, path/identity mapping, migrations, disk space, profile/key readiness, secret exclusion,
  suspended work, owner approval, the BRS-023 recovery prerequisite, target leases, staged verification, FileSafe decisions,
  and truthful rollback availability. RestoreRun persists immutable selection, phase/retry/validation/outcome receipts
  on the recovery coordinator and survives Client loss or Full Server replacement through an external recovery endpoint/token.
  RuntimeResourceGovernor, ObservableWork, durable outbox, per-repository writer/maintenance leases, phase-aware cancellation,
  cautious stale-lock recovery, retention holds, prune preview, separate destructive authorization, and cold-retrieval
  consent remain shared-owner consumers. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual
  backup before asking to unlock it. A Recovery Kit is an untrusted locator plus protected recovery credential, not a
  storage place, backup payload, NAS password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to
  a folder, another device/NAS, or a cloud service. Continue waits for the selected file/folder/device/account and required
  fields. Validate the locator/trust and reach/authenticate the selected place through its existing owner. An accepted
  Kit may unlock that backup, but cannot bypass storage authentication. Show Unlock the backup only for a still-locked
  backup without an accepted unlock; name its selected place. Select a copy, coverage and preview only afterwards. Repointing
  invalidates the former unlock and snapshot selection. Owner recovery prerequisites, approval, protected secret handling
  and actual restore/Project commit boundaries remain mandatory; only a verified Backup owner result proves unlock or
  restore. QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service
  or device, not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates
  its old reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check
  result stays bound to the service/device it authenticated and cannot advance a different current choice. DL-259, Jared
  2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible, SFTP and WebDAV
  backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud Storage and REST-server
  destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup owner still supports
  all eleven registered families.'
gui_related: true
gui_classification_reason: SnapshotBrowser, RestorePreview, DestinationCard, ScopeCoverageSummary, RecoveryKitHandoff, VerificationBadge, RetentionPreview, ObservableWorkProgress, costs, failures, and exact completion axes are visible.
depends_on: [BRS-006, BRS-014, BRS-015, BRS-017, BRS-018, SIR-032]
unblocks: []
acceptance_criteria:
- A Kit is bounded untrusted input; a new endpoint is reviewed before credentials are sent, unreachable or apparently
  empty repositories are never initialized, and wrong account/key/repository, missing manifest, revoked access, corruption,
  and unsupported future format are distinct recoverable errors.
- Snapshot selection binds immutable snapshot_id rather than latest; search/filter includes Project, capture date/time/timezone,
  host/source, verification and scope; details include PM/source/JJ coverage, unavailable sources, retention/hold, restore-test
  result, size, and retrieval conditions.
- Previewed content cannot execute, escape path bounds, enter an active workspace, or reach agents without separate permission;
  large trees paginate and symlink/reparse/HTML/script/macro/hook hazards fail closed.
- Restore apply requires current owner approval, the BRS-023 verified recovery-point or scoped verified-unavailability/human-consent
  prerequisite, target leases/quiescence, staged verification, and atomic activation where supported; cross-filesystem/remote
  activation uses a journaled recoverable boundary rather than a false atomic claim.
- FileSafe adjudicates traversal, case/Unicode collisions, reserved names, executable bits, UID/GID/ACL/xattrs, absolute
  remaps, unsafe Git/JJ config, and untrusted hooks. Every crash/failure exposes the old state, rollback, quarantine,
  or a precise recovery boundary.
- RestoreRun persists selection and per-source/destination phase, retry, validation, and outcome; completion separately
  reports data restored, source verified, indexes rebuilt, auth missing, and workloads paused. Client disconnect, UI
  refresh, or process-memory loss cannot fabricate resume or success.
- RuntimeResourceGovernor preserves interactive/resume/approval reserve across capture, compression, encryption, hashing,
  IO, network, staging, retries, and process leases. Provider throttling, full staging queues, metered/time-window policy,
  and cost alerts stop/defer boundedly without hard-coded cloud prices.
- Append-only/versioned/Object Lock claims require a tested engine/backend/maintenance profile; routine writers lack
  unnecessary delete authority, protected prune uses separate short-lived authorization, and locks are never removed
  merely because another writer is temporarily unreachable.
- BackupCoordinator, CaptureBarrierService, SourceSnapshotAdapter/GitJJClosureValidator, BackupEngineAdapter, destination
  registry/adapters, scheduler/retention owner, RecoverySetKeyService, SnapshotCatalogProjection, and RestoreCoordinator
  remain the exact Backup DRY components; the exact shared GUI components are DestinationCard, ScopeCoverageSummary,
  SnapshotBrowser, RestorePreview, RecoveryKitHandoff, VerificationBadge, RetentionPreview, and ObservableWorkProgress.
- CMDX-001/CMDX-002 require one owner command/handler route and the shared non-secret operation envelope; all Backup
  routes remain handler_unavailable and event-silent with "expected_event_types=[]" until independent native and Event
  Authority evidence exists.
- PROC-001 and PROC-002 remain evidence requirements for a later bounded execution transaction; these static owner/schema/fixture
  repairs do not satisfy their baseline, acceptance, tranche, diff, release, or executable proof.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it.
  A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS
  password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a
  cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust
  and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot
  bypass storage authentication. Show Unlock the backup only for a still-locked backup without an accepted unlock; name
  its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and
  snapshot selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit
  boundaries remain mandatory; only a verified Backup owner result proves unlock or restore.'
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device,
  not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its old
  reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check result
  stays bound to the service/device it authenticated and cannot advance a different current choice.'
- 'DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible,
  SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud
  Storage and REST-server destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup
  owner still supports all eleven registered families.'
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json#/$defs/restore_operational_safety_record, Plans/backup_restore_system_contract_fixtures.json, Plans/shared_integration_runtime_expansion_contracts.schema.json, future destructive restore/retention/provider/GUI/runtime tests]
risk_class: unsafe_restore_or_false_operational_completion
reasoning_tier: high
context_scope: backup_restore_browse_retention_and_operations
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/Shared_Integration_Runtime.md, Plans/Contracts_V0.md, Plans/Project_System.md]
node_compile_hint: {mode: static_restore_operations_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:REST-002-REST-003
  - source_ref:packet:2026-09-01:REST-005-REST-006
  - source_ref:packet:2026-09-01:REST-009
  - source_ref:packet:2026-09-01:AUTO-002
  - source_ref:packet:2026-09-01:AUTO-004
  - source_ref:packet:2026-09-01:AUTO-006
  - source_ref:packet:2026-09-01:BGUI-002
  - source_ref:packet:2026-09-01:CMDX-001-CMDX-002
  - source_ref:packet:2026-09-01:OWN-001-OWN-002
  - source_ref:packet:2026-09-01:OWN-005-OWN-006
  - source_ref:packet:2026-09-01:PROC-001-PROC-002
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4
preserved_exact_tokens: [SnapshotBrowser, RestorePreview, DestinationCard, ScopeCoverageSummary, RecoveryKitHandoff, VerificationBadge, RetentionPreview, ObservableWorkProgress, RestoreCoordinator, RuntimeResourceGovernor, outcome_unknown, observed_complete, handler_unavailable, "expected_event_types=[]"]
negative_constraints:
  - Do not treat browse, preview, manifest parsing, hashes, static schemas, or dispatch acceptance as restore activation, success, drill proof, runtime evidence, or readiness.
  - Do not run hooks/macros/scripts, expose preview content to agents by default, infer latest, bypass FileSafe, or pretend cross-filesystem activation is atomic.
  - Do not duplicate shared governor, ObservableWork, outbox, lease, auth, credential, scheduler, crypto, storage, command-envelope, or GUI component owners.
  - Do not report PROC-001/PROC-002 as implemented without their later execution receipts.
owner_hints: [Plans/Backup_Restore_System.md, Plans/Shared_Integration_Runtime.md, Plans/FileSafe.md, Plans/Permissions_System.md, Plans/Contracts_V0.md]
```

## Working Notebook Backup Participation Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Notebook records and required notebook checkpoints are owned project data and participate in Project Backup and selected project/thread exports through existing families — not through a separate sync service: `project.working_notebook` (notebook + entry records) and `project.notebook_checkpoints` join the §3.2 project family list, follow the same reason-coded exclusion manifest rules, and stay out of the Settings transfer product (BRS-001 four-product separation). On restore or copy, identity-bearing refs remap per RestoreRun mode (`as_new` rewrites notebook/entry/checkpoint identities and scope bindings; `in_place` retains), provenance and effective restrictions are preserved, unavailable/pruned source evidence is represented explicitly (never fabricated or silently omitted), and no restored note, checkpoint, or transition record carries foreign write authority or triggers execution. Selective exports distinguish missing/excluded source bodies without leaking them.

```yaml
plan_unit_id: BRS-020
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Notebook records and required notebook checkpoints participate in Project Backup and selected exports as owned project data families (project.working_notebook, project.notebook_checkpoints) under existing manifest rules, never through a separate sync service and never in Settings transfer. Restore/copy remaps identity-bearing refs per RestoreRun mode, preserves provenance and restrictions, represents missing evidence explicitly, and confers no foreign write authority or automatic execution.
gui_related: false
gui_classification_reason: Backup participation is data/recovery behavior, not GUI work.
depends_on: [BRS-019, SP-257]
unblocks: []
acceptance_criteria:
  - Restored/copied notes cannot retain foreign write authority and never auto-execute.
  - Selective export distinguishes missing/excluded source bodies without leaking them.
  - Settings transfer carries no note bodies.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-forge-backup-acceptance
risk_class: restore_authority_leak
reasoning_tier: standard
context_scope: backup_restore
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/storage-plan.md, Plans/Project_System.md]
node_compile_hint: {mode: backup_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I12
  - source_packet:PM-WNC-2026-09-05-v1:WNC-T04
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A48
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A49
preserved_exact_tokens: ["project.working_notebook", "project.notebook_checkpoints", "as_new", "reason-coded excluded families"]
negative_constraints:
  - Do not create a separate notebook sync service.
  - Do not include note bodies in Settings transfer.
owner_hints: [Plans/Backup_Restore_System.md, Plans/storage-plan.md]
```

ContractRef: ContractName:Plans/Backup_Restore_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Project_System.md, ContractName:Plans/Settings_System.md

### BRS-023 - Phase-Local Restore Evidence And Bound Emergency Consent

```yaml
plan_unit_id: BRS-023
unit_type: recovery_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Every RestoreRun phase persists only evidence available at that phase. Staging requires the shared
  restore_recovery_prerequisite: a verified target recovery receipt, or verified unavailability plus
  current explicitly authorized human consent bound to this restore, mode, target, preview, approval,
  and idempotency identity. Mutation and completion preserve prior prerequisites and owner verification;
  emergency consent does not create recovery or rollback capability and waives no other safety gate.
gui_related: true
gui_classification_reason: Phase progress, explicit risk/consent, blocked states, and truthful rollback availability are visible.
depends_on: [BRS-006, BRS-008, BRS-019, SIR-015]
unblocks: []
acceptance_criteria:
  - All nineteen phases have direct positive fixtures and validate in all four retained modes without fabricated future evidence.
  - Early blocked runs/receipts can omit unproduced evidence; mutation-applied and complete states cannot use that exception to shed prerequisites.
  - Mutating commands, run records, previews, and receipts consume the same recovery prerequisite and retain exact mode discrimination.
  - Consent requires verified unavailability, human authority, current receipt validation, bounded expiry, exact identity/target/preview/approval/idempotency binding, explicit risk acknowledgement, and this_restore_only scope.
  - Normal recovery stays the default; refusal does not mutate the target and consent never enables cmd.restore.rollback or claims a recovery point.
  - Project, GUI, catalog, and wiring consumers preserve the owner contract and do not introduce another consent service, command, receipt family, or EventRecord.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, scripts/pm_restore_semantics.py, tests/test_pm_restore_phase_contracts.py, future native per-phase crash and human-authority validation traces]
risk_class: fabricated_recovery_or_unscoped_destructive_consent
reasoning_tier: high
context_scope: restore_phase_and_emergency_prerequisite
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, Plans/Project_System.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: restore_phase_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:REST-006
  - source_ref:packet:2026-09-01:REST-009
preserved_exact_tokens: [RestoreRun, RecoveryPointReceipt, emergency_recovery_consent, restore_recovery_prerequisite, this_restore_only]
negative_constraints:
  - Do not infer emergency authority from an agent request or the initial Restore action.
  - Do not substitute consent for a verified rollback point.
  - Do not equate schema-valid references with authoritative runtime resolution or crash-recovery proof.
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-019, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, SchemaID:pm.backup_restore_system.contracts.v2

## Jujutsu D5 Owner Requirements (2026-09-11)

These accepted requirements consume the native owner in `Plans/Jujutsu_Integration.md` and the shared Source Control boundary; planning acceptance is not runtime or readiness evidence.

### BRS-021 - Jujutsu History Index Rebuild Verification Policy

```yaml
plan_unit_id: BRS-021
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Correctness-critical Jujutsu history indexes are rebuilt from retained native history in the isolated
  restore drill. Amended 2026-10-31 (DL-270, BRS-031), Jujutsu history indexes are derived and are not backed up; no optional capture or speed-aid copy exists. They are rebuilt from retained native history on restore, as the isolated drill already requires, and are neither recovery authority nor a substitute for verified object and retained-operation
  closure. This is the DL-043 policy, not an optional verification feature. Backup consumes JJI-008 native closure
  and isolated historical-operation verification, while Storage owns disposable material custody and native index rebuild execution remains with the Jujutsu owner through the PM-owned internal adapter service.
gui_related: false
gui_classification_reason: Defines safety, persistence, or verification behavior rather than visual presentation.
depends_on:
- BRS-017
- BRS-019
- JJI-008
unblocks: []
acceptance_criteria:
- The isolated drill can prove required retained operation heads, views, objects, conflicts, and selected historical-operation
  inspection/restore from retained native history alone; missing or corrupt history cannot be masked by a readable
  cache.
- Rebuild and historical restore run only in the disposable restored environment, never against the original active
  repository; retained-operation and object verification remain required even when a rebuilt compatible index accelerates
  other reads.
- A rebuilt index is neither coverage evidence nor a substitute for proved reconstruction; failed reconstruction,
  unavailable native dependencies, incompatible format, or an incomplete drill stays an explicit unproved or failed
  coverage result.
- Derived indexes are never captured in a backup and never silently expand an existing backup policy, cloud upload
  scope, or historical snapshot coverage label. Backup completion and activation retain BRS-019 gates.
validation_surfaces:
- future focused BRS-021 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_backup_restore_system
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d034
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/Backup_Restore_System.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

### BRS-022 - Separately Authorized Missing Repository Data Completion

```yaml
plan_unit_id: BRS-022
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Backup offers a separately authorized workflow to obtain missing repository history or large-file
  data for the exact selected source coverage. It consumes the Source Control transport owner and current credential
  authorization, with explicit source, target, missing dependency scope, network cost and potentially large download
  disclosure. The typed request fields for the source repository identity, the expected source revision, the
  missing-dependency inventory and the remote binding have provenance: gap; gap_note: backup_restore_command_request
  has no source-repository, expected-source-revision, missing-dependency or remote-binding properties, so the
  cmd.backup.history.complete request branch requires only the selected Project, source Host and environment,
  initiating client and FileSafe decision refs; adding those fields is a schema task for the Backup/Restore owner,
  and until then where admission takes the four facts the first acceptance criterion binds from is part of this gap.
  Completion is an effectful operation separate from browse, verification, restore and activation. The
  resulting native closure must be recaptured and verified before a new complete-coverage claim; existing incomplete
  snapshots and receipts retain their historical truth. Its failure codes are those of
  backup_restore_command_error.error_code, and no failure claims complete coverage or replaces the last complete
  backup; cancelled when the person or owner cancels the attempt; permission_denied when current credential authorization
  for the source, target or remote is absent; stale_currentness when the source, target, remote binding or missing
  dependency scope changed since preflight and authorization; operation_conflict when a concurrent capture, restore,
  completion or repository change races the attempt; and owner_unavailable when the Source Control transport owner
  or the authorized remote is unavailable, or the credential store cannot be read. An indeterminate transport outcome is the Source Control
  owner's outcome_unknown, recorded as not complete and reconciled through that owner before any retry or
  verification. Data still missing after a successful download is not a failure result; the closure stays explicitly
  incomplete. These codes are carried by backup_restore_command_error, whose command_id is cmd.backup.history.complete
  from backup_restore_command_id, with sole future handler handlers::backup_restore::backup_history_complete
  (Jared, card TS-Q6, 2026-11-30: A, Give it its own command).
gui_related: false
gui_classification_reason: Defines safety, persistence, or verification behavior rather than visual presentation.
depends_on:
- BRS-002
- BRS-003
- BRS-019
- BRS-021
- SCS-014
- JJI-008
unblocks: []
acceptance_criteria:
- Admission binds Project, repository, workspace/source Host, exact missing-dependency inventory, expected source
  revision and authorized remote/credential refs. A changed source, target, remote binding, or scope requires current
  preflight and authorization rather than silently broadening the operation.
- Restored remote URLs, hooks, configuration, portable secrets, credential placeholders and foreign identities confer
  no authority. Completion cannot silently reuse restored remotes or secrets, execute repository hooks, or bypass
  current Permissions and FileSafe decisions.
- Transport success or all-ref fetch does not prove closure for retained native operations. Verify every required
  object, operation/view, retained abandoned or rewritten dependency, LFS/submodule/alternate/shared-store dependency
  within the selected closure; unavailable data remains explicitly incomplete.
- Persist exact attempt, retry/idempotency, partial download and verification outcome refs through existing owner
  receipt boundaries. Cancellation, unavailable credentials/remotes, race or indeterminate transport outcome cannot
  become complete source recovery.
- No automatic activation, workload resume, backup-policy expansion, or replacement of the last complete backup
  follows from download completion. Apply BRS-019 isolated verification and restore gates after closure proof.
validation_surfaces:
- future focused BRS-022 acceptance fixtures
- python3 scripts/pm-plan-index.py validate
risk_class: source_history_identity_safety_or_false_recovery
reasoning_tier: high
context_scope: jujutsu_d5_backup_restore_system
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:pldg-20260911-002-jujutsu-decisions:atom-jj-d5-d035
- Plans/Decision_Log.md:DL-043
negative_constraints:
- No runtime, event admission, physical storage-family admission, WorkNodes, NodeSeeds, automatic activation, or
  readiness proof follows from this PlanUnit.
owner_hints:
- Plans/Backup_Restore_System.md
- Plans/Jujutsu_Integration.md
- Plans/Source_Control_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-043, ContractName:Plans/Jujutsu_Integration.md, ContractName:Plans/Source_Control_System.md

### BRS-024 - Coherent original activation custody backup and recovery

BRS-024 defines coherent backup and restore closure for the complete original activation custody in SP-308. All 54 new families are canonical, non-rebuildable original state/receipt/source-lineage authority requiring mandatory coherent backup. Their exact complete values, keys, schema/version, codec, original source/capture/issuer identity, current mutable selections and permitted transition custody must be available to the backup owner before a durable-result, restart or dependent-dispatch promise. Source-contract registration alone does not establish that backup participation or any native recovery capability exists.

The existing 166 family rows and every prior retention/backup policy remain unchanged. Native dependencies on attempt_record, attempt_receipt and execution_unit_context_store retain their actual original owner posture; this unit does not promote their deferred representation or manufacture a missing execution context. Existing BRS-023 phase-local restore evidence, actual target recovery prerequisite, current approval/lease and staged verification remain independently required. Source custody adoption creates no new restore command, consent shortcut or rollback claim.

#### Coherent original capture sets

A captured compiler recovery set contains the complete current native_plan_compile_head and its original origin, the exact selected full immutable checkpoint and origin, every original artifact/compile receipt participant necessary for its next action, and all genuine referenced original source/repair/audit/verification/approval/test/source-control/request/Models dependencies required by that recovery claim. Full inline canonical state and received repair/Auditor bodies retain their complete schemas. A capture binding or digest does not replace an absent original body, and backup must not reconstruct one from current Plans, event/UI projections, sibling results or a new producer operation.

A captured operational input set preserves each complete original primary and original origin, original output/capture identity and required full source dependencies. Same-original preflight reuses its actual existing Source Control primary/origin and independent FileSafe/source-control objects required by the original receipt’s claim; it is not a duplicate newly synthesized receipt. Models receipt and genuine runtime/configuration/capability sources remain independent originals with their own inclusion and lifetime obligations. Capture origins and semantic issuer origins retain their distinct methods and original transaction provenance.

A captured pre-start association/materialization set preserves the complete actual current Goal body/control/history/Stop/binding/writer-domain and Workflow body/control/outbox, original narrow metadata receipt, immutable original binding revision/origin, required accepted source graph/requirements, native rows/controls/per-WorkNode results/global run control/global run result and every authentic original origin/transition participant. Capture and restore must establish whether the real owner committed T0 reservation only, complete T1 birth/association, or complete T2 materialization. A pending reservation, co-issued candidate or partial capture cannot be labeled as a committed later union.

T0 restores only its genuine owning binding reservation and its immutable candidate/original beforeimage commitments under current original owner admission. T1’s joint membership includes complete W0/control/outbox/origins, Goal B1/control/narrow receipt and binding revision/origin/control; T2 includes the exact six native materialization families, their complete required origins and A4 born/materialization/installed-graph/RequiredSet/body/control/transition participants. All six families must be captured and verified explicitly: the presence of 85 schema definitions or a per-WorkNode result does not replace executor_run_operation_result or its origin. Original pending/phase dispositions are recovered through actual owner contracts; restoration never clears pending to fabricate an empty association or retries mutation merely to reconstruct a missing result.

Current Goal and Workflow keys may already contain later authentic values. Their permitted original compact receipts/origins/transition links carry historical commitments without requiring every overwritten B0/W0 payload. GRS-077’s specific B0-to-B1 association bridge and CurrentWorkflowLaunchChainRead govern what the current reader can establish. Indefinite current-state policy does not create an archive of old mutable bodies. A restored historical selector is not a current-read payload and cannot cause older state to overwrite a newer committed/terminal head. Later start/execution/cancellation/certification current-state restore requires its separate original owner contract, beyond this pre-start chain.

#### Original barrier, restore verification and exposure

The actual backup and every original owner authenticate complete Storage/root/backend identity, current registry/schema/codec and writer/owner generations, all relevant original transactions, currentness/permissions, deletion/tombstones/holds and actual capture boundary before helpers. Coherence is determined by the original transaction/capture protocol, not filesystem copy timing or a declaration that all paths were listed. A multi-part capture that cannot prove an actual consistent boundary remains incomplete and grants no recovery promise. This unit does not claim arbitrary cross-backend/network writes are one redb transaction.

Restore stages complete original values and validates exact bytes, semantic/physical digests, keys, schema/version, scope, operation/output identity/revision, original origin/source graph, transaction membership and current mutable selection. Verify every dependency needed for the exact claimed original next action; a retained reference with unavailable content is disclosed and keeps dependent mutation fenced. Current tombstones, lawful content deletion, legal/reference holds, newer original head/terminal/cancellation/supersession truth and root/owner transfer evidence are applied before exposure. Missing, corrupt, foreign, split-generation or ambiguously restored source authority stays unavailable. No schema migration, guessed original origin, row birth, source reinterpretation or value sanitization is implicit in import.

The actual original registration/dispatch writer graph and current native owner must be re-established by their existing installation/migration contract. Backup restores data and original evidence, not process-held leases, locks, reservations as capabilities, source lifetime, authorization grants or current model/tool availability. A persisted native-looking Owner/SourceSelector/Origin/WriterDomain is not its own installation proof. Every original resumed reader/publisher independently checks the complete current guard and source dependencies under CV-349’s separate resource realms before any effect or disclosure. An old same-ID historical control grammar cannot validate current restored Goal authority.

Each directly callable backup, restore verification, current-source/recovery/readback and exposure participant applies its own full entry and after-all-helpers predicate; an outer restore coordinator’s check never substitutes for the original source owner’s check. The entire candidate/exposure union, including preserved/unrelated newer data and policy/tombstone state, must match the independently expected complete result with no subsequent helper, callback or mutable gap before its actual commit/release. Actual original authenticated readback precedes dependent exposure. Failure preserves genuine earlier capture/restore/effect truth and never triggers a new compiler/probe/Models operation to make recovery appear complete.

#### Retention and evidence limits

The new closed canonical state/artifact/report/receipt/origin values retain SP-308’s explicit mapping to existing RP-AUTHORITY-INDEFINITE@1.0.0, non-rebuildable status and mandatory backup. Independent raw source/body content, requested_effective_runtime, FileSafe snapshots, prior design-only wave/delivery records, logs/provider outputs/test artifacts and all other families retain their actual original policies, anchors, holds and backup inclusion. No reference extends a lifetime, creates a new hold or permits reconstructing disposed content. Full canonical text fields within the adopted closed records remain whole; unsafe original content is refused before issuance by its actual owner, never silently redacted after acceptance.

A recovery report states the actual complete/incomplete original capture and restore disposition, the unavailable dependencies and the exact remaining original owner admission required for the requested action. Passive read/recovery results keep action_authority=none. A successful static schema graph or a backup manifest hash is not a restore drill, crash/atomicity proof, native issuer authentication, PNC-019 clearance, Step9 result or global D05 closure. Those claims require their independently scoped genuine execution evidence and remain NOT_RUN here.

Every independently callable original issuer, capture participant, head/artifact writer, Storage publisher, live/current/durable/retained reader, recovery reader and replay responder must enforce both native boundaries itself. Before its first returning helper it authenticates the complete actual operation, registered owner and epoch, native Storage/root/backend identity, whole original source values and beforeimages, current permissions, effective Stop/cancellation, writer/registration generations, deletion/tombstone/hold and coherent recovery state. It independently derives every complete permissible candidate and return from those sources. Caller-selected method, schema, family, codec, source mode, operation ID, owner string or serialized lease cannot establish that authority.

After all returning parsers, builders, codecs, copies, resolvers, validators, comparison helpers and currentness reads, the same original participant independently rechecks the whole authentic source/preimage set, actual native fences and entire candidate. A publisher checks its complete pending transaction union, including preserved/unrelated members; the outer joint publisher independently checks the complete joined union as well. One final pure predicate has no returning helper, asynchronous callback, logger or mutable gap before that participant’s commit or passive disclosure. A lower entry never inherits authority merely because its caller checked. Whole original readback with its own independent final predicate precedes dependent release. A later refusal preserves every genuine prior effect and never repairs a missing source by replaying its producer.

This unit establishes a canonical source contract and the required original-owner placements. Native installation and capability authentication, original source execution, all-writer exclusion, exact codec execution, redb atomicity/fsync/crash behavior, retained/current replay and coherent backup/restore remain NOT_RUN. Schema/source checks do not establish those properties. No WorkNode, NodeSeed, executable queue, runtime launch, PNC-019 enablement, readiness admission, event-depth pass, Step 9 campaign result, global D05 closure or governance seal follows from this adoption.

```yaml
plan_unit_id: BRS-024
unit_type: schema_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Coherent original activation custody backup and recovery. Backup captures and verifies each complete
  original source/transaction/dependency set necessary for its exact recovery claim before any durable/restart promise.
gui_related: false
gui_classification_reason: Defines original source, owner, storage and verification semantics without a visual surface.
split_recommended: false
depends_on:
- BRS-017
- BRS-019
- BRS-023
- SP-308
- GRS-077
- PNC-025
unblocks: []
acceptance_criteria:
- Backup captures and verifies each complete original source/transaction/dependency set necessary for its exact
  recovery claim before any durable/restart promise.
- Restore preserves current tombstone/hold/newer head and terminal truth, and never reconstructs missing original
  sources or overwritten mutable bodies from retained commitments.
- T0/T1/T2 states and every native/global/A4 participant remain explicit; a partial union or restored serialized
  lease cannot grant original current authority.
- Original owner re-admission and independent lower/final predicates precede resumed effects or disclosure, while
  all existing source lifetimes and restore prerequisites remain unchanged.
validation_surfaces:
- Plans/storage_value_registry.json
- Plans/workflow_activation_contracts/physical-families.json
- Plans/workflow_activation_contracts/retention-field-classification.json
- Plans/workflow_activation_contracts/methods.json
- Plans/workflow_activation_contracts/association-hash-dependencies.json
- Plans/Goal_Runtime_System.md#GRS-077
- Plans/Plan_To_Node_Compilation.md#PNC-025
risk_class: workflow_activation_original_source_or_lifetime_drift
reasoning_tier: high
context_scope: brs_024_activation_original_custody
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
- Plans/workflow_activation_contracts/methods.json
- Plans/workflow_activation_contracts/physical-families.json
source_atom_ids: []
negative_constraints:
- No public command, event or Goal lifecycle expansion and no fabricated original source or receipt.
- No full historical mutable-body archive, new retention policy, native field redaction, numeric coercion or automatic
  deployed migration.
- No WorkNode/NodeSeed/runtime/readiness/global event-depth or governance claim from source adoption.
```

ContractRef: ContractName:Plans/storage_value_registry.json, ContractName:Plans/workflow_activation_contracts/physical-families.json, ContractName:Plans/workflow_activation_contracts/retention-field-classification.json, ContractName:Plans/workflow_activation_contracts/methods.json, ContractName:Plans/workflow_activation_contracts/association-hash-dependencies.json, ContractName:Plans/Goal_Runtime_System.md#GRS-077, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-025

### BRS-025 - Coherent Workflow and bounded safe-stop custody recovery

BRS-025 defines the complete original coherent backup, restore and recovery boundary for the 55 exact physical families in SP-309. Fifty-four hold full closed original authority/control/receipt metadata, including the four compact original-start families. The D06 event candidate holds the complete bounded goal_run.cancelled producer and typed payload and uses that actual event family's existing RP-AUTHORITY-INDEFINITE@1.0.0 policy. Its event_type and payload are closed to goal_run.cancelled/v3 and payload_ref is required null; it is not a generic event producer or an optional raw-content archive. No persisted D06 value contains a native Body/Control or transient mutation snapshot. Both producer and original event remain under their same actual deletion/hold/redaction authority. The final original-start source persists only compact selectors, commitments, controls and original receipt/issuer metadata. Full start producer and native candidates exist only inside the actual original held publication; the goal_run.started EventRecord retains its own RP-RUNTIME-365D lifetime and is never reconstructed from these rows. Five D01 lineage families use their explicit v4 declarations; unadopted v3 proposal values are not canonical migration inputs. The complete closed schemas in the fixed family/source map determine field classification; no classification comes from a prefix alone.

The existing RP-AUTHORITY-INDEFINITE@1.0.0 policy remains byte-for-byte structurally unchanged: creation anchor, indefinite=true, null TTL/cardinality/byte caps, fail_closed overflow, hold eligibility, expiry_action=none. Applying this already defined authority class to qualifying new original custody rows is explicit; an unknown/unregistered policy is materially incomplete and must never default to indefinite. No new TTL, deletion policy, byte budget or eviction behavior is authored here.

Retain complete required, optional, nullable, nested, numeric, array-membership and typed text values. These records are not described as content-free. Full typed reason/context metadata cannot be shortened, stripped or replaced with a hash to make a retention classification easier. The actual original owner must reject unsafe secrets/raw content before issuance. Selectors, issue commitments, references and compact origins do not extend any referenced original lifetime or recreate disposed content. Mutable current rows keep current state and compact permitted transition custody, not successive full historical body archives. Original full EventRecord, files, blobs, logs, provider output, prompts and native source bodies stay under their existing owners and policies.

Every new authoritative family is non-rebuildable and requires mandatory coherent backup while it exists under its explicit policy. Extend the actual original BRS-024/SP-308 boundary to the complete qualifying new family set and all original references, native controls, compact origins, current heads/pointers, pending coordinator transactions and original first-receipt/seglog state required by a genuine operation. A family list or backup flag alone is not coherent backup. Backup preserves exact original family/key/codec/full value and original identity/operation/epoch lineage; it cannot mint a profile, capability, origin, receipt or historical source.

Restore is one original coordinated identity scope: storage instance, project/Goal/run/compile/invocation identity, original source lineage, controls/heads/pending states, actual permissions, tombstone/deletion/hold state, source registration and codec generations must agree. Restore retains original physical keys, including FileSafe .v2.k1 only for originally installed k1 operations. Never rekey old raw FileSafe values, reinterpret old wrappers, create a missing origin or attach an old numeric process ID. Restored bytes do not revive a native lease, child process, external effect capability or runnable release. Current original owners must independently establish the complete current boundary; otherwise admission remains unavailable.

Recovery reads same-original committed custody and distinguishes real pending work from complete original commits. Missing non-rebuildable authority is data loss/unavailable with the existing actual recovery disclosure path; it is not a rebuildable projection, legacy promotion, schema-shaped success or optional backup omission. Process/aggregate crash and required-flush failure retain their original sticky failure semantics. The FileSafe recovery fence is unresolved, not successful effect transfer.

Deletion, holds and redaction remain actual original-owner/Storage policy decisions. None of these registrations authorizes a new raw archive, release of a held safe point, log or blob, early removal of original receipt/dedupe identity, or recreation after tombstone. Janitor, backup, restore and recovery apply the same complete native current-source/owner/permission/registration/hold/deletion boundary independently before and after every helper and before mutation or disclosure. If required authority cannot be retained/decoded/backed up under its real policy, fail closed.

All existing 220 family value schemas, key shapes, codecs and retention policies and all 27 policy objects remain unchanged. Only the four explicitly enumerated owner-reviewed existing rows may have metadata differences: workflow_goal_run_body and workflow_goal_run_control gain original D06/start producer/readers; workflow_original_source_origin and workflow_start_outbox_intent gain bounded read/scope annotations. Their complete stored schemas, keys, codecs and lifetimes remain unchanged. Existing FileSafe safe_point_record, safe_point_restore_transaction and permission_snapshot_record and Process mcp_server_lifecycle_record, seglog_current, seglog_manifest and event_append_receipt_custody remain exactly reused families, not seven new registrations.

The coherent backup set includes the entire registered original family domain and the actually issued rows for this exact original scope, together with authentic source-owner phase/absence custody for not-yet-issued families. It does not demand a fabricated row for a phase or role that genuinely never occurred. Missing expected original custody, an unknown handoff or an unprovable absence remains unavailable; an empty array or reader observation cannot establish nonissuance. Pending original start/cancellation outcomes remain explicitly pending until the real original coordinator establishes its complete outcome.

Start Candidate and Origin use their explicit compact v2 keys/grammars, Commit and Control retain their declared v1 shapes, and the initial StartControl is issued only in the authentic original begin transaction. Its separate unchanged A4 original origin authenticates that exact initial value/key/hash under the before-birth profile. Later current source reads consume compact original start commit/origin plus actual current control/native sources; they do not promise retained historical full producer/native candidate bodies or a full original publication replay. The independently callable lower Storage start participant repeats the whole genuine original union and final fences; an append receipt or a redb commit alone never establishes the joint original outcome.


#### Event and native qualification boundary

GRS-079/SP-311 now adopt the complete original started-v3 reader/consumer, owned durable projection/checkpoint and exact existing-family registry selection. GRS-080/SP-312 now separately adopt the complete positive cancelled-v3 consumer, versioned combined projection/checkpoint and exact existing cancelled-family v3 source selection. Existing started-v3 methods, rows and profiles remain unchanged. The original started RP-RUNTIME-365D and cancelled RP-AUTHORITY-INDEFINITE policies remain unchanged. Neither source adoption nor a registry row clears Event depth, original native source/codec/custody/backup qualification or runtime execution; those independent gates remain unproved. No sibling checkpoint or passive none_required disposition is borrowed.

Native installation/capability authentication, complete original source execution, both final fences and all-writer exclusion, exact codec execution, original atomicity/fsync/crash recovery, current/retained replay, coherent backup/restore and compatible outer Goal terminal integration remain NOT_RUN. RequiredCheckpointSuccess is false in the bounded aggregate. No WorkNode, NodeSeed, executable queue, runtime/readiness admission, global safe-stop closure, Step 9 result or governance seal follows from these source contracts.

```yaml
plan_unit_id: BRS-025
unit_type: schema_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Coherent Workflow and bounded safe-stop custody recovery. Backup covers every genuinely issued original
  custody participant, mutable head/control, pending coordinator and required first-event/barrier state in the exact
  original scope.
gui_related: false
gui_classification_reason: Defines original runtime source, owner, storage and verification semantics without a
  visual surface.
split_recommended: false
depends_on:
- BRS-024
- SP-309
unblocks: []
acceptance_criteria:
- Backup covers every genuinely issued original custody participant, mutable head/control, pending coordinator and
  required first-event/barrier state in the exact original scope.
- Authentic source-owner phase and absence custody distinguishes genuinely unissued records from lost or unknown
  original authority.
- Restore preserves original full values, keys, versions, operation lineage, deletion/hold state and current source
  registrations without reviving native capabilities.
- Unknown source, failed flush, pending transaction or lost non-rebuildable custody remains truthful and fenced.
validation_surfaces:
- Plans/executor_cancellation_contracts/methods.json
- Plans/executor_cancellation_contracts/realm-entry-boundaries.json
- Plans/executor_cancellation_contracts/physical-families.json
- Plans/executor_cancellation_schema_resources.json
- Plans/storage_value_registry.json
risk_class: original_workflow_source_custody_or_native_admission_drift
reasoning_tier: high
context_scope: brs_025_original_source_contract
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/executor_cancellation_contracts/methods.json
- Plans/executor_cancellation_contracts/realm-entry-boundaries.json
- Plans/executor_cancellation_contracts/physical-families.json
- Plans/executor_cancellation_schema_resources.json
source_atom_ids: []
negative_constraints:
- No public command, event-membership, Goal lifecycle or retention-policy expansion.
- No fabricated source, absence, origin, receipt, current body, native authority or retrospective original enrollment.
- No numeric coercion, lossy codec, hidden effect/census member or required-flush failure removal.
- No WorkNode/NodeSeed/runtime/readiness/event-depth/global safe-stop or governance claim from source adoption.
```

ContractRef: ContractName:Plans/executor_cancellation_contracts/methods.json, ContractName:Plans/executor_cancellation_contracts/realm-entry-boundaries.json, ContractName:Plans/executor_cancellation_contracts/physical-families.json, ContractName:Plans/executor_cancellation_schema_resources.json


### BRS-026 - Coherent original Workflow Goal cancellation backup and restore

BRS-026 applies BRS-025 and SP-310 to the GRS-078 original Workflow cancellation profile. The three original audit families retain their genuine accepted V2 routes, old whole values and original keys; the additional V3 routes use the three versioned carriers plus three compact lineage families selected by `Plans/goal_workflow_cancel_contracts/physical-profiles.json`. Its nonstored schema composition grants no new stored envelope, admission or authority. Whole source, key, codec, phase and original accepted profile remain inseparable at backup and restore.

All six profiles use existing `RP-AUTHORITY-INDEFINITE@1.0.0`: actual creation anchor, indefinite retention, no new TTL/count/byte eviction, existing hold eligibility, fail-closed overflow and original privacy/deletion/restore rules. The three audit profiles inherit the original complete command/event audit meaning. The three new metadata profiles use the existing original lineage/assignment authority class. There is no new retention policy or universal content-free category. References and commitments create no hold on Goal/history/Workflow/D05/EventRecord sources and never recreate disposed source bytes. A retained terminal may report original command facts only; it cannot prove a current EventRecord or current native source remains available.

Each authoritative profile is canonical non-rebuildable custody and requires actual mandatory coherent backup. Before admission the genuine Storage owner must enroll the exact family/profile/key/schema/codec/root in its original backup/restore, deletion/hold and migration boundaries. Registry `materialized` is a source-definition classification, not proof of installed native writers or successful backup. An absent registration or missing required authority fails closed; it does not become a default policy or a rebuildable projection.

A coherent capture includes all **actually issued** records for the original scope and authentic phase/absence evidence for profiles that have not yet issued. Capture the existing SourceAudit, Stop/control/receipt, current progress head plus selected immutable epochs, SIR terminal/outcome/response, original event/first custody, versioned control publication and the three compact lineage values at their real phases. Include original positive D06 result/origin and applicable retained D05/start/native sources through their real owners. Full Goal body/control/history/origin and event/source bytes enter only while legitimately retained and required by that original boundary. An early no-effect or unknown outcome cannot be forced to contain a future assignment, D05/D06 success or publication. A family list, empty array, surviving reference or lookup failure is not coherent capture or proof of nonissuance.

Capture and release independently authenticate actual original owner/root/permission/deletion/hold/codec/backup controls before helpers and in the final pure predicate. Restore uses the protected image and genuine original Storage coordinator, applies current tombstones before disclosure, preserves newer Stop/progress/terminal truth and authenticates the original immutable selected epoch and whole outer hash. It cannot silently accept an image missing an issued mandatory family, backfill an origin, alter old keys, manufacture an EventRecord or revive a lease, native process, late reservation, callback capability or runnable release. Missing original authority remains data loss/unavailable under the existing disclosure/recovery path.

A lost or released late reservation cannot be reacquired by this stored audit. Same-owner restart may only resume a genuinely already admitted stage whose complete native fences still hold. Unknown or refused later work preserves every real earlier Stop/receipt/D05/D06/append/control effect and never fabricates no-effect or success. Retained succeeded and unsettled readers keep their distinct complete source prerequisites; neither replays cancellation or demands disposed historical bodies. Withdrawal removes current effect authority while preserving lawful original audit facts and original deletion/hold dispositions.


The SP-310 complete field classification, including actual original typed UICommandError diagnostic text, applies before admission and backup; no content is made admissible by dropping, hashing or rewriting original fields. Whole retained terminal facts do not imply present EventRecord or native source availability. Current tombstones, lawful holds and actual source retention govern release. No policy duration or source retention is extended.

Every independently callable capture, restore, verification or release helper repeats the full authentic source/owner/root/registration/permission/deletion/hold/backup/codec predicate before helpers and as the final pure predicate after every returning helper and after all helpers, without a callback or mutable gap before its own effect or disclosure. Restoration preserves actual earlier effects and immutable original terminal truth; it cannot implicitly enter an action-recovery route.

This source contract does not establish installed native capture/restore, transaction/crash qualification, complete v3 Workflow event consumers/checkpoints, event depth, native runtime/readiness admission or a governance seal. SP-310 records the unchanged readiness validator representation gap.

```yaml
plan_unit_id: BRS-026
unit_type: schema_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Coherent original Workflow Goal cancellation backup and restore. Mandatory original profile enrollment
  and actual phase-sensitive issued-record capture precede authority admission.
gui_related: false
gui_classification_reason: Defines native owner, typed source, physical custody and verification semantics without
  a visual surface.
split_recommended: false
depends_on:
- BRS-025
- SP-310
unblocks: []
acceptance_criteria:
- Mandatory original profile enrollment and actual phase-sensitive issued-record capture precede authority admission.
- Coherent images include full authentic original selected immutable progress and every actually issued required
  custody participant without demanding nonexistent future success records.
- Restore applies current tombstones, preserves newer Stop/progress/terminal facts and authenticates original
  keys, codecs, owner and backup controls.
- No missing source, EventRecord, reservation, lease, process or action capability is recreated from retained
  audit or a protected image.
- Independent capture/restore/release boundaries repeat complete authentic entry and final predicates; native
  crash/restore qualification remains unproved.
validation_surfaces:
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
- Plans/storage_value_registry.json
risk_class: original_goal_workflow_source_custody_or_native_admission_drift
reasoning_tier: high
context_scope: brs_026_original_source_contract
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
source_atom_ids: []
negative_constraints:
- No public command, event-membership, Goal lifecycle or retention-policy expansion.
- No fabricated source, absence, original acceptance, native authority, receipt, reservation or retrospective
  enrollment.
- No numeric coercion, lossy codec, stored header relabelling, dropped diagnostic branch or rewritten immutable
  terminal.
- No WorkNode/NodeSeed/runtime/readiness/event-depth/global safe-stop or governance claim from source adoption.
```

ContractRef: ContractName:Plans/goal_runtime_workflow_cancel_contracts.schema.json, ContractName:Plans/goal_workflow_cancel_schema_resources.json, ContractName:Plans/goal_workflow_cancel_contracts/entry-boundaries.json, ContractName:Plans/goal_workflow_cancel_contracts/methods.json, ContractName:Plans/goal_workflow_cancel_contracts/numeric-paths.json, ContractName:Plans/goal_workflow_cancel_contracts/physical-profiles.json, ContractName:Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json


### BRS-027 - Source-coupled started projection recovery and disclosure

BRS-025 remains the owner of mandatory coherent backup for original Workflow Start/D01 authority and genuine Event/first-receipt/seglog custody while retained. The two new SP-311 families are disposable projection/checkpoint state, not replacements for that non-rebuildable original set. Existing source family rows, keys, complete schemas, codecs, hold/deletion rules and all 27 retention-policy objects remain unchanged. A derived family backup flag never turns source backup into optional metadata.

Original goal_run.started keeps exactly RP-RUNTIME-365D@1.0.0: 31,536,000 seconds from run completion, 1,000,000 per run, 5,000,000 per project, roll_successor overflow, original holds and compact expiry. Start/D01 compact authority retains its separately declared original policy and authentic issuance. A surviving projection, checkpoint, source selector, original receipt or native commitment cannot disclose or reconstruct an expired/deleted full EventRecord or missing original native custody. No historical native Body/Control, transient producer or whole input-argument archive is added.

The complete StorageProjection contains full original typed started Event content and original commitments/receipt; it is not content-free metadata. Its disclosure remains source-coupled to genuine retained Event and complete original native custody. Exact RP-PROJECTION-3GEN@1.0.0 governs its own generation/checkpoint lifecycle: current has no TTL, retired first actual retirement plus 604800 seconds, maximum three including staged/current/retired, logical-key cap, authentic holds/references and rebuild overflow/expiry. A projection hold creates no Event or original native-source hold. Source expiry/deletion fences derivative content disclosure and requires the governed source-coupled rebuild/removal disposition; a held retained generation cannot bypass that disclosure fence or be reinterpreted as full current source. No field is trimmed or replaced by a hash to fabricate a readable partial success schema.

Checkpoint loss, corrupt row/dataset binding or incomplete generation invalidates projection coverage and triggers rebuild only from the actual complete current generic source and genuine retained native custody. Actual retention-owner gap decisions must agree with the whole SP278 selection/frontier; empty survivor scan does not prove never-started. Rebuild stages an isolated fresh generation, validates every global prefix record and native cause, and atomically cuts over row/dataset/root under the complete original Storage final fence. Unsupported relevant events halt before their row; missing expected original source yields unavailable. Never rebuild the original Event, receipt, native state, origin or capability from the projection. Original missing non-rebuildable authority retains BRS-025 data-loss/unavailable disclosure rather than being mislabeled a disposable projection loss.

Amended 2026-10-31 (DL-270, BRS-031): the StorageProjection and CombinedStorageProjection rows, checkpoints and generations are derived and are never backed up; they rebuild from retained original sources on restore. The source-lifetime, tombstone, hold, currentness and restore-ordering checks that follow stay in force for that rebuild. Their rebuild does not assert currentness: after current tombstones/deletion/permission/holds are applied, independently revalidate original source availability, actual generic selection/frontier, native owner/custody and source registrations. A stale/incomplete derivative unit is refused or lawfully rebuilt; it never overlays newer native controls, invents old bodies or recreates authority. Original protected backup cannot extend current retention or resurrect tombstoned Event content. Each actual backup, restore, janitor and passive disclosure owner independently obtains whole applicable sources before helpers and repeats the full pure predicate after all helpers with no gap to mutation/release.

Historical read returns full original facts only while its actual sources remain retained and current disclosure permitted. Current projected running read also requires the full fresh native and separate Goal controls and complete current global frontier; advanced native/D06 state is unavailable to that bounded view. Backup/restore, Event depth, real native custody, concurrency/crash/TTL/hold behavior and deterministic replay remain NOT_RUN until independently qualified. No governance seal, current runtime admission or action capability follows from these source definitions.

```yaml
plan_unit_id: BRS-027
unit_type: schema_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Complete original started-v3 source and bounded consumer ownership; native execution remains unproved.
gui_related: false
gui_classification_reason: Defines original runtime source, custody, replay and retention contracts without a visual surface.
split_recommended: false
depends_on:
- BRS-025
- SP-311
unblocks: []
acceptance_criteria:
- Exact original whole source and retained/current boundary is preserved.
- Only the existing started Event family changes; all other Event rows and all 278 Storage rows and 27 policies remain exact.
- The mandatory durable projection has complete atomic generation/checkpoint ownership.
- Source definitions do not claim installed native authority, Event depth or runtime execution.
validation_surfaces:
- Plans/goal_run_started_consumer_contracts/consumer.schema.json
- Plans/goal_run_started_consumer_contracts/methods.json
- Plans/goal_run_started_consumer_contracts/physical-families.json
- Plans/goal_run_started_consumer_schema_resources.json
- Plans/event_family_registry.json
- Plans/storage_value_registry.json
risk_class: original_started_source_or_projection_currentness_drift
reasoning_tier: high
context_scope: original_started_v3_consumer_adoption
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Executor_Protocol.md#EP-118
- Plans/storage-plan.md#SP-309
- Plans/Backup_Restore_System.md#BRS-025
source_atom_ids: []
```


### BRS-028 - Whole original cancellation source retention and combined projection recovery

Original non-rebuildable D06/D05/D01/Start/Goal/Storage/effect authority keeps its existing exact family keys, full schemas, native provenance and mandatory backup/disclosure rules under BRS025 and its original owners. The new two combined projection/checkpoint families are disposable derived state and are not backed up (BRS-031, DL-270); they rebuild on restore. Their registration does not make original source backup optional, enlarge an authority or require a historical mutable Workflow/Goal-body archive. All 27 retention-policy objects remain exact.

Original started remains RP-RUNTIME-365D@1.0.0: 31,536,000 seconds from run completion with original 1,000,000/run and 5,000,000/project caps, roll_successor, holds and compaction. Original cancelled remains RP-AUTHORITY-INDEFINITE@1.0.0 with actual original deletion/hold/backup controls. Every original native/Goal/Start compact record, process record, FileSafe journal and raw artifact retains its separate source lifetime. Indefinite cancelled retention or a projection hold does not extend another source, recreate a disposed full journal or retain raw files indefinitely.

CombinedStorageProjection contains a complete original started or cancelled EventRecord/payload plus exact original issuance/receipt/selector facts. Treat the full Event as retained source content, not metadata; do not trim fields to manufacture partial success. Every current, staged, retired or held generation has an independent actual source disclosure fence. Missing/expired/deleted original Event or required full causal/effect source makes dependent reads unavailable and triggers the lawful governed derivative rebuild/removal disposition. A historical commitment may survive its own policy but cannot substitute for missing full source. No read refreshes a source TTL or retirement clock.

The cancelled branch carries original Start metadata selectors, not a duplicate full earlier started Event. A cancellation may remain readable after lawful started Event expiry only if a complete new survivor scan and all full cancellation/native/Goal/effect/retained Start sources remain authentic and available. The started projection branch always requires its own complete original started Event. Neither an old held started generation nor a derived cancelled row may reconstruct or disclose expired original content. An old started-v3 root is not converted into the new combined root; both source contracts remain separately bound.

The existing RP-PROJECTION-3GEN@1.0.0 governs exactly the new generation lifecycle: maximum three including staged/current/retired; current no TTL; original retirement plus 604800 seconds subject to authentic holds/references; immutable first preparation/activation/retirement/successor facts; governed rebuild on expiry/overflow. Whole root/dataset binding, generation anchor and advancing frontier must remain coherent. Checkpoint loss permits only a new isolated derived rebuild from actual complete generic retained source and authentic original causal records, never original Event/native/receipt/origin/capability repair. Actual source retention gaps require the full Storage owner proof; an empty survivor scan is not never-started or never-cancelled. Unsupported relevant events halt before the row and incomplete staged coverage cannot cut over as current.

Amended 2026-10-31 (DL-270, BRS-031): derived root, generation and dataset values are never backed up; restore rebuilds them from the actual generic source and original custody, then revalidates currentness. Restore first honors current tombstones, deletion, permissions and holds, then independently revalidates actual generic source/current frontier, original custody and source availability. Stale or incomplete derivative state is refused or rebuilt; it cannot overwrite native/Goal controls, claim currentness from an old root, revive source content or substitute for missing mandatory authority. Original authority loss keeps its owner data-loss/unavailable disclosure; disposable projection loss is a different condition.

Each actual backup, restore, janitor, retained-custody and passive disclosure helper independently obtains complete applicable real source/candidate/controls before helpers and reevaluates the entire pure final predicate after every helper and immediately before its effect/release with no interleaving gap. Token/hash equality or caller checks alone are insufficient. Full current cancelled disclosure additionally requires complete fresh positive native/D05/Start and separate Goal controls at the held read boundary; historical reads assert no current state and never reconstruct historical mutable bodies. Native codec/atomicity/crash/retention/hold/backup/restore execution and Event-depth qualification remain NOT_RUN. This source adoption changes no policy, validator, runtime admission or governance lock.

```yaml
plan_unit_id: BRS-028
unit_type: schema_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Complete positive original cancelled-v3 source consumer and bounded versioned projector ownership; native execution remains unproved.
gui_related: false
gui_classification_reason: Original runtime custody and derived source currentness contract without visual presentation.
split_recommended: false
depends_on:
- BRS-025
- BRS-027
- SP-312
unblocks: []
acceptance_criteria:
- Whole original Event/native/Goal/effect sources and independent helper entry/final predicates are preserved.
- Only the cancelled Event row changes; two separate derived families preserve all 280 expected predecessor rows and all 27 policies.
- Existing started-v3 profiles and methods remain unchanged, with explicit fresh combined generation/cutover.
- Source adoption does not qualify installed native authority, Event depth, runtime or governance.
validation_surfaces:
- Plans/goal_run_cancelled_consumer_contracts/consumer.schema.json
- Plans/goal_run_cancelled_consumer_contracts/cancelled-causal-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/goal-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/filesafe-arguments.schema.json
- Plans/goal_run_cancelled_consumer_contracts/methods.json
- Plans/goal_run_cancelled_consumer_contracts/physical-families.json
- Plans/goal_run_cancelled_consumer_schema_resources.json
- Plans/storage_value_registry.json
- Plans/event_family_registry.json
risk_class: original_cancelled_source_or_combined_projection_currentness_drift
reasoning_tier: high
context_scope: positive_cancelled_v3_consumer_adoption
implementation_surfaces:
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Executor_Protocol.md#EP-118
- Plans/storage-plan.md#SP-309
- Plans/Backup_Restore_System.md#BRS-025
source_atom_ids: []
```


## BRS-029 — Mandatory original phase custody; optional coherent derived generation, source lifetime and restore ordering (2026-09-21)

```yaml
plan_unit_id: BRS-029
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: Mandatory backup preserves complete original native and compact certified authority/custody at the
  actual phase, including authentic original issuance and whole all-member Event append group, native/D01 commit
  and release. A partial restore is unavailable and mutation-fenced; generic Event-index rebuildability never makes
  original compact receipt/certification custody reconstructible. Preserve existing original source lifetimes and
  exact policies. Derived checkpoint, root, generation and dataset families are not backed up (BRS-031, DL-270); they are rebuilt from authentic original sources on restore. Apply authentic deletion/tombstone, permission, hold and source-lifetime controls
  before admission, then validate complete original sources, current owner graphs and actual generic/replay frontier
  before current disclosure or cutover. Rebuild derives only from surviving authentic original authorities; it cannot
  recreate missing native bodies, producer source arguments, expired Start events, original operation origins or
  capabilities. No held or indefinitely retained certified record resurrects deleted content or extends another
  source lifetime. This version-scoped complete family supplies the previously unbound certified-v3 identity/coordinator/Event
  selection and passive consumer source roles only for a genuine fresh pm.executor.workflow_source.all_writers.v7
  birth and pm.goal_run_certified.producer_source.v2 prepare.v2 binding. Earlier native-v6 and producer-v1 source
  editions and old started/cancelled branches retain their original closed scope; no existing birth is enrolled
  or cast. The complete methods, protocols, schemas, phase and participant tuples, isolated resource banks and physical/lifetime
  contracts under Plans/goal_certified_event_coordinator_contracts/, Plans/workflow_standard_source_contracts/native-v7/,
  Plans/goal_certified_producer_source_contracts/ (including native-v7/) and Plans/goal_run_certified_consumer_contracts/
  are normative together. Source acceptance and registry classification establish neither installed native authority
  nor execution, codec, transaction, durability, recovery, Event-depth or readiness proof. All such native evidence
  remains NOT_RUN. No WorkNode or NodeSeed is created.
gui_related: false
source_lineage:
- certified-family-placement:sha256:41a4d703b475c2668b243b043934bf0e3a0f22f33c1e663b339aa1aa2395099c
- root-placement-review:sha256:00981271bf2b645c3610804251ce240f83f3d121ab2c654b0fe98b3c5396909c
- accepted-header-source:sha256:dd464f1bec2a1691a045aec1fcd816de1c83feb70f8065f1e37ef0c053b890fe
- producer-repin-source:sha256:ad4c49b5e1fb43425a390c9cb666a95503483699779dfdb860ec770d2e06376a
- consumer-repin-source:sha256:e6f9be4094e68b5d690e93db45ba3199ccff20a1c72fe93264aadf822ed1896d
depends_on:
- PDS-003
- BRS-028
unblocks: []
acceptance_criteria:
- Preserve the complete scoped source and every original entry/final/phase/type/lifetime predicate.
- Use complete canonical resources and exact isolated original retrieval scopes; prove full inverse metadata and
  actual final acyclic hash graph.
- Native installation, authentic original source capabilities, execution, codec/transaction/durability/recovery
  and end-to-end readiness remain NOT_RUN.
validation_surfaces:
- Plans/goal_certified_event_coordinator_contracts/protocol.md
- Plans/goal_certified_event_coordinator_contracts/phase-boundaries.json
- Plans/goal_certified_event_coordinator_contracts/participant-method-tuples.json
- Plans/goal_run_certified_consumer_contracts/protocol.md
- Plans/goal_certified_family_composition.json
risk_class: original_source_authority_native_transaction_and_lifetime
reasoning_tier: high
context_scope: brs-029_whole_certified_family
implementation_surfaces:
- Plans/Backup_Restore_System.md
- Plans/goal_certified_event_coordinator_contracts
- Plans/goal_certified_producer_source_contracts
- Plans/workflow_standard_source_contracts/native-v7
- Plans/goal_run_certified_consumer_contracts
node_compile_hint:
  mode: source_contract_only
  create_worknodes: false
  create_nodeseeds: false
gui_classification_reason: Original source, native authority/custody, schema, storage or passive consumer contract;
  no new visual presentation.
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-029, ContractName:Plans/Plan_Document_System.md#PDS-003, ContractName:Plans/goal_certified_event_coordinator_contracts/protocol.md, ContractName:Plans/goal_run_certified_consumer_contracts/protocol.md, ContractName:Plans/goal_certified_family_composition.json

## BRS-030 — Verify depth and plan resolution (2026-09-27)

BRS-030 closes FS02: `cmd.backup.verify` requests carry an explicit owner-typed depth selection instead of an unexpressed handler default. Every dispatching producer (Settings manager, palette, API/automation, Doctor reverse route) presents an explicit depth or plan choice, obtains a typed `BackupVerificationAdmission` for the exact target/depth/cost it will run, and dispatches exactly one selection form: a direct `verification_depth` or an owner-resolved `BackupVerificationPlan` selector plus the admission reference. `structural` may be the presented initial offer on a surface, but that is a presentation offer only; the owner defines no implicit dispatch default, and a request without a selection is `invalid_request`.

Resolution is owner-side at dispatch. The owner resolves the referenced admission and revalidates every binding: request `backup_id`/`snapshot_id` equal the admitted target (else `verification_target_substituted` or `snapshot_not_found`); request currentness and permission equal the admitted values (else `stale_currentness` or permission failure); the plan selector, when present, is current in the plan registry and equals the admitted plan binding (else `verification_plan_stale`); and the effective depth, read scope, and cost class equal the admitted values. A direct depth becomes the requested depth unchanged; a current plan selector yields the plan's `resolves_depth`. The owner never silently retargets `latest`, substitutes another plan revision, or narrows depth to fit. `BackupPolicy.verification_policy` stays orthogonal: `required` versus `best_effort_with_unverified_terminal` decides terminal handling when verification cannot complete, never which depth runs.

Result and receipt truth follows the approved request. A completed verify result is receipt-backed by `BackupVerificationReceipt`, which retains the approved target (`backup_id`, `snapshot_id`, `manifest_id`), the approved admission reference and cost class, `requested_verification_depth`, the resolved plan binding (null for the direct form), and performed `verification_scope`. A `passed` receipt requires performed scope to equal the requested depth mapping (`structural`→`structural`, `sampled_data`→`sampled_data_read`, `full_data`→`full_data_read`); partial progress under a deeper request stays `failed` with failure and quarantine evidence. `isolated_restore_drill` receipts come only from `cmd.backup.test_restore`, never from `cmd.backup.verify`, and carry no admission. Effects at or after the admission's `expires_at_utc` are rejected. Admission, plan, and receipt joins are semantic and therefore executed by `scripts/pm_backup_verify_depth.py`; every semantic fixture declares its exact expected violation set in a case-level `semantic_expect` (absent means no violations), so expectations never depend on fixture naming. JSON Schema enforces the structural branches, coherence rules, the requested/performed mapping, and the drill-command restriction.

```yaml
plan_unit_id: BRS-030
unit_type: contract_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  cmd.backup.verify carries exactly one owner-typed depth selection: a direct verification_depth
  (structural, sampled_data, full_data) or an owner-resolved BackupVerificationPlan selector that the
  owner maps to exactly one depth and read scope at dispatch. Every verify request binds the immutable
  backup_id/snapshot_id selection and a typed BackupVerificationAdmission that the owner resolves and
  revalidates before effect: admitted target, depth, read scope, cost class, plan binding, target
  currentness, and producer permission must all match, and effects at or after admission expiry are
  rejected. Producers present an explicit depth or plan choice on every dispatch; structural may
  be the presented initial offer but the owner defines no implicit dispatch default and never infers
  depth. A superseded plan revision, currentness mismatch, unresolvable snapshot, or snapshot/backup
  substitution fails with a typed stale/substitution error and never silently retargets latest or
  another plan. BackupPolicy verification_policy (required vs best_effort_with_unverified_terminal)
  governs terminal handling only and never selects depth. BackupVerificationReceipt retains the
  approved target, admission reference, and cost class plus requested_verification_depth, the resolved
  plan binding, and performed verification_scope; a passed receipt requires performed scope to equal
  the requested depth mapping, downgrades stay failed with failure evidence, and
  isolated_restore_drill receipts come only from cmd.backup.test_restore.
  New Project/Projects Try a restore uses cmd.backup.test_restore with its exact immutable snapshot and isolated-drill admission. Check backup uses cmd.backup.verify with an explicit depth or verified plan. Neither a destination test, a preview nor unverified upload is shown as either result.
gui_related: true
gui_classification_reason: Verify depth/plan choice, immutable snapshot binding, cost/read disclosure, stale-target failure, and requested-vs-performed receipt truth are visible verify workflows.
depends_on: [BRS-004, BRS-005, BRS-007, BRS-008, BRS-015]
unblocks: []
acceptance_criteria:
  - All three direct depths and the plan-selector form validate as cmd.backup.verify requests with immutable snapshot and typed admission bindings.
  - Missing/dual depth selection, missing snapshot, missing admission, packet level spelling, and plan/admission coherence breaks fail schema validation.
  - Schema-valid stale, substituted, and mismatched requests and receipts carry explicit case-level semantic_expect violation sets evaluated by scripts/pm_backup_verify_depth.py: stale plan, wrong backup, substituted snapshot, wrong depth/plan revision, mismatched cost/read-scope, permission/currentness mismatch, unknown admission, expired effect, and invalid admission window.
  - Snapshot/backup substitution fails with verification_target_substituted; latest is never silently substituted.
  - Passed receipts match requested depth to performed scope and retain the approved target, admission, and cost truth; failed downgrades keep failure evidence; drill scope requires cmd.backup.test_restore.
  - verification_policy values change terminal handling only and cannot select or narrow depth.
  - The exact 42 command IDs are unchanged.
validation_surfaces: [Plans/backup_restore_system_contracts.schema.json, Plans/backup_restore_system_contract_fixtures.json, scripts/pm_backup_verify_depth.py, python3 scripts/pm-new-contracts-verify.py]
risk_class: unverified_or_mispriced_backup_verification
reasoning_tier: high
context_scope: backup_verify_depth_and_plan_resolution
implementation_surfaces: [Plans/Backup_Restore_System.md, Plans/backup_restore_system_contracts.schema.json, future verify dispatcher]
node_compile_hint: {mode: backup_verify_depth_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_ref:packet:2026-09-01:command_census:cmd.backup.verify
- source_report:packet-sweep-20260927/cross-contracts:CC-F01
- source_report:packet-sweep-20260927/forge-sep01:FS02
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: [cmd.backup.verify]
negative_constraints: [Do not accept the packet level spelling as a verify input., Do not infer verify depth from policy required/best-effort handling., Do not silently retarget latest or substitute a plan revision., Do not record a passed receipt whose performed scope differs from the requested depth., Do not add or rename command IDs for depth selection.]
owner_hints: [Plans/Backup_Restore_System.md]
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-030, SchemaID:pm.backup_restore_system.contracts.v2

### BRS-031 - Background Backup Capture And The Shown Loss Window

```yaml
plan_unit_id: BRS-031
unit_type: contract_requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  DL-270 card 8. BRS-005's capture barrier is brief: it records a consistent point across the stores, the seglog
  sequence, the redb read snapshots and the payload references, and then releases, within 250 ms at p99. Sealed
  segments and payload packs are immutable and copy in the background, incrementally, while PM keeps running; redb
  copies from a read snapshot; derived families are not backed up and rebuild on restore. No backup holds the
  writer lock for its copy. The active segment is copied as its exact prefix up to the recorded point, through a
  handle opened at the capture; it is append-only below that point and rotation renames it without rewriting it,
  so appends that continue meanwhile never change the copied bytes, and restore rebuilds any custody row past the
  redb snapshot from the restored commit frames (SP-336). PM keeps one backup-status record, which every surface
  that shows backup state reads: the last complete backup, its verification level, and what a restore from the
  newest backup at Structure verified or higher would lose, its time and its last event. A newer backup that has
  not verified is shown beside it, never instead of it. Where each surface shows it belongs to that surface's
  owner. A test proves the captured point is consistent across every store.
  The backup-status record's fields take the types of Plans/backup_restore_system_contracts.schema.json $defs.
  last_complete_backup_ref is a nullable_stable_id, null before the first complete backup, and
  last_complete_verification_level is a nullable integrity_verification_level, null exactly when that ref is null.
  last_verified_backup_ref is a nullable_stable_id naming the newest backup at Structure verified or higher, null when
  none exists. last_verified_level is a nullable integrity_verification_level limited to structure_passed,
  sampled_data_passed or full_data_read_passed; last_verified_captured_at_utc is a nullable timestamp of its capture
  point; and last_verified_last_event_seq is a nullable non-negative integer, the seglog sequence its capture barrier
  recorded, so a restore from it loses everything written after that time and sequence; these three are null exactly
  when last_verified_backup_ref is null. newer_unverified_backup_ref is a nullable_stable_id naming a newer backup
  whose level is not_run or failed, shown beside the verified one, and newer_unverified_level is its nullable
  integrity_verification_level, null exactly when that ref is null. archive_pause_status (BRS-033) is the nullable
  status of Plans/project_system_contracts.schema.json $defs project_archive_backup_child_result_v1 (paused,
  no_policy, not_reached or refused), null when no archive pause applies. Restore lineage (BRS-033) is the nullable
  object restore_lineage, of Plans/backup_restore_system_contracts.schema.json $defs
  application_restore_lineage_admission_v1, null when no app-workflow restore lineage applies.
  BRS-033 adds archive-pause status and restore lineage without making Projects a second status calculator. Keep last complete and last verified visible beside a newer failed/unverified attempt. New Project default inclusion and app canonical record coverage do not change the brief capture barrier or grant a long writer lock.
gui_related: true
gui_classification_reason: "Shows the last verified backup and what a restore would lose."
split_recommended: false
depends_on: [BRS-005]
unblocks: []
acceptance_criteria:
  - "A backup never holds the writer lock while it copies."
  - "The capture barrier records one consistent point across all stores within 250 ms at p99."
  - "Every surface that shows backup state reads the one backup-status record, including the last verified backup and what a restore from it would lose."
  - "A backup taken while appends continue restores exactly its recorded point."
validation_surfaces:
  - "python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: backup_writer_pause
reasoning_tier: high
context_scope: dl270_backup_capture
implementation_surfaces:
  - "Plans/Backup_Restore_System.md"
  - "Plans/storage-plan.md"
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-270
- /mnt/Cursor/share/puppet-master/2026-10-30-storage-compression-review/README.md, SHA-256 05aa90cf844b3b65b0bad394fc43136669d2f228b2cccfe7a7acdfe80c22efe4
  (decision packet)
- /mnt/Cursor/share/puppet-master/2026-10-30-storage-compression-review/decision-cards.json, SHA-256 27a79f44c4a56a63ff2864a8e57fe6389507ffc56e939c1477408546117e502c
  (card text and options)
- /mnt/Cursor/share/puppet-master/2026-10-30-storage-compression-review/answers-2026-10-31.jsonl, SHA-256 e77364da11705bc6e50b35e50c252faea49f13cbfe193cd23f936db4e6c99637
  (Jared's answers)
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
  - "BRS-005"
negative_constraints:
  - "Do not pause writers for the length of a backup copy."
owner_hints:
  - "Plans/Backup_Restore_System.md"
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-270, ContractName:Plans/Backup_Restore_System.md#BRS-005, ContractName:Plans/storage-plan.md#SP-336


## Projects refresh accepted owner addendum (2026-11-03)

### BRS-032 - New Project backup choice and first policy

```yaml
plan_unit_id: BRS-032
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: |-
  Onboarding and New Project use the same Backup owner flow. Before any sign-in, the reviewed setup records non-secret destination family/profile/locator, work Server/Project intent and actual bucket/container/drive/folder/prefix/endpoint/region where applicable, inclusion mode and policy choice. Unknown account/path information is labelled pending rather than invented; protected auth fields never enter the draft. The simple flow offers local_nas, google_drive, onedrive, aws_s3, backblaze_b2, s3_compatible, sftp and webdav. Azure Blob, GCS and rest_server remain in Settings with a pointer; all eleven existing owner families and exact transport distinctions survive.

  After verified Project listing, optional Finish protecting your work resolves the real Project scope, selected destination/profile and current auth, independently verifies the actual place, offers Use existing without reinitializing repositories, runs the approved bounded non-destructive canary test with cleanup receipt, and exposes exact encryption/inclusion/schedule/retention/cost preview. A NAS holding source files is refused as that Project loss-protection destination over SSH/PM, SMB/NFS, connected drive or same-device Server routes; owner backing-device identity, never names alone, decides. A changed source/destination invalidates the old comparison and preview.

  Normal new policy includes PM data, files and complete recoverable Git/JJ history under BRS-002, excluding secret bytes. Advanced PM-data-only and selected-source choices disclose omitted dependencies. Automatic daily Standard uses backup-policy-seed:2026-09-01-7-4-6 with seven daily, four weekly and six monthly points; Advanced exposes timezone, time, manual/automatic and actual editable counts. No More/Fewer presets are admitted and existing choices are never overwritten by the seed.

  cmd.backup.policy.update remains the sole policy writer with handlers::backup_restore::backup_policy_update. Its versioned first-policy variant is create-if-absent under absent-key CAS for the exact Server/Project owner key, destination identities and preview hash, permission/currentness, exact return and idempotency. A simultaneous first creator conflicts/re-observes, never overwrites; an ordinary update requires the actual expected revision. Replaying a successful first create returns the same policy/result with no new schedule/occurrence or key. No policy.create command is introduced. Policy acceptance is not a completed backup; cmd.backup.project.create and explicit verify/test_restore retain their own authorities.

  Save/Copy/Print, acknowledge_saved and test of the Recovery Kit use the existing human-only no-store audience/Client-bound Backup routes with exact return and expiry. The kit is locator hints and recovery material, not a cloud login, PM escrow or fixed-word-format promise. Later remains available: pending destination test, key or policy work is reported and never reverses committed Project listing. Projects consumes BRS-031 last complete/last verified plus newer failed or unverified attempts; it never calls preview, upload or a destination test a verified backup.
gui_related: true
gui_classification_reason: Defines visible setup, choice, status, recovery or exact return behavior.
depends_on:
- BRS-002
- BRS-004
- BRS-008
- BRS-012
- BRS-013
- BRS-015
- BRS-018
- BRS-030
- BRS-031
unblocks: []
acceptance_criteria:
- Destination locator and inclusion/policy are previewed before sign-in; protected input and auth remain outside
  draft storage.
- First-policy create, replay, concurrent create, stale preview/destination, existing-policy update and partial
  failure have exact typed outcomes.
- All source routes detect same-device NAS refusal, with unknown identity handled honestly.
- Standard uses 7/4/6; Advanced actual counts and existing choices remain; no preset or hidden schedule duplication.
- Later and failed test/Kit/policy leave a listed Project intact and incomplete backup truth visible.
validation_surfaces:
- Plans/backup_restore_system_contracts.schema.json
- scripts/pm-projects-refresh-contracts.py
risk_class: identity_authority_or_false_completion
reasoning_tier: high
context_scope: projects_refresh_brs_032
implementation_surfaces:
- Plans/Backup_Restore_System.md
- future existing owner handlers; handler_unavailable until native evidence
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- '/mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#P8; BUILD-SPEC §18.1 #12/13/14/20; R3 §3'
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-e
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/BUILD-SPEC-split-v2.md#18-and-21
preserved_exact_tokens:
- Use existing
- Standard
- Advanced
- backup-policy-seed:2026-09-01-7-4-6
- cmd.backup.policy.update
- handlers::backup_restore::backup_policy_update
- absent-key CAS
- Recovery Kit
negative_constraints:
- Do not introduce cmd.backup.policy.create, overwrite an existing repository or use an empty/zero revision as an
  unfenced create.
- Do not restore/copy credentials, bypass human-only Kit delivery or make a new backup/restore owner.
- Do not mistake destination test, accepted policy, preview or upload for verified restore safety.
owner_hints:
- Plans/Backup_Restore_System.md
compatibility_only_notes:
- Existing exact historical Project requests/results/receipts remain readable under their original version; no in-place
  reinterpretation.
stale_retired_dispositions:
- Earlier pending decision labels are superseded by the approved packet; native implementation and governance certification
  remain unproved.
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-032, ContractName:Plans/Plan_Document_System.md#PDS-003

### BRS-033 - Archive pause, app custody and conversion-aware restore

```yaml
plan_unit_id: BRS-033
unit_type: integration_contract
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: |-
  P9 Project archive pauses that Project automatic backup schedule under the Backup owner and protects last-known-good, held and pinned recovery points. Project Registry owns archive; its acknowledged owner consequence consumes the shared project_archive_backup_child_result_v1 and carries exact Project/policy revision, archive transition/occurrence fence and idempotent pause result. Failure or unreachable scheduler is shown as an incomplete pause, never silently certified. Archive admits no prune/delete and does not stop an already captured run by UI inference. Unarchive rechecks current Backup policy, scheduler/Stop/eligibility and missed-run rules; it never silently starts a backup, clears a stop or bursts a backlog. Explicit Back Up Now remains separately available subject to normal owner admission.

  Full Server Backup includes canonical app chats/history, scratch notebook, Goals/GoalRuns/control/history, Crew/coordination/boards, Assistant Plans/Deep Plan ledgers/bundles/PlanRuns/adherence, scheduled messages/tasks/windows/consents/occurrences and app Stop/pause custody admitted by their owners. Visible No project chat folders are included by default as optional source families; exclusion and unreachable content are recorded in the manifest and never called complete. Store capture keeps DL-270 brief barrier/coherence, one writer, source retention/holds and the same counterpart caps. Derived indexes/caches rebuild and never replace canonical bodies or accepted sources. Settings-level records follow their admitted server/home custody; backup does not transfer operational authority or credentials.

  After chat conversion, Project Backup includes the full destination-owned copied conversation, destination notebook and linked new Goal/Plan/Crew records and explicitly re-admitted destination schedules. Optional association rebind remains unavailable until its separate complete owner protocol is admitted. Original app event/body/approval bytes remain at original scope and sealed source custody according to ACD-511/N25; an app copy expiring after Undo never purges independently retained canonical task/body/audit or shared payload anchors. Restoring old app chat/history compares the current conversion lineage/tombstone/cutover generation before activation, preventing two live copies or old schedules firing again. A restore may retain historical content without admitting a second writer or source continuation. Cross-Server transfer requires current owner evidence, not a string path.

  Restore as New rewrites PM-internal identities/references only. External forge host/account/repository identity remains non-authoritative lineage until explicit Source Control/Forge rebind and current remote validation. Restored credential refs, approvals, execution leases, schedules, Stop state and provider routes do not auto-authorize or resume work; original owner recovery/activation rules govern. Project archive/rename/remove and conversion Undo never delete a remote repository, branch, external backup or modified work.

  Full Server Backup includes the settings-home Everywhere values/history and their admitted home metadata. Project Backup/restore covers only Project own values and destination records and cannot replace Everywhere or elect a settings home; any home replacement is an explicit protected owner restore. BuildGrant, CreatedResourceManifest, grant/Stop/revocation and action/recovery evidence are retained canonical build history under their admitted Project scope and coherent backup graph, not disposable projections. A restored grant is historical evidence, never resurrected authority, and the existing original phase-custody rules including BRS-029 remain exact. Where no safe inverse exists, the owner action report says No safe Undo.

  WN-021 and AMS-054 also enroll canonical application-thread notebook checkpoints and memory/gist/teaching records in coherent Full Server Backup where their owner retention policy requires them. Thread-only isolation, verification/source restrictions, independent holds and public_safe rule ownership remain intact; derived indexes/caches are not replacement custody and these bodies never enter Settings copy or a Starter.

  The CV-366/367 and SP-349/350/351/352/353 source contracts require the coherent Full Server Backup manifest to retain the actual canonical app Goal body/history/origin/control/receipt/association sources; Crew definitions/runs/transcripts/board/coordination; Assistant Plan exact revisions/ledger/bundle/PlanRun/adherence and To-Dos; scheduled-message/window/consent/correlation/occurrence/pause/Stop sources and durable timer dedupe; and scratch notebook/checkpoint/payload/restriction custody. Include chat folders is optional and on by default. Project Backup includes the full converted conversation and destination-owned canonical records, while independently retained app task/audit sources and holds follow their actual owner lifetimes after Undo expires. The CV-366/367 and SP-349/350/351/352/353 source/retention graph, including required permission/build evidence, is mandatory; missing durable root, policy or authentic source is a typed unavailable/incomplete capture, never inferred completeness from a receipt or cache.

  Before restored content becomes live or any timer is admitted, the owner checks current thread lineage, cutover generation, source and target writer, deletion/tombstone, holds, user_stop_epoch and app/Project/per-task pause/Stop. An old app backup cannot undo a current deletion, clear a newer Stop/pause, revive source continuation, produce a second live chat/run or dispatch an occurrence twice. Retaining historical evidence does not activate it. Protected restore, Recovery Kit and original BRS-029 source/cancellation custody remain exact; derived events/projections cannot reconstruct missing accepted source or authority.
gui_related: true
gui_classification_reason: Defines visible setup, choice, status, recovery or exact return behavior.
depends_on:
- BRS-002
- BRS-006
- BRS-015
- BRS-020
- BRS-031
- PJCT-002
unblocks: []
acceptance_criteria:
- Archive pauses future Project occurrences once, preserves existing copies and reports unreachable/partial pause
  honestly.
- Unarchive and restart re-evaluate eligibility without a hidden backup or backlog burst; explicit user backup remains
  normal owner work.
- Full Server capture and restore include app canonical Goal/Crew/Plan/schedule/notebook custody coherently, with
  visible chat-folder inclusion default on and explicit exclusions.
- Old app restore after conversion cannot activate duplicate chat/task/schedule writers; canonical source retention
  survives chat Undo expiry.
- Restore-as-new remaps PM identities while external repository identity remains inert lineage until revalidated.
- >-
  The Full Server manifest includes each app body/source/control/receipt/association, Crew transcript/board, Plan/To-Do and schedule/timer-dedupe dependency coherently; missing authentic source/root/policy or an excluded/unreachable family is reported.
- >-
  Restore of a stale pre-cutover or pre-deletion archive checks both writers and current tombstone/holds/Stop/pause before visibility or timer admission; no duplicate writer, resurrected deletion or second occurrence is admitted.
- >-
  Chat Undo expiry cannot purge independently retained canonical task/permission/audit/shared-payload sources; restored grants remain historical and rebind stays unavailable without its own admitted protocol.
validation_surfaces:
- Plans/backup_restore_system_contracts.schema.json
- scripts/pm-projects-refresh-contracts.py
risk_class: identity_authority_or_false_completion
reasoning_tier: high
context_scope: projects_refresh_brs_033
implementation_surfaces:
- Plans/Backup_Restore_System.md
- future existing owner handlers; handler_unavailable until native evidence
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#P9; N13/N20/N24/N25/N26; latest app Goal/Crew/Plan/schedule
  rulings
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-e
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/BUILD-SPEC-split-v2.md#18-and-21
- 'Jared, 2026-11-03 (verbatim): Those look good, except goals and crew should be allowed in no project.'
- 'Jared, 2026-11-03 (verbatim): Plan mode and scheduled tasks are also available in no project. It''s only planning
  wizard/prd builder/orchestrator that isn''t.'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-E02'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/B-requests.md#B-E01'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/Fd-requests.md#Fd-E01'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-E01'
preserved_exact_tokens:
- last-known-good
- Full Server Backup
- No project
- N25
- ACD-511
- DL-270
- Restore as New
- PM-internal
- BuildGrant
- CreatedResourceManifest
- No safe Undo
- Everywhere
- 'project_archive_backup_child_result_v1'
- 'Include chat folders'
- 'Project Backup'
- 'thread lineage'
- 'user_stop_epoch'
negative_constraints:
- Do not prune/delete on archive or clear operational Stop on unarchive.
- Do not create a separate app backup engine, unlimited bucket, second live writer or synthetic Project.
- Do not copy approval, credential, grant or execution authority through history/restore/conversion.
owner_hints:
- Plans/Backup_Restore_System.md
compatibility_only_notes:
- Existing exact historical Project requests/results/receipts remain readable under their original version; no in-place
  reinterpretation.
stale_retired_dispositions:
- Earlier pending decision labels are superseded by the approved packet; native implementation and governance certification
  remain unproved.
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-033, ContractName:Plans/Plan_Document_System.md#PDS-003

## Screen buttons addendum (2026-12-24)

### BRS-034 - The Window Test Recovery Kit

```yaml
plan_unit_id: BRS-034
unit_type: requirement
status: accepted
owner_doc: Plans/Backup_Restore_System.md
canonical_text: >-
  Confirm it's you, in the window Test Recovery Kit, sends cmd.backup.recovery_key.test. The human step-up that BRS-012
  asks for is the first part of that request: the person proves who they are on this device and gives the kit in the
  protected window. Only then do the three steps run, on the server that owns the backups: the kit can be read, its key
  opens the newest backup that is complete, and a few files are read back and compared.
  The files are compared with the hashes in the manifest of that same backup. The files of the project as they are now play
  no part, because they may have changed since.
  They are written to a folder that the server makes for this test in its own private data, which only its own account can
  open (0700). It is never the project, a shared temporary folder or a destination. The folder is removed when the test
  ends, however it ends, and at its next start the server removes one that a crash left behind.
  Without a kit that was saved, Confirm it's you is greyed out and says: Save the recovery kit first. Without a complete
  backup it says: Make a backup first. A destination that cannot be reached makes step 2 fail with that reason.
  Check again sends no command. It reads the state of that same test anew, for a person whose window was closed meanwhile
  or whose connection was gone. It is greyed out while no test was started and says: Confirm it's you first.
  The three steps are parts of the work behind operation_ref of the answer, and each shows Waiting, Running, Passed or Failed
  with its reason. Only a test whose three steps passed sets Tested: kit_confirmation of the recovery set becomes
  unlock_tested, and verified_at_utc of the key slot that opened the backup has the time. While a test runs, Confirm it's you
  is greyed out and says: The test is running. Close leaves a running test alone, and opening the window again shows it. When the server ends in
  the middle, the test counts as Failed with that reason, and an earlier Tested stays with its old time.
  While the protected window does not exist, Confirm it's you is greyed out with handler_unavailable.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [BRS-012]
unblocks: []
acceptance_criteria:
  - "The person confirms, and the kit is of an older key: step 2 says Failed and why, and the kit is not shown as tested. Wrong: Tested, because the file could be read."
  - "A file was changed in the project after the backup: step 3 passes, because the file fits the manifest of the backup. Wrong: it fails because the project has another content."
  - "A block of the backup is damaged: step 3 says Failed and names the file. Wrong: Passed, because the key opened the backup."
  - "The server is ended during step 3: after the start its private test folder is gone and the test says Failed. Wrong: files from the backup lie on the disk."
  - "Check again is pressed three times during one test: one test runs. Wrong: three."
  - "Confirm it's you is pressed while step 2 runs: it is greyed out. Wrong: a second test starts beside the first."
  - "The window is closed during step 3 and opened again: the same test is shown. Wrong: it was cancelled or starts again."
  - "There is no backup yet: the button is greyed out with its sentence. Wrong: step 2 waits for ever."
  - "The person refuses the step-up: nothing of the kit was read and all three steps say Waiting. Wrong: step 1 ran before."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: kit_is_shown_as_tested_without_a_test
reasoning_tier: standard
context_scope: recovery_kit_test_window
implementation_surfaces:
  - Plans/Backup_Restore_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 2"
preserved_exact_tokens:
  - "BRS-034"
  - "cmd.backup.recovery_key.test"
  - "Confirm it's you"
  - "Check again"
negative_constraints:
  - "Do not add a command for either button."
  - "Do not write the kit or its key into a record, a log or the test folder."
  - "Do not compare with the files of the project."
owner_hints:
  - Plans/Backup_Restore_System.md
```

ContractRef: ContractName:Plans/Backup_Restore_System.md#BRS-012, ContractName:Plans/UI_Command_Catalog.md#UCC-151
