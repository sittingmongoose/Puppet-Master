# Shard 026: FileSafe Runtime Blocked and Restore Override Consolidation Addendum (2026-03-09)

Source: `Plans/FileSafe.md`

Source lines: L2994-L3042

Source SHA256: `2f35e59a36a74c0fa06a569ae15513ca4a801745570f091d3c8d0f23971225da`

---

## FileSafe Runtime Blocked and Restore Override Consolidation Addendum (2026-03-09)


This section defines fileSafe Action Mapping and Persistence.

### Shared runtime fields
FileSafe blocked payloads MUST use the canonical blocked payload:
- `blocked_reason_code = filesafe_blocked`
- `allowed_action_ids[]`
- `blocked_sequence`
- `preserved_local_work`
- `requires_safe_point_restore?`
- prerequisite metadata
- `failure_class?`, `timeout_class?` and `wait_state_class?` only when the block's origin or known wait justifies them
- `detail_ref?`

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md

### Shared vs local actions
Shared runtime action IDs remain the canonical recovery families. Labels such as `Approve and add to allowlist` and `Edit and retry` are FileSafe-local affordances layered on top of shared actions and metadata. They are not new shared runtime action IDs unless the global action enum explicitly adopts them.

Required rules:
- runtime-facing FileSafe blocks use canonical `blocked_reason_code` plus ordered `allowed_action_ids[]`
- FileSafe blocked-action recovery maps to `approve_once`, `filesafe_add_rule`, and `open_filesafe_settings` when the current surface can safely offer them; user-facing copy may say approve once/add rule/open FileSafe settings, but the runtime payload keeps the canonical action IDs.
- `recovery_options[]` and `allowed_actions[]` are not canonical shared runtime fields
- child runs blocked by FileSafe remain child runs with canonical lineage and status history
- rerun and restore behavior must preserve canonical child/run/worktree identities

### Restore override
`filesafe_blocked` is not retryable by default.

If a mutation-capable attempt performed local changes before the FileSafe block was finalized, the blocked projection MUST expose:
- `preserved_local_work = true`
- `requires_safe_point_restore = true`

When `requires_safe_point_restore = true`, the only legal rerun path is `restore_safe_point_then_retry`.

The rerun action is admissible only after storage returns one verified canonical `sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}` record and durable proof that the blocked recovery hold protects its manifest, blobs, transaction lineage, and named worktree. FileSafe executes the exact-replace transaction in §11.1.2b; it does not interpret `restore_safe_point_then_retry` as merge, best-effort checkout, or retry-before-restore. Missing/corrupt snapshot material changes the episode to recovery-unavailable, preserves local work, and leaves ordinary retry illegal.

### Persistence
A FileSafe block is a persistent blocked runtime episode until resolved or superseded.

When the episode requires safe-point restore, the blocked episode, safe-point refs, and blocked hold are one storage-defined durability unit before the sole recovery action is exposed. A nonterminal restore transaction is reconstructed before ordinary Executor dispatch or janitor cleanup. FileSafe requests hold release only after `resolved`, `superseded_with_verified_successor`, or explicit `abandoned_by_user`, and never because of age, process exit, archival, worktree unbinding, or missing cleanup material.

Context-shaping and handoff rule:
- FileSafe does not define alternate child continuity or alternate memory behavior.
- any rerun or restore after FileSafe denial uses canonical handoff reconstruction.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md
