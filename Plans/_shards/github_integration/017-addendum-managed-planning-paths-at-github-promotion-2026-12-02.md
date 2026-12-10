# Shard 017: Addendum — Managed planning paths at GitHub promotion (2026-12-02)

Source: `Plans/GitHub_Integration.md`

Source lines: L2826-L2830

Source SHA256: `baf2a6718a99ccc84f99bb75334ca514c48cd0527c6d3529b177c15c5176edb6`

---

## Addendum — Managed planning paths at GitHub promotion (2026-12-02)

GI-031 uses W-096 admission before pushing or creating or updating a pull request, including when the source already exists or no commit was made in this invocation. The push receipt binds the range for its receiving ref. The PR result binds its own range against the proposed PR base even after a successful push. An H-016 promotion records the exact W-096 reference in evidence_refs. A standalone push and the Forge review command bind their own typed results by the W-096 rule.

ContractRef: ContractName:Plans/GitHub_Integration.md#GI-031, ContractName:Plans/WorktreeGitImprovement.md#W-096
