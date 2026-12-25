# Shard 041: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/Contracts_V0.md`

Source lines: L25785-L26228

Source SHA256: `b31c7d121ad73728d17b699ae7fd67920d388f6637ef4937e6797fe7a8c42a55`

---

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum is canonical contract text for deferred non-runtime FABLE rows. It does not create WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not change `buildability_gate_passed`.

### Investigation Context Attachment Contract

Repairs row `sfk-7ec50090ea0b8781484ed25b`.

`InvestigationContextAttachment` fields:

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `attachment_id` | string | yes | Stable id within the parent attempt. |
| `scope_id` | string | yes | The bounded investigation scope. |
| `instruction_scope_ref` | string | yes | Ref to the instruction subset applied to the child context. |
| `attempt_journal_ref` | string | yes | Ref to the append-only attempt journal segment. |
| `parent_summary_ref` | string | yes | Redacted parent summary used by the child. |
| `agents_policy_ref` | string | yes | Ref to the AGENTS.md/rules snapshot. |
| `included_artifact_refs` | array<string> | no | Evidence made visible to the child. |
| `excluded_reason_codes` | array<string> | no | Why candidate material was withheld. |

The four promised mechanisms are therefore concrete: instruction scoping uses `instruction_scope_ref`, attempt journaling uses `attempt_journal_ref`, parent summary uses `parent_summary_ref`, and AGENTS.md enforcement uses `agents_policy_ref`.

### Scheduler Pass Field Name

Repairs row `sfk-987077b2d8d09e719846688d`.

- The canonical wire field is `non_selected_nodes`.
- `non_selected` is a retired source-lineage alias accepted only by migration readers.
- New scheduler pass payloads must use `non_selected_nodes[]` with entries `{ node_id, exclusion_reason_code, dependency_ref?, ready_state }`.

### Usage Cost Adjustment Events

Repairs row `sfk-9e981aa42224e876d0371772`.

- Event family names are `usage.cost_adjusted` and `usage.cost_clamped`.
- `usage.cost_adjusted` payload fields are `event_id`, `project_id`, `run_id?`, `usage_record_id`, `delta_microdollars`, `reason_code`, `source_ref`, `permission_snapshot_id?`, and `created_at_utc`.
- `usage.cost_clamped` payload fields are `event_id`, `project_id`, `run_id?`, `usage_record_id`, `requested_microdollars`, `effective_microdollars`, `clamp_reason_code`, `budget_ref`, and `created_at_utc`.
- Closed `reason_code` values are `provider_reconciliation`, `rounding_correction`, `refund_credit`, `manual_admin_adjustment`, and `redaction_correction`.
- Closed `clamp_reason_code` values are `budget_limit`, `policy_ceiling`, `account_quota`, and `safety_cap`.

### Snapshot Identifier Field Names

Repairs row `sfk-80c0f018eaeeef152d592c97`.

- Persisted payloads must name the permission snapshot field `permission_snapshot_id`.
- Persisted payloads must name model capability snapshots `requested_model_snapshot_id` and `effective_model_snapshot_id`.
- Persisted payloads must name account snapshots `requested_account_snapshot_id` and `effective_account_snapshot_id` when account identity affects interpretation.
- Freeform phrases such as "effective permission snapshot identifier" are prose aliases only and must not appear as wire field names.

### Runtime Continuity And Shared Route Object Model

Repairs row `sfk-ca66bb490466433a5eb1986b`.

- The runtime-continuity contract records spec-level continuity only; it is not executable lifecycle certification.
- Event families: `runtime_continuity.actor_bound`, `runtime_continuity.route_resolved`, `runtime_continuity.redaction_applied`, and `runtime_continuity.replay_checkpointed`.
- Storage keys: `runtime_continuity_record.v1:{project_id}:{continuity_id}` and `route_object.v1:{project_id}:{route_id}`.
- `route_object` fields are `route_id`, `surface_id`, `route_kind`, `target_ref`, `owner_doc_ref`, `permission_snapshot_id?`, `requested_model_snapshot_id?`, `effective_model_snapshot_id?`, `created_at_utc`, and `schema_version`.
- `route_kind` values are `page`, `panel`, `tab`, `modal`, `toast`, `external_uri`, `artifact`, and `command`.


### CV-1600 — `continuity.actor_identified` closed payload and identity

**NEWLY AUTHORED owner contract** under DL-450. Exact payload schema: `Plans/continuity_event_contracts.schema.json#/$defs/actor_identified`; `schema_id=pm.continuity.actor_identified.payload.v1`, `schema_version=1.0.0`. The root is closed. Every required ID/ref/enum-like token is a bounded ASCII string without CR/LF; `actor_kind`, `redaction_profile_id`, and `redaction_decision` are the original owner tokens, not a new local enum or policy. References are opaque owner-resolved identities; URI/path text is not a substitute. The payload carries the whole original continuity snapshot, adding `stream_id` and `fact_ref`; `replay_checkpoint_ref` is required for replay position and otherwise optional (omitted, never null). `created_at_utc` is the original source event occurrence time, not retry time. Original source evidence must meet OSI-1600, including `actor_ref and actor_kind equal the independently resolved original source principal and principal kind`.

