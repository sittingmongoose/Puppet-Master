# Shard 064: Screen buttons addendum (2026-12-24)

Source: `Plans/UI_Command_Catalog.md`

Source lines: L22635-L23104

Source SHA256: `c43db35973dae33fc106555da3490eaeb8f198e9d1b4706a27a0beb0df14b3bc`

---

## Screen buttons addendum (2026-12-24)

### UCC-257 - Export History

```yaml
plan_unit_id: UCC-257
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  Export under More options of the Timeline sends cmd.history.export. It is the action of the row
  general.interaction.history-export: a file of chats and events, with secrets left out.
  It takes what the Timeline is set to show, the open project or all projects (general.interaction.history-scope), and the
  chats without a project belong to the second. The window says how many chats and events that is.
  The person chooses the format. JSON + Markdown is chosen at first and holds both forms. JSON can be read in again. Markdown
  is only for reading. Encrypted archive is JSON + Markdown locked with a password that the person types twice. The whole zip
  is locked as one file in the format age, version 1 (age-encryption.org/v1), with that password. So nothing in it can be read
  without the password, no name of a file, a project or a chat either. The name that the window suggests is
  puppet-master-history with the date and the ending .zip.age, and names nothing of what is inside. A person can open it
  without Puppet Master too: the free program age asks for the password and gives back the zip.
  JSON + Markdown and JSON are one zip with manifest.json, and so is what the locked file holds. manifest.json names the kind and version of the archive, the version of
  Puppet Master, the time, the projects, and every part with its content hash. Each chat and event keeps its own identity.
  Include artifact files is off at first. Then the archive has the name, size and hash of each artifact and not its content.
  With Markdown it is greyed out, because that is one file for reading, and says so.
  Secrets are masked by the profile that masks them in the inspector. Permissions, keys, sign-ins and the text of files the
  person did not save are never in it. The password is not kept anywhere, and the window says that nobody can open the
  archive without it.
  The file gets its name when it is whole. A failure or Cancel leaves none. What could not be read is counted, and the window
  and the manifest say the number. Nothing in the history changes, and viewer mode does not hinder it.
  Like every export of History it needs a list that is up to date (OP-027): while it is not, Export is greyed out with
  stale_projection and Rebuild is offered.
  cmd.history.export_selected, export_bundle and export_filtered_view stay the export of documents and runs in the
  Orchestrator, and cmd.chat.export stays the export of one chat.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, UCC-100, OP-027]
unblocks: []
acceptance_criteria:
  - "All projects are shown, with 40 chats, 3 of them without a project: the archive has 40. Wrong: 37, or the button asks for a project."
  - "A chat has a password in a command: the archive has the mask. Wrong: the password."
  - "Include artifact files is off: a recording of 48 MB is there with name, size and hash, and the archive is small. Wrong: the recording is missing without a word."
  - "Include artifact files is on and the person changes to Markdown: the switch is greyed out and off, and one .md file comes. Wrong: a zip with the ending .md, or the artifact files are left out without a word."
  - "The list of the Timeline is out of date: Export is greyed out and Rebuild is offered. Wrong: an archive that leaves out the newest chats without a word."
  - "Encrypted archive: a zip program finds no list of files in it, and no name of a chat can be read without the password. Wrong: the texts are locked and the names of the files show the chats."
  - "The program age opens the archive with the password on a computer without Puppet Master: a zip with manifest.json comes out. Wrong: only Puppet Master can read it."
  - "The archive is saved while the project recipe-api is open: the suggested name has the date and not recipe-api. Wrong: the name tells what is inside"
  - "Two events cannot be read: the window and the manifest say 2. Wrong: it looks complete."
  - "The disk is full in the middle: no file with the chosen name exists. Wrong: half an archive."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: export_shows_a_secret_or_looks_complete
reasoning_tier: standard
context_scope: history_export
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-25, reading round 1: the row general.interaction.history-export had no command"
preserved_exact_tokens:
  - "UCC-257"
  - "cmd.history.export"
  - "general.interaction.history-export"
  - "general.interaction.history-scope"
  - "manifest.json"
  - "age-encryption.org/v1"
negative_constraints:
  - "Do not put a secret, a permission or the password into the archive or a log."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-100, ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/Orchestrator_Page.md#OP-027

### UCC-253 - Commands For The Last Settings Buttons

```yaml
plan_unit_id: UCC-253
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  The table below this unit registers 22 commands. Each has one owner unit, which says what the person sees, and one
  handler.
  cmd.skills.open_source_for_edit had its name before (SS-035) and gets its row here. The others are new, and no
  command that was there does the same.
  Each answers with a UICommandResponse (Plans/ui_command_response.schema.json). An answer that nothing changed names its
  reason. A command that changes something carries an idempotency_key, and a repeat with the same key gives the first answer
  again and changes nothing. A command that only reads, opens or writes a file the person asked for has none, and its row
  says so. Only cmd.artifacts.save_copy has one all the same, because each Download is noted in the export records of RAP-014
  and a repeat must not be noted twice.
  cmd.free_models.route.enable has its own request and result instead, beside those of its other half.
  Each command is handler_unavailable until its handler exists. No command here writes a new kind of event record.
  Every other button of the lists of 2026-12-24 uses a command that was there before. WM-127 names their places.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, CRAU-142, SRV-019, MI-066, PS-171, PS-172, MS-222, MS-223, SS-062, RAP-151, MI-067, SRV-020, SRV-021, MI-065, MI-068, PS-174, UCC-257, RAP-153]
