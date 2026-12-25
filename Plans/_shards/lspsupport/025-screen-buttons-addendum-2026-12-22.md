# Shard 025: Screen buttons addendum (2026-12-22)

Source: `Plans/LSPSupport.md`

Source lines: L7559-L7671

Source SHA256: `7bfd506ad6313e4f5a09e97c5f4140094726bdbb5c9a032ed02146ab50d767c7`

---

## Screen buttons addendum (2026-12-22)

### LSPS-194 - Add A Language Server

```yaml
plan_unit_id: LSPS-194
unit_type: requirement
status: accepted
owner_doc: Plans/LSPSupport.md
canonical_text: >-
  Add language server on Settings, Toolchain adds one entry to code.editing.lsp-server-catalog. The form asks
  for a name, for the program with its arguments and for the file endings. Environment and start options are
  optional.
  Saving uses cmd.settings.transaction.preview and cmd.settings.transaction.apply at the level the person
  chose, everywhere or this project. The entry is stored as lsp.servers.<id> under section 14.5. There is no
  command of its own.
  The list has one line for each server and resolves line by line: a project's line wins for that server, and every
  other line set everywhere still counts there. The list of formatters works in the same way.
  A program is found on the computer where the project runs. A line that has only the program's name looks for it there.
  A full path counts only for the computer on which it was chosen. The entry holds the
  program's name in command and beside it paths, one path for each execution_host_id, as SSYS-059 asks for programs. A
  path is not copied to another computer. There the program is looked for by its name,
  and the line says Not installed when it is not found.
  Install it for me stands beside the program for a server or formatter that Puppet Master can install. It shows the
  exact line that will run and the computer, and after the yes it sends cmd.installation.install. The entry is saved
  when the program answers. When the install is cancelled or fails, its reason is shown, the form keeps what was typed,
  and Save still works. An installation belongs to a project, so without an open one Install it for me is greyed out and says:
  Open a project first. Saving an entry for everywhere works without one, and so does Check (N2-247), on the computer for
  work without a project, which is named beside the button.
  Edit and Remove of an entry the person added change the same list in the same way. A built-in server offers
  no Remove.
  Saving installs nothing. When the program is not on this computer, the entry is saved and shows Not
  installed with the program's name.
  The files a server is for are given as endings with their dot, such as .rs, or with a star, *.rs, which means the same
  and is kept as .rs. The form offers the usual ones of a known language.
  A name that is taken, an empty program, a list without any file and an ending without its dot save
  nothing and name the fault.
  Find tools in this project sends cmd.tool.discover with stage_limit installed and a capability query for the
  languages of this project. Its handler looks on the computer where the project runs, in the project folder and on
  that computer's program search path. It starts and adds nothing.
  The request itself says who searches. Its agent_id is null when a person pressed the button, and it names the
  agent when an agent searches for its own need; actor_ref names the same one. Only with agent_id null does the
  handler look for programs in this way. An agent's request moves that agent's staged capabilities on and lists no
  programs, also when its query names the same languages.
  ToolDiscoverResult itself holds no hits. Its projection_ref names the list of hits, and each entry has the name,
  the kind, which is language server or formatter, and the path on that computer. This unit owns the form of the
  entry. An answer without projection_ref shows its reason.
  Without the internet the search works. When the computer of the project is not reached, the button is greyed out
  with topology_unavailable, and without permission to search there with policy_denied.
  The person picks from that list. A picked language server is added as above. A picked formatter becomes a
  custom formatter (FS-009) in code.editing.formatter-catalog in the same way, unless it is a built-in one,
  which is turned on.
  Nothing found says: No tools found for this project. Without an open project the button is greyed out and
  says: Open a project first.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [LSPS-036, SSYS-059, FS-009, FS-011]
unblocks: []
acceptance_criteria:
  - "Name zig-extra, program zls, ending .zig: one entry is in the list after saving, at the chosen level. Wrong: a file is written by the page itself."
  - "zls is in the list everywhere and a project adds only gopls: the project has both. Wrong: the project has only gopls because its list replaced the other one."
  - "zls was picked as /home/me/bin/zls on the PC and the project is opened on the server: the server looks for zls by its name. Wrong: it looks for /home/me/bin/zls and says that the file is missing, or the path is copied into the project."
  - "The install fails: the window shows why, name and endings are still there, and nothing was saved. Wrong: the form is empty, or an entry stands in the list that nobody saved."
  - "*.rs and .rs are both accepted and kept as .rs. Wrong: *.rs is refused, or no file ever matches it."
  - "The program zls is not installed: the entry is there with Not installed. Wrong: saving downloads it."
  - "The ending zig without a dot is refused with that reason. Wrong: it is saved and no file ever matches."
  - "Find tools finds rust-analyzer and rustfmt and the person picks only rust-analyzer: one entry is added. Wrong: both are added when the list appears."
  - "The project runs on another computer and zls is installed only there: zls is listed as a language server with its path there. Wrong: the list shows the programs of the computer with the window, or the abilities an agent can ask for."
  - "An agent sends cmd.tool.discover for its own need: it gets its staged capabilities as before. Wrong: it gets the programs of the project's computer."
  - "One query for the languages of this project is sent twice, with agent_id null and with the id of an agent. The first answer names the list of programs, the second the agent's staged capabilities. Wrong: both answers are the same because the handler looks only at the query."
  - "The computer of the project is not reached, and in a second case permission is missing: each reason is shown. Wrong: No tools found for this project."
  - "The project has no known language: the sentence is shown. Wrong: the list of all built-in servers."
  - "Remove on rust-analyzer, a built-in server, is not offered. Wrong: it is removed and returns after an update."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: tool_added_or_installed_without_a_choice
reasoning_tier: standard
context_scope: toolchain_add_and_find
implementation_surfaces:
  - Plans/LSPSupport.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 11 and 12"
  - "Concepts/PMConcept7.html, pm51-toolchain-add-lsp, pm51-toolchain-discover (concept page)"
preserved_exact_tokens:
  - "LSPS-194"
  - "code.editing.lsp-server-catalog"
  - "code.editing.lsp-custom-servers"
  - "code.editing.formatter-catalog"
  - "cmd.settings.transaction.apply"
  - "cmd.tool.discover"
  - "projection_ref"
  - "agent_id"
  - "actor_ref"
  - "topology_unavailable"
  - "policy_denied"
  - "lsp.servers.<id>"
negative_constraints:
  - "Do not add a command for this button."
  - "Do not put the hits into subject_ref or into a new field of ToolDiscoverResult."
  - "Do not install a program from it."
owner_hints:
  - Plans/LSPSupport.md
  - Plans/Formatters_System.md
```

ContractRef: ContractName:Plans/LSPSupport.md#LSPS-036, ContractName:Plans/Formatters_System.md#FS-009, ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/UI_Command_Catalog.md#UCC-252
