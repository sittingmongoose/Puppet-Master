# Shard 046: Screen buttons addendum (2026-12-22)

Source: `Plans/Permissions_System.md`

Source lines: L11634-L11815

Source SHA256: `651eea23463547c5c7b26a992f90e7e5b2584a3faf1d295325c4aebfc68805cb`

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
  New profile starts from Careful, Balanced, Hands-off, a copy of a profile, or nothing. Then it asks for four
  answers, the protection, more rules, where the profile lives, and its name.
  The four answers are without asking, ask me first or never, for changing files in the project, running commands,
  using the internet, and saving, pushing and publishing. Careful asks first for all four. Balanced changes files
  without asking and asks first for the other three. Hands-off does the first three without asking and asks first
  for the last. A start from nothing asks first for all four and has no protection.
  The protection is up to four protections that the profile carries: never read secret files, never run dangerous
  commands, ask before going outside the project, ask before installing anything. Careful carries all four,
  Balanced the first three, Hands-off the first two. The first is deny for read on *.env, *.env.*, *.pem and ~/.ssh/**, with allow on *.env.example, *.env.sample and *.env.template behind them. The second is deny for bash on rm -rf *, rm -fr *, git push --force*, git push -f*, mkfs* and dd *of=/dev/*. FileSafe's own list stays in force beside it with every profile. The third is ask for the guard external_directory. The fourth is ask for bash on *npm install*, *npm i *, *npm ci*, *pnpm add*, *yarn add*, *yarn install*, *pip install*, *pip3 install*, *cargo add*, *cargo install*, *apt *install*, *apt-get *install*, *brew install* and *winget install*. These rules stand behind the rules the four answers set, so the last matching rule keeps them. A protection only makes stricter, so adding one widens nothing. Where one of the four answers, or what applies without the protection, is stricter for the same call, that stays.
  The answers are saved as the profile's answer for each tool. Without asking is allow, ask me first is ask, never
  is deny. Changing files sets edit, which covers write, patch and multiedit. Running commands sets bash. Using the
  internet sets websearch, webfetch, webextract, webresearch, webcrawl and webmap. Saving, pushing and publishing
  sets the guard external_publish_side_effect and the bash rules for git commit and git push. Every other tool keeps
  safety.rules.default-tool-permission. Edit reads the four answers back from the tools. Where the tools of one
  answer differ, it shows Mixed and changes none of them until the person chooses.
  The profile lives Everywhere, in the person's library, or in This project (PS-144). A profile of one project is
  offered only there. A save into This project names that project with project_id: from the form the project it was
  opened in, from an agent the project of its run. Without it, or with a project that is no longer there, nothing is
  saved and the answer says so. A save Everywhere names none.
  A request of this command that makes rights wider needs a person's yes, also when an agent or another command
  sends it, and in every mode. Wider means that some call can get a freer answer than before: an answer that goes from deny to ask or allow or from ask to allow, a deny
  or ask rule that goes, an allow rule that comes, a freer rule that comes to stand behind a stricter rule or answer for the same call, and use of a profile that allows more than the one in use. A new
  profile makes nothing wider before it is used. The person's own Save or Use after the form has named what gets
  wider is that yes. Without it the answer is permission_required and nothing changes. A request that only makes
  rights narrower needs no yes here. An agent's write Everywhere in Regular keeps the confirmation PS-144 asks for. The setting safety.rules.permission-preset keeps the rules of PS-144.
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
  - "New profile from Balanced, saved as it comes: edit is allow, bash and the six web tools are ask, external_publish_side_effect is ask, and the first three protections are in it. Wrong: the profile says Balanced and every tool still asks."
  - "Never for using the internet, without asking for commands and ask me first for publishing: the six web tools are deny, bash is allow, and git commit and git push ask. Wrong: only websearch is deny, or git push runs because commands do."
  - "New profile from nothing: four times ask, no rule. Wrong: rules of Careful are in it without a word."
  - "A profile with websearch allow and webcrawl deny is opened and saved with a new name only: the internet shows Mixed and both tools are as before. Wrong: both are ask."
  - "An agent sends a save that sets bash from ask to allow in a profile of This project that is in use, also in YOLO: permission_required, and bash still asks. The same agent sets bash from ask to deny: it is saved. Wrong: the first goes through, or the second waits for a person."
  - "An agent sends a save of a profile of This project with the same rules in another order, so that git * allow now comes after git push * ask: permission_required, and git push still asks. The other way round it is saved. Wrong: the order changes without a person and git push runs."
  - "New profile from Careful with saving, pushing and publishing set to without asking: git push runs without asking and git push --force is refused, .env and a .pem file cannot be read and .env.example, .env.sample and .env.template can, a file outside the project asks, and npm install asks. With running commands set to without asking, sudo apt install jq, pip3 install x and cd web && npm ci still ask, and npm test runs. With running commands set to never, npm install is refused and does not ask, also in YOLO. Wrong: the profile lists four protections and one of these calls gets a freer answer."
  - "A profile made for This project is not offered in another project, and one made Everywhere is. Wrong: both are offered everywhere."
  - "Two projects are open in two windows, and the form of the first saves a profile for This project: it is in the first project only. Wrong: the request names no project and the profile lands in the project that was opened last. A save Everywhere without a project goes through."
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
  - "Plans/Settings_System.md, permission profiles: the five starts, the four answers, protection, rules and a name"
preserved_exact_tokens:
  - "PS-169"
  - "Careful"
  - "Balanced"
  - "Hands-off"
  - "external_publish_side_effect"
  - "safety.rules.default-tool-permission"
  - "permission_required"
  - "cmd.permissions.profile.change"
  - "operation"
  - "save"
  - "delete"
  - "use"
  - "profile_id"
  - "expected_revision"
  - "project_id"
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
