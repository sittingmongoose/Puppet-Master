# Shard 027: Screen buttons addendum (2026-12-22)

Source: `Plans/Personas.md`

Source lines: L4088-L4140

Source SHA256: `81b81ddfe33cbf2e7d37374753cc8081761bfd07ccdd7fc19313c2b473f89a35`

---

## Screen buttons addendum (2026-12-22)

### P-146 - Try A Persona

```yaml
plan_unit_id: P-146
unit_type: requirement
status: draft
owner_doc: Plans/Personas.md
canonical_text: >-
  source: concept page, pm51-personas-try-open. open for Jared: confirm.
  No passage of the plan names this button. This unit stays out of build work until he says yes.
  With a yes: Try it asks the Persona one question in the window over the page and shows its answer, with the
  model that gave it. It makes no chat, uses no tools, changes no file and is not kept when the window closes.
  It uses quota and the window says so before the question is sent.
  With a yes: offline, without an account for the model, or with an empty question, Ask is greyed out with
  that reason.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [P-013]
unblocks: []
acceptance_criteria:
  - "The unit has status draft and no catalogue row exists for it. Wrong: the button opens a new chat with the Persona and counts as done."
  - "With a yes, after closing the window the list of chats is as before. Wrong: a chat named Try it."
  - "With a yes, a question that asks for a file change gets words only. Wrong: a tool is called."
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
  - "Screens lane 2026-12-22, list of buttons without a command, row 26"
  - "Concepts/PMConcept7.html, pm51-personas-try-open (concept page)"
preserved_exact_tokens:
  - "P-146"
  - "Try it"
  - "open for Jared: confirm"
negative_constraints:
  - "Do not build this before Jared's answer."
owner_hints:
  - Plans/Personas.md
```

ContractRef: ContractName:Plans/Personas.md#P-013
