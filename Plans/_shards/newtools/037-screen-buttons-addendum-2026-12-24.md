# Shard 037: Screen buttons addendum (2026-12-24)

Source: `Plans/newtools.md`

Source lines: L10657-L10853

Source SHA256: `47059c1e77bb00599b8afa6403276d1f748e685b40ffda2d44783292644a491e`

---

## Screen buttons addendum (2026-12-24)

### N2-246 - A Report Of One Settings Page

```yaml
plan_unit_id: N2-246
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Export a report without keys, in the details of a service on Settings, Providers & Accounts, sends
  cmd.doctor.export_report. There is no second export. Its bounded_selection_ref names the findings of the one service it
  was opened at: its installation, its accounts, its models, and its free routes.
  The report says for each of them whether it is on, its state, the last check with its time, and the reason
  when something is wrong, with the diagnostic notes that stand under More options. It runs no check. Something that was
  never checked says Not checked yet.
  Keys, tokens and sign-in cookies are not in it. An account is not named at all: it is Account 1, Account 2 and so on, in
  the order of the page, and the report says so. A stored key is only said to be stored.
  It is one Markdown text file. The window for saving asks where, on the computer the person sits at, and suggests the name
  of the service with the date. export_destination_ref names that place. The file gets its name when it is whole, and a
  failure or Cancel leaves none.
  The accounts of a service belong to no project. So project_id is null in the request and the result when no project is
  open, and the export works in the same way.
  Every other button on a Settings page that exports a report of that page works in this way with the findings of
  its own page.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-155, N2-244]
unblocks: []
acceptance_criteria:
  - "The report is opened at Claude, which has 4 accounts, one of them signed out: it has Account 1 to Account 4 and says which one needs a sign-in. Wrong: an account name, or the findings of Codex are in it too."
  - "No project is open: the file is made, and project_id is null. Wrong: the button is greyed out, or a project is made up."
  - "A key is stored: the report says that a key is stored. Wrong: its first letters are shown."
  - "A service was never checked: Not checked yet. Wrong: the export sends a request to it."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: report_shows_a_key
reasoning_tier: standard
context_scope: settings_page_report
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 16"
preserved_exact_tokens:
  - "N2-246"
  - "cmd.doctor.export_report"
  - "bounded_selection_ref"
  - "export_destination_ref"
negative_constraints:
  - "Do not add an export command for one page."
owner_hints:
  - Plans/newtools.md
```

ContractRef: ContractName:Plans/newtools.md#N2-155, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/UI_Command_Catalog.md#UCC-147

### N2-247 - The Checks Behind The Settings Pages

