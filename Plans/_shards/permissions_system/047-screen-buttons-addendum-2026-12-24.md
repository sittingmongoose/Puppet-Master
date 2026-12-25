# Shard 047: Screen buttons addendum (2026-12-24)

Source: `Plans/Permissions_System.md`

Source lines: L11820-L12104

Source SHA256: `f9afd9df250e43dd3e06283faea8dd0d305ac3b4ef77b9830f01266b60ac68d1`

---

## Screen buttons addendum (2026-12-24)

### PS-171 - Why Is This Allowed

```yaml
plan_unit_id: PS-171
unit_type: command_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Explain on Settings, Permissions takes an action the person types and sends cmd.permissions.explain. The answer says
  what would happen to that action now and why. Nothing is run, asked, saved or approved.
  Beside the box stands Read as, with five choices: Command, Read a file, Change a file, Web address, Tool. The choice is
  action_kind: command, file_read, file_change, web_address or tool. It starts with Command. Puppet Master does not guess it
  from the text: .env as a command and .env as a file are two different questions.
  The request also holds the project, or none, and may name a mode, a Persona and a computer. Without them the ones of the
  chat that is open count, which the request names as thread_id, and what the person approved in that chat counts too. Without a chat it is Regular mode, the default Persona, and the computer where the project runs,
  or this computer without a project. A computer is named by computer_key, its kind and its id, a server or an Execution Host
  (PS-144), and never by a bare id. The answer names what it took.
  The answer comes from the same resolution as a real call (section 8.0). It holds the decision, allow, ask or deny,
  and the steps in their order. Each step has the layer, the rule that matched, or that none did, and what it said.
  One step is marked as the one that decided. A guard that can still stop the call later, such as FileSafe, is a step
  of its own.
  The window shows the steps as Decision path and the decision as Result, in the words of the page: allowed, asks
  first, never.
  A text that does not fit the chosen kind, such as a web address without a host, gets invalid_args and the window names
  the kind and the fault. An empty field sends nothing.
  A pattern in the rules that names a secret file is shown. What is in the file never is.
  cmd.permissions.validate_rule stays the check of a rule that is still being written.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-144, PS-169]
unblocks: []
acceptance_criteria:
  - "git push is typed, and a rule of the project says ask: the result is asks first and the marked step names that rule. Wrong: the general answer for the terminal."
  - "The profile says allow and FileSafe stops the command: both are steps, and the result is never. Wrong: allowed."
  - ".env is typed with Read a file, then with Change a file: two answers from two rules. Wrong: one answer, or the text is taken as a command."
  - "git push was approved for the open chat: with that chat the result is allowed and the marked step is that approval, and without a chat it asks first. Wrong: the same answer for both."
  - "No chat is open: the answer says that it took Regular mode, the default Persona and this computer. Wrong: the last chat counts without a word."
  - "The person asks about rm -rf build: the folder is still there afterwards and no approval was asked. Wrong: the command ran to find out."
  - "The same action is then really called with nothing changed: it gets the decision the window named. Wrong: two different answers."
  - "No project is open: the rules of a project are left out and the step says so. Wrong: the last project counts."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: explanation_differs_from_the_real_decision
reasoning_tier: standard
context_scope: permission_explain
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 5"
preserved_exact_tokens:
  - "PS-171"
  - "cmd.permissions.explain"
  - "cmd.permissions.validate_rule"
  - "action_kind"
  - "file_read"
  - "file_change"
  - "web_address"
  - "Decision path"
  - "Read as"
negative_constraints:
  - "Do not build a second resolution for this window."
  - "Do not write an approval or a rule from it."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/Permissions_System.md#PS-169, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### PS-172 - Export The Audit Report

```yaml
plan_unit_id: PS-172
unit_type: command_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Export audit report on Settings, Permissions sends cmd.permissions.audit.export. It writes one file where the person
  chooses, with four parts: the profiles, the rules, the protected paths, and the prompts, answers and blocked calls
  of the permission audit.
  The records are the ones that the log and audit inspector and pm export read (PS-043), through the same reader and
  in the same JSON form.
  The report covers each level of PS-144 that can decide here, each under its own name: the project that is open, this
  computer (layer 5b), and Everywhere. Without an open project it leaves out only the first. The computer is named by
  computer_key, its kind and its id (PS-144).
  from_utc and to_utc narrow the records of the audit. Without them the report has every record that is still kept, and it
  names the first and the last one.
  Secrets are masked by the profile that masks them in the inspector. What a record only refers to, such as the full
  text of a command's output, stays a reference and is not in the file.
  The file begins with the time, the range of the records, and the number of records that could not be read. A report
  with such a number is made and says so in the window too.
  The file is written under another name first and gets its name when it is whole. A failure or Cancel leaves no file
  with that name, and an existing file is replaced only after the person said so in the window for saving.
  Nothing is sent anywhere, and the audit itself is not changed. Viewer mode does not hinder it.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-043, PS-144, SP-339]