unblocks: []
acceptance_criteria:
  - "The table holds exactly 22 commands, and each has one row in Plans/Wiring_Matrix.production.json. Wrong: a command that only the page of its button names."
  - "cmd.crew.change is sent twice with one idempotency_key: one crew exists and both answers name it. Wrong: two crews."
  - "Update of a skill sends cmd.skill.add. Wrong: a second command for the update."
  - "A row without idempotency_key says why. Wrong: a command that changes something has none."
  - "Without a handler, Start Docker says that it is not available. Wrong: the button says that it is starting."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_without_a_registered_command
reasoning_tier: standard
context_scope: settings_button_commands
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, 30 groups, and names by judgement"
preserved_exact_tokens:
  - "UCC-253"
  - "cmd.docker.engine.start"
  - "cmd.server.ssh.key.create"
  - "cmd.mcp.server.sign_out"
  - "cmd.permissions.explain"
  - "cmd.permissions.audit.export"
  - "cmd.free_models.route.enable"
  - "cmd.crew.change"
  - "cmd.skill.set_enabled"
  - "cmd.skill.remove"
  - "cmd.skills.open_source_for_edit"
  - "cmd.artifacts.save_copy"
  - "cmd.mcp.server.refresh_sign_in"
  - "cmd.server.ssh.keys.discover"
  - "cmd.server.ssh.key.add"
  - "cmd.server.ssh.key.rename"
  - "cmd.server.ssh.key.remove"
  - "cmd.mcp.server.set_project_switch"
  - "cmd.mcp.server.remove"
  - "cmd.permissions.rules.export"
  - "cmd.permissions.rules.import"
  - "cmd.history.export"
  - "cmd.artifacts.keep_for"
negative_constraints:
  - "Do not add a second command for a button that one of these serves."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

