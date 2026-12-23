# Shard 041: Screen buttons addendum (2026-12-22)

Source: `Plans/usage-feature.md`

Source lines: L7759-L7824

Source SHA256: `b9625ac9fd835936d2964a7b033b390d063fd4b0e8a62d4d40e16f971f12f18f`

---

## Screen buttons addendum (2026-12-22)

### UF-129 - Answer A Usage Guard Stop

```yaml
plan_unit_id: UF-129
unit_type: integration_contract
status: accepted
owner_doc: Plans/usage-feature.md
canonical_text: >-
  When UsageAnomalyGuard has stopped a node, its alert on Usage, Alerts has the buttons Keep guard and Allow
  once. They answer the same open question as the run's own card.
  Allow once sends cmd.runtime.approve with run_id, node_id and blocked_sequence of that stop. The node goes
  on once. A later jump stops it again.
  Keep guard sends cmd.runtime.decline with the same three values. The run stays paused at that node, and its
  next steps stand on the run itself.
  The alert shows what jumped, how much it used against its usual amount, and which run and node it stopped.
  After an answer both buttons are greyed out and the alert names the answer and its time. An answer given on
  the run's card shows here too.
  An alert that stopped nothing has neither button. A stop that has already ended says: This run is no longer
  waiting.
  Offline, or without permission to answer for the run, both buttons are greyed out with that reason. The node
  stays stopped.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UF-083, HITL-020, UCC-169]
unblocks: []
acceptance_criteria:
  - "Allow once on node n-19: n-19 goes on, and the next jump of n-19 stops it again. Wrong: the guard is off for the rest of the run."
  - "Keep guard: the run stays paused at n-19 and can still be opened and continued or ended there. Wrong: the run is ended."
  - "The person answers on the run's card: the alert shows that answer. Wrong: the alert still asks, and a second answer is sent."
  - "An old alert with an older blocked_sequence: the answer is refused as no longer waiting. Wrong: it lets the node's newer stop go on."
  - "An alert for a high amount that stopped nothing shows no buttons. Wrong: Allow once is there and does nothing."
  - "Offline: greyed out with the reason and the node is still stopped. Wrong: the node goes on when the time is up."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: guard_is_lifted_for_more_than_one_time
reasoning_tier: standard
context_scope: usage_guard_answer
implementation_surfaces:
  - Plans/usage-feature.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 15"
  - "Concepts/PMConcept7.html, usage.anomaly_keep, usage.anomaly_allow (concept page)"
preserved_exact_tokens:
  - "UF-129"
  - "UsageAnomalyGuard"
  - "cmd.runtime.approve"
  - "cmd.runtime.decline"
  - "blocked_sequence"
  - "Keep guard"
  - "Allow once"
negative_constraints:
  - "Do not add a usage command that lifts the guard."
owner_hints:
  - Plans/usage-feature.md
```

ContractRef: ContractName:Plans/usage-feature.md#UF-083, ContractName:Plans/human-in-the-loop.md#HITL-020, ContractName:Plans/UI_Command_Catalog.md#UCC-169