Adopt `Contracts_V0.md#EventRecord` / CV-317 unchanged at writer 2.0.0; no owner-local envelope. This Project-bound orchestration edition requires `scope_kind=project` and the exact original Project. `thread_id`, `run_id`, `node_id`, `attempt_id`, requested/effective account refs are copied from the authenticated original source including required-present nulls; `actor_ref` names the actual continuity observer, while payload `actor_ref` identifies the source actor. `causation_event_id` and `parent_event_id` equal `source_event_id`; `correlation_id` equals `continuity_id`, `occurred_at_utc=created_at_utc`; `producer_sequence_id=null`. An application edition is not authored; no fake Project or nulling of the original Project shape is allowed.

For this exact family, identity bytes are RFC 8785 canonical JSON of the ordered string array [event_type, project_id, continuity_id, source_event_id, fact_ref]; `event_id=evt_continuity_` followed by lowercase SHA-256 of those bytes; `idempotency_key=continuity@1:` followed by the same digest. Recompute identity from the authenticated tuple, never accept a supplied digest. The key selects CV-317 lifetime dedupe in `(scope_partition,event_type,idempotency_key)` with `scope_partition=project~base64url_no_pad(UTF8(project_id))`. All current writes and retries select `dedupe_by_idempotency_key`. Compare the complete CV-317 producer-semantic digest (its exact named fields); Storage-assigned metadata is excluded. Same tuple and body return the original full result, differing semantic body conflicts. Current writer/retry `projector_replay_only` is refused as `replay_only_not_appendable`; retained originals use their authenticated original edition/recipe. The shared number and timestamp rule from `plans/ea-numrule-20261105` is adopted in phase 2; this lane implements no encoding, timestamp parser, or blanket numeric cap.

```yaml
plan_unit_id: CV-1600
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: NEWLY AUTHORED continuity.actor_identified@1.0.0 has its own closed actor_identified schema and
  exact original-source joins. Project scope uses CV-317, string-tuple RFC 8785/SHA-256 identity and lifetime scoped
  dedupe; caller semantic fields alone define retry equality. Current replay-only append is refused; history selects
  authenticated original recipes.
gui_related: false
gui_classification_reason: Audit lineage, storage, and test contracts; no new presentation behavior.
depends_on:
- CV-317
- CV-282
unblocks: []
acceptance_criteria:
- Payload root and every nested authored value are closed.
- Identity, scope, source, and semantic-body joins are checked independently.
- Every schema reference resolves eagerly before accepting any branch.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-1280
risk_class: continuity_source_custody_drift
reasoning_tier: high
context_scope: event_authority_w3i_phase1
implementation_surfaces:
- Plans/Contracts_V0.md
- Plans/continuity_event_contracts.schema.json
node_compile_hint:
  mode: prepared_without_admission
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-2 item 9.a A; answer i approve all of it; DL-450 on plans/ea-cards2-answers-20261105
- reports/event-authority-20261105/W3I.md#cv-1600
preserved_exact_tokens:
- continuity.actor_identified
- pm.continuity.actor_identified.payload.v1
- 'continuity@1:'
- dedupe_by_idempotency_key
- replay_only_not_appendable
negative_constraints:
- No event-family admission, native execution, registry append, or PNC-019 clearance.
- No runtime_continuity alias or receipt reconstructed from current state.
```

### CV-1601 — `continuity.provenance_recorded` closed payload and identity

**NEWLY AUTHORED owner contract** under DL-450. Exact payload schema: `Plans/continuity_event_contracts.schema.json#/$defs/provenance_recorded`; `schema_id=pm.continuity.provenance_recorded.payload.v1`, `schema_version=1.0.0`. The root is closed. Every required ID/ref/enum-like token is a bounded ASCII string without CR/LF; `actor_kind`, `redaction_profile_id`, and `redaction_decision` are the original owner tokens, not a new local enum or policy. References are opaque owner-resolved identities; URI/path text is not a substitute. The payload carries the whole original continuity snapshot, adding `stream_id` and `fact_ref`; `replay_checkpoint_ref` is required for replay position and otherwise optional (omitted, never null). `created_at_utc` is the original source event occurrence time, not retry time. Original source evidence must meet OSI-1601, including `provenance_ref resolves the exact retained output or handoff version that names source_event_id; a route target is not provenance evidence`.

Adopt `Contracts_V0.md#EventRecord` / CV-317 unchanged at writer 2.0.0; no owner-local envelope. This Project-bound orchestration edition requires `scope_kind=project` and the exact original Project. `thread_id`, `run_id`, `node_id`, `attempt_id`, requested/effective account refs are copied from the authenticated original source including required-present nulls; `actor_ref` names the actual continuity observer, while payload `actor_ref` identifies the source actor. `causation_event_id` and `parent_event_id` equal `source_event_id`; `correlation_id` equals `continuity_id`, `occurred_at_utc=created_at_utc`; `producer_sequence_id=null`. An application edition is not authored; no fake Project or nulling of the original Project shape is allowed.

