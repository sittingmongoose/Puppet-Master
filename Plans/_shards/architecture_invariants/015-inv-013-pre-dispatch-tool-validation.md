# Shard 015: INV-013 -- Pre-dispatch tool validation

Source: `Plans/Architecture_Invariants.md`

Source lines: L154-L163

Source SHA256: `a7d7b267665ee0b9dfb4847bf9f95bb34e422e30f9fec34169ad9a1d0006a4b0`

---

## INV-013 -- Pre-dispatch tool validation


`policy.may_execute_tool()` MUST be called for every tool dispatch at every nesting depth regardless of invocation path. No child-run, plugin path, provider surface, or shell bridge may bypass this invariant.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Tools.md

Enforcement may be static (import-graph / compile-time gate) or runtime (central dispatch gate), but direct calls to tool implementations without this permission gate are prohibited.

ContractRef: Invariant:INV-013, ContractName:Plans/Architecture_Invariants.md
