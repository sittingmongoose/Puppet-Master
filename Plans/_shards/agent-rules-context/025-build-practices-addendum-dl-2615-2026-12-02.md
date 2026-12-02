# Shard 025: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/agent-rules-context.md`

Source lines: L2486-L2532

Source SHA256: `f7c8c643b2a1509ee74e3ce3e5d9396bd962b30af76d7011bd7c2cf45c5f60d0`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds in a user's project. This addendum adds the stronger-guard check to promotion of learnings from repeated failures. It creates no WorkNodes, NodeSeeds or build tasks.

### ARC-038 - Promotion tries a stronger guard before a prose rule

```yaml
plan_unit_id: ARC-038
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  For a promotion candidate from the Attempt Journal (ARC-019), first try the stronger guards in EP-3104's order.
  Retain the guard proof from EP-3104 and the reason any stronger guard could not hold the mistake. Promote the
  learning to a durable AGENTS.md rule only when none of those stronger guards can hold it and it meets ARC-021's
  existing promotion criteria. Use the nearest appropriate instruction file under ARC-018. When a working guard
  replaces an existing prose rule, delete that line. The AGENTS.md light-enforcement and instruction budgets still
  apply under ARC-028, ARC-029 and ARC-031. This is the promotion route PWIZ-127 records.
gui_related: false
gui_classification_reason: The requirement governs Attempt Journal promotion and instruction-file changes.
depends_on: ["DL-2615", "ARC-018", "ARC-019", "ARC-021", "ARC-028", "ARC-029", "ARC-031", "EP-3104", "PWIZ-127"]
unblocks: []
acceptance_criteria:
  - "Feed a repeat failure into Attempt Journal promotion with a viable stronger guard and a superseded instruction line. The recorded guard fails on the real earlier mistake, passes on a legal neighbour, and the diff removes the line without adding a duplicate rule."
  - "Feed a stable, scoped candidate none of the stronger guards can hold. Inspect the promotion result for the reason and the nearest appropriate AGENTS.md line, subject to the same light-enforcement budget."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: promotion_contract
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces: ["Plans/agent-rules-context.md"]
node_compile_hint: {mode: promotion_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Attempt Journal"
  - "AGENTS.md"
  - "light-enforcement"
negative_constraints:
  - "Do not promote to prose when a stronger guard can hold the fix."
  - "Do not increase the existing instruction-file or instruction-bundle budget."
owner_hints: ["Plans/agent-rules-context.md", "Plans/Executor_Protocol.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/agent-rules-context.md#ARC-018, ContractName:Plans/agent-rules-context.md#ARC-019, ContractName:Plans/agent-rules-context.md#ARC-021, ContractName:Plans/agent-rules-context.md#ARC-028, ContractName:Plans/agent-rules-context.md#ARC-029, ContractName:Plans/agent-rules-context.md#ARC-031, ContractName:Plans/Executor_Protocol.md#EP-3104, ContractName:Plans/Planning_Wizard.md#PWIZ-127
