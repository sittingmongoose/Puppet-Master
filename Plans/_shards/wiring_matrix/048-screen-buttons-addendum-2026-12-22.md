# Shard 048: Screen buttons addendum (2026-12-22)

Source: `Plans/Wiring_Matrix.md`

Source lines: L9195-L9288

Source SHA256: `f5ad452d8f11e5152ccea44ce6f8fb0786ff297211461ca64860f41c9a3ff671`

---

## Screen buttons addendum (2026-12-22)

### WM-126 - Wiring For Screen Buttons

```yaml
plan_unit_id: WM-126
unit_type: integration_contract
status: accepted
owner_doc: Plans/Wiring_Matrix.md
canonical_text: >-
  Eight commands of UCC-252 get one new row each in Plans/Wiring_Matrix.production.json.
  Every other button that calls a command uses the row that command had before. The place of the button is
  added to ui_location of that row, and nothing else in the row changes for it, except that the two runtime
  rows name usage_alert as UCC-169 does.
  The buttons that check something use the local action ui.doctor.run_check (N2-244), and the buttons that
  copy something use ui.clipboard.copy_value (F3-739). They have no row here.
  A unit that is open for Jared has no row and no place here.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [UCC-252, MS-221, CRAU-141, LSPS-194, UF-129, FGI-045]
unblocks: []
acceptance_criteria:
  - "Each row that the table names is in the production list, carries the command the table names, and has the place of the table in ui_location. Wrong: a button in the table whose place the row does not name."
  - "cmd.tool.discover has one row, and Find tools in this project stands in it. Wrong: a second row settings.toolchain.find_tools."
  - "Allow once on a usage alert reaches handlers::runtime::approve. Wrong: a handler of the usage page, or a refusal because the alert is no workflow_card. The same request from run_dock is still refused."
  - "Sign in again on Docker Hub reaches the handler of cmd.docker.browser_login, and on another registry that of cmd.auth_profile.retry. Wrong: Docker Hub's sign-in opens for a registry of the person's own."
  - "Pull has its row catalog.docker_image_pull with the place Docker Manager > Images > Pull. Wrong: it shares the row of push."
  - "No row names cmd.source_control.branch.rename or cmd.source_control.branch.merge. Wrong: a row before Jared's answer."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: button_reaches_no_handler
reasoning_tier: standard
context_scope: screen_button_wiring
implementation_surfaces:
  - Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 6, 8 to 13, 15, 19 to 25"
preserved_exact_tokens:
  - "WM-126"
  - "catalog.skill_add"
  - "catalog.mcp_server_save"
  - "catalog.permissions_profile_change"
  - "catalog.search_cancel_index_build"
  - "catalog.docker_image_pull"
  - "catalog.docker_registry_browse"
  - "catalog.artifacts_pin"
  - "catalog.chat_duplicate"
  - "catalog.integration_connection_add"
  - "catalog.integration_connection_test"
  - "catalog.integration_connection_update"
  - "catalog.docker_browser_login"
  - "catalog.auth_profile_retry"
  - "catalog.tool_discover"
  - "catalog.settings_transaction_apply"
  - "catalog.runtime_approve"
  - "catalog.runtime_decline"
  - "catalog.forge_pipeline_open_in_browser"
negative_constraints:
  - "Do not give a button of this table a second handler."
owner_hints:
  - Plans/Wiring_Matrix.md
```

| Place | Command | Production row | Row is | Owner |
|---|---|---|---|---|
| Settings > Skills > Add skill | `cmd.skill.add` | `catalog.skill_add` | new | `Plans/Skills_System.md#SS-060` |
| Settings > MCP servers > Add server, Edit, and Add after Look for servers | `cmd.mcp.server.save` | `catalog.mcp_server_save` | new | `Plans/MCP_Integration.md#MI-065` |
| Settings > Permissions > New profile, Make a copy, Edit, Delete, Attach a rule from this project, Use this profile | `cmd.permissions.profile.change` | `catalog.permissions_profile_change` | new | `Plans/Permissions_System.md#PS-169` |
| Search > index strip > Cancel | `cmd.search.cancel_index_build` | `catalog.search_cancel_index_build` | new | `Plans/FinalGUISpec.md#F3-740` |
| Docker Manager > Images > Pull; Registries > Browse > Pull | `cmd.docker.image.pull` | `catalog.docker_image_pull` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-139` |
| Docker Manager > Registries > Browse | `cmd.docker.registry.browse` | `catalog.docker_registry_browse` | new | `Plans/Containers_Registry_and_Unraid.md#CRAU-140` |
| Artifacts > row > Pin, Unpin | `cmd.artifacts.pin` | `catalog.artifacts_pin` | new | `Plans/Runtime_Artifacts_Panel.md#RAP-150` |
| Chat > More options > Duplicate thread | `cmd.chat.duplicate` | `catalog.chat_duplicate` | new | `Plans/assistant-chat-design.md#ACD-664` |
| Settings > Providers & Accounts > Add a service | `cmd.integration.connection.add` | `catalog.integration_connection_add` | from before, place added | `Plans/Models_System.md#MS-221` |
| Settings > Providers & Accounts > Check service | `cmd.integration.connection.test` | `catalog.integration_connection_test` | from before, place added | `Plans/Models_System.md#MS-221` |
| Docker Manager > Registries > Reconnect | `cmd.integration.connection.test` | `catalog.integration_connection_test` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Sign in again, for Docker Hub | `cmd.docker.browser_login` | `catalog.docker_browser_login` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Sign in again, for the others | `cmd.auth_profile.retry` | `catalog.auth_profile_retry` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Docker Manager > Registries > Change address | `cmd.integration.connection.update` | `catalog.integration_connection_update` | from before, place added | `Plans/Containers_Registry_and_Unraid.md#CRAU-141` |
| Settings > Toolchain > Find tools in this project | `cmd.tool.discover` | `catalog.tool_discover` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > Toolchain > Add language server | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/LSPSupport.md#LSPS-194` |
| Settings > Permissions > Use this profile | `cmd.settings.transaction.apply` | `catalog.settings_transaction_apply` | from before, place added | `Plans/Permissions_System.md#PS-169` |
| Usage > Alerts > Allow once | `cmd.runtime.approve` | `catalog.runtime_approve` | from before, place added | `Plans/usage-feature.md#UF-129` |
| Usage > Alerts > Keep guard | `cmd.runtime.decline` | `catalog.runtime_decline` | from before, place added | `Plans/usage-feature.md#UF-129` |
| Actions & Pipelines > Settings > Manage on the service | `cmd.forge.pipeline.open_in_browser` | `catalog.forge_pipeline_open_in_browser` | from before, place added | `Plans/Forge_Integrations.md#FGI-045` |

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-252, ContractName:Plans/UI_Command_Catalog.md#UCC-169, ContractName:Plans/newtools.md#N2-244, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/LSPSupport.md#LSPS-194, ContractName:Plans/Permissions_System.md#PS-169, ContractName:Plans/usage-feature.md#UF-129, ContractName:Plans/Forge_Integrations.md#FGI-045
