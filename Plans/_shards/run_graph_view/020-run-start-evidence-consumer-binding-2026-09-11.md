# Shard 020: Run-start evidence consumer binding - 2026-09-11

Source: `Plans/Run_Graph_View.md`

Source lines: L1311-L1375

Source SHA256: `950c7e9b98f8b46bd286f888bbdb2fe7b98e3401482f30a2bff84f5c66ad39cc`

---

## Run-start evidence consumer binding - 2026-09-11

**Versioned run-start reader adoption.** For `run.started`, the current reader is `run_graph.run_start_context.v2@2.0.0` through `storage.run_started_index.v2@2.0.0` and the SP-265/SP-278 successor contract. The v1 identifiers in the following predecessor text are compatibility-only; its owner behavior and restrictions apply unchanged to v2. Current publication requires the actual admitted full rebuild and complete current index/source token. Substituting version strings or accepting an old stored digest does not upgrade a v1 reader.

Newly define `run_graph.run_start_context.v1@1.0.0` under DL-045 as the existing focused-run graph/identity inspection consumer of SP-265's `storage.run_started_index.v1@1.0.0` and shared `run_started_index_checkpoint`. Resolve the verified CURRENT-selected index row to its source frame, validate the run-start payload in the record's own edition (3.0.0, or the kept 2.0.0 and 1.0.0 readers, each by the form SP-265 names) and the immutable runtime snapshot, and match actual `payload.run_id` to `focused_run_id` in the selected project. Index values do not contain run ID and cannot establish an index-only keyed-by-run view.

The effect is one source-backed historical start/identity join in the existing graph/inspector. Preserve `active_run_id`, `focused_run_id` and `focus_mode = live | historical`; a late/replayed start never changes focus or overwrites current graph/runtime status. No new graph node, toolbar, action, notification, scheduler state or durable graph cursor follows. Reader caches are valid only under the shared checkpoint/index-generation token. Missing/stale/incomplete evidence exposes the existing unavailable/degraded trust state and cannot enable mutation. Tombstones and access checks remain effective after replay and restore; a historical run or deleted thread is not recreated from its start event.

ContractRef: ContractName:Plans/storage-plan.md#SP-265, ContractName:Plans/Executor_Protocol.md#EP-116, ContractName:Plans/Contracts_V0.md#EventRecord

### RGV-019 - Run-start graph context reader

```yaml
plan_unit_id: RGV-019
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Graph_View.md
canonical_text: Run Graph newly defines run_graph.run_start_context.v2@2.0.0 as the existing graph inspector
  reader of SP-265. It reads a run start in its own edition, 3.0.0 or the kept 2.0.0 and 1.0.0, by the form SP-265
  names. It matches the selected project and focused_run_id through the validated source payload
  and immutable runtime snapshot, and publishes one historical identity join under the shared checkpoint
  and generation token. It preserves active_run_id, focused_run_id and live/historical focus_mode; replay
  cannot move focus, change graph/runtime state, recreate deleted content or enable mutation from missing,
  stale or unavailable evidence. The v1 reader is compatibility-only for this family; current v2 publication
  requires the explicitly admitted SP-265/SP-278 successor and complete current source/index token, with
  unchanged owner behavior.
gui_related: true
gui_classification_reason: Defines existing user-visible consumer presentation and source trust.
depends_on:
- SP-265
- SP-278
unblocks: []
acceptance_criteria:
- Run identity is established through validated source payload and immutable snapshot, not index metadata
  alone.
- All reads use the SP-265 shared token and existing focus_mode routing; replay does not change focus,
  graph state or mutation authority.
- Missing, deleted or stale source cannot resurrect content or enable graph actions.
validation_surfaces:
- Plans/run_started_consumer_contracts.schema.json
- Plans/run_started_consumer_contract_fixtures.json
- Native execution of the named replay, crash, source-lookup and custody pairs remains required.
- Plans/event_index_consumer_adoption.schema.json
- Plans/event_index_consumer_adoption_fixtures.json
risk_class: event_source_and_checkpoint_authority_drift
reasoning_tier: high
context_scope: run_started_single_family_depth
implementation_surfaces:
- Plans/Run_Graph_View.md
node_compile_hint:
  mode: run_started_owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- reports/event-authority-20260911/step-08-run-started-depth.json
- Plans/storage-plan.md#run-start-and-restore-created-versioned-index-adoption
source_atom_ids: []
negative_constraints:
- No event membership, retention-policy definition, frozen accounting, runtime-proof or governance change.
- No canonical source reconstruction from a checkpoint or UI projection.
owner_hints:
- Plans/storage-plan.md
- Plans/Executor_Protocol.md
```
