# Shard 099: Screen buttons addendum (2026-12-22)

Source: `Plans/FinalGUISpec.md`

Source lines: L55489-L55617

Source SHA256: `56917644f6bd6b5a2102180ee966c03d5f9bc6db48c3318a19698a4c7aa88737`

---

## Screen buttons addendum (2026-12-22)

### F3-739 - One Copy Action For Ids And Addresses

```yaml
plan_unit_id: F3-739
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Copy, Copy id, Copy ref and Copy SHA, and a press on a port such as 5432→5432, use one local action,
  ui.clipboard.copy_value, on Docker, Artifacts and Source Control. It has no command, no handler and no
  event. Runs keep cmd.orchestrator.copy_run_id.
  The action carries a value_kind and the value of the row that was pressed. value_kind is container_id,
  image_ref, port_address, commit_id or artifact_id.
  The whole value is copied, also when the row shows it shortened: the full container id, the image with its
  tag or digest, the full commit id and the canonical artifact id.
  For a port the address that opens it is copied, with the computer the container runs on, such as
  localhost:5432.
  After a copy the button says Copied for a moment, and a screen reader hears what was copied, such as
  Container id copied. When the clipboard refuses, it says: Could not copy, and the value is shown selected.
  With no row chosen or no value, the button is greyed out and says: Nothing to copy. It works offline.
  Secrets never go through this action.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [RAP-051]
unblocks: []
acceptance_criteria:
  - "A commit shown as 1a2b3c4 is copied with all its characters. Wrong: seven characters on the clipboard."
  - "Port 5432→5432 of a container on this computer gives localhost:5432. Wrong: 5432→5432."
  - "Port 8080→80 of a container on the computer nas gives nas:8080. Wrong: localhost:8080."
  - "The clipboard refuses: Could not copy is shown and the value is selected. Wrong: Copied."
  - "A container that has just gone: Nothing to copy. Wrong: the id of the container that is now in its place."
  - "A build of the three pages has one copy action. Wrong: one command for each page."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: shortened_or_wrong_value_is_copied
reasoning_tier: standard
context_scope: shared_copy_action
implementation_surfaces:
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 18"
  - "Concepts/PMConcept7.html, Copied (concept page)"
preserved_exact_tokens:
  - "F3-739"
  - "ui.clipboard.copy_value"
  - "value_kind"
  - "container_id"
  - "image_ref"
  - "port_address"
  - "commit_id"
  - "artifact_id"
negative_constraints:
  - "Do not add a copy command for a page."
owner_hints:
  - Plans/FinalGUISpec.md
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/Source_Control_System.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md#RAP-051, ContractName:Plans/UI_Command_Catalog.md#UCC-252

### F3-740 - Cancel A Search Index Build

```yaml
plan_unit_id: F3-740
unit_type: command_contract
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  While the search index is being built, the strip on Search has Cancel. It sends
  cmd.search.cancel_index_build with the project and the build_id the strip shows.
  The build stops and its half-made part is removed. The index that was there before stays in use with its
  age. Without an earlier index, search goes on without one and the strip offers Build.
  Cancel needs no question, because nothing the person made is lost.
  A build that ended by itself before the request arrives stays as it is, and the strip shows the new index. A
  build that another request replaced is not touched by an old build_id.
  After the press Cancel is greyed out and says Stopping until the build has stopped. Without a build there is
  no Cancel.
  When the computer that builds the index is not reachable, Cancel is greyed out with that reason and the
  strip shows the last known progress.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [F3-046, F3-716]
unblocks: []
acceptance_criteria:
  - "Cancel at 60 percent with an index of yesterday: search uses the index of yesterday and no part of the new one is on disk. Wrong: search uses the 60 percent."
  - "Cancel during the first build of a project: search still finds text, more slowly, and the strip offers Build. Wrong: search is empty."
  - "The build ends in the same second: the new index is in use. Wrong: it is deleted because Cancel came."
  - "A press with the build_id of a build that was replaced leaves the new build alone. Wrong: the new build is stopped."
  - "The switch Keep a search index of this project stays on after Cancel. Wrong: it is off."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: half_built_index_is_used
reasoning_tier: standard
context_scope: search_index_cancel
implementation_surfaces:
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 19"
  - "Concepts/PMConcept7.html, cmd.search.rebuild_index -> cancel (concept page)"
preserved_exact_tokens:
  - "F3-740"
  - "cmd.search.cancel_index_build"
  - "build_id"
  - "Cancel"
negative_constraints:
  - "Do not remove the index that was in use before."
owner_hints:
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/FinalGUISpec.md#F3-046, ContractName:Plans/UI_Command_Catalog.md#UCC-252
