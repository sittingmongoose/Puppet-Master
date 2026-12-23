# Shard 046: Screen buttons addendum (2026-12-22)

Source: `Plans/Permissions_System.md`

Source lines: L11614-L11753

Source SHA256: `d6cc6a4204fdb2dffcca7f4144d5159de4260a0b5f676d27c9ecef534979643f`

---

## Screen buttons addendum (2026-12-22)

### PS-169 - Permission Profiles Of Your Own

```yaml
plan_unit_id: PS-169
unit_type: command_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  New profile, Make a copy, Edit, Attach a rule from this project and Delete on Settings, Permissions all use
  cmd.permissions.profile.change with one operation: save, delete or use.
  save writes the whole profile: its name, its description, its answer for each tool and its rules in order.
  Without a profile_id it makes a new profile. With one it changes that profile, and expected_revision must be
  the revision the person saw.
  Make a copy is a save without a profile_id whose content comes from the chosen profile. A built-in profile
  offers Make a copy and never Edit or Delete.
  Attach a rule from this project is a save that adds one copy of the chosen project rule at the end of the
  profile's rules. The project's own rule stays as it is. With no rule in the project the button is greyed out
  and says: This project has no rules of its own to attach.
  delete removes one profile of your own after a question that names it. A profile in use, or one that a
  Persona names, is not deleted. The answer names where it is used.
  Use this profile on a built-in profile writes safety.rules.permission-preset through
  cmd.settings.transaction.preview and cmd.settings.transaction.apply and nothing else.
  Use this profile on a profile of your own first sends use, which records that profile_id for the chosen
  scope, and then sets safety.rules.permission-preset to custom through the same two commands. The recorded
  profile counts only while that setting is custom, so a failure after the first step leaves the earlier
  answers in force.
  A name that is empty or taken, a rule that cmd.permissions.validate_rule refuses, and an old revision save
  nothing. The form stays open with what was typed and names the fault.
  Permissions that cannot be written, and a missing right to change them, grey the buttons out with that
  reason.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-070, PS-144, SSYS-061]
unblocks: []
acceptance_criteria:
  - "Make a copy of Regular with the name Night work gives a new profile with the same answers. Wrong: Regular itself is changed or renamed."
  - "Two windows edit one profile: the second save is refused, names the newer change and keeps the typed text. Wrong: the second save overwrites the first."
  - "Attaching the rule git push, ask adds it as the last rule of the profile and the project still has it. Wrong: the rule moved out of the project."
  - "Delete on a profile that the Persona Reviewer names is refused and says so. Wrong: the profile is gone and the Persona falls back without a word."
  - "Use on Night work when the settings step fails: the earlier profile still decides and the page says so. Wrong: the page shows Night work as in use."
  - "Use on Full writes only the setting. Wrong: a second profile file named Full appears."
  - "Saving a second profile named Night work is refused with that reason. Wrong: a silent Night work 2."
  - "The permission file cannot be written: New profile, Edit and Delete are greyed out with the reason. Wrong: the form opens and loses the text at the end."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: profile_change_widens_rights_or_loses_rules
reasoning_tier: high
context_scope: permission_profile_change
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 8 and 9"
  - "Concepts/PMConcept7.html, pm51-permissions-profile-new, pm51-permissions-profile-copy, pm51-permissions-attach (concept page)"
preserved_exact_tokens:
  - "PS-169"
  - "cmd.permissions.profile.change"
  - "operation"
  - "save"
  - "delete"
  - "use"
  - "profile_id"
  - "expected_revision"
  - "safety.rules.permission-preset"
negative_constraints:
  - "Do not write a profile file from the page."
  - "Do not change a built-in profile."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-070, ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/Settings_System.md#SSYS-061

### PS-170 - What The Permissions Check Reports

```yaml
plan_unit_id: PS-170
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Run permissions check runs doctor.permissions.valid over the rules of the chosen scope and the profile in
  use. It changes no rule.
  It reports three things: broken, contradicting and never applying.
  Broken is a rule that cmd.permissions.validate_rule refuses today.
  Contradicting is two rules of the same scope with the same tool and the same pattern but different answers.
  Never applying is a rule that can never decide, because a later rule of the same list, or a rule of a layer
  above it in section 2.4, covers every action it covers.
  A rule without an answer of its own, or a tool that is not installed, is no fault and is not reported.
  Each finding names its rules, says which one decides now, and opens the rule. With nothing found the outcome
  says: No problems in <number> rules. With no rules it says: No rules to check.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-024, PS-065, N2-152]
unblocks: []
acceptance_criteria:
  - "bash rm * deny followed by bash * allow in one list: the first is reported as never applying, and the outcome says that bash * decides. Wrong: no finding because both rules are well formed."
  - "bash git push * is ask and later deny in the same list: reported once as contradicting, with deny as the one that decides. Wrong: two findings for one pair."
  - "bash * ask followed by bash git * allow: no finding, because the first still decides for other commands. Wrong: the first is reported as never applying."
  - "A rule with a pattern that validation refuses is reported as broken. Wrong: it is also counted as never applying."
  - "No rules at all: the outcome says No rules to check. Wrong: No problems with a good mark."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: unreachable_rule_stays_unseen
reasoning_tier: standard
context_scope: permissions_check_meaning
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 5"
  - "Concepts/PMConcept7.html, pm51-permissions-diagnostics (concept page)"
preserved_exact_tokens:
  - "PS-170"
  - "doctor.permissions.valid"
  - "cmd.permissions.validate_rule"
  - "broken"
  - "contradicting"
  - "never applying"
negative_constraints:
  - "Do not repair or reorder a rule from the check."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-024, ContractName:Plans/newtools.md#N2-245
