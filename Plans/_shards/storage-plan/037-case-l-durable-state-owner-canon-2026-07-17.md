# Shard 037: Case L durable-state owner canon - 2026-07-17

Source: `Plans/storage-plan.md`

Source lines: L18188-L19588

Source SHA256: `fb4d799f149952bbee42da1f91ef020bcb1a86c6d88f0bd11fbd4ecc0e43c852`

---

## Case L durable-state owner canon - 2026-07-17

Status: `accepted`

This section is the canonical storage-owner repair for Case L. It supersedes earlier same-file wording that permits payload-only framing as the first writer, one-record skip without a proven next boundary, timestamp checkpoints, optional recovery backups, silent first-run initialization, unspecified lock freshness, live best-effort viewing of newer stores, or unspecified retention/compaction aftermath. Compatibility text remains source-lineage only where retained above.

Approved source refs:

- `Plans/.audits/plan-assurance-handoff-2026-07-17/HANDOFF.md#phase-2--execute-the-case-l-repairs-parallel-with-phase-1`
- `Case-L:CASE_L_APPROVAL_2026-07-17.md`
- `Case-L:DECISION_REGISTER.md`
- `Case-L:REPAIR_BRIEF.md#L-001..L-033`
- `Case-L:planning/MIGRATION_BACKUP_REPAIR_PLAN.md`
- `Case-L:planning/SEGLOG_RECOVERY_REPAIR_PLAN.md`
- `Case-L:planning/RETENTION_COMPACTION_REPAIR_PLAN.md`
- `Case-L:planning/LOCKING_ROOT_IO_REPAIR_PLAN.md`
- `Case-L:planning/EVENT_RECORD_REPAIR_PLAN.md`
- `Case-L:planning/RESTORE_SAFEPOINT_REPAIR_PLAN.md`
- `Case-L:planning/REGISTRY_REPAIR_PLAN.md`

Approved decision binding is exact:

- Bundle A: `PD-L-01` through `PD-L-06`.
- Bundle B: `SEG-D-001` through `SEG-D-023`; `SEG-D-024` through `SEG-D-029` are canon-forced repair/acceptance rules.
- Bundle C: `PD-L005-01` through `PD-L005-07`, `PD-L010-01` through `PD-L010-03`, `PD-L015-01` through `PD-L015-05`, `PD-L033-01` through `PD-L033-03`, and `PD-SCHEMA-01`.
- Bundle D: `L012-C1` through `L012-C4`, `L014-C1` through `L014-C4`, `L018-C1` through `L018-C3`, and `L011-C1` through `L011-C3`.
- Bundle E: `EVT-01` through `EVT-07`.
- Bundle F: `PD-RSP-01` through `PD-RSP-09`.

If a planning proposal conflicts with the approved Decision Register, the approved Decision Register wins. In particular, `PD-SCHEMA-01` requires the structured retention registry successor `pm.storage_value_registry.v2` / `2.0.0`; earlier proposal text suggesting a `1.1.0` registry document is source-lineage only.

Authority is deliberately split:

1. `Plans/Contracts_V0.md` and `Plans/event_record.schema.json` own the shared EventRecord envelope and closed cross-surface enums.
2. This document owns physical persistence, store admission, migration, backup/restore, seglog durability/recovery, retention/compaction, root/lock/I/O, key namespaces, and storage aftermath.
3. `Plans/storage_value_registry.schema.json` and `Plans/storage_value_registry.json` own machine-readable family rows, value schemas, recovery dispositions, and retention-policy materialization; this prose does not duplicate their complete schemas.
4. `Plans/FileSafe.md` owns worktree restore mechanics/equality; `Plans/WorktreeGitImprovement.md` owns baseline worktree effects; `Plans/assistant-chat-design.md` owns conversation restore-point lifecycle. Storage owns their durable keys, refs, journals, and retention only.
5. Consumer docs present or invoke owner outcomes and MUST NOT define peer storage algorithms, alternate state enums, alternate key namespaces, or weaker failure behavior.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/event_record.schema.json, ContractName:Plans/storage_value_registry.schema.json, ContractName:Plans/storage_value_registry.json, ContractName:Plans/FileSafe.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/assistant-chat-design.md, PolicyRule:Decision_Policy.md§2

### Case L-1. Compatibility admission, migration, canonical redb, and backup/restore

#### Store-version admission and downgrade

Before directory initialization over an existing root, writer/projector start, migration, compatibility rewrite, or ordinary read open, read only the minimum version metadata and compare:

- redb store integer `schema_version` against the supported graph range;
- seglog frame/header version and `segment_generation` against the supported reader set;
- every encountered EventRecord `{schema_id, schema_version}` against registered readers/upgraders.

Closed `storage_open_state` values are:

`checking | compatible | migrating | recovering | blocked_newer_store | blocked_unsupported_old_store | blocked_integrity | blocked_recovery_failed | ready`

Any version above the relevant ceiling enters `blocked_newer_store`, leaves the entire target root byte-for-byte unchanged, and starts no store, projector, normal writer, janitor, or migration. A projector that encounters a future EventRecord halts before it, sets `projection_health = unavailable`, reason `unsupported_schema_version`, and preserves `last_supported_sequence_id`. It never skips or quarantines an otherwise valid future record.

Metadata-only compatibility diagnostics may show writer/supported versions without opening the store as live `/read-only` viewer. Allowed actions are update/check, choose a verified compatible backup, diagnostics, and quit; `try_anyway` does not exist. In-place/downward migration is unsupported. Downgrade means offline whole-boundary restore of a backup supported by the running app. Writes after that backup boundary are explicitly disclosed as the rollback loss window.

The blocked-newer-store startup surface displays: `This data was written by Puppet Master {writer_version}. This version supports storage through {max_supported_version}. Update Puppet Master or restore a compatible backup. Your data was not changed.` Its stable action intents are `check_for_update | choose_compatible_backup | open_diagnostics | quit`; it exposes no force-open, live-viewer, or mutation path.

SourceRef: `PD-L-04`, `PD-L-05`, `EVT-07`, `CL-L-001`, `Case-L:L-001`

#### Migration coordinator and state machine

`StorageMigrationCoordinator` is the only migration actor. It holds the aggregate canonical-store lock and maintenance lease and persists a same-root, atomic, file-and-parent-synchronized journal before backup or mutation.

Closed phases are:

`preflight | backup_in_progress | backup_verified | applying | pre_stamp_verified | stamp_committed | post_stamp_verifying | committed | restore_required | restoring | rolled_back | blocked`

Required order and aftermath:

1. Preflight source/target versions, registered graph edge, step bounds, backup capacity, root identity, lock, and required free bytes.
2. Produce and verify the shared-boundary pre-migration backup.
3. Persist `backup_verified` before the first migration step.
4. Apply stable, idempotent step IDs; each redb step is its own durable transaction and is journaled only after commit.
5. Run pre-stamp verification over every affected row/schema/key/alias/ref/checkpoint, not a sample.
6. Commit the store-level version stamp last. Store integer version chooses the migration graph; exact per-family semantic transitions validate its edge.
7. Close/reopen without product writers, run post-stamp verification, persist and read back the terminal migration receipt, then mark `committed`.

Mixed store/family versions are legal only under the matching nonterminal journal while the exclusive lock is held. Mixed versions without that journal are `half_migrated_detected` and block. Restart before `backup_verified` discards only incomplete backup staging and returns to preflight. Restart from `backup_verified` through `pre_stamp_verified` restores the verified backup before ordinary open. Restart after `stamp_committed` re-verifies and commits or restores. One automatic restore attempt is permitted; failure enters `blocked` and never loops or ordinary-opens.

`verified` requires backup manifest/schema/hash/size closure, exact step coverage/order, every affected value validating against the target family schema, alias disposition, store/family target agreement, readable retained seglog/EventRecord generations, checkpoint/index bounds, root/boundary identity agreement, read-only reopen, and migration-receipt round trip. The backup stays protected until post-stamp verification, receipt round trip, and a later compatible verified snapshot.

SourceRef: `PD-L-02`, `PD-L-03`, `CL-L-002`, `CL-L-003`, `CL-L-004`, `Case-L:L-002`

#### Canonical redb recovery and first-run proof

Registry authority classes distinguish `canonical_non_rebuildable`, `canonical_dual_homed`, `derived_rebuildable`, and compatibility/deferred state. Only a materialized derived family may rebuild from its registered retained source. Canonical non-rebuildable redb state remains canonical in redb and uses `restore_from_mandatory_backup`; it MUST NOT be described as a rebuildable projection.

A stable, out-of-root bootstrap binding and in-root `storage_instance_id`/root manifest are continuity evidence. Genuine first run requires all of these to be absent: binding/identity, redb file, retained seglog, migration/restore/maintenance journal, and backup manifest. Existing continuity evidence plus missing redb meta or `schema_version` is `corrupt_or_incomplete_store`; it never initializes or silently wipes.

Verified recovery-snapshot service level:

- verified baseline after genuine initial store creation and before mutation-capable startup;
- snapshot within five minutes after the first dirty canonical mutation;
- at least once per dirty 24-hour window;
- clean-shutdown snapshot when dirty;
- retain the three newest rolling snapshots plus protected migration/restore/hold refs.

If a required baseline/due snapshot cannot be verified, close mutation admission and enter viewer/recovery or blocked posture; diagnostics remain available. Disclose last verified boundary, affected family IDs, and maximum known loss window. Do not silently waive the requirement.

SourceRef: `PD-L-01`, `PD-L-02`, `PD-L-03`, `L018-C1`, `CL-L-005`, `CL-L-006`, `Case-L:L-003`

#### Shared-boundary backup and offline restore

Backup refs are path-independent `backup:{backup_id}`. A completed backup has closed manifest authority containing relative files, SHA-256 and size, store/app versions, root identity, backup kind, and one durable seglog boundary `{segment_generation, segment_name, byte_offset, sequence_id}`. Backup kinds are `baseline | rolling | clean_shutdown | pre_migration | pre_restore | manual`.

Backup capture holds the writer only for a brief capture barrier (at most 250 ms at p99) that crosses the seglog durable barrier and records one consistent point across the stores (seglog sequence, redb read snapshots, payload references), then releases. Sealed segments and payload packs, which are immutable, copy in the background and incrementally into same-filesystem staging while PM keeps running; redb copies from a read snapshot; derived families are not backed up. No writer lock is held and canonical handles stay open while copying. The manifest is still written and verified last, files and directories are synchronized, and the backup is atomically promoted. Tantivy and other derived stores rebuild after restore. Amended 2026-10-31 (DL-270, BRS-031): the old sequence that paused canonical mutations and closed canonical handles for the whole copy no longer applies. One backup-status record, read by every surface that shows backup state, shows the newest backup at Structure verified or higher with its verification level, and what a restore from it would lose; a newer backup that has not verified is shown beside it, never instead of it.

Restore selection occurs in the startup recovery shell; `StorageRecoveryCoordinator` executes offline with canonical stores closed:

1. verify manifest/root/hash/size/version ceilings before live mutation;
2. refuse a newer backup; an older supported backup may migrate forward in staging;
3. capture verified `pre_restore` state when readable, otherwise quarantine exact current bytes;
4. materialize/verify staging and persist the restore journal before promotion;
5. quarantine current files, promote staged files through same-filesystem atomic operations, and journal every promotion;
6. after interruption, complete only a verified staging set or restore verified quarantine; never ordinary-open mixed stores;
7. rebuild disposable projections and verify the restored boundary before terminal success.

Closed `data_loss_risk.class` is `none | post_backup_writes_will_be_lost | unknown_due_corruption`. Non-`none` requires explicit confirmation and boundary/family disclosure. JSON/JSONL export is not an importable MVP backup.

SourceRef: `PD-L-05`, `PD-L-06`, `CL-L-007`, `CL-L-008`, `Case-L:L-016`

#### Alias lifecycle, migration history, and preflight

App major N MUST register a migration edge from supported N-1. N-2 needs an explicit edge or blocks as unsupported old state. Aliases are migration-reader inputs only: copy-forward to the canonical key, validate semantic equality, stop new alias writes, remove the live residual only after pre-stamp verification, and preserve prior bytes in the protected backup. Rerun yields the same canonical value and no duplicate receipt.

The machine registry must materialize one migration-receipt family produced by `StorageMigrationCoordinator`; release validation consumes it rather than defining a peer receipt. Completed history carries store and family transitions, preflight, backup ref, steps, verification, rollback, data-loss risk, terminal status, app/journal refs, and timestamps. Failed/nonterminal attempts remain discoverable through external journal evidence.

Each step declares `max_extra_bytes`. Preflight requires:

`required_free_bytes = backup_bytes + staging_bytes + max(268435456, ceil(0.10 * (backup_bytes + staging_bytes)))`

`MigrationPreflightResult` is owned by `Plans/storage_recovery_contracts.schema.json#/$defs/migration_preflight_result` and has exactly the required fields `outcome`, `reason_code`, `filesystem_ref`, `free_bytes`, `required_free_bytes`, `backup_bytes`, `staging_bytes`, `reserve_bytes`, and `checked_at_utc`. `filesystem_ref` is a non-secret stable identity, never an absolute path. `reserve_bytes` MUST equal `max(268435456, ceil(0.10 * (backup_bytes + staging_bytes)))`, and `required_free_bytes` MUST equal `backup_bytes + staging_bytes + reserve_bytes`. The sidecar's mandatory `x-puppet-master-assertions` vocabulary enforces those relations; an implementation or validation path that cannot enforce it fails preflight and MUST NOT treat structural Draft 2020-12 validation alone as `ready`.

The approved result vocabulary is exact: `outcome = ready | blocked`, with required-present `reason_code = null | blocked_insufficient_space`. `ready` requires `reason_code = null` and `free_bytes >= required_free_bytes`. `blocked` requires `reason_code = blocked_insufficient_space` and `free_bytes < required_free_bytes`. No other outcome/reason pairing exists. Inability to measure every required input or construct a conforming result blocks outside the result contract rather than fabricating a schema-valid value. A blocked preflight starts no backup, writes no migration journal beyond any already-created no-mutation admission evidence, and mutates no canonical store.

`MigrationProgressSnapshot` is owned by `Plans/storage_recovery_contracts.schema.json#/$defs/migration_progress_snapshot` and is derived only from the matching durable migration journal. Its phase is exactly one of the twelve coordinator phases above. `completed_steps` and `total_steps` are non-negative with `completed_steps <= total_steps`. `bytes_done` and `bytes_total` are either both absent or both present and non-negative with `bytes_done <= bytes_total`; they are present only when the journal has a measurable byte boundary. Percentage and ETA fields are forbidden. `cancellable=true` exists only during `preflight`; every later phase requires false. Cancellation during preflight produces no migration receipt. From `backup_in_progress` onward, interruption is recovered from the journal and cannot become a force-cancel or try-anyway path.

Terminal receipt linkage is exact. `committed` and `rolled_back` require `terminal_receipt_ref` to the one storage-registry `pm.storage_value.migration_receipt.v1` value. `blocked` after a `ready` preflight requires that same receipt authority; `blocked` caused by the no-mutation `blocked_insufficient_space` preflight has no terminal migration receipt and carries only its preflight result. Every nonterminal phase forbids `terminal_receipt_ref`. The snapshot is never a receipt, and neither this sidecar nor Contracts creates a peer migration receipt.

From `backup_in_progress` through every nonterminal post-preflight phase, the visible interruption copy is: `Keep Puppet Master open. If interrupted, recovery will resume on the next launch.` Force-cancel and try-anyway are absent after preflight. A blocked migration/restore offers only the state-valid subset of retry recovery, update, compatible-backup selection, metadata diagnostics, and quit.

ContractRef: ContractName:Plans/storage_recovery_contracts.schema.json#/$defs/migration_preflight_result, ContractName:Plans/storage_recovery_contracts.schema.json#/$defs/migration_progress_snapshot, ContractName:Plans/Contracts_V0.md#storage-compatibility-and-migration-status-envelope, ContractName:Plans/storage_value_registry.json#/families/migration_receipt/value_schema

#### MVP verification, repair, and salvage invocation boundary

The approved MVP exposes read-only metadata diagnostics plus the startup recovery shell operations above. It does not expose a generic user- or support-invocable live verify/repair/salvage command, a Doctor mutation mode, an in-place store editor, or a bypass token. `Retry storage` and retry-recovery actions re-run closed admission/verification gates; they do not repair bytes. Backup restore remains offline and journaled. Internal migration, restore, compaction, quarantine, and any future salvage algorithm remain coordinator-owned maintenance operations under the aggregate lock and maintenance lease. Adding a generic repair/salvage command is a new product decision requiring Contracts/command/wiring/security ownership; consumers MUST NOT invent one from diagnostics wording. Amended 2026-10-31 (DL-270): `pm db dump`, `pm inspect`, `pm tail` and `pm export` (SP-339) are read-only command-line reads, not User Commands, and mint no `cmd.*` id; the in-app record inspector opens through the existing `cmd.storage.open_value`. The reclaim action in storage health is the existing owner-routed `cmd.storage.compaction.request` under the maintenance lease (SP-340). None of these is repair or salvage, so this boundary stands.

SourceRef: `PD-L-04`, `PD-L-05`, `PD-L-06`, `CL-L-009`, `CL-L-010`, `CL-L-011`, `Case-L:L-025`, `Case-L:L-031`, `Case-L:L-032`

### Case L-2. SeglogFrameV2, acknowledgement, corruption, and crash convergence

#### Frame generation and validation

This exact byte profile is the new technical definition under DL-045 for the first `SeglogFrameV2` writer. It closes the wire layout and canonical codec definition. Native codec, file I/O, synchronization, locks, schema/registry dispatch, authenticated survivor ownership, and recovery execution remain separately required and NOT_RUN by the bounded byte validation. The profile does not adopt `storage.integrity_detected`, issue an `AppendReceipt`, or prove a current-source or recovery barrier.

The prefix is exactly 48 bytes, packed without host alignment. Offsets are zero-based from frame start; all prefix integers are unsigned little-endian. Explicit field reads/writes are required; a native struct cast is not the format.

| Offset | Width in bytes | Field | First-profile rule |
|---:|---:|---|---|
| 0 | 8 | `magic` | `50 4d 53 45 47 52 32 00` (`PMSEGR2\0`) |
| 8 | 1 | `frame_version` | `2` |
| 9 | 2 | `header_length` | Encoded header bytes; at most `4096` before semantic validation |
| 11 | 4 | `payload_length` | Stored full EventRecord bytes; at most `16777216` before semantic validation |
| 15 | 1 | `flags` | `0` for an EventRecord frame. Amended 2026-10-31 (DL-270): bit 1 (`0x02`) marks the group commit control frame (SP-347); bit 0 (`0x01`) is reserved for the write-time compression descriptor at +44 (SP-346) and stays `unsupported_flags` until a later decision admits it; other bits are unsupported. Sealed segments are compressed as whole blocks in a container, so their frames keep these flags. |
| 16 | 8 | `segment_generation` | Exact uint64 matching selected segment authority |
| 24 | 8 | `sequence_id` | Exact uint64, strictly greater than the prior verified sequence when present. Amended 2026-11-01 (DL-270): a commit control frame (flags bit 1) carries exactly the sequence of the frame before it (SP-347). |
| 32 | 4 | `header_crc32` | CRC of exact stored header bytes |
| 36 | 4 | `payload_crc32` | CRC of exact stored payload bytes |
| 40 | 4 | `prefix_crc32` | CRC of all 48 prefix bytes with bytes 40 through 43 zeroed |
| 44 | 4 | `reserved` | `0`. Amended 2026-10-31 (DL-270): when flags bit 0 is admitted, +44 is `payload_codec`, +45 is `0` and +46 to +47 is `dictionary_id` (SP-346); with bit 0 clear all four bytes stay `0`. |

Sequence zero is representable; absence of a prior verified record is separate state and MUST NOT be represented by a fabricated sequence-zero cursor. Generation and sequence MUST NOT narrow to u32, signed i64, or binary64. Length admission uses checked remaining-file bounds. Frame end is `start + 48 + header_length + payload_length` only after those bounds pass.

The header is one canonical MessagePack array with exactly eight elements, beginning with bytes `98 01`:

`[1, event_id, event_type, schema_id, schema_version, payload_schema_id, scope_kind, project_id]`

Element zero is header version `1`; elements one through six are nonempty UTF-8 strings; element seven is required-present null or a nonempty UTF-8 project ID. Current schema/version are `pm.event.v0` / `2.0.0`. Current `scope_kind` is `application | project`; complete EventRecord validation enforces application-null and project-nonempty project identity. Every duplicated field MUST equal its envelope field exactly, and prefix sequence MUST equal the envelope integer exactly. Segment generation is metadata, not an added EventRecord field. This header has no source/observed/persisted timestamp duplicates; those required values remain in the full envelope.

The payload is one canonical MessagePack map of the complete closed EventRecord `2.0.0`, including every required-present null, not merely the event-specific `payload`, the header tuple, JSON text, or a digest. Existing payload and `payload_ref` semantics remain producer/schema-owned; the codec does not spill values automatically or invent an overflow envelope. Over-cap representations refuse before append for the existing producer/storage owner to handle.

##### Canonical MessagePack representation

MessagePack multi-byte integer, length, and float encodings are big-endian independently of the little-endian prefix. Objects have only string keys, recursively sorted by exact UTF-8 bytes without Unicode normalization. Arrays preserve order. Reject duplicate or unordered map keys, invalid UTF-8, non-string keys, binary/extension/timestamp tags, and trailing values. Strings and container lengths use the shortest encoding. Null and booleans retain type; a boolean is never an integer. Integers use fixint or the smallest unsigned/negative-signed representation appropriate to the value; a nonnegative value with a signed integer tag is noncanonical. Integer conversion never passes through binary64.

Finite floats retain float type even when integral. Encode float32 only when the exact binary64 input is representable with identical value and zero sign; otherwise encode float64. Preserve negative zero. Reject NaN/infinity and nonminimal float64 encodings of exact float32 values. These rules cover recursively nested JSON-shaped values, not only a selected fixture's payload.

The representation supports MessagePack integers from `-2^63` through `2^64-1`. An input integer outside that range or an unsupported exact decimal is an admission/representation refusal before encoding, never rounded/coerced, never a new owner-schema numeric limit, and never evidence that an otherwise valid owner source is corrupt. There is no numeric extension tag or implicit migration. This profile leaves all producer-semantic, legacy, receipt, and SP-278 digest recipes unchanged.

The parser is iterative and introduces no schema nesting limit. Declared counts cannot allocate beyond actual remaining input merely because a count claims that size; transport blocks retain the header/payload caps. Resource exhaustion returns `ResourceUnavailable` and stops admission, never `Corrupt` or a resynchronization hole. Native resource budgeting remains a separate implementation requirement.

##### Exact checksums and admission order

