# Shard 038: EP-211 — attempt.started prepared Event Authority contract

Source: `Plans/Executor_Protocol.md`

Source lines: L11022-L11130

Source SHA256: `71496f5b95831596bf05c544daab847172ec934f60209a37e21a52a3735788c1`

---

## EP-211 — attempt.started prepared Event Authority contract

Newly authored owner contract under DL-045, after the per-family search in reports/event-authority-20261104/DX.md. This unit governs only `attempt.started@1.0.0`, prepared without admission. `executor.attempt_started.emitter.v1@1.0.0` is the exact Executor emitter for this transition: admitted candidate -> started attempt; frozen permission/model/runtime snapshots and exact worktree baseline are durable before the barrier; increment policy counters once before worker spawn.

Current registration (2026-11-19): Plans/Decision_Log.md#DL-521 registers only attempt.started; consult the exact live row and selected version in Plans/event_family_registry.json. The preparation-time pending marker above does not fence an already registered family whose retention is assigned. Absence, an unsupported selected version, missing required producer adoption, authorization or original custody still refuses append/publication. Native execution remains NOT_RUN; membership grants no owner adoption, effect, checkpoint permission or governance seal.

The producer validates current Project ownership, graph/replan generation, original input and referenced immutable runtime/snapshot identities, permission and worktree baseline before preparing immutable payload bytes. Every present run/thread/node/attempt join must equal its actual owner record and EventRecord envelope; never derive Project from focus. Pre-attempt blocks omit attempt_id. Requested/effective model/account/persona and package/seam/lane/worktree identity are resolved through the existing immutable runtime snapshot or execution_unit_context reference, with its full current owner equality checks, never reconstructed from today's settings; a fact the selected closed payload schema does not carry is proven by the source read and is not payload content. Where the selected closed payload schema carries the field, conditional evidence (verification/reviewer, auth scope, timeout/wait, safe-point and remediation lineage) is required whenever the underlying outcome has that feature; a fact the schema does not carry is proven by the source read and is not payload content. Absence cannot suppress a real outcome discriminator.

Sequence is owner admission -> immutable dependency/body commit -> validate/append -> first receipt -> terminal publication and dependent dispatch. This exact family explicitly adopts SP-286 and CV-339 including strict stored full-value v2 resolution, SP-336/SP-347 durability classes and flush fences. Lost acknowledgement resolves original full value and first receipt, never guesses success or fabricates a second effect. A barrier required before execution uses the barrier-class append. Missing original full-value custody fences retries. This event is evidence of the transition; replay cannot perform its associated worker, retry, recovery or notification action.

Event ordering follows canonical local sequence; node events remain sequential and cross-node events eventual. The later Executor Event Dedup Key Sequence Fallback governs over the old timestamp tuple. event_sequence is reserved once for the logical transition, persisted in the original owner input/transition before append, monotonic within an attempt or (when no attempt exists) this run/node or pre-lock Project decomposition stream. Retry reloads the same sequence and semantic bytes; it cannot obtain another sequence to bypass dedupe. See SP-501 for the exact family identity and historical compatibility.

Family-local source predicate contract: The exact new attempt is admitted, immutable requested/effective snapshots are durable, and the owner worktree baseline is valid. Append before worker spawn. The unpersisted normalized source proof for this exact family is closed at Plans/executor_event_source_proofs.schema.json#/$defs/attempt_started. Source facts are observations resolved from the actual canonical owner records named above under the same admission/read fence; caller-supplied booleans or fixture data never establish runtime authority. Source bindings must match every payload identity/snapshot ref, independently of envelope equality; only fields actually present are compared, with conditional presence governed above. Fixtures exercise each exact field mismatch, each invalid source state and each envelope mismatch independently. No new physical state or canonical lifecycle enum is created by these normalized reader predicates.

### attempt.started source-read and transition closure (pass two)

