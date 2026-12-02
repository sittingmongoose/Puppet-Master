# Shard 040: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Models_System.md`

Source lines: L10678-L10739

Source SHA256: `360d9d0c02f54a9b40c155c24d8b6ec1f05d2b619c2b6e82f514285434ab8220`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices Puppet Master's defaults for the software it builds for users. This
addendum defines what evidence the Auditor's blocking findings on a user's build must carry. It creates no
WorkNodes, NodeSeeds or build tasks.

### MS-200 - Auditor blocking findings carry evidence

```yaml
plan_unit_id: MS-200
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Apply PWIZ-126 to the Auditor's findings on a user's build in the Auditor audit-to-repair loop (MS-110,
  MS-112). Every blocking defect finding carries one of three kinds of evidence.

  A run names the steps or command, the input, what came out and what should have come out. A film frame
  names the reviewed commit, frame number and frame sheet. Lines of the change show a silenced or weakened
  check, a broken written rule, or a harm that would be unsafe to cause on purpose.

  PG-062 checks that the evidence is present. After that, the role that accepts findings into the repair loop
  decides whether the evidence shows the stated consequence. Reject a command whose output says nothing about the
  claimed fault as evidence. A blocking claim without evidence cannot start a repair loop.

  List style, naming and structure suggestions and unproven hypotheticals once as non-blocking. A clean
  change has no blocking findings.
gui_related: false
gui_classification_reason: Defines evidence and admission for Auditor findings. It adds no model setting or interface.
depends_on: [MS-110, MS-112, PWIZ-126]
unblocks: []
acceptance_criteria:
  - "Give the Auditor a change with a planted defect. Its blocking finding points to the run, frame at that commit or lines of the broken rule and shows the consequence."
  - "Give the Auditor a clean change. It returns no blocking findings. Any style comment or unproven hypothetical appears at most once and stays non-blocking."
  - "Submit a blocking claim with no evidence and inspect the gate result and repair record. The gate rejects admission and no repair loop starts."
  - "Submit a command whose output says nothing about the fault. The role accepting findings rejects it as evidence even though the tool found an attachment."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: model_role_drift
reasoning_tier: high
context_scope: plans_to_code_model_settings
implementation_surfaces: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: model_settings_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A8, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Auditor audit-to-repair loop"
  - "blocking defect finding"
  - "frame number"
  - "frame sheet"
  - "the role that accepts findings into the repair loop"
  - "non-blocking"
negative_constraints:
  - "Do not start a repair loop from a blocking claim that lacks evidence."
  - "Do not pass off evidence presence as a judgment that the evidence shows the consequence."
  - "Do not invent a blocking finding on a clean change."
owner_hints: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Models_System.md#MS-110, ContractName:Plans/Models_System.md#MS-112, ContractName:Plans/Progression_Gates.md#PG-062
