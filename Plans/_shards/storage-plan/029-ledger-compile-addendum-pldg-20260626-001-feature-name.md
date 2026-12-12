# Shard 029: Ledger Compile Addendum - pldg-20260626-001-feature-name

Source: `Plans/storage-plan.md`

Source lines: L16775-L17096

Source SHA256: `fb18001fdadcd6b1b67e521786e79c65d5b7f1ab9153d30458577141307556b1`

---

## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### SP-219 - Project Scoped Unified History Projection

```yaml
plan_unit_id: SP-219
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  History uses a project-scoped unified read projection for wizard documents, Orchestrator runs, artifacts, evidence, source lineage, package manifests, retention/archive state, and currentness/action availability. The projection is not the mutable authority; it preserves stable refs to immutable source records and is rebuildable from wizard save/approval, run lifecycle, artifact/evidence write, archive/unarchive, lineage, and manifest events. Stale, corrupt, incomplete, or out-of-sync projection state is detected and surfaced; rebuild never rewrites immutable source history or approved/final outputs. The stated Project key/schema/codec is the preserved Project edition. For an owner-admitted app record, SP-349/351/352 and CV-366 select a distinct application family/key/source graph; they do not relax this edition or imply that every family named here is app-capable. Actual Project-native SCM, WorkNode, PRD, Wizard and Orchestrator records remain Project-bound. Same canonical-versus-derived classification, limits, holds, writer/maintenance leases and coherent backup apply; no empty Project or focus/main fallback. App History reads actual app sources, while explicit cross-Project results use T-185 coverage. Neither result projection grants remote action authority or recategorizes old Usage.
gui_related: false
gui_classification_reason: Projection storage, rebuild, and identity rules are storage/read-model behavior; GUI
  consumers are separate.
depends_on:
- CV-295
unblocks:
- OP-026
- OP-027
- RAP-034
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "After rebuilding Project History from its source events, entries still refer to the immutable source records and the approved or final outputs have not been rewritten."
- "When a Project History projection is stale, History shows the stale state and does not allow compare, export, reopen or send-forward from that projection. A successful rebuild still requires separate currentness and authority checks."
- "A Project History lookup is scoped to its bound Project without focus or main fallback. Cross-Project History results require explicit coverage and supply no remote action authority."
- "Only StorageMigrationCoordinator performs shared-runtime schema migration of the History projection family, under the maintenance lease and after verifying the mandatory backup."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: history_projection_drift
reasoning_tier: high
context_scope: project_history_projection
implementation_surfaces:
- Plans/storage-plan.md
- future History projection store
node_compile_hint:
  mode: history_projection_read_model
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0008
- pldg-20260626-001-feature-name:atom-0009
- pldg-20260626-001-feature-name:atom-0012
- pldg-20260626-001-feature-name:atom-0024
- pldg-20260626-001-feature-name:atom-0025
- pldg-20260626-001-feature-name:atom-0047
- pldg-20260626-001-feature-name:atom-0048
- pldg-20260626-001-feature-name:atom-0049
- pldg-20260626-001-feature-name:atom-0051
- pldg-20260626-001-feature-name:atom-0052
- pldg-20260626-001-feature-name:atom-0053
- pldg-20260626-001-feature-name:atom-0054
- pldg-20260626-001-feature-name:atom-0056
- pldg-20260626-001-feature-name:atom-0057
- pldg-20260626-001-feature-name:atom-0058
- pldg-20260626-001-feature-name:atom-0059
- chat:misc-history-scope
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Orchestrator_Page.md
- chat:history-scope-retention-actions-answers
- chat:history-source-index-answer
- chat:history-projection-lifecycle-answer
- chat:history-degraded-mode-answer
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-work-packages;
  /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md; A-F08,B-F06,B-F07,B-F08,B-F09,B-F10,B-F11,C-F01,C-F04,C-F05,C-F06,C-F07,C-F08,C-F09,C-F10,E-F11,D-F06
source_atom_ids:
- atom-0008
- atom-0009
- atom-0012
- atom-0024
- atom-0025
- atom-0047
- atom-0048
- atom-0049
- atom-0051
- atom-0052
- atom-0053
- atom-0054
- atom-0056
- atom-0057
- atom-0058
- atom-0059
decision_refs:
- dec-0002
- dec-0004
- dec-0008
- dec-0009
- dec-0010
preserved_exact_tokens:
- see historical documents that are made
- by documents I mean the plans and PRD docs that are created by the wizard
- plans and PRD docs
- created by the wizard
- historical orchestrator runs in PM
- historical orchestrator runs
- Runtime-artifact route-state answers "where should the user land," not "how should every panel be laid out when
  they get there."
- artifact_id
- run_id
- thread_id
- attempt_id
- identity-based open
- History versus Ledger
- final/approved outputs
- retained forever by default
- 'yes'
- show everything
- retention/archive rules
- project-scoped unified History index/projection
- source-of-truth shape
- immutable wizard, run, artifact, evidence, and lineage records
- manifest
- History surface
- filters
- exports
- compare
- artifact
- evidence
- rebuildable from immutable source records
- wizard
- run
- lineage
- wizard save/approval
- run lifecycle
- artifact/evidence write
- archive/unarchive
- lineage/manifest events
- stale/out-of-sync state detected and surfaced
- History
- rebuildable
- immutable source records
- approved/final outputs
- sounds good
- read-only viewing with a warning
- stale/out-of-sync
- Rebuild
- block compare/export/reopen/send-forward until rebuild succeeds
- until rebuild succeeds
- currentness
- authority
negative_constraints:
- Do not collapse PRD Builder outputs, Planning Wizard outputs, Plan packs, and runtime artifacts into an anonymous
  flat document list.
- Do not treat mutable draft projections as the same thing as immutable approved packs or historical snapshots.
- Do not show historical runs as ambiguous text summaries without stable run identity.
- Do not lose links to artifacts, evidence, ledger records, usage, or receipts when a run becomes historical.
- Do not use shell-state, current tab, filesystem path, or timestamp heuristics as the primary identity for historical
  documents or runs.
- Do not mint shadow IDs for manifest-backed bundles or receipt-like historical objects.
- Do not apply ordinary draft/intermediate retention cleanup to final/approved outputs by default.
- Do not silently remove final/approved outputs from History.
- Do not promise draft/intermediate rows remain visible forever by default.
- Do not make archived/hidden all-history rows indistinguishable from deleted records.
- Do not implement the History surface as fragile cross-subsystem ad hoc scans at view time.
- Do not make the History read model global or cross-project by default.
- Do not duplicate mutable source-of-truth content into the projection as if it were authoritative.
- Do not lose canonical IDs or lineage refs when projecting History rows.
- Do not mutate historical records through projection updates.
- Do not let UI rows, exports, or compare flows drift into different identity models.
- Do not open or export stale copies without resolving preserved source refs and currentness/authority checks where
  required.
- Do not make the projection the only copy of historical truth.
- Do not make projection corruption unrecoverable when source records remain valid.
- Do not rely on view-time scanning as the primary way to discover normal History changes.
- Do not omit archive/unarchive or lineage/manifest updates from the projection lifecycle.
- Do not let stale projection state silently drive History, export, or compare behavior without detection.
- Do not hide projection corruption/out-of-sync status in logs only.
- Do not repair the projection by rewriting immutable source history.
- Do not mutate approved/final wizard outputs in place during projection rebuild.
- Do not erase source refs when rebuilding.
- Do not hide stale/out-of-sync status while still showing rows.
- Do not allow normal-looking mutable history actions when the projection is stale.
- Do not make rebuild available only as hidden developer tooling.
- Do not rebuild by mutating immutable source records.
- Do not allow compare/export/reopen/send-forward from stale projection state.
- Do not bypass currentness/authority checks just because rebuild is requested.
- Do not treat successful rebuild as automatic permission to bypass currentness or authority checks.
- Do not mutate immutable historical records after rebuild.
owner_hints:
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Orchestrator_Page.md
- Plans/UI_Command_Catalog.md
- Plans/FinalGUISpec.md
- Plans/Permissions_System.md
```

