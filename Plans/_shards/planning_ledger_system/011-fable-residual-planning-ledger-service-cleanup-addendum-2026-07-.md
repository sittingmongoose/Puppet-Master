# Shard 011: FABLE Residual Planning Ledger Service Cleanup Addendum - 2026-07-07

Source: `Plans/Planning_Ledger_System.md`

Source lines: L1039-L1335

Source SHA256: `c1bd72092829e9bf975f286c9af7ba8786167f2c79e4da90c54288e0f05216b1`

---

## FABLE Residual Planning Ledger Service Cleanup Addendum - 2026-07-07

This addendum closes only residual FABLE Critical/High Planning Ledger rows for native service storage/API boundaries. It keeps the ledger as planning/source memory and does not write canonical Plans except through explicit compile phases.

### PLS-019 - Native Ledger Service Storage And API Boundary

```yaml
plan_unit_id: PLS-019
unit_type: schema_contract
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  Native Ledger Service is an in-process API boundary over the ledger storage plan, not an implied network daemon.
  Its canonical source memory is the seglog EventRecord stream (SP-339); the governed ledger directory is the
  bootstrap incarnation (PLS-002). Redb indexes, Markdown and exports are derived views. The service exposes append_event,
  commit_turn, recover_turn, snapshot_state, import_package, and export_package request/response shapes with monotonic
  revision and CAS (PLS-015), idempotency, source_ref, actor_ref, and validation receipt fields.
  Plans/prd_planning_runtime_contracts.json native_ledger_service defines the compact_ledger operation fields in its
  compact_ledger row and the package metadata fields for import_package and export_package in its import_export row.
  Deep Plan revisions retain older sessions as immutable history (PLS-020). Planning Wizard promotion never writes
  back into a sealed session (PLS-021), and a sealed source app ledger stays immutable (PLS-024).
  Field types of the request and response fields the acceptance criteria name: ledger_id is a non-empty string (only
  bootstrap ledgers use the pldg- id form of Plans/ledgers/v2/schemas/ledger_core.schema.json ledger_id); event_id,
  turn_id,
  last_committed_turn_id and recommended_replay_start_event_id are non-empty strings, the last two null when no turn
  has committed or nothing needs replay; idempotency_key is a non-empty string; event_type is one of the closed list
  ledger_opened, exchange_recorded, command_recorded, source_intake_recorded, compile_recorded, audit_recorded,
  recovery_recorded and bootstrap_event_imported; payload is the closed JSON object the Native Ledger Service record
  kinds table after this unit gives its event_type (each value is a planning-ledger record kind); source_ref is a nullable non-empty string; actor_ref is a
  non-empty string; parent_event_ids[], accepted_atom_ids[], rejected_atom_ids[] and unapplied_event_ids[] are arrays
  of unique non-empty strings; open_item_updates[] is an array of OpenItemUpdate objects and conflict_records[] an
  array of RecoveryConflict objects, both typed in the item tables after this unit; expected_projection_version,
  expected_current_version, committed_projection_version and projection_version are non-negative integers,
  expected_projection_version nullable when omitted; validation_receipt_ref is a non-empty string.
  Failure results, each a refusal that writes nothing. After scope and authorization checks, request validation runs
  first: append_event refuses with invalid_request an event_type outside the closed list or a payload
  that does not match its event_type's payload schema, and commit_turn refuses with invalid_request an
  open_item_updates[] item that is not an OpenItemUpdate object of the item table. Then append_event and
  commit_turn resolve an existing key and digest (append_event by idempotency_key, commit_turn by turn_id): the
  same key and digest returns the original event or result, and a different digest is idempotency_conflict; the digest
  is the SHA-256 of the request's canonical JSON (keys sorted, no insignificant whitespace, UTF-8) without its
  idempotency_key. Only a
  new write runs the version check, returning stale_revision when expected_projection_version (append_event, when set)
  or expected_current_version (commit_turn) differs from the current version, a new commit_turn refuses with
  invalid_request an open_item_updates[] item whose record_id is not upserted in the same turn at its record_revision,
  and a new append_event refuses with
  invalid_request a ledger_opened on a ledger that already has an event and any other event_type as the first record of
  a newly created native ledger (an imported bootstrap ledger starts with its bootstrap_event_imported events).
  A failed commit after partial writes leaves the prior committed revision visible and the thread ledger_sync_blocked
  (PLS-015), including an interruption after append and record upsert but before the ledger_turn_commit_receipt.
  Recovery reports last_committed_revision,
  repair_actions and ledger_sync_blocked_state as required by Plans/prd_planning_runtime_contracts.json
  native_ledger_service recover_turn. It repairs the turn without duplicating effects on retry and clears the block
  only once the append log, records, projections and handoff state agree on revision. A handoff at an older revision
  is handoff_stale even when its last_event_id matches the last committed event. While the thread is
  ledger_sync_blocked, append_event and commit_turn refuse
  every write except recover_turn's own repair with ledger_sync_blocked. For PRD Builder answer upsert, PRDB-024 maps
  the ledger_sync_blocked owner state to the degraded disabled reason under the common CV-333 response envelope.
  import_package returns import_path_traversal, import_absolute_path,
  import_symlink_escape, import_package_too_large, import_expanded_too_large, or import_ledger_collision (an id or
  name collision with no recorded replace or keep-both policy).
  Before publishing any imported projection, import_package validates hash_manifest and the target existence,
  kind, project, revision and hash of each reference. A valid manifest with a reference into the wrong project
  fails that check. Compaction preserves forwarding or tombstone refs for every certified edge
  (PLS-015 and Plans/prd_planning_runtime_contracts.json cross_record_referential_integrity).

  Open question (owner): PLS-015 and the PLS-019 runtime row require idempotent recovery effects and an auditable
  repair. Should the recovery key use ledger_id and turn_id or a dedicated key? Should an exact retry return the
  original result or a current recovery observation, and should it reuse the original receipt or record a separate
  audit observation?

  Open question (owner): PRDB-011 determines the resulting conflict states. What should OpenItemUpdate.change record
  when first detection resolves automatically and both opened and resolved apply, or when an explicit reopen resolves
  automatically and both reopened and resolved apply? When withdrawing a selected claim moves a standing resolution
  into a block without explicit reopen, should opened extend to entry into a block or should updated extend to that
  claim-driven change?
gui_related: false
gui_classification_reason: Ledger service storage and API boundaries are planning infrastructure contracts, not GUI presentation.
depends_on: [PLS-002, PLS-015]
unblocks: []
acceptance_criteria:
  - append_event requires ledger_id, event_id, idempotency_key, event_type, payload, source_ref?, actor_ref, parent_event_ids[], and expected_projection_version?.
  - commit_turn requires ledger_id, turn_id, accepted_atom_ids[], rejected_atom_ids[], open_item_updates[], expected_current_version, and emits committed_projection_version plus validation_receipt_ref.
  - recover_turn requires ledger_id and turn_id and returns last_committed_turn_id, unapplied_event_ids[], projection_version, conflict_records[], and recommended_replay_start_event_id. Recovery is idempotent and records repairs in a ledger_recovery_receipt (Plans/prd_planning_runtime_contracts.json native_ledger_service recover_turn).
  - Interrupt a turn after append and record upsert, before its ledger_turn_commit_receipt. Observe the prior committed revision with no partial visible advance, and observe last_committed_revision, repair_actions and ledger_sync_blocked_state through recover_turn. The block clears only at four-way revision agreement, and retrying recovery produces no duplicate effects (PLS-015 and Plans/prd_planning_runtime_contracts.json native_ledger_service).
  - With the append log, records and currentness projection at the committed revision, give the handoff the last committed event ID and an older revision. Recovery reports handoff_stale and requires rewrite_handoff before clearing ledger_sync_blocked, with no projection_stale finding for the currentness projection (PLS-015).
  - import_package rejects path traversal, absolute paths, symlink escape, package-size overflow, expanded-size overflow, and ledger id/name collision unless explicit replace or keep-both policy is recorded. It validates hash_manifest before imported state is visible (Plans/prd_planning_runtime_contracts.json native_ledger_service import_export). Bootstrap record import preserves record identity, source refs, decisions, questions, blockers, corrections, and gui_related classification (PLS-002).
  - import_package verifies target existence, kind, project, revision and hash before any imported projection is visible. A package with a valid hash_manifest and a wrong-project target is rejected before projection publication. After compaction every certified edge still has its forwarding or tombstone ref (PLS-015 and Plans/prd_planning_runtime_contracts.json cross_record_referential_integrity).
  - Storage bindings name the seglog EventRecord stream as the canonical source memory of the Native Ledger Service and mark redb/search/projection/export surfaces as rebuildable derived views. Amended 2026-10-31 (DL-270): per SP-339 the service keeps no always-on JSONL mirror or JSON state files; JSONL or JSON appear only as pm export output on request. JSONL/JSON files remain canonical only for the bootstrap ledger under Plans/ledgers/v2/.
  - append_event accepts only an event_type of the Native Ledger Service record kinds table with a payload that matches that type's closed payload schema, and refuses any other request with invalid_request before key resolution, writing nothing; ledger_opened is the first record of a newly created native ledger and is refused on a ledger that already has an event, while an imported bootstrap ledger starts with its bootstrap_event_imported events and import_package never synthesizes a ledger_opened (a new write that breaks this is refused with invalid_request after key resolution), and compact_ledger, export_package and import_package append no event of their own.
  - commit_turn refuses with invalid_request, writing nothing, a malformed open_item_updates[] item before key resolution and, on a new write after it, an item (item_kind, record_id, record_revision, change) whose record is not upserted in the same turn at that revision, so an exact replay returns its original result; recover_turn returns each disagreement it finds as a RecoveryConflict whose repair_action is the one its conflict_kind fixes, and the thread stays ledger_sync_blocked while any remains.
  - Exercise first detection and a later claim change that leaves the conflict blocked as separate updates. Also exercise an explicit reopen that resolves automatically and withdrawal of a selected claim that leaves equally ranked claims with different values. Each update identifies the upserted ConflictRecord at its new record_revision; the reopened record takes the automatic tie-break outcome and the withdrawal becomes blocked_requires_user_decision (PRDB-011).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/fable-20260706 --require-closure-matrix --require-effective-status --source-artifact residual_feature_contract_findings.jsonl
risk_class: fable_residual_ledger_service_boundary_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: native_ledger_service_storage_api_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:1190
  - fablereport.md:1191
  - fablereport.md:1192
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "Native Ledger Service"
  - "storage-backed"
  - "append_event"
  - "commit_turn"
  - "recover_turn"
  - "import"
  - "export"
negative_constraints:
  - Do not turn ledger source memory into canonical product prose without an explicit compile request.
  - Do not imply a network service, runtime dispatch, WorkNode creation, NodeSeed creation, executable queue, implementation file, or production build task.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/storage-plan.md
```

