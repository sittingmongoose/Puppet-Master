# Shard 082: Addendum — Managed planning paths in Assistant Merge (2026-12-02)

Source: `Plans/assistant-chat-design.md`

Source lines: L33947-L33951

Source SHA256: `b7c1863b8b705adfe50c2cbbc68c93724b821844bdc103b0ba7aa48f3c65a29d`

---

## Addendum — Managed planning paths in Assistant Merge (2026-12-02)

W-096 governs every §W.8.3 merge strategy, including the direct path when testing is disabled or no command is detected. Rebase and --ff-only and non-squash merge inspect every newly reachable commit, including a later-reverted change. Squash inspects the prospective tree. The exact commit made by native Git is inspected after the normal hooks and before the target ref advances. Refuse when the writer cannot hold that order and preserve the person's files and index. §W.9.2 test flows and §W.9.3 pass and override flows require the same subsequent admission. A human Keep binds the exact candidate and paths both when making the commit and updating the target. The §W.8.6 auto-push binds to GitRemotePublicationResultV2 (operation_id) as a GI-031 push carried out through the Git adapter's remote publication (SCS-024), while ChatWorktreePrResultV1 keeps its exact shape and binds only the PR operation against the proposed PR base. Use one W-096 record per attempted boundary, bound to the exact result identity and its referenced dispatch receipt and outcome records. The existing ChatWorktreeMergeResultV1 / ACD-619 and ChatWorktreePrResultV1 / ACD-620 completion routes retain their own result, receipt and event custody.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/GitHub_Integration.md#GI-031, ContractName:Plans/Source_Control_System.md#SCS-024