### SP-220 - Teach Memory Capture Storage Boundary

```yaml
plan_unit_id: SP-220
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Teach/Teacher guidance is not automatically saved. A requested saved note uses the shared Memory
  page and existing AMS-141 Add/Edit/Delete contracts. This project and Every project are the only
  visible saved-note levels. Add/Edit/Delete use AMS-141 quiet Memory contracts; automatic
  fading/archiving, deletion suppression, privacy and existing source restrictions remain. Private
  app-thread records stay private and are not a third visible level. Durable records keep normalized
  text, source identity, versions, conflict/supersession state, redaction and legacy
  protected-record custody internally. Users see the note and its two-level availability,
  Edit/Delete and Archived; they do not manage memory stores, locks, conflicts, provenance or
  rollback. Written instructions use Settings > Personas & Crews > Defaults > Standing instructions
  under the instruction owner. Existing historical Teach codecs and thread-private records remain
  readable without becoming a third visible memory level.
gui_related: true
gui_classification_reason: >-
  Defines the visible saved-note boundary: one Memory page, two levels and CRUD/Archived without
  internal accounting controls.
depends_on:
- ACD-426
unblocks:
- G-026
- ATS-014
acceptance_criteria:
  - "Explicit saved-note capture uses only This project or Every project and the shared Memory CRUD owner."
  - "Source/history/conflict/legacy-lock/rollback metadata remains internal; no corresponding ordinary UI is required."
  - "Secret exclusion, revision checks, privacy restrictions, deletion suppression and retained protections remain."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: teach_memory_persistence_drift
reasoning_tier: standard
context_scope: teach_memory_capture_records
implementation_surfaces:
- Plans/storage-plan.md
- future taught memory records
node_compile_hint:
  mode: teach_memory_storage_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0094
- pldg-20260626-001-feature-name:atom-0122
- pldg-20260626-001-feature-name:atom-0123
- pldg-20260626-001-feature-name:atom-0146
- Plans/assistant-chat-design.md#6-Teach
- chat:teach-teacher-correction
- chat:teach-gap-fill-correction
- q-0028
- chat:teach-bundle-accepted-pmconcept-reference
- chat:work-through-teach-gaps
- Plans/assistant-chat-design.md#6-teach
- "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
source_atom_ids:
- atom-0094
- atom-0122
- atom-0123
- atom-0146
decision_refs:
- dec-0018
- dec-0019
- dec-0020
- dec-0024
correction_refs:
- corr-0003
preserved_exact_tokens:
- Teach
- Teacher
- remember that...
- for this repo always...
- please prefer...
- ordinary one-off chat instructions do not become taught knowledge unless the user explicitly confirms persistence
- taught memory
- memory scope
- durable
- user-approved
- current thread
- current project
- feature area
- scope selector
- edit/delete
- one-off Teacher instruction
- user-locked record
- must not silently overwrite
- rejects an update
- resolves a conflict
- pins a correction
- unlock/edit flow
- conflict display
- Save as taught memory
- normalized fact
- thread
- project
- user
- source message/thread
- secret-safety warning
- conflict/supersession preview
- Save/Cancel
- inspect
- narrow
- supersede
- revoke
- unlock
negative_constraints:
  - "Do not auto-save one-off guidance, persist secrets, broaden scope, weaken legacy protections or recreate deleted notes."
  - "Do not turn legacy thread scopes, lock/conflict fields or stored provenance into ordinary capture controls."
  - "Do not emit a memory-use citation or receipt to explain why a note influenced a response."
owner_hints:
- Plans/assistant-chat-design.md
- Plans/Prompt_Pipeline.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Personas.md
- Plans/Glossary.md
- Plans/FinalGUISpec.md
```