```yaml
plan_unit_id: N2-247
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  The table below this unit gives every check button of a Settings page its check. N2-244 says how the button works,
  and section 14.10 has what each check needs and what it says when something is wrong. A button that names more
  than one check in the table sends all of them, each for its own items and with the kind of target in the table, which is
  target_kind in Plans/doctor_contracts.schema.json.
  Check plugin and Check all plugins send the eight checks that N2-154 registers, for one plugin or for each that is
  switched on. They read what the Plugins System last recorded and run nothing of a plugin. When the plugin changed since,
  they say Not up to date and lead to Validate on its page, which is cmd.agent_plugin.validate and no check. Each of the
  eight keeps its own outcome.
  Check backups sends four checks and keeps them apart, as N2-156 asks. Automatic backups that are switched off are a choice
  of the person and no fault.
  Every check here only reads (N2-152). It sends no message, writes no file of the person, starts no work, repairs
  nothing and changes no setting. Where an owner has a command that tests the same thing by reading, the check uses the
  answer of that command and has no second probe.
  Four checks send one small request, which can cost something: doctor.provider.service, doctor.free_route.ready,
  doctor.bsd.advisor and doctor.web.ability. They run only when the person presses the button.
  Run diagnostics on Testing also sends doctor.browser.runtime, doctor.mobile.ios-simulator,
  doctor.mobile.android-emulator and doctor.gui.custom-headless, each only when that tool is switched on. Run diagnostics on
  Agent Tools sends for each tool the check of its owner: the plugin checks, doctor.mcp.provider-ready for a server, and
  doctor.browser.runtime for the built-in browser.
  Check at a program that is still being typed sends the values of the window in draft_probe of the same request: the
  program, its arguments and the computer. target_id is then empty and nothing is saved. This does start the typed program,
  once, for its version or its first message. So only a person can send it, the computer is named beside the button, and
  FileSafe and the permission rules for that command decide first, as if the person had typed it in a terminal: never stops
  it, and asks first is answered in the same window. It runs without a shell, in an empty folder, is ended after 10 seconds,
  and the outcome shows at most 4,000 characters of what it said, masked.
  This check looks at the program and at nothing else: whether it is there, starts and answers. It does not look at a project
  or at a settings file, and the outcome says so: The program was checked. Your project was not looked at.
  The computer is the one where the open project runs. Without an open project it is the one for work without a project,
  general.interaction.no-project-default-computer (SRV-017), and Check works there in the same way. A saved language server
  or formatter that is checked without an open project is checked there too, and the outcome says what was not looked at.
  A check of a Persona or a crew takes no model into account, because neither holds one (MS-097).
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-152, N2-154, N2-156, N2-244, N2-245]
unblocks: []
acceptance_criteria:
  - "Check every destination with four destinations that are on: four outcomes and no message anywhere. Wrong: a tiny test message each."
  - "Check formatter on Prettier: its own sample is formatted, and the files of the project have the same content and time. Wrong: a file of the project is tidied."
  - "An account is at its limit: Check every service says so with the time it ends and sends no request with it. Wrong: No answer."
  - "A paired phone is switched off: Not seen since its last time. Wrong: a fault, or the pairing is ended."
  - "Check backups with automatic backups off, a verified backup from today and a kit that was never tested: only the kit has a finding. Wrong: one shared outcome, or a fault because the schedule is off."
  - "Check plugin at a plugin whose files changed since it was taken in: Not up to date, and nothing of it ran. Wrong: Doctor validates or starts it."
  - "/tmp/x is typed as the program and a rule says never for it: it is not started and the rule is named. Wrong: it runs because nothing was saved."
  - "An agent sends a request with draft_probe: refused, and nothing is started. Wrong: a check is a way to run any program."
  - "No project is open and zls is typed: the button names the computer for work without a project, zls answers there, and the outcome says that no project was looked at. Wrong: greyed out, or a fault because no file of a project was found."
  - "Every check in the table has exactly one row in section 14.10, and the eight of plugins stand in N2-154. Wrong: a button whose check only this table names."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: check_changes_something_or_passes_without_proof
reasoning_tier: standard
context_scope: settings_page_doctor_table
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, groups 1, 4, 9, 10, 14, 16, 20, 21, 22, 24, 25, 26 and 27"
preserved_exact_tokens:
  - "N2-247"
  - "ui.doctor.run_check"
  - "target_kind"
  - "draft_probe"
  - "doctor.backup.destination"
  - "doctor.backup.policy"
  - "doctor.backup.snapshot"
  - "doctor.backup.recovery_set"
  - "doctor.notifications.destination"
  - "doctor.persona.valid"
  - "doctor.history.readable"
  - "doctor.provider.service"
  - "doctor.free_route.ready"
  - "doctor.server.reachable"
  - "doctor.client.paired"
  - "doctor.skill.valid"
  - "doctor.source_control.service"
  - "doctor.source_control.tool"
  - "doctor.testing.setup"
  - "doctor.testing.tools"
  - "doctor.testing.debug_profile"
  - "doctor.toolchain.language_server"
  - "doctor.toolchain.formatter"
  - "doctor.plugin.manifest_resolution"
  - "doctor.plugin.conformance"
  - "doctor.plugin.containment"
  - "doctor.plugin.supply_chain"
  - "doctor.plugin.permission_update_review"
  - "doctor.plugin.runtime_bounds"
  - "doctor.plugin.rollback_health"
  - "doctor.plugin.promoted_routine_freshness"
negative_constraints:
  - "Do not send a message, write into the project or repair from a check."
  - "Do not give a check button a command of its own."
  - "Do not start a typed program for an agent or against a permission rule."
owner_hints:
  - Plans/newtools.md
```

