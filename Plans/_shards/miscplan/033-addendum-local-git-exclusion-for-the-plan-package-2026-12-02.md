# Shard 033: Addendum — Local Git exclusion for the plan package (2026-12-02)

Source: `Plans/MiscPlan.md`

Source lines: L6551-L6557

Source SHA256: `405daea014d9c6983ae720ec9e33a1cf1f9aa4b7d440f52ef5e300e60669c79e`

---

## Addendum — Local Git exclusion for the plan package (2026-12-02)

The §1 Non-Goals line about ignoring `.puppet-master/` (line 69) and the two §11 AGENTS.md reference lines that say “.puppet-master/ not ignored” (lines 1245 and 1269) apply to blanket directory ignores. POA-052 governs repository-local exclusion of the managed planning paths defined in W-096. The §1 `.puppet-master/evidence/` tracking policy (line 68), the agent output and root state file rules, and the cleanup allowlist in §§3 and 4.7 continue to apply.

W-096 supersedes the broad `git add -A` / `add_all` then commit recipe for Puppet Master automatic commits in §§3.6 and 9.1.13 and M-011. The cleanup ordering, sensitive-file protections and no-force-add rule still apply. In §§9.1.14 and 10.2 and M-062, the root `PLAN.md` example is retired. An agent's plan goes to Puppet Master's managed store and the existing ban on unasked root documents applies. The current Planning Wizard uses the approved pack handoff, so `.puppet-master/start-chain/` survives as legacy output lineage. Existing `.puppet-master/plans/` unit-plan and interview planning outputs are covered by W-096 where still written. Requested exports to ordinary paths follow the person's Git rules.

ContractRef: ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/Decision_Log.md#DL-2614, ContractName:Plans/WorktreeGitImprovement.md#W-096