Native Ledger Service record kinds (PLS-019). These are planning-ledger record kinds, not Event Authority event families. Emitting any of them as a product event requires an Event Authority registration request. An append's `event_type` field carries one of them. A turn appends the event or events whose rows below describe what it committed (one per kind of action, so `commit_turn` carries plural `append_receipts`). Every payload is a closed object: the fields listed are all of its fields and each is required. The thread and topic binding travels in the event envelope (`Plans/prd_planning_runtime_contracts.json` `native_ledger_service` `append_event`: `thread_id`, `topic_id_or_null`), not in the payload, and a record upsert cites the events it comes from in `source_event_ids` (`upsert_record`). `compact_ledger`, `export_package` and `import_package` append no event of their own: their receipts (`ledger_compaction_receipt`, `ledger_import_export_receipt`) record them, an imported native package's events keep their `event_id` and `event_type`, and a bootstrap ledger's events arrive as `bootstrap_event_imported`.

| `event_type` | Appended when | Payload fields and types |
| --- | --- | --- |
| `ledger_opened` | A native ledger is created; it is the first record of a newly created ledger and is never appended to a ledger that already has an event, so a ledger imported from a bootstrap ledger has none (PLS-002, PLS-009, PLS-015, and PLS-020 for a Deep Plan session). | `ledger_profile`: enum `prd_builder`, `planning_run`, `compile_source` or `assistant_deep_plan` (topics are `topic_id`-scoped records inside their Planning Run ledger, PLS-014); `owner_ref`: non-empty string, the PRD Builder workspace, PlanningRun, compile source or DeepPlanLedgerSession the ledger backs; `summary`: non-empty string. |
| `exchange_recorded` | A substantive PRD Builder, Planning Wizard or Deep Plan conversation exchange (PLS-006, PLS-014). | `turn_id`: non-empty string, the turn its `commit_turn` commits; `message_refs`: array of at least one unique non-empty string, the exchange's user and assistant messages; `summary`: non-empty string. |
| `command_recorded` | A user command, other than `cmd.prd_builder.source.import` (which records `source_intake_recorded`), whose committed effects write the ledger, such as `cmd.prd_builder.answer.upsert` (receipt effect `append_event`), the PRD Builder annotation, conflict, reopen and revision commands, and Planning Wizard topic operations and amendments. | `turn_id`: non-empty string; `command_id`: non-empty string, the canonical catalog id (a compatibility alias is recorded as the canonical id it projects to); `dispatch_id`: non-empty string, the `dispatch_id` of the command's response (`Plans/ui_command_response.schema.json`); `summary`: non-empty string. |
| `source_intake_recorded` | PRD Builder source intake, projection, extraction or controller reduction results are recorded (PLS-014; the `source_manifest`, `source_projection`, `extraction_result` and `reduction_receipt` records of `Plans/prd_planning_runtime_contracts.json`). | `turn_id`: non-empty string; `source_ids`: array of at least one unique non-empty string; `receipt_refs`: array of at least one unique non-empty string, the intake, projection, extraction and reduction receipts recorded; `summary`: non-empty string. |
| `compile_recorded` | A ledger-to-Plans compile phase or a topic compile writes its targets (PLS-011, PLS-014; the `topic_plan_draft` record). | `turn_id`: non-empty string; `compiled_atom_ids`: array of at least one unique non-empty string; `target_refs`: array of at least one unique non-empty string, the Plans documents, PlanUnits or topic plan drafts written; `summary`: non-empty string. |
| `audit_recorded` | An audit, repair or closure cycle is recorded (PLS-012, PLS-014; the `topic_audit_cycle` record). | `turn_id`: non-empty string; `audit_id`: non-empty string; `finding_refs`: array of unique non-empty strings; `closure_refs`: array of unique non-empty strings; `summary`: non-empty string. |
| `recovery_recorded` | `recover_turn` repairs records, projections or handoff state; the repair's record upserts cite it in `source_event_ids` (PLS-015). | `recovered_turn_id`: non-empty string, the turn being recovered; `repaired_conflict_ids`: array of at least one unique non-empty string, the `conflict_id` values of the RecoveryConflict items the repair resolves; `summary`: non-empty string. |
| `bootstrap_event_imported` | `import_package` brings in an event of a bootstrap ledger, which keeps its `event_id` (PLS-002). | `bootstrap_ledger_id`: string in the `pldg-` id form of `Plans/ledgers/v2/schemas/ledger_core.schema.json` `ledger_id`; `bootstrap_event_type`: non-empty string, the event row's original `event_type`, or, for a row of the bootstrap ledger's event log that has none, its `record_type`; the bootstrap ledger's record rows are imported as records, not as events; `bootstrap_record`: JSON object, the original event-log record unchanged; `summary`: non-empty string, the record's `summary`, or `bootstrap_event_type` when it has none. |

