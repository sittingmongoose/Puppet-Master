# Shard 078: DL-036 research decision-card presentation - 2026-09-09

Source: `Plans/FinalGUISpec.md`

Source lines: L40256-L40420

Source SHA256: `56917644f6bd6b5a2102180ee966c03d5f9bc6db48c3318a19698a4c7aa88737`

---

## DL-036 research decision-card presentation - 2026-09-09

Amended 2026-12-19 (DL-2624): each decision item is a typed decision card (`Plans/Planning_Wizard.md#PWIZ-133`). Cards appear only in the decision cards panel tab of the Planning Wizard workspace, never in the chat transcript. The panel shows an overview of every waiting card and one detailed card at a time; the owner picks the detailed card from the overview, and there is no fixed answer order. The overview is not an answerable card. The agent may switch the panel to a card and point at it; it never answers. The detailed card reuses Assistant Chat's existing question-card and questionnaire component, with more explanatory content per item and exactly the four user responses below, while the complete packet artifact remains openable through the existing subject-open route. This specialization does not change the general questionnaire's multi-item, any-order or draft-revision behavior. PWIZ-133 owns the card, its panel and its answers; Chat owns the artifact and the questionnaire mechanism, Contracts the typed envelope, Storage durable dispositions, and Planning Wizard the topic/amendment and approval handoff. A Scout card also has a phone view and a desk view: what each of them shows is Scout's rule (`Plans/Scout_Competitive_Analysis.md#SCA-010`), and this document owns only how it looks.

Each card presents a plain name, its question in one sentence, why it came up, two or more options each with what you get and what it costs, the suggested answer with its reason when the producing owner has one, and an evidence block whose items each name their source. A text label shows whether the card is Hard or Soft. The suggested option carries the text label Suggested answer beside its reason; a card without a suggestion shows none, and none is invented. Below the options the card offers None of these, something else and Ask a question. The user's choice is exactly one of the four responses: an option that changes the plan is Approve, the option that keeps the plan as it is is Deny, None of these, something else with the user's text is Deny with changes, and Ask a question is Ask a question. Required change/question text belongs to its selected response, not a fifth response or a freeform alternative disposition; the text for None of these, something else is read back for the user to confirm before it is sent. The panel holds the separate Accept all suggested answers control, never a card. After an answer the card's text status keeps the response name (Approved, Denied or Denied with changes), and a card with an open question reads Pending. Status and disposition use text labels only, with no colored border bars or stripes and no emoji glyphs. Existing question-card spacing, focus, keyboard access and readable native presentation remain in force; no unrelated layout or manager restyling is introduced.

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md#SCA-001, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-010, ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/UI_Command_Catalog.md#UCC-161, ContractName:Plans/UI_Wiring_Rules.md#UIW-022, ContractName:Plans/Wiring_Matrix.md#WM-053, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133

### F3-550 - Research Decision Card Fields Sequencing And Text Status