CRC32/ISO-HDLC uses width `32`, polynomial `0x04c11db7`, initial value `0xffffffff`, reflected input/output, and xorout `0xffffffff`; the reflected bit-loop polynomial is `0xedb88320`. ASCII `123456789` yields `0xcbf43926`. CRC fields themselves are little-endian. Header and payload checksums cover their exact stored bytes without an added length prefix, domain string, seed continuation, or decode/re-encode. Prefix CRC covers all 48 raw prefix bytes, including the other CRC values and reserved zeros, with only its own four bytes zeroed.

Validation order is mandatory:

1. Check magic.
2. Require all 48 prefix bytes and validate prefix CRC before trusting lengths.
3. Admit frame version, require reserved zero, and admit `flags=0`; unsupported frame or flags stops compatibility admission. Amended 2026-10-31 (DL-270): flags admits `0` and bit 1 (`0x02`), the group commit control frame, whose header must be the control header or the frame is `control_header_mismatch` (SP-347); bit 0 (`0x01`) reserves the write-time compression descriptor at +44 and stays `unsupported_flags` until a later decision admits it (SP-346). Sealed segments are compressed as whole blocks in a sealed container, so the frames they hold are unchanged.
4. Enforce header/payload caps and checked remaining-file bounds.
5. Match selected segment generation and strict sequence progression. Amended 2026-11-01 (DL-270), SP-347: progression is strictly increasing between EventRecord frames; a control frame's sequence equals the sequence of the frame before it, and a control frame that is first in a segment or follows another control frame is corrupt. Resynchronization applies the same rule.
6. Validate header CRC, canonical MessagePack, header-version dispatch, and tuple arity/types.
7. Validate payload CRC over exact stored bytes.
8. Apply decompression bounds; the first profile's transform is identity. Nonzero flags are never guessed as LZ4 or treated as uncompressed. Amended 2026-11-01 (DL-270, SP-346): no frame transform is admitted, so the transform stays identity and a frame with flags bit 0 has already stopped at step 3 as `unsupported_flags`; a sealed segment is compressed as whole blocks in its container, which decodes to the original frame bytes before this order runs.
9. Decode the complete canonical MessagePack EventRecord; dispatch exact envelope and payload readers and enforce complete schema, scope, and family admission. Amended 2026-11-01 (DL-270), SP-347: a control frame's header must be the control header and its payload decodes as the closed commit payload instead; it is never dispatched as an EventRecord, and replay skips it.
10. Cross-check every duplicate header/envelope identity and prefix sequence; reject duplicate persisted event identity against the authenticated prior survivor set. Amended 2026-11-01 (DL-270), SP-347: a control frame's event_id is exactly `seglog_commit:<segment_generation>:<sequence_id>` of its own prefix, and its members are exactly the EventRecord frames between the previous valid commit frame, or the end of a proven hole when that is later, and itself, in order. Frames before a hole whose own commit frame is damaged are issued by no later commit frame, and the damage is loss at or below the watermark; a complete group after the hole validates on its own.

Missing required schema identity/version is malformed, not a future-version escape. Unsupported registered versions, unknown family mapping, and unavailable validation authority halt admission as `Unsupported` or `ResourceUnavailable`, not corruption. Semantic, no-secret, registry, scope-policy, and idempotency admission remain mandatory owner obligations. A caller-supplied validator, generation, previous sequence, or seen-ID set does not prove native custody of that authority.

##### Recovery and compatibility limits

A pure decoder changes no cursor, checkpoint, file, row, owner state, or watermark. A loss scan MUST first prove corruption at the failed offset; a valid frame cannot be designated loss. Trust a current-profile frame length only after prefix CRC, version/flags/reserved, caps/file bounds, and generation/sequence checks. Amended 2026-11-01 (DL-270, SP-347): the sequence check admits a control frame carrying exactly the prior frame's sequence, as in step 5, so a scan after a hole re-admits commit frames. It yields a one-frame hole only when the computed next boundary passes every validation check. Otherwise scan bytewise to the first fully validated candidate or return the exact range to EOF. Corrupt magic lookalikes and incomplete candidates are not survivors. An unsupported frame/header/envelope/family or resource failure halts scanning without cursor advancement; it cannot be skipped to reach later supported data.

The first-profile reader set is frame `2`, header `1`, EventRecord `2.0.0`, and explicitly registered current payload readers. Future frame/header/flags/compression support requires explicit version/profile admission. Old/new storage incompatibility follows Case L-1 registered version metadata, never lexical semantic-version comparison or try-anyway. Generation-1 compatibility readers, including their supported `none | lz4` payload compression, remain separate; a first native writer never emits generation 1 or mixes it into a V2 segment. Normal append still refuses `projector_replay_only`.

Byte loss ranges do not decide acknowledged-data loss, active/closed status, truncation permission, survivor mutation admission, or receipt custody. The manifest, watermark, journal, lease, backup, projection, and SP-286/CV-339 receipt owners retain those decisions. Existing loss disposition and physical durability requirements below apply without relaxation. Wire validation alone grants no integrity producer admission or depth/readiness result.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/event_record.schema.json, ContractName:Plans/Decision_Log.md#DL-045


Loss disposition is closed:

| Condition | Physical action | Aftermath |
|---|---|---|
| Invalid active EOF wholly after durable watermark | journaled truncate after adopting valid unacknowledged frames | clean recovery summary; no acknowledged-loss claim |
| Proven one-frame or bounded resync hole | active file seals degraded; closed file unchanged | disclosed hole; rebuild projections from survivors |
| No later valid candidate | truncate only if wholly unacknowledged tail; otherwise preserve/seal | remainder unavailable; mutation blocked |
| Any possible loss at/below durable watermark | never clean or silently accepted | global integrity block until verified backup restore or separately governed future loss acceptance |

Amended 2026-10-31 (DL-270, SP-336, SP-347): the durable watermark is the end of the last valid commit frame. Groups past the manifest's latest publication that end in a valid commit frame are issued, and adopting them rebuilds their missing custody rows from that frame; member frames after the last valid commit frame are an unacknowledged tail, truncated with any invalid EOF and never adopted as a new group. On macOS, ordinary groups missing after a power loss within their durability class are not loss at or below the watermark (SP-336).

SourceRef: `SEG-D-001` through `SEG-D-005`, `Case-L:L-004`

#### Manifest, append acknowledgement, and sequence authority

`storage/seglog/manifest.v1.msgpack` is disk-first publication/recovery control metadata, never a second EventRecord source. It records manifest/recovery generation, segment inventory/hashes/ranges/states, a last checkpoint of the active durable commit watermark/group digest, sequence lease/high-water mark, excluded ranges, retired inputs, and survivor-prefix digest. Amended 2026-10-31 (DL-270, SP-336): the current durable commit watermark and group digest live in the segment's own frames, and recovery validates frames forward from the last manifest checkpoint. The manifest is written and synced only at segment creation, rotation and other structural changes, not once per group.

Append success, as amended 2026-10-31 (DL-270, SP-336): an ordinary commit group succeeds after one data sync of its complete segment bytes (`F_BARRIERFSYNC` on macOS), with the durable watermark carried in the segment's own frames. Barrier-class events (approvals, safe points, receipts the UI waits on) get a full flush: `F_FULLFSYNC`, `FlushFileBuffers` or `fdatasync`. Atomic manifest promotion and parent-directory synchronization apply at creation, rotation and other structural changes, not per group. The earlier rule of two barriers per append (segment `sync_all`, then manifest watermark promotion plus parent-directory synchronization) is retired.

After this durability barrier, SP-286 additionally requires durable first-receipt custody before append may resolve with a synced `AppendReceipt`; since DL-270 that custody is the group's durable commit frame, and the custody rows follow without a sync of their own (SP-336, SP-347). `persisted_at_utc` is assigned at commit-group seal and becomes persistence evidence only with that receipt. Ordinary group commit seals on the first of 10 ms, 64 records, or 1 MiB. `durability_class = barrier` forces immediate commit for safe points, runtime checkpoints, approvals, mutation-authorizing receipts/outboxes, and storage recovery events. No mutation or external side effect may continue without the synced prerequisite receipt.

Sequence ranges are durably leased in blocks of 4,096 before issuance; unused IDs after crash are abandoned, never reused. Gaps are legal only with closed reason `allocator_lease_abandoned | corruption_loss | retention_compaction`.

Every file create/rename/unlink/promotion synchronizes the file and destination parent directory; canonical operations fail closed when platform-equivalent directory-entry durability cannot be established.

SourceRef: `SEG-D-006` through `SEG-D-011`, `Case-L:L-007`, `Case-L:L-029`

#### Survivor checkpoints and projection aftermath

Seglog-derived checkpoints contain `manifest_generation`, `recovery_epoch`, segment cursor, `last_sequence_id`, `last_event_id`, `survivor_prefix_sha256`, and projector schema version. Timestamp is observation metadata only. Compaction remaps by semantic sequence/event only when the survivor digest matches; otherwise invalidate/rebuild.

Loss impact uses verified frame metadata first, then neighboring sequences/filename range/watermark/lease, then advisory index rows cross-checked by hashes/identity. It records exact/bounded/unknown precision without promoting projections to authority. A projector that may have consumed excluded bytes discards affected derived state and rebuilds from the nearest matching survivor checkpoint or the first retained event. Freshness may become `current` relative to the survivor set, but health remains `degraded` with gap/recovery provenance.

Unknown or mutation-authorizing loss blocks mutation-capable runtime. Read-only History/Ledger/evidence inspection may continue. Persistent disclosure distinguishes unacknowledged tail, one record, bounded range, and unknown remainder; it never says repaired when canonical bytes were lost.

SourceRef: `SEG-D-012` through `SEG-D-016`, `Case-L:L-013`, `Case-L:L-028`

#### Crash-idempotent maintenance

Every destructive/namespace-changing recovery persists a same-directory intent with deterministic recovery ID, target preimage hash/length, exact postcondition, and manifest precondition before mutation. Restart applies from the precondition, continues from the exact postcondition, or fails closed on a third state. Semantic recovery events dedupe by deterministic ID.

Rotation seals pending groups, persists intent, closes/renames the old active, creates `.opening`, promotes one new active, publishes the manifest, and removes the intent. Startup resolves zero/two-active states from intent+manifest+ranges; ambiguity fails closed, never by mtime. Amended 2026-10-31 (DL-270): before any manifest publication the segments it covers are fully flushed and a synced redb commit makes the custody rows of their groups durable, so recovery never needs a commit frame from before the manifest's latest publication (SP-336, SP-347).

Tail truncation records target length and prefix/tail hashes, truncates only matching preimage, synchronizes file, publishes watermark/recovery epoch, and dedupes the barrier recovery event. Active midstream corruption seals degraded; closed corruption never changes bytes.

Boot recovery completes seglog recovery before redb projectors or mutation admission. Janitor removes only intent-governed/unreferenced artifacts and emits one summary per deterministic recovery set.

SourceRef: `SEG-D-017` through `SEG-D-023`, `Case-L:L-019`

### Case L-3. Retention, holds, compaction, deletion, and quarantine

#### Retention authority and defaults

Every materialized family/event registration carries an exact structured `retention_policy_ref`; prefix, filename, key name, and mtime MUST NOT infer destructive policy. Unknown policy defaults to indefinite/no-count-eviction and is `materially_incomplete`.

Minimum event-class defaults:

| Class | Window/cardinality | Expiry behavior |
|---|---|---|
| Approval, receipt, audit authority, deletion tombstone, source lineage | indefinite; no count eviction | storage pressure fails closed |
| Non-authority security diagnostics and migration/recovery operational history | 2,555 days; 2,000,000/project | expired unheld rows only; otherwise fail closed |
| Runtime/run/node/attempt | 365 days after run completion; 1,000,000/run and 5,000,000/project | successor compaction |
| Chat content | indefinite while thread exists; 250,000/thread | roll linked successor; never evict content silently |
| Detailed usage records (`usage.event`; amended 2026-10-31, DL-270) | the `ai.usage.usage-retention` window (90 days by default); no count eviction | compact expired unheld rows from the event log and the Parquet archive; daily usage totals per account, provider and model are kept forever (SP-341, UF-108) |
| Ordinary telemetry (not usage) | 90 days from first successful restart-surviving save; 2,000,000/project | expired unheld rows only; otherwise fail closed; retries/reprocessing/recovery never reset the clock (DL-401, DL-415: `RP-TELEMETRY-90D@1.0.0`) |
| `seglog.event_appended` | 7 days; 500,000/instance | compact expired unheld rows |
| Coordination | 180 days after run completion; 1,000,000/project | compact expired unheld rows |
| Released safe points | 90 days after last hold release; 64/run and 2,048/project | oldest eligible only; retained hash summary 365 days after its first durable publication (DL-069) |

The retained SafePoint hash summary's anchor is the instant of its first successful durable publication (DL-069): preparation, retries, recovery and re-observation never start or reset it, and existing holds and dependencies still override age eligibility. The 90-day full-SafePoint minimum is unchanged.

The 19 `runtime_artifact.*` event histories named in DL-075 are assigned `RP-AUTHORITY-INDEFINITE` for the time their full contracts are admitted. This is a retention assignment only: it admits no family, defines no binding, and leaves artifact bodies, original receipts, restore points, Usage and source records under their own policies. Text embedded in those events is retained with them; each full contract must make that and any applicable deletion requirement explicit before admission, and retention never grants access to a linked body.

**Chat content policy object and reuse check (DL-084, DL-092).** DL-084 and DL-092 keep their families as long as the chat exists and name `RP-GOAL-THREAD-LIFETIME@1.0.0`, subject to this owner's reuse check under DL-045, which allows reuse only when the object's owner defines the required role, version and scope, and never from a sibling or a descriptive role. The lifetimes match: both keep records while the chat exists and end them when it is deleted, with the same tombstone and purge limits. The role and the count rule do not. The owner text of `RP-GOAL-THREAD-LIFETIME@1.0.0`, "DL-047 lifetime and deletion" under SP-287, defines it as the machine assignment of the Goal content families and applies "no imported 250,000-message Goal-revision cap"; DL-047 decides Goal text only and does not select sibling event admission. Later Goal sections give it to further Goal records (update input content, Stop and binding controls), SP-351 to their application editions, and SP-349 to the application chat's place and folder binding records, one record per thread kept as long as the chat; none of those roles is the Chat content class or carries its count rule. The histories of DL-084 and DL-092 belong to a chat and are shown in its history, so they are chat content, the Chat content class of the table above: PD-L005-02 keeps chat content while its thread exists, caps it at 250,000 per thread and rolls it into a linked successor rather than evicting it. Reusing the Goal object would drop that cap and successor rule from chat history, so the reuse is not justified. The Chat content class is materialized exactly as `RP-CHAT-THREAD-LIFETIME@1.0.0` in `Plans/storage_value_registry.json`: `indefinite`, `explicit_delete` anchor (the chat's deletion), `retain_indefinitely=true`, null TTL, `max_cardinality=250000` with `cardinality_scope=thread`, no byte cap, `roll_successor` overflow, hold eligible and `tombstone_then_compact` expiry. It is the only new policy object DL-092 allows. `RP-GOAL-THREAD-LIFETIME@1.0.0` keeps its families and its values.

The cap and the successor rule are those of PD-L005-02. A thread holds at most 250,000 records under `RP-CHAT-THREAD-LIFETIME@1.0.0`, counted over every family assigned to it in that thread, in the existing count order. At the cap the thread's history continues in a linked successor instead of evicting anything: no record is removed to make room, and the count never deletes content. A successor belongs to the same chat, lasts as long as it and is deleted with it. The count is per thread in an application chat exactly as in a Project chat (DL-292): `cardinality_scope=thread` is the policy's own scope for both, not an application counterpart bucket (SP-349). Deleting the chat follows Thread/project deletion below (PD-L015-04): the content-free tombstone is persisted at once, unheld active copies are purged within 24 hours and deleted backup bytes within 30 days, and a hold delays physical purge but never restores visibility. The successor's physical form is not defined here; it is technical work for the first admission of a family bound to this policy. Besides the families of DL-084 and DL-092, it is assigned here only to the names and records that DL-401 and DL-404 give it below; the Chat rule of DL-401 is this policy object.

The 19 child-run histories named in DL-084, the eight lifecycle families of CV-267 (`subagent.spawned`, `subagent.started`, `subagent.completed`, `subagent.failed`, `subagent.cancelled`, `subagent.timeout`, `subagent.paused`, `subagent.resumed`), the six activity and message families of CV-268 (`subagent.progress`, `subagent.tool_called`, `subagent.tool_completed`, `subagent.message_sent`, `subagent.message_received`, `subagent.output_truncated`) and the five retry, context, model, budget and escalation families of CV-269 (`subagent.retried`, `subagent.context_warning`, `subagent.model_switched`, `subagent.budget_warning`, `subagent.escalated`), are assigned `RP-CHAT-THREAD-LIFETIME@1.0.0` for the time their full contracts are admitted: they are kept as long as their chat exists. This is a retention assignment only: it admits no family, defines no binding, and leaves `runtime_artifact.subagent_lineage` (indefinite under DL-075), subagent task records and other source records under their own policies. The prompt previews, message previews and error text these events carry are kept as long as the chat and deleted with it. A child's history can outlive its parent Run's one-year runtime history, and the task-failure cards of DL-074 keep their details while the chat exists. Each full contract names the chat thread that governs its records, carries the structured `retention_policy_ref` and reconciles its chat-deletion behavior before admission.

The three crew board families of DL-085, `crew.board_message_posted`, `crew.board_message_read` and `crew.board_messages_archived`, are assigned `RP-COORDINATION-180D@1.0.0` for the time their full contracts are admitted: stored board messages are kept with the run's other coordination records, 180 days after the run finishes, with at most 1,000,000 coordination records per Project and the oldest eligible dropped first past that. The board's 24-hour rule is visibility only: a stale message leaves the board, an unresolved blocker stays visible, and leaving the board deletes nothing. This is a retention assignment only: it admits no family, defines no binding and changes no policy. Message subjects and text are kept for that period, inline up to 16 KiB and above that as the SP-337 payload the record references (OSI-299); each full contract carries the structured `retention_policy_ref` and says how that text is protected before admission. In an application chat (DL-292) the same policy applies within SP-351's application bound, one Server counterpart bucket rather than a Project bucket, and SP-351 already gives the application edition of the stored board message, `crew_board_message_application`, this policy. When the three are registered, the coordination storage family `coordination_event_records` will need them in its key shape: the Orchestrator appends board events to the canonical coordination event stream, DL-085 keeps them with that family's records, and an SP-320 keyed value composition holds one member per key shape. Their own admission landings, one family per landing, complete DL-085's binding in the coordination family: each adds its key shape and member as a DL-045 definition with that family's documented search, and binds the run anchor from the board payload's `run_id` as SP-320 does. They also reconcile the row's content rule: today it allows only IDs, refs, hashes, enums, integers, timestamps and CV-353's bounded status and operation text, while board records carry message subjects and text. This assignment does not change that family now.

The three orchestrator diagnostics of DL-086, `phase.force_completed`, `config.validation.failed` and `parser.error`, are assigned `RP-RUNTIME-365D@1.0.0` for the time their full contracts are admitted: each is kept one year after the run it explains finishes, with at most 1,000,000 records per run and 5,000,000 per Project and a successor roll past that, the rule of that run's history. This is a retention assignment only: it admits no family, defines no binding and changes no policy. The raw agent output that `parser.error` carries, at least its first 500 characters, is kept for that year; reconciling the Orchestrator's "first 500 characters" with "All raw output is preserved" stays Orchestrator owner work. Each full contract names the Run whose completion anchors its records and carries the structured `retention_policy_ref` before admission.

The 18 collaborative workflow families of DL-090 and DL-091 are assigned `RP-CHAT-THREAD-LIFETIME@1.0.0` under DL-092 for the time their full contracts are admitted. They are the 17 names of `Plans/Collaborative_Workflows.md` section 13 (`collaboration.created`, `collaboration.started`, `collaboration.paused`, `collaboration.resumed`, `collaboration.cancelled`, `collaboration.completed`, `collaboration.participant_started`, `collaboration.participant_completed`, `collaboration.message_added`, `collaboration.artifact_added`, `collaboration.configuration_changed`, `brainstorm.proposal_added`, `brainstorm.vote_added`, `brainstorm.plan_synthesized`, `review.finding_added`, `review.finding_dispositioned` and `review.artifact_finalized`) and `collaboration.failed`, which DL-091 adds to that section. A collaborative run's recorded events are kept as long as the run's chat exists, the lifetime of its participants' child-run history, in an application chat as in a Project chat (DL-292, which supersedes DL-092 in part and leaves this lifetime unchanged). This is a retention assignment only: it admits no family, defines no binding and covers the recorded events only. DL-092 does not decide the lifetime of the run, participant, transcript message, proposal and finding records; DL-404 does, in the next paragraph. Before its own admission landing, each full contract names the chat that governs its records (the run's definition carries it), carries the structured `retention_policy_ref` and reconciles its chat-deletion behavior; where the event carries proposal or finding text, it also says how that text is protected and deleted.

**Collaborative run records (DL-404).** On 2026-11-04 Jared decided the lifetime that DL-092 left open (DL-404). A Crew, BrainStorm, Review or Chat Room run's own records are kept as long as the run's chat exists, in a Project chat and in an application chat alike, with the same holds and deletion deadlines as chat history: the run record (`CollaborativeRun`), its participant records, its transcript messages (`CollaborationMessage`), BrainStorm proposals (`BrainstormProposal`) and Review findings (`ReviewFinding`). They are assigned `RP-CHAT-THREAD-LIFETIME@1.0.0`, so a run, its transcript and its recorded events last exactly as long as each other and as its participants' child-run history (DL-084, DL-092). Each record counts in the per-thread count of the chat its run belongs to, the chat that the run's definition names. Deleting that chat follows Thread/project deletion below: the records are hidden at once, unheld active copies are purged within 24 hours and backup bytes within 30 days, and a hold delays the purge but never restores visibility. In application scope this replaces SP-351's one-year rule: the application editions `collaboration_run_application`, `collaboration_participant_application` and `collaboration_transcript_application` carry `RP-CHAT-THREAD-LIFETIME` instead of `RP-RUNTIME-365D`, in SP-351's table and in `Plans/storage_value_registry.json`. Their Project counterparts, proposals and findings have no registry family yet; each one's registration carries this policy. Shared artifacts, original receipts and other records kept on their own keep their own policies, and deleting a collaborative card or message never deletes a shared artifact. Collaborative records that DL-404 does not name (votes, question banks, Wonderer passes and leads, Review target packs) are not assigned here. The run settings sheet's "transcript retention" choice has no defined values; the Collaborative Workflows owner fits it inside this lifetime. This is a retention assignment only: it admits no family and defines no binding.

