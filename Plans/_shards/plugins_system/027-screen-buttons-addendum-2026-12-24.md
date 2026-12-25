# Shard 027: Screen buttons addendum (2026-12-24)

Source: `Plans/Plugins_System.md`

Source lines: L5089-L5163

Source SHA256: `034e462864e1afd5295a3d3760b4026e58ef27bcd42f83e910fbd6c8a812f8e3`

---

## Screen buttons addendum (2026-12-24)

### PLUG-139 - Pick The Folder Of A Plugin Again

```yaml
plan_unit_id: PLUG-139
unit_type: requirement
status: accepted
owner_doc: Plans/Plugins_System.md
canonical_text: >-
  A plugin from a folder on this computer whose folder is gone says: The plugin folder moved. Pick it again. Until then
  nothing of it runs.
  Pick folder opens the folder window of the computer. The chosen folder is read and checked like a new plugin, and
  nothing of it runs yet. It must hold a plugin with the same plugin_id. Another one is refused with that reason, and
  the page offers Add plugin for it.
  Then the change is one cmd.agent_plugin.update for that plugin_id. Its update_diff_ref names a PluginUpdateDiff with the
  old and the new folder and every difference between them.
  The old side of that record comes from what Puppet Master kept when it last took the plugin in: the kept copy of that
  version, or, where only its record is left, the hashes and the list of parts in it. The folder that is gone is never
  needed. The proof of where the plugin comes from is the one that Add plugin made for a folder of the person's own: the
  person chose it, and it has no signature of a publisher. The record says so and claims nothing more.
  When every file is the same, only the folder changes, and the person's pick is the yes. When any file differs, with or
  without more rights, the differences are shown first and need a second yes. More rights need their own yes as with every
  update. Without the old hashes every file counts as different.
  Rollback goes back to the kept copy. Where there is none, the window says before the yes that this step has no way back.
  The switch, the granted rights and the plugin's own data stay. Closing the folder window changes nothing. When Puppet
  Master ends before the update is complete, the plugin still says that its folder moved.
  Not yet: PluginUpdateDiff and the request of cmd.agent_plugin.update hold no folder, take only a verified signature, and
  always ask for a kept earlier version. SP-3208 is the step that changes them for a folder of the person's own. Until it is
  done, Pick folder is greyed out with handler_unavailable and says: Not available yet. The plugin stays in the list with its
  switch and rights, and Add plugin works as before.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SSYS-024, PLUG-067, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Pick folder is greyed out and says why. Wrong: the update claims a verified signature that does not exist."
  - "The folder of Team Lint Rules was moved and is picked again: version 0.3.0 runs with its switch and rights as before. Wrong: it is there twice, or its rights are asked for again."
  - "A folder with another plugin is picked: it is refused and named. Wrong: that plugin runs with the rights of Team Lint Rules."
  - "The folder has the same version 0.3.0 and the same rights, but one script differs: the difference is shown and a second yes is needed. Wrong: the changed script runs because the rights are equal."
  - "The moved folder has version 0.4.0, which wants the internet: the difference is shown and asks for a yes. Wrong: it runs because the folder was picked."
  - "The old folder is deleted for good: the difference is still made, from the kept copy. Wrong: the update fails because the old folder cannot be read."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: another_plugin_takes_over_the_rights
reasoning_tier: standard
context_scope: plugin_folder_moved
implementation_surfaces:
  - Plans/Plugins_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 9"
preserved_exact_tokens:
  - "PLUG-139"
  - "cmd.agent_plugin.update"
  - "update_diff_ref"
  - "PluginUpdateDiff"
  - "plugin_id"
  - "Pick folder"
  - "SP-3208"
  - "handler_unavailable"
negative_constraints:
  - "Do not add a thirteenth plugin command for this button."
  - "Do not run a file that differs from the old one without a second yes."
owner_hints:
  - Plans/Plugins_System.md
```

ContractRef: ContractName:Plans/Settings_System.md#SSYS-024, ContractName:Plans/UI_Command_Catalog.md#UCC-149