Newly authored technical owner contract under DL-045 after the independent per-family pass-two search in `reports/event-authority-20261104/DX.md`: `executor.attempt_started.source_adapter.v1@1.0.0` is the exact unpersisted source adapter for `attempt.started@1.0.0`. It is invoked by `executor.attempt_started.emitter.v1@1.0.0` while holding the existing Project/run writer-admission fence. It is not a physical value family, lifecycle owner, new command, or permission grant. The machine companion is this family's own `semantic_adapter` object in `Plans/executor_event_contracts.json`; no sibling supplies a source role, join or transition.

Read these exact owner roles under one coherent admission/read boundary, using original immutable record refs and revisions rather than caller truth flags:

| Local source-read slot | Canonical owner and source selection |
|---|---|
| `project` | Project_System current Project identity and Storage root; never focus or a display label. |
| `operation` | Executor original reserved transition input: immutable semantic observation, event_sequence, predecessor revision and original dependency refs. The same input is reloaded after a crash. |
| `run` | Executor original run/GoalRun and installed WorkGraph generation; retain original run/thread joins and replan generation. |
| `node` | EP-105 materialized WorkNodeRecord: payload node_id equals actual worknode_id, with original source_request_id, workgraph_id and revision. A request or legacy project_plan_node alone cannot satisfy this read. |
| `attempt` | Executor actual original attempt and frozen admission/terminal observation, joined to its materialized node and run. |
| `execution` | EP execution_unit_context, immutable runtime snapshot and original permission/model/account/source-control owner results; package/seam/lane/worktree and requested/effective identities stay together. |

The earlier source_facts/source_bindings fixtures remain shape-only regressions; this pass-two adapter supplies the source-read and transition contract. The normalized read captures in `Plans/executor_event_semantic_fixtures.json` are static oracle inputs only. Native adapters must resolve and validate the complete existing owner records/schemas and their hashes, permissions and deletion fences; the captured join view does not replace a complete runtime snapshot or execution_unit_context schema. Every slot must match its actual source owner, exact Project/storage root, expected revision, body digest and required parent refs. Missing/unavailable originals refuse publication and retries; an empty substitute is forbidden. Payload/envelope Project, run, thread and attempt joins are exact when present. Project partition is `project~` plus unpadded base64url of UTF-8 Project ID (Storage Case L-5).

Every payload field below has this independently bound source read. Dot paths name normalized observations of those owners, not new physical keys:

| Payload field | Required owner-read equality |
|---|---|
| `schema_version` | `operation.body.schema_version` |
| `ts` | `operation.body.observed_at_utc` |
| `project_id` | `project.body.project_id` |
| `event_sequence` | `operation.body.event_sequence` |
| `run_id` | `run.body.run_id` |
| `thread_id` | `run.body.thread_id` |
| `node_id` | `node.body.worknode_id` |
| `attempt_id` | `attempt.body.attempt_id` |
| `replan_generation` | `run.body.replan_generation` |
| `scheduler_lane` | `execution.body.scheduler_lane` |
| `permission_snapshot_id` | `execution.body.permission_snapshot_id` |
| `requested_model_snapshot_id` | `execution.body.requested_model_snapshot_id` |
| `effective_model_snapshot_id` | `execution.body.effective_model_snapshot_id` |
| `runtime_snapshot_ref` | `execution.body.runtime_snapshot_ref` |
| `safe_point_id` | `execution.body.safe_point_id` |
| `remediation_root_id` | `operation.body.remediation_root_id` |
| `remediation_parent_attempt_id` | `operation.body.remediation_parent_attempt_id` |
| `requested_account_snapshot_id` | `execution.body.requested_account_snapshot_id` |
| `effective_account_snapshot_id` | `execution.body.effective_account_snapshot_id` |