**The 90-day policy object (DL-401, DL-415).** DL-401 approves 90 days, at most 2,000,000 records per Project, removal of expired unheld records only, no early removal to make room, and refusal of new records when the full bucket has no eligible expired member. DL-415 (Card 1.a, option A, 2026-11-05) supplies the clock: start at the record's first successful save that survives a restart. Retrying a save, reprocessing old history and recovering after a restart never restart this clock. Delayed recording therefore leaves a full 90 days after that first durable save, rather than counting from the original event's occurrence. Storage preserves that original retention anchor through retry, replay, recovery and compaction; a later save or recovery timestamp cannot replace it.

`RP-TELEMETRY-90D@1.0.0` is now materialized in `Plans/storage_value_registry.json`: `retention_mode=fixed_ttl`, `anchor_kind=creation` meaning precisely the first successful restart-surviving save above, `retain_indefinitely=false`, `ttl_seconds=7776000`, `source_policy_ref=null`, `max_cardinality=2000000`, `cardinality_scope=project`, no additional cardinality or byte cap, `overflow_action=fail_closed`, `hold_eligible=true`, and `expiry_action=compact`. Expiry is inclusive at the preserved first-durable-save anchor plus 7,776,000 seconds. Legal/investigation holds, active references, recovery anchors and protected backups override expiry. Only expired records free of every protection may be removed; nothing is removed early for space, and a full bucket with no eligible expiry refuses the new record. This is the Ordinary telemetry class, distinct from the older 90-day policies with other counts, eviction rules or release anchors. DL-415 resolves the former pending clock marker for all 13 surviving names below; scope, full-contract completion and admission remain separate requirements.

