# Shard 025: Screen buttons addendum (2026-12-22)

Source: `Plans/LSPSupport.md`

Source lines: L7559-L7632

Source SHA256: `7639073dfb74d97f493039bf5e4c018b4302d91546340ff56b145b62859a129c`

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
  Edit and Remove of an entry the person added change the same list in the same way. A built-in server offers
  no Remove.
  Saving installs nothing. When the program is not on this computer, the entry is saved and shows Not
  installed with the program's name.
  A name that is taken, an empty program, a list without a file ending and a file ending without its dot save
  nothing and name the fault.
  Find tools in this project sends cmd.tool.discover with a capability query for the languages of this
  project. It lists the language servers and formatters it finds, with where each was found, and adds nothing.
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
  - "The program zls is not installed: the entry is there with Not installed. Wrong: saving downloads it."
  - "The ending zig without a dot is refused with that reason. Wrong: it is saved and no file ever matches."
  - "Find tools finds rust-analyzer and rustfmt and the person picks only rust-analyzer: one entry is added. Wrong: both are added when the list appears."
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
  - "lsp.servers.<id>"
negative_constraints:
  - "Do not add a command for this button."
  - "Do not install a program from it."
owner_hints:
  - Plans/LSPSupport.md
  - Plans/Formatters_System.md
```

ContractRef: ContractName:Plans/LSPSupport.md#LSPS-036, ContractName:Plans/Formatters_System.md#FS-009, ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/UI_Command_Catalog.md#UCC-252
