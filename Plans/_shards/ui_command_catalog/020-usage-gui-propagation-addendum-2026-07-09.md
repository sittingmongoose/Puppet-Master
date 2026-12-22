# Shard 020: Usage GUI Propagation Addendum - 2026-07-09

Source: `Plans/UI_Command_Catalog.md`

Source lines: L11217-L11291

Source SHA256: `19c71774eb4183590b66522705234e7fd90cf112fbf25ca6ba2609b8a656c32d`

---

## Usage GUI Propagation Addendum - 2026-07-09

This addendum binds Usage route/open commands to object-first UsageRecord identity. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### UCC-109 - Usage Route Payload And Legacy Chat Usage Alias Contract

```yaml
plan_unit_id: UCC-109
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  Usage navigation commands normalize to typed object-first route identity. `cmd.nav.open_usage_subject`, `cmd.artifacts.show_in_usage`, and `cmd.artifacts.show_in_ledger` carry route_target plus usage_event_ref, usage_record_id, provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, raw_payload_ref, artifact_id, run_id, thread_id, source_class, source_confidence, source_authority, settlement_status, projection_freshness, and projection_health where available. Field types for `cmd.nav.open_usage_subject` (2026-11-28 spec completeness repair; the UCC-230 common optional vocabulary and the typed definitions of the two artifact commands in Plans/Runtime_Artifacts_Panel.md#RAP-129): route_target is contract Primitive:RouteTarget and required; usage_event_ref, provider_attempt_ref, trace_ref and raw_payload_ref are ref; usage_record_id, attempt_id, node_id, tool_call_id, artifact_id, run_id and thread_id are id; "receipt refs" is the field receipt_refs, a list of ref; source_class is enum [provider_reported, provider_header, cli_reported, local_estimated, pricing_estimated, unknown]; source_confidence is enum [high, medium, low, unknown]; source_authority is a nullable string; settlement_status is enum [observed, streaming_partial, settled, adjusted, failed, unknown]; projection_freshness and projection_health are string, as Plans/runtime_artifact_cost_usage.schema.json and RAP-129 type them, carrying the values Plans/Glossary.md#G-012 closes (freshness current, refreshing or stale; health healthy, degraded or unavailable); every field except route_target is optional with default none, and the selector rules below decide which identity a branch requires. These types stay in this text rather than in a pm.command_payload_definitions.v1 block, because the command is outside UCC-049..UCC-105 and absent from UCC-230's closed outside_range_commands list (DL-471), so the checker admits no definition for it. The two pre-existing artifact wrapper rows retain their artifact route/open `OpenSubject` bridge and remain event-primary in this bounded recovery; they are not part of the PMConcept7 row enrichment. Event-primary `cmd.nav.open_usage_subject` callers use `usage_event` plus object_id from `usage_event_ref`; a PMConcept7 Ledger attempt row uses `usage_attempt` plus object_id from `attempt_id`, repeats attempt_id at top level, retains usage_event_ref as correlation, and carries no OpenSubject. The retired `cmd.chat.open_thread_usage`, `cmd.chat.focus_thread_usage`, and `cmd.chat.close_thread_usage` tokens are compatibility aliases only; production wiring must not register them as canonical UICommand rows, and legacy callers normalize before dispatch.
gui_related: true
gui_classification_reason: Usage route/open commands determine user-visible navigation from chat, artifacts, ledger, and command palette surfaces.
depends_on: [UCC-060, UCC-086, ACD-434, F3-418, UF-087, RAP-043, CV-316]
unblocks: [WM-043]
acceptance_criteria:
  - "`cmd.nav.open_usage_subject` and artifact Usage/Ledger commands preserve usage_event_ref, usage_record_id, provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, raw_payload_ref, artifact_id, run_id, thread_id, source_class, source_confidence, source_authority, settlement_status, projection_freshness, and projection_health when present."
  - Payload validation is primary-selector aware: an event-primary cmd.nav.open_usage_subject route requires usage_event/usage_event_ref, while its PMConcept7 Ledger attempt-primary route requires usage_attempt/attempt_id and retains usage_event_ref as correlation; both cmd.nav selector branches require route_target and set open_subject_required false. The two pre-existing artifact wrapper rows remain event-primary, preserve their owner-declared artifact OpenSubject bridge, and do not admit the attempt-primary selector in this bounded recovery.
  - Legacy callers citing `cmd.chat.open_thread_usage`, `cmd.chat.focus_thread_usage`, or `cmd.chat.close_thread_usage` normalize before dispatch and never emit those IDs as canonical production command_id values.
  - "`cmd.chat.open_thread_context_details`, `cmd.chat.focus_thread_context_details`, and `cmd.chat.close_thread_context_details` remain the thread Context Detail Pane commands; they are not aliases for app-wide Usage."
  - Timestamp, run-only, thread-only, or tier-only payloads may narrow filters but cannot satisfy the primary Usage route identity when usage_event_ref is available.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - future UI command payload fixture suite
risk_class: usage_command_route_identity_drift
reasoning_tier: high
context_scope: usage_route_command_contract
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/Contracts_V0.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: usage_route_payload_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/UI_Command_Catalog.md:786-801"
  - "Plans/UI_Command_Catalog.md:1119-1123"
  - "Plans/UI_Command_Catalog.md:8088-8116"
  - "Plans/Runtime_Artifacts_Panel.md:281-316"
  - "Plans/runtime_artifact_cost_usage.schema.json:510"
  - "Plans/runtime_artifact_tool_llm_trace.schema.json:122-225"
  - "Plans/Wiring_Matrix.production.json:2674"
  - "Plans/Wiring_Matrix.production.json:3664"
  - "Plans/Wiring_Matrix.production.json:4819"
preserved_exact_tokens:
  - cmd.nav.open_usage_subject
  - cmd.artifacts.show_in_usage
  - cmd.artifacts.show_in_ledger
  - cmd.chat.open_thread_usage
  - cmd.chat.focus_thread_usage
  - cmd.chat.close_thread_usage
  - route_target.object_kind
  - usage_event
  - 'open_subject_required: false'
  - 'open_subject_required: true'
  - raw_payload_ref
negative_constraints:
  - Do not register retired chat usage IDs as canonical production UICommands.
  - Do not route Usage by timestamp, run-only, thread-only, or tier-only filters when usage_event_ref is available.
  - Do not drop provider_attempt_ref, attempt_id, node_id, tool_call_id, trace_ref, receipt refs, or raw_payload_ref during artifact/usage drill-through.
  - Do not attach OpenSubject to either cmd.nav.open_usage_subject selector branch or remove the pre-existing artifact source-realization bridge from cmd.artifacts.show_in_usage/cmd.artifacts.show_in_ledger without a separately owned migration.
owner_boundary_notes:
  - "Registration of cmd.artifacts.show_in_ledger, cmd.artifacts.show_in_usage: Plans/UI_Command_Catalog.md#UCC-086. This unit refers to that registration and makes no second one."
owner_hints:
  - Plans/UI_Command_Catalog.md
  - Plans/Wiring_Matrix.md
  - Plans/Contracts_V0.md
```

Lineage pointer (DL-333): UCC-109 stays the route payload contract. For `cmd.artifacts.show_in_usage` and `cmd.artifacts.show_in_ledger` its field list is history beside their typed definitions in the owner doc that UCC-230 names, which reference this contract.