**Card 1 retention assignments (DL-401).** On 2026-11-04 Jared approved the Recommended rule of every group of his Card 1 retention table, G01 to G29 (DL-401), for the candidate names that survive his Card 2 naming answers (DL-405 to DL-408). Each name below is assigned its policy for the time its full contract is admitted. This is a retention assignment only: it admits no family, registers no name, defines no binding and changes no policy value; each full contract carries the structured `retention_policy_ref`, names the anchor its policy needs and reconciles its deletion behavior before admission. An assignment applies to a name only while the name survives its owner's naming work and decides no naming question. Where a group keeps a person's own actions and edits on lasting Project objects, its records hold names, IDs and references only, never a file, document, persona or memory body; this applies to these names only and changes no earlier answer (DL-075's runtime-artifact histories keep their summaries and titles). For every policy below, legal holds, recovery anchors, the automatic `recent_run` anchor on each Project's latest 25 runs, live references and backups override expiry, and `Advanced > Storage & Retention` may lengthen a history or diagnostic window but never shorten it below these.

Kept indefinitely, `RP-AUTHORITY-INDEFINITE@1.0.0` (Keep), 84 names. Only "Delete Puppet Master project data" removes a Project's records ("Remove project from list" does not); they outlive the file, persona or chat they describe, and under storage pressure new records are refused rather than old ones dropped:
- G01, file and folder actions (12): `file.created`, `file.renamed`, `file.moved`, `file.copied`, `file.deleted`, `file.exported`, `folder.created`, `folder.renamed`, `folder.moved`, `folder.copied`, `folder.deleted` and `folder.exported`. Paths only, never file contents.
- G03, memory note changes (1): `memory.gist_state_changed`. It refers to the note and never copies its text.
- G06, responses to alerts (4): `alert.acknowledged`, `alert.dismissed`, `alert.snoozed` and `alert.rule_muted`.
- G07, personas (6): `persona.created`, `persona.updated`, `persona.deleted`, `persona.selected`, `persona.imported` and `persona.exported`. References only, never the persona's instructions, so a deleted persona leaves only its name and IDs in history.
- G09, Orchestrator concerns (7): `concern.created`, `concern.updated`, `concern.assigned`, `concern.resolved`, `concern.reopened`, `concern.evidence_linked` and `concern.promoted`.
- G10, the five manual browser session events (5): `browser.session.created`, `browser.session.state_changed`, `browser.session.closed`, `browser.session.promoted` and `browser.session.takeover_state_changed`. Metadata only.
- G11, catalog changes (6): `catalog.install.started`, `catalog.install.completed`, `catalog.update.started`, `catalog.update.completed`, `catalog.remove.started` and `catalog.remove.completed`.
- G16, planning-document notes and revisions (9): `bundle.note_created`, `bundle.note_status_changed`, `bundle.annotation_state_changed`, `bundle.revision_requested`, `bundle.revision_started`, `bundle.revision_completed`, `bundle.revision_interrupted`, `bundle.selection_sent_to_chat` and `bundle.selection_forward_blocked`.
- G17, Planning Wizard and requirement questions (5): `wizard.opened`, `wizard.deferred_payload.loaded`, `wizard.blocked`, `wizard.unblocked` and `requirements.clarification_requested`.
- G18, scheduling (14): `scheduled_dispatch.created`, `scheduled_dispatch.updated`, `scheduled_dispatch.cancelled`, `scheduled_dispatch.dispatched`, `scheduled_dispatch.held`, `scheduled_dispatch.failed`, `execution_window.created`, `execution_window.updated`, `execution_window.invalidated`, `runtime.quota_wait_started`, `runtime.quota_resume_consent_changed`, `runtime.quota_resume_attempted`, `runtime.automation_pause_changed` and `assistant_plan.schedule_invalidated`. Message text stays in the schedule record, by reference.
- G19, Named Plans (6): `named_plan.created`, `named_plan.renamed`, `named_plan.archived`, `named_plan.restored`, `named_plan.priority_changed` and `named_plan.child_refs_changed`.
- G21, saved Docker Compose scenarios (4): `docker.compose.scenario.saved`, `docker.compose.scenario.edited`, `docker.compose.scenario.run` and `docker.compose.scenario.deleted`.
- G22, a panel popped out or put back (2): `panel.undocked` and `panel.redocked`.
- G25, Project origin (3): `project.created`, `project.added` and `git.clone.completed`.

Kept seven years, `RP-OPERATIONAL-2555D@1.0.0` (7 years), 34 names: 2,555 days, at most 2,000,000 records in a count bucket, and past that new records are refused, never old ones dropped:
- G02, debug investigations (9): `debug.investigation.started`, `debug.investigation.state_changed`, `debug.investigation.target_bound`, `debug.investigation.context_item_added`, `debug.investigation.context_item_state_changed`, `debug.investigation.instrumentation_state_changed`, `debug.investigation.verification_recorded`, `debug.investigation.exported` and `debug.investigation.imported`. The bounded summaries they carry are kept for that period.
- G04, memory maintenance runs (12): `memory.index.lexical.rebuild.started`, `memory.index.lexical.rebuild.completed`, `memory.index.semantic.rebuild.started`, `memory.index.semantic.rebuild.completed`, `memory.verification_sweep.started`, `memory.verification_sweep.completed`, `memory.dedup_sweep.started`, `memory.dedup_sweep.completed`, `memory.monthly_summary.started`, `memory.monthly_summary.completed`, `memory.prune_archive.started` and `memory.prune_archive.completed`. Counts and outcomes, never memory text.
- G05, GitHub sign-in (5): `auth.github.device_code.issued`, `auth.github.token.polling`, `auth.github.authenticated`, `auth.github.failed` and `auth.github.disconnected`. They belong to no Project and count in the application-wide bucket `app:github_sign_in` (SP-291's application-wide count buckets).
- G08, plugin loading, tools and permission overrides (5): `plugin.loaded`, `plugin.load_failed`, `plugin.tool.registered`, `plugin.tool.collision` and `plugin.permission.override`.
- G14, Doctor's custom headless browser checks (2): `doctor.custom_headless.checked` and `tool.custom_headless.skipped`.
- G28, the plan-decomposition fallback (1): `plan.decomposition_degraded`. It has no run; it is kept as operational history and its terminal-transition anchor is the commit of the fallback result.

Kept one year after the run finishes, `RP-RUNTIME-365D@1.0.0` (Run year), 14 names: at most 1,000,000 per run and 5,000,000 per Project, then a linked successor. Each full contract names the Run whose completion anchors its records:
- G13, live computer-use and browser sessions inside a run (5): `live.session.started`, `live.step.updated`, `live.artifact.created`, `live.session.completed` and `live.session.degraded`.
- G23, tool calls and gate checks (7): `tool.invoked`, `tool.execution_started`, `tool.execution_completed`, `tool.denied`, `gate.evaluation_started`, `gate.passed` and `gate.failed`.
- G28, safe points inside a run (2): `safe_point.created` and `safe_point.restored`. The safe point itself keeps its released-safe-point policy.

Kept as long as the chat exists, `RP-CHAT-THREAD-LIFETIME@1.0.0` (Chat), 26 names: at most 250,000 records per chat, then a linked successor, nothing dropped, and deleted with the chat. Each full contract names the chat thread that governs its records:
- G10, page content shared into a chat (3): `browser.context_captured`, `browser.context_shared` and `browser.context_share_revoked`. Page excerpts are kept with the chat and deleted with it.
- G15, chat thread actions (14): `chat.thread_created`, `chat.thread_archived`, `chat.response_stop_requested`, `chat.thread_worktree_bound`, `chat.thread_worktree_unbound`, `chat.thread_worktree_renamed`, `chat.thread_worktree_create_failed`, `chat.thread_worktree_merged`, `chat.thread_worktree_merge_failed`, `chat.thread_worktree_pr_created`, `chat.thread_worktree_pr_failed`, `chat.thread_worktree_pre_merge_test_started`, `chat.thread_worktree_pre_merge_test_passed` and `chat.thread_worktree_pre_merge_test_failed`. The chat's worktree binding is rebuilt from these records, so they last as long as the chat.
- G20, To-Do list changes (7): `todo.created`, `todo.updated`, `todo.work_bound`, `todo.status_changed`, `todo.dependency_changed`, `todo.reordered` and `todo.removed_from_current_list`. Item text is kept with the chat and deleted with it.
- G27, a subagent's working context shrunk or restored (2): `subagent.context_shrunk` and `subagent.context_rehydrated`.

Kept 90 days from the first successful save that survives a restart, `RP-TELEMETRY-90D@1.0.0` (DL-401, DL-415), 13 names. Retry, reprocessing and recovery never reset the clock. Project records share their existing 2,000,000-per-Project limit; the explicitly assigned no-project subsets use the separate policies below:
- G08, plugin hook records (3): `plugin.hook.invoked`, `plugin.hook.error` and `plugin.hook.blocked`.
- G12, dev server and preview sessions (7): `dev.session.started`, `dev.session.stopping`, `dev.session.stopped`, `dev.session.restarting`, `preview.session.started`, `preview.session.refreshed` and `preview.session.stopped`.
- G26, editor and model-catalog signals (3): `format.applied`, `lsp.server.lifecycle_changed` and `model.catalog_refreshed`.

Kept one year after the worktree is released, `RP-WORKTREE-TOMBSTONE-365D@1.0.0` (Worktree year), 2 names: G24, `worktree.created` and `worktree.deleted`, at most 100,000 per Project with the oldest eligible dropped first. A run-linked record expires only after both the original release plus its TTL and run completion plus its TTL have passed, the `later_of` of this policy; a runless record keeps the single release anchor.

Kept with the Goal's chat, `RP-GOAL-THREAD-LIFETIME@1.0.0`, 1 name: G29, `goal.continuation_evaluated`, under the existing Goal text rule (DL-047) with no count cap. DL-401 selects this object for this name; it is not inferred from the Goal siblings.

**Names given no rule.** Eleven of the table's names leave it under Jared's Card 2 answers and get no rule here, because a retired name is never admitted: `browser.session.navigated` and `browser.session.resized` (G10), which DL-405 retires; the seven memory command events `memory.gist.verification_requested`, `memory.gist.verified`, `memory.gist.verification_failed`, `memory.gist.updated`, `memory.gist.pinned`, `memory.gist.unpinned` and `memory.gist.discarded` (G03), which DL-407 retires once the full contract of `memory.gist_state_changed` covers successful edits, pins, discards and automatic changes; and `settings.updated` and `settings.theme.updated` (G22), which DL-408 retires as superseded by `settings.layer.changed`. DL-408 keeps records already written under the older dedicated DRY-guard spelling readable; this text changes nothing about them. `scheduler.pass` is not among these groups: the plans already class it as one-year runtime history, which DL-401 records as decided.

**Memory maintenance (DL-402, DL-403, DL-475).** G04 histories and internal support machinery retain their existing custody. Monthly summary and prune are archive-only, preserve originals/evidence and exclude pins. Their DL-403/444–447 application/definition/review/recording holds remain: neither automatic nor support execution starts before its approvals are satisfied. Memory has no maintenance buttons or unavailable placeholders, now or after those holds close. No retention job, deletion rule, protected-record policy or native admission is enabled by this UI retirement.


**Records that belong to no Project (DL-401, DL-416 through DL-421).** Card 1.b through 1.g, option A, approve six separate count buckets in this Puppet Master installation (one Storage instance). Each has its own policy entry below and in `Plans/storage_value_registry.json`; its `cardinality_scope=instance` applies only to that policy's expressly named no-project members. These six counts are independent of each other, every Project bucket, and the existing `app:github_sign_in`, `app:storage_operational` and `app:platform_capability` buckets. DL-401's GitHub sign-in allowance is unchanged and widened to no other type. A count key is neither a Project nor a scope/dedupe partition or physical key; records retain their actual application scope, null Project and original identities. Selection requires the exact registered type and actual scope, never a prefix, guessed Project or default bucket; unregistered types remain refused. Project records stay under their existing Project policy and count, never both counts.

For **each** of the six policy entries: at most **2,000,000 retained records together** across its eligible types outside Projects in this installation; no byte cap or extra count limit; only expired records with no legal/investigation hold, active reference, recovery obligation or protected backup may be removed; no early removal to make room. Expiry is inclusive at the original policy anchor plus its TTL. When the bucket is full and no protected-free expired member can free room, refuse the new record (`overflow_action=fail_closed`), without changing the existing feature's availability. No bucket borrows room, evicts protected/unexpired records or consumes another bucket's allowance. Shared counting never combines private memory content or grants access. All six are `fixed_ttl`, `retain_indefinitely=false`, `source_policy_ref=null`, `hold_eligible=true`, `expiry_action=compact`, `additional_cardinality_limits=[]`, `max_bytes=null`, version `1.0.0`; the exact types, clock and TTL are:

- **1.b — Debug investigation history (DL-416):** `RP-DEBUG-APPLICATION-2555D@1.0.0`, count key `app:debug_investigation`, exactly nine types together: `debug.investigation.started`, `debug.investigation.state_changed`, `debug.investigation.target_bound`, `debug.investigation.context_item_added`, `debug.investigation.context_item_state_changed`, `debug.investigation.instrumentation_state_changed`, `debug.investigation.verification_recorded`, `debug.investigation.exported` and `debug.investigation.imported`. Keep **2,555 days / 220,752,000 seconds from the original recorded transition that finishes the operation** (`anchor_kind=terminal_transition`); reprocessing and recovery never restart it. No-project Debug is already available (ACD-508, Availability with No project); its older Project-required payload minimum in Contracts_V0 section 3.5 still requires the Debug owner's technical reconciliation. This count decision does not remove that availability or admit a writer.
- **1.c — Private-chat memory-maintenance history (DL-417):** `RP-MEMORY-MAINTENANCE-APPLICATION-2555D@1.0.0`, count key `app:memory_maintenance`, exactly twelve types together: `memory.index.lexical.rebuild.started`, `memory.index.lexical.rebuild.completed`, `memory.index.semantic.rebuild.started`, `memory.index.semantic.rebuild.completed`, `memory.verification_sweep.started`, `memory.verification_sweep.completed`, `memory.dedup_sweep.started`, `memory.dedup_sweep.completed`, `memory.monthly_summary.started`, `memory.monthly_summary.completed`, `memory.prune_archive.started` and `memory.prune_archive.completed`. Keep **2,555 days / 220,752,000 seconds from the original recorded transition that finishes the operation** (`anchor_kind=terminal_transition`); reprocessing and recovery never restart it. AMS-054 confirms the no-project, thread-private memory corpus. Only maintenance counts and outcomes are retained, never memory text; the shared count neither merges private corpora nor changes maintenance execution gates.
- **1.d — Plugin load, tool and permission history (DL-418):** `RP-PLUGIN-OPERATIONS-APPLICATION-2555D@1.0.0`, count key `app:plugin_operations`, exactly five types together: `plugin.loaded`, `plugin.load_failed`, `plugin.tool.registered`, `plugin.tool.collision` and `plugin.permission.override`. Keep **2,555 days / 220,752,000 seconds from the original recorded transition that finishes the operation** (`anchor_kind=terminal_transition`); reprocessing and recovery never restart it. Plugins_System section 3 and PLUG-071 confirm application PluginContext with `project_root=None`; this assignment does not enable the permission-override candidate to emit.
- **1.e — Plugin-hook history (DL-419, DL-415):** `RP-PLUGIN-HOOK-APPLICATION-90D@1.0.0`, count key `app:plugin_hook`, exactly three types together: `plugin.hook.invoked`, `plugin.hook.error` and `plugin.hook.blocked`. Keep **90 days / 7,776,000 seconds from the first successful save that survives a restart** (`anchor_kind=creation` as defined by DL-415); retries, reprocessing and recovery never restart it. The same explicit application PluginContext confirms hooks without a Project. This bucket is separate from plugin load/tool/permission history.
- **1.f — Model-list refresh history (DL-420, DL-415):** `RP-MODEL-CATALOG-APPLICATION-90D@1.0.0`, count key `app:model_catalog`, exactly `model.catalog_refreshed`. Keep **90 days / 7,776,000 seconds from the first successful save that survives a restart** (`anchor_kind=creation` as defined by DL-415); retries, reprocessing and recovery never restart it. UI_Command_Catalog's `cmd.model.refresh` has optional `project_id`. Neither `format.applied` nor `lsp.server.lifecycle_changed` is included or given an application scope by analogy.
- **1.g — Owner-confirmed preview history (DL-421, DL-415):** `RP-PREVIEW-APPLICATION-90D@1.0.0`, count key `app:preview`, covers **only exact preview types whose owners confirm they can occur outside a Project**. Keep **90 days / 7,776,000 seconds from the first successful save that survives a restart** (`anchor_kind=creation` as defined by DL-415); retries, reprocessing and recovery never restart it. **Confirmed members: none at this revision; the approved policy is materialized with no assigned type.** General application-chat preview availability (ACD-508) is not per-type confirmation. The prepared Section 15 owner contracts at commit `024adc567a2cf4f1c6da898c3951b9110df3b59e` on `plans/ea-w2-section15-newtools-20261104` each explicitly say `Scope: project_only`: `preview.session.started` (SMPFS-315, `Plans/Section15_MVP_Promoted_Features_Spec.md:13651`), `preview.session.refreshed` (SMPFS-316, same path `:13706`) and `preview.session.stopped` (SMPFS-317, same path `:13761`). **Open owner confirmations: all three of those exact types.** No application record of any of them can use this bucket until its own owner supplies the missing scope confirmation and reconciles its contract; no such confirmation is inferred here. The four `dev.session.*` names remain Project-bound under `cmd.dev.start_session`, and are not preview members.

These are retention/count assignments only. Every future full contract must bind its own original anchor, exact type and scope to the appropriate policy before its separate admission; no family is appended, admitted or enabled here.

**Third-sitting retention assignments (DL-453 through DL-464).** On 2026-11-05 Jared answered the third retention sitting with option A on all twelve items (DL-453 through DL-464, recorded on the parallel answers branch). Each name below is assigned its policy for the time its full contract is admitted. This is a retention assignment only: it admits no family, registers no name, defines no family binding and changes no existing policy value; each full contract carries the structured `retention_policy_ref`, names the anchor its policy needs and reconciles its deletion behavior before admission. An assignment applies to a name only while the name survives its owner's naming work and decides no naming question. Every bounded clock below starts as its item states; retrying a save, reprocessing old history, recovering after a restart and restoring a backup never restart it. Project records share the existing Project allowances named below and get no fresh allowance per item. Each bounded application rule below has its own separate 2,000,000-entry allowance in one Puppet Master Server's saved application history, shared by its connected Clients, separate from every other item and every previously approved application allowance; Project-only names gain no outside-Project edition and no record is counted in both allowances. Ordinary deletion of the described file, object or chat never shortens a separate history's window and never keeps linked content alive, while explicit Delete Puppet Master project data, the existing authorized application data-deletion rules and current access still apply. Legal and investigation holds, required recovery and source references, rollback obligations and protected backups override expiry and grant no visibility; the latest-25-runs protection applies where its rule requires it; and `Advanced > Storage & Retention` may lengthen an eligible window but never shorten it below these minima. Original approvals, saved results, prompt text, documents, media and backup generations keep their own lifetimes.

Kept indefinitely, `RP-AUTHORITY-INDEFINITE@1.0.0` (Keep), 47 further names (DL-453). There is no age or count expiry and no new count allowance. The safe history stays inspectable after seven years and after the described object or chat is deleted, subject to current access and explicit Project and application data deletion. Deleting the described file, object or chat does not remove this separate history or preserve the deleted content. For Project records, explicit Delete Puppet Master project data removes them under the existing protection rules; Remove project from list does not. Application records remain subject to their existing authorized data-deletion rules; this assignment adds no application data-delete control. Finite disk budgets still apply: storage pressure refuses new history writes. The already defined safe metadata, identifiers, hashes and references stay in these entries; payload fields and redaction rules do not change. That is 27 Both-scope, 14 Project-only and 6 application-only types; the 33 Both and application-only types keep this permanent rule outside Projects with no new count allowance:
- 1.a, Repository-hosting services (15, Project and application editions): `forge.mirror.connected`, `forge.mirror.detached`, `forge.repository.authority_changed`, `forge.repository.created`, `forge.review.changes_requested`, `forge.review.closed`, `forge.review.created`, `forge.review.marked_ready`, `forge.review.merged`, `forge.review.reopened`, `forge.review.thread.reopened`, `forge.review.thread.replied`, `forge.review.thread.resolved`, `forge.review.updated` and `forge.review.version_created`.
- 1.a, Source Control (9, Project editions only): `source_control.backend.selected`, `source_control.checkpoint.created`, `source_control.checkpoint.restored`, `source_control.repository.bound`, `source_control.repository.unbound`, `source_control.workspace.created`, `source_control.workspace.removed`, `source_control.writer_lease.granted` and `source_control.writer_lease.lost`.
- 1.a, Testing and capture (2, Project and application editions): `testing.capture.bookmarked` and `testing.capture.target_changed`.
- 1.a, Back Seat Driver (2, Project editions only): `bsd.policy_changed` and `bsd.workflow_binding_created`.
- 1.a, Backup (1, application editions only): `backup.destination_changed`.
- 1.a, Remote Access (1, application editions only): `remote_access.route_preference_changed`.
- 1.a, Server (4, application editions only): `server.catalog_changed`, `server.client_revoked`, `server.client_trust_changed` and `server.endpoint_changed`.
- 1.a, Assistant Plans (5, Project and application editions): `assistant_plan.cancelled`, `assistant_plan.created`, `assistant_plan.exported`, `assistant_plan.version_created` and `assistant_plan.wizard_handoff_created`.
- 1.a, External Research (3, Project editions only): `external_research.finding_classified`, `external_research.packet_delivered` and `external_research.topic_started`.
- 1.a, Goals (2, Project and application editions): `goal.paused` and `goal.resumed`.
- 1.a, Notebook (3, Project and application editions): `notebook.checkpoint_committed`, `notebook.entry_committed` and `notebook.entry_superseded`.

Kept 90 days, 33 routine histories (DL-454). Project records share the existing 2,000,000-entry 90-day Project allowance under `RP-TELEMETRY-90D@1.0.0`: 90 days / 7,776,000 seconds from the first successful save that survives a restart (`anchor_kind=creation` as defined by DL-415); retrying a save, reprocessing old history and restoring a backup never restart it. One separate 2,000,000-entry application allowance covers the 29 application-eligible types under the new `RP-ROUTINE-OBSERVATION-APPLICATION-90D@1.0.0` (count key `app:routine_observation`): `fixed_ttl`, `creation` anchor as above, 7,776,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Delete only expired entries with no legal or investigation hold, active reference, recovery obligation or protected backup; never drop unexpired entries to make room; if full with nothing eligible to expire, refuse new history writes. The underlying features keep their existing recording and safety requirements. That is 22 Both-scope, 4 Project-only and 7 application-only types: the 26 Project-eligible types share the Project allowance and the 29 application-eligible types, exactly `forge.api.compatibility_changed`, `forge.connection.capabilities_changed`, `forge.connection.validated`, `forge.mirror.degraded`, `forge.mirror.status_changed`, `forge.mirror.sync_completed`, `forge.mirror.sync_started`, `forge.repository.discovered`, `forge.repository.eligibility_changed`, `forge.webhook.delivery_failed`, `forge.webhook.delivery_recovered`, `forge.webhook.received`, `forge.webhook.redelivery_queued`, `forge.webhook.rejected`, `artifacts.capture_provenance.inspected`, `testing.capture.effective_quality_changed`, `testing.capture.health_degraded`, `testing.capture.health_recovered`, `testing.capture.paused`, `testing.capture.resumed`, `testing.capture.started`, `testing.capture.stopped`, `remote_access.private_endpoint_state_changed`, `remote_access.proxy_state_changed`, `remote_access.remote_link_state_changed`, `remote_access.route_state_changed`, `server.connection_state_changed`, `server.discovery_expired` and `server.discovery_observed` together, share the new application allowance:
- 2.a, Repository-hosting services (14, Project and application editions): `forge.api.compatibility_changed`, `forge.connection.capabilities_changed`, `forge.connection.validated`, `forge.mirror.degraded`, `forge.mirror.status_changed`, `forge.mirror.sync_completed`, `forge.mirror.sync_started`, `forge.repository.discovered`, `forge.repository.eligibility_changed`, `forge.webhook.delivery_failed`, `forge.webhook.delivery_recovered`, `forge.webhook.received`, `forge.webhook.redelivery_queued` and `forge.webhook.rejected`.
- 2.a, Source Control (4, Project editions only): `source_control.backend.detected`, `source_control.status.refreshed`, `source_control.workspace.opened` and `source_control.workspace.switched`.
- 2.a, Artifacts (1, Project and application editions): `artifacts.capture_provenance.inspected`.
- 2.a, Testing and capture (7, Project and application editions): `testing.capture.effective_quality_changed`, `testing.capture.health_degraded`, `testing.capture.health_recovered`, `testing.capture.paused`, `testing.capture.resumed`, `testing.capture.started` and `testing.capture.stopped`.
- 2.a, Remote Access (4, application editions only): `remote_access.private_endpoint_state_changed`, `remote_access.proxy_state_changed`, `remote_access.remote_link_state_changed` and `remote_access.route_state_changed`.
- 2.a, Server (3, application editions only): `server.connection_state_changed`, `server.discovery_expired` and `server.discovery_observed`.

Kept seven years, 24 operational, security and recovery histories (DL-455). Project records share the existing 2,000,000-entry seven-year Project allowance under `RP-OPERATIONAL-2555D@1.0.0`, and the Project first-save anchor adapter below binds their anchor. The clock is seven years / 220,752,000 seconds from the original saved change each entry records; a recorded start begins its own clock when that start is first saved and never waits for the operation's later finish; retrying, reprocessing and restoring never reset it. One separate 2,000,000-entry application allowance covers the 16 application-eligible types under the new `RP-OPERATIONAL-SECURITY-APPLICATION-2555D@1.0.0` (count key `app:operational_security`): `fixed_ttl`, `creation` anchor as above, 220,752,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Remove only expired entries with no legal or investigation hold, active reference, recovery obligation or protected backup; never drop unexpired entries to make room; if full with nothing eligible to expire, refuse new history writes. Original authority receipts, recovery evidence and backup generations retain their independent rules. That is 11 Both-scope, 8 Project-only and 5 application-only types: the 19 Project-eligible types share the Project allowance and the 16 application-eligible types, exactly `forge.connection.reauthorized`, `forge.pipeline.cancelled`, `forge.pipeline.completed`, `forge.pipeline.retried`, `forge.pipeline.started`, `artifacts.demonstration_video.failed`, `testing.capture.interrupted`, `testing.capture.segment_corrupt`, `backup.state_changed`, `remote_access.public_security_violation_detected`, `remote_access.route_migration_state_changed`, `remote_access.route_test_completed`, `restore.state_changed`, `server.client_pairing_state_changed`, `server.identity_mismatch_detected` and `notebook.checkpoint_failed` together, share the new application allowance:
- 3.a, Repository-hosting services (5, Project and application editions): `forge.connection.reauthorized`, `forge.pipeline.cancelled`, `forge.pipeline.completed`, `forge.pipeline.retried` and `forge.pipeline.started`.
- 3.a, Source Control (6, Project editions only): `source_control.remote.fetch_completed`, `source_control.remote.fetch_started`, `source_control.remote.publish_completed`, `source_control.remote.publish_started`, `source_control.remote.sync_completed` and `source_control.remote.sync_started`.
- 3.a, Artifacts (1, Project and application editions): `artifacts.demonstration_video.failed`.
- 3.a, Testing and capture (2, Project and application editions): `testing.capture.interrupted` and `testing.capture.segment_corrupt`.
- 3.a, Backup (1, Project and application editions): `backup.state_changed`.
- 3.a, Remote Access (3, application editions only): `remote_access.public_security_violation_detected`, `remote_access.route_migration_state_changed` and `remote_access.route_test_completed`.
- 3.a, Restore (1, Project and application editions): `restore.state_changed`.
- 3.a, Server (2, application editions only): `server.client_pairing_state_changed` and `server.identity_mismatch_detected`.
- 3.a, External Research (2, Project editions only): `external_research.budget_denied` and `external_research.job_terminal`.
- 3.a, Notebook (1, Project and application editions): `notebook.checkpoint_failed`.

Kept as long as the target chat exists, four session-prompt request histories (DL-456): `session_prompt.admitted`, `session_prompt.cancelled`, `session_prompt.expired` and `session_prompt.rejected`, in Project and application chats alike, under `RP-CHAT-THREAD-LIFETIME@1.0.0`. They count together with every other family using that chat's existing 250,000-entry shared limit and continue in a linked continuation of the same chat's history, kept and deleted with that chat, instead of silently dropping history. Deleting the target chat hides them immediately, purges unheld active copies within 24 hours and backup bytes within 30 days; a hold delays purge and never restores visibility. No new application allowance is needed. The prompt text keeps its own lifetime.

Kept seven years, the question-budget refusal history (DL-457): `planning.question_budget_exhausted`, across ordinary Plan, Deep Plan and the shared question banks of BrainStorm, Crew and Chat Room. Keep 2,555 days / 220,752,000 seconds from the first successful save of the actual refusal and next-step result that survives a restart; where the event itself is the only saved refusal, its first successful save that survives a restart is that save, and an independently existing original result uses its own proved first-save time. Never wait for planning or a future execution run to finish, and never restart the clock on retry, reprocessing old history, reconfiguration or restore. Project records share the existing 2,000,000-entry seven-year Project allowance under `RP-OPERATIONAL-2555D@1.0.0`, and the Project first-save anchor adapter below binds their anchor. One separate 2,000,000-entry application allowance covers this type outside Projects under the new `RP-QUESTION-BUDGET-APPLICATION-2555D@1.0.0` (count key `app:question_budget`), across its Plan, Deep Plan and question-bank sources together in one Puppet Master Server's saved history shared by its connected Clients, with no fresh allowance per chat, workflow, participant or question source: `fixed_ttl`, `creation` anchor as above, 220,752,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Remove only expired unprotected entries; refuse new history writes if full and none may expire. Ordinary chat and Plan deletion do not shorten this separate content-free history's window; explicit Project and application data deletion and current access rules still apply.

**Project first-save anchor adapter for `RP-OPERATIONAL-2555D@1.0.0` (DL-455, DL-457).** Storage owns this adapter. It says what the policy's `terminal_transition` anchor is for exactly the Project records of 20 types and for nothing else: the 19 Project-eligible item 3.a types and `planning.question_budget_exhausted`. For these records the transition is the one that settles the recorded fact: the first successful save that survives a restart of the original saved fact or result the record states. It is never the later finish of an operation that fact belongs to. The policy object stays exactly as `Plans/storage_value_registry.json` holds it, including `anchor_kind=terminal_transition`. The adapter adds no policy object, count key, allowance, field or stored identity, and it is not a family binding. G28 already states this policy's anchor the same way for `plan.decomposition_degraded`, whose terminal-transition anchor is the commit of the fallback result. The exact terms are:
- **Selection.** Storage applies the adapter from the exact registered `event_type` and `scope_kind=project`, never from a prefix, a name ending, a producer, a key or a time. No other type joins by analogy. Application records of these types never use it: their item's application policy already has `anchor_kind=creation` for the same clock. Every other record under `RP-OPERATIONAL-2555D@1.0.0`, including the 34 Card 1 names above and the application-wide bucket records, keeps the anchor its own rule states.
- **Start entries (4):** `forge.pipeline.started`, `source_control.remote.fetch_started`, `source_control.remote.publish_started` and `source_control.remote.sync_started`. The recorded start is the saved fact, so the anchor is always the start entry's own first save. A Project `forge.pipeline.started` saved at T0 expires at T0 + 220,752,000 seconds, even if the pipeline never finishes.
- **Finish and outcome entries (6):** `forge.pipeline.cancelled`, `forge.pipeline.completed`, `source_control.remote.fetch_completed`, `source_control.remote.publish_completed`, `source_control.remote.sync_completed` and `external_research.job_terminal`. Each records its finish or outcome as its own saved fact with its own clock, and never moves the clock of the start entry before it.
- **Retry entry (1):** `forge.pipeline.retried`. The recorded retry is its own saved fact with its own clock, and the entries before it keep theirs.
- **State-change entries (2):** `backup.state_changed` and `restore.state_changed`. Each entry records one saved state change with its own clock; a later state change never moves an earlier entry's clock.
- **Change, failure and refusal entries (6):** `forge.connection.reauthorized`, `artifacts.demonstration_video.failed`, `testing.capture.interrupted`, `testing.capture.segment_corrupt`, `external_research.budget_denied` and `notebook.checkpoint_failed`. Each entry records one saved change, failure or refusal with its own clock.
- **Question-budget refusal (1):** `planning.question_budget_exhausted`. The saved fact is the actual refusal and next-step result. Planning and a future execution run supply no anchor.
- **An entry that is the only save of its fact or result.** The anchor is that entry's own first save: its EventRecord's canonical `persisted_at_utc`, proved by the matching first successful synced AppendReceipt (SP-286, SP-347). That time is assigned once at commit-group seal, recovery keeps it, and a retry or lost acknowledgement gets the same original back, so a second save attempt cannot mint a second anchor.
- **A fact or result saved independently before the entry.** For any entry except a start entry, the anchor is that original's own proved first-save time, taken from the original's custody; the entry's later save never replaces it. A question-budget refusal and next-step result independently saved at T0 gives its `planning.question_budget_exhausted` entry the clock T0 + 220,752,000 seconds, even though the entry is saved later. A reference from an entry to itself is not an independent original; where the event itself is the only saved refusal, its own first save is that save.
- **Preservation and fail-safe.** The anchor is set once. When the anchor comes from an independently saved original, the proved instant is recorded with the entry when first resolved, so a later deletion of the original under its own lifetime never unsets it or stops the entry's expiry. Retry, reprocessing, restart recovery, reconfiguration, compaction and restore preserve it and never restart it. A record that carries `retention_anchor_kind` and `retention_anchor_at_utc` carries `terminal_transition` and that instant. Expiry stays inclusive at that instant plus 220,752,000 seconds, in the existing count order and under the existing holds and references. Until an anchor is proved, the record is not eligible for expiry, the same fail-safe as an unknown policy. Event time, provider time, file time, a later save or recovery time, an operation's finish and a Run's completion never stand in for it.
- **Count.** These records count in their Project's one existing bucket under this policy, `project~{base64url_no_pad(UTF8(project_id))}`, with every other Project record under the policy (see Application-wide count buckets under the operational policy). One Project has one 2,000,000-entry count under `RP-OPERATIONAL-2555D@1.0.0`; neither item adds a count, key or allowance.
- **Full contracts.** Each full contract of these types gives its Project records `RP-OPERATIONAL-2555D@1.0.0` as the structured `retention_policy_ref`, says which source above supplies its anchor, and names any independently saved original, before its separate admission. The adapter admits and registers nothing; native expiry and counting remain NOT_RUN.

Kept until the last affected recipient chat is deleted, the cross-chat revoke history (DL-458): `browser.context_share_revoked`, but only when one Stop sharing action actually removes grants across several chats, under `RP-CHAT-THREAD-LIFETIME@1.0.0`. Histories tied to one recipient keep the existing G10 Chat rule unchanged. The affected chats are the actual recipient chats whose grants that original action removed, fixed at that action; later shares do not reset or enlarge that set. The one logical history entry counts once in each affected chat's existing shared 250,000-entry allowance, in Project and application chats alike; at the limit it continues in a linked continuation of that same chat's history, without dropping history or duplicating the revoke event. There is no new application-wide allowance. Deleting one affected chat hides its route to this history immediately and gives it no continuing access; other surviving affected chats may still inspect the permitted content-free original. When the last affected chat is deleted, the remaining history is hidden immediately, unheld active copies are purged within 24 hours and backup bytes within 30 days. Holds preserve only required custody and never visibility. Nothing in the history keeps a deleted chat's page content alive, and explicit Project and application data deletion still apply.

Kept seven days after replacement, the two Browser history-reader checkpoints (DL-459): `projector.checkpoint.ds15.browser_context_shared:{scope_key}` and `projector.checkpoint.ds15.browser_context_share_revoked:{scope_key}`, two proposed saved-value types and zero additional event families, under the existing `RP-PROJECTION-3GEN@1.0.0`: `current_plus_history`, replaced-copy TTL 604,800 seconds, at most three copies per logical key, hold eligible, `rebuild_projection` overflow, `rebuild` expiry. The current copy is kept while that exact reader needs it, with no age expiry while current. At most three copies sit together per reader, for one Project or for one Server's history outside Projects: the current copy plus any copies being built or replaced. The two readers have separate three-copy limits; no limit resets per source chat, and there is no 2,000,000-entry event allowance here. When a genuine replacement makes a new copy current, or the reader is withdrawn, the previously current copy's clock starts at that moment; a replaced copy is then kept seven days / 604,800 seconds. Saving progress, retries and restores never start or restart that clock, and saving more progress in the current reader updates that same copy without creating a saved old-progress version or using an extra slot. A replaced copy is removed only when its window has ended and it has no hold or required reference. A copy that was being built and was discarded without ever becoming current is removed through the existing authorized cleanup once it is shown never to have been used and its references and protections are cleared; it needs no window and no made-up retirement time. If all three copies must remain, another build or replacement is refused until a copy can lawfully be removed. An existing current copy may keep saving progress only while it still passes the reader's checks against the retained original history; if the reader needs a rebuild to pass those checks, the last saved copy is kept and the affected reader shows as unavailable until a lawful rebuild is possible. A lost copy means checking retained original history again; it never recreates missing original events. Chat deletion still hides the deleted chat's history immediately: its unheld references are purged from active reader copies within 24 hours and from backups within 30 days, and if a mixed copy cannot satisfy that by lawfully removing those references, the whole affected copy is discarded and rebuilt only from retained, permitted original history. A missing complete source makes that reader unavailable, never permission to resurrect deleted history. Holds can delay physical purge without restoring access. Deleting the owning Project or application data follows its existing rules. These source-deletion limits override a copy's remaining ordinary window; this assignment lengthens no event, receipt, page or chat lifetime. A reader copy contains no page content and grants no permission to read a chat.

**FileSafe application history outside Projects (DL-460 through DL-464).** Each of the five items below counts and stores its named history in one Puppet Master Server's saved application history, shared by all its connected Clients. No count resets per chat, Client, person, root, restart or workflow; a record belonging to a Project stays solely under its already approved Project rule. Shared counting grants no access to another person's history or linked content. The three bounded items each have their own separate 2,000,000-entry allowance for that one type, separate from each other, the other items and every previously approved application allowance. The two permanent items have no age or count limit, as already chosen. Every item still obeys the Server's existing finite disk budget, with no new byte limit or reserved disk allocation. These five choices add no Project rule: the Project editions keep their already decided lifetimes and protections from the second sitting.

Deletion and protection for all five FileSafe application histories: ordinary file, chat or Project deletion, removing a Project from the list, disconnecting a Client, and history reaching capacity do not authorize deletion of this separate application history. Automatic expiry cleanup may remove only expired entries free of every legal and investigation hold, active source and reference, recovery, preserved and recent-run, rollback, maintenance and protected-backup obligation. Permanent proof has no automatic expiry cleanup. Earlier removal requires an explicit, separately confirmed deletion request from a person authorized for that Server's data, naming that Server and the item's exact FileSafe application history. The existing Storage ownership, permission, scope and destructive-intent checks must authorize it; a chat owner, a reference or a Project-delete request alone is insufficient. The content-free deletion record is persisted and the selected history hidden immediately; unprotected active copies are purged within 24 hours and backup bytes within 30 days, following the Thread/project deletion lifecycle above (PD-L015-04, PD-L015-05). The protections above preserve required custody until lawfully released, without restoring visibility or clearing a hold. Restore applies the deletion record before exposing history. If identity, permission, scope or protected references cannot be proved, the deletion is refused. This is an authorization rule for the selected history, using the existing scoped Storage deletion mechanism; it grants no application-wide wipe permission or new delete control. Owners must bind that exact rule before recording. Original approvals, action results, snapshots, recovery journals and linked bodies keep their independent retention and access rules.

- **7.a — Blocked-command history outside Projects (DL-460):** `RP-FILESAFE-BLOCKED-COMMAND-APPLICATION-2555D@1.0.0`, count key `app:filesafe_blocked_command`, exactly `filesafe.command_denied`. Keep the already chosen **2,555 days / 220,752,000 seconds from the saved original refusal or startup-failure result's first successful save that survives a restart** (`anchor_kind=creation`); retry, reprocessing, restart recovery, restore and later observations never reset that original clock. `fixed_ttl`, 220,752,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Only expired unprotected entries free ordinary capacity; unexpired or protected entries are never evicted to make room. If the count is full with no eligible expiry, or the existing disk budget prevents a safe save, the new history entry is refused. Ordinary file, chat or Project deletion does not shorten this separate history's window; a separately authorized confirmed deletion follows the rule above.
- **7.b — Override-refusal proof outside Projects (DL-461):** `filesafe.destructive_override_denied` is kept permanently outside Projects under `RP-AUTHORITY-INDEFINITE@1.0.0`, with no age or count expiry, in the Server-wide application boundary above, under this item's authorized-deletion and protection rule. If the Server's disk budget prevents a safe new save, the new history entry is refused and the old proof retained; no existing bucket donates room. Permitted proof stays inspectable beyond seven years and after the described file or chat is deleted, unless this history itself is explicitly deleted under that rule. The existing FileSafe safety behavior stays in force.
- **7.c — Override-request proof outside Projects (DL-462):** `filesafe.destructive_override_requested` is kept permanently outside Projects under `RP-AUTHORITY-INDEFINITE@1.0.0`, with no age or count expiry, in the Server-wide application boundary above, under this item's authorized-deletion and protection rule. If the Server's disk budget prevents a safe new save, the new history entry is refused and the old proof retained; no existing bucket donates room. Permitted proof stays inspectable beyond seven years and after the described file or chat is deleted, unless this history itself is explicitly deleted under that rule. The existing FileSafe safety behavior stays in force.
- **7.d — Guard-startup-failure history outside Projects (DL-463):** `RP-FILESAFE-GUARD-FAILURE-APPLICATION-2555D@1.0.0`, count key `app:filesafe_guard_failure`, exactly `filesafe.guard_init_failed`. Keep the already chosen **2,555 days / 220,752,000 seconds from the saved original refusal or startup-failure result's first successful save that survives a restart** (`anchor_kind=creation`); retry, reprocessing, restart recovery, restore and later observations never reset that original clock. `fixed_ttl`, 220,752,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Only expired unprotected entries free ordinary capacity; unexpired or protected entries are never evicted to make room. If the count is full with no eligible expiry, or the existing disk budget prevents a safe save, the new history entry is refused. Ordinary file, chat or Project deletion does not shorten this separate history's window; a separately authorized confirmed deletion follows the rule above.
- **7.e — Denied-path history outside Projects (DL-464):** `RP-FILESAFE-DENIED-PATH-APPLICATION-2555D@1.0.0`, count key `app:filesafe_denied_path`, exactly `filesafe.path_denied`. Keep the already chosen **2,555 days / 220,752,000 seconds from the saved original refusal or startup-failure result's first successful save that survives a restart** (`anchor_kind=creation`); retry, reprocessing, restart recovery, restore and later observations never reset that original clock. `fixed_ttl`, 220,752,000 seconds, `cardinality_scope=instance`, no byte cap or extra count limit, `fail_closed` overflow, hold eligible, `compact` expiry, version `1.0.0`. Only expired unprotected entries free ordinary capacity; unexpired or protected entries are never evicted to make room. If the count is full with no eligible expiry, or the existing disk budget prevents a safe save, the new history entry is refused. Ordinary file, chat or Project deletion does not shorten this separate history's window; a separately authorized confirmed deletion follows the rule above.

These are retention/count assignments only. Every future full contract must bind its own original anchor, exact type and scope to the appropriate policy before its separate admission; no family is appended, admitted or enabled here.

Expiry is inclusive at `anchor + ttl`. Count order is `(retention_anchor_at_utc, sequence_id?, stable_object_id)`. Legal hold, recovery/preserved/recent-run anchor, live ref, backup, rollback, or maintenance ref overrides age/count eligibility. Latest 25 terminal runs/project receive the automatic `recent_run` anchor; becoming 26th clears only that automatic anchor.

Janitor runs after lock/recovery at startup and every 6 hours, processing at most 10,000 keys or 512 MiB per pass with a durable cursor and frozen cutoff. Compaction evaluates every 24 hours and at 20% reclaimable, 1 GiB reclaimable, or priority deletion intent. Amended 2026-10-31 (DL-270): that sentence is the retention-compaction trigger (successor generations). Store compaction, redb `compact()`, is separate (SP-340): it runs under the maintenance lease only while PM is idle and when fragmentation, file bytes against live bytes, passes a threshold. The idle rule, the fragmentation threshold and the schedule are fixed owner values in the storage registry, shown read-only in storage health, not settings; each run reports the space it returned.

The search-first Settings inventory exposes `Advanced > Storage & Retention`. It permits user configuration of history, diagnostic, and released-safe-point windows only at or above the owner minima; attempts to shorten below those minima are rejected with the owner reason. It shows effective chat/runtime/diagnostic/safe-point policies, the latest-25-run preservation default, compaction/storage-pressure status, and read-only legal-hold/quarantine state. Amended 2026-10-31 (DL-270): it also shows storage health (SP-340, F3-457): for each of about eight user-facing storage groups named by the storage registry, disk usage against its budget, reclaimable bytes and the last compaction, with one reclaim action that sends the existing `cmd.storage.compaction.request` for the whole storage instance, also returns redb free space, and shows its result per group. Legal-hold set/clear remains the protected `storage.legal_hold.manage` command rather than an ordinary toggle; manual compaction is an owner-routed maintenance request and cannot bypass eligibility, hold, or maintenance-lease rules.

SourceRef: `PD-L005-01` through `PD-L005-07`, `PD-SCHEMA-01`, `Case-L:L-005`

#### Holds and recovery anchors

Legal holds require `storage.legal_hold.manage`, actor, reason, and durable set/clear receipt; they never clear automatically. Multiple holds compose by union. SP-288 supplies this existing protected command's exact HoldV2 pending/terminal custody, SP-286 first-receipt adoption, explicit legacy/read/write routes and passive history; SIR-047 supplies its original command-specific delegated outcome custody. Those contracts do not change the independent anchor kinds, release reasons or dependency eligibility below.

A blocked episode with `requires_safe_point_restore = true`, its canonical safe-point record, snapshot/blob refs, and `recovery_anchor_record` publish as one durability unit. Release is allowed only for `resolved | superseded_with_verified_successor | abandoned_by_user`; run completion, age, archive, exit, or worktree unbinding is insufficient. If a required snapshot is missing/corrupt, state becomes `recovery_unavailable`, remains blocked and anchored, preserves local work, disables restore, and requires locate/verified recovery, replan, or explicit abandonment with receipt.

SourceRef: `PD-L010-01` through `PD-L010-03`, `PD-RSP-06`, `Case-L:L-010`

#### Immutable-segment compaction and publication

Migration, compaction, restore, salvage, and backup-boundary capture are mutually exclusive under the aggregate lock plus one maintenance lease. Compaction operates only on a frozen closed source boundary.

Closed phases are:

`preparing | building | verified | commit_pending | committed | finalized | recovery_required | failed`

The builder copies the exact retained closed-input EventRecord set in original semantic order to `segment_generation = source + 1`, preserving `sequence_id`, `event_id`, idempotency, causality, timestamps, payload bytes/hash, and gaps. It builds complete target index/checkpoints/shadow projections and a content-free removal/translation manifest. The active segment is excluded from this frozen removal/policy input set; SP-295 separately authenticates and carries its whole bytes and required later lifecycle appends unchanged.

Publication order is:

1. persist redb `pending_generation` plus complete target refs/manifest hash, retaining source visibility;
2. under SP-295, seal the unchanged carrier, replace pending with the complete final candidate, then publish and synchronize the single native manifest containing exact source and sealed-target entries; source CURRENT still selects source;
3. atomically replace same-directory `storage/seglog/CURRENT` and synchronize its parent; this alone changes visibility to target;
4. activate target redb generation/index and clear pending in two commits under SP-340: the derived index activation first, then the canonical pointer change and pending clear, with a crash between leaving a derived orphan that is rebuilt or discarded. Then finalize and create the next target active segment. SP-296 governs required observation receipts and its narrow internal post-CURRENT continuation.

Before `CURRENT`, source wins. After `CURRENT`, target wins and startup finalizes or blocks; it never chooses newest by mtime. Old source deletion waits for target verification and cleared refs. Checkpoints translate by semantic identity or rebuild; index rows never retain retired physical refs.

##### Compaction lifecycle event action and exceptional-phase contract

`storage.compaction_lifecycle_changed` records the deterministic aftermath modes selected for one `compaction_id`; the action tokens do not by themselves claim that an outcome has been applied. `checkpoint_action` is closed, in order, to `translate_by_semantic_identity | invalidate_and_rebuild`. Translation is admitted only when the survivor digest matches and every carried checkpoint/index position resolves by preserved semantic `sequence_id`/`event_id`; no retired physical segment ref survives, and the prior authoritative checkpoint remains in force until target verification. If survivor equality or any semantic mapping is absent, mismatched, ambiguous, timestamp-derived, or physical-ref-derived, `invalidate_and_rebuild` invalidates the affected checkpoint/index rows and rebuilds from the nearest matching survivor checkpoint or, when none matches, the first retained event. Checkpoint authority advances only after byte/semantic equality and target-generation coverage are proven.

`projection_action` is closed, in order, to `activate_verified_target_shadow | rebuild_from_survivors`. `activate_verified_target_shadow` activates only the complete target-generation shadow verified against the exact retained EventRecord set, survivor/removal map, target indexes/checkpoints, and target generation, and only after synchronized `CURRENT` selects that target; activation and pending-state clear occur once. When a complete target shadow is absent or unprovable, `rebuild_from_survivors` discards affected derived state and rebuilds from the nearest matching survivor checkpoint or the first retained event. No target projection or projector checkpoint is published until that rebuild covers the authoritative target survivor set. There is no `none`, `preserve`, `advance`, generic `recovery`, `swap`, `resume`, generic `rebuild`, packet-007 token, open-string member, or best-effort fallback in either domain.

The exact phase meanings and terminality for one `compaction_id` are:

| Phase | Storage authority meaning | Terminal? |
|---|---|---:|
| `preparing` | Aggregate lock and maintenance lease are held; the closed source boundary, policy revision/hash, target identity, and aftermath modes are selected; no target publication authority exists. | no |
| `building` | The immutable source remains authoritative while the successor EventRecord set, indexes, checkpoints, shadow projections, and removal/translation manifest are built. | no |
| `verified` | Target bytes and required target artifacts verify against the exact retained semantic set; source still wins because `CURRENT` has not changed. | no |
| `commit_pending` | `pending_generation` plus target refs/manifest hash are durable; source still wins while `CURRENT` is proven unchanged. Unknown or target-selected `CURRENT` cannot remain ordinary `commit_pending`. | no |
| `committed` | Synchronized `CURRENT` selects the verified target and target redb activation is complete or proven complete; target wins while finalization may remain. | no |
| `finalized` | Target is authoritative, pending state is cleared, finalization is complete, the next active target segment exists, and old-source deletion remains separately gated by cleared refs. | yes, success |
| `recovery_required` | Authority or post-publication convergence is unresolved; mutation-capable runtime and new maintenance remain fenced while both sides are reconciled from bytes, intent/journal, manifest, and `CURRENT`, never mtime. | no; only the two proof-gated exits below |
| `failed` | The attempt ended before target publication with source authority proven, or recovery ambiguity resolved to that source-authoritative failure; target publication/activation is not claimed. | yes, non-success |

The only ordinary chain is `preparing -> building -> verified -> commit_pending -> committed -> finalized`. Each successor requires the predecessor's complete durable postcondition; skipped, reversed, same-state-as-new, and alternate ordinary edges are illegal. The complete adjacency is:

```text
preparing         -> building | failed | recovery_required
building          -> verified | failed | recovery_required
verified          -> commit_pending | failed | recovery_required
commit_pending    -> committed | failed | recovery_required
committed         -> finalized | recovery_required
recovery_required -> committed | failed
finalized         -> <terminal>
failed            -> <terminal>
```

The exceptional predicates are exact. `preparing | building | verified | commit_pending -> failed` is admitted only when readable `CURRENT` is proven unchanged on the valid source generation, no target visibility or activation occurred, and the durable non-empty `failure_reason` records the fenced non-success. Those same phases enter `recovery_required` when `CURRENT`, intent/journal, manifest, pending-generation state, target state, or publication postcondition is ambiguous, conflicting, or cannot prove source authority; both sides are preserved and mutation, maintenance, projector publication, and checkpoint advance remain fenced. `commit_pending -> recovery_required` is mandatory when `CURRENT` may select the target but activation/finalization is incomplete or unproven. `committed -> recovery_required` preserves target authority when finalization, pending clear, next-active creation, or their postconditions are incomplete, conflicting, or unproven; source rollback and direct failure are forbidden.

`recovery_required -> failed` requires proof that `CURRENT` remained on the valid source, the source boundary is authoritative, and no target visibility/activation occurred. `recovery_required -> committed` requires proof that synchronized `CURRENT` selects the already-verified target, target bytes/artifacts match, and target activation is complete or is completed idempotently; it then continues through `committed -> finalized`. Direct `recovery_required -> finalized`, `committed -> failed`, and any edge out of `finalized | failed` are forbidden. Even when physical finalization is already complete after restart, the lifecycle first proves `committed` and then records the ordinary `committed -> finalized` successor without repeating physical effects.

`failure_reason` is the sole exceptional evidence field: a non-empty string required exactly for `recovery_required | failed` and forbidden for all six ordinary phases. No reason-code enum or peer recovery-evidence field is authorized. Action tokens name selected modes during early, exceptional, or failed phases without fabricating success. For `verified | commit_pending`, required target artifacts are verified but source remains authoritative while `CURRENT` is unchanged. For `committed | finalized`, the selected outcomes are applied and proven against the target selected by `CURRENT`. `recovery_required` preserves the selected/last-proven modes without a success claim; `failed` preserves the attempted modes while forbidding target activation, target checkpoint advance, and source deletion.

Authority order is fixed: verified immutable source/target bytes plus the frozen semantic set; same-directory intent/journal and manifest under lock/lease; target artifact verification; synchronized `storage/seglog/CURRENT` as the sole visibility selector; redb pending/active generation reconciled to `CURRENT`; the admitted lifecycle EventRecord and disposable projection as observations; then GUI, diagnostics, search, indexes, mtimes, and filenames as non-authoritative views. No later layer overrides an earlier disagreement.

Restart of a nonterminal ordinary phase resumes the same `compaction_id` and `storage_maintenance_operation` only at the next legal edge whose predecessor postcondition is proven; missing or conflicting proof enters `recovery_required`. Restart in `recovery_required` retains the same identities, lineage, refs, policy revision/hash, and action tokens and stays fenced until one proof-gated exit is established. Restart after `finalized | failed` returns the original terminal result. Explicit retry after `failed` is a new attempt with a new `compaction_id`, after revalidating current `CURRENT`, frozen source generation, policy revision/hash, retention/hold/live-ref/backup/rollback eligibility, aggregate lock, maintenance lease, and target allocation. Reusing a terminal identity with the same semantic digest returns the original result; a different digest returns `idempotency_conflict`. A later compaction after `finalized` is likewise a new operation.

Global `event_id` and scoped `(scope_partition, event_type, idempotency_key)` identities remain authoritative for app-root lifetime. Same identity and semantic digest returns the original durable result; different digest returns `idempotency_conflict`; unavailable dedupe proof returns `dedupe_unavailable`. Re-observation without a new postcondition is replay, not a new append. `projector_replay_only` rebuilds only owned disposable projections/checkpoints and cannot append, dispatch, notify, charge, mutate canonical values, or select Storage authority. Unknown or unregistered action, phase, schema, owner, alias, transition, retention, identity, or secret authority quarantines without checkpoint advance; raw credentials, secrets, local paths, and machine-local state are rejected before append. Every refusal/rejection has zero new unadmitted append, projection effect, checkpoint advance, command/tool/provider/network dispatch or source/target namespace mutation. Genuine earlier admitted physical, source, receipt and recovery effects and their original custody remain preserved; a later refusal neither rolls them back nor supplies missing admission. SP-296 requires this distinction inside each actual original publisher.

SourceRef: `PD-L015-01` through `PD-L015-03`, `SEG-D-021`, `Case-L:L-015`, `Case-L:L-030`

#### Thread/project deletion

Thread deletion immediately persists a content-free tombstone/deletion record and removes the thread from normal navigation/search/context/export projections. It forces rotation when needed and physically purges active canonical content, message/attachment/blob content, mirrors, search, and derived rows within 24 hours unless held. Non-content audit/runtime receipts remain under their owner policy. Backups retain deleted bytes at most 30 days unless held and MUST replay tombstones before visibility after restore.

`Remove project from list` remains a registry/UI tombstone only. `Delete Puppet Master project data` is a separately confirmed destructive intent that compacts project content from the app-global seglog. Ambiguous/cross-project reachability blocks instead of inferring from path/name/time.

`storage.deletion_lifecycle_changed` uses required spine `schema_version`, `deletion_id`, semantic `deletion_scope_ref`, `state`, `actor_ref`, `hold_blockers`, `purge_deadline_utc`, and content-free `tombstone_ref`; only `project_id`, `compaction_generation`, and `failure_reason` are conditional. Event-payload state conditions are exact: `requested | logically_hidden | held` forbid both conditional evidence fields; `purge_pending` permits an absent or non-negative integer `compaction_generation` and forbids `failure_reason`; `purged` requires non-negative integer `compaction_generation` and forbids `failure_reason`; `failed` forbids `compaction_generation` and requires a non-empty `failure_reason`. A pending generation is not visibility authority, and `purged` is admitted only after owner compaction proves a verified committed successor generation.

The ordinary graph is `requested -> logically_hidden`; `logically_hidden -> held` when current hold evaluation yields blockers; `logically_hidden -> purge_pending` when holds are absent and scope, tombstone, writer, and purge/compaction authority are current; `held -> purge_pending` only after every blocking hold is owner-cleared and the complete eligibility set is revalidated; and `purge_pending -> purged` only with verified committed successor-generation and content-free tombstone authority. Direct `requested -> purge_pending|purged`, `logically_hidden -> purged`, `held -> purged`, purge while a blocker remains, and every transition out of terminal `purged` are forbidden.

Failure ingress is closed to `requested | logically_hidden | purge_pending -> failed`. `held -> failed` is forbidden because hold disclosure remains `held`; `purged -> failed` is forbidden because purge is terminal. `failed` is fenced, retryable non-success. Retry reuses the same `deletion_id` and existing deletion-operation idempotency identity, does not mint a new lifecycle or retry identity, and revalidates holds, tombstone, scope, storage-writer posture, and purge/compaction authority before a graph-valid successor. It creates no fixed bypass from `failed` to `purge_pending` or `purged`. The graph-valid successor of a revalidated retry is exactly `failed -> logically_hidden` (DL-695): the content stays hidden, the retry proves the content-free tombstone and logical hide again as part of that revalidation before it records `logically_hidden`, and `held`, `purge_pending` and `purged` then follow only through the ordinary graph above. A retry whose revalidation is missing or fails is refused under the admission order below, and the record stays `failed`. There is no `failed -> requested` edge.

Admission order is fail closed: validate the EventRecord/payload discriminator, schema/version, current-state conditional, and dual-scope equality; resolve the same durable deletion record/current state and replay identity; revalidate deletion scope and cross-project reachability; revalidate all holds; prove the content-free tombstone and logical hide; prove writer and owner maintenance/compaction authority; for `purged`, prove the verified committed successor generation; then append at most one semantic event and advance owned projections/checkpoints only after those proofs. UI/command acceptance is not purge authority. Same EventRecord identity/digest returns the original durable result with one append and no duplicate purge/projection effect; a different digest returns `idempotency_conflict`; unavailable dedupe proof returns `dedupe_unavailable`. Every refusal or rejection has zero new append, zero owner-state mutation, zero projection effect, zero checkpoint advance, zero purge/compaction dispatch, and zero hold clear.

SourceRef: `PD-L015-04`, `PD-L015-05`, `Case-L:L-005`, `Case-L:L-015`

#### Invalid-value quarantine

Before invalid canonical bytes are reset, removed, migrated, or replaced, write exact `raw.bin` plus closed custody manifest and append-only recovery receipts under same-filesystem quarantine; synchronize file and parent before live-key mutation. Closed states are:

Closed transition edges are exactly: `detected -> secured`; `secured -> migrated | rebuilt | reset_to_default | restored | recovery_blocked`; and `migrated | rebuilt | reset_to_default | restored -> purged`. There is no direct `detected` resolution, no `recovery_blocked -> purged`, and no transition out of `purged`.

Only resettable GUI/projection state may secure then reset to owner defaults. Authority, receipts, blocked state, safe points, holds, and audit state fail closed. Unknown schema/upgrader stays `recovery_blocked`.

Risk classes are `Q-CRITICAL | Q-RESETTABLE | Q-DERIVED | Q-MIRROR`. Unresolved critical quarantine is indefinite and never cap-evicted; cap pressure blocks new mutation-capable writes. Raw bytes inherit source permissions, stay out of routine export, and require protected explicit export.

Disposal boundary after eligible cleanup (DL-068): once an item is resolved, its selected Q policy permits cleanup and every actual hold and dependency allows it, its quarantined raw content is removed. The closed custody manifest, operation journal and operational quarantine index keep their custody and recovery requirement until the actual authorized purge, its `purged` lifecycle event and that event's first AppendReceipt have settled and every real backup, recovery, live-reference and maintenance dependency is released; then those operational quarantine records retire. This narrows only the operational quarantine record: the existing indefinite audit event, the original shared receipt and their identity/dedupe custody keep their own policies under the approval, receipt, audit and source-lineage class. A later audit shows the recorded purge event and its first receipt and reports "Source evidence unavailable" for the removed source; it cannot open the old bytes, re-resolve the old quarantine source receipt or recreate the entry, and missing evidence alone never proves a lawful purge. No new quarantine audit record is created. This grants no purge authority and changes no TTL, anchor, cap, overflow behavior, hold kind, eligibility rule or lifecycle edge; `purged` still has no outgoing transition.

SourceRef: `PD-L033-01` through `PD-L033-03`, `Case-L:L-033`

#### SP-2200 - Registered deletion lifecycle event: producer, identity, replay, consumer and withdrawal

Newly authored owner contract under DL-045 for the registered `storage.deletion_lifecycle_changed@2.0.0` family (PNC-019 S3, 2026-11-14). It completes the parts that Thread/project deletion above, CV-319 and UCC-124 leave open: the exact emitter, the append order, the identity recipe, lost-acknowledgement replay, the event consumer and withdrawal. It changes no lifecycle edge, deletion window, hold rule, payload field or retention value, and admits nothing new.

**Producer.** The sole emitter is the Storage component `storage.deletion_lifecycle.coordinator.v1`, the "storage deletion lifecycle coordinator" that the `storage_deletion_record` row of `Plans/storage_value_registry.json` names as its producer. Two existing commands open a deletion and nothing else does: `cmd.chat.delete` through `handlers::chat::delete` (a thread) and `cmd.project.delete_data` through `handlers::project::delete_data` (Project data), as `Plans/Wiring_Matrix.production.json` already binds them. Each handler only submits the request; it never appends the event or purges. Every later transition (`logically_hidden`, `held`, `purge_pending`, `purged`, `failed`) is the coordinator's own step after the admission order above. For one transition the order is exact: (1) the fail-closed admission order of Thread/project deletion; (2) one redb transaction that compares-and-swaps `storage_deletion_record` from its expected state to the new state, appends the transition to `event_refs` and stores the frozen EventRecord as the durable pending event obligation in the same row's `event_obligation` member; (3) the ordinary Case L-2 append of that frozen EventRecord as `durability_class=barrier` through the SP-286/CV-339 shared append owner; (4) SP-286 first-AppendReceipt custody, read only through `storage.first_append_receipt.resolve.v2` and, where a full value is needed, `storage.first_append_receipt.resolve_full_value.v1`; (5) only then the dependent effect: projection hide for `logically_hidden`, purge dispatch for `purge_pending`, and the command result. A crash before (3) resumes the same obligation; after the commit frame is durable it resolves the original receipt and never appends again or repeats a purge, hide or hold evaluation. A pending obligation never authorizes a second transition. `event_obligation` holds the latest transition's frozen EventRecord, without the Storage-assigned `sequence_id`, `observed_at_utc` and `persisted_at_utc` that the append adds: it stays pending until SP-286 resolves that event's first AppendReceipt, a resumed append sends exactly that value, and only the next admitted transition's compare-and-swap replaces it.

**Identity.** `deletion_id` is `del_` plus lowercase SHA-256 of the concatenation of each UTF-8 value preceded by its unsigned 64-bit big-endian byte length: `storage.deletion/request/v1`, the scope partition, and the initiating command's original UICommand envelope `idempotency_key`. The same key with a different normalized request digest (command ID, exact domain arguments, key, authenticated actor) fails closed before any write. The transition ordinal is the 1-based position of the transition in `event_refs`, reserved in step (2); a retry of one transition reuses its ordinal, and `failed` followed by a revalidated retry takes the next ordinal, so a repeated state never reuses an identity. The owner operation component is the UTF-8 string `storage.deletion_lifecycle_changed:` + `deletion_id` + `:` + the decimal ordinal. Application scope uses CV-366 exactly: `idempotency_key = application@1:{hex(server_id)}:{hex(component)}`. Project scope uses `storage-deletion@1:{hex(server_id)}:{hex(component)}` within the unchanged `(scope_partition, event_type, idempotency_key)` lifetime; the Project partition is `project~` plus unpadded base64url of the exact UTF-8 `project_id`, and application is `app`. `event_id` is `er_del_` plus lowercase SHA-256 of the length-prefixed UTF-8 values `storage.deletion_lifecycle_changed/event/v1`, lowercase hex of `storage_instance_id`, the scope partition and the component. Envelope `project_id` is null exactly when payload `project_id` is absent (CV-319's dual-scope rule); a thread deletion's envelope `thread_id` is the deleted thread and a Project-data deletion's is null. Run and attempt are null. Identities are reserved once in step (2) and never regenerated from retry or observation time.

**Replay.** `replay_policy=dedupe_by_idempotency_key`. Before admission, dedupe lookup or any effect, reject `projector_replay_only` as `replay_only_not_appendable`; compatibility replay stays on the read and rebuild path. The producer-semantic comparison covers only the caller-supplied payload and envelope semantics and excludes Storage-assigned `sequence_id`, `observed_at_utc` and `persisted_at_utc`. Same identity and semantic digest returns the original first receipt and result with zero new effects; a different digest is `idempotency_conflict`; unavailable dedupe proof is `dedupe_unavailable` with zero append. A lost acknowledgement is resolved from the pending obligation and the SP-286 receipt, never by re-running admission against a newer state.

**Consumer and checkpoint.** The only consumer of these EventRecords is `reader.storage.deletion_lifecycle_history@1.0.0`, a passive on-demand history and status view behind the deletion status that SP-237 requires on a protected surface. It adopts SP-278 by name and reads through `reader.storage.event_record_index@1.0.0` over the existing generic checkpoint (`projector.storage.event_record_index@1.0.0`, checkpoint key `event_record_index_checkpoint.v1:{storage_instance_id}`, schema `Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint`); it has no checkpoint, cursor or stored value of its own. It adopts DL-076's nine-field durable read token (`storage_instance_id`, `checkpoint_key`, `checkpoint_ref`, `generation_id`, `generation_anchor_sha256`, `frontier_revision`, `frontier_sha256`, `index_dataset_name`, `source_selection`), never a persisted `redb_snapshot_id`, verifies complete CURRENT-selected source coverage before filtering this family, and returns unavailable rather than an empty history when the source or token does not verify. Navigation hide, compaction and backup tombstone replay are not event consumers: they read the canonical `storage_deletion_record` and its `logical_hide_receipt_ref`, as the Case L authority order makes the lifecycle EventRecord an observation. Rebuild and replay never append, purge, hide, clear a hold or dispatch.

**Compatibility and withdrawal.** Dispatch is exact family, version and schema ID; an unknown successor quarantines. Withdrawal of this writer version sets a writer admission cutoff in the coordinator before new deletions are accepted under a successor, drains or fences every pending event obligation through SP-286 (resolving the original receipt where the commit frame is durable), keeps every `storage_deletion_record`, tombstone and receipt under their own policies, then fences `reader.storage.deletion_lifecycle_history@1.0.0` and invalidates its tokens. A withdrawn reader is fenced for historical events too; an authorized retained reader reads an original by the recipe recorded at its write and never compares it with today's deletion state. A successor needs owner-installed schema and version, source-backed rebuild of the generic index and fresh coverage validation before its reader activates. Withdrawal never deletes, restores or un-hides content. Restore keeps the cutoff and the original results.

**Numbers and timestamps.** Integer slots (`compaction_generation`, the ordinal) use CV-1100's shared current-input admission; `purge_deadline_utc` and every Storage-assigned time use CV-1101 `date_time` with its owner profile; retained originals are read by SP-1101's authenticated dispatch from their sealed write-time receipt.

Oracle plan: ATS-2200. Native execution remains NOT_RUN.

```yaml
plan_unit_id: SP-2200
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: storage.deletion_lifecycle_changed@2.0.0 has an exact emitter (storage.deletion_lifecycle.coordinator.v1),
  record-then-append-then-effect order under SP-286, a deletion_id and per-transition identity recipe, lost-acknowledgement
  replay, one passive SP-278 history reader and a writer-cutoff withdrawal protocol, without changing any lifecycle edge,
  window, hold or retention value.
gui_related: false
split_recommended: false
depends_on:
- SP-237
- SP-278
- SP-286
- CV-319
- CV-339
- CV-366
- DL-045
- DL-076
unblocks: []
acceptance_criteria:
- Only storage.deletion_lifecycle.coordinator.v1 appends the family; handlers::chat::delete and handlers::project::delete_data only submit.
- One redb compare-and-swap commits the transition and its pending event obligation, held in the record's event_obligation member, before the barrier append; hide, purge and results wait for the first AppendReceipt.
- deletion_id, the per-transition component, the CV-366 application key, the Project key and event_id follow the exact recipes; a failed-then-retried transition takes a new ordinal.
- projector_replay_only is refused as replay_only_not_appendable; same identity and digest returns the original receipt; a different digest is idempotency_conflict.
- reader.storage.deletion_lifecycle_history@1.0.0 adopts SP-278 and the DL-076 nine-field token and stores no checkpoint.
- Withdrawal sets a writer cutoff, drains obligations through SP-286 and fences the reader without deleting or restoring content.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-2200
risk_class: deletion_event_identity_or_order_drift
reasoning_tier: high
context_scope: event_authority_pnc019_s3b
implementation_surfaces:
- Plans/storage-plan.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/storage-plan.md#SP-237
preserved_exact_tokens:
- storage.deletion_lifecycle_changed
- storage.deletion_lifecycle.coordinator.v1
- reader.storage.deletion_lifecycle_history@1.0.0
- storage-deletion@1
negative_constraints:
- No new lifecycle edge, deletion window, hold kind, retention value, admission or native proof.
- No purge, hide or hold evaluation is repeated on replay or recovery.
owner_hints:
- Plans/storage-plan.md
```

ContractRef: ContractName:Plans/storage-plan.md#SP-237, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286, ContractName:Plans/Contracts_V0.md#CV-366

#### SP-2201 - Registered value-quarantine event: producer, identity, replay, custody, consumer and withdrawal

Newly authored owner contract under DL-045 for the registered `storage.value_quarantine_changed@2.0.0` family (PNC-019 S3, 2026-11-14). It completes what Invalid-value quarantine above and CV-319 leave open. It changes no state, edge, risk class, Q policy or DL-068 disposal rule.

The closed states that Invalid-value quarantine lists by its transition edges are exactly `detected | secured | migrated | rebuilt | reset_to_default | restored | recovery_blocked | purged`, as the registered payload schema enumerates them.

**Producer.** The sole emitter is the Storage component `storage.value_quarantine.coordinator.v1`, the "storage invalid-value quarantine coordinator" that the `storage_quarantine_record` row of `Plans/storage_value_registry.json` names. A Storage reader or migration step that finds canonical bytes failing their registered schema or version reports the finding to the coordinator and stops using the value; it never appends this family itself. For each transition the order is exact: (1) for `detected` and `secured`, write the exact `raw.bin` and closed custody manifest under same-filesystem quarantine and synchronize file and parent, before any live-key mutation (the existing rule); (2) one redb transaction that compares-and-swaps `storage_quarantine_record` to the new state, appends the transition to `transition_receipts` and stores the frozen EventRecord as the durable pending event obligation in the same row's `event_obligation` member; (3) the Case L-2 append of that EventRecord as `durability_class=barrier` through the SP-286/CV-339 shared append owner; (4) SP-286 first-AppendReceipt custody through `storage.first_append_receipt.resolve.v2` (and `storage.first_append_receipt.resolve_full_value.v1` where DL-068's purge settlement needs the full value); (5) only then the live-key effect of `migrated`, `rebuilt`, `reset_to_default` or `restored`, or the DL-068 disposal after `purged`. A crash resumes the pending obligation or resolves the original receipt; it never re-copies raw bytes over a different capture, repeats a live-key mutation or purges twice. `event_obligation` holds the latest transition's frozen EventRecord, without the Storage-assigned `sequence_id`, `observed_at_utc` and `persisted_at_utc` that the append adds: it stays pending until SP-286 resolves that event's first AppendReceipt, a resumed append sends exactly that value, and only the next admitted transition's compare-and-swap replaces it.

