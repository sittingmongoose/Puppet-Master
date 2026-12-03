# Shard 017: Addendum — Managed planning paths at GitHub promotion (2026-12-02)

Source: `Plans/GitHub_Integration.md`

Source lines: L2755-L2759

Source SHA256: `e744aaf7348f8a543927023ee11b9c28aa19313d53ca00e51ae29ea04185752e`

---

## Addendum — Managed planning paths at GitHub promotion (2026-12-02)

GI-031 uses W-096 admission before pushing or creating or updating a pull request, including when the source already exists or no commit was made in this invocation. Local finalization receipts alone do not admit an outgoing range. The existing merge_or_promotion_receipt carries managed_path_admission for the exact publishing target and outgoing range, including a block or refusal.

ContractRef: ContractName:Plans/GitHub_Integration.md#GI-031, ContractName:Plans/WorktreeGitImprovement.md#W-096