| Command ID | Label | Description | Payload | Preconditions | disabled_reasons | command_kind | Owner | Sole future handler |
|---|---|---|---|---|---|---|---|---|
| `cmd.docker.engine.start` | Start Docker | Starts the engine of one runtime context where it is one of the three that Puppet Master can start, and asks the engine again | `{ capability_snapshot_ref, runtime_context_ref, confirmed_host_ref?, idempotency_key }`; confirmed_host_ref is required to start an engine that is reached over SSH and names the computer the person said yes to; Docker Desktop, the Docker service and Colima are started, and any other engine is only asked once more | a person sent it and the state of the context is not_running, whatever its engine is | `permission_required`, `unreachable`, `stale_projection` | `domain_action` | `Plans/Containers_Registry_and_Unraid.md#CRAU-142` | `handlers::docker::engine_start` |
| `cmd.server.ssh.key.create` | Make SSH Key | Makes one key pair on one computer and lists its public half | `{ server_id, name, key_type, idempotency_key }`; key_type = ed25519 or rsa_4096; the answer has public_key_id, name, key_type, fingerprint and public_key | a person sent it and the computer can keep a private key | `permission_required`, `storage_read_only`, `unreachable` | `domain_action` | `Plans/Server_System.md#SRV-019` | `handlers::server::ssh_key_create` |
| `cmd.mcp.server.sign_out` | Sign Out Of MCP Server | Ends the saved sign-in that one or more MCP servers share | `{ server_id, expected_revision, affected_server_ids[], idempotency_key }`; affected_server_ids holds every server that is signed out: this one and each other one that the person saw named; the answer has revoked = true or false, and false stands for every answer of the provider that is no confirmation | the server has a saved sign-in | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/MCP_Integration.md#MI-066` | `handlers::mcp::sign_out` |
| `cmd.permissions.explain` | Explain Permission | Says what would happen to one action now and which rule decides, and runs nothing | `{ action_kind, action_value, project_id?, mode?, persona_id?, computer_key?, thread_id? }`; computer_key has kind and id, with the kind server or execution_host, as PS-144 asks; thread_id is the open chat, whose approvals count; action_kind = command, file_read, file_change, web_address or tool; the answer has decision, the mode, Persona and computer it took, and steps[] with layer, rule_id?, answer and decides; rule_id is missing where no rule matched; it changes nothing and has no idempotency_key | the permission rules can be read | `stale_projection`, `unreachable` | `domain_action` | `Plans/Permissions_System.md#PS-171` | `handlers::permissions::explain` |
| `cmd.permissions.audit.export` | Export Audit Report | Writes the profiles, rules, protected paths and the permission audit into one masked file | `{ project_id?, computer_key?, from_utc?, to_utc?, destination_ref }`; computer_key has kind and id, with the kind server or execution_host, as PS-144 asks, and is the computer whose rules are in the report; computer_key left out = this computer; from_utc or to_utc left out = no limit on that side; the answer has record_count, unreadable_count, first_record_utc and last_record_utc; it changes nothing and has no idempotency_key | the audit can be read and the chosen place can be written | `permission_required`, `unreachable` | `domain_action` | `Plans/Permissions_System.md#PS-172` | `handlers::permissions::audit_export` |
| `cmd.free_models.route.enable` | Turn On | Turns one free route on for future choices | `enable_request` of Plans/free_models_route_contracts.schema.json | the route is in the current catalog | `stale_projection`, `permission_required`, `storage_read_only`, `degraded` | `domain_action` | `Plans/Models_System.md#MS-222` | `handlers::models::enable_free_route` |
| `cmd.crew.change` | Change Crew | Saves or deletes one crew | `{ operation, crew_id?, expected_revision?, name?, lineup?, assignment_strategy?, parallelism?, member_handoff?, idempotency_key }`; operation = save or delete; save has name, lineup, assignment_strategy, parallelism and member_handoff, and crew_id only for a crew that exists; delete has crew_id; expected_revision is required with crew_id; lineup is a `saved_crew_lineup` with at least two members; assignment_strategy = manager_directed, member_claim or same_task; parallelism = 1 to 8; member_handoff = task_summary, test_results, screens_and_findings or full_notes; the answer has crew_id and revision | the record of saved crews exists (SP-3208) and can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Models_System.md#MS-223` | `handlers::models::crew_change` |
| `cmd.skill.set_enabled` | Switch Skill | Turns one skill on or off wherever its home reaches | `{ skill_id, home, project_id?, only_in_project_id?, expected_revision, enabled, idempotency_key }`; home = everywhere or project; project_id is required for home = project; only_in_project_id is only for home = everywhere and names the one project the switch counts for; enabled = true, false or null, and null, only with only_in_project_id, takes the project's own value away | the skill store can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Skills_System.md#SS-062` | `handlers::skills::set_enabled` |
| `cmd.skill.remove` | Remove Skill | Removes one skill with its switch and its granted permissions | `{ skill_id, expected_content_sha256, home, project_id?, seen_persona_ids[], idempotency_key }`; home = everywhere or project; project_id is required for home = project; seen_persona_ids holds every Persona that the question named | the skill does not come with Puppet Master and the skill store can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Skills_System.md#SS-062` | `handlers::skills::remove` |
| `cmd.skills.open_source_for_edit` | Edit Skill | Opens the SKILL.md of one skill in the editor | `{ skill_id, home, project_id? }`; home = everywhere or project; project_id is required for home = project; it changes nothing and has no idempotency_key | the skill has a file of its own that may be changed | `permission_required`, `storage_read_only`, `unreachable` | `navigation_wrapper` | `Plans/Skills_System.md#SS-062` | `handlers::skills::open_source_for_edit` |
| `cmd.artifacts.save_copy` | Download Artifact | Writes a whole copy of one artifact where the person chooses | `{ artifact_id, project_id?, destination_ref, idempotency_key }`; the answer has content_sha256 and export_id | the content of the artifact is there and whole | `permission_required`, `unreachable`, `stale_projection` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-151` | `handlers::artifacts::save_copy` |
| `cmd.mcp.server.refresh_sign_in` | Refresh MCP Server Sign-In | Asks the service for a fresh token of a saved sign-in now | `{ server_id, expected_revision, idempotency_key }`; the answer has server_ids[] that use the sign-in | the server has a saved sign-in, its service gives a refresh, and it has not refused one since the last sign-in | `permission_required`, `storage_read_only`, `stale_projection`, `unreachable` | `domain_action` | `Plans/MCP_Integration.md#MI-067` | `handlers::mcp::refresh_sign_in` |
| `cmd.server.ssh.keys.discover` | Find SSH Keys | Lists the SSH keys that are already on one computer and reads public halves only | `{ server_id }`; the answer has keys[] with name, public_key?, key_type?, fingerprint?, place?, in_list and too_weak, and agent_reached; public_key, key_type and fingerprint are null for a private half without a public one; place is null for a key that only the SSH agent has; it changes nothing and has no idempotency_key | the computer can be reached and a person opened the window | `permission_required`, `unreachable` | `domain_action` | `Plans/Server_System.md#SRV-020` | `handlers::server::ssh_keys_discover` |
| `cmd.server.ssh.key.add` | Add SSH Key | Adds the public half of a key that exists to the list of one server | `{ server_id, source_kind, name, public_key, place?, idempotency_key }`; source_kind = found, key_file or pasted; public_key is the one line of the public half; place is the file it was read from and is left out for pasted and for a key that only the SSH agent has; the answer has public_key_id, name, key_type, fingerprint and already_in_list | a person sent it and the key is of a type and strength that SRV-020 takes | `permission_required`, `storage_read_only`, `unreachable` | `domain_action` | `Plans/Server_System.md#SRV-020` | `handlers::server::ssh_key_add` |
| `cmd.server.ssh.key.rename` | Rename SSH Key | Gives one key of the list another name and changes nothing else | `{ server_id, public_key_id, expected_revision, name, idempotency_key }`; the answer has public_key_id, name and revision | a person sent it and the list of SSH keys can be written | `permission_required`, `storage_read_only`, `stale_projection`, `unreachable` | `domain_action` | `Plans/Server_System.md#SRV-021` | `handlers::server::ssh_key_rename` |
| `cmd.server.ssh.key.remove` | Remove SSH Key | Takes one key off the list and out of everything that uses it, and deletes no key file | `{ server_id, public_key_id, expected_revision, seen_use_refs[], idempotency_key }`; seen_use_refs holds every server, SSH computer and Git setup that the question named, an empty list for none; the answer has use_refs[] that need another key now | a person sent it and the list of SSH keys can be written | `permission_required`, `storage_read_only`, `stale_projection`, `unreachable` | `domain_action` | `Plans/Server_System.md#SRV-021` | `handlers::server::ssh_key_remove` |
| `cmd.mcp.server.set_project_switch` | Switch MCP Server For One Project | Turns one server, or some of its tools, on or off for one project only | `{ server_id, project_id, expected_revision, server_switch?, tool_switches[]?, idempotency_key }`; server_switch = on, off or as_everywhere; each of tool_switches has tool_ref and switch with the same three values; at least one of the two is there; as_everywhere takes the project's own value away | the server has scope global and the MCP registry can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/MCP_Integration.md#MI-065` | `handlers::mcp::set_project_switch` |
| `cmd.mcp.server.remove` | Remove MCP Server | Takes one MCP server off the list with its tools, its switches and what only it used | `{ server_id, expected_revision, seen_user_refs[], idempotency_key }`; seen_user_refs holds every project, Persona and skill that the question named | the server is Puppet Master's own and does not come from a plugin | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/MCP_Integration.md#MI-068` | `handlers::mcp::remove` |
| `cmd.permissions.rules.export` | Export Rules | Writes the permission rules of one level into one file | `{ level, project_id?, computer_key?, destination_ref }`; level = project, computer or everywhere; project_id is required for project; computer_key is required for computer and has kind and id, with the kind server or execution_host, as PS-144 asks; the answer has rule_count; it changes nothing and has no idempotency_key | the rules can be read and the chosen place can be written | `permission_required`, `unreachable` | `domain_action` | `Plans/Permissions_System.md#PS-174` | `handlers::permissions::rules_export` |
| `cmd.permissions.rules.import` | Import Rules | Reads a file of permission rules, shows what would change, and adds them after a yes | `{ phase, file_ref, level, project_id?, computer_key?, placement, preview_id?, accepted_looser_change_refs[]?, idempotency_key }`; phase = preview or apply; level = project, computer or everywhere; project_id is required for project; computer_key is required for computer and has kind and id, with the kind server or execution_host, as PS-144 asks; placement = after, before or replace; preview_id is required for apply; accepted_looser_change_refs names every entry of looser_changes[] that the person ticked, and apply writes nothing when one is missing; the answer has preview_id, rules[] with their marks, removed_rules[], looser_changes[] with change_ref, the rule, and whether it comes, goes or moves, and the new revision after apply | a person sent it; for apply, the rules can be written and the preview still fits | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Permissions_System.md#PS-174` | `handlers::permissions::rules_import` |
| `cmd.history.export` | Export History | Writes chats and events into one archive with secrets left out | `{ scope, project_id?, format, include_artifact_files, password_ref?, destination_ref }`; scope = project or all; project_id is required for scope = project; format = json_and_markdown, json, markdown or encrypted; include_artifact_files is false for format = markdown; password_ref is required for encrypted and names the protected field, never the password; the answer has chat_count, event_count, unreadable_count and content_sha256; it changes nothing and has no idempotency_key | the history can be read, its list is up to date and the chosen place can be written | `permission_required`, `unreachable`, `stale_projection` | `domain_action` | `Plans/UI_Command_Catalog.md#UCC-257` | `handlers::history::export` |
| `cmd.artifacts.keep_for` | Keep Artifact For | Sets how long one artifact is kept, or lets the general rule count again | `{ artifact_id, project_id?, keep_for, expected_retention_revision, expected_hold_sha256?, idempotency_key }`; keep_for = 7_days, 30_days, 90_days, 1_year or rule; expected_retention_revision is 0 for an artifact that never had a choice of its own; expected_hold_sha256 is required for a pinned artifact; a day that is over is refused; the answer has expires_at_utc, null when nothing ends it | the lifecycle record exists (SP-3208), the artifact has content and storage can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-153` | `handlers::artifacts::keep_for` |

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-142, ContractName:Plans/Server_System.md#SRV-019, ContractName:Plans/MCP_Integration.md#MI-066, ContractName:Plans/Permissions_System.md#PS-171, ContractName:Plans/Permissions_System.md#PS-172, ContractName:Plans/Models_System.md#MS-222, ContractName:Plans/Models_System.md#MS-223, ContractName:Plans/Skills_System.md#SS-062, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-151, ContractName:Plans/MCP_Integration.md#MI-067, ContractName:Plans/Server_System.md#SRV-020, ContractName:Plans/Server_System.md#SRV-021, ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/MCP_Integration.md#MI-068, ContractName:Plans/Permissions_System.md#PS-174, ContractName:Plans/UI_Command_Catalog.md#UCC-257, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-153, ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/Wiring_Matrix.md#WM-127

### UCC-254 - Import A History Archive

```yaml
plan_unit_id: UCC-254
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  Import under More options of the Timeline adds chats and records from a file that Puppet Master exported before. It
  sends cmd.history.import, first with phase preview and after the yes with phase apply. Where the entries go is chosen before the
  preview, and both requests name it.
  It takes these files and no other: the archive of cmd.history.export (UCC-257) in its forms JSON + Markdown, JSON and
  Encrypted archive; the zip or JSON of cmd.history.export_selected, export_bundle and export_filtered_view, whose documents
  and runs arrive as records to read; and one chat that cmd.chat.export wrote as JSON. Chats without a project are taken like
  all others. A file with only Markdown, HTML or PDF is refused with the words: This file is only for reading. So is, with
  its reason, an archive that is damaged, whose parts do not fit its manifest, or that a newer version wrote.
  An encrypted archive is a zip that is locked as one file in the format age, version 1 (UCC-257). It asks for its password in a
  protected field, for the preview, for the apply and when an import goes on. The password is used for that request only and is not kept.
  When the lock does not open, a wrong password and a damaged beginning of the file look the same, and the window says both: The
  password does not fit, or the file is damaged at its beginning. When it opens and a later part does not fit, the file is
  damaged, and the window says only that. A file that asks for more than the work factor 22 is refused before any work begins,
  because it could hold up the computer for hours.
  The preview changes nothing. It names how many chats and records are new, how many are here already with the same
  content, how many are here with other content, and what cannot be read.
  Whether something is here already is told by its identity in the archive and the hash of its content, and never by its
  name. An imported entry keeps both, also when it got a new identity here. So the same archive brings nothing a second time.
  For what is here with other content the person chooses If a session already exists: Keep both, which is chosen at first,
  Merge matching sessions, or Skip it.
  Keep both gives the imported one a new identity and adds the date of the import to its name.
  Merge adds to the chat that is here what only the archive has, as a part of its own that is marked with the archive and the
  date. Nothing that is here is changed or removed. Where both have the same message with other words, both stay, one after
  the other. A chat that is at work just then is not merged: it is named, and the same import can be repeated.
  No choice overwrites or deletes anything.
  The entries go into the project the page shows, or to No project. When the page shows All projects, each entry goes to the
  project it came from, told by its identity, and to No project when that one is not here. The answer of the preview counts for each
  project by itself, and so the window says before the yes how many go where. Each entry says that it was imported, from which archive and when.
  Artifact files in the archive arrive as artifacts of the chat or run they belong to, each with its hash checked, and count
  like the chats in the preview. An archive without them brings name, size and hash, and such a row says: Its file was not
  in the archive.
  Nothing that comes in runs. A Goal or run that was going on in the archive arrives as stopped. An imported chat
  can be read and continued like any other. Permissions, keys and sign-ins are never taken from an archive.
  Each chat arrives whole or not at all. The first apply gives the import an import_job_id, and each chat that arrived is
  noted there in import_job_record, which is there after a restart too. When the import breaks off, the page offers Go on with it. It
  sends phase go_on with the import_job_id, and needs no preview_id: the record has where the entries go, the answer for those
  that are here, and the state of the history that the preview saw. It skips what has arrived and
  adds the rest. What it wrote itself does not count as a change of the history. When the file is no longer at its place, the page
  asks for it, and a file with another hash is refused.
  When the history was changed by another hand since that preview, nothing more is added. The answer is stale_projection with a
  new preview of the rest, and the yes to it is an apply with that preview_id and the same import_job_id. The same goes for an
  archive that changed between preview and apply, with a new preview of all of it.
  Not yet: no stored record keeps such a job. SP-3208 is the step that brings import_job_record. Until it is done, Import is
  greyed out with handler_unavailable. The command writes no new kind of event record.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, UCC-100, UCC-257, SP-3208]