**Identity.** `quarantine_id` is `qtn_` plus lowercase SHA-256 of the length-prefixed UTF-8 values `storage.value_quarantine/detect/v1`, lowercase hex of `storage_instance_id`, `source_family_id`, `source_locator_ref`, `raw_sha256` and the decimal occurrence, where the occurrence is 1 plus the number of `purged` records with the same source family, locator and raw hash, counted under the coordinator's exclusion. While a non-terminal record for those values exists, a re-detection resolves to it and mints nothing. Because the edge set is acyclic, one state occurs at most once per `quarantine_id`; the owner operation component is `storage.value_quarantine_changed:` + `quarantine_id` + `:` + state. Application scope uses CV-366's `application@1:{hex(server_id)}:{hex(component)}`; Project scope uses `storage-quarantine@1:{hex(server_id)}:{hex(component)}` with the `project~` base64url partition. `event_id` is `er_qtn_` plus lowercase SHA-256 of the length-prefixed values `storage.value_quarantine_changed/event/v1`, hex `storage_instance_id`, the scope partition and the component. Envelope scope follows CV-319's dual-scope rule; thread, run and attempt are null unless the quarantined source value belongs to that exact thread, when the envelope `thread_id` is that thread.

**Replay.** `replay_policy=dedupe_by_idempotency_key`; `projector_replay_only` is refused as `replay_only_not_appendable` before any effect. The semantic comparison excludes Storage-assigned `sequence_id`, `observed_at_utc` and `persisted_at_utc`. Same identity and digest returns the original receipt and result with zero effects; a different digest is `idempotency_conflict`; unavailable dedupe proof is `dedupe_unavailable`.

