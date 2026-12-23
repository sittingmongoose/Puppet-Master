# Shard 074: External Research Decision Packet Consumer Addendum (2026-09-17)

Source: `Plans/assistant-chat-design.md`

Source lines: L26928-L26981

Source SHA256: `92b9df06a95b83fb407632f8bd9a952594a0b841b74e3d6c89f4a375dc8b3665`

---

## External Research Decision Packet Consumer Addendum (2026-09-17)

External research packets (`Plans/External_Research.md`, `ERS-005`) are delivered through the decision flow this owner defines under `DL-036`, as `DL-2624` changed it: one chat artifact holding every item and openable throughout, with each item a typed decision card (`Plans/Planning_Wizard.md#PWIZ-133`) in the decision cards panel, answered one card at a time with one of the four response types Approve, Deny, Deny with changes or Ask a question, and status shown in text labels. Nothing about that flow changes for research packets. What this addendum records is the consumer boundary: the research owner supplies the packet content, each card's options, its suggested answer when it has one, its evidence, and the finding reference behind each item; this owner keeps the artifact and the questionnaire reuse; PWIZ-133 owns the card, its panel, its answers and Accept all suggested answers. A research finding classed `correction` never becomes a card, because corrections land under the standing repair authorization without a user decision; only `capability` and `product_choice` items reach this surface.

### ACD-467 - External Research Decision Packet Consumer Boundary

```yaml
plan_unit_id: ACD-467
unit_type: requirement
status: accepted
owner_doc: Plans/assistant-chat-design.md
canonical_text: >-
  External research decision packets are presented through the DL-036 flow as DL-2624 changed it,
  without variation for research: one chat artifact containing every item and openable throughout,
  each item a typed decision card (Plans/Planning_Wizard.md#PWIZ-133) answered one card at a time
  with one of the four response types Approve, Deny, Deny with changes and Ask a question, and
  text labels for status with no colored border bars, stripes or emoji glyphs.
  Plans/External_Research.md supplies packet and card content, including each card's options, its
  suggested answer when it has one and its evidence, and the union finding behind each item; this
  owner keeps the artifact and questionnaire contracts, and PWIZ-133 owns the card, its panel, its
  answers and Accept all suggested answers. Only capability and product-choice findings become
  cards; a correction-class finding is never presented for a user decision.
gui_related: true
gui_classification_reason: The artifact and the questionnaire reuse behind each card's answer are user-visible surfaces owned here; the card and its panel are PWIZ-133's.
split_recommended: false
depends_on: [DL-036, ERS-005, PWIZ-133, DL-2624]
unblocks: []
acceptance_criteria:
  - A research packet uses the artifact and typed decision card behaviour of DL-036 as DL-2624 changed it (PWIZ-133), with no research-only response, ordering or dismissal semantics.
  - Each card carries its research finding reference and the typed card fields the research owner supplied.
  - No card is created from a correction-class finding.
  - Status and disposition remain text labels; no colored border bars, stripes or emoji glyphs are introduced.
validation_surfaces:
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-plan-index.py validate
risk_class: decision_review_flow_drift
reasoning_tier: high
context_scope: research_decision_review
implementation_surfaces: [Plans/assistant-chat-design.md, Plans/External_Research.md, Plans/Decision_Log.md, Plans/Planning_Wizard.md]
node_compile_hint: {mode: consumer_disposition, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md:DL-036
  - Plans/Decision_Log.md:DL-2624
  - Plans/External_Research.md:ERS-005
preserved_exact_tokens: ["Approve", "Deny", "Deny with changes", "Ask a question", "text labels"]
negative_constraints:
  - Do not add, remove or reorder a response type for research packets.
  - Do not present a correction-class finding as a decision card.
  - Do not auto-approve, auto-deny or answer a card on the user's behalf.
  - Do not introduce colored border bars, stripes or emoji glyphs.
owner_hints: [Plans/assistant-chat-design.md, Plans/External_Research.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/External_Research.md, ContractName:Plans/Decision_Log.md, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133