For this exact family, identity bytes are RFC 8785 canonical JSON of the ordered string array [event_type, project_id, continuity_id, source_event_id, fact_ref]; `event_id=evt_continuity_` followed by lowercase SHA-256 of those bytes; `idempotency_key=continuity@1:` followed by the same digest. Recompute identity from the authenticated tuple, never accept a supplied digest. The key selects CV-317 lifetime dedupe in `(scope_partition,event_type,idempotency_key)` with `scope_partition=project~base64url_no_pad(UTF8(project_id))`. All current writes and retries select `dedupe_by_idempotency_key`. Compare the complete CV-317 producer-semantic digest (its exact named fields); Storage-assigned metadata is excluded. Same tuple and body return the original full result, differing semantic body conflicts. Current writer/retry `projector_replay_only` is refused as `replay_only_not_appendable`; retained originals use their authenticated original edition/recipe. The shared number and timestamp rule from `plans/ea-numrule-20261105` is adopted in phase 2; this lane implements no encoding, timestamp parser, or blanket numeric cap.

```yaml
plan_unit_id: CV-1601
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: NEWLY AUTHORED continuity.provenance_recorded@1.0.0 has its own closed provenance_recorded schema
  and exact original-source joins. Project scope uses CV-317, string-tuple RFC 8785/SHA-256 identity and lifetime
  scoped dedupe; caller semantic fields alone define retry equality. Current replay-only append is refused; history
  selects authenticated original recipes.
gui_related: false
gui_classification_reason: Audit lineage, storage, and test contracts; no new presentation behavior.
depends_on:
- CV-317
- CV-282
unblocks: []
acceptance_criteria:
- Payload root and every nested authored value are closed.
- Identity, scope, source, and semantic-body joins are checked independently.
- Every schema reference resolves eagerly before accepting any branch.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-1281
risk_class: continuity_source_custody_drift
reasoning_tier: high
context_scope: event_authority_w3i_phase1
implementation_surfaces:
- Plans/Contracts_V0.md
- Plans/continuity_event_contracts.schema.json
node_compile_hint:
  mode: prepared_without_admission
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-2 item 9.a A; answer i approve all of it; DL-450 on plans/ea-cards2-answers-20261105
- reports/event-authority-20261105/W3I.md#cv-1601
preserved_exact_tokens:
- continuity.provenance_recorded
- pm.continuity.provenance_recorded.payload.v1
- 'continuity@1:'
- dedupe_by_idempotency_key
- replay_only_not_appendable
negative_constraints:
- No event-family admission, native execution, registry append, or PNC-019 clearance.
- No runtime_continuity alias or receipt reconstructed from current state.
```

### CV-1602 — `continuity.redaction_applied` closed payload and identity

**NEWLY AUTHORED owner contract** under DL-450. Exact payload schema: `Plans/continuity_event_contracts.schema.json#/$defs/redaction_applied`; `schema_id=pm.continuity.redaction_applied.payload.v1`, `schema_version=1.0.0`. The root is closed. Every required ID/ref/enum-like token is a bounded ASCII string without CR/LF; `actor_kind`, `redaction_profile_id`, and `redaction_decision` are the original owner tokens, not a new local enum or policy. References are opaque owner-resolved identities; URI/path text is not a substitute. The payload carries the whole original continuity snapshot, adding `stream_id` and `fact_ref`; `replay_checkpoint_ref` is required for replay position and otherwise optional (omitted, never null). `created_at_utc` is the original source event occurrence time, not retry time. Original source evidence must meet OSI-1602, including `redaction_profile_id and redaction_decision equal the actual original redaction owner result for provenance_ref, including its transform/version; a requested transform is not an applied result`.

Adopt `Contracts_V0.md#EventRecord` / CV-317 unchanged at writer 2.0.0; no owner-local envelope. This Project-bound orchestration edition requires `scope_kind=project` and the exact original Project. `thread_id`, `run_id`, `node_id`, `attempt_id`, requested/effective account refs are copied from the authenticated original source including required-present nulls; `actor_ref` names the actual continuity observer, while payload `actor_ref` identifies the source actor. `causation_event_id` and `parent_event_id` equal `source_event_id`; `correlation_id` equals `continuity_id`, `occurred_at_utc=created_at_utc`; `producer_sequence_id=null`. An application edition is not authored; no fake Project or nulling of the original Project shape is allowed.

For this exact family, identity bytes are RFC 8785 canonical JSON of the ordered string array [event_type, project_id, continuity_id, source_event_id, fact_ref]; `event_id=evt_continuity_` followed by lowercase SHA-256 of those bytes; `idempotency_key=continuity@1:` followed by the same digest. Recompute identity from the authenticated tuple, never accept a supplied digest. The key selects CV-317 lifetime dedupe in `(scope_partition,event_type,idempotency_key)` with `scope_partition=project~base64url_no_pad(UTF8(project_id))`. All current writes and retries select `dedupe_by_idempotency_key`. Compare the complete CV-317 producer-semantic digest (its exact named fields); Storage-assigned metadata is excluded. Same tuple and body return the original full result, differing semantic body conflicts. Current writer/retry `projector_replay_only` is refused as `replay_only_not_appendable`; retained originals use their authenticated original edition/recipe. The shared number and timestamp rule from `plans/ea-numrule-20261105` is adopted in phase 2; this lane implements no encoding, timestamp parser, or blanket numeric cap.