**Custody and redaction.** Payload and record carry hashes, redacted locators, bounded error metadata and refs only; raw bytes stay in quarantine custody, inherit their source's permissions, stay out of routine export and leave only through the protected explicit export. Every disclosure of the event or record rechecks viewer access, scope and the source's permission at read time; a viewer who cannot read the source value sees only that a value was quarantined. Backup and restore keep `storage_quarantine_record` under its mandatory-backup recovery anchor and restore the raw custody with it or report it unavailable; a restored record never re-runs a live-key effect. SP-2211 applies Jared's E8-5 B answer to S3B-Q1: thread or Project deletion keeps quarantined raw bytes until resolution, then deletes them through existing disposal authority; active holds continue protecting the bytes after resolution.

**Consumer and checkpoint.** The only consumer of these EventRecords is `reader.storage.value_quarantine_history@1.0.0`, the passive history behind the read-only quarantine state that Settings shows. It adopts SP-278 and DL-076's nine-field durable token exactly as SP-2200's reader does and stores no checkpoint. Startup recovery, protected diagnostics and export and the janitor read the canonical `storage_quarantine_record`, not the event, and need no event checkpoint.

**Compatibility and withdrawal.** Exact family, version and schema dispatch; unknown successors quarantine. Withdrawal sets a writer cutoff in the coordinator, drains or fences pending obligations through SP-286, keeps every record, raw custody and receipt under its own policy, and fences the history reader and its tokens. Withdrawal never releases, resets or purges a quarantined value.

**Numbers and timestamps.** The occurrence and every integer slot use CV-1100; `detected_at_utc` and Storage-assigned times use CV-1101 `date_time`; retained originals are read through SP-1101.

Oracle plan: ATS-2201. Native execution remains NOT_RUN.

```yaml
plan_unit_id: SP-2201
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: storage.value_quarantine_changed@2.0.0 has an exact emitter (storage.value_quarantine.coordinator.v1),
  custody-then-record-then-append-then-effect order under SP-286, a quarantine_id and per-state identity recipe,
  replay rules, read-time access checks, one passive SP-278 history reader and a writer-cutoff withdrawal protocol;
  thread or Project deletion follows the resolved-quarantine and hold rule in SP-2211 (E8-5 B).
gui_related: false
split_recommended: false
depends_on:
- SP-237
- SP-278
- SP-286
- CV-319
- CV-339
- CV-366
- DL-045
- DL-068
- DL-076
unblocks: []
acceptance_criteria:
- Only storage.value_quarantine.coordinator.v1 appends the family, after raw custody is synchronized and the record transition commits with its pending event obligation in the record's event_obligation member.
- quarantine_id converges on re-detection and a re-occurrence after purge takes the next occurrence; each state has one identity.
- projector_replay_only is refused; same identity and digest returns the original receipt; a different digest is idempotency_conflict.
- Every read of the event or record rechecks viewer access and source permission; raw bytes leave only by protected export.
- Thread or Project deletion follows SP-2211: keep raw bytes until quarantine resolution, then delete subject to holds.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-2201
risk_class: quarantine_event_identity_or_custody_drift
reasoning_tier: high
context_scope: event_authority_pnc019_s3b
implementation_surfaces:
- Plans/storage-plan.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-068
- Plans/storage-plan.md#SP-237
preserved_exact_tokens:
- storage.value_quarantine_changed
- storage.value_quarantine.coordinator.v1
- reader.storage.value_quarantine_history@1.0.0
- storage-quarantine@1
negative_constraints:
- No new state, edge, risk class, Q policy, admission or native proof; SP-2211 owns the signed deletion-custody rule.
- Do not infer premature purge or hold bypass; deleted-scope raw custody follows SP-2211.
owner_hints:
- Plans/storage-plan.md
```

ContractRef: ContractName:Plans/storage-plan.md#SP-237, ContractName:Plans/storage-plan.md#SP-278, ContractName:Plans/storage-plan.md#SP-286, ContractName:Plans/Contracts_V0.md#CV-366

#### SP-2211 - Deleted-scope quarantine custody after resolution (E8-5 B)

Jared answered S3B-Q1 with **B** in card E8-5, signed 2026-11-14 at 20:25 UTC: keep quarantined values until their quarantine is resolved, then delete; holds still apply. The signed-answer record and its SHA-256 are preserved by `reports/event-authority-20261114/decision-E8-5-application.json`. This rule supersedes SP-2201's previously unanswered deletion/custody question.

When a thread or Project is deleted, its quarantined raw bytes stay in their existing quarantine custody until the quarantine resolves. Scope deletion, its ordinary 24-hour content window, count/byte eviction, withdrawal and a restart cannot purge an unresolved quarantine. `detected`, `secured` and `recovery_blocked` are unresolved. Resolution follows the existing owner graph and its durable successful `migrated`, `rebuilt`, `reset_to_default` or `restored` outcome, including the original SP-286 first receipt and the required dependent effect; a request, a planned outcome, a caller flag or a `purged` label alone is not resolution proof.

Once resolution is established, the pending scope-deletion obligation deletes the quarantined raw bytes through the existing DL-068 disposal and `purged` settlement protocol, subject to the complete current hold union and the existing writer, custody, receipt and deletion gates. An active hold keeps those bytes even after resolution. Clearing a hold does not itself purge: the original owner revalidates the complete deletion and resolution custody before the admitted disposal step. There is no new retention clock or fresh grace period, and resolution does not restore the deleted thread's or Project's live content. A missing or ambiguous resolution receipt preserves the raw bytes and reports disposal unavailable.

The existing `storage_quarantine_record`, content-free tombstone and original receipts retain their own custody and policies; this rule neither deletes required audit authority with the raw bytes nor keeps resolved raw bytes indefinitely as an authority record. Backup and supported restore preserve unresolved or held raw custody and the pending deleted-scope obligation. Existing deletion/tombstone replay prevents an older restored image from disclosing a deleted resolved value or treating it as fresh live content. Read-time source permissions, scope and deletion checks remain SP-2201's; retaining raw custody grants no new disclosure or export permission.

Executable examples in ATS-2206 cover both thread and Project deletion: resolved and unheld raw bytes are deleted; unresolved raw bytes are kept; resolved held raw bytes are kept. Single-defect proposed-afterimage negatives refuse premature purge, purge despite a hold, and keeping unheld resolved raw bytes instead of completing the deletion. Missing original resolution-receipt custody has a separate negative while held bytes remain unchanged. These are deterministic contract examples, not native file-deletion or hold-exclusion proof.

```yaml
plan_unit_id: SP-2211
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  E8-5 B resolves S3B-Q1: deleting a thread or Project keeps its quarantined raw
  bytes until the quarantine resolves, then deletes them through the existing
  disposal protocol; active holds continue to keep the bytes after resolution.
gui_related: false
gui_classification_reason: Quarantine custody and deletion semantics without presentation changes.
depends_on:
- SP-2201
- SP-237
- SP-286
- DL-068
unblocks: []
acceptance_criteria:
- A deleted thread's or Project's unresolved quarantined bytes are preserved until durable owner resolution.
- Resolved unheld quarantined bytes are deleted under the existing scope-deletion and DL-068 disposal gates.
- Active holds preserve raw bytes after resolution; clearing a hold requires original-owner revalidation before disposal.
- Missing resolution custody preserves bytes and cannot authorize purge or disclosure.
- The executable examples have resolution, premature-purge and held-after-resolution witnesses for both scope kinds.
validation_surfaces:
- Plans/Automated_Testing_System.md#ATS-2206
- scripts/pm_s3bo_cases.py
- scripts/pm_s3bo_oracles.py
- reports/event-authority-20261114/decision-E8-5-application.json
risk_class: premature_quarantine_purge_or_hold_bypass
reasoning_tier: high
context_scope: event_authority_pnc019_s3bo_quarantine_deletion
implementation_surfaces:
- Plans/storage-plan.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- reports/event-authority-20261114/decision-E8-5-application.json
- Plans/storage-plan.md#SP-2201
preserved_exact_tokens:
- storage.value_quarantine_changed
- S3B-Q1
- E8-5
- recovery_blocked
negative_constraints:
- Do not purge unresolved or held quarantined raw bytes because their thread or Project was deleted.
- Do not change the existing lifecycle graph, add a retention clock or erase required audit authority.
- Do not infer a new disclosure permission, event admission or native execution result.
```

#### Application counts for queued runs and tool execution (DL-2597)

Application EventRecords of `run.background_enqueued`, `tool.execution_started` and `tool.execution_completed` retain `RP-RUNTIME-365D@1.0.0`. Each family counts its Application records in its own SP-349 Server-wide counterpart bucket, with a cap of 5,000,000 per Puppet Master Server and Storage instance, in addition to the policy’s 1,000,000 per actual Run. A record from one family consumes only its family’s Server allowance. Project records keep the policy’s per-Run and per-Project limits. All records retain the 365-day expiry from actual Run completion, successor compaction and existing holds.

### Case L-4. Storage I/O, aggregate lock/viewer, root continuity, and fallback

#### Closed operational vocabulary

Required identities are `bootstrap_root`, `logical_root`, `active_root`, stable random `storage_instance_id`, normalized-path `logical_root_fingerprint`, monotonic `root_generation`, `fallback_branch_id`, and exact `fallback_base`.

Closed `storage_access_mode` is `writer | viewer | blocked`. Closed minimum `storage_mode_reason` is:

`normal | lock_held | lock_indeterminate | unsupported_store_version | unsafe_filesystem_no_fallback | storage_io_exhausted | root_mismatch | root_unavailable | fallback_diverged`

The bootstrap binding is outside root-selection precedence; the in-root identity manifest carries instance/generation and optional fallback lineage. Raw local locators remain local/redacted.

SourceRef: `L018-C1`, `Case-L:L-018`

#### Storage-I/O taxonomy and failure gate

Closed `storage_io_class` is:

`interrupted | transient_busy | capacity_exhausted | quota_exhausted | read_only_media | permission_denied | device_unavailable | lock_conflict | integrity_failure | invalid_path`

`interrupted` retries the same syscall at most three immediate adapter attempts. `transient_busy` retries exactly once after 250 ms. Nothing else auto-retries; unknown maps fail-closed to `device_unavailable`.

Exhausted/nonretryable canonical I/O closes the global write gate, rejects new canonical writes/mutation-capable attempts, stops projectors/checkpoints/analytics/maintenance writers, retains an already-held lock, and enters validated viewer or blocked. No canonical event/receipt is buffered as pseudo-durable memory state. ENOSPC never deletes authority, active segments, backups, or safe points to continue. An optional 8 MiB diagnostic reserve is best effort only.

Explicit `Retry storage` probes writeability, root identity, versions, integrity, lock, and checkpoints before writer mode; blocked attempts do not auto-resume.

SourceRef: `L012-C1` through `L012-C4`, `Case-L:L-012`

#### Aggregate OS lock and viewer envelope

One aggregate canonical-store `pm.lock` per active root is held for the OS handle lifetime. Unix uses nonblocking exclusive `flock`; Windows uses `CreateFileW` plus nonblocking exclusive `LockFileEx`; result is `acquired | held | indeterminate | unsupported`. Unsupported/untrustworthy semantics route to unsafe-root handling.

PID, mtime, owner file, and heartbeat are diagnostics only. Heartbeat interval is 2 seconds and diagnostic stale threshold 10 seconds. A stale heartbeat never authorizes takeover while the OS lock is held. Takeover acquires OS lock first, then replaces/synchronizes owner diagnostics; the lock file is never deleted/renamed to seize authority.

Lock-conflict viewer is a frozen, manually refreshable compatible snapshot at one high-water mark. It starts no writer, migration, janitor, projector/checkpoint writer, analytics, compaction, backup, settings/history/session writer, agent/run/provider side effect, or external mutation. View-local state is visibly ephemeral. Mutation-capable commands remain discoverable but disabled with `storage_read_only`. Promotion is never automatic: close readers, rerun continuity/safety/version/integrity/generation checks, acquire lock, run recovery/migration, then start writers. Newer-store policy remains the metadata-only block above.

A writer degraded by I/O to viewer retains its owned lock until recovery/exit. A process that cannot establish a safe read snapshot is `blocked`, not an empty viewer.

SourceRef: `L014-C1` through `L014-C4`, `PD-L-04`, `Case-L:L-014`

#### Root continuity, relocation, and unsafe fallback

Probe before directory creation. Binding/candidate outcomes are deterministic:

- no binding plus absent/empty candidate: genuine first run after lock;
- matching instance: ordinary continuity;
- binding plus absent/empty candidate, different instance, missing prior volume, or corrupt identity: block/recovery, never initialize;
- populated markerless candidate: `legacy_unbound` viewer/recovery, never first run.

Mismatch offers use previous, choose, copy-and-switch, or strongly confirmed new instance. Relocation is copy-validate-switch: lock source/destination deterministically, freeze verified source boundary, stage destination, verify identity/checksums/versions/replay, promote, update bootstrap binding last, reopen/verify, and retain source as recovery copy. Crash selects the last verified binding or blocks; cross-volume rename atomicity is never assumed.

Unsafe fallback uses exactly `<bootstrap_root>/storage-fallbacks/<logical_root_fingerprint>/` after safety probe. Every canonical store and aggregate lock moves together. It is a detached branch with stable instance, unique branch ID, and exact `fallback_base`; cross-host exclusion is not claimed. Return is explicit fast-forward-only when logical root still equals base. Changed base closes local writes as `fallback_diverged`; automatic merge/overwrite is forbidden and both stores remain recoverable. Preserving logical, forking fallback as a new instance, or exporting both are explicit dispositions.

