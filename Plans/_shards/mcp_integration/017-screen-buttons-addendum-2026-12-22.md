# Shard 017: Screen buttons addendum (2026-12-22)

Source: `Plans/MCP_Integration.md`

Source lines: L3042-L3129

Source SHA256: `5cd109bcfd25a78e0972cd594e00b59ae46711837af144d107e72c46e9f1530d`

---

## Screen buttons addendum (2026-12-22)

### MI-065 - Add, Change And Take Over MCP Servers

```yaml
plan_unit_id: MI-065
unit_type: command_contract
status: accepted
owner_doc: Plans/MCP_Integration.md
canonical_text: >-
  Add server and Edit on Settings, MCP servers use cmd.mcp.server.save. It writes one server definition to the
  one MCP registry. Without a server_id it adds a server. With one it changes that server, and
  expected_revision must be the revision the person saw.
  The form asks for the fields of mcp_server_record: a name, a transport_kind of stdio, sse or http, and a
  program with its arguments for stdio or an address for the other two. Keys and headers with secrets go to
  the credential store, and the record holds only secret_ref. It also asks where the server applies, Everywhere or
  This project, which is scope.
  A new server is saved switched off, so enabled is false, because an enabled server connects by itself. Saving it
  does not connect, sign in or trust it, and the row says Off, not connected. The person switches it on with the
  switch in its row, which is a save with enabled true. After that it connects like every enabled server, and
  Connect stays cmd.mcp.server.connect.
  Look for servers is the local action ui.mcp.look_for_servers. It reads the server lists of the programs MI-032
  names, which are Claude Code with .claude, Codex, Cline and Warp, on this computer. It writes nothing and starts
  nothing. Each server found is shown as an ImportedToolConfigSource record under MI-032, with its program, its file,
  its command or address, and secrets hidden.
  The person picks servers and presses Add. Each picked server is one cmd.mcp.server.save with
  import_source_ref, and arrives switched off until it is reviewed, as MI-032 and system.mcp.import-external
  say.
  A server that is already in the registry is marked You already have this one and cannot be picked.
  Nothing found says: No servers found in other programs on this computer. A list that cannot be read names
  its file and the others are still shown.
  An empty name, a missing program or address, a name that is taken and an old revision save nothing. The form
  stays open and names the fault.
  No permission to change the registry greys Add server out with that reason. Being offline does not, because
  saving needs no connection.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MI-025, MI-032, MI-044]
unblocks: []
acceptance_criteria:
  - "A server with the address https://example.test/mcp and a key: the registry holds a reference to the key. Wrong: the key stands in the definition or in a log."
  - "Add a server and save: the row says Off, not connected, also after a restart. Wrong: the server was started because it was saved, or it connects at the next start."
  - "The person turns on the switch of that server: enabled is true, it connects, and it connects again after a restart. Wrong: the switch changes only the row."
  - "A server added for This project is not in the list of another project, and one added Everywhere is. Wrong: the form never asked and both are everywhere."
  - "Three servers are found and two are picked: two saves are sent and both arrive switched off. Wrong: all three are added, or one is running."
  - "A server that is in the registry is found again: it is marked and cannot be picked. Wrong: a second entry with the same command."
  - "One list is broken: its file is named and the servers of the other programs are shown. Wrong: No servers found."
  - "Two windows change one server: the second save is refused and keeps what was typed. Wrong: the last one wins without a word."
  - "Offline: Add server works and the row says Off, not connected. Wrong: the button is greyed out."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: foreign_server_starts_or_secret_is_stored
reasoning_tier: high
context_scope: mcp_server_save
implementation_surfaces:
  - Plans/MCP_Integration.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 13"
  - "Concepts/PMConcept7.html, pm51-mcp-add, pm51-mcp-import (concept page)"
preserved_exact_tokens:
  - "MI-065"
  - "cmd.mcp.server.save"
  - "ui.mcp.look_for_servers"
  - "server_id"
  - "expected_revision"
  - "import_source_ref"
  - "ImportedToolConfigSource"
  - "mcp_server_record"
  - "transport_kind"
  - "secret_ref"
  - "scope"
  - "enabled"
negative_constraints:
  - "Do not connect or trust a server because it was saved or found."
  - "Do not switch a new server on without the person."
  - "Do not change the files of other programs."
owner_hints:
  - Plans/MCP_Integration.md
```

ContractRef: ContractName:Plans/MCP_Integration.md#MI-032, ContractName:Plans/MCP_Integration.md#MI-044, ContractName:Plans/UI_Command_Catalog.md#UCC-252