```yaml
plan_unit_id: F3-550
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  The DL-036 research/audit review profile renders a complete openable packet artifact and, since DL-2624, typed
  decision cards (PWIZ-133) in the decision cards panel tab of the Planning Wizard workspace, never in the chat
  transcript. The panel shows an overview of every waiting card and one detailed card at a time, picked by the owner.
  The detailed card reuses the existing questionnaire component and shows the full explanatory form, with options that
  each carry what you get and what it costs, the suggested answer with its reason only when one exists, an evidence
  block with sources, a Hard or Soft text label, and None of these, something else and Ask a question, mapped onto
  exactly Approve, Deny, Deny with changes or Ask a question. Accept all suggested answers is a separate panel control,
  never on a card. Disposition is displayed as text only, without colored border bars/stripes or emoji; general
  questionnaire behavior remains unchanged.
gui_related: true
gui_classification_reason: Defines the visible planning handoff and decision-card presentation or its user approval
  boundary.
split_recommended: false
depends_on:
- ACD-459
- CV-328
- SP-258
- PWIZ-027
- UCC-161
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- Each typed decision card shows its plain name, its question in one sentence, why it came up, two or more options
  each with what you get and what it costs, the suggested answer with its reason when the producing owner has one,
  an evidence block whose items each name their source, and a Hard or Soft text label, from the owner-qualified card.
  A missing suggested answer is not fabricated, and no option is marked as suggested without one.
- Cards appear only in the decision cards panel tab, never in the chat transcript. The panel shows an overview of
  every waiting card and exactly one detailed card for response at a time; the owner picks it from the overview, with
  no fixed order, and the overview itself is not an answerable card. An agent may switch the panel to a card and point
  at it, shown as a text label, and never answers; PWIZ-133's draft panel defaults keep an answered card detailed,
  keep the owner's unsent edit through a switch and mark an arriving Ask a question reply in the overview, and nothing
  is answered, selected or moved out of focus silently. The full artifact still exposes every item and recorded disposition through
  cmd.nav.open_subject at any point, without changing or submitting the detailed card. Completed items remain
  reviewable without being asked again.
- The four responses are exactly Approve, Deny, Deny with changes and Ask a question. An option that changes the plan
  gives Approve, the option that keeps the plan as it is gives Deny, None of these, something else with the user's
  text gives Deny with changes, and Ask a question gives Ask a question. The text for None of these, something else is
  read back for the user to confirm before it is sent. Conditional required change/question text remains in the
  shared draft/explicit-submit flow and is not a fifth Other disposition or a multi-select decision.
- Ask a question keeps the item Pending while its correlated answer is obtained and shown with the same item on
  re-presentation. Questionnaire round submission is not displayed as feature approval or denial. Deny with changes
  shows its recorded disposition and exact user change without claiming approval of a revised proposal.
- Approved, Denied, Denied with changes and Pending are text statuses; after an answer the card's status keeps the
  name of its response, and a card with an open question reads Pending. A not-asked card is never listed as waiting
  or shown as Pending. No colored border bars, stripes or emoji glyphs signal a status, a response, Hard or Soft, or
  the suggested answer. Keyboard focus, accessible names, reading order, conditional-text validation and visible
  disabled reasons remain available without relying on color.
- Only an explicit user action on the detailed card, or the explicit Accept all suggested answers action, settles an
  item. Dismissal, backgrounding, navigation, closing the panel, switching cards, presentation expiry, reload and
  resume do not auto-submit, approve or deny; agents do not choose on the user’s behalf. Durable readback restores
  settled labels and pending item state without re-asking settled decisions.
- Accept all suggested answers is one control in the panel, separate from every card and never shown on one. One
  click answers only eligible cards that the overview listed, as PWIZ-133 defines; each card it answered then shows
  its text status, and every card it left as it is keeps its own status.
- The visible approval explanation distinguishes Approve for feature planning from the separate Approve And Build
  execution gate. No card click or artifact-open action implies execution, PlanCompileRun creation or native integration.
- The specialized profile uses the existing questionnaire lifecycle and UCC-161/UIW-022/WM-053 dispatch truth, the
  panel's open and Accept all suggested answers commands included. General questionnaires retain their existing
  multi-item/any-order/draft-revision behavior. Unregistered or unimplemented decision submission is visibly
  unavailable, not demonstrated as a live successful answer.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- Future research decision review integration, replay and accessible presentation receipts; not_run
risk_class: research_decision_review_or_execution_authority_drift
reasoning_tier: high
context_scope: dl036_research_decision_review
implementation_surfaces:
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: accepted_planning_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0004
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/Decision_Log.md#DL-2624
- Plans/Planning_Wizard.md#PWIZ-133
preserved_exact_tokens:
- Approve
- Deny
- Deny with changes
- Ask a question
- Approve And Build
- None of these, something else
- Accept all suggested answers
negative_constraints:
- No parallel approve/deny command family, automatic disposition, agent-authored user answer or general questionnaire
  sequencing change is introduced; the panel uses only the commands UCC-161 lists.
- No colored status border bars/stripes, emoji glyphs or additional response disposition is permitted.
- No decision card in the chat transcript, and no Accept all suggested answers control on a card.
- No implementation, WorkNodes, NodeSeeds or governance seal is created by this PlanUnit.
stale_retired_dispositions:
- "Amended 2026-12-19 (DL-2624): 'one plain-language decision card at a time in chat' now reads one detailed typed decision card at a time in the decision cards panel, picked by the owner; 'The four response labels are exactly Approve, Deny, Deny with changes and Ask a question' now reads the same four responses, given through the card's options, None of these, something else and Ask a question; and the card-level what_you_get, what_it_costs, options and recommendation give way to options that carry their own gets and costs, a suggested answer with its reason, evidence and a Hard or Soft label (PWIZ-133)."
- "Amended 2026-12-19 (DL-2624): the negative constraint 'No new command family' now reads no parallel approve/deny command family; the decision cards panel adds only the two commands UCC-161 lists."
```

```yaml
plan_unit_id: F3-551
unit_type: requirement
status: accepted
owner_doc: Plans/FinalGUISpec.md
canonical_text: >-
  Settings principles 11 to 13 (USER-SETTINGS-MANAGER-REFRESH-20260909) apply to every manager of the published concept: status
  tokens instead of pills, concept-drawn listboxes and menus with the chat assistant's popout motion over hidden
  native selects, and manager-topic canonical settings rendered inline inside their manager before its Advanced
  disclosure through the authored placement map, with core settings on six plain pages and every inventory
  id rendered exactly once. Side panels are hero sheets (identity header, status token, facts, progress rail,
  card sections revealed in a stagger while the unchanged spring settles, sticky footer); rosters scroll inside
  their manager block; the sound library is a two-column grid; provider accounts and remote routes are ordered
  lists with inline priority controls.
gui_related: true
gui_classification_reason: Governs the listbox, status, side-panel, roster, and inline-settings presentation of every Settings manager in the published concept.
depends_on: [F3-543, SSYS-035]
unblocks: []
acceptance_criteria:
  - No native select is visible in Settings; each dropdown and menu opens as a popout inside the viewport with the shared motion and closes with its collapse.
  - No capsule pill remains in Settings except keyboard keys.
  - The exactly-once walk finds every concept id rendered once across managers and the surviving plain pages.
  - The 60 fps slow-motion films of dropdown open/close, menu open/close, and hero sheet open show no blank frames and settle within their own durations.
validation_surfaces:
  - "Verify F3-551's manager-topic placement, status tokens, drawn menus, roster scrolling and film acceptance without weakening its no-blank-frame requirement."
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: settings_presentation_regression
reasoning_tier: standard
context_scope: settings_manager_presentation
implementation_surfaces:
  - Plans/FinalGUISpec.md
  - Plans/Settings_System.md
node_compile_hint:
  mode: settings_manager_specification
  create_worknodes: false
source_lineage:
  - USER-SETTINGS-MANAGER-REFRESH-20260909
  - F3-543
  - SSYS-035
preserved_exact_tokens:
  - "Status Tokens, Not Pills"
  - "Themed Listboxes"
  - "Manager-Topic Settings Live Inside Their Manager"
negative_constraints:
  - Do not reintroduce capsule pills or a native option list in Settings.
  - Do not render a canonical setting twice or inside a second Advanced disclosure.
owner_hints:
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Settings_System.md#SSYS-035
