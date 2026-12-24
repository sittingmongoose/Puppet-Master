# Shard 027: Screen buttons addendum (2026-12-23)

Source: `Plans/Personas.md`

Source lines: L4094-L4159

Source SHA256: `f4389da0cdcdfe98fe4187ebb8af14519814806a9328618f69a78d9f4f5d357f`

---

## Screen buttons addendum (2026-12-23)

### P-146 - Try A Persona

```yaml
plan_unit_id: P-146
unit_type: command_contract
status: accepted
owner_doc: Plans/Personas.md
canonical_text: >-
  Every Persona in Settings, Personas has the button Try it. It opens a window over the page. The person writes one
  question, presses Ask, and reads the answer as that Persona would give it. It uses cmd.persona.try.
  The question is one request to the model with the saved text of the Persona and nothing else: no tools, no
  skills, no files, no memory and no earlier messages. It can therefore change nothing. A Persona has no model of its
  own, so the Everyday model of the settings answers, and the window names it: Answered by, with the model.
  The window says before the question is sent that it uses a little of the quota. The use is counted like every other
  use of the model, and the spending cap holds.
  Nothing else is kept. No chat, no thread, no artifact and no note comes from it, and the question and the answer are gone
  when the window closes. Closing the window while the model still answers stops the answer. A second question in the
  same window starts anew and does not know the first.
  Changes in the form that are not saved yet do not count, and the window says so when there are any.
  Ask is greyed out with the reason when the question is empty, when the computer is offline and the model is not on
  it, when no account is there for the model, and when the quota or the spending cap is used up. An answer that fails
  says why and keeps the question.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [P-013, MS-109]
unblocks: []
acceptance_criteria:
  - "Teacher is asked what an index is: the window shows the answer and the name of the model, and the list of chats is as before. Wrong: a chat named Try it, or the button opens a new chat with the Persona."
  - "The question asks the Persona to delete a file: the answer is words only, and the file is there. Wrong: a tool is called, or a permission is asked for."
  - "The window is closed and opened again: it is empty. Wrong: the last question stands there."
  - "Ask is pressed twice quickly: one answer comes and is counted once. Wrong: two requests use quota."
  - "No account is there for the Everyday model: Ask is greyed out and names that reason, with the way to Providers & Accounts. Wrong: the press ends in an error."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: trial_acts_like_a_chat
reasoning_tier: standard
context_scope: persona_try
implementation_surfaces:
  - Plans/Personas.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 17 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a Persona can be tried with one question, without a chat.'
  - "Screens lane 2026-12-22, list of buttons without a command, row 26"
  - "Concepts/PMConcept7.html, pm51-personas-try-open (concept page)"
preserved_exact_tokens:
  - "P-146"
  - "Try it"
  - "Ask"
  - "cmd.persona.try"
  - "Everyday model"
negative_constraints:
  - "Do not give the trial tools, files, memory or a thread."
  - "Do not keep the question or the answer after the window closes."
owner_hints:
  - Plans/Personas.md
```

ContractRef: ContractName:Plans/Personas.md#P-013, ContractName:Plans/Models_System.md#MS-109, ContractName:Plans/UI_Command_Catalog.md#UCC-252