unblocks: []
acceptance_criteria:
  - "A rule was changed and a call was refused: both are in the file. Wrong: only the rules as they are now."
  - "This computer has a rule of its own: it stands in the file under this computer. Wrong: the file has the rules of the project and of Everywhere only."
  - "No range is given: the oldest record that is kept is in the file. Wrong: only the last 30 days, without a word."
  - "A command line in the audit has a password: the file has the mask that the inspector has. Wrong: the password."
  - "Three records cannot be read: the file and the window say 3. Wrong: a report that looks complete."
  - "The disk is full in the middle: no file with the chosen name exists and the reason is shown. Wrong: half a report."
  - "pm export of the same range has the same records. Wrong: the button has its own list."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: report_shows_a_secret_or_hides_a_gap
reasoning_tier: standard
context_scope: permission_audit_export
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 6"
preserved_exact_tokens:
  - "PS-172"
  - "cmd.permissions.audit.export"
  - "pm export"
negative_constraints:
  - "Do not put secrets or the content of referenced payloads into the report."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-043, ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/storage-plan.md#SP-339, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### PS-174 - Export And Import Rules

```yaml
plan_unit_id: PS-174
unit_type: command_contract
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  Export rules on Settings, Permissions sends cmd.permissions.rules.export. It writes the rules of the level the page shows,
  this project, this computer (computer_key, its kind and its id, PS-144) or Everywhere, into one JSON file where the person chooses, in their order. The file has the
  kind of file, its version and for each rule its tool, pattern and answer. It has no approvals, keys, protected paths or
  names of people. The file gets its name when it is whole. Viewer mode does not hinder it.
  Import rules sends cmd.permissions.rules.import, first with phase preview and after the yes with phase apply. It adds the
  rules of such a file to the level the page shows. The person chooses the place: After existing rules, which is chosen at
  first, Before existing rules, or Replace existing rules.
  The preview changes nothing. It shows every rule that comes and, with Replace, every rule that goes. It marks each rule
  that is broken, that contradicts another one or that never applies (PS-170).
  It also compares the answers before and after. The last rule that matches wins (PS-024). So a new rule that stands after
  the others overrules them, and with Replace a rule that stopped something can go. Every change by which some call gets a
  freer answer than today, as PS-169 says what freer is, is an entry of its own: a rule that comes, a rule that goes, or a
  rule that gets another place. When it cannot be ruled out that two patterns meet, the change counts as freer.
  A broken rule is not taken. A rule about a file, a folder or a program of one computer is not taken for Everywhere, as
  PS-144 says. Each is named with its reason and the others can still be added.
  Each of these entries needs a tick of its own, at all three places. The request names them in accepted_looser_change_refs.
  When one is missing there, nothing at all is written, and the answer names it.
  apply writes all rules in one step or none. The receipt of the command names each rule that came, went or moved, the person and
  their ticks, and the log and audit inspector shows it (PS-043). When the rules or the file
  changed after the preview, the answer is stale_projection and a new preview is shown.
  Only a person imports rules. An agent gets permission_required in every mode. A file that is not one of these is refused
  and nothing changes.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-024, PS-144, PS-169, PS-170]
unblocks: []
acceptance_criteria:
  - "12 rules of a project are exported and imported into another: the same 12 in the same order after its own. Wrong: another order, or the rules land in Everywhere."
  - "A file has bash * allow and today the terminal asks: the rule is marked and is not added without its own tick. Wrong: one yes for the whole file loosens it."
  - "The rules say never for reading *.env, and a file with read * allow comes after the existing rules: the entry needs its tick, because the new rule would win. Wrong: it is added without one, because it stands behind the old rule."
  - "Replace takes away bash rm -rf * never and the file has no rule for it: the rule that goes is an entry with its own tick. Wrong: only rules that come are looked at."
  - "Two of three such entries have a tick: nothing is written and the third is named. Wrong: two are added and the third is left out without a word."
  - "A file only has stricter rules: no tick is asked. Wrong: every import asks for one."
  - "Replace existing rules: the preview lists the 5 that go, and after the yes only the new ones are there. Wrong: the old ones are gone and nobody was told which."
  - "A rule names C:\\Tools and the level is Everywhere: it is left out with its reason and the others are added. Wrong: every computer gets it."
  - "Somebody adds a rule while the preview is open: nothing is written and a new preview is shown. Wrong: Replace deletes the rule that nobody saw."
  - "Puppet Master ends while it writes: the old list is there, whole. Wrong: half of each."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: imported_rule_loosens_without_a_yes
reasoning_tier: standard
context_scope: permission_rules_file
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-25, reading round 1: the page has Export rules and Import rules and the plan had no command for them"
preserved_exact_tokens:
  - "PS-174"
  - "cmd.permissions.rules.export"
  - "cmd.permissions.rules.import"
  - "accepted_looser_change_refs"
  - "After existing rules"
  - "Before existing rules"
  - "Replace existing rules"
negative_constraints:
  - "Do not take an approval, a key or a sign-in from the file."
  - "Do not let an agent import rules."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-024, ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/Permissions_System.md#PS-170, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### PS-173 - Screenshots For Helpers

```yaml
plan_unit_id: PS-173
unit_type: requirement
status: accepted
owner_doc: Plans/Permissions_System.md
canonical_text: >-
  A helper is an extra AI that works for the assistant. The setting planning.testing.browser-helper-screenshots says whether it
  may see a screenshot of the built-in browser: Ask at first, or Never.
  Ask shows the person the screenshot, the helper, its AI service and the page, each time a helper wants one. A yes
  counts for that screenshot and that helper only. This is stricter than the one yes for a whole browser session that PS-032
  asks for taking a screenshot. That yes still counts for the assistant itself and for taking the picture, and never for
  handing it to a helper.
  The question waits 10 minutes at most, and other work goes on meanwhile. No answer by then is a no. When nobody can answer,
  as in a run without a person, it is a no at once.
  Never refuses at once and asks nobody. After a no of either kind the helper is told so and goes on with the text of the
  page. The work does not stop for it.
  Never wins over every yes that was given before and counts from the next request on, also for helpers at work.
  The setting only makes things stricter. The rules for taking a screenshot (PS-032) and for sending content to an AI
  service (PS-105) stay, and the protected sign-in browser never gives a screenshot.
  It is on the safety list of SSYS-059 with the order Never, Ask: when this computer and the project both have a choice, the
  more careful one counts. So a project cannot ask where the computer says Never. Everywhere is the value for those that have
  none. Only a person changes the setting; an assistant or a helper cannot.
  When the setting cannot be read, the answer is as with Ask.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PS-032, PS-105, PS-144, SSYS-059]