OpenItemUpdate, the item of `commit_turn` `open_item_updates[]`. Every field is required; the item names an open-item record that the same turn upserts.

| Field | Type | Meaning |
| --- | --- | --- |
| `item_kind` | enum `question`, `blocker` or `conflict` | Question and blocker records (PLS-006, PLS-009) and PRD conflict records (PRDB-007, PRDB-011). |
| `record_id` | non-empty string | The open item's record identity. For `item_kind: conflict`, this is the ConflictRecord's `conflict_id` (PRDB-011). |
| `record_revision` | non-negative integer | That record's revision after this turn's upsert (`Plans/prd_planning_runtime_contracts.json` `native_ledger_service` `upsert_record` uses CAS for `revision`). |
| `change` | enum `opened`, `updated`, `deferred`, `resolved` or `reopened` | What the turn did to the open item: `deferred` only for a question the turn defers; for a conflict, `opened` covers first recording and also a later upsert that leaves an already blocked conflict in `blocked_requires_user_decision`. `resolved` describes entry into a `resolved_by_*` state, `reopened` describes a reopen that reruns its tie-break, and `updated` describes a claim change under a standing resolution. |

PRDB-011 defines the ConflictRecord state separately from the open-item change. An explicit reopen can rerun the tie-break and produce an automatic resolution on the same record upsert. Withdrawal of a selected claim can rerun the tie-break without an explicit reopen. If equally ranked remaining claims disagree, the new record revision is blocked and no standing user resolution survives.

