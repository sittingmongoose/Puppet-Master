# Shard 033: Addendum — Local Git exclusion for the plan package (2026-12-02)

Source: `Plans/MiscPlan.md`

Source lines: L6551-L6555

Source SHA256: `1249c82f95a27c27b64783ba916e337ad755d26cdc9a31a80275089c2828c466`

---

## Addendum — Local Git exclusion for the plan package (2026-12-02)

The §1 Non-Goals line about ignoring `.puppet-master/` (line 69) and the two §11 AGENTS.md reference lines that say “.puppet-master/ not ignored” (lines 1245 and 1269) apply to blanket directory ignores. POA-052 governs the repository-local exclusion of only `.puppet-master/project/**`. The §1 `.puppet-master/evidence/` tracking policy (line 68), the agent output and root state file rules, and the cleanup allowlist in §§3 and 4.7 continue to apply.

ContractRef: ContractName:Plans/Project_Output_Artifacts.md#POA-052, ContractName:Plans/Decision_Log.md#DL-2614
