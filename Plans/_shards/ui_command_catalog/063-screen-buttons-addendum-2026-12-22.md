# Shard 063: Screen buttons addendum (2026-12-22)

Source: `Plans/UI_Command_Catalog.md`

Source lines: L22542-L22633

Source SHA256: `c43db35973dae33fc106555da3490eaeb8f198e9d1b4706a27a0beb0df14b3bc`

---

## Screen buttons addendum (2026-12-22)

### UCC-252 - Commands For Screen Buttons Without One

```yaml
plan_unit_id: UCC-252
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  The first table below this unit registers nine commands. Each has one owner unit, which says what the
  person sees, and one handler.
  The second table names four local actions. They change only this window or the clipboard and have no
  command, no handler and no event. ui.mcp.look_for_servers also reads files of other programs and changes none.
  Each of the nine answers with a UICommandResponse (Plans/ui_command_response.schema.json). An answer that
  nothing changed names its reason, and a repeat with the same idempotency_key gives the first answer again
  and changes nothing. cmd.docker.registry.browse only reads, so it has no idempotency_key and a repeat reads again.
  Each command is handler_unavailable until its handler exists. No command here writes a new kind of event
  record.
  Rename and Merge into current on Source Control, Branches have their commands in UCC-167. Every other button of
  the list of 2026-12-22 uses a command that was there before. WM-126 names them.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SS-060, MI-065, PS-169, F3-740, CRAU-139, CRAU-140, RAP-150, ACD-664, P-146, PWIZ-155, F3-739]
unblocks: []
acceptance_criteria:
  - "The first table holds exactly nine commands, and each has one row in Plans/Wiring_Matrix.production.json. Wrong: a command that only the page of its button names."
  - "cmd.chat.duplicate is sent twice with one idempotency_key: one copy exists and both answers name it. Wrong: two copies."
  - "cmd.persona.try is sent twice with one idempotency_key: the model is asked once and both answers are the same. Wrong: the second one uses quota again."
  - "cmd.search.cancel_index_build is sent twice with one idempotency_key, and a new build started in between: both answers are the same and the new build goes on. Wrong: the repeat stops the new build."
  - "cmd.docker.registry.browse is sent twice: the second answer shows an image that was pushed in between. Wrong: the first list again."
  - "ui.clipboard.copy_value has no wiring row. Wrong: a handler for the clipboard."
  - "Without a handler, Pull says that it is not available. Wrong: the button says that it has started."
  - "Two different buttons, Pin and Unpin, send one command with pinned true or false. Wrong: a second command for Unpin."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_without_a_registered_command
reasoning_tier: standard
context_scope: screen_button_commands
implementation_surfaces:
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 16 and 17 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a skill can come from a GitHub address, and a Persona can be tried with one question.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 6, 8, 9, 13, 14, 18, 19, 21, 22, 24, 25"
preserved_exact_tokens:
  - "UCC-252"
  - "cmd.skill.add"
  - "cmd.mcp.server.save"
  - "cmd.permissions.profile.change"
  - "cmd.search.cancel_index_build"
  - "cmd.docker.image.pull"
  - "cmd.docker.registry.browse"
  - "cmd.artifacts.pin"
  - "cmd.chat.duplicate"
  - "cmd.persona.try"
  - "ui.planning_wizard.open"
  - "ui.clipboard.copy_value"
  - "ui.mcp.look_for_servers"
  - "ui.skills.read_instructions"
negative_constraints:
  - "Do not add a second command for a button that one of these serves."
owner_hints:
  - Plans/UI_Command_Catalog.md
```