unblocks: []
acceptance_criteria:
  - "An archive with 12 chats, 3 of them here with other content, Keep both: 12 chats more, and the 3 have the date of the import in their name. Wrong: 9 more, or the 3 are overwritten."
  - "The same archive again: 12 already here and nothing is added. Wrong: the 3 with the date in their name are added once more."
  - "Merge, and the chat here has 20 messages while the archive has 18 of them and 4 others: it then has 24, and the 4 are marked as imported. Wrong: the 2 that only stood here are gone."
  - "Merge, and an assistant is answering in one of the chats: that one is named and left as it is, and the others are merged. Wrong: its running answer is mixed with old messages."
  - "The app is closed after 5 of 12 chats that go to recipe-api. After a restart another project is open and the person presses Go on with it: the other 7 come, also to recipe-api, with the answer chosen before. Wrong: the 5 are there twice, or the import says that the history changed."
  - "All projects is shown and the archive has 5 chats of recipe-api, which is here, and 2 of a project that is not: 5 go to recipe-api and 2 to No project, and the window said so. Wrong: all 7 go to the project that was open last, or a project is made without a question."
  - "An archive with artifact files has a recording of one chat: it opens from that chat. The same archive made without them: the row stands there and says that its file was not in the archive. Wrong: the recording is dropped without a word."
  - "Before SP-3208 is done: Import is greyed out and says why. Wrong: an import that breaks off cannot be taken up again."
  - "A chat without a project that cmd.chat.export wrote as JSON is imported to No project. Wrong: it is refused because it names no project."
  - "A file with only Markdown: refused with its sentence. Wrong: a chat with one long message."
  - "A wrong password: the window says that the password does not fit or the beginning is damaged, asks again, and nothing is written. The right password on a file whose last part was cut off: it says damaged. Wrong: a wrong password is called damage and nothing else, or damage in the middle is called a wrong password."
  - "An import from a locked file broke off: Go on with it asks for the password again and for nothing else. Wrong: the password was kept, or the page asks for the target once more."
  - "A chat is changed here between the break and Go on with it: nothing is added, a new preview counts the rest, and its yes brings the rest under the same import_job_id. Wrong: the 5 that arrived are added again, or the change is written over."
  - "A Goal that ran when it was exported arrives as stopped. Wrong: it starts to work."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_without_a_registered_command