Derive the complete original observation from every independently hashed owner-read equality in this table, including schema_version and the immutable first observation timestamp. An absent optional owner fact forbids inventing that field. Where the selected closed payload schema carries the field, an existing fact requires its field even when both the submitted payload and its capture mirror omit it; a fact the schema does not carry is proven by the source read and is not payload content. The mirror must equal that source-derived observation and is never its own presence authority. The original reserved observation determines conditional **presence as well as value**: where the selected closed payload schema carries the field, schema optionality never permits omitting a real verification/reviewer, auth realm/missing scope, timeout/wait, safe-point restore, remediation or requested/effective snapshot fact; a fact the schema does not carry is proven by the source read and is not payload content. Require exact original payload bytes/observation, including first ts and sequence. Where the selected closed payload schema carries the field, resolve every present `_ref`, `_snapshot_id`, safe_point_id and every evidence-list item through its existing owner; require exact scope/root, retained body/hash, fresh viewer authorization and lawful-deletion status. Where the selected closed payload schema carries the field, runtime snapshot/execution context joins compare actual run/thread/node/attempt plus lane_id, package_id, seam_id, worktree_id, requested/effective account, requested_account_binding, operational_identity, approval_scope_key and permission_snapshot_id where the existing owner carries them; a fact the schema does not carry is proven by the source read and is not payload content. Requested/effective model, Persona, provider, mode/strategy and all resolution refs come from the whole immutable runtime owner, never current Settings. No ref is retrieval authority.

The lifecycle table for `attempt.started` is exhaustive for this prepared version. States are normalized reads of the existing owner lifecycle, not a new canonical enum. Every row additionally requires the exact source revision/parents, reserved event_sequence and all listed owner predicates; any other predecessor, successor, stale generation or conditional discriminator rejects.

| Before | Payload discriminator | After |
|---|---|---|
| `admitted` | `{}` | `started` |

Owner predicates, independently evaluated from the source records: `execution.body.snapshot_commit=durable`; `execution.body.baseline=verified`; `execution.body.permission=current`.

When the frozen source has a requested/effective account identity or requested_account_binding other than none, both original requested_account_snapshot_id and effective_account_snapshot_id are required (the existing CV snapshot-identifier rule). A source without those interpretation facts may omit nonexistent account snapshots. Frozen permission/model/account/runtime and baseline commits plus the SP-286 barrier receipt precede worker spawn. Policy counters increment once for the original attempt; retries return its first result.

Ordering barrier for `attempt.started`: admission -> immutable dependency commit -> immutable body commit -> append -> original first receipt -> owner revision CAS/post-state -> publication/dependent effects. Adopt **SP-286/CV-339 full-value v2** and SP-336/SP-347 durability, with the existing pre-execution barrier where required. The post-state revision is the expected original revision plus one and retains the same reserved sequence; a losing CAS publishes nothing. Original terminal/dispatch effect accounting is `{"counter_increments": 1, "worker_dispatches": 1}`. This is an oracle accounting view, not new stored state. Replay performs zero new effects, reuses original semantic bytes and returns the first receipt/result. Crash recovery may reconcile the original committed operation after writer cutoff but cannot admit a new operation. Native transaction/flush/interleaving proof remains NOT_RUN.

```yaml
plan_unit_id: EP-211
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: attempt.started@1.0.0 has the exact family-local contract in this unit, prepared before
  registration. The exact 1.0.0 Project edition is registered in Plans/event_family_registry.json under
  Plans/Decision_Log.md#DL-521. Return missing_event_registration only if the exact family or Project source edition
  is missing. If required producer adoption or native writer enablement is unavailable, keep the operation receipt
  separate and emit no EventRecord.
gui_related: false
depends_on:
- DL-045
- SP-278
- SP-286
unblocks: []
acceptance_criteria:
- attempt.started uses its own closed payload, immutable identity, source-backed reader
  and publication/withdrawal fences.
validation_surfaces:
- Plans/executor_event_contract_fixtures.json
- scripts/pm_executor_event_contracts.py
risk_class: unadmitted_or_duplicate_executor_effect
reasoning_tier: high
context_scope: event_authority_wave2_DX
implementation_surfaces:
- Plans/Executor_Protocol.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- attempt.started
negative_constraints:
- No admission, runtime proof, retention choice, WorkNode or governance seal.
```

ContractRef: ContractName:Plans/Executor_Protocol.md#EP-211, ContractName:Plans/Contracts_V0.md#CV-501, ContractName:Plans/storage-plan.md#SP-501