```yaml
plan_unit_id: CV-1602
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: NEWLY AUTHORED continuity.redaction_applied@1.0.0 has its own closed redaction_applied schema and
  exact original-source joins. Project scope uses CV-317, string-tuple RFC 8785/SHA-256 identity and lifetime scoped
  dedupe; caller semantic fields alone define retry equality. Current replay-only append is refused; history selects
  authenticated original recipes.
gui_related: false
gui_classification_reason: Audit lineage, storage, and test contracts; no new presentation behavior.
depends_on:
- CV-317
- CV-282
unblocks: []
acceptance_criteria:
- Payload root and every nested authored value are closed.
- Identity, scope, source, and semantic-body joins are checked independently.
- Every schema reference resolves eagerly before accepting any branch.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-1282
risk_class: continuity_source_custody_drift
reasoning_tier: high
context_scope: event_authority_w3i_phase1
implementation_surfaces:
- Plans/Contracts_V0.md
- Plans/continuity_event_contracts.schema.json
node_compile_hint:
  mode: prepared_without_admission
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-2 item 9.a A; answer i approve all of it; DL-450 on plans/ea-cards2-answers-20261105
- reports/event-authority-20261105/W3I.md#cv-1602
preserved_exact_tokens:
- continuity.redaction_applied
- pm.continuity.redaction_applied.payload.v1
- 'continuity@1:'
- dedupe_by_idempotency_key
- replay_only_not_appendable
negative_constraints:
- No event-family admission, native execution, registry append, or PNC-019 clearance.
- No runtime_continuity alias or receipt reconstructed from current state.
```

### CV-1603 — `continuity.replay_checkpointed` closed payload and identity

**NEWLY AUTHORED owner contract** under DL-450. Exact payload schema: `Plans/continuity_event_contracts.schema.json#/$defs/replay_checkpointed`; `schema_id=pm.continuity.replay_checkpointed.payload.v1`, `schema_version=1.0.0`. The root is closed. Every required ID/ref/enum-like token is a bounded ASCII string without CR/LF; `actor_kind`, `redaction_profile_id`, and `redaction_decision` are the original owner tokens, not a new local enum or policy. References are opaque owner-resolved identities; URI/path text is not a substitute. The payload carries the whole original continuity snapshot, adding `stream_id` and `fact_ref`; `replay_checkpoint_ref` is required for replay position and otherwise optional (omitted, never null). `created_at_utc` is the original source event occurrence time, not retry time. Original source evidence must meet OSI-1603, including `replay_checkpoint_ref resolves the original source stream checkpoint, whose complete SP-278 durable token and examined prefix include source_event_id; it is an upstream checkpoint, never this event or its downstream continuity checkpoint`.

Adopt `Contracts_V0.md#EventRecord` / CV-317 unchanged at writer 2.0.0; no owner-local envelope. This Project-bound orchestration edition requires `scope_kind=project` and the exact original Project. `thread_id`, `run_id`, `node_id`, `attempt_id`, requested/effective account refs are copied from the authenticated original source including required-present nulls; `actor_ref` names the actual continuity observer, while payload `actor_ref` identifies the source actor. `causation_event_id` and `parent_event_id` equal `source_event_id`; `correlation_id` equals `continuity_id`, `occurred_at_utc=created_at_utc`; `producer_sequence_id=null`. An application edition is not authored; no fake Project or nulling of the original Project shape is allowed.

For this exact family, identity bytes are RFC 8785 canonical JSON of the ordered string array [event_type, project_id, continuity_id, source_event_id, fact_ref]; `event_id=evt_continuity_` followed by lowercase SHA-256 of those bytes; `idempotency_key=continuity@1:` followed by the same digest. Recompute identity from the authenticated tuple, never accept a supplied digest. The key selects CV-317 lifetime dedupe in `(scope_partition,event_type,idempotency_key)` with `scope_partition=project~base64url_no_pad(UTF8(project_id))`. All current writes and retries select `dedupe_by_idempotency_key`. Compare the complete CV-317 producer-semantic digest (its exact named fields); Storage-assigned metadata is excluded. Same tuple and body return the original full result, differing semantic body conflicts. Current writer/retry `projector_replay_only` is refused as `replay_only_not_appendable`; retained originals use their authenticated original edition/recipe. The shared number and timestamp rule from `plans/ea-numrule-20261105` is adopted in phase 2; this lane implements no encoding, timestamp parser, or blanket numeric cap.

