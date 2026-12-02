# Shard 024: Runtime Blocked-State Integration Addendum (2026-03-08)

Source: `Plans/FileSafe.md`

Source lines: L2928-L2985

Source SHA256: `7521676366390d791b93c8b8bde16cf67803d8dc95cdb3a6508e58e15513abd5`

---

## Runtime Blocked-State Integration Addendum (2026-03-08)

### 1. FileSafe outcomes are first-class blocked outcomes


FileSafe decisions must integrate with the shared runtime blocked taxonomy.

Required rule:
- a FileSafe block becomes `blocked_reason_code = filesafe_blocked`
- it is not an execution failure and is not auto-retryable

### 2. Recovery options

When FileSafe allows user recovery, runtime/UI surfaces must expose exact options.
- Per DL-430, a FileSafe block saves only its dedicated FileSafe refusal entry and never emits `tool.denied`; general tool-denial history is reserved for policy or user refusals. The tool view shows the FileSafe reason and ordered allowed recovery actions using the normalized `filesafe_blocked` outcome taxonomy. The block is distinct from execution failure and is never retried automatically.
- Blocked-state payloads use `blocked_reason_code`, ordered `allowed_action_ids[]`, `blocked_sequence`, `preserved_local_work`, `requires_safe_point_restore?`, prerequisite metadata, `failure_class?`, `timeout_class?`, `wait_state_class?` and `detail_ref?`; the optional class fields appear only when the block's origin or known wait justifies them, and deprecated field names such as `allowed_actions[]` and `blocked_reason` must not appear in new canonical schemas.
- Graph-local `Retry/Replan/Reopen/Approve/Deny` and `/Replan/Reopen/Approve/Deny` labels normalize to canonical `cmd.runtime` / `cmd.runtime.*` recovery commands before display or persistence.
- `/interview` and `/remediation` flows use the shared `failure_class`, `blocked_reason_code`, and `allowed_action_ids[]` taxonomy; wizard/interview blocked-state is persistent runtime state, not thread-local conversational metadata.
- Durable FileSafe event families include switch outcomes such as `threshold_preemptive_switch` and `no eligible backup` instead of relying only on notification copy.
- Account-pressure and switching outcomes preserve projected pressure before hard failure, confidence `/source`, soft vs hard switching, `no-backup-account`, `policy-disallowed`, and role/account interactions so FileSafe recovery does not flatten guard-relevant `/account` state into a generic denial.
- non-blocking pressure remains advisory until it changes execution authority: use a warning banner, optional toast, and quiet period first, and escalate further only if the condition becomes execution-blocking.
- Bulk recovery actions require exact target preview: retry-many-node, graph-patch-multiple-scope, approve-many-`HITL` `/runtime` blocked actions, and cleanup `/remove` over live lanes or `/worktrees` must not share one generic confirm.
- `UI_Command_Catalog.md` (`UI_Command_Catalog`) is a projection over canonical FileSafe `/recovery` payloads; catalog copy must not contradict the runtime action IDs or allowed-action ordering.
- Attention routing for blocked state includes Dashboard, Orchestrator, and `chat-thread` surfaces for `live-run` status, Docker `/registry` side effects, FileSafe blocks, and optional `HITL` boundaries.

Allowed examples:
- `Approve once`
- `Approve & add to list`
- `Cancel`

If recovery is not allowed for the specific guard, the runtime must say so explicitly.

### 3. Event and analytics requirements

FileSafe event payloads must remain rich enough for both analytics and runtime recovery surfaces.

Minimum fields are the fields the registered payload rows in Plans/Contracts_V0.md name (DL-2301, DL-2305, DL-2306). For the two denial types `filesafe.command_denied` and `filesafe.path_denied` the minimum is:
- `guard_type`
- `denial_code`
- `command_preview`, or `path_preview` with `path_kind`
- `normalized_command_identity`, or `operation` for a path
- `pattern_matched?` naming the pattern that matched, when a command's pattern matched
- `project_id`, `run_id?` and `worktree_id?`
- `ts`
- `allowed_action_ids[]?` naming the permitted recovery actions when the guard allows recovery

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md
### 4. Safe-point interaction


A FileSafe block that occurs before execution does not consume a mutation safe point and does not require rollback.

### 5. Acceptance criteria

- FileSafe blocks appear as blocked outcomes with explicit reason codes.
- FileSafe blocks are not auto-retried.
- Recovery-capable FileSafe blocks present exact allowed actions.
- FileSafe analytics data remains usable after runtime integration.
