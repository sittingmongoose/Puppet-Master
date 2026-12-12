# Shard 038: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Architecture_Invariants.md`

Source lines: L4772-L4822

Source SHA256: `b1286e29774de57f0a7ca233645b256307f2a1bff8f397e036c6c4b5cdcbe37f`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds and records the user's project-level choice for comments. This addendum defines who may loosen that rule and how Puppet Master's own source follows it. It creates no WorkNodes, NodeSeeds or build tasks.

### AI-071 - Comment rule invariants

```yaml
plan_unit_id: AI-071
unit_type: requirement
status: accepted
owner_doc: Plans/Architecture_Invariants.md
canonical_text: >-
  Puppet Master never loosens a user's comment rule on its own. Only the user's SSYS-078 choice for that one project
  can loosen it. The planning run (PWIZ-121), Executor (EP-3103), Auditor (MS-200) and gates (PG-062) read the rule
  and have no authority to change it.

  Puppet Master's own source follows the same default rule for new and changed code, with the kept kinds as PWIZ-121
  lists them. Public API doc comments require declared published-API paths. Leave comments already on Puppet
  Master's main branch unless the task asks for their removal. Add no unasked document file to Puppet Master's
  repository. A requested plan may be a .md file. These invariants extend AI-002's cross-cutting scope and AI-024's
  source boundary.
gui_related: false
gui_classification_reason: The invariants govern policy authority and source changes.
depends_on: ["DL-2615", "AI-002", "AI-024", "SSYS-078", "PWIZ-121"]
unblocks: []
acceptance_criteria:
  - "With the default active, run planning, build, audit and gate checks, and compare project Settings before and after. The rule stays unchanged. Change it as the user for one project and verify the next plan for that project reads the chosen rule while another project stays at its prior value."
  - "Inspect a Puppet Master source change. Verify newly added comments obey the kept kinds, pre-existing main-branch comments stay unless removal was asked for, and the diff adds no unasked document while allowing a requested Markdown plan."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: document_governance_and_invariant_scope
reasoning_tier: standard
context_scope: architecture_invariants_standardization
implementation_surfaces: ["Plans/Architecture_Invariants.md"]
node_compile_hint: {mode: contract_specification, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A11"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "SSYS-078"
  - "kept kinds"
  - "main branch"
  - ".md"
negative_constraints:
  - "Do not grant Puppet Master actors authority to loosen a user's rule on their own."
  - "Do not carry one project's choice into another project or Puppet Master's own source."
owner_hints: ["Plans/Architecture_Invariants.md", "Plans/Settings_System.md", "Plans/Planning_Wizard.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Architecture_Invariants.md#AI-002, ContractName:Plans/Architecture_Invariants.md#AI-024, ContractName:Plans/Settings_System.md#SSYS-078, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Executor_Protocol.md#EP-3103, ContractName:Plans/Models_System.md#MS-200, ContractName:Plans/Progression_Gates.md#PG-062