reasoning_tier: standard
context_scope: history_import
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q3; the advised way"
preserved_exact_tokens:
  - "UCC-254"
  - "cmd.history.import"
negative_constraints:
  - "Do not overwrite or delete a chat with an import."
  - "Do not start work from an archive."
  - "Do not take permissions, keys or sign-ins from an archive."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

| Command ID | Label | Description | Payload | Preconditions | disabled_reasons | command_kind | Owner | Sole future handler |
|---|---|---|---|---|---|---|---|---|
| `cmd.history.import` | Import History | Reads a history archive, shows what would change, and adds it after a yes | `{ phase, archive_ref?, password_ref?, target?, project_id?, collision_answer?, preview_id?, import_job_id?, idempotency_key }`; phase = preview, apply or go_on; archive_ref and target are required for preview; archive_ref and target are required for apply; collision_answer and preview_id are required for apply; import_job_id is required for go_on; go_on takes everything else from import_job_record, and archive_ref only when the file has moved since; import_job_id is in an apply only after a new preview of an import that broke off; password_ref names the protected field of an encrypted archive, never the password, and is asked for with each request; target = this_project, own_projects or no_project; project_id is required for target = this_project; collision_answer = keep_both, merge or skip; the answer has preview_id, import_job_id and projects[], one entry for each project that something goes to, with project_id, null for No project, and counts for new, already_here, conflict, kept_both, merged, skipped, at_work and unreadable | the record of import jobs exists (SP-3208) and the archive can be read; for apply, storage can be written and the preview still fits the archive and the history | `permission_required`, `storage_read_only`, `stale_projection`, `unreachable` | `domain_action` | `Plans/UI_Command_Catalog.md#UCC-254` | `handlers::history::import` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/UI_Command_Catalog.md#UCC-100, ContractName:Plans/UI_Command_Catalog.md#UCC-257, ContractName:Plans/storage-plan.md#SP-3208