```yaml
plan_unit_id: CV-1603
unit_type: requirement
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: NEWLY AUTHORED continuity.replay_checkpointed@1.0.0 has its own closed replay_checkpointed schema
  and exact original-source joins. Project scope uses CV-317, string-tuple RFC 8785/SHA-256 identity and lifetime
  scoped dedupe; caller semantic fields alone define retry equality. Current replay-only append is refused; history
  selects authenticated original recipes.
gui_related: false
gui_classification_reason: Audit lineage, storage, and test contracts; no new presentation behavior.
depends_on:
- CV-317
- CV-282
unblocks: []
acceptance_criteria:
- Payload root and every nested authored value are closed.
- Identity, scope, source, and semantic-body joins are checked independently.
- Every schema reference resolves eagerly before accepting any branch.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-1283
risk_class: continuity_source_custody_drift
reasoning_tier: high
context_scope: event_authority_w3i_phase1
implementation_surfaces:
- Plans/Contracts_V0.md
- Plans/continuity_event_contracts.schema.json
node_compile_hint:
  mode: prepared_without_admission
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-2 item 9.a A; answer i approve all of it; DL-450 on plans/ea-cards2-answers-20261105
- reports/event-authority-20261105/W3I.md#cv-1603
preserved_exact_tokens:
- continuity.replay_checkpointed
- pm.continuity.replay_checkpointed.payload.v1
- 'continuity@1:'
- dedupe_by_idempotency_key
- replay_only_not_appendable
negative_constraints:
- No event-family admission, native execution, registry append, or PNC-019 clearance.
- No runtime_continuity alias or receipt reconstructed from current state.
```

### Governance Runtime Records And Projection Trust

Repairs FABLE row `sfk-382a8aaadd071809899261b5`.

The governance runtime record contract owns the minimum schemas and state machines for corroboration, promotion, graph patch, and projection trust. These records are contract/storage records only; they do not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, production build tasks, or PNC-019 evidence.

Shared envelope fields for every record family:

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `record_id` | string | yes | Stable id for the concrete record. |
| `record_family` | enum | yes | `corroboration`, `promotion`, `graph_patch`, or `projection_trust`. |
| `project_id` | string | yes | Project scope. |
| `run_id` | string | no | Runtime run scope when applicable. |
| `target_ref` | object | yes | `{ object_kind, object_id, owner_doc_ref }`. |
| `created_by_ref` | string | yes | Actor, worker, verifier, or system ref. |
| `created_at_utc` | string | yes | RFC3339 UTC. |
| `status` | string | yes | Family state from the table below. |
| `evidence_refs` | array<string> | no | Canonical evidence refs. |
| `artifact_refs` | array<string> | no | Artifact refs when the record points to rendered or generated material. |
| `source_refs` | array<string> | no | Source/doc/event refs used to form the record. |
| `supersedes_record_id` | string | no | Names the earlier record that this one takes the place of, such as the `escalated` claim that a person answers. |
| `superseded_by_record_id` | string | no | Present only after lineage-changing supersession. |
| `schema_version` | string | yes | `pm.governance_runtime_record.v1`. |

Family payloads and state machines:

| Family | Required payload fields | States | Transitions |
| --- | --- | --- | --- |
| `corroboration` | `corroboration_id`, `claim_ref`, `policy_ref`, `panel_size`, `required_reviewer_count`, `supporting_reviewer_refs[]`, `dissenting_reviewer_refs[]`, `abstaining_reviewer_refs[]`, `verdict`, `confidence`, `concern_refs[]?` | `requested`, `collecting`, `confirmed`, `denied`, `downgraded`, `escalated`, `superseded`, `abandoned` | `requested -> collecting -> confirmed\|denied\|downgraded\|escalated`; any terminal outcome (`confirmed`, `denied`, `downgraded`, `escalated`) may move to `superseded` with lineage; `requested` and `collecting` move to `abandoned` when the owning work is cancelled. |
| `promotion` | `promotion_id`, `promotion_class`, `source_scope_ref`, `target_scope_ref`, `gate_verdict_ref`, `required_evidence_refs[]`, `seam_overseer_review_ref?`, `hitl_required`, `promotion_receipt_ref?` | `draft`, `eligible`, `paused_hitl`, `approved`, `rejected`, `revoked`, `superseded`, `abandoned` | `draft -> eligible -> approved\|rejected\|paused_hitl`; `paused_hitl -> approved\|rejected`; approved records may move to `revoked` or `superseded` only by compensating record; `draft`, `eligible` and `paused_hitl` move to `abandoned` when the owning work is cancelled. |
| `graph_patch` | `graph_patch_id`, `graph_generation_id`, `patch_kind`, `requested_change_ref`, `affected_node_refs[]`, `decision_ref`, `state_transition_report_ref?`, `concern_refs[]?` | `requested`, `validated`, `applied`, `rejected`, `rolled_back`, `superseded`, `abandoned` | `requested -> validated -> applied\|rejected`; `applied -> rolled_back\|superseded` only with a decision and transition report; `requested` and `validated` move to `abandoned` when the owning work is cancelled. |
| `projection_trust` | `projection_id`, `projection_freshness`, `projection_health`, `generation_match`, `canonical_revalidation_required`, `last_revalidated_at_utc?`, `fallback_route_ref?` | `current`, `refreshing`, `stale`, `degraded`, `unavailable` | `current -> refreshing\|stale\|degraded\|unavailable`; non-current states return to `current` only after canonical revalidation evidence, and may move directly to another non-current state, each being a fresh observation (drafted). One observation can meet two guards, for example `generation_match` false and `projection_health` `unavailable`: its payload keeps both facts, and which single composite `status` it writes has provenance: gap; gap_note: no owner rule orders the two axes, because Plans/Glossary.md#G-012 keeps freshness, health and write availability evaluated separately and Plans/FinalGUISpec.md section 7.1 names the five rendered composite states without stating which one wins when two hold. |

