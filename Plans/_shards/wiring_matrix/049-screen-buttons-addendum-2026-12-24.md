# Shard 049: Screen buttons addendum (2026-12-24)

Source: `Plans/Wiring_Matrix.md`

Source lines: L9306-L9456

Source SHA256: `7b9975f41ac22f9cbe4a86bd062453ced2476bfa69d38b8339204f1af171ae81`

---

## Screen buttons addendum (2026-12-24)

### WM-127 - Wiring For The Last Settings Buttons

```yaml
plan_unit_id: WM-127
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Each command that the table marks as new gets one new row in Plans/Wiring_Matrix.production.json: the 22 of UCC-253,
  and those of the buttons that Jared decides on, as far as they are in the plan.
  The other buttons use the row their command had before. The place of the button is added to ui_location of that row,
  and nothing else in the row changes.
  The check buttons use the local action ui.doctor.run_check (N2-247) and have no row here.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-253, WM-126]
unblocks: []
acceptance_criteria:
  - "Each row that the table names is in the production list, carries the command the table names, and has the place of the table in ui_location. Wrong: a button in the table whose place the row does not name."
  - "Turn on at a free route reaches handlers::models::enable_free_route. Wrong: it shares the row of Turn off."
  - "Pick folder stands in the row of cmd.agent_plugin.update. Wrong: a new row for a plugin command."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_reaches_no_handler
reasoning_tier: standard
context_scope: settings_button_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, 30 groups, and names by judgement"
preserved_exact_tokens:
  - "WM-127"
  - "catalog.docker_engine_start"
  - "catalog.server_ssh_key_create"
  - "catalog.mcp_server_sign_out"
  - "catalog.permissions_explain"
  - "catalog.permissions_audit_export"
  - "catalog.free_models_route_enable"
  - "catalog.crew_change"
  - "catalog.skill_set_enabled"
  - "catalog.skill_remove"
  - "catalog.skills_open_source_for_edit"
  - "catalog.artifacts_save_copy"
  - "catalog.mcp_server_refresh_sign_in"
  - "catalog.server_ssh_keys_discover"
  - "catalog.server_ssh_key_add"
  - "catalog.server_ssh_key_rename"
  - "catalog.server_ssh_key_remove"
  - "catalog.mcp_server_set_project_switch"
  - "catalog.mcp_server_remove"
  - "catalog.permissions_rules_export"
  - "catalog.permissions_rules_import"
  - "catalog.history_export"
  - "catalog.artifacts_keep_for"
  - "catalog.history_import"
  - "catalog.artifacts_delete"
  - "catalog.artifacts_restore"
  - "catalog.artifacts_cleanup_keep"
  - "catalog.artifacts_location_change"
  - "catalog.source_control_history_open"
  - "catalog.source_control_graph_focus_canonical"
  - "catalog.jujutsu_history_open"
  - "catalog.skill_add"
  - "catalog.permissions_review_request"
  - "catalog.agent_plugin_update"
  - "catalog.agent_plugin_enable"
  - "catalog.agent_plugin_disable"
  - "catalog.doctor_export_report"
  - "catalog.mcp_server_save"
  - "catalog.settings_transaction_preview"
  - "catalog.settings_transaction_apply"
  - "catalog.integration_connection_add"
  - "catalog.integration_connection_update"
  - "catalog.installation_install"
  - "catalog.chat_open_thread"
  - "catalog.chat_rename"
  - "catalog.chat_archive"
  - "catalog.chat_delete"
  - "catalog.artifacts_pin"
  - "catalog.history_open_row"
  - "catalog.history_compare_versions"
  - "catalog.backup_file_compare"
negative_constraints:
  - "Do not give a button of this table a second handler."
owner_hints:
  - Plans/Wiring_Matrix.md
```