### UCC-255 - Commands To Delete An Artifact And Bring It Back

```yaml
plan_unit_id: UCC-255
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  The table below this unit registers the three commands of RAP-152, which says what the person sees.
  Each answers with a UICommandResponse (Plans/ui_command_response.schema.json). An answer that nothing changed names its
  reason, and a repeat with the same idempotency_key gives the first answer again and changes nothing.
  All three are handler_unavailable until SP-3208 is done and their handlers exist. None writes a new kind of event record.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, RAP-152]
unblocks: []
acceptance_criteria:
  - "Delete is sent twice with one idempotency_key: one entry stands under Recently removed. Wrong: the second one deletes the content."
  - "Bring back on an entry whose 7 days are over changes nothing and says so. Wrong: an empty artifact appears."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_without_a_registered_command
reasoning_tier: standard
context_scope: artifact_delete_commands
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q4; the advised way"
preserved_exact_tokens:
  - "UCC-255"
  - "cmd.artifacts.delete"
  - "cmd.artifacts.restore"
  - "cmd.artifacts.cleanup.keep"
negative_constraints:
  - "Do not delete anything that the question did not name."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

| Command ID | Label | Description | Payload | Preconditions | disabled_reasons | command_kind | Owner | Sole future handler |
|---|---|---|---|---|---|---|---|---|
| `cmd.artifacts.delete` | Delete Artifact | Moves one artifact, or one group of the cleanup list, to Recently removed, where it stays for 7 days | `{ items[], cleanup_group?, seen_use_refs[], idempotency_key }`; cleanup_group = temporary_artifacts, expired_recordings or stale_sessions, and left out for a single artifact; each item has item_kind, artifact or chat, project_id?, and artifact_id with expected_content_sha256 for an artifact, with expected_hold_sha256 when it is pinned, or thread_id with expected_thread_revision for a chat; a single artifact is one item; a chat stands only in the group stale_sessions; seen_use_refs holds every run and finished piece of work that the question named; the answer has for each item removed or its reason, and gone_at_utc | a person sent it, the lifecycle record exists (SP-3208) and storage can be written | `permission_required`, `storage_read_only`, `stale_projection`, `operation_in_progress` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-152` | `handlers::artifacts::delete` |
| `cmd.artifacts.restore` | Bring Back Artifact | Brings one entry back from Recently removed with the keep-for time and the pin it had | `{ removal_id, idempotency_key }`; removal_id names the entry of Recently removed, an artifact or a cleanup group; the answer has for each item brought_back or its reason, and expires_at_utc | the entry is in Recently removed and storage can be written | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-152` | `handlers::artifacts::restore` |
| `cmd.artifacts.cleanup.keep` | Keep Cleanup Group | Takes one group off the cleanup list until something new is in it, and removes nothing | `{ cleanup_group, seen_item_refs[], idempotency_key }`; cleanup_group = temporary_artifacts, expired_recordings or stale_sessions; seen_item_refs holds every item that the group had on the page | the lifecycle record exists (SP-3208) and storage can be written | `permission_required`, `storage_read_only` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-152` | `handlers::artifacts::cleanup_keep` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-152