unblocks: []
acceptance_criteria:
  - "Ask and two helpers want the same screenshot: two questions, and a yes to one leaves the other without it. Wrong: one yes for both."
  - "The person allowed screenshots for this browser session: the assistant takes one, and a helper that wants it still asks. Wrong: the yes for the session hands it on."
  - "Nobody answers for 10 minutes: the helper goes on with the text. In a run without a person it does so at once. Wrong: the run waits until the morning."
  - "Never: no question comes, the helper reads the text of the page and ends its work. Wrong: the helper waits, or gets the picture."
  - "Ask is changed to Never while a helper works: its next request is refused. Wrong: an old yes still counts."
  - "This computer has Never and the project has Ask: helpers get none. Wrong: the project's Ask counts because it is nearer."
  - "A project has Never and Everywhere has Ask: helpers in that project get none. Wrong: they ask."
  - "The protected sign-in browser: no screenshot with either choice. Wrong: Ask offers one."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: screenshot_reaches_a_helper_without_a_yes
reasoning_tier: standard
context_scope: helper_screenshots
implementation_surfaces:
  - Plans/Permissions_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q6; the advised way"
preserved_exact_tokens:
  - "PS-173"
  - "planning.testing.browser-helper-screenshots"
negative_constraints:
  - "Do not add a choice that allows screenshots without a yes."
  - "Do not stop the work because a screenshot was refused."
owner_hints:
  - Plans/Permissions_System.md
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-032, ContractName:Plans/Permissions_System.md#PS-105, ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/Settings_System.md#SSYS-059
