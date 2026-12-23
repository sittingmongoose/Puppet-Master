# Shard 039: Screen buttons addendum (2026-12-22)

Source: `Plans/Planning_Wizard.md`

Source lines: L7140-L7196

Source SHA256: `7dc348746ff114cbefc157dc41662a710d58441235340b545afe88b8f100ed08`

---

## Screen buttons addendum (2026-12-22)

### PWIZ-155 - Open The Planning Wizard Page

```yaml
plan_unit_id: PWIZ-155
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Open Planning Wizard on Settings, Browser and PRD / Planning Wizard in the plans row of Orchestrator show
  the Planning Wizard page. Both use the local action ui.planning_wizard.open, which has no command, no
  handler and no event.
  Opening starts no run, changes no plan and asks no model. cmd.planning_wizard.start stays the only way to
  start a run.
  The page shows what is there: the plan in work, or its start page when there is none. A page that is already
  open is brought to the front.
  Back returns to the page and the place the person came from.
  Without an open project the button is greyed out and says: Open a project first. The page works offline, and
  what needs a connection says so there.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PWIZ-020]
unblocks: []
acceptance_criteria:
  - "Pressing the button with no plan in work shows the start page, and the number of runs is as before. Wrong: a new run is there."
  - "A plan is in work: the page shows it where it stands. Wrong: it starts again at the first step."
  - "The page is already open: one page, in front. Wrong: two of them."
  - "No project is open: greyed out with the sentence. Wrong: a practice project is made."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: opening_a_page_starts_work
reasoning_tier: standard
context_scope: planning_wizard_open
implementation_surfaces:
  - Plans/Planning_Wizard.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 14"
  - "Concepts/PMConcept7.html, pm51-browser-wizard, ui.planning_wizard.open (concept page)"
preserved_exact_tokens:
  - "PWIZ-155"
  - "ui.planning_wizard.open"
  - "cmd.planning_wizard.start"
negative_constraints:
  - "Do not start a run from a button that opens the page."
owner_hints:
  - Plans/Planning_Wizard.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-020, ContractName:Plans/UI_Command_Catalog.md#UCC-252
