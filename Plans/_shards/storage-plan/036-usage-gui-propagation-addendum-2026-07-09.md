# Shard 036: Usage GUI Propagation Addendum - 2026-07-09

Source: `Plans/storage-plan.md`

Source lines: L17497-L17576

Source SHA256: `c0f04ff7e10303dd6d86e1d7763b5481ea17a5966a174716a310e011b762c342`

---

## Usage GUI Propagation Addendum - 2026-07-09

This addendum binds Usage projection storage and alias handling for GUI consumers. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated storage registry rows, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### SP-234 - Usage Projection Storage And Alias Contract

```yaml
plan_unit_id: SP-234
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Storage owns the durable projection joins that let GUI surfaces recover UsageRecord identity and route/open state without recomputing accounting. Usage projection records and runtime-artifact projector families carry usage_record_id, usage_event_ref, provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, raw_payload_ref, artifact_id, run_id, thread_id, projection_freshness, projection_health, checkpoint cursor, and rebuild provenance, each typed in the SP-234 field table directly after (the checkpoint cursor is the usage.event reader's; the registered runtime-artifact projector checkpoint carries no cursor member today, as that table says). Compatibility aliases such as usage_id, input_tokens, output_tokens, cache_read_tokens, cache_creation_input_tokens, cost_usd, usage_source_kind, UnifiedUsageRecord, estimated_cost_microdollars, and final_cost_microdollars are migration/display inputs only and normalize to UF-085 fields before persistence, aggregation, or GUI projection. `usage_event_ref` remains a usage/storage join and normalizes through route_target.object_kind = usage_event for route/open; it does not become a separate route selector.
gui_related: false
gui_classification_reason: Storage projection fields support GUI consumers but are backend persistence contracts.
depends_on: [SP-230, SP-231, UF-087, CV-316, RAP-044]
unblocks: []
acceptance_criteria:
  - Usage projection records persist usage_record_id, usage_event_ref, provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, raw_payload_ref, projection_freshness, projection_health, checkpoint cursor, and rebuild provenance when available.
  - Runtime artifact projector records can join cost_usage and tool_llm_trace artifacts to Usage, Ledger, Context Detail Pane, Run Graph, and Orchestrator without timestamp/run/thread/tier primary routing.
  - Compatibility aliases normalize to UF-085 fields before persistence or GUI projection and cannot become a competing UsageRecord schema.
  - Redaction records preserve raw_payload_ref, redaction_status, provider_payload_hash, omitted counts, and permission state while excluding credentials, account identifiers, and local paths.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future usage projection storage fixture suite
risk_class: usage_projection_storage_alias_drift
reasoning_tier: high
context_scope: usage_projection_storage
implementation_surfaces:
  - Plans/storage-plan.md
  - Plans/usage-feature.md
  - Plans/Contracts_V0.md
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: usage_projection_storage_alias_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/storage-plan.md:53-109"
  - "Plans/storage-plan.md:651-690"
  - "Plans/storage-plan.md:1606-1800"
  - "Plans/usage-feature.md:514-522"
  - "Plans/usage-feature.md:5412-5605"
  - "Plans/Runtime_Artifacts_Panel.md:288-316"
preserved_exact_tokens:
  - usage_record_id
  - usage_event_ref
  - provider_attempt_ref
  - projection_freshness
  - projection_health
  - checkpoint cursor
  - usage_id
  - cost_usd
  - UnifiedUsageRecord
negative_constraints:
  - Do not hand-edit generated storage registry rows for this PlanUnit.
  - Do not keep compatibility aliases as canonical persisted authority fields.
  - Do not use usage_event_ref as a route selector that bypasses object_kind/object_id normalization.
  - Do not persist unredacted provider payloads, credentials, account identifiers, or local paths.
owner_hints:
  - Plans/storage-plan.md
  - Plans/usage-feature.md
  - Plans/Contracts_V0.md
```

SP-234 usage projection field types. Each field is persisted when available, as the unit says; a type reuses the existing schema that already types the same field.

| Field | Type | Provenance |
| --- | --- | --- |
| `usage_record_id`, `attempt_id`, `node_id`, `tool_call_id`, `run_id`, `thread_id` | string, 1 to 256 characters | canon: `Plans/dt_event_contracts.schema.json#/$defs/usage_event` |
| `usage_event_ref` | string, 1 to 256 characters, equal to the `usage.event` EventRecord `event_id` (CV-614) | canon: `Plans/dt_event_contracts.schema.json#/$defs/usage_event` |
| `provider_attempt_ref`, `raw_payload_ref` | string, 1 to 256 characters, or null; `raw_payload_ref` is null only when original evidence proves there is no provider payload (CV-614) | canon: `Plans/dt_event_contracts.schema.json#/$defs/usage_event` |
| `trace_ref` | nonempty string | canon: `Plans/runtime_artifact_tool_llm_trace.schema.json` (`type_payload.trace_ref`) |
| `artifact_id` | nonempty string | canon: `Plans/runtime_artifact_cost_usage.schema.json` |
| receipt refs, as `receipt_refs` | array of nonempty strings | canon: `Plans/runtime_artifact_cost_usage.schema.json` |
| `projection_freshness` | enum `current`, `refreshing`, `stale` | canon: `Plans/Glossary.md#G-012` |
| `projection_health` | enum `healthy`, `degraded`, `unavailable` | canon: `Plans/Glossary.md#G-012` |
| checkpoint cursor, as `checkpoint_cursor` | the `usage.event` reader cursor: the `usage_event_checkpoint` members `index_read_token` plus nullable unsigned 64-bit integer `examined_through_sequence_id`, which is null and never sequence zero for a proven empty prefix, as SP-594 states | canon: `Plans/dt_event_contracts.schema.json#/$defs/usage_event_checkpoint` is the registered `dt_usage_event_checkpoint` family (`Plans/storage_value_registry.json`, SP-594, key `projector.checkpoint.dt.usage_event:{storage_instance_id}:{scope_partition}`), so the usage projection record's cursor is that reader's checkpoint, and the committed `usage.event` empty-checkpoint fixture stores the durable read token with a null position. A runtime-artifact projector record keeps the registered `projector.checkpoint.runtime_artifacts:{project_id}` key, whose shape this document declares as `project_id`, `projection_freshness` and `projection_health` with no cursor member, so that record carries no cursor today; the registry's optional `checkpoint_cursor` name stays unused until the family's owner, Plans/Runtime_Artifacts_Panel.md, gives the deferred family a value schema |
| rebuild provenance, as `rebuild_provenance` | object of `rebuilt_at_utc` (RFC 3339 UTC timestamp) and `rebuild_source_ref` (nonempty string), absent on a record a live projection wrote | drafted: the registered families state that these projections rebuild from canonical events and receipts and that missing history returns unavailable rather than empty success, and state no shape of their own, so the two members are chosen from that rule |
