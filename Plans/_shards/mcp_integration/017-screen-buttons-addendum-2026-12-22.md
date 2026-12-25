# Shard 017: Screen buttons addendum (2026-12-22)

Source: `Plans/MCP_Integration.md`

Source lines: L3042-L3167

Source SHA256: `7ff219b4320da2ff35580fb2664066127851bf0e1806c33714fbf963dabf72c2`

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
  How it signs in is there for an address and is saved as sign_in: browser, api_key or none. The registry keeps it as oauth
  of the definition (section 5), which is false for api_key and none. With browser nothing is saved for the sign-in, and it
  begins at Connect. With api_key the key is asked for and only its secret_ref is saved. When a server with none asks
  for a sign-in all the same, no browser opens, and its row says Needs sign-in.
  A program can get one secret under a name of its own, such as GITHUB_TOKEN. The form saves that name as secret_name, and
  the value goes to the credential store like a key. Without a new value the saved one stays.
  Folders it may use is there for a program that works with files and is saved as folder_access: project, which is the folder
  of the open project; project_and_documents, which is that one and the Documents folder of the person on the computer where the
  server runs; or approved_folders, where each other folder is asked for once under external_directory of Permissions.
  The program is told its folders when it starts, and a call that names a path outside them is refused before it reaches it.
  What it may do is no field of the server. Permissions owns it (MI-044). When the server was saved, the page writes the
  lines of its tools in safety.rules.per-tool-permissions with the settings transaction, for everywhere or for the
  project, like scope: Ask me before anything changes is Ask for writes of SSYS-080, Change files, except protected ones is
  Protected files only, and Only read, never change is Only read. Until they are written the rules that are there count.
  A new server is saved switched off, so enabled is false, because an enabled server connects by itself. Saving it
  does not connect, sign in or trust it, and the row says Off, not connected. The person switches it on with the
  switch in its row, which is a save with enabled true. Turn on and Disable in the details of a server are the same
  switch and the same save. A switch at one of its tools is a save with tools_off, the tool_ref of each of its tools that
  is off. The save writes them into the field enabled of each mcp_tool_record of that server, which is the one place that
  keeps them. A save without tools_off leaves every tool as it is, and only an empty list turns all of them on.
  A server with scope project belongs to that one project, so its switches always are such a save. For a server with
  scope global the save counts for every project. Only there, and only when the page is set to This project, does a
  switch write the project's difference instead, system.mcp.server-enabled or system.mcp.tool-toggle. It sends
  cmd.mcp.server.set_project_switch, and the registry keeps it in project_switches of that server's record, as SSYS-061
  asks. No settings transaction writes it. as_everywhere takes it away again. A call that is running when a switch goes off runs to its end, and the next one is
  not offered. Remove server is MI-068. After it is switched on a server connects like every enabled server, and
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
  - "Two of 12 tools are switched off: their two mcp_tool_record say enabled false, and the assistant sees 10 tools, also in another project. Wrong: the server is switched off, or the two are only refused when they are called."
  - "The server is then renamed with a save that has no tools_off: the two are still off. Wrong: all 12 are on again without a word."
  - "A server with scope project is switched off with the page set to This project: its own record says off. Wrong: its record says on and a difference of the same project says off."
  - "A server is off for This project only: another project still uses it, its own record says on, and project_switches names the one project. Wrong: Disable on that page turns it off everywhere."
  - "One of 12 tools is switched off for This project only: the other projects see 12. Wrong: its mcp_tool_record says off."
  - "A server with an address and No sign-in: oauth is false in its definition, and no browser opens when it is switched on. With Sign in with my browser the browser opens at Connect. Wrong: the choice is on the page only, and both do the same."
  - "Only read, never change is chosen for a server that Everywhere has: its reading tools run, a tool that writes is refused, and Permissions shows the same lines. Wrong: the server record has a second answer, or nothing keeps the choice."
  - "Files on this computer with This project only: a call for a file in the Documents folder is refused, and after a change to This project and my Documents folder it works. Wrong: the choice is asked for and forgotten."
  - "GITHUB_TOKEN is typed as the name with its value: the program gets it under that name, and the definition has the name and no value. Wrong: the program starts without it."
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
  - "tools_off"
  - "sign_in"
  - "secret_name"
  - "folder_access"
  - "cmd.mcp.server.set_project_switch"
  - "project_switches"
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
