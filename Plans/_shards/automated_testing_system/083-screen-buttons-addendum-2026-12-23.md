# Shard 083: Screen buttons addendum (2026-12-23)

Source: `Plans/Automated_Testing_System.md`

Source lines: L17517-L17639

Source SHA256: `c3ab2461defc42d8b1bba9901fa0e3380f4dce944ddbb820516fd3e7f91f2eea`

---

## Screen buttons addendum (2026-12-23)

### ATS-436 - Output Of A Test Run

```yaml
plan_unit_id: ATS-436
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Every run in the list of the Testing panel has the button Output, also a run that passed or still goes on. It
  opens the whole text that the run printed, as an artifact tab, through cmd.nav.open_subject with an artifact
  subject. No command is added for it.
  For a run that has ended, the subject is its entry in log_artifact_refs. For a run that still goes on, it is the
  log artifact that the run writes, so the open tab keeps adding lines and becomes the same entry when the run
  ends. A run with several logs, for example one per host, asks which one by its name.
  A run that printed nothing says: This run printed nothing. A run whose text was removed with age says that, with
  the date, and its row stays. These are two different sentences. A run that has not started has Output greyed out
  with that reason.
  The text is shown after the removal of secrets that ATS-009 asks for. How long it is kept follows the retention
  of artifacts; this button keeps nothing longer.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [ATS-009, ATS-026, ATS-028, RAP-065, UCC-114]
unblocks: []
acceptance_criteria:
  - "A run with 214 passed tests has Output, and the tab shows its warning about a slow query of 480 ms. Wrong: Output is offered for failed runs only, so that a warning in a run that passed stays hidden."
  - "Output is pressed while a run goes on: the tab opens, and a line that the run prints afterwards appears in it. Wrong: Output is greyed out until the run ends, or the tab shows the text of that moment only."
  - "A run without a line says: This run printed nothing. Wrong: it says that the output was removed, or an empty tab opens."
  - "The log of an old run was removed by retention: the row stays and says that its output was removed and when. Wrong: the button does nothing."
  - "A token in the printed text is hidden in the tab as it is in the receipt. Wrong: Output shows the raw text."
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
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 20 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: every run has Output, with the full text.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 30"
  - "Concepts/PMConcept7.html, Opening captured output (concept page)"
preserved_exact_tokens:
  - "ATS-436"
  - "log_artifact_refs"
  - "cmd.nav.open_subject"
  - "Output"
  - "This run printed nothing."
negative_constraints:
  - "Do not add a second command that opens the output of a run."
  - "Do not limit Output to failed or finished runs."
owner_hints:
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Automated_Testing_System.md#ATS-009, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-028, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-065, ContractName:Plans/UI_Command_Catalog.md#UCC-114, ContractName:Plans/Wiring_Matrix.md#WM-126

### ATS-437 - No Named Sets Of Tests

```yaml
plan_unit_id: ATS-437
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Settings, Testing & Debug has no named sets of tests: no tab Profiles with ready sets, no button that makes a new
  one, and nothing to save. Two settings that were there before decide how much is tested. Let the assistant test
  its work (planning.testing.capability-policy) says whether, and Speed or thoroughness
  (planning.verification.quality-preference) says how picky the checks are. What a project tests at each step comes
  from its test strategy, and a person starts a run by hand with cmd.testing.run.
  DL-475 took named test profiles out of Goals. This unit says the same for this page, so nowhere in the app does
  a second place say what is tested.
  The list of running sessions stays, and its tab is called Running sessions. Debug profiles on the tab Debug are
  something else, the way a program is started for debugging, and stay too.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [ATS-028, SSYS-040]
unblocks: []
acceptance_criteria:
  - "Settings, Testing & Debug is opened: its first tab is Running sessions, and no tab, list or button names a test profile. Wrong: Fast feedback, Thorough verification and Release candidate stand there as ready sets."
  - "A person who wants more tests sets Speed or thoroughness to More thorough, and the next checks follow it. Wrong: a set has to be chosen as well."
  - "The tab Debug still has its debug profiles, and Start uses the chosen one. Wrong: they were removed together with the test profiles."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: second_place_says_what_is_tested
reasoning_tier: standard
context_scope: no_named_test_sets
implementation_surfaces:
  - Plans/Automated_Testing_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 14 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: no own sets of tests, two settings decide.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 7"
  - "Concepts/PMConcept7.html, pm51-testing-add-profile (concept page)"
  - "Plans/Decision_Log.md#DL-475 (the same for Goals)"
preserved_exact_tokens:
  - "ATS-437"
  - "Let the assistant test its work"
  - "Speed or thoroughness"
  - "planning.testing.capability-policy"
  - "planning.verification.quality-preference"
  - "Running sessions"
negative_constraints:
  - "Do not add a record, a settings row or a command for a named set of tests."
  - "Do not remove the running sessions or the debug profiles with it."
owner_hints:
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-475, ContractName:Plans/Automated_Testing_System.md#ATS-028, ContractName:Plans/Settings_System.md#SSYS-040