SourceRef: `L018-C1` through `L018-C3`, `L011-C1` through `L011-C3`, `Case-L:L-011`, `Case-L:L-018`

#### Approved fallback-divergence disposition owner contract

`PD-PROBE-L011-01 A/A/A/A/A` fixes three distinct owner actions. Their exact IDs are `cmd.storage.fallback.keep_logical_root`, `cmd.storage.fallback.fork_new_instance`, and `cmd.storage.fallback.export_both`. They are independently visible and independently permission-admitted; no generic `resolve_divergence` command, disposition enum dispatch, automatic merge, overwrite, authority inference, or cleanup shortcut is equivalent.

The divergence lifecycle is closed to `awaiting_disposition | applying_keep_logical_root | applying_fork_new_instance | applying_export_both | logical_root_selected | fork_candidate_ready | export_custody_complete | recovery_required`. `fallback_diverged` keeps local write admission closed. `logical_root_selected` is the only one of these commands that changes active bootstrap selection. `fork_candidate_ready` returns an inactive candidate and leaves the active bootstrap binding byte-for-byte unchanged. `export_custody_complete` is custody evidence only and leaves divergence/authority selection unchanged. Refusal or recoverable failure returns to `awaiting_disposition` or `recovery_required`, keeps writes closed, and preserves both roots.

Every command uses the common typed input envelope in `Plans/Contracts_V0.md#storage-fallback-divergence-command-envelopes`. It requires `command_id`, `idempotency_key`, `actor_ref`, command-specific confirmation, and all eight explicit compare-and-swap fields: `expected_storage_instance_id`, `expected_logical_root_fingerprint`, `expected_root_generation`, `expected_fallback_branch_id`, `expected_fallback_base_ref`, `expected_logical_head_sha256`, `expected_fallback_head_sha256`, and `expected_bootstrap_binding_sha256`. Every SHA-256 value is lowercase 64-hex. The handler re-reads and revalidates every component under the aggregate fallback lock, the logical-root lock when safely acquirable, and the maintenance lease; a compound digest or a consumer's cached availability state cannot replace any component.

Authority order is normative:

1. Validate the closed command variant and required fields; reject wrong-variant or unexpected fields.
2. Evaluate current authorization for that exact command ID and its command-specific confirmation. Visibility, a stale permission snapshot, or access to one sibling command grants no authority.
3. Resolve `(command_id, idempotency_key)`. The same canonical request digest returns the original result and owner receipt; a different digest is `idempotency_conflict` and mutates nothing.
4. Acquire the owner maintenance/lock boundary, prove `fallback_diverged`, and compare all eight current values with the supplied CAS values. Any mismatch is `state_changed`, releases newly acquired locks, and mutates neither root, binding, destination, nor receipt authority.
5. Persist crash-reconciliation intent before any mutation, execute only the selected operation, verify its postcondition, and finalize exactly one owner receipt. Startup converges to the pre-operation state with no success receipt or the verified post-operation state with the same receipt; it never guesses from mtime or partial output.

Operation semantics are exact:

- `cmd.storage.fallback.keep_logical_root` verifies the current logical root, records that fallback changes were not imported, selects the logical root by a binding-last crash-convergent transition, and retains the fallback at its verified head as a recovery copy. It never copies fallback bytes into, merges with, overwrites, or cleans the logical root.
- `cmd.storage.fallback.fork_new_instance` mints a new `storage_instance_id`, validates the fallback bytes and parent lineage, and returns `candidate_binding_ref` plus `candidate_bootstrap_binding_sha256` with `candidate_binding_state = inactive`. It does not update active bootstrap selection, logical-root bytes, or the active binding hash. A later explicit activation is a separate owner operation outside this command.
- `cmd.storage.fallback.export_both` additionally requires explicit `destination_ref` and non-secret `encryption_key_ref`. It captures the exact bytes of both verified source roots, writes an encrypted recovery-custody package, and verifies the package can reproduce every manifest length and SHA-256 before success. Its non-secret manifest records the package/root refs, byte lengths/hashes, encryption algorithm/version, and key ref but no key material, credential, token, or raw local path. Both source roots remain retained after success or failure; there is no automatic cleanup, deletion, import, binding change, or authority switch.

The typed result is `applied | replayed | refused | failed_recoverable`. `applied`/`replayed` require `reason_code=null` and the same durable `owner_receipt_ref`; refusal is limited to `invalid_request | permission_denied | confirmation_required | state_changed | idempotency_conflict | operation_in_progress | invalid_destination`, while recoverable failure is limited to `integrity_failure | storage_io_exhausted | encryption_unavailable | custody_verification_failed`. No failure makes either root disposable or reopens write admission.

`StorageFallbackResolutionReceipt` is the sole durable audit record for these commands. It carries `receipt_id`, `command_id`, `idempotency_key`, canonical request SHA-256, disposition, outcome/reason, actor ref, all eight observed CAS fields, before/after active binding SHA-256, before/after logical/fallback head SHA-256, retained logical/fallback refs, optional new instance/candidate binding fields, optional export package/manifest/key refs, `binding_changed`, `cleanup_performed=false`, and completion time. It contains no secrets or raw paths. These actions emit no `EventRecord`; in particular they do not register or produce `storage.fallback_reconciled` or any substitute event family.

Acceptance oracles:

- Altering any one CAS component returns `state_changed`, creates no successful receipt, and leaves both roots, active binding, and export destination unchanged.
- Keep-logical success changes only the governed selection/diagnostic metadata, leaves both captured heads recoverable, and imports zero fallback bytes.
- Fork success has a new instance with verified parent lineage, an inactive candidate binding, unchanged logical root and active bootstrap binding, and no automatic activation on restart.
- Export success decrypts/verifies to the exact captured bytes for both roots, exposes only non-secret manifest/key refs, changes neither source head nor binding, and performs no cleanup.
- Same-key/same-request retry returns the byte-equivalent result and same receipt; same-key/different-request is a no-mutation conflict. Crash cuts at every intent/copy/manifest/binding/receipt boundary converge to one verified outcome without duplicate receipt or action.
- Event-family inventory remains unchanged; the only durable audit artifact is the owner receipt.

ContractRef: ContractName:Plans/Contracts_V0.md#storage-fallback-divergence-command-envelopes, ContractName:Plans/storage-plan.md#root-continuity-relocation-and-unsafe-fallback, ContractName:Plans/Decision_Log.md#DL-033

### Case L-5. EventRecord persistence, legacy normalization, and dedupe

Contracts owns the EventRecord `2.0.0` envelope. Storage enforces:

- `scope_kind = application | project`; application requires `project_id = null`, project requires a non-empty project ID; no sentinel/fake project;
- `scope_partition = app` or `project~{base64url_no_pad(UTF8(project_id))}`;
- each persisted event family has closed `scope_policy = application_only | project_only | application_or_project | inherits_referenced_event`; unknown mapping quarantines;
- v1 EventRecord remains project-scope compatibility input and is not rewritten merely to add scope;
- new writers emit `2.0.0`, except the three families Contracts_V0 section 1.2.1 adopts at `3.0.0`; older writers do not mutate it.

Read-only inspection of an EventRecord `2.0.0` root requires a reader that validates `2.0.0`; a reader lacking that support refuses open rather than projecting a partial or best-effort view. Canonical lookup keys are `event_record_index.v2:{scope_partition}:{sequence_id_20}:{event_id}`, where application scope uses `app`, project scope uses `project~{base64url_no_pad(UTF8(project_id))}`, and `sequence_id_20` is zero-padded unsigned decimal. Key/value scope mismatch is corruption.

Legacy `EventEnvelopeV1` normalization uses the exact `{ts, seq, type, payload}` envelope plus admitted extensions, verified physical cursor/header, and registered family identity JSON pointers only. It MUST NOT use current time, random ID, mtime, absolute path, process, UI selection, or mutable session/account state. Conflicting identity candidates quarantine rather than choosing one. Define `canonical_ts` as UTC RFC 3339 with exactly nine fractional digits and trailing `Z`; RFC 8785-canonicalize `{ts: canonical_ts, seq, type, payload, extensions: recognized_extensions_sorted_by_name}` and take its lowercase SHA-256 as `legacy_digest`.

Every synthesized/copied field has this closed formula:

| EventRecord 2.0 field | Legacy normalization formula |
|---|---|
| `schema_id`, `schema_version` | constants `pm.event.v0`, `2.0.0` in the transient normalized view |
| `scope_kind`, `project_id` | apply registered `scope_policy`; project uses the conflict-checked registered candidate, application uses null, and missing/unknown required scope quarantines |
| `event_id`, `idempotency_key` | `legacy-event-v1:{legacy_digest}`; `legacy-envelope-v1:{legacy_digest}` |
| `event_type` | exact legacy `type` after registered compatibility-alias normalization; unregistered alias quarantines |
| `thread_id`, `run_id`, `node_id`, `attempt_id` | conflict-checked registered candidate or null |
| `actor_ref` | registered non-secret actor ref or reserved `pm.actor_ref/legacy-unknown` |
| `requested_account_ref`, `effective_account_ref` | registered non-secret ref or null |
| `occurred_at_utc` | `canonical_ts`; invalid/ambiguous legacy timestamp quarantines |
| `observed_at_utc` | verified header `observed_timestamp_ns` rendered identically, otherwise `occurred_at_utc` |
| `persisted_at_utc` | `observed_at_utc`; legacy read time is forbidden |
| `sequence_id` | verified header sequence when present and equal to legacy `seq`, otherwise legacy `seq`; disagreement quarantines |
| `producer_sequence_id` | null |
| `correlation_id` | registered correlation ref or `event_id` |
| `causation_event_id`, `parent_event_id` | registered candidate or null; never infer adjacency |
| `payload_schema_id` | registered compatibility payload schema for normalized `event_type`; missing registration quarantines |
| `payload`, `payload_ref` | payload unchanged after schema/no-secret validation; registered legacy ref or null |
| `redaction_profile` | `no_secrets`, or `redacted` only through a registered versioned transform; otherwise quarantine |
| `replay_policy` | constant `projector_replay_only` |
| `migration.*` | source ID `pm.event.envelope_v1`, null source version, migration ID `event-envelope-v1-to-event-record-v2@1`, and exact original `type` as compatibility event type |

Canonical MessagePack recursively orders maps by UTF-8 key bytes and uses shortest valid encodings with no NaN/infinity. Re-normalization of the same envelope, verified header/cursor, and registry revision yields identical canonical JSON/MessagePack/index/projection effect. Identity conflicts, invalid time, missing scope/payload schema, and unhandled secrets quarantine without checkpoint advance.

`projector_replay_only` is constructed only by compatibility replay from existing bytes; normal append rejects `replay_only_not_appendable`. It may atomically update owned rebuildable projections/checkpoints/index/mirrors only. It MUST NOT append seglog, mutate canonical values, dispatch work/commands/tools/providers/network, notify, charge usage, publish outbox, mutate safe points, or create another canonical event.

Global `event_id` and scoped `(scope_partition, event_type, idempotency_key)` identities are enforced for app-root lifetime. Same identity+semantic digest returns the original result; different digest is `idempotency_conflict`. Dedicated dedupe indexes are rebuildable accelerators with a verified tail checkpoint. Stale/absent/corrupt indexes synchronously catch up under writer lock or append fails `dedupe_unavailable`; no buffer/defer.

SourceRef: `EVT-01` through `EVT-07`, `Case-L:L-008`, `Case-L:L-009`, `Case-L:L-023`

### Case L-6. Safe-point, restore transaction, restore point, and required-MVP persistence

Storage owns persistence only; FileSafe/Worktree/Assistant Chat retain behavior ownership.

Canonical safe-point key is:

`sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}`

`safe_point.sp:{...}` is read-only copy-forward migration alias. `safe_point:<safe_point_id>` is lookup-only and resolves through a unique canonical identity; ambiguity is integrity failure. New writes use only `sp:`.

The machine registry must split/materialize distinct families for `safe_point_record`, `safe_point_restore_transaction`, and `restore_point_record`; critical safe-point/restore-transaction rows are launch-critical and may not remain in a deferred bundled permission row. Permission snapshot remains separately owner-routed. Restore-point persistence key is `rp:{project_id}:{restore_point_id}`; an optional safe-point ref is lineage only and cannot silently restore files.

Storage persists FileSafe transaction phases exactly:

`prepared | applying | verifying_target | committed | rolling_back | verifying_rollback | rolled_back | recovery_required`

Only verified `committed` and `rolled_back` resolve automatically. `recovery_required` retains mutation fence, transaction, safe-point, worktree, and blocked holds. Contracts owns outcomes/reason enums; storage MUST NOT record `restored_clean` without exact target digest or `restore_failed` without exact pre-restore rollback digest.

Snapshot manifests/blobs live content-addressed under the resolved storage root outside the worktree; events/values contain refs/hashes, never file bodies. Amended 2026-10-31 (DL-270, SP-337): snapshot blobs are objects in the BLAKE3 payload store's append-only pack files, reference-counted, with garbage collection honouring holds and backups; content-defined chunking applies to them. There is no separate blob store and no file per blob, and safe-point records keep payload refs and hashes only. Remote projects keep custody on the authorized remote with no silent local fallback. Safe-point hold refs include attempt, blocked episode, nonterminal restore transaction, preserved run, and legal hold.

Required-MVP storage family routing also includes these distinct materialized families and keys:

- per-file `editor_buffer_recovery_state` at `editor_state.v1:{project_id}:{file_path_hash}`;
- sibling project-wide `editor_workspace_state` at `editor_workspace_state.v1:{project_id}`; Final GUI's `editor_state:v1:{project_id}` is its read-only migration alias and MUST NOT route to the per-file family or contain unsaved buffer bytes;
- `hotreload_state` at `hotreload_state.v1:{project_id}`, with `hotreload_state:v1:{project_id}` read-only during migration;
- `onboarding_state` through SP-252's current session key/value and exact predecessor-key roster; its global legacy input requires unambiguous Project/session mapping and never authorizes replaying Project creation.

Storage prose is routing inventory until the machine registry owner materializes the rows; this section does not hand-author their closed value schemas. Required-family aliases are coordinator-owned copy-forward inputs, not lazy ordinary-writer rewrite-on-save rules.

SourceRef: `PD-RSP-01` through `PD-RSP-09`, `Case-L:L-006`, `Case-L:L-017`, `Case-L:L-020`, `Case-L:L-021`, `Case-L:L-022`, `Case-L:L-024`

### Case L-7. Required acceptance oracles

Owner acceptance is fixture/oracle based; prose or green governance alone is not runtime proof.

| Findings | Required oracle families |
|---|---|
| `L-001`, `L-002`, `L-003`, `L-016`, `L-025`, `L-031`, `L-032` | `FX-L001-*`, `FX-L002-*`, `FX-L003-*`, `FX-L016-*`, `FX-L025-*`, `FX-L032-*` from migration/backup planning; before/after target hash proves no mutation on refused open/preflight; command inventory proves diagnostics/retry do not expose generic repair/salvage mutation |
| `L-004`, `L-007`, `L-013`, `L-019`, `L-026`, `L-028`, `L-029`, `L-030` | `SEG-FX-001..018` and `SEG-OR-001..012`; bit flips, barrier faults, sequence leases, rotation/truncation/compaction cuts, survivor determinism, closed immutability, directory durability, truthful disclosure |
| `L-005`, `L-010`, `L-015`, `L-033` | `RET-*`, `ANCHOR-*`, `CMP-*`, `DEL-*`, `Q-*`; exact expiry/count/hold behavior, atomic anchor publication, generation recovery, deletion SLO, secured-before-reset and cap failure |
| `L-011`, `L-012`, `L-014`, `L-018` | closed-class I/O injection, two-process Unix/Windows races, complete viewer command inventory/direct-handler bypass, empty-known-root/relocation crash cuts, two-host fallback divergence |
| `L-008`, `L-009`, `L-023` | app/project scope schema/index round trips, two-implementation legacy golden bytes, dedupe catch-up/crash, replay-only side-effect spies at zero |
| `L-006`, `L-020`, `L-021`, `L-022`, `L-024` | `RSP-ATOMIC-*`, `RSP-EQUAL-*`, `RSP-INTEGRITY-*`, `RSP-RETENTION-*`, `RSP-KEY-*`, `RSP-REGISTRY-*`, `RSP-BASELINE-*`, `RSP-RP-*`, `RSP-CMD-*`, `RSP-CHAT-*` |

Mandatory global outcomes:

- no ordinary-open half-migrated/mixed restore state;
- no acknowledged ordinary group without its single data sync and in-segment watermark, and no barrier-class acknowledgement without a full flush; manifest and directory barriers apply at creation, rotation and structural changes (DL-270, SP-336);
- no mutation without a surviving synced safe-point/checkpoint/approval prerequisite;
- no sequence reuse; every gap has a closed reason;
- repeated recovery over identical bytes yields the same survivor set, IDs, manifest, and projection aftermath;
- no closed source-segment byte changes;
- no cleanup deletes held/anchored/referenced authority;
- no viewer or direct-handler path mutates durable/runtime/external state;
- no newer/incompatible/corrupt root is silently initialized or best-effort opened;
- no restore success/failure outcome is stronger than verified final equality;
- no registry/gate pass is reported as executed runtime durability proof.

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Release_Supply_Chain.md, PolicyRule:Decision_Policy.md§2

### SP-235 - Case L Migration Backup And Canonical Redb Recovery

```yaml
plan_unit_id: SP-235
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Storage admits stores only after version-ceiling and continuity checks; runs migration through a crash-decidable external journal, verified shared-boundary backup, exact arithmetic preflight, journal-derived bounded progress, last stamp, post-stamp verification, and the one durable registry receipt; keeps canonical non-rebuildable redb state recoverable through mandatory verified snapshots; and permits downgrade only through offline compatible whole-boundary restore with explicit data-loss disclosure.
gui_related: true
gui_classification_reason: Compatibility, migration, backup failure, corruption, and restore produce blocking startup/recovery states and exact user actions.
split_recommended: false
depends_on: [SP-048, SP-053, SP-133, SP-180, SP-182, SP-187, SP-191, SP-231]
unblocks: []
acceptance_criteria:
  - One-version-ahead redb, seglog, and EventRecord fixtures leave target hashes unchanged and enter blocked_newer_store.
  - Every migration crash cut converges to verified committed or verified rollback with exactly one receipt and no ordinary-open mixed state.
  - Fresh install has a verified baseline before mutation; corrupt meta never becomes first run.
  - Active-write backup and kill-mid-restore fixtures restore one verified shared boundary or retain the verified original.
  - Alias and disk-preflight fixtures are idempotent and mutate nothing on unsupported-old/insufficient-space outcomes.
  - The recovery sidecar enforces the exact required-free formula, ready/blocked reason and free-byte pairings, all twelve phases, paired byte counts, bounded step counts, preflight-only cancellation, and terminal receipt relationships.
  - Startup command inventory exposes only approved diagnostics/recovery actions and no generic user/support live repair, salvage, Doctor mutation, or bypass path.
validation_surfaces:
  - future Case L migration backup fixture suite
  - python3 scripts/pm-plan-index.py validate
risk_class: migration_backup_canonical_redb_recovery
reasoning_tier: high
context_scope: case_l_durable_state
implementation_surfaces: [Plans/storage-plan.md, Plans/storage_recovery_contracts.schema.json, Plans/storage_value_registry.json, Plans/Contracts_V0.md, Plans/Release_Supply_Chain.md]
node_compile_hint:
  mode: migration_backup_recovery_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-001, Case-L:L-002, Case-L:L-003, Case-L:L-016, Case-L:L-025, Case-L:L-031, Case-L:L-032, Case-L:PD-L-01..PD-L-06]
preserved_exact_tokens: [blocked_newer_store, StorageMigrationCoordinator, backup-before-any-migration-step, migration_preflight_result, migration_progress_snapshot, blocked_insufficient_space, data_loss_risk]
negative_constraints:
  - Do not in-place downgrade, try anyway, ordinary-open a mixed store, or describe canonical redb state as rebuildable.
  - Do not claim runtime backup or migration execution from plan validation.
owner_hints: [Plans/storage-plan.md]
```

### SP-236 - Case L SeglogFrameV2 Durability And Recovery

```yaml
plan_unit_id: SP-236
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  The exact Case L-2 SeglogFrameV2 first-writer profile defines a packed 48-byte prefix, eight-element header, uncompressed full EventRecord payload and canonical MessagePack; it independently protects framing, header metadata, and payload; resynchronizes only through fully validated candidates; acknowledges only after the group's single segment sync makes its commit frame durable (amended 2026-11-01, DL-270, SP-336, SP-347), with manifest and directory durability at structural changes and SP-286 custody following; never reuses sequence IDs; and converges rotation, truncation, recovery, janitor, and compaction through deterministic intents while disclosing every canonical-history gap and rebuilding projections from the survivor set.
  Amended 2026-10-31 (DL-270): SP-336 acknowledges an ordinary group after one data sync of its segment, keeps the
  watermark in the segment, syncs the manifest at rotation, gives barrier-class events a full flush, and creates
  stores atomically.
  SP-1100 preserves the exact physical numeric/profile domain and original payload bytes; CV-1100 qualifies only the selected semantic preimage, and SP-1101 authenticates frozen original-recipe selection for retained reads and retries.
gui_related: true
gui_classification_reason: Integrity loss and recovery create persistent blocked/read-only disclosure and recovery-report actions.
split_recommended: false
depends_on: [SP-025, SP-026, SP-027, SP-028, SP-131, SP-139, SP-179, SP-180, SP-200, SP-230]
unblocks: []
acceptance_criteria:
  - Exact prefix offsets and independent CRC vectors, shortest type-preserving MessagePack, full required-null envelope, numeric/cap refusal, strict identity checks, and unsupported/resource scan stops satisfy the Case L-2 first profile.
  - Normative byte closure grants no native codec, I/O, lock, fsync, recovery, integrity-producer adoption or depth/readiness pass.
  - Payload/framing bit flips in active and closed segments yield the exact documented loss unit and identical survivors on rerun.
  - No ordinary group reports success before its one data sync with the watermark in the segment (full flush for barrier-class events), and SP-286 durable first-receipt custody. Parent-directory synchronization applies at creation, rotation and structural changes, with no per-group manifest sync (DL-270, SP-336).
  - Safe-point/checkpoint/approval barrier fault injection proves no downstream mutation without a surviving synced receipt.
  - Rotation, truncation, janitor, and compaction crash cuts converge with one semantic recovery episode and unchanged closed-source hashes.
  - Checkpoints never use timestamps and rebuilt projections with a hole remain health degraded with exact provenance.
validation_surfaces:
- Plans/seglog_frame_v2_wire_fixtures.json
- reports/event-authority-20260911/step-08-wire-validation.md
  - future Case L seglog durability recovery fixture suite
  - python3 scripts/pm-plan-index.py validate
risk_class: seglog_durability_recovery_drift
reasoning_tier: high
context_scope: case_l_seglog_recovery
implementation_surfaces: [Plans/storage-plan.md, Plans/Contracts_V0.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint:
  mode: seglog_frame_v2_recovery_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-004, Case-L:L-007, Case-L:L-013, Case-L:L-019, Case-L:L-026, Case-L:L-028, Case-L:L-029, Case-L:L-030, Case-L:SEG-D-001..SEG-D-029]
preserved_exact_tokens: [SeglogFrameV2, PMSEGR2, prefix_crc32, commit watermark, survivor_prefix_sha256]
negative_constraints:
  - Do not claim one-record loss without a validated next boundary or modify closed segments in place.
  - Do not acknowledge on write or buffer flush alone.
owner_hints: [Plans/storage-plan.md]
```