RecoveryConflict, the item of `recover_turn` `conflict_records[]`: one disagreement among the append log, records, projections and handoff state, which must all agree before `ledger_sync_blocked` clears (PLS-015). Every field is required, and each `conflict_kind` fixes its `repair_action` and which comparison fields are null.

| Field | Type | Meaning |
| --- | --- | --- |
| `conflict_id` | non-empty string, unique within the response | The conflict. |
| `conflict_kind` | enum `unapplied_event`, `record_revision_mismatch`, `projection_stale`, `handoff_stale` or `orphan_write` | `unapplied_event`: an event appended by a turn that never committed. `record_revision_mismatch`: a record's revision differs from the one the last commit receipt naming it records. `projection_stale`: a projection is absent, or its revision or hash differs from what its source records produce. `handoff_stale`: the handoff state's `last_event_id` is absent or differs from the last committed event ID, or the handoff state's revision disagrees with the committed revision (PLS-015). A stale currentness projection is a `projection_stale`. `orphan_write`: a record or projection write, outside the turn of an `unapplied_event`, that no committed turn's receipt, and no import or compaction receipt (`ledger_import_export_receipt`, whose package `hash_manifest` lists every record and projection it imported, or `ledger_compaction_receipt`), names. |
| `subject_kind` | enum `event`, `record`, `projection` or `handoff` | `event` for `unapplied_event`; `record` for `record_revision_mismatch`; `projection` for `projection_stale`; `handoff` for `handoff_stale`; `record` or `projection` for `orphan_write`. |
| `subject_id` | non-empty string | The event, record, projection or handoff id. |
| `expected_revision`, `observed_revision` | non-negative integer, or null | Non-null for `record_revision_mismatch` and `projection_stale`, except that `observed_revision` is null for a `projection_stale` whose projection is absent; null for `unapplied_event`, `handoff_stale` and `orphan_write`. |
| `expected_hash`, `observed_hash` | 64-character lowercase hexadecimal SHA-256, or null | Non-null for `projection_stale`, except that `observed_hash` is null when the projection is absent; null for the other kinds. |
| `repair_action` | enum `replay_from_event`, `rebuild_projection`, `rewrite_handoff` or `discard_orphan_write` | `replay_from_event` for `unapplied_event` and `record_revision_mismatch`, starting at `recommended_replay_start_event_id`; `rebuild_projection` for `projection_stale`; `rewrite_handoff` for `handoff_stale`; `discard_orphan_write` for `orphan_write`. A repair acts on every event and write of the turn it repairs, so `replay_from_event` and `discard_orphan_write` never apply to the same turn. |

