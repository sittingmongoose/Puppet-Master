# Shard 036: Screen buttons addendum (2026-12-24)

Source: `Plans/FileManager.md`

Source lines: L7748-L7820

Source SHA256: `b673e9555ea9b0ad5a34fff1cdf54090be9cfac26ba63b9b82e31a0b72f5bb54`

---

## Screen buttons addendum (2026-12-24)

### F-163 - Save Files Automatically

```yaml
plan_unit_id: F-163
unit_type: requirement
status: accepted
owner_doc: Plans/FileManager.md
canonical_text: >-
  Save files automatically (code.editing.autosave) has four steps: Off, After 500 ms, After 1 second and On focus
  change. It starts with Off. F3-651 says when each step saves, that a file without a name and a read-only one are never
  saved by it, and that it is announced without a message on the screen.
  An automatic save writes the same file as Save, with the same line endings and the same right to write.
  It never overwrites a change from outside. Before each write the file on disk is compared with the state the editor
  loaded or saved last, and the comparison and the write are one step that nothing else can come between. When an agent
  or another program changed the file, nothing is written. The automatic save of this file pauses, and the one question
  of F-026 is asked: Reload, Overwrite or Cancel, with Show diff. It stands as a line above the text and does not take the
  keyboard away. Until it is answered both versions stay. After Cancel the pause goes on until the person saves or
  reloads. A file that was deleted outside is not made again; the same line says so.
  A file that is binary, too large or cannot be decoded is opened without editing (F-027), so there is nothing to save.
  When a file can no longer be written while it is open, F-018 holds: the text stays unsaved, with the reason,
  Retry and Save As. The automatic save shows that once and tries again only after the next change, not every second. While
  an agent holds the write lock of the file it waits, and compares afterwards.
  An automatic save does not touch Undo. It is no step of its own and cuts nothing off: Undo goes back past it to what was
  there before, and the result counts as a change like any other.
  It writes exactly what was typed. It starts no formatter and changes no character, so nothing moves under the person's
  hands. What watches the file, such as a preview or the language server, sees it like every save.
  Save itself works as before with every step. Turning a step on writes nothing at once. With Off, unsaved text is still
  kept safe by general.startup.unsaved-capture.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [F-018, F-026, F-027, F3-651]
unblocks: []
acceptance_criteria:
  - "Nobody touched the setting: 10 typed lines stay unsaved until Save, and are there after a crash. Wrong: they are in the file after a second."
  - "After 1 second is on, an agent changes the file while the person types: the file keeps the agent's version, the text of the person stays in the editor, and one line asks. Wrong: one of the two is lost, or a window takes the next key."
  - "The agent writes between the comparison and the write: it counts as changed and nothing is overwritten. Wrong: the agent's version is gone."
  - "Three automatic saves while typing, then Undo four times: each Undo goes back one step of typing, past the saves. Wrong: Undo stops at the last save."
  - "The disk becomes read-only: one line with the reason, and the text stays unsaved. Wrong: a new message every second, or the unsaved mark goes away."
  - "A line with uneven spaces is saved automatically: the file has the same spaces and the cursor does not move. Wrong: a formatter tidied it."
  - "The file is deleted by another program: it is not made again without a yes. Wrong: it is back after a second."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: automatic_save_overwrites_the_work_of_an_agent
reasoning_tier: standard
context_scope: editor_automatic_save
implementation_surfaces:
  - Plans/FileManager.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Jared's card of 2026-12-25, plan change D, commit D-Q8; the advised way"
preserved_exact_tokens:
  - "F-163"
  - "code.editing.autosave"
  - "general.startup.unsaved-capture"
  - "Reload"
  - "Overwrite"
  - "Cancel"
negative_constraints:
  - "Do not overwrite a change from outside without a yes."
  - "Do not start a formatter from an automatic save."
owner_hints:
  - Plans/FileManager.md
```

ContractRef: ContractName:Plans/FileManager.md#F-018, ContractName:Plans/FileManager.md#F-026, ContractName:Plans/FileManager.md#F-027, ContractName:Plans/FinalGUISpec.md#F3-651
