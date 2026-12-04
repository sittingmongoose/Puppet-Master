# Shard 051: CS-1565 — Automation pause event route (newly authored, no admission)

Source: `Plans/Commands_System.md`

Source lines: L11261-L11319

Source SHA256: `a29dd4d25041807103b2b72c38e77aae3787007ba4f711079f9831d2fea90eb2`

---

## CS-1565 — Automation pause event route (newly authored, no admission)

The heading records the preparation state. Current registration and producer status are specified below.

```yaml
plan_unit_id: CS-1565
unit_type: interface_contract
status: accepted
owner_doc: Plans/Commands_System.md
canonical_text: The existing cmd.runtime.automation_pause.set and handlers::scheduling::automation_pause_set remain
  the only pause command route. SQR-1565 is the sole runtime.automation_pause_changed semantic owner under
  SQR-018/020; CS-1565 is a command routing reference only, grants no event emission and does not own pause lifecycle.
gui_related: false
gui_classification_reason: Persisted semantic facts and source/recovery contracts only; existing presentation owners
  remain authoritative.
depends_on:
- CS-114
- SQR-1565
unblocks: []
acceptance_criteria:
- The exact family `runtime.automation_pause_changed@1.0.0` is registered for Application and Project in Plans/event_family_registry.json under Plans/Decision_Log.md#DL-635. SQR-1565 retains sole semantic ownership and the command route grants no emission.
- Closed payload, authentic original source joins, receipt custody and read-only recovery satisfy the adjacent family-specific
  contract.
- Phase 2 must implement and prove every planned guard before criterion 12 can pass.
- "A Pause all automations request for one project resolves to cmd.runtime.automation_pause.set through handlers::scheduling::automation_pause_set, which remains the only pause command route for that switch."
- "CS-1565 grants no emission of runtime.automation_pause_changed. SQR-1565 is the registered family’s sole semantic owner."
- "A change to the project pause rule is owned by SQR-018 and the app variant by SQR-020, while CS-1565 records only the command route and SQR-1565 records the runtime.automation_pause_changed semantics."
- "The exact runtime.automation_pause_changed@1.0.0 family is registered for Application and Project. A same-value set emits no event in either scope."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- reports/event-authority-20261105/W3H-oracle-plan.json
risk_class: event_source_identity_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3h_phase1
implementation_surfaces:
- Plans/Commands_System.md
- Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- E-CARDS-1 4b A (DL-411); exact original answer and deck SHA-256 in reports/event-authority-20261105/W3H.md
- reports/event-authority-20261105/W3H-search-evidence.json
preserved_exact_tokens:
- cmd.runtime.automation_pause.set
- runtime.automation_pause_changed
- SQR-1565
negative_constraints:
- No event admission, registry family append, Decision Log mutation, new feature or changed deletion rule.
- No local numeric/timestamp codec or proof machinery; adopt reviewed shared foundations in phase 2.
owner_hints:
- Plans/Scheduling_and_Quota_Resume.md#SQR-1565
```

`cmd.runtime.automation_pause.set` retains its existing sole handler and source/result shapes. `runtime.automation_pause_changed` is owned solely by Scheduling’s SQR-1565. This command index confers no admission, default, automatic clear, per-run Stop release or other pause semantics. Same-value sets still emit nothing.

ContractRef: ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-1565, ContractName:Plans/Commands_System.md#CS-114
