# Shard 037: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/Architecture_Invariants.md`

Source lines: L4635-L4762

Source SHA256: `a7d7b267665ee0b9dfb4847bf9f95bb34e422e30f9fec34169ad9a1d0006a4b0`

---

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime architecture-invariant rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-60e840c059b6db237485d48c`: raw reconciliation fragments preceding INV-001 are audit-lineage only. The canonical invariant is that correlation, usage, permission, route, and artifact identity must be represented by named owner fields and must not be reintroduced as anonymous prose aliases.
- Repairs `sfk-ddd4dece078c664fd31f6de5`: INV-001 now requires `correlation_id` trace-through across provider/runtime dispatch, persisted EventRecord/domain events, artifacts, receipts, and route/open payloads; event-primary `usage_event_ref` normalizes to `object_kind = usage_event`, while PMConcept7 Ledger attempt-primary routing normalizes `attempt_id` to `object_kind = usage_attempt` and retains the event ref as correlation. Neither is a top-level route special case. Evidence: this section, `AI-004`, and `Plans/Contracts_V0.md` route/runtime identity contracts.
- Repairs `sfk-937c36d705a22bf16645cca2`: `GATE-001`, `GATE-003`, and `GATE-010` are routed through `Plans/Progression_Gates.md`; this section now states that `GATE-003` owns invariant governance while current `run-gates` enforcement remains partial until a dedicated invariant verifier exists.

### AI-069 - Genuine Application Workflows And Actual Target Gates

```yaml
plan_unit_id: AI-069
unit_type: requirement
status: accepted
owner_doc: Plans/Architecture_Invariants.md
canonical_text: 'No project is genuine application scope: scope_kind=application, project_id=null, scope_partition=app,
  with real Server, thread and execution Computer identity. Ask, Agent, Debug, Plan, Deep Plan, Goals, Crew, BrainStorm,
  Review, Chat Room, scheduled messages and scheduled tasks use their existing owners in this scope. Only Planning
  Wizard, PRD Builder and Orchestrator have a no-project workflow gate; Requires a project is retained only for
  those three. Each other action still proves the actual file, directory, repository, connection, target Project
  and capability it needs and passes policy.may_execute_tool() at every nesting depth. No browser, permission, scheduling,
  Goal, Crew or storage engine is duplicated for app work. A settings default supplies a preference, never execution
  authority. Application records have their own writer/lease and bounded counterpart custody, not a Project Home
  Server or Vault. Unsupported native routes remain typed unavailable until admitted. CV-365 owns WorkflowScopeV2;
  its Server-level scope is distinct from the execution context. Pure conversation and internal planning carry an
  explicitly empty admitted-root set and null working_directory until a file/command creates the lazy folder or
  a grant supplies a root; null cwd never launches a process or falls back to HOME, current focus or a Project.
  CV-366 owns the sole selected application record/source/hash editions and Plans/application_workflow_source_graph.json;
  an unbound source, writer, read, backup or retention edge remains specified_unimplemented/unavailable.'
gui_related: false
gui_classification_reason: Defines identity, custody, admission or compiler boundaries; visual placement is consumed
  from GUI owners.
depends_on:
- CV-365
unblocks: []
acceptance_criteria:
- Null Project succeeds for the approved workflow matrix with explicit app identity; missing actual targets still
  refuse with their actual reason.
- Unknown scope, fabricated Project, focus-derived identity and mismatched outer/inner scope refuse.
- Planning Wizard/PRD Builder/Orchestrator remain Project-bound; no app build creates WorkNodes.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Architecture_Invariants.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N1-N24; Q11; N21-N22
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
- projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#fc-c01
preserved_exact_tokens:
- No project
- scope_kind=application
- project_id=null
- scope_partition=app
- Requires a project
- policy.may_execute_tool()
negative_constraints:
- Do not infer access from a nullable field, global view, settings home, visible Project or a copied record.
- Do not relax exact historical Project codecs or claim native certification.
owner_hints:
- Plans/Architecture_Invariants.md
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-069, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/Contracts_V0.md#CV-366

### AI-070 - Rust Workspace Build Speed And Host-Neutral Builds

```yaml
plan_unit_id: AI-070
unit_type: requirement
status: accepted
owner_doc: Plans/Architecture_Invariants.md
canonical_text: |-
  INV-028: from the first pilot crate on, the Puppet Master Cargo workspace keeps tests and lints off the shipped release settings (no `--release`, no fat LTO, no `codegen-units = 1`, debug info off or `line-tables-only`); links one integration-test program per crate, whose root `crates/<crate>/tests/<program>/main.rs` holds only generated registration lines and whose tests are named `<module>::<check_id>`; keeps `.slint` sources and the `slint` and `slint-build` dependencies in UI crates that no core crate depends on; runs timing tests on an injectable clock while every speed or latency budget keeps a real-clock measurement; and sends every build and test job through `fleet-build`, never a named host, with per-host caps and no shared target folder outside its lock.
gui_related: false
gui_classification_reason: Sets workspace build, test and crate-layout rules; it has no visible surface.
depends_on: []
unblocks: []
acceptance_criteria:
- "No test or clippy command in a WorkNode, gate, script or CI file passes `--release`, and the profile tests build with sets neither fat LTO nor `codegen-units = 1` and keeps debug info at 0 or `line-tables-only`."
- "Each crate has one integration-test program whose root holds only registration lines; any second program names the test that needs a process of its own."
- "No crate other than a UI crate lists `slint` or `slint-build` as a dependency or holds a `.slint` file, and no core crate depends on a UI crate."
- "A timing test that reads or sleeps on the real clock fails the gate, and every speed or latency budget in the plans still has a real-clock measurement on a shipped build."
- "No WorkNode brief, build step, script or plan step names a build host or a per-host wrapper; every build and test job runs through `fleet-build`, and no two concurrent jobs share a target folder outside its lock."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: build_throughput_and_host_neutrality
reasoning_tier: medium
context_scope: rust_workspace_build
implementation_surfaces:
- Plans/Architecture_Invariants.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "pm-mail 1205214208-e4eb (rust-build-speed, 2026-12-05): Jared's ask, the four recurring problems and the asks per lead"
- "pm-mail 1205214410-0768 (opus-typed-decisions, 2026-12-05): Puppet Master split, canon rules a to d before the first pilot crate"
- "pm-mail 1205215759-cf35 (rust-build-speed, 2026-12-05): rust-lld against the Microsoft linker, keep debug info off or line tables only"
- "/mnt/Cursor/share/ai-account-center/2026-11-24-build-speed/REPORT.md, SHA-256 e233e3afd516377cb325770f0903487695e5d8258f72d20b01d9abd5b333d76c"
- "/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/FORMAT.md, SHA-256 305f81909300d3b910ebeb404794acd6daf557b33f08f24c61d768c7303addba"
preserved_exact_tokens:
- INV-028
- fleet-build
- line-tables-only
- codegen-units = 1
- crates/<crate>/tests/<program>/main.rs
- <module>::<check_id>
- slint-build
negative_constraints:
- Do not name a build host, a per-host wrapper or a shared target folder in any brief, build step or script.
- Do not drop a speed or latency budget when its test moves to the virtual clock.
owner_hints:
- Plans/Architecture_Invariants.md
- Plans/Plan_To_Node_Compilation.md
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md
