# Shard 081: Screen buttons addendum (2026-12-22)

Source: `Plans/Automated_Testing_System.md`

Source lines: L16634-L16739

Source SHA256: `12c7a5f33f87f7514a41d87f8394c05d06ff5f68479c16451a0c4ad2fcb34ec9`

---

## Screen buttons addendum (2026-12-22)

### ATS-436 - Output Of One Test Run

```yaml
plan_unit_id: ATS-436
unit_type: requirement
status: draft
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  source: concept page, Tests, Output. open for Jared: confirm.
  No passage of the plan names this button. This unit stays out of build work until he says yes.
  With a yes: Output opens what one run printed, also when it passed or still runs. It opens an entry of the
  run's log_artifact_refs through cmd.nav.open_subject. No new command is needed. A run that still goes on
  keeps adding lines.
  With a yes: a run that printed nothing says: This run printed nothing. A run whose output was removed with
  age says so. Both are different sentences.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [ATS-026]
unblocks: []
acceptance_criteria:
  - "The unit has status draft and no wiring row exists for it. Wrong: cmd.testing.open_receipt is used, which works for ended runs only."
  - "With a yes, a passed run opens its output. Wrong: Output is offered for failed runs only."
  - "With a yes, a run without a line says that it printed nothing. Wrong: it says that the output was removed."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: output_of_a_run_is_not_reachable
reasoning_tier: standard
context_scope: test_run_output
implementation_surfaces:
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 30"
  - "Concepts/PMConcept7.html, Opening captured output (concept page)"
preserved_exact_tokens:
  - "ATS-436"
  - "log_artifact_refs"
  - "cmd.nav.open_subject"
  - "open for Jared: confirm"
negative_constraints:
  - "Do not build this before Jared's answer."
owner_hints:
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/UI_Command_Catalog.md#UCC-114

### ATS-437 - Named Test Profiles

```yaml
plan_unit_id: ATS-437
unit_type: requirement
status: draft
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  source: concept page, pm51-testing-add-profile. open for Jared: confirm.
  Settings, Testing on the concept page has New test profile: a named set of checks with when it runs. DL-475
  took named test profiles away from Goals and says nothing about this page, so a yes or a no is his. This
  unit stays out of build work until he answers.
  Recommendation: the button goes. The testing settings and cmd.testing.run already say what is checked and
  when, and DL-475 points the same way.
  The other answer keeps profiles on this page only: one saved record with a name, its checks and when they
  run, which can be made, changed, copied, deleted and run by hand. Goals still have none.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [DL-475]
unblocks: []
acceptance_criteria:
  - "The unit has status draft and neither a settings row nor a command for profiles exists. Wrong: a profile record is made because the page shows a form."
  - "With either answer a Goal offers no test profile. Wrong: DL-475 is undone by this page."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: removed_profiles_return_unasked
reasoning_tier: standard
context_scope: named_test_profiles
implementation_surfaces:
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 7"
  - "Concepts/PMConcept7.html, pm51-testing-add-profile (concept page)"
preserved_exact_tokens:
  - "ATS-437"
  - "New test profile"
  - "open for Jared: confirm"
negative_constraints:
  - "Do not build this before Jared's answer."
owner_hints:
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-475, ContractName:Plans/Automated_Testing_System.md#ATS-026
