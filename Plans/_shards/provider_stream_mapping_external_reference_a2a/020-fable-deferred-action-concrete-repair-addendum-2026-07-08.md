# Shard 020: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/Provider_Stream_Mapping_External_Reference_A2A.md`

Source lines: L2230-L2236

Source SHA256: `fdadc0b628cf8f0b0ba8416b69cd593bb1fe4f45aa8c27e00b2820430c1bd326`

---

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime provider-stream rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-bbe24dbaee588f11b4a55c4d`: reserved diagnostic categories now consume the versioned `ProviderDiagnosticDetailsV1` schema slot, exposing runtime `attempt_id` and provider continuity fields without adding V0 event types.
- Repairs `sfk-e98bc6a59c457b5cf85d8d99`: raw P5 continuity/recovery audit prose has been converted into normative provider-stream continuity requirements tied to `ProviderDiagnosticDetailsV1`.
- Repairs `sfk-f343634c482c449df4c8d04f`: `approval_scope_key` is the PS-113 approval scope key (`Plans/Permissions_System.md` PS-113), which supersedes the earlier spelling `approval:{project_id}:{policy_axis}:{target_hash}:{operation_class}`. The real Project, operation class and policy axis are the `s`, `f` and subject-axis members, and the normalized target identity enters the lowercase hex SHA-256 subject digest `sh`, so the key changes when project, policy axis, target, or operation class changes. Provider bridges carry the key Permissions derived and never compute one themselves.
