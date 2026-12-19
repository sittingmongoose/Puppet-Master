# Shard 036: Typed decision cards owner addendum (Jared's CARDS-1 answer, 2026-12-07)

Source: `Plans/Planning_Wizard.md`

Source lines: L6437-L6526

Source SHA256: `d45f71dc73f472b3504a24aea05094083d4ef7288b299ecddde5dd16b339d2dd`

---

## Typed decision cards owner addendum (Jared's CARDS-1 answer, 2026-12-07)

On 2026-12-07 Jared answered card CARDS-1 with option A: decision cards work like the cards he answers in AI Account Center. That card changes the 2026-09-09 rule (DL-036) and the plans that rely on it. PWIZ-133 owns the shape of a typed decision card, how the owner answers it, and what each answer records. It extends DL-036, ACD-459, ACD-467 and PWIZ-027. Their artifact, Ask a question and no-automatic-answer rules stay. Their fixed four responses, the one-at-a-time sequence and the placement of cards in the chat transcript give way, for every decision card, to the options, the panel and the explicit answers below. Scout's cards (Plans/Scout_Competitive_Analysis.md) are typed decision cards. The owners of the decision record (Plans/Decision_Log.md), the card surface (Plans/assistant-chat-design.md), the typed envelope (Plans/Contracts_V0.md#CV-328), disposition storage (Plans/storage-plan.md#SP-258), the shared question counter (Plans/Assistant_Plan_Runtime.md), visual presentation (Plans/FinalGUISpec.md) and the checks (Plans/Automated_Testing_System.md) keep their mechanics. Each takes the matching change in the same landing.

### PWIZ-133 - Typed Decision Cards

```yaml
plan_unit_id: PWIZ-133
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every product choice the Planning Wizard brings to the owner is a typed decision card. That covers research and
  audit decisions under DL-036 and PWIZ-027, and Scout's cards (Plans/Scout_Competitive_Analysis.md). A card shows:
  a plain name; the question in one sentence; why it came up; two or more options, each with what you get and what
  it costs; the suggested answer, with its reason; and an evidence block, such as how other products do it, with
  each item tied to its source. Each card is hard or soft, and its producing owner sets which with the categories
  of Plans/Scout_Competitive_Analysis.md#SCA-014. data_safety, security and cannot_undo make a card hard; any other
  card is soft. Status stays in text labels, with no coloured bars, stripes or emoji, as DL-036 requires.

  Cards sit in their own panel tab, never in the chat transcript. The panel lists every waiting card, and the owner
  may answer them in any order. The agent may switch the panel to a card and point at it. The full decision
  artifact stays openable, as DL-036 requires. The owner answers a card only by an explicit action on that card:
  choosing an option; choosing None of these, something else and writing what they want instead; or choosing Ask a
  question. Ask a question keeps the card pending until the answer comes back, and the card is then shown again with
  that answer. One explicit Accept all suggested answers action answers every waiting soft card with its suggested
  option. It never answers a hard card: each hard card is answered on its own. Silence never counts. Dismissal, a
  timeout, an end of input, a reload, a resume or the end of a session answers nothing, and no agent answers a card
  on the owner's behalf.

  Which cards are asked is the producing owner's rule. For Scout, Plans/Scout_Competitive_Analysis.md#SCA-015 asks
  every hard card, and up to 10 soft cards per plan or plan part. Those soft cards are counted apart from the hard
  cards and from the shared question counter (QMAX). A card that was not asked is recorded as not asked. It is kept
  apart from a card that was asked and is still pending, it is never applied as a change, and it is carried as an
  open finding, as Plans/Scout_Competitive_Analysis.md#SCA-020 says for Scout.

  Each answer is recorded with SP-258's existing dispositions. Choosing an option records approved, with that option.
  Choosing an option that declines the proposal records denied. None of these, something else records
  denied_with_changes, with the owner's exact text. Ask a question leaves the card pending. The record also keeps
  whether the answer was given on the card or through Accept all suggested answers, and when. Not asked is never
  written as a disposition.

  A card, its options, its suggested answer and its evidence approve nothing (Plans/External_Research.md#ERS-001).
  Only the owner's answer is a decision. It reaches the plan through the existing topic and amendment path (PWIZ-027)
  and the separate Approve And Build step (PWIZ-010). Every model call that drafts a card, its options, its
  suggested answer or its evidence is recorded under Plans/usage-feature.md#UF-090, with the run that asked for it.
gui_related: true
gui_classification_reason: Defines the user-visible decision card, its panel, its answers and the Accept all suggested answers action.
split_recommended: false
depends_on: [DL-036, ACD-459, ACD-467, CV-328, SP-258, PWIZ-010, PWIZ-027, ERS-001, UF-090, SCA-014, SCA-015]
unblocks: [SCA-017, SCA-020]
acceptance_criteria:
  - "Every typed decision card shows a plain name, a one-sentence question, why it came up, two or more options each with what you get and what it costs, one suggested answer with its reason, an evidence block whose items are tied to sources, and whether it is hard or soft under SCA-014's categories."
  - "Cards appear only in their own panel tab, never in the chat transcript. The panel lists every waiting card, the agent can switch the panel to a card and point at it, and the full artifact stays openable."
  - "A card is answered only by an explicit owner action on it: an option; None of these, something else, with the owner's exact text; or Ask a question, which leaves the card pending until it is shown again with the answer."
  - "Accept all suggested answers is one explicit action. It answers every waiting soft card with its suggested option, records each as answered through Accept all suggested answers, and answers no hard card."
  - "Dismissal, timeout, end of input, reload, resume and the end of a session answer no card and change no record. No agent answers a card for the owner."
  - "Not asked and asked-but-pending are separate states, in the record and on screen. A not-asked card is never applied as a change and is carried as an open finding."
  - "For Scout, every hard card is asked, and up to 10 soft cards per plan or plan part, counted apart from hard cards and from QMAX."
  - "Each answer is recorded in SP-258's existing disposition set, with its option, the exact text where given, how it was given and when. Not asked is never written as a disposition."
  - "No card content, suggested answer or evidence counts as a decision, and every model call that drafts a card is attributed under UF-090."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future typed decision card fixtures for option answers, Accept all suggested answers, hard cards, silence and not asked; not_run
risk_class: decision_review_flow_drift
reasoning_tier: high
context_scope: typed_decision_cards
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/FinalGUISpec.md, Plans/Assistant_Plan_Runtime.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-036
  - "/mnt/Cursor/agent-reports/v1/writers/windows.opus-typed-decisions/cards/windows.opus-typed-decisions--CARDS-1.json, Jared's answer A of 2026-12-07; SHA-256 abf559ea64f776678c11e736d1b6e130d1bc2daf0a82718481d72fe2bbc0861c"
  - Plans/Scout_Competitive_Analysis.md#SCA-015
preserved_exact_tokens:
  - "Silence never counts"
  - "Accept all suggested answers"
  - "None of these, something else"
  - "Ask a question"
  - "not asked"
  - "up to 10 soft cards"
negative_constraints:
  - Do not treat silence, dismissal, a timeout, a reload, a resume or the end of a session as an answer.
  - Do not let Accept all suggested answers answer a hard card.
  - Do not put typed decision cards in the chat transcript.
  - Do not merge not asked into pending, and do not write not asked as a disposition.
  - Do not let an agent, a research finding or a suggested answer decide for the owner.
owner_hints: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/storage-plan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/assistant-chat-design.md#ACD-467, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/External_Research.md#ERS-001, ContractName:Plans/usage-feature.md#UF-090, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-014, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015
