# Shard 082: Addendum — Managed planning paths in Assistant Merge (2026-12-02)

Source: `Plans/assistant-chat-design.md`

Source lines: L33880-L33884

Source SHA256: `6f4033bd8361396d5b23e18eda2b12786516f9c9858ed4ddaf83f2f664028e72`

---

## Addendum — Managed planning paths in Assistant Merge (2026-12-02)

W-096 governs every §W.8.3 merge strategy, including the direct path when testing is disabled or no command is detected. Rebase and --ff-only and non-squash merge inspect every newly reachable commit, including a later-reverted change. Squash inspects the prospective tree. The exact commit made by native Git is inspected after the normal hooks and before the target ref advances. Refuse when the writer cannot hold that order and preserve the person's files and index. §W.9.2 test flows and §W.9.3 pass and override flows require the same subsequent admission. A human Keep binds the exact candidate and paths both when making the commit and updating the target. The §W.8.6 auto-push runs the push admission before publishing its range. Creating or updating the PR runs its own admission against the proposed PR base. Use the W-096 record bound to the Assistant command receipt and its exact boundary. The existing ChatWorktreeMergeResultV1 / ACD-619 and ChatWorktreePrResultV1 / ACD-620 completion routes retain their own result, receipt and event custody.

ContractRef: ContractName:Plans/WorktreeGitImprovement.md#W-096
