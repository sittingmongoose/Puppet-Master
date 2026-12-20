# Shard 129: Stream C closure fixes addendum (2026-11-26)

Source: `Plans/Contracts_V0.md`

Source lines: L58852-L58868

Source SHA256: `ebf8c2ab6f3392d350542f4fb5b11d71c818fce0a7c4d7853cd3b1c556df0b88`

---

## Stream C closure fixes addendum (2026-11-26)

### Concern record envelope, references, and redaction fields

These required fields complete the [ConcernRecord field table](#concern-record-family-lifecycle-and-deferred-visibility).

| Field | Requirement |
| --- | --- |
| `schema_id` | Required; const `pm.storage_value.concern_record.v1`. |
| `record_id` | Required; non-empty string. Storage record identity. |
| `record_kind` | Required; const `concern`. |
| `revision` | Required; integer, at least 1; the first record is revision 1. |
| `creator_ref` | Required; `pmref:<kind>:<id>` string (8-320 chars). The actor or validator that raised the concern. |
| `subject_ref` | Required; `pmref:<kind>:<id>` string (8-320 chars). |
| `artifact_refs[]` | Required; 0-64 unique `pmref:<kind>:<id>` string (8-320 chars)s. Runtime artifacts, nodes, packages, seams, route/open subjects or external resources affected beyond the primary `scope_ref`. |
| `summary` | Required; `pmref:<kind>:<id>` string (8-320 chars). The summary text is held behind the ref, because the record is `secret_refs_only`. |
| `redaction_profile` | Required; const `secret_refs_only`. |