### SP-1100 - Exact Storage Numbers And Physical Domains

```yaml
plan_unit_id: SP-1100
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: |-
  The canonical EventRecord MessagePack integer representation is the existing signed/unsigned exact range −2^63 through 2^64−1, with minimal type-preserving widths; physical sequence/generation and owner-defined checkpoint/receipt uint fields retain 0 through 2^64−1. A source field with a broader logical schema remains valid source data when this physical route is unavailable. General EventRecord floats are finite IEEE754 values, retain float type even when integral, retain signed zero, and use float32 only with exact value and zero-sign preservation, otherwise float64. SP-278’s uint-only binding codec and CV-366’s app physical profile remain separate, exact selected profiles. Canonical stored byte decoding rejects alternate/nonminimal tags, duplicate/unordered keys, forbidden tags, invalid Unicode and trailing values according to that selected profile. Payload-pack IDs and byte sizes cover the actual exact original media/profile bytes, never a newly normalized substitute.
  CV-1100 supplies current integer-token/type admission separately from the physical codec and separately from historical validation. Keep sequence_id, segment_generation, selected_segment_generation, manifest_generation, recovery_epoch and any owner-declared uint64 receipt/checkpoint/count/offset/byte-size fields exact; a field's inclusion in a joined witness does not impose a JCS range. Byte arithmetic is checked in its declared domain before allocation or publication, and :020 key padding is unchanged. Source schemas with broader mathematical domains are never capped by this route. SP-1101 selects the authenticated original profile for retained values, including CV-366's distinct declared-binary and float64 profile.
  The shared reference helper and corpus are bounded static codec evidence only. They supply no native parser/resource qualification, Storage metadata assignment, CURRENT/manifest authority, append, durability, custody, payload admission or Event Authority clearance.
gui_related: false
gui_classification_reason: Defines exact numbers, byte profiles and original recipe custody; no visual presentation.
depends_on:
- SP-026
- SP-236
- CV-1100
unblocks: []
acceptance_criteria:
- Storage uint64 fields include 2^53+1, 2^60, 2^63 and 2^64-1 without float narrowing; physical integer endpoints
  and overflow are checked exactly.
- EventRecord MessagePack preserves integral float type and positive/negative zero, with minimal lossless float32
  or float64.
- Selected profile rejects nonminimal/forbidden tags, duplicate/unordered maps, invalid Unicode and trailing data;
  app and SP-278 profiles retain their distinct restrictions.
- Payload sizes and hashes use exact original selected media/profile bytes, including retained payloads.
validation_surfaces:
- python3 scripts/pm_event_numbers.py --self-test
- Plans/event_number_recipe_corpus.json
- python3 scripts/pm-plan-index.py validate
risk_class: numeric_identity_or_retained_recipe_drift
reasoning_tier: high
context_scope: event_authority_shared_number_recipe_contract
implementation_surfaces:
- Plans/storage-plan.md
- scripts/pm_event_numbers.py
- Plans/event_number_recipe_corpus.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/surveys/NUMRULE/REPORT.md#4-proposed-owner-rule
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- SP-1100
negative_constraints:
- No global numeric ceiling, alternate hash domain, envelope field, registry service, family admission or native
  proof.
- No rehash, restamp, backfill, current-then-legacy fallback or fabricated original custody.
owner_hints:
- Plans/storage-plan.md
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-1100, ContractName:Plans/Contracts_V0.md#CV-339, ContractName:Plans/storage-plan.md#SP-236, ContractName:Plans/storage-plan.md#SP-1101

### SP-237 - Case L Retention Compaction Deletion And Quarantine

```yaml
plan_unit_id: SP-237
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Structured storage-owned retention policies define exact windows, cardinalities, holds, janitor budgets, and fail-safe unknown-policy behavior; safe-point recovery anchors survive unresolved blocks; compaction publishes a verified immutable successor generation through CURRENT; thread/project deletion has explicit logical and physical outcomes; and invalid values are durably quarantined before any governed reset, rebuild, migration, or replacement.
gui_related: true
gui_classification_reason: Retention settings, legal holds, deletion status, and quarantine recovery require user-visible protected surfaces.
split_recommended: false
depends_on: [SP-028, SP-135, SP-137, SP-138, SP-139, SP-180, SP-182, SP-200, SP-231, DL-401, DL-415, DL-416, DL-417, DL-418, DL-419, DL-420, DL-421, DL-453, DL-454, DL-455, DL-456, DL-457, DL-458, DL-459, DL-460, DL-461, DL-462, DL-463, DL-464, DL-695]
unblocks: []
acceptance_criteria:
  - DL-453 keeps 47 further histories permanently under RP-AUTHORITY-INDEFINITE with no new allowance; DL-456 keeps four session-prompt histories with their target chat and DL-458 keeps a cross-chat revoke until its last affected chat under RP-CHAT-THREAD-LIFETIME; DL-459 keeps two Browser reader checkpoints under RP-PROJECTION-3GEN; DL-461 and DL-462 keep two FileSafe application proofs permanently under RP-AUTHORITY-INDEFINITE with the scoped deletion rule.
  - DL-454, DL-455, DL-457, DL-460, DL-463 and DL-464 each have a distinct 2,000,000-record instance policy for only their exact application types; first-durable-save anchors keep 90 days (DL-454) or 2555 days; only expired unprotected records can free room, otherwise new records are refused.
  - DL-454 Project editions share the existing RP-TELEMETRY-90D allowance with its first-save clock; DL-455 and DL-457 Project editions share the existing RP-OPERATIONAL-2555D allowance under the Project first-save anchor adapter; retry, reprocessing, recovery and restore never reset any third-sitting clock.
  - The Project first-save anchor adapter covers exactly the 19 DL-455 Project-eligible types and the Project edition of planning.question_budget_exhausted; a Project forge.pipeline.started saved at T0 expires at T0 + 220752000 seconds even if the pipeline never finishes; a refusal result independently saved at T0 anchors its later-saved entry at T0; every other RP-OPERATIONAL-2555D member keeps its own anchor; the policy object is unchanged and each Project keeps one 2,000,000-record count under it.
  - DL-401 and DL-415 bind RP-TELEMETRY-90D creation to the original first successful restart-surviving save; retry, reprocessing and recovery never reset its 90-day clock.
  - DL-416 through DL-421 each have a distinct 2,000,000-record instance policy for only their exact no-project types; original completion anchors keep 2555 days and first durable-save anchors keep 90 days; only expired unprotected records can free room, otherwise new records are refused.
  - DL-421 preview membership requires a separate exact-type owner scope confirmation; the current approved preview policy has zero eligible members and three explicitly open confirmations.
  - Expiry/cardinality fixtures choose the same eligible set and never select held/anchored/referenced authority.
  - An unresolved restore-required block older than 90 days retains its safe point, blobs, worktree refs, and recovery receipts.
  - Compaction crash cuts yield exactly one CURRENT-selected generation, complete target indexes/checkpoints, and unchanged semantic identities.
  - Thread/project deletion fixtures meet logical-hide and physical-purge rules without affecting unrelated app/project records.
  - A retried failed deletion is admitted only as failed -> logically_hidden after revalidating holds, tombstone, scope, storage-writer posture and purge/compaction authority (DL-695); a retry to requested, purge_pending or purged, or with that revalidation missing or failed, is refused and the record stays failed.
  - Invalid critical values never reset or cap-evict before exact-byte custody; resettable/derived fixtures follow their closed outcomes.
  - Storage and Retention settings accept longer windows, reject values below owner minima, expose holds read-only, and route hold mutation through the protected command.
validation_surfaces:
  - future Case L retention compaction quarantine fixture suite
  - python3 scripts/pm-plan-index.py validate
risk_class: retention_compaction_recovery_loss
reasoning_tier: high
context_scope: case_l_retention_compaction
implementation_surfaces: [Plans/storage-plan.md, Plans/storage_value_registry.json, Plans/FileSafe.md]
node_compile_hint:
  mode: retention_compaction_quarantine_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-005, Case-L:L-010, Case-L:L-015, Case-L:L-033, Case-L:PD-L005-01..PD-L033-03, Plans/Decision_Log.md#DL-401, Plans/Decision_Log.md#DL-415, Plans/Decision_Log.md#DL-416, Plans/Decision_Log.md#DL-417, Plans/Decision_Log.md#DL-418, Plans/Decision_Log.md#DL-419, Plans/Decision_Log.md#DL-420, Plans/Decision_Log.md#DL-421, Plans/Decision_Log.md#DL-453, Plans/Decision_Log.md#DL-454, Plans/Decision_Log.md#DL-455, Plans/Decision_Log.md#DL-456, Plans/Decision_Log.md#DL-457, Plans/Decision_Log.md#DL-458, Plans/Decision_Log.md#DL-459, Plans/Decision_Log.md#DL-460, Plans/Decision_Log.md#DL-461, Plans/Decision_Log.md#DL-462, Plans/Decision_Log.md#DL-463, Plans/Decision_Log.md#DL-464, Plans/Decision_Log.md#DL-695]
preserved_exact_tokens: [retention_policy_ref, storage.legal_hold.manage, CURRENT, recovery_unavailable, Q-CRITICAL]
negative_constraints:
  - Do not infer destructive retention from prefix, path, filename, or mtime.
  - Do not call validators or registry presence runtime retention/compaction proof.
owner_hints: [Plans/storage-plan.md]
```

### SP-238 - Case L Storage IO Admission And Recovery

```yaml
plan_unit_id: SP-238
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Canonical storage I/O uses a closed storage_io_class taxonomy, exact bounded retry budgets, write-site-specific ENOSPC/EDQUOT aftermath, fail-closed canonical-write admission, validated viewer-or-blocked degradation with owned-lock retention, and explicit recovery without memory pseudo-durability or automatic blocked-agent resume.
gui_related: true
gui_classification_reason: Storage exhaustion produces a visible read-only/blocked state and explicit recovery actions.
split_recommended: false
depends_on: [SP-131, SP-180, SP-181, SP-187]
unblocks: []
acceptance_criteria:
  - Every named write site maps injected OS errors to one class, exact retry count, and exact final access mode.
  - ENOSPC at seglog, redb, checkpoint, safe point, rotation, migration, and projection sites yields no partial success or unsafe follow-on mutation.
  - Exhausted canonical I/O retains an already-held lock and admits no new mutation-capable attempt.
  - Recovery revalidates identity, integrity, version, lock, and checkpoints before writer mode; blocked attempts remain blocked.
validation_surfaces: [future Case L storage I/O fault fixture suite]
risk_class: storage_io_aftermath_drift
reasoning_tier: high
context_scope: canonical_storage_io
implementation_surfaces: [Plans/storage-plan.md, Plans/Executor_Protocol.md, Plans/FinalGUISpec.md]
node_compile_hint:
  mode: storage_io_taxonomy_and_degradation
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-012, Case-L:L012-C1..L012-C4]
preserved_exact_tokens: [storage_io_class, ENOSPC, EDQUOT, 250 ms, storage_io_exhausted]
negative_constraints:
  - Canonical writes are not buffered and later represented as durable.
  - Consumers cannot broaden nonretryable classes.
owner_hints: [Plans/storage-plan.md]
```

### SP-239 - Case L Aggregate Lock And Viewer Envelope

```yaml
plan_unit_id: SP-239
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  The aggregate canonical-store pm.lock uses handle-lifetime OS authority with diagnostic heartbeat, OS-lock-first stale takeover, Unix flock and Windows LockFileEx parity, a complete frozen/manual-refresh viewer envelope, direct-handler storage gating, and explicit full-revalidation promotion.
gui_related: true
gui_classification_reason: Lock conflict and promotion govern visible viewer state, disabled actions, refresh, and recovery copy.
split_recommended: false
depends_on: [SP-129, SP-134, SP-180, SP-187, SP-238]
unblocks: []
acceptance_criteria:
  - Two racing processes on each supported adapter produce exactly one writer.
  - Stale diagnostics never authorize takeover while the OS lock is held.
  - Viewer starts no writer-capable subsystem and every mutating command/direct handler reports storage_read_only.
  - Promotion closes viewers and reruns every startup gate before enabling writer services.
validation_surfaces: [future Case L storage lock viewer fixture suite]
risk_class: storage_lock_split_brain
reasoning_tier: high
context_scope: aggregate_storage_lock_and_viewer
implementation_surfaces: [Plans/storage-plan.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md]
node_compile_hint:
  mode: aggregate_storage_lock_and_viewer_envelope
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-014, Case-L:L014-C1..L014-C4]
preserved_exact_tokens: [pm.lock, flock, LockFileEx, storage_read_only, Try write mode]
negative_constraints:
  - Diagnostic metadata is not lock authority.
  - Viewer promotion is never automatic and never authorizes newer-store access.
owner_hints: [Plans/storage-plan.md]
```

### SP-240 - Case L Root Continuity Relocation And Fallback Branch

```yaml
plan_unit_id: SP-240
unit_type: requirement
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Startup proves storage continuity with an out-of-root bootstrap binding and stable in-root identity before creation; mismatches fail closed; relocation is copy-validate-switch with binding update last and source retention; and unsafe fallback is one deterministic detached exact-base branch whose divergence exposes only three independently admitted explicit-CAS owner commands for logical-root selection, inactive-candidate fork, or exact-byte encrypted dual-root custody, with no automatic merge, overwrite, activation, cleanup, or EventRecord.
gui_related: true
gui_classification_reason: Root mismatch, relocation, fallback, and divergence require startup recovery and persistent attention surfaces.
split_recommended: false
depends_on: [SP-015, SP-129, SP-132, SP-133, SP-187, SP-191, SP-239]
unblocks: []
acceptance_criteria:
  - Known prior state plus an empty selected root never initializes silently.
  - Relocation crash cuts select the verified source/destination or block and preserve the source.
  - All fallback stores/locks move together and carry unique branch plus exact base identity.
  - Two-host changed-base reconciliation closes writes and preserves both stores without automatic merge/overwrite.
  - All eight explicit CAS components are revalidated owner-side; any changed component mutates no root, binding, destination, or successful receipt.
  - Fork returns an inactive candidate and leaves active bootstrap selection unchanged; export decrypts/verifies exact source bytes and cleans up neither source.
  - Idempotent retry returns the same owner receipt, and no fallback-divergence disposition emits or registers an EventRecord.
validation_surfaces: [future Case L root continuity fallback fixture suite]
risk_class: storage_root_orphan_and_fallback_divergence
reasoning_tier: high
context_scope: root_continuity_and_fallback
implementation_surfaces: [Plans/storage-plan.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md, Plans/Commands_System.md]
node_compile_hint:
  mode: storage_root_continuity_and_fallback_branch
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-011, Case-L:L-018, Case-L:L011-C1..L018-C3, Case-L:PD-PROBE-L011-01-A/A/A/A/A]
preserved_exact_tokens: [storage_instance_id, root_generation, fallback_branch_id, fallback_base, fallback_diverged, cmd.storage.fallback.keep_logical_root, cmd.storage.fallback.fork_new_instance, cmd.storage.fallback.export_both]
negative_constraints:
  - Root precedence cannot replace continuity proof.
  - Fallback never claims cross-host exclusion or automatic merge.
  - Fork cannot switch active bootstrap selection, export cannot clean either source, and owner audit cannot mint a new EventRecord family.
owner_hints: [Plans/storage-plan.md]
```

### SP-241 - Case L EventRecord Scope Legacy And Dedupe Persistence

```yaml
plan_unit_id: SP-241
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Storage persists EventRecord 2.0 with explicit application/project scope partitions, globally unique event IDs, scoped store-lifetime idempotency, fail-closed dedupe-index catch-up, deterministic in-memory-only EventEnvelopeV1 normalization, and a projector_replay_only envelope that can mutate only owned rebuildable projections atomically.
gui_related: false
gui_classification_reason: This unit defines event persistence, replay, normalization, and dedupe rather than presentation.
split_recommended: false
depends_on: [SP-230, SP-231, CV-309]
unblocks: []
acceptance_criteria:
  - App/project scope fixtures validate/index without fake project identities and reject every invalid cross-field pair.
  - Two independent normalizers emit byte-identical legacy EventRecord/index/projection results and never change source bytes/tail.
  - Every synthesized legacy field matches the closed formula table; conflicting identity, scope, payload-schema, time, or secret inputs quarantine without checkpoint advance.
  - Dedupe catch-up/crash fixtures keep one canonical append and return the original result; unavailable catch-up appends nothing.
  - Replay-only side-effect spies remain zero and projector/checkpoint writes commit atomically once.
validation_surfaces:
  - future Case L EventRecord fixture suite
  - python3 scripts/pm-plan-index.py validate
risk_class: eventrecord_scope_legacy_dedupe_drift
reasoning_tier: high
context_scope: eventrecord_persistence_v2
implementation_surfaces: [Plans/storage-plan.md, Plans/Contracts_V0.md, Plans/event_record.schema.json, Plans/storage_value_registry.json]
node_compile_hint:
  mode: eventrecord_v2_persistence_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-008, Case-L:L-009, Case-L:L-023, Case-L:EVT-01..EVT-07]
preserved_exact_tokens: [scope_kind, scope_partition, projector_replay_only, dedupe_unavailable, legacy-event-v1]
negative_constraints:
  - Do not invent a fake project, rewrite legacy bytes on ordinary open, or admit replay-only through normal append.
  - Do not use timestamps for ordering or dedupe.
owner_hints: [Plans/storage-plan.md, Plans/Contracts_V0.md]
```

### SP-242 - Case L Safe Point Restore Transaction And Restore Point Storage

```yaml
plan_unit_id: SP-242
unit_type: storage_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  Storage owns the canonical sp key, read-only legacy aliases, content-addressed snapshot custody, launch-critical safe-point and restore-transaction persistence, nonterminal transaction holds/restart phases, reference-based retention anchors, and the rp restore-point persistence namespace while FileSafe, Worktree, Contracts, and Assistant Chat retain mechanics, outcome, baseline, and product-lifecycle ownership.
gui_related: true
gui_classification_reason: Persisted restore/recovery state and restore-point availability drive visible recovery and branch actions.
split_recommended: false
depends_on: [SP-144, SP-170, SP-200, SP-207, SP-231, F2-189]
unblocks: []
acceptance_criteria:
  - New writes use only canonical sp identity; aliases resolve/copy-forward uniquely or fail closed.
  - Critical safe-point and restore-transaction families are materialized and no mutation path depends on a deferred bundled row.
  - Nonterminal restore restart ends at verified target/rollback or recovery_required with holds/fence intact.
  - Storage never records restored_clean or restore_failed without the Contracts/FileSafe-owned equality proof.
  - Restore-point records branch conversation state without silently restoring files and remain separate from runtime safe points.
validation_surfaces:
  - future Case L restore safe-point fixture suite
  - python3 scripts/pm-plan-index.py validate
risk_class: safe_point_restore_storage_drift
reasoning_tier: high
context_scope: safe_point_restore_persistence
implementation_surfaces: [Plans/storage-plan.md, Plans/storage_value_registry.json, Plans/FileSafe.md, Plans/assistant-chat-design.md]
node_compile_hint:
  mode: safe_point_restore_storage_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-006, Case-L:L-010, Case-L:L-020, Case-L:L-021, Case-L:L-022, Case-L:L-024, Case-L:PD-RSP-01..PD-RSP-09]
preserved_exact_tokens:
  - "sp:{run_id}:{node_id}:{attempt_id}:{safe_point_id}"
  - recovery_required
  - "rp:{project_id}:{restore_point_id}"
negative_constraints:
  - Do not duplicate FileSafe restore mechanics, Worktree baseline effects, Contracts outcome enums, or Chat restore-point lifecycle in storage.
  - Do not treat safe points and restore points as one family.
owner_hints: [Plans/storage-plan.md, Plans/FileSafe.md]
```

### SP-243 - Case L Required MVP Storage Family Routing

```yaml
plan_unit_id: SP-243
unit_type: schema_contract
status: accepted
owner_doc: Plans/storage-plan.md
canonical_text: >-
  The machine storage registry must materialize migration receipt, editor buffer recovery, editor workspace state, hotreload state, onboarding state, safe-point record, safe-point restore transaction, restore-point record, dedupe indexes/checkpoint, retention/anchor/maintenance/quarantine/deletion records, and truthful recovery/retention dispositions before any build path depends on them; storage prose remains routing inventory rather than a peer value schema.
gui_related: false
gui_classification_reason: This unit routes backend machine registry authority and does not define GUI presentation.
split_recommended: false
depends_on: [SP-231, SP-235, SP-237, SP-241, SP-242]
unblocks: []
acceptance_criteria:
  - Every required family has exactly one machine registry row, canonical key, closed materialized value schema, owner, producer/consumer, migration, recovery, retention, and redaction disposition.
  - Compatibility keys are read-only aliases and are never another row's canonical write key.
  - Every critical family exists, is materialized, and is launch-critical; no mixed-owner bundled row remains.
  - Registry v2 structured retention and recovery metadata validates without changing storage behavior authority.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-implementation-readiness.py self-test
risk_class: required_mvp_storage_registry_omission
reasoning_tier: high
context_scope: case_l_registry_owner_routing
implementation_surfaces: [Plans/storage-plan.md, Plans/storage_value_registry.schema.json, Plans/storage_value_registry.json]
node_compile_hint:
  mode: case_l_required_storage_family_routing
  create_worknodes: false
  create_nodeseeds: false
source_lineage: [Case-L:L-002, Case-L:L-003, Case-L:L-005, Case-L:L-008, Case-L:L-010, Case-L:L-015, Case-L:L-017, Case-L:L-021, Case-L:L-023, Case-L:L-033]
preserved_exact_tokens: [pm.storage_value_registry.v2, migration_receipt, safe_point_record, retention_policy_ref, recovery_disposition]
negative_constraints:
  - Do not hand-edit generated shards/evidence or claim runtime proof from registry validation.
  - Do not let prose-only templates become implementation authority.
owner_hints: [Plans/storage-plan.md, Plans/storage_value_registry.json]
```