### UCC-256 - Compare Two States In History

```yaml
plan_unit_id: UCC-256
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  Compare with an earlier version stands at every entry of History that has an earlier state, and it always sends
  cmd.history.compare_versions with the two entries in version_refs. No second command exists for it. project_id is there
  when the entries belong to a project. A setting of the whole app and a Goal without a project have none.
  For a document the compare is as before. For the other kinds both states stand side by side, the older one on the
  left, with their times and with what changed marked:
  A test result shows which tests fail now and passed before, which pass now and failed before, which are new or gone, and
  the time each run took. Tests without a change are folded and counted.
  A Goal shows its words, its state, its limits and what is left, as they were at the two times.
  A setting shows the old and the new value in the words of the page, the level at which it was set, who changed it and
  when. A value that is secret is never shown; it says Changed.
  A backup shows what each of the two holds, its size, whether it is complete and when it was verified, and the files that are
  new, gone or different. A press on a file opens cmd.backup.file.compare for that file, and compare_with in its
  request names the second backup. Without compare_with the command compares with the file as it is now, as before. It is read from the lists of the
  backups, and nothing is restored. A list that needs the recovery kit or a destination that is not reached says so.
  A session shows the chats, Goals and open files of the two times, with those that came or went marked, and for one chat the
  messages that were added. A chat that was deleted since is named and shows none of its text.
  An artifact shows two texts line by line and two pictures side by side. Of anything else, such as a recording or a zip
  file, it shows size, date and whether the content is the same. What is hidden in an artifact is hidden here too.
  The earlier state is the last one before the entry. The person can choose another one of the same subject from the list
  in the window. Two entries of different subjects cannot be compared.
  When there is no earlier state, or its keep-for time is over, the button is greyed out and says which of the two it is.
  The compare only reads. It brings no old state back.
  With a connection it needs a list that is up to date, like every compare (OP-027): while it is not, the button is greyed
  out with stale_projection and Rebuild is offered. Without a connection there is nothing to bring up to date. Then it shows
  the two states that are on the device with their times and says: Without a connection. There may be newer ones.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-100, OP-027]
unblocks: []
acceptance_criteria:
  - "A test run with 200 tests, 2 newly failing and 1 fixed: 3 marked tests and 197 folded ones with their number. Wrong: 200 equal lines."
  - "The first result of a test: the button is greyed out and says that there is no earlier one. Wrong: an empty window."
  - "A setting went from Ask to Never: both values stand there with who and when, also when no project is open. Wrong: the stored codes, or the button needs a project."
  - "A changed key: Changed, and no part of it. Wrong: its last four characters."
  - "Two backups with 3 different files: the 3 are marked, and a press on one opens its compare. Wrong: the backups are restored somewhere to find out."
  - "The file was changed again since both backups: the compare shows the text of the two backups. Wrong: one side shows the file as it is now."
  - "Two states of a session, one chat added and one Goal closed: both are marked. Wrong: two equal lists of titles."
  - "Two recordings: size, date, and that the content differs. Wrong: an empty window because a video is no text."
  - "The list is out of date and the server is there: greyed out with Rebuild. The connection is gone: the two states on the device with their sentence. Wrong: the first shows old states without a word, or the second shows nothing."
  - "Two versions of a document open the same compare as before. Wrong: a simpler one."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: compare_opens_the_wrong_or_an_empty_view
reasoning_tier: standard
context_scope: history_compare
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q7; the advised way"
preserved_exact_tokens:
  - "UCC-256"
  - "cmd.history.compare_versions"
  - "cmd.backup.file.compare"
  - "compare_with"
  - "history_subject_states_selected"
  - "version_refs"
  - "stale_projection"
negative_constraints:
  - "Do not add a second compare command."
  - "Do not show a secret value."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-100, ContractName:Plans/Orchestrator_Page.md#OP-027

### UCC-258 - Command To Add Or Remove A Storage Location

```yaml
plan_unit_id: UCC-258
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  The table below this unit registers the command of RAP-154, which says what the person sees.
  It answers with a UICommandResponse (Plans/ui_command_response.schema.json). An answer that nothing changed names its
  reason, and a repeat with the same idempotency_key gives the first answer again and changes nothing.
  It is handler_unavailable until SP-3208 is done and its handler exists. It writes no new kind of event record.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, RAP-154]