| Settings page and button | Check | One run for | Kind of target | Owner of the truth |
|---|---|---|---|---|
| Backup & Restore > Check backups | `doctor.backup.destination` | one backup destination | `backup_destination` | `Plans/Backup_Restore_System.md#BRS-011` |
| Backup & Restore > Check backups | `doctor.backup.policy` | the backup schedule of this server | `backup_policy` | `Plans/Backup_Restore_System.md#BRS-011` |
| Backup & Restore > Check backups | `doctor.backup.snapshot` | the newest complete backup | `backup_snapshot` | `Plans/Backup_Restore_System.md#BRS-031` |
| Backup & Restore > Check backups | `doctor.backup.recovery_set` | the recovery kit | `backup_recovery_set` | `Plans/Backup_Restore_System.md#BRS-012` |
| Notifications & Sounds > Check every destination | `doctor.notifications.destination` | one alert destination | `notification_destination` | `Plans/UI_Command_Catalog.md#UCC-103` |
| Personas & Crews > Check all | `doctor.persona.valid` | one Persona or one crew | `persona` or `crew` | `Plans/Personas.md#P-011` |
| History & Artifacts > Run diagnostics | `doctor.history.readable` | one part of History: activity, sessions, artifacts or keep-for rules | `history_part` | `Plans/storage-plan.md#SP-340` |
| Providers & Accounts > Check connection, Check every service | `doctor.provider.service` | one AI service with its accounts | `provider_service` | `Plans/Models_System.md#MS-135` |
| Providers & Accounts > Check route | `doctor.free_route.ready` | one free route | `free_model_route` | `Plans/Models_System.md#MS-121` |
| Server & Project Location > Check server and devices | `doctor.server.reachable` | one server | `server` | `Plans/Server_System.md#SRV-012` |
| Server & Project Location > Check device, Check server and devices | `doctor.client.paired` | one paired device | `client` | `Plans/Server_System.md#SRV-001` |
| Skills > Check all, Check requirements | `doctor.skill.valid` | one skill | `skill` | `Plans/Skills_System.md#SS-035` |
| Source Control > Check connection, Run diagnostics | `doctor.source_control.service` | one connected code service | `source_control` | `Plans/Shared_Integration_Runtime.md#SIR-019` |
| Source Control > Check tool, Run diagnostics | `doctor.source_control.tool` | one local tool, such as Git, Jujutsu or Git LFS | `source_control` | `Plans/Source_Control_System.md#SCS-005` |
| Testing > Run diagnostics | `doctor.testing.setup` | the test setup of this project | `project` | `Plans/Automated_Testing_System.md#ATS-001` |
| Testing > Check test tools | `doctor.testing.tools` | the build tools and test runners on one computer | `execution_host` | `Plans/Automated_Testing_System.md#ATS-001` |
| Testing > Debug > Check launch | `doctor.testing.debug_profile` | one debug profile | `debug_profile` | `Plans/Automated_Testing_System.md#ATS-001` |
| Toolchain > Check server, Run diagnostics of a server, and Check at the program | `doctor.toolchain.language_server` | one language server | `language_server` | `Plans/LSPSupport.md#LSPS-194` |
| Toolchain > Check formatter, Run diagnostics of a formatter, and Check at the program | `doctor.toolchain.formatter` | one formatter | `formatter` | `Plans/Formatters_System.md#FS-007` |
| Plugins > Check all plugins, Check plugin | `doctor.plugin.manifest_resolution`, `doctor.plugin.conformance`, `doctor.plugin.containment`, `doctor.plugin.supply_chain`, `doctor.plugin.permission_update_review`, `doctor.plugin.runtime_bounds`, `doctor.plugin.rollback_health`, `doctor.plugin.promoted_routine_freshness` | one plugin | `plugin` | `Plans/newtools.md#N2-154` |

ContractRef: ContractName:Plans/newtools.md#N2-152, ContractName:Plans/newtools.md#N2-154, ContractName:Plans/newtools.md#N2-156, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/newtools.md#N2-245, ContractName:Plans/Backup_Restore_System.md#BRS-011, ContractName:Plans/Backup_Restore_System.md#BRS-031, ContractName:Plans/Backup_Restore_System.md#BRS-012, ContractName:Plans/UI_Command_Catalog.md#UCC-103, ContractName:Plans/Personas.md#P-011, ContractName:Plans/storage-plan.md#SP-340, ContractName:Plans/Models_System.md#MS-135, ContractName:Plans/Models_System.md#MS-121, ContractName:Plans/Server_System.md#SRV-012, ContractName:Plans/Server_System.md#SRV-001, ContractName:Plans/Skills_System.md#SS-035, ContractName:Plans/Shared_Integration_Runtime.md#SIR-019, ContractName:Plans/Source_Control_System.md#SCS-005, ContractName:Plans/Automated_Testing_System.md#ATS-001, ContractName:Plans/LSPSupport.md#LSPS-194, ContractName:Plans/Formatters_System.md#FS-007