| Place | Command | Production row | Row is | Owner |
|---|---|---|---|---|
| Docker Manager > not running > Start Docker and try again | `cmd.docker.engine.start` | `catalog.docker_engine_start` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-142` |
| Settings > Servers > SSH keys > New key; a new key while setting up a server, an SSH computer or Git; Onboarding > SSH key > New key | `cmd.server.ssh.key.create` | `catalog.server_ssh_key_create` | new | `Plans/Server_System.md#SRV-019` |
| Settings > MCP servers > a server > Sign out | `cmd.mcp.server.sign_out` | `catalog.mcp_server_sign_out` | new | `Plans/MCP_Integration.md#MI-066` |
| Settings > Permissions > Why is this allowed > Explain | `cmd.permissions.explain` | `catalog.permissions_explain` | new | `Plans/Permissions_System.md#PS-171` |
| Settings > Permissions > Export audit report | `cmd.permissions.audit.export` | `catalog.permissions_audit_export` | new | `Plans/Permissions_System.md#PS-172` |
| Settings > Providers & Accounts > Free Models > a route > Turn on; Onboarding > Free Models route > Turn on | `cmd.free_models.route.enable` | `catalog.free_models_route_enable` | new | `Plans/Models_System.md#MS-222` |
| Settings > Personas > Crews > New crew, Edit, Add member, Duplicate, Delete | `cmd.crew.change` | `catalog.crew_change` | new | `Plans/Models_System.md#MS-223` |
| Settings > Skills > the switch of a skill, also with the page set to This project | `cmd.skill.set_enabled` | `catalog.skill_set_enabled` | new | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Remove skill | `cmd.skill.remove` | `catalog.skill_remove` | new | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Edit its instructions; a skill that has problems > its button | `cmd.skills.open_source_for_edit` | `catalog.skills_open_source_for_edit` | new | `Plans/Skills_System.md#SS-062` |
| Settings > History > Artifacts > an artifact > Download | `cmd.artifacts.save_copy` | `catalog.artifacts_save_copy` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-151` |
| Settings > MCP servers > a server > Refresh a server sign-in | `cmd.mcp.server.refresh_sign_in` | `catalog.mcp_server_refresh_sign_in` | new | `Plans/MCP_Integration.md#MI-067` |
| Settings > Servers > SSH keys > Add a key; the key step of onboarding, of a server, of an SSH computer and of Git | `cmd.server.ssh.keys.discover` | `catalog.server_ssh_keys_discover` | new | `Plans/Server_System.md#SRV-020` |
| Settings > Servers > SSH keys > Add key; the window that asks for a key while a server, an SSH computer or Git is set up; Onboarding > SSH key | `cmd.server.ssh.key.add` | `catalog.server_ssh_key_add` | new | `Plans/Server_System.md#SRV-020` |
| Settings > Servers > SSH keys > a key > Rename | `cmd.server.ssh.key.rename` | `catalog.server_ssh_key_rename` | new | `Plans/Server_System.md#SRV-021` |
| Settings > Servers > SSH keys > a key > Remove | `cmd.server.ssh.key.remove` | `catalog.server_ssh_key_remove` | new | `Plans/Server_System.md#SRV-021` |
| Settings > MCP servers, set to This project > the switch of a server or of one of its tools; Settings > Toolchain > Agent Tools > Filesystem Tools | `cmd.mcp.server.set_project_switch` | `catalog.mcp_server_set_project_switch` | new | `Plans/MCP_Integration.md#MI-065` |
| Settings > MCP servers > a server > Remove server | `cmd.mcp.server.remove` | `catalog.mcp_server_remove` | new | `Plans/MCP_Integration.md#MI-068` |
| Settings > Permissions > Import and export > Export rules | `cmd.permissions.rules.export` | `catalog.permissions_rules_export` | new | `Plans/Permissions_System.md#PS-174` |
| Settings > Permissions > Import and export > Import rules | `cmd.permissions.rules.import` | `catalog.permissions_rules_import` | new | `Plans/Permissions_System.md#PS-174` |
| Settings > History > Timeline > More options > Export | `cmd.history.export` | `catalog.history_export` | new | `Plans/UI_Command_Catalog.md#UCC-257` |
| Settings > History > Artifacts > an artifact > Keep for | `cmd.artifacts.keep_for` | `catalog.artifacts_keep_for` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-153` |
| Settings > History > Timeline > More options > Import | `cmd.history.import` | `catalog.history_import` | new | `Plans/UI_Command_Catalog.md#UCC-254` |
| Settings > History > Artifacts > an artifact > Delete; Settings > History > Cleanup > a group > Delete | `cmd.artifacts.delete` | `catalog.artifacts_delete` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Cleanup > Recently removed > Bring back | `cmd.artifacts.restore` | `catalog.artifacts_restore` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Cleanup > a group > Keep | `cmd.artifacts.cleanup.keep` | `catalog.artifacts_cleanup_keep` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-152` |
| Settings > History > Artifacts > Storage locations > Add location, Remove | `cmd.artifacts.location.change` | `catalog.artifacts_location_change` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-154` |
| Source Control > Open full graph | `cmd.source_control.history.open` | `catalog.source_control_history_open` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Source Control > Open full graph, with a commit chosen | `cmd.source_control.graph.focus` | `catalog.source_control_graph_focus_canonical` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Source Control > Open full graph, in a Jujutsu project | `cmd.jujutsu.history.open` | `catalog.jujutsu_history_open` | from before, place added | `Plans/Source_Control_System.md#SCS-108` |
| Settings > Skills > a skill > Update | `cmd.skill.add` | `catalog.skill_add` | from before, place added | `Plans/Skills_System.md#SS-062` |
| Settings > Skills > a skill > Allow | `cmd.permissions.review_request` | `catalog.permissions_review_request` | from before, place added | `Plans/Skills_System.md#SS-062` |
| Settings > Plugins > a plugin > Pick folder | `cmd.agent_plugin.update` | `catalog.agent_plugin_update` | from before, place added | `Plans/Plugins_System.md#PLUG-139` |
| Settings > Toolchain > Agent Tools > GitHub Tools, on | `cmd.agent_plugin.enable` | `catalog.agent_plugin_enable` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Toolchain > Agent Tools > GitHub Tools, off | `cmd.agent_plugin.disable` | `catalog.agent_plugin_disable` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > a service > Export a report without keys | `cmd.doctor.export_report` | `catalog.doctor_export_report` | from before, place added | `Plans/newtools.md#N2-246` |
| Settings > MCP servers > the switch, Turn on and Disable of a server, and the switch of one of its tools | `cmd.mcp.server.save` | `catalog.mcp_server_save` | from before, place added | `Plans/MCP_Integration.md#MI-065` |
| Settings > Providers & Accounts > Use this service, Turn on; Settings > Toolchain > Agent Tools > Built-in Browser, Which tool goes first, What each tool may do | `cmd.settings.transaction.preview` | `catalog.settings_transaction_preview` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > Use this service, Turn on; Settings > Toolchain > Agent Tools > Built-in Browser, Which tool goes first, What each tool may do | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > Providers & Accounts > Local model server > Enter address | `cmd.integration.connection.add` | `catalog.integration_connection_add` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Providers & Accounts > Local model server and a service of the person's own > Edit address | `cmd.integration.connection.update` | `catalog.integration_connection_update` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Toolchain > Add language server, Add formatter > Install it for me | `cmd.installation.install` | `catalog.installation_install` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > History > Sessions > an entry with a chat > Open | `cmd.chat.open_thread` | `catalog.chat_open_thread` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Rename | `cmd.chat.rename` | `catalog.chat_rename` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Archive | `cmd.chat.archive` | `catalog.chat_archive` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Sessions > an entry with a chat > Delete | `cmd.chat.delete` | `catalog.chat_delete` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Artifacts > an artifact > Keep for > Keep indefinitely | `cmd.artifacts.pin` | `catalog.artifacts_pin` | from before, place added | `Plans/Runtime_Artifacts_Panel.md#RAP-153` |
| Settings > History > Sessions > an entry without a chat > Open | `cmd.history.open_row` | `catalog.history_open_row` | from before, place added | `Plans/Settings_System.md#SSYS-080` |
| Settings > History > Timeline > an item > Compare with an earlier version | `cmd.history.compare_versions` | `catalog.history_compare_versions` | from before, place added | `Plans/UI_Command_Catalog.md#UCC-256` |
| Settings > History > Timeline > two backups side by side > a file | `cmd.backup.file.compare` | `catalog.backup_file_compare` | from before, place added | `Plans/UI_Command_Catalog.md#UCC-256` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-253, ContractName:Plans/newtools.md#N2-247, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-142, ContractName:Plans/Server_System.md#SRV-019, ContractName:Plans/MCP_Integration.md#MI-066, ContractName:Plans/Permissions_System.md#PS-171, ContractName:Plans/Permissions_System.md#PS-172, ContractName:Plans/Models_System.md#MS-222, ContractName:Plans/Models_System.md#MS-223, ContractName:Plans/Skills_System.md#SS-062, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-151, ContractName:Plans/MCP_Integration.md#MI-067, ContractName:Plans/Server_System.md#SRV-020, ContractName:Plans/Server_System.md#SRV-021, ContractName:Plans/MCP_Integration.md#MI-065, ContractName:Plans/MCP_Integration.md#MI-068, ContractName:Plans/Permissions_System.md#PS-174, ContractName:Plans/UI_Command_Catalog.md#UCC-257, ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-153, ContractName:Plans/Source_Control_System.md#SCS-108, ContractName:Plans/Plugins_System.md#PLUG-139, ContractName:Plans/Settings_System.md#SSYS-080, ContractName:Plans/newtools.md#N2-246, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/LSPSupport.md#LSPS-194