unblocks: []
acceptance_criteria:
  - "Add is sent twice with one idempotency_key: one location is in the list. Wrong: two."
  - "Add takes a kind that has a folder and names no take_over_kinds: nothing changes and the answer names the kind. Wrong: the kind moves without a yes."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_without_a_registered_command
reasoning_tier: standard
context_scope: artifact_location_command
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q9; the advised way"
preserved_exact_tokens:
  - "UCC-258"
  - "cmd.artifacts.location.change"
negative_constraints:
  - "Do not take a kind over without its name in take_over_kinds."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

| Command ID | Label | Description | Payload | Preconditions | disabled_reasons | command_kind | Owner | Sole future handler |
|---|---|---|---|---|---|---|---|---|
| `cmd.artifacts.location.change` | Change Storage Location | Adds or removes one folder that new artifacts of a kind go to | `{ operation, location_id?, name?, folder?, kinds[]?, take_over_kinds[]?, expected_revision, idempotency_key }`; operation = add or remove; add has name, folder and kinds; kinds holds one or more of recordings, screenshots, test_results and other_files; take_over_kinds names the kinds that had another folder and that the person said yes to; remove has location_id; expected_revision is the revision of the whole list of locations, 0 while there is none; the answer has location_id and revision | a person sent it, the record of storage locations exists (SP-3208), and for add the folder is on the computer of the server and can be written | `permission_required`, `storage_read_only`, `stale_projection`, `unreachable` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-154` | `handlers::artifacts::location_change` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-154