State machine closure for the four families (the initial states are drafted from each family's transitions, not stated by canon; terminal states are stated by the owner text, and every transition has a trigger, which the last column marks as stated or drafted):

| Family | Initial state | Terminal states | Trigger of every transition | Basis |
| --- | --- | --- | --- | --- |
| `corroboration` | `requested` | `superseded` and `abandoned` are final; `confirmed`, `denied`, `downgraded` and `escalated` are terminal outcomes whose only exit is `superseded` | any terminal outcome -> `superseded`: a lineage-changing supersession record that sets `superseded_by_record_id`. `requested -> collecting`: the first review is admitted, recorded as a `supporting_reviewer_refs`, `dissenting_reviewer_refs` or `abstaining_reviewer_refs` member. `collecting -> confirmed\|denied\|downgraded\|escalated`: the panel is complete, which means that the three reviewer-ref lists together hold `panel_size` members; a reviewer whose review ended without an answer is recorded in `abstaining_reviewer_refs`. The outcome is worked out from these three lists with the table "Corroboration outcomes" below, and `verdict` repeats it. Nobody records an outcome by hand: a record whose state or `verdict` differs from the row of its lists is refused. A `dissenting_reviewer_refs` member stays recorded and does not hold the outcome up. A lesser concern that a review names becomes a concern record of its own in `concern_refs` and never changes the outcome (DL-024, DP-067). No mix of reviews gives `downgraded`: it is the outcome of the record with which the person accepts only a weaker claim than the one that was `escalated`. | `requested -> collecting` and the four `collecting` outcomes are drafted from the three reviewer-ref lists, `panel_size` and `required_reviewer_count`, which are the family's own payload fields, by the rule of DL-009 and DL-024; the `superseded` trigger is stated by the owner text |
| `promotion` | `draft` | `rejected`, `revoked`, `superseded`, `abandoned` | `approved -> revoked\|superseded`: a compensating record. `draft -> eligible`: `required_evidence_refs` is complete. A promotion of `promotion_class` `package_to_seam_available` needs the Seam Overseer as well: `seam_overseer_review_ref` names the newest review record of the Seam Overseer, whatever its `decision` is, a newer record takes its place, and no move to `eligible`, `paused_hitl` or `approved` is made unless that record approves. Without the field nobody has answered yet. With a record that refuses, the promotion stays where it is, and a gate that passes does not move it. A refusal never stands in `required_evidence_refs`. No other class has the field. `eligible -> approved`: `gate_verdict_ref` records a pass and `hitl_required` is false. `eligible -> paused_hitl`: `gate_verdict_ref` records a pass, `hitl_required` is true and no person decision is recorded. `eligible -> rejected`: `gate_verdict_ref` records a failure. `paused_hitl -> approved\|rejected`: the person's decision is recorded. | The `approved`, `paused_hitl` and `rejected` triggers are drafted from `gate_verdict_ref` and `hitl_required`, and the `draft -> eligible` trigger from `required_evidence_refs`, the family's own payload fields; the condition with `seam_overseer_review_ref` is stated by DP-068; the `revoked`/`superseded` trigger is stated by the owner text |
| `graph_patch` | `requested` | `rejected`, `rolled_back`, `superseded`, `abandoned` | `applied -> rolled_back\|superseded`: a `decision_ref` and a `state_transition_report_ref`. `requested -> validated`: `requested_change_ref` and `affected_node_refs` validate against `graph_generation_id`. `validated -> applied\|rejected`: `decision_ref` records the apply decision, and a `decision_ref` recording a refusal rejects the patch. | The `validated`, `applied` and `rejected` triggers are drafted from `requested_change_ref`, `affected_node_refs`, `graph_generation_id` and `decision_ref`, the family's own payload fields; the `rolled_back`/`superseded` trigger is stated by the owner text |
| `projection_trust` | `current` | no terminal state is stated | a non-current state -> `current`: canonical revalidation evidence. `current -> refreshing`: a refresh of the projection is requested. `current -> stale`: an observation records `generation_match` false. `current -> degraded`: an observation records `projection_health` `degraded`. `current -> unavailable`: an observation records `projection_health` `unavailable`. An observation that meets more than one of these guards keeps both facts in its payload and writes one composite `status`, whose choice is the family table's gap. | The four `current` exits are drafted from `generation_match` and `projection_health`, the family's own payload fields; the return to `current` is stated by the owner text |

A transition's trigger is either stated by the owner text or drafted from that family's own payload fields as the last column marks; no transition outside these tables is admitted. A record still in a non-terminal state (`corroboration` `requested` or `collecting`, `promotion` `draft`, `eligible` or `paused_hitl`, `graph_patch` `requested` or `validated`) moves to the terminal state `abandoned` when the work it belongs to is cancelled or abandoned, so nothing asks a person about work that is gone (Jared, card TS-Q1, 2026-11-29: "B. Close them as abandoned"). `projection_trust` may move directly between non-current states (drafted). Each such direct move is one fresh observation under the same rule: it keeps every fact it observed, and the single composite `status` it writes has the same gap the family table states.

Corroboration outcomes. Every complete panel has exactly one row, and the row alone names the state and the `verdict`. Two of three decide in either direction (DL-009, DL-024); when neither side has two, the claim is `escalated` and goes to the person. The last three rows are the record with which the person answers an `escalated` claim. That record supersedes the `escalated` one, and its `claim_ref` is the same as there, except when the person accepts only a weaker claim: then it is another one, and that alone tells `downgraded` from `confirmed`. A record in which the person abstains is refused, because it is no answer: until the person answers, the claim stays `escalated`.

| Who answers | `panel_size` | `required_reviewer_count` | supports | dissents | abstains | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| three reviewers | 3 | 2 | 3 | 0 | 0 | `confirmed` |
| three reviewers | 3 | 2 | 2 | 1 | 0 | `confirmed` |
| three reviewers | 3 | 2 | 2 | 0 | 1 | `confirmed` |
| three reviewers | 3 | 2 | 0 | 3 | 0 | `denied` |
| three reviewers | 3 | 2 | 1 | 2 | 0 | `denied` |
| three reviewers | 3 | 2 | 0 | 2 | 1 | `denied` |
| three reviewers | 3 | 2 | 1 | 1 | 1 | `escalated` |
| three reviewers | 3 | 2 | 1 | 0 | 2 | `escalated` |
| three reviewers | 3 | 2 | 0 | 1 | 2 | `escalated` |
| three reviewers | 3 | 2 | 0 | 0 | 3 | `escalated` |
| the person accepts the claim | 1 | 1 | 1 | 0 | 0 | `confirmed` |
| the person accepts only a weaker claim, which `claim_ref` then names | 1 | 1 | 1 | 0 | 0 | `downgraded` |
| the person refuses the claim | 1 | 1 | 0 | 1 | 0 | `denied` |

Family payload field types. Basis is `canon` where the table above or another owner states the type, `drafted` where the type is chosen from the field's name and its neighbours (the shared envelope types ids and refs as strings and ref lists as arrays of strings), and a gap where nothing can be inferred.

| Family | Field | Type | Basis |
| --- | --- | --- | --- |
| `corroboration` | `corroboration_id` | string id | drafted |
| `corroboration` | `claim_ref`, `policy_ref` | string ref | drafted |
| `corroboration` | `panel_size` | `3` for reviewers, `1` for the person who answers an `escalated` claim | canon for `3` of `2-of-3` (DL-009, DL-024); `1` drafted |
| `corroboration` | `required_reviewer_count` | `2` with `panel_size` 3, `1` with `panel_size` 1 | canon for `2` of `2-of-3` (DL-009, DL-024); `1` drafted |
| `corroboration` | `supporting_reviewer_refs[]`, `dissenting_reviewer_refs[]`, `abstaining_reviewer_refs[]` | array of unique string refs; one reviewer stands in one of the three | drafted |
| `corroboration` | `verdict` | null while the record is `requested` or `collecting`, then `confirmed`, `denied`, `downgraded` or `escalated` as the outcome table gives it | drafted: the values are the four outcome states of this family |
| `corroboration` | `confidence` | non-null JSON number from 0 to 1 inclusive; a higher value means more confident | drafted, agreed with the planning-wizard ledger thread 2026-11-29: canon states no scale, so this owner fixes one number axis rather than a value list |
| `corroboration` | `concern_refs[]?` | optional array of string refs | drafted |
| `promotion` | `promotion_id` | string id | drafted |
| `promotion` | `promotion_class` | enum `lane_to_package`, `package_to_seam_available`, `seam_complete` for build promotion records | canon: Plans/Contracts_V0.md promotion classes (CV-068) and Plans/Orchestrator_Page.md promotion classes; whether a promotion record outside build promotion carries another class is not stated |
| `promotion` | `source_scope_ref`, `target_scope_ref`, `gate_verdict_ref` | string ref | drafted |
| `promotion` | `required_evidence_refs[]` | array of string refs | drafted |
| `promotion` | `hitl_required` | boolean | drafted: whether a person must act, beside the `paused_hitl` state |
| `promotion` | `seam_overseer_review_ref?` | optional string ref to a review record (OP-010); only for `promotion_class` `package_to_seam_available` | stated by DP-068 |
| `promotion` | `promotion_receipt_ref?` | optional string ref | drafted |
| `graph_patch` | `graph_patch_id`, `graph_generation_id` | nonempty string id | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings) |
| `graph_patch` | `patch_kind` | nonempty string | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings); no closed value list exists |
| `graph_patch` | `requested_change_ref`, `decision_ref` | nonempty string ref | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings) |
| `graph_patch` | `affected_node_refs[]` | array of nonempty string refs | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings) |
| `graph_patch` | `state_transition_report_ref?` | optional nonempty string ref | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings) |
| `graph_patch` | `concern_refs[]?` | optional array of nonempty string refs | canon: `Plans/event_payloads/goal_runtime/goal_run_replanned.v3.schema.json#/$defs/graph_patch_RequestedGraphPatch` (and its Validated and Applied siblings) |
| `projection_trust` | `projection_id` | string id | drafted |
| `projection_trust` | `projection_freshness` | enum `current`, `refreshing`, `stale` | canon: Plans/Glossary.md#G-012 |
| `projection_trust` | `projection_health` | enum `healthy`, `degraded`, `unavailable` | canon: Plans/Glossary.md#G-012 |
| `projection_trust` | `generation_match`, `canonical_revalidation_required` | boolean | drafted |
| `projection_trust` | `last_revalidated_at_utc?` | optional RFC 3339 UTC timestamp | drafted: like the envelope's `created_at_utc` |
| `projection_trust` | `fallback_route_ref?` | optional string ref | drafted |

