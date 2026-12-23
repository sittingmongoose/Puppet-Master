# Shard 036: FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

Source: `Plans/Architecture_Invariants.md`

Source lines: L4623-L4757

Source SHA256: `c401b6848a8e653fc8d6a63299e6a29b7cf266e3bf6635af60b1def4594793dc`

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
  Server or Vault. Unsupported native routes remain typed unavailable until admitted. CV-3204 owns WorkflowScopeV2;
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
  INV-028: from the first pilot crate on, the Puppet Master Cargo workspace keeps ordinary tests and lints off the shipped release settings (no release profile by any flag or override, no fat LTO, no `codegen-units = 1`, debug info off or `line-tables-only`); keeps each speed check for a plan's speed or latency budget out of ordinary test runs and runs it by exact name with the release profile on a quiet host, its receipts still required by the owner's CI or release gate; links one default integration-test program per crate, whose root `crates/<crate>/tests/<program>/main.rs` holds only registration lines, with tests named `<module>::<check_id>`, registration lines of the same form allowed in `src` parent modules, and another program only for a test that needs a process of its own, as its own target root that the WorkNode adding it owns; keeps `.slint` sources and the `slint` and `slint-build` dependencies on the Slint side, where Puppet Master's Slint crates depend on the interface-model and UI command crates, not on core implementation crates; runs application-owned time through the injectable clock `puppet_master_core::clock::Clock` (`Send + Sync`, `now_utc_z`, `monotonic_millis`) while framework-owned Slint timing stays with Slint; and sends every build and test job through `fleet-build`, never a named host, with per-host caps and no Cargo target folder shared by concurrent jobs.
gui_related: false
gui_classification_reason: Sets workspace build, test and crate-layout rules; it has no visible surface.
depends_on: []
unblocks: [ATS-411, ATS-412, ATS-413, ATS-414, ATS-415]
acceptance_criteria:
- "No ordinary test or lint in a WorkNode, gate, script or CI file selects the release profile or a profile inheriting from it, by `--release`, `--profile` or an override, and every effective profile that ordinary tests or lints build with sets neither fat LTO nor `codegen-units = 1` and keeps debug info at 0 or `line-tables-only`."
- "Every speed or latency budget in the plans has a speed check whose test every ordinary test run skips, the full landing run included, and whose own release-profile run selects it by exact name, shows that it ran and supplies the receipts its owner's CI or release gate requires."
- "Each crate with integration tests has one default integration-test program whose root holds only registration lines, and each additional program is its own target root, owned by the WorkNode that adds it and naming the test that needs a process of its own."
- "No core, runtime, storage, provider, service or interface-model crate depends on `slint`, `slint-build` or a Slint-side crate or holds a `.slint` file; no Puppet Master Slint crate depends on a core, runtime, storage, provider or service implementation crate; and the patched Slint crates depend on no Puppet Master crate."
- "Application-owned time goes through `puppet_master_core::clock::Clock`, and outside a speed check's test function a test that the clock scan finds reading or sleeping on the real clock, or using an unpaused async timer, fails the gate."
- "No WorkNode brief, build step, script or plan step names a build host or a per-host wrapper; every build and test job runs through `fleet-build`, and no two concurrent jobs share a Cargo target folder."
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
- "pm-mail 1205214410-0768 (opus-typed-decisions, 2026-12-05): Puppet Master split, plan rules a to d before the first pilot crate"
- "pm-mail 1205215759-cf35 (rust-build-speed, 2026-12-05): rust-lld against the Microsoft linker, keep debug info off or line tables only"
- "pm-mail 1205225345-f73d (tools-lead, 2026-12-05): fleet-build, slots as JSON, the wrappers' host-name refusal and the warm per-host copy"
- "pm-mail 1208175627-7be6 (pm-build-coord, 2026-12-08): the clock seam puppet_master_core::clock::Clock with SystemClock and FixedClock"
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
- puppet_master_core::clock::Clock
- now_utc_z
- monotonic_millis
negative_constraints:
- Do not name a build host or a per-host wrapper in any brief, build step or script, and do not let two concurrent jobs share a Cargo target folder.
- Do not drop a speed or latency budget when its test moves to the virtual clock, and do not run a speed check inside the ordinary test run or beside concurrent build or test jobs.
- Do not route Slint's framework-owned animation and timer paths through the core clock, and do not make a Slint-side crate depend on a core crate to reach it.
owner_hints:
- Plans/Architecture_Invariants.md
- Plans/Plan_To_Node_Compilation.md
```

ContractRef: ContractName:Plans/Architecture_Invariants.md#AI-070, ContractName:Plans/Decision_Log.md#DL-2622, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md#ATS-024, ContractName:Plans/Automated_Testing_System.md#ATS-411, ContractName:Plans/Automated_Testing_System.md#ATS-412, ContractName:Plans/Automated_Testing_System.md#ATS-413, ContractName:Plans/Automated_Testing_System.md#ATS-414, ContractName:Plans/Automated_Testing_System.md#ATS-415