| Command ID | Label | Description | Payload | Preconditions | disabled_reasons | command_kind | Owner | Sole future handler |
|---|---|---|---|---|---|---|---|---|
| `cmd.skill.add` | Add Skill | Adds reviewed skills from the form, a folder, a file, the catalog or a GitHub address | `{ source_kind, source_ref, home, project_id?, review_ref?, selected_skill_names[]?, enabled?, collision_answer?, expected_content_sha256?, idempotency_key }`; enabled left out = extensions.skills.auto-enable-new says it for a new skill, and with collision_answer = replace the switch stays as it is; expected_content_sha256 is the content the person saw and is required for Update; source_kind = written, folder, skill_file, archive, catalog_entry or github_address; home = everywhere or project; collision_answer = replace or keep_both | skill store writable | `permission_required`, `storage_read_only`, `unreachable` (catalog and GitHub only) | `domain_action` | `Plans/Skills_System.md#SS-060` | `handlers::skills::add` |
| `cmd.mcp.server.save` | Save MCP Server | Adds or changes one MCP server definition without connecting it | `{ server_id?, expected_revision?, project_id?, label, description?, transport_kind, endpoint_or_command, scope, secret_ref?, secret_name?, sign_in?, folder_access?, enabled, tools_off[]?, import_source_ref?, idempotency_key }`; scope = global or project; project_id is required for scope = project; enabled is false for a new server; tools_off holds the tool_ref of each tool that is off; tools_off left out = every tool stays as it is, an empty list = every tool is on; sign_in = browser, api_key or none; folder_access = project, project_and_documents or approved_folders; secret_name is the name under which a program gets the secret; what is left out stays as it is, and for a new server sign_in left out = browser; transport_kind = stdio, sse or http; endpoint_or_command is a program with arguments for stdio and an address for sse and http; expected_revision is required with server_id | MCP registry writable | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/MCP_Integration.md#MI-065` | `handlers::mcp::save_server` |
| `cmd.permissions.profile.change` | Change Permission Profile | Saves, deletes or puts into use one permission profile of the person's own | `{ operation, profile_id?, expected_revision?, name?, description?, home?, project_id?, tools?, rules[]?, scope_key?, idempotency_key }`; operation = save, delete or use; name, home, tools and rules for save; home = everywhere or project; project_id is required with home project; scope_key for use; expected_revision is required with profile_id | permission profiles writable | `permission_required`, `storage_read_only`, `stale_projection` | `domain_action` | `Plans/Permissions_System.md#PS-169` | `handlers::permissions::profile_change` |
| `cmd.search.cancel_index_build` | Cancel Index Build | Stops the running search index build and removes its half-made part | `{ project_id, build_id, idempotency_key }`; build_id is the build the strip shows | an index build runs | `stale_projection`, `unreachable` | `domain_action` | `Plans/FinalGUISpec.md#F3-740` | `handlers::search::cancel_index_build` |
| `cmd.docker.image.pull` | Pull Image | Fetches the newest version of an image from its registry | `{ capability_snapshot_ref, registry_id, account_ref?, repository_name, tag?, image_digest?, platform?, idempotency_key }`; exactly one of tag and image_digest | Docker reachable, registry connected | `permission_required`, `unreachable`, `not_configured` | `domain_action` | `Plans/Containers_Registry_and_Unraid.md#CRAU-139` | `handlers::docker::image_pull` |
| `cmd.docker.registry.browse` | Browse Registry | Reads the images and versions of a registry, page by page | `{ capability_snapshot_ref, registry_id, account_ref?, repository_name?, page_cursor? }`; without repository_name the images are listed, with it the versions of that image | registry connected | `permission_required`, `unreachable`, `not_configured` | `navigation_wrapper` | `Plans/Containers_Registry_and_Unraid.md#CRAU-140` | `handlers::docker::registry_browse` |
| `cmd.artifacts.pin` | Pin Artifact | Keeps an artifact past its retention, or lets it go again | `{ artifact_id, project_id?, pinned, expected_hold_sha256?, idempotency_key }`; pinned = true or false; expected_hold_sha256 is required to unpin | artifact has an expiry and storage is writable | `storage_read_only`, `stale_projection`, `permission_required` | `domain_action` | `Plans/Runtime_Artifacts_Panel.md#RAP-150` | `handlers::artifacts::pin` |
| `cmd.chat.duplicate` | Duplicate Thread | Makes a paused second thread with the same finished messages | `{ thread_id, expected_thread_revision, idempotency_key }`; the answer names the new thread_id and how many messages it holds | thread has a finished message and storage is writable | `storage_read_only`, `stale_projection`, `blocked_state_required` | `domain_action` | `Plans/assistant-chat-design.md#ACD-664` | `handlers::chat::duplicate` |
| `cmd.persona.try` | Try Persona | Asks one saved Persona one question and shows the answer, without a chat, tools or anything kept | `{ persona_id, expected_persona_revision, project_id?, question, idempotency_key }`; the answer names the answer text and the model that gave it; it is held for the open window only | question not empty, Everyday model available, quota and spending cap not used up | `unreachable`, `not_configured`, `blocked_state_required`, `stale_projection` | `domain_action` | `Plans/Personas.md#P-146` | `handlers::persona::try_once` |

| Local action | What it does | Payload | Owner |
|---|---|---|---|
| `ui.planning_wizard.open` | Shows the Planning Wizard page | `{ return_context_ref }` | `Plans/Planning_Wizard.md#PWIZ-155` |
| `ui.clipboard.copy_value` | Copies one id or address | `{ value_kind, value }` | `Plans/FinalGUISpec.md#F3-739` |
| `ui.mcp.look_for_servers` | Reads the server lists of other programs on this computer | `{ return_context_ref }` | `Plans/MCP_Integration.md#MI-065` |
| `ui.skills.read_instructions` | Shows the SKILL.md of one skill as text that cannot be changed | `{ skill_id, home, project_id? }` | `Plans/Skills_System.md#SS-062` |

ContractRef: ContractName:Plans/Skills_System.md#SS-060, ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/Permissions_System.md#PS-169, ContractName:Plans/FinalGUISpec.md#F3-740, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-139, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-140, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-150, ContractName:Plans/assistant-chat-design.md#ACD-664, ContractName:Plans/Personas.md#P-146, ContractName:Plans/Wiring_Matrix.md#WM-126
