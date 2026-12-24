# Shard 038: Typed decision cards owner addendum (Jared's CARDS-1 answer, 2026-12-07)

Source: `Plans/Planning_Wizard.md`

Source lines: L6991-L7208

Source SHA256: `cf988cdd86df2790a4ddc6468f24f2029c650dd6f28c9f6239a5d062b4acb4a4`

---

## Typed decision cards owner addendum (Jared's CARDS-1 answer, 2026-12-07)

On 2026-12-07 Jared answered card CARDS-1 with option A: decision cards work like the cards he answers in AI Account Center. Plans/Decision_Log.md#DL-2624 records that answer and the parts of the 2026-09-09 rule (DL-036) it changes. PWIZ-133 owns the shape of a typed decision card, its panel, how the owner answers it and what each answer records. DL-036's artifact, its one card answered at a time, its four response types, Ask a question and its rule that nothing is answered automatically stay. Scout's cards (Plans/Scout_Competitive_Analysis.md) are typed decision cards. These owners keep their mechanics and take the matching change in the same landing: the decision record (Plans/Decision_Log.md), the decision artifact and the questionnaire mechanism (Plans/assistant-chat-design.md), the typed envelope (Plans/Contracts_V0.md#CV-328), disposition storage (Plans/storage-plan.md#SP-258), research packets (Plans/External_Research.md), the shared question counter (Plans/Assistant_Plan_Runtime.md), commands and wiring (Plans/UI_Command_Catalog.md, Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Commands_System.md), visual presentation (Plans/FinalGUISpec.md), how WorkNode creation reads the records (Plans/Plan_To_Node_Compilation.md#PNC-041) and the checks (Plans/Automated_Testing_System.md).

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
  it costs, exactly one of which keeps the plan as it is; the suggested answer, one of the options, with its reason,
  when the producing owner has one, because a missing suggestion is never invented; and an evidence block, such as
  how other products do it, with each item tied to its source. Evidence is never invented: when none is available,
  the card says so and keeps the provenance its producing owner requires, and an absent item never satisfies evidence
  that owner requires. Each card is hard or soft. It is hard when its options
  differ in data safety, security or whether it can be undone, as Plans/Scout_Competitive_Analysis.md#SCA-014 defines
  data_safety, security and cannot_undo, or when it puts a risky choice under PWIZ-012, such as one about money or
  personal data; every other card is soft. The producing owner sets which. Status stays in
  text labels, with no coloured bars, stripes or emoji, as DL-036 requires.

  Cards sit in their own decision cards panel tab, never in the chat transcript. The panel shows an overview of every
  waiting card and one detailed card at a time. The owner picks the detailed card from the overview, in any order,
  and answers it there; the overview itself answers nothing. The agent may switch the panel to a card and point at it,
  and never answers it. By default an answered card stays detailed with its new status; the agent may switch the panel
  while the owner has an unsent edit, which is kept with the card version it was written for; pointing at a card is a
  text label; and when an Ask a question reply arrives while another card is detailed, the panel stays where it is and
  the overview marks the card that has the reply. No response, selection or loss of focus happens silently. The full
  decision artifact stays openable, as DL-036 requires; it lists every card of its
  packet, and a card that was not asked appears there labelled not asked, as context only, with any reason its
  producing owner recorded for not asking it. On a reload or resume the
  panel reopens the card that was last detailed, as ordinary interface state, when that card is still waiting at the
  same version, and otherwise opens on the overview; navigation never answers a card.

  The owner answers a card only by an explicit action on the detailed card, with one of DL-036's four response types.
  Approve is choosing an option that changes the plan. Deny is choosing the option that keeps the plan as it is. Deny
  with changes is choosing None of these, something else and writing what the owner wants instead; the text is read
  back for the owner to confirm. With Ask a question, the question goes to research or the agent, the card stays
  pending, and the card is shown again with the answer. There is no fifth response type, no default answer and no
  multiple selection.

  Accept all suggested answers is one explicit action in the panel, separate from every card. It applies to exactly
  the waiting cards the overview listed when the owner chose it, each at the version listed. For each eligible card
  that has a suggested answer, it records that card's own answer through the same answer path, with the response type
  of the suggested option. A card with no suggested answer, a card that arrived or changed after the overview listed
  it, and a card that was not asked are left as they are, and so is a card whose Ask a question still waits for its
  reply, until the owner has the reply or answers the card explicitly, and so is a card with an unsent edit that
  differs from its suggestion. It approves no category, count or pattern: each record names its own card and option.
  It is one operation: the cards it may answer are fixed when the owner chooses it, and each answer it records gets
  its own durable acknowledgement. When a write is interrupted, a retry of that operation records only the cards not
  yet acknowledged that are still eligible; it never writes an acknowledged answer again and never applies a
  suggestion to a card that changed, and anything that alters the operation's inputs needs the owner's fresh choice.
  A completed operation returns its recorded result. For example, the owner accepts the suggestions of five listed
  cards, storage fails after two answers are acknowledged, and one of the other three changes before the retry: the
  retry records the two still waiting at their listed versions, leaves the changed card for the owner and names it
  in its result, and any later retry returns that same result. A card whose owner requires a stricter approval keeps
  it: Accept all suggested answers
  leaves such a card as it is, to be answered on its own card. A PWIZ-112 deferral list is one, approved only by a
  decision that names each exact unit and shows its proposed disposition and the list's SHA-256 before the positive
  action. Accept all suggested answers never answers a hard card: every hard card stays shown and waits until the
  owner answers it on its own card, so one click covers only soft cards with an explicit suggested answer (Jared's
  answer A to card ACCEPT-ALL-1, Plans/Decision_Log.md#DL-2624). Silence answers nothing.

  Silence never counts. Dismissal, closing the panel, switching cards, a timeout, an end of input, a reload, a resume
  or the end of a session answers nothing, and no agent answers a card on the owner's behalf.

  Which cards are asked is the producing owner's rule. For Scout, Plans/Scout_Competitive_Analysis.md#SCA-015 asks
  every hard card, except one the deck's preparation records before questions as already settled, with its exact
  binding source, and up to 10 soft cards per plan or plan part, counted apart from the hard cards and from the shared
  question counter (QMAX, Plans/Assistant_Plan_Runtime.md#QMAX-021). For an ordinary plan, before any card of a Scout
  deck is asked, the Wizard's deck preparation records one explicit primary owning unit for each card whose cited
  units fall in more than one plan part, never the first unit listed by default; a soft card whose home it cannot
  settle stays not asked, with that reason shown, and it records each card that SCA-015's one preparation rule treats
  as already settled, with its exact binding source (SCA-015). A card that was not asked is recorded as not
  asked. It is kept apart from a card that was asked and is still pending, it is never listed as waiting, and it is
  never applied as a change. It leaves the plan text it cites standing as the owner's stated intent, which that text
  is only where it states the intent explicitly and completely; its suggestion supplies no default, creates no answer
  and clears no blocker. Where the text leaves the owner's intent genuinely missing, that is a required clarification
  under Plans/Decision_Policy.md#DP-032 and sections 6.2 and 6.3 whether or not a card was asked, and it blocks
  Approve And Build and Start Run until it is resolved (PWIZ-012, PWIZ-038). PWIZ-010 carries each not-asked card
  into the ApprovedPlanPack, one recorded as already settled with its reason and its source and every other one as a
  context record, never as a disposition, a change or an unresolved item, and
  Plans/Plan_To_Node_Compilation.md#PNC-041 says how WorkNode creation reads it;
  Plans/Scout_Competitive_Analysis.md#SCA-020 applies this to Scout. At Approve And Build (PWIZ-010), a hard card
  that was asked and is still pending blocks approval, as material unresolved intent does under PWIZ-012. A soft card
  still pending does not block it: it is never applied, the plan text it cites stands, and it stays visible as
  pending, in the panel and in its record in the ApprovedPlanPack. Nothing approves a card automatically.

  Each answer is recorded with SP-258's existing dispositions. Approve records approved, with the chosen option. Deny
  records denied, with the option that keeps the plan. Deny with changes records denied_with_changes, with the owner's
  exact text. Ask a question leaves the card pending. The record also keeps the card's version, every option it
  offered, whether the answer was given on the card or through Accept all suggested answers, and when. Not asked is
  never written as a disposition.

  A card, its options, its suggested answer and its evidence approve nothing (Plans/External_Research.md#ERS-001).
  Only the owner's answer is a decision. It reaches the plan through the existing topic and amendment path (PWIZ-027)
  and the separate Approve And Build step (PWIZ-010). Every model call that drafts a card, its options, its suggested
  answer or its evidence is recorded under Plans/usage-feature.md#UF-090, with the run that asked for it.
gui_related: true
gui_classification_reason: Defines the user-visible decision card, its panel, its answers and the Accept all suggested answers action.
split_recommended: false
depends_on: [DL-2624, DL-036, ERS-001, UF-090, SCA-014, SCA-015, DP-032, PWIZ-012, PWIZ-112]
unblocks: [SCA-017, SCA-018, SCA-020, PWIZ-010, PWIZ-013, PWIZ-027, PNC-041, ACD-459, ACD-467, CV-328, SP-258, ERS-005, ERS-007, ERS-1510, ATS-054, UCC-161, UIW-022, WM-053, F3-550]
acceptance_criteria:
  - "Every typed decision card shows a plain name, a one-sentence question, why it came up, two or more options each with what you get and what it costs and exactly one keeping the plan as it is, the suggested answer with its reason when the producer has one and never an invented one, an evidence block whose items are tied to sources, and whether it is hard or soft under SCA-014's categories and PWIZ-012. Evidence is never invented: when none is available the card says so, and an absent item never satisfies evidence its producing owner requires."
  - "Cards appear only in their own panel tab, never in the chat transcript. The panel shows an overview of every waiting card and one detailed card at a time, which the owner picks in any order; the overview answers nothing; the agent can switch the panel to a card and point at it; the full artifact stays openable and lists every card, a not-asked card labelled not asked as context only, with any reason recorded for not asking it. A reload or resume reopens the last detailed card when it still waits at the same version, and otherwise the overview; navigation answers nothing. By default an answered card stays detailed with its status, an agent's switch keeps the owner's unsent edit with the card version it was written for, pointing is a text label, and an Ask a question reply that arrives while another card is detailed is marked in the overview without moving the panel; no response, selection or loss of focus happens silently."
  - "A card is answered only by an explicit owner action on the detailed card with one of the four response types: an option that changes the plan (approved), the option that keeps it (denied), None of these, something else with the owner's exact text read back (denied_with_changes), or Ask a question, which leaves the card pending until it is shown again with the answer."
  - "Accept all suggested answers is one explicit panel action. It applies only to the cards the overview listed, at their listed versions, records each eligible card's own answer from its suggested option, and leaves cards with no suggestion, new or changed cards and not-asked cards as they are, leaves a card whose Ask a question still waits for its reply until the owner has the reply or answers it explicitly, leaves a card with an unsent edit that differs from its suggestion, and leaves a card whose owner requires a stricter approval, such as a PWIZ-112 deferral list, for its own card. It never answers a hard card: every hard card stays shown and waits for the owner's answer on its own card."
  - "Accept all suggested answers is one operation: its eligible cards are fixed when the owner chooses it and each answer gets its own durable acknowledgement. After an interrupted write, a retry records only unacknowledged cards that are still eligible, never writes an acknowledged answer again or applies a suggestion to a changed card, and altered inputs need the owner's fresh choice; a completed operation returns its recorded result. In the five-card example, with two answers acknowledged before the failure and one card changed before the retry, the retry records two and names the changed card."
  - "Dismissal, closing the panel, switching cards, timeout, end of input, reload, resume and the end of a session answer no card and change no record. No agent answers a card for the owner."
  - "Not asked and asked-but-pending are separate states, in the record and on screen. A not-asked card is never listed as waiting and never applied as a change; PWIZ-010 carries it as a context record, or as already settled with its reason and its source, never as an unresolved item, and its suggestion supplies no default, creates no answer and clears no blocker."
  - "Genuinely missing intent in the text a card cites stays a required clarification under DP-032 that blocks Approve And Build and Start Run, whether or not the card was asked."
  - "At Approve And Build a hard card still pending blocks approval; a soft card still pending does not block it, is never applied, leaves the plan text it cites standing and stays visible as pending in the panel and in the ApprovedPlanPack; nothing approves a card automatically."
  - "For Scout, every hard card is asked, except one the deck's preparation records before questions as already settled with its exact binding source (SCA-015), and up to 10 soft cards per plan or plan part, counted apart from hard cards and from QMAX; for an ordinary plan the Wizard's deck preparation records each multi-part card's primary owning unit before questions, never by list order, a soft card it cannot place stays not asked with its reason, and it records settled cards under SCA-015's one preparation rule."
  - "Each answer is recorded in SP-258's existing disposition set, with the card version, every offered option, the chosen option or the exact text where given, how it was given and when. Not asked is never written as a disposition."
  - "No card content, suggested answer or evidence counts as a decision, and every model call that drafts a card is attributed under UF-090."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - Runtime behaviour of the panel, Ask a question, Accept all suggested answers eligibility and silence; NOT_RUN until native handlers exist (Plans/Automated_Testing_System.md#ATS-054)
risk_class: decision_review_flow_drift
reasoning_tier: high
context_scope: typed_decision_cards
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/External_Research.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md, Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Commands_System.md, Plans/Assistant_Plan_Runtime.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2624
  - Plans/Decision_Log.md#DL-036
  - "/mnt/Cursor/agent-reports/v1/writers/windows.opus-typed-decisions/cards/windows.opus-typed-decisions--CARDS-1.json, Jared's answer A of 2026-12-07; SHA-256 abf559ea64f776678c11e736d1b6e130d1bc2daf0a82718481d72fe2bbc0861c"
  - "/mnt/Cursor/agent-reports/v1/writers/windows.opus-typed-decisions/cards/windows.opus-typed-decisions--ACCEPT-ALL-1.json, withdrawn with Jared's answer A, relayed by synthesis on 2026-12-19; SHA-256 d205c1daa0355b7a07bf766f395765e1d2f6ad5a916623f357fcfa78c661a613"
  - Plans/Scout_Competitive_Analysis.md#SCA-015
preserved_exact_tokens:
  - "Silence never counts"
  - "Accept all suggested answers"
  - "None of these, something else"
  - "Ask a question"
  - "not asked"
  - "up to 10 soft cards"
negative_constraints:
  - Do not treat silence, dismissal, closing the panel, a timeout, a reload, a resume or the end of a session as an answer.
  - Do not let Accept all suggested answers answer a hard card.
  - Do not put typed decision cards in the chat transcript, and do not make the overview an answerable card.
  - Do not add a fifth response type, a default answer or multiple selection, and do not invent a suggested answer.
  - Do not merge not asked into pending, and do not write not asked as a disposition.
  - Do not let a not-asked card's suggestion supply a default, create an answer or clear a blocker.
  - Do not let Accept all suggested answers answer a card whose owner requires a stricter approval.
  - Do not let Approve And Build approve, apply or hide a card that is still pending.
  - Do not let an agent, a research finding or a suggested answer decide for the owner.
owner_hints: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/storage-plan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/External_Research.md#ERS-001, ContractName:Plans/usage-feature.md#UF-090, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-014, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015, ContractName:Plans/Decision_Policy.md#DP-032, ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-041

### PWIZ-134 - The Plan Sets Up The Basic Checks First And Records Which Further Practices Apply

```yaml
plan_unit_id: PWIZ-134
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Plans/Automated_Testing_System.md#ATS-407 owns the seven basic checks. The planning run makes their setup the
  first unit of the plan, and every unit that adds a feature depends on it. For a new product PWIZ-118 gives a
  layout, that same unit also sets up the layout. A plan for a project whose checks are already set up records
  them and plans no second setup. A language the plan brings in gets its setup in the unit that brings it. Plan
  review names each check that is turned off, and each old fault stays listed as ATS-407 says.

  Plans/Automated_Testing_System.md#ATS-406 owns eight practices with their triggers, checks, times and switches. The
  planning run compares each requirement with those triggers and records every match beside the PWIZ-120 record of the
  same requirement: the practice, the fact that triggered it, its check, its time and its effective setting. Stage 5 of
  PWIZ-123 covers these records too. A requirement that matches nothing records nothing.

  The planning run compares again when a Planning Amendment or a successor plan adds a parser, saved data, a second
  writer, a background job, a network call, a hosted release or a language. New matches join the record before the
  affected unit is built.

  The planning run asks the user nothing about technique. It asks one plain question, and only when the project is
  already used by people other than the user, a change cannot be undone by putting the earlier version back, and the
  product can serve two versions at once: whether to release to everyone at once or to a small group first. The card
  says what each answer costs in time. The card is a hard typed decision card under PWIZ-133: without an answer Approve
  And Build waits.
gui_related: false
gui_classification_reason: The records appear in the existing Testing topic and plan review, and the one question uses the typed decision card of PWIZ-133.
depends_on: [DL-2640, PWIZ-004, PWIZ-118, PWIZ-120, PWIZ-122, PWIZ-123, PWIZ-133, ATS-406, ATS-407]
unblocks: []
acceptance_criteria:
  - "The first unit of a plan for a new project sets up the seven basic checks, and every feature unit depends on it. The next plan for the same project plans no second setup. When that plan adds a second language, the unit that brings it sets up the checks for it."
  - "A plan for a script with no trigger still sets up the basic checks, records none of the eight practices and asks no question about them."
  - "A plan that rewrites a price calculation behind an unchanged promise records the comparison of both versions with the requirement, the triggering fact, its check and its time."
  - "Adding a background job through a successor plan adds the matching record before the affected unit is built."
  - "A first release with no users brings no release question. A change to saved data of a hosted service that people already use, which cannot be undone, brings exactly one, in plain words with the time each answer costs."
  - "While that release question is unanswered, Approve And Build is refused and names this card. Once it is answered, with either answer, the same approval goes on."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2640
  - "/mnt/Cursor/share/t3-code/2026-12-15-quality-defaults/README.md, 'When checks activate'; SHA-256 71f54d2a51b36406f4cb59d5e800781c699b604aa7274125a9fa8889f6aa9f91"
preserved_exact_tokens:
  - "ATS-406"
  - "ATS-407"
negative_constraints:
  - Do not plan a feature unit that can start before the basic checks are set up.
  - Do not repeat ATS-406's triggers or times in a plan rule; record the match.
  - Do not ask the user which testing technique to use.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2640, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-120, ContractName:Plans/Planning_Wizard.md#PWIZ-122, ContractName:Plans/Planning_Wizard.md#PWIZ-123, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Automated_Testing_System.md#ATS-406, ContractName:Plans/Automated_Testing_System.md#ATS-407
