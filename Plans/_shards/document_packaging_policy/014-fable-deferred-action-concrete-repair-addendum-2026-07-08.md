# Shard 014: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/Document_Packaging_Policy.md`

Source lines: L1746-L1751

Source SHA256: `627dd78cf22d4e949f61ba7f976a13154d52a96d75d1385ca52cf67126eb39de`

---

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime packaging-policy rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-803c53af977a001393cd07fc`: SSOT naming contradictions are not permanent policy. Each contradiction row must name `resolution_owner_doc`, `resolution_due_phase`, and `current_status`. Until resolved, consumers must use owner-doc names from `Plans/00-plans-index.md` over examples in packaging prose.
- Repairs `sfk-2ebbc3349354d2a57460398b`: packaging validation failure uses exit code `42`, error shape `{error_code, message, failed_rule_id, document_path, partial_outputs[]}`, and rollback rule "delete temp outputs; never overwrite previous packaged output until all checks pass."