The three `projection_trust` observation facts persist together: `projection_freshness`, `projection_health` and `generation_match` are independent axes, so one observation can record `stale` freshness with `unavailable` health, or a failed generation match with `unavailable` health, and the record keeps both facts even though its `status` carries one composite state.

Trust-state aliases resolve to `projection_trust` and must not mint a separate state family. Graph-patch, promotion, and corroboration records may nominate or update concerns, but they do not replace concern lifecycle states.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Run_Graph_View.md

### CV-315 - Governance Runtime Record Schemas And State Machines

```yaml
plan_unit_id: CV-315
unit_type: schema_contract
status: accepted
owner_doc: Plans/Contracts_V0.md
canonical_text: >-
  Governance runtime records define schemas and state machines for corroboration, promotion, graph_patch, and projection_trust.
  Each record uses a shared governance_runtime_record envelope, family-specific payload fields, closed status values, and
  explicit transitions. The states, transitions, initial and terminal states and their triggers are the tables of
  Plans/Contracts_V0.md#governance-runtime-records-and-projection-trust, where every transition names its trigger and
  the basis column marks whether the owner text states that trigger or this owner drafted it from the family's own
  payload fields. The family payload field types table in the same section types every payload field. One projection_trust
  observation that meets two guards keeps both facts, and which single composite status it writes, directly or on a direct
  move between non-current states, is a gap that section records until an owner orders the freshness and health axes.
  Trust-state aliases
  resolve to projection_trust, and these records remain contract/storage specifications rather than runtime
  certification or WorkNode generation.
gui_related: false
gui_classification_reason: Defines backend governance/runtime records and state machines consumed by GUI/runtime views.
depends_on: [CV-309, CV-314]
unblocks: [N-006, RGV-008]
acceptance_criteria:
  - Corroboration, promotion, graph_patch, and projection_trust each have required payload fields.
  - Each family has closed states and allowed transitions.
  - "Every mix of support, dissent and abstention of a complete panel has exactly one outcome in the table Corroboration outcomes, and verdict repeats it. Two support, one dissents and names a lesser concern: confirmed. Wrong: a weaker verdict that somebody recorded makes it downgraded."
  - "A record with two supporters whose verdict says denied is refused. Wrong: the recorded word counts."
  - "The gate of a package has passed and the Seam Overseer has refused: its package_to_seam_available promotion stays draft, and required_evidence_refs does not name the refusal. A newer review record approves: seam_overseer_review_ref names the newer one and the promotion becomes eligible. Wrong: the gate alone approves it, or the refusal counts as evidence that is complete."
  - "A lane_to_package or seam_complete promotion becomes eligible as before, without seam_overseer_review_ref."
  - trust-state aliases resolve to projection_trust rather than a new state family.
  - The contract creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime launches, production build tasks, final manifests, or PNC-019 evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
risk_class: governance_runtime_record_schema_gap
reasoning_tier: high
context_scope: fable_newfeatures_governance_records
implementation_surfaces:
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
node_compile_hint:
  mode: governance_runtime_record_schema_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:1179
  - Plans/.audits/fable-20260706/final_fable_action_state.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "corroboration"
  - "promotion"
  - "graph-patch"
  - "trust state"
  - "seam_overseer_review_ref"
negative_constraints:
  - Do not treat these records as PNC-019 runtime lifecycle or clean-room certification evidence.
  - Do not create implementation files, WorkNodes, NodeSeeds, queues, runtime launches, final manifests, or production build tasks.
owner_hints:
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Orchestrator_Page.md
  - Plans/Run_Graph_View.md
```