### PLS-017 - P2-AI-TRIAGE-CLOSURE-CONFIDENCE

```yaml
plan_unit_id: PLS-017
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  P2-AI-TRIAGE-CLOSURE-CONFIDENCE (P2) is compiled as canonical Puppet Master intent for AI triage closure confidence and reopen policy: Imported external-repo finding extrepo-20260703-0099 / P2-AI-TRIAGE-CLOSURE-CONFIDENCE (P2). The preserved PM gap/delta is: Semantic closure registry should extend to external issue triage with confidence, actor, evidence quality, and reopen triggers. The observed external-repo signal remains source-lineage evidence: Auto-closed/untriaged issue surfaces can bury real UI/input bugs while recurring warnings create noise.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Closed issue with new repro reopens by key
- Bot closure reason is user-visible
- Previously closed unchanged finding is suppressed with evidence
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Closed issue with new repro reopens by key
- Bot closure reason is user-visible
- Previously closed unchanged finding is suppressed with evidence
risk_class: p2_external_handoff_and_triage_coverage
reasoning_tier: standard
context_scope: external_handoff_and_triage
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: p2_ai_triage_closure_confidence
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0103
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0103
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0099/P2-AI-TRIAGE-CLOSURE-CONFIDENCE@line=99
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0099/P2-AI-TRIAGE-CLOSURE-CONFIDENCE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_one_more_external_repo_backlog_2026-07-03.jsonl:12
source_atom_ids:
- atom-0103
external_atom_id: extrepo-20260703-0099
source_row_id: P2-AI-TRIAGE-CLOSURE-CONFIDENCE
priority: P2
finding_family: AI triage closure confidence and reopen policy
source_repos:
- Pi
- Ghostty
- Cline
preserved_exact_tokens:
- extrepo-20260703-0099
- P2-AI-TRIAGE-CLOSURE-CONFIDENCE
- P2
- AI triage closure confidence and reopen policy
- Pi
- Ghostty
- Cline
negative_constraints: []
observed_signal: Auto-closed/untriaged issue surfaces can bury real UI/input bugs while recurring warnings create noise.
pm_gap_or_delta: Semantic closure registry should extend to external issue triage with confidence, actor, evidence quality, and reopen triggers.
compile_disposition: create_new_planunit
```

