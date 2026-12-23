# Shard 028: Known-37 run-start and recovery-unavailable admission

Source: `Plans/Executor_Protocol.md`

Source lines: L7539-L7547

Source SHA256: `874e24d57563582f1ff275e50b322cf0287e090b3a63de6c5a23f3aa6c389a57`

---

## Known-37 run-start and recovery-unavailable admission

Status: `STATICALLY_MATERIALIZED`; dispatch/runtime behavior is `NOT_EXECUTABLE_UNDER_THIS_TRANSACTION`.

Before `run.started`, Executor assembles and persists one complete immutable `pm.requested_effective_runtime@1.0.0` record, resolves its exact key/ref/digest and all six owner refs, copies the minimum runtime joins, and requires envelope/payload/snapshot equality. The Project-only `run.started` 3.0.0 payload records `instruction_bundle_ref`, `rules_application_sha256`, `rules_project_sha256`, `dry_method_effective_state` and `dry_method_reason` from the same frozen instruction bundle under ARC-003, CV-299 and PP-057. Both rule fingerprints are required. Each equals the `revision` of the same source in the frozen bundle's `source_revisions[]`: the application rules record and `.puppet-master/project-rules.md`. That is a lowercase SHA-256, or exactly `absent` when the source does not exist. The sequence is `candidate -> admission_validated -> runtime_identity_resolved -> activated -> start_recorded`; the barrier event is durable before provider/tool execution attributable to the run. Same semantic start replays the original; a different digest is an idempotency conflict. Thin, missing, mutable, stale, secret-bearing, or historically unresolvable snapshots fail closed.

For a `recovery_unavailable` episode, Executor revalidates `project_id, run_id, node_id, blocked_sequence, safe_point_id, anchor_ref, snapshot_refs, reason`, current ordered membership, permission/storage access, exclusivity, and pre/post-attempt identity. Pre-attempt event/request/result omits `attempt_id`; its anchor/receipt carries required-present null. Post-attempt surfaces require the exact existing prior attempt ID.

The only new handlers are `handlers::runtime::locate_and_verify_recovery` and `handlers::runtime::abandon_recovery`. Transition order is current admission, command verification/confirmation, durable typed result and `recovery_unavailable_resolution_receipt`, atomic anchor release, then projection refresh/downstream admission. Replan releases only after durable admitted replan; conditional fresh attempt releases only after a distinct successor and baseline receipt, using `superseded_with_verified_successor`. A refused, failed, stale, unavailable, or uncommitted result leaves the anchor `recovery_unavailable`.
