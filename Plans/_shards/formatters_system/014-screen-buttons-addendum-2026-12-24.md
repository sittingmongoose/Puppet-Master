# Shard 014: Screen buttons addendum (2026-12-24)

Source: `Plans/Formatters_System.md`

Source lines: L1189-L1272

Source SHA256: `7cb0ecf858952e39d967da943840ae71edb1a2b8af115540a149a111d9f93a9e`

---

## Screen buttons addendum (2026-12-24)

### FS-076 - Tidy The Person's Own Files

```yaml
plan_unit_id: FS-076
unit_type: requirement
status: accepted
owner_doc: Plans/Formatters_System.md
canonical_text: >-
  Each formatter has three switches in its details: Format on save is on at first, Format on paste and Only changed
  lines are off. They are the fields on_save, on_paste and changed_lines_only of its entry in the list
  code.editing.formatter-catalog and are saved with that list, everywhere or for one project. In config.toml they stand with
  the other fields of that formatter (section 4.5). They are no settings rows
  of their own, and the retired format-save row stays retired. code.editing.formatters-enabled turns all of it off.
  Tidying the person's own text never works on the file itself. The formatter gets the text on its input where it can take it
  there. A formatter that needs a file gets a copy with the same ending, in a private folder of the computer that is deleted
  afterwards, and is run from the folder of the project, so that it finds the project's formatter settings. Only when it ends
  without an error is its text taken.
  Save tidies the text and writes the file once, with the tidied text. The change is one step in Undo, and the cursor
  stays at the word where it was.
  Files that are saved automatically (code.editing.autosave) are not tidied by that. They are tidied when the person
  saves.
  Paste puts the text in at once and then tidies only the lines that were pasted. Undo takes back first the tidying and then
  the paste. When the tidying takes longer than 2 seconds, when the person presses Esc or types on, or when the text cannot be
  read by the formatter because it is only a part, the pasted lines stay as they were pasted and no message comes.
  Only changed lines leaves every line alone that was not edited since the last commit, or in Jujutsu since the parent of the
  current change. It counts for the assistant's edits too. A formatter that can only do whole files works on a copy, and only
  its changes in those lines are taken. In a file that no version control knows, every line counts as changed.
  When a formatter is missing, fails or takes too long at a save, the file is saved as it was typed, and a line under the
  editor names the formatter and its message. Saving never waits for more than 2 seconds for all of them together.
  When more than one formatter fits the file they run in the order of FS-004, each with its own switches.
  What a formatter changed at the person's own save or paste is the person's edit. It raises no File.Edited event of an
  assistant and stands in no proof of what an assistant did.
  A file outside the project, a file that cannot be written and a file above the size limit of the editor are not
  tidied.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [FS-004, FS-007]
unblocks: []
acceptance_criteria:
  - "Save on a file with uneven spaces: one write with the tidied text, and one Undo brings back what was typed. Wrong: two writes, or the cursor jumps to the top."
  - "A formatter that needs a file ends in the middle: the file of the project has what was typed, and no copy is left. Wrong: half a file, or a file with another name in the project."
  - "The project has a .prettierrc with 4 spaces: the tidied text has 4 spaces. Wrong: the copy lies elsewhere and gets the usual 2."
  - "Format on paste is on and 20 lines are pasted: only these 20 change, the first Undo brings back the lines as pasted, the second takes them out. Wrong: the whole file changes, or one Undo does both."
  - "Format on paste is on and half a function is pasted: it stays as it was and no message comes. Wrong: lines are lost, or a window tells of an error."
  - "The person types and the automatic save runs: nothing moves under the cursor. Wrong: the line being typed is changed."
  - "The formatter ends with an error at a save: the file holds what was typed and the message is shown. Wrong: nothing was saved."
  - "Only changed lines and 3 edited lines in a file of 900: at most those lines differ. In a Jujutsu project the lines edited in the current change count. Wrong: the whole file is new."
  - "Format on paste is off: 20 pasted lines stay as they were until the next save. Wrong: they change at once."
  - "The person's save tidies 5 lines while an assistant works on another file: the assistant's proof names only its own file. Wrong: the 5 lines are counted as its work."
  - "Tidy code automatically is off: saving tidies nothing, whatever the three switches say. Wrong: it still does."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: typed_text_lost_or_moved_by_a_formatter
reasoning_tier: standard
context_scope: formatter_own_files
implementation_surfaces:
  - Plans/Formatters_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q5; the advised way"
preserved_exact_tokens:
  - "FS-076"
  - "on_save"
  - "on_paste"
  - "changed_lines_only"
  - "code.editing.formatter-catalog"
  - "code.editing.formatters-enabled"
  - "code.editing.autosave"
negative_constraints:
  - "Do not lose typed text because a formatter failed."
  - "Do not bring the format-save row back."
owner_hints:
  - Plans/Formatters_System.md
```

ContractRef: ContractName:Plans/Formatters_System.md#FS-003, ContractName:Plans/Formatters_System.md#FS-004, ContractName:Plans/Formatters_System.md#FS-007
