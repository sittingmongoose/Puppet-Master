# Shard 012: GATE-006 -- Change budget enforcement

Source: `Plans/Progression_Gates.md`

Source lines: L294-L303

Source SHA256: `4719db0c825c725a64af52651e70e411a42cb6479416341e4dd3ff9039fd5bc0`

---

## GATE-006 -- Change budget enforcement
**Pass condition:** The actual change stays within the node’s declared change budget (max files, LOC delta, allowed/forbidden paths/files).

**Script enforcement status:** `run-gates` enforces non-example node change-budget declaration completeness and schema validity (including bounded change fields).

ContractRef: SchemaID:change_budget.schema.json, SchemaID:plan_graph.schema.json

---

<a id="GATE-007"></a>