### PLS-018 - external_issue_closure

```yaml
plan_unit_id: PLS-018
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  external_issue_closure (P1) is compiled as canonical Puppet Master intent for external_issue_closure: Add ExternalIssueClosureRegistry The preserved PM gap/delta is: External issue/PR closure governance not clearly extended The observed external-repo signal remains source-lineage evidence: OpenCode needs:compliance auto-close user frustration
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- No auto-close without evidence/triage schema
- reopen conditions
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- No auto-close without evidence/triage schema
- reopen conditions
risk_class: p1_external_handoff_and_triage_hardening
reasoning_tier: standard
context_scope: external_handoff_and_triage
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: external_issue_closure
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0116
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0116
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0112/external_issue_closure@line=112
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0112/external_issue_closure
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:14
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0116
external_atom_id: extrepo-20260703-0112
source_row_id: external_issue_closure
priority: P1
finding_family: external_issue_closure
target_docs:
- Plans/Planning_Ledger_System.md
- Plans/Prompt_Packet_Update_Process_Defect_Repair equivalent
- audit closure docs
owner_hints:
- Plans/Planning_Ledger_System.md
- Plans/Prompt_Packet_Update_Process_Defect_Repair equivalent
- audit closure docs
preserved_exact_tokens:
- extrepo-20260703-0112
- external_issue_closure
- P1
negative_constraints: []
observed_signal: OpenCode needs:compliance auto-close user frustration
pm_current_coverage: Semantic closure registry exists for audits
pm_gap_or_delta: External issue/PR closure governance not clearly extended
proposal_or_recommendation: Add ExternalIssueClosureRegistry
compile_disposition: create_new_planunit
```
