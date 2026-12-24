# Shard 035: Build practices owner addendum (DL-2615, 2026-12-02)

Source: `Plans/Planning_Wizard.md`

Source lines: L5382-L6552

Source SHA256: `cf988cdd86df2790a4ddc6468f24f2029c650dd6f28c9f6239a5d062b4acb4a4`

---

## Build practices owner addendum (DL-2615, 2026-12-02)

On 2026-12-02, Jared asked Puppet Master to use that day's research on build practices "for users out of the box". He said that "All of these changes will also need to be baked in the planning wizard flow". He then asked for the planning flow to include the verification practices too, saying "Most of it gets used from the start." Plans/Decision_Log.md#DL-2615 records his words. These units cover the Planning Wizard's part of items A1 to A13 in the build practices handoff and all six testing stages. They say what the wizard asks, what it records and which defaults it uses for software Puppet Master builds for a user. PWIZ-123 defines the plan's verification section. From the first draft, that section says what the user's project will be checked against and how. Each unit names the owner documents for the machinery that runs its checks. These units apply to plans the Planning Wizard writes. This repository's own Plans are outside their scope. The units create no WorkNodes, NodeSeeds, executable queues or implementation files.

### PWIZ-113 - The User's Words, The Restated Goal, And Acceptance Items Through The Real Surface

```yaml
plan_unit_id: PWIZ-113
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The PlanningRun keeps the user's request in the user's exact words. It stores the text of each request message,
  imported document or handoff seed unchanged, with its source identity and SHA-256. Planning records point to that
  preserved text. The same text supplied by chat and by import has the same preserved text and hash. Only the source
  identity differs.

  Each sentence of the user's words has a number and one account: the requirements it ended in, the term it defines,
  the later words that replaced it, or why it binds nothing. Only later words of the user replace a sentence of the
  user. A program numbers the sentences; a list item or a table row counts as one. This covers everything the user says
  until Approve And Build, in a request, an answer, a correction or beside an approval. An answer is kept with the
  question it answers. Words said after the PRD is approved enter the plan as a planning answer or an amendment under
  PWIZ-005. The program lists each sentence without an account, and such a sentence keeps the plan from Approve And
  Build. Plan review shows the user the sentences that later words replaced, each with those words, and the sentences
  that bind nothing, each with its reason.

  A wish about how everything is built, such as no comments or no packages from outside, becomes a decision that names
  no unit, with the wish's own words as its text, also when it is only a part of a sentence. So it stands in every
  packet (Plans/Plan_To_Node_Compilation.md#PNC-042). Its sentence keeps one of the accounts above and never counts as
  binding nothing. Where the wish asks for more than a default rule of the plan does, such as that of PWIZ-121, the
  wish holds.

  The plan opens with the user's words. Just below them, one or two plain lines state what the PlanningRun takes the
  goal to be and how the user will know it is done. These lines are visible from the plan's first topic onward. They
  ask the user nothing and require no acknowledgment. A user correction to these lines counts as a user planning
  answer under PWIZ-004 and PWIZ-005.

  Every acceptance criterion in a plan the Planning Wizard writes is an acceptance item with a stable ID and four
  labelled parts. Action: State what a user does through the product's real surface. For work with no screen, name the
  command, call or file its user uses. Result: State what the user sees when the product works and how a broken build
  differs. Second look: Read the result in a way that only the promised behaviour can satisfy. For example, read the
  value again after closing and reopening the product, in a fresh session or profile, or through another surface.
  Where the item promises a saved value, the check must fail if the build keeps the value only in a cache or shows
  success without a saved record. For a result the product does not save, such as a conversion, the second look reads
  the result again through another call or surface that only the promised behaviour can satisfy. Still works: State
  what else must keep working.

  For a bug item, put the steps from the report in Action. In Result, describe what the user sees after the fix and
  name the symptom the check shows on the unfixed build. If an item covers work with nothing a user can see, such as a
  refactor, say so in Action. Use Result to say what behaviour must stay the same and Second look to read that
  behaviour a second way. For an item that claims speed, name the workload and measure in Result. PWIZ-120 says how to
  measure it.

  Under PWIZ-110, an item missing Action, Result or Second look counts as a requirement without acceptance criteria.
  The topic's planning agent writes the missing part from the text and evidence for the requirement. The agent puts it
  to the user as a plain decision only if its expected result is a product policy choice and there is no safe
  inference. A missing Still works line is a note from the PWIZ-006 Auditor and never blocks the topic. When PWIZ-111
  tests an item as a behavioural acceptance criterion, Action is the input. Result and Second look together give the
  observable outcome, including the assertions about state and effects. An item that claims speed or a visual match
  keeps its ATS-003 oracle, as PWIZ-111 specifies for criteria without an input and an outcome. If the user deferred a
  requirement's criteria under PWIZ-112, it gets its four-part items when Plans/Plan_To_Node_Compilation.md#PNC-039
  writes them.
gui_related: false
gui_classification_reason: The restated goal and the acceptance items appear in the existing plan preview and plan review; no new control or GUI state.
depends_on: [DL-2615, PWIZ-001, PWIZ-004, PWIZ-005, PWIZ-006, PWIZ-110, PWIZ-111, PWIZ-112]
unblocks: [PWIZ-114, PWIZ-117, PWIZ-120, PWIZ-124]
acceptance_criteria:
  - "Each request message, imported document and handoff seed is stored unchanged with its source identity and SHA-256, and the same text given by chat and by import has equal preserved text and hash, differing only in source identity."
  - "A wish said in the chat, in an answer or beside an approval has one account: the requirements it ended in, the term it defines, the later words that replaced it, or the reason why it binds nothing; plan review shows the last two kinds, each with those words or that reason. A program lists a sentence without an account, and the plan does not reach Approve And Build with one."
  - "The user asks for a list the desk can read and later says that nobody reads it there. The first sentence names the later words as what replaced it and ends in no requirement. A later sentence that only adds a column leaves the first one's requirement as it is."
  - "The user asks in one sentence for a list of the orders, a form and no comments in the code. The sentence ends in the requirements of the list and the form, and the plan also holds the decision 'no comments in the code', which names no unit, so the packets of the list and of the form both have it. Wrong: the sentence counts as built because the list and the form work, and no builder reads that part as a rule. 'No pictures on the list' is about one page: it ends in that page's requirement, and no such decision is made."
  - "The plan opens with the user's words followed by one or two lines restating the goal and how the user will know it is done; the lines ask nothing, and a user correction to them is recorded as a planning answer."
  - "Every acceptance item in a plan the Planning Wizard writes has an id and its Action, Result and Second look parts; a missing part is a PWIZ-110 finding that the planning agent repairs, reaching the user only when the expected result is a product-policy choice, and a missing Still works line is a non-blocking note."
  - "A bug item's Action is the report's steps and its Result names the symptom shown on the unfixed build; an item with no user-visible behaviour says so and names the behaviour that must stay the same."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2 and 'For the planning wizard flow'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rules 1 and 8; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "Second reading of the plan stack, 2026-12-23, point 4 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Second reading of plan change B, 2026-12-23, point 13 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "Action:"
  - "Result:"
  - "Second look:"
  - "Still works:"
  - "acceptance item"
negative_constraints:
  - Do not replace the user's words with a paraphrase in any planning record.
  - Do not ask the user to confirm the restated goal before planning continues.
  - Do not hold a topic out of Ready over a missing Still works line.
  - Do not read this unit as requiring this repository's own Plans to be rewritten into the four-part form.
owner_hints: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042

### PWIZ-114 - One Journey Across The Units Of Work Of A Feature

```yaml
plan_unit_id: PWIZ-114
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A user feature is a capability named in the user's words or in the Approved PRD Pack. If the plan splits a feature's
  work across more than one unit of work, it includes one journey. The journey covers the main thing a user does that
  needs those units to work together. It is an acceptance item with its own ID and all four parts from PWIZ-113. It
  names each unit it crosses and, for traceability, the requirements those units deliver. A feature built in one unit
  of work has no separate journey, however many requirements it has. Its own acceptance items are its proof. PWIZ-110
  checks the journey like any other acceptance item. At final integration, the Final Plan Pack audit under PWIZ-007
  and PWIZ-011 confirms that each feature split across more than one unit has exactly one journey and that every unit
  and requirement it names exists in the plan.

  The journey's check is accepted with the feature's other checks before any unit it crosses is built. When the
  surface needs a driver unit under PWIZ-117, that unit comes first and proves the driver. It holds only the driver's
  items, so no journey crosses it, and the journey's acceptance is complete after it
  (Plans/Plan_To_Node_Compilation.md#PNC-043). The journey follows PWIZ-124's sequence for its kind. A journey through
  new behaviour fails on the
  unchanged build. A journey through behaviour that must stay the same, as when existing work is split into units for
  a refactor, passes on the unchanged build and fails on a copy broken on purpose. While the journey crosses more than
  one compiled unit, it counts for the feature only on a run against the build that joins all of the units it crosses,
  so it is part of no individual unit's completion. That run is the independent replay PWIZ-125 requires before the
  feature is done. What counts is the compiled units the feature ends up in. If compilation splits the work of a
  feature that the plan put in one unit across more than one compiled unit, that feature needs a journey under this
  rule, written and accepted before those units are built. If compilation merges a feature's units into one compiled
  unit, its journey stays an accepted check of that unit, with its assertions unchanged, and is part of that unit's
  completion like any other check of it; it needs no separate replay under PWIZ-125. The session that
  drafts the requests writes a journey the split makes necessary, only from steps the feature's accepted items already
  hold, so the user is not asked again (Plans/Plan_To_Node_Compilation.md#PNC-015).
  Plans/Plan_To_Node_Compilation.md owns how every journey is bound to compiled units of work.
gui_related: false
gui_classification_reason: The journey is one more acceptance item in the existing plan preview and plan review.
depends_on: [DL-2615, PWIZ-007, PWIZ-011, PWIZ-110, PWIZ-113]
unblocks: [PWIZ-124, PWIZ-125]
acceptance_criteria:
  - "Every feature whose work the plan splits across more than one unit of work has exactly one journey with an id, the four PWIZ-113 parts, the units it crosses and the requirements they deliver, and every unit and requirement it names exists in the plan."
  - "A feature built in one unit of work, which compilation does not split, has no separate journey, however many requirements it has; a feature that compilation splits across more than one compiled unit gets a journey before those units are built; and a feature whose units compilation merges into one keeps its journey as an accepted check of that unit, with its assertions unchanged."
  - "A journey's check is accepted with the feature's other checks after any driver unit it needs and before any unit it crosses is built, follows PWIZ-124's sequence for new or unchanged behaviour, and, while it crosses more than one compiled unit, is part of no single unit's own completion; a journey that compilation merged into one unit is part of that unit's completion and needs no separate replay."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A2 and A6; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "journey"
negative_constraints:
  - Do not write more than one journey for a feature, and do not write one for a feature built in one unit of work.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043

### PWIZ-115 - Technical Questions Stay Off The User's Cards, And A Small Trial Settles A Plan-Shaping Unknown

```yaml
plan_unit_id: PWIZ-115
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The planning run settles technical choices without asking the user to make them. This covers how to build the work,
  which library, pattern or test to use, the layout in PWIZ-118 and any silencing switch in PWIZ-119. As PWIZ-004 and
  PWIZ-012 require, the planning run uses evidence, research, a trial or a safe default with a recorded assumption. A
  risky choice (PWIZ-012) follows the existing card policy in PWIZ-004, PWIZ-006 and PWIZ-012's
  requires_user_risk_acceptance. The card puts the choice to the user as a plain
  decision even if it also has a technical side.

  A technical unknown shapes the plan if its answer would change which requirements or units exist, their order, a
  data shape or the surface a check uses. The topic's planning agent uses the smallest throwaway trial that can answer
  it without arguing the point or asking the user. The trial runs in a scratch workspace the planning run owns outside
  the user's project. It follows the project's command and network permission policy, uses the models the planning run
  already uses and starts no additional agent. The default limit is 10 minutes of machine time. The trial never writes
  to the user's project, uses the user's credentials or accounts, spends money or causes an effect outside its
  workspace. If a trial would need any of these, the trial does not run. The unknown follows the card policy above or
  becomes a typed blocker.

  Beside the choice, the plan records what ran, where it ran, what came out and which choice the trial settled. This
  record is planning evidence. Once the result is recorded, the trial's code is deleted. It never becomes product
  code, a unit's surface or a reused test. If an unknown would leave the plan's shape the same, choose what is easiest
  to undo and record it as safe_default_with_assumption. If a trial cannot answer within its budget, the plan does not
  freeze the units the unknown shapes on a guess. It chooses a design that works under either answer, records the
  unknown with that choice and gives it a PWIZ-012 class of defer_to_plan_compile or defer_to_worknode_system. A
  deferral never leaves an incomplete item in the plan; the only incomplete item PWIZ-012 permits is a
  user_approved_incomplete_item. If no choice can be made, record a typed infrastructure blocker. The unknown never
  becomes a question for the user.

  The Testing topic of PWIZ-009 follows this rule. The project's existing commands, frameworks and environments come
  from the project-context snapshot (PWIZ-008), Test Capability Discovery, a trial or a recorded assumption, and never
  from a question to the user. The topic asks the user only for what only the user can give or decide, such as a
  credential, an account or a service the user runs, an exclusion, or a manual check the user requires, under the card
  policy above. A fact that none of these sources can supply becomes a typed blocker.
gui_related: false
gui_classification_reason: Trials run in the background as planning evidence; the user sees only existing plain decision cards.
depends_on: [DL-2615, PWIZ-004, PWIZ-006, PWIZ-008, PWIZ-012]
unblocks: [PWIZ-116, PWIZ-118, PWIZ-119]
acceptance_criteria:
  - "No card the user sees asks a technical choice; a risky choice (PWIZ-012) reaches the user as a plain decision under the existing card policy."
  - "How somebody gets in again after a forgotten password touches security: the user is asked. Which library sends the mail is not asked. Wrong: the way back in is settled silently, because it looks technical."
  - "For a technical unknown that changes the plan's shape, the plan records either the trial that settled it (what ran, in a planning-owned scratch workspace outside the user's project and within its budget, what came out and the choice it settled) or, when no admissible trial could answer it, its disposition: a design that works under either answer, recorded with a PWIZ-012 deferral class, or a typed blocker; no unit the unknown shapes is frozen on a guess."
  - "No trial is planned that would write to the user's project, use the user's credentials or accounts, spend money or cause an outside effect, and no trial's code appears in any unit's surfaces."
  - "An unknown that does not change the plan's shape is recorded as safe_default_with_assumption, never as a user question, and no deferral leaves an incomplete item other than a user_approved_incomplete_item."
  - "The Testing topic takes existing commands, frameworks and environments from discovery, a trial or an assumption, and asks the user only for what only the user can give or decide."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Permissions_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 7; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "throwaway trial"
  - "safe_default_with_assumption"
negative_constraints:
  - Do not ask the user a technical question, and do not turn an unanswered technical unknown into one.
  - Do not let a trial write to the user's project, keep its code, or start an additional agent.
  - Do not run a trial for an unknown that would not change the plan's shape.
owner_hints: [Plans/Planning_Wizard.md, Plans/Permissions_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-012

### PWIZ-116 - Exploratory Output Never Becomes An Accepted Requirement By Itself

```yaml
plan_unit_id: PWIZ-116
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The output of an exploratory pass is planning evidence. It cannot by itself become an accepted requirement. This
  includes Wonderer's leads, Grill Me's widened questions, Back Seat Driver's advisory notes, excerpts from research
  and scouts, and anything a trial under PWIZ-115 notices beyond the question it answered. SCA-001 to SCA-025 own when
  Scout starts, what it may read and what it returns.

  A requirement, acceptance item or scope item can enter the plan only from a source named by PWIZ-012. The allowed
  sources are the Approved PRD Pack, a user planning answer, an accepted Planning Amendment, a repository fact, a
  reference artifact, an explicit system policy and a recorded assumption. A lead that adds to or widens what the
  product does is a choice about product direction. The controller either records that the lead was not taken or puts
  it to the user as a plain decision through the PWIZ-005 rules for routing material decisions. The lead becomes a
  requirement only on the user's answer. If a lead changes only how an existing requirement is met, the planning run
  settles it as a technical choice under PWIZ-115. It adds no requirement.

  The PWIZ-006 Auditor and the Final Plan Pack audit treat a requirement supported only by exploratory output as an
  unsupported claim under PWIZ-012. To repair it, remove the requirement or route it to the user. The lead alone can
  never keep the requirement in the plan.
gui_related: false
gui_classification_reason: Leads reach the user only through the existing plain decision cards and the start-flow options already specified.
depends_on: [DL-2615, PWIZ-005, PWIZ-006, PWIZ-012, PWIZ-115]
unblocks: []
acceptance_criteria:
  - "A requirement, acceptance item or scope item whose only source lineage is exploratory output fails the PWIZ-006 audit as an unsupported claim and is removed or routed to the user."
  - "A lead that adds or widens product behaviour becomes a requirement only on a recorded user answer; otherwise it is recorded as not taken."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "unsupported claim"
negative_constraints:
  - Do not promote an exploratory lead to a requirement, acceptance item or scope item without a source PWIZ-012 names.
  - Do not ask the user about a lead that changes only how an existing requirement is met.
owner_hints: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-012

### PWIZ-117 - Screen Checks Wait For The Capability Probe, And Unreachable Stays Unreachable

```yaml
plan_unit_id: PWIZ-117
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Before the plan can promise a check through a screen surface, the capability probe for that surface must pass on the
  user's project. A screen surface can be a web page, desktop window, mobile app or device. The probe uses Test
  Capability Discovery and the Test Harness Probe under Plans/Automated_Testing_System.md#ATS-002.
  Plans/Automated_Testing_System.md owns the driver proof. For that proof, the driver starts a known build of the
  project on a throwaway profile with its own port and data and performs one real user action through the surface.

  The plan records one of three states for each surface its acceptance items need. A view the product keeps outside
  automation on purpose, such as a protected sign-in window under Plans/Automated_Testing_System.md#ATS-004, is not a
  missing driver. Its items are checked at the permitted handoff into that view and the return from it, as PWIZ-124
  says.

  Passed. The plan cites a current probe receipt under ATS-010 and a current record of the driver's one-time proof
  described under the next state, and may promise checks on the surface. An existing driver without such a record is
  not yet available, and its unit proves it. The Planning Wizard never starts a probe that would change the user's
  project. A surface that can be proven only by changing the project is not yet available.

  Not yet available. The project has no build or no driver for the surface yet, as in a new product, or the only way
  to prove its existing driver would change the user's project. The feature's first unit of work makes the driver, or
  proves the existing one, and has its own acceptance items. It holds nothing else. It waits for the setup unit of
  PWIZ-134 where the plan has one. When a new product has no build that starts, not even one from that setup unit, the
  driver unit also makes the smallest build the driver can start. That build shows nothing the user asked for, so no
  journey crosses the unit. The driver must start the exact build on a throwaway
  profile with its own port and data. It must refuse a wrong build, instance or account and say which is wrong. It
  must perform one real user action. It offers the operations the project needs, such as doing an action, capturing
  what is seen and reading state, and it reuses the project's own tools, adding only what is missing. It keeps what
  was seen where cleanup does not remove it, and it removes only what it started. The unit's own acceptance items
  prove the driver once, end to end: a fresh session given only one map entry does that flow through the driver; the
  evidence is still there after cleanup; a deliberately wrong target is refused; and, where the project can run two
  copies at once, two runs share no port, profile or data, and tearing one down leaves the other able to finish its
  action. Every other check on that surface depends on this unit and counts as accepted only after this unit has proved
  the driver. Plans/Plan_To_Node_Compilation.md#PNC-043 says which part of that acceptance comes before any unit is
  built.

  Unreachable. The plan records the reason, such as a missing simulator, display or configured back end, or a required
  tool the user declined to install, under Plans/Automated_Testing_System.md#ATS-007. The plan records each acceptance
  item that needs the surface as not run, with no planned passing evidence. When the work runs, the test capability
  blocker in ATS-004 keeps it blocked under ATS-027 unless the user approves a testing_policy_override under ATS-005
  that names exactly those items. With that approval, once the rest of the work is done, the affected work is marked
  completed_with_approved_verification_exception as ATS-005 requires, and those items are never passed. If the surface
  becomes reachable first, their checks run on the ordinary path and decide them. If the work is cancelled, it is
  reported as cancelled under ATS-027 and those items stay without passing evidence. A check on another surface, such
  as a command-line smoke test or a unit test, cannot satisfy an item that needs a screen surface.

  For every user feature the work touches, the plan names the feature-map entry the work adds or corrects and the
  driver command that entry needs. The entry says how a user reaches the flow, how the driver does it, what to expect
  and which problems are already known. The project's own map and driver files sit beside its checks. Naming those
  files in the plan allows them under the PWIZ-121 document rule. Only flows the work touches can add to the map.
  Plans/Automated_Testing_System.md owns the driver and the map runtime. The Planning Wizard only records the states,
  entries and dependencies.
gui_related: false
gui_classification_reason: Capability states and map entries appear in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-113]
unblocks: [PWIZ-123, PWIZ-124, PWIZ-125, PWIZ-128]
acceptance_criteria:
  - "Each surface an acceptance item needs is recorded as passed with a current probe receipt and a current record of the driver's one-time proof, not yet available with a driver unit that every other check on it depends on and is accepted after, or unreachable with its reason; a view kept outside automation on purpose is checked at its permitted handoff and return; the Planning Wizard starts no probe that would change the user's project."
  - "A driver unit's own acceptance items cover starting the exact build on a throwaway profile, refusing a wrong target, one real user action, a fresh session doing one flow from one map entry, evidence kept after cleanup, and, where the project can run two copies, two runs that share no port, profile or data."
  - "An acceptance item whose surface is unreachable is recorded as not run with no planned passing evidence; its work stays blocked, which is never a final state, until its surface becomes reachable and its check runs on the ordinary path, the work is cancelled and reported as cancelled, or, under an approved testing_policy_override naming the item, the rest of the work is done and the work is marked completed_with_approved_verification_exception under ATS-005; the not-run record is kept, the item is never passed under the exception or on cancellation, and after the surface becomes reachable only the item's own check result can show it working."
  - "A check through another surface never satisfies an item on a screen surface."
  - "The plan names the feature-map entry and driver command each touched feature adds or corrects, and names no map entry for an untouched flow."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A1; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 4; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "Test Harness Probe"
  - "testing_policy_override"
  - "completed_with_approved_verification_exception"
  - "not run"
negative_constraints:
  - Do not promise a check on a screen surface whose probe has not passed, except through a driver unit it depends on.
  - Do not count an unreachable surface's items as passed, and do not let a check on another surface stand in for them.
  - Do not build the driver or map runtime in the Planning Wizard.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043

### PWIZ-118 - Feature Folders And Walls, Only Where The Layout Applies

```yaml
plan_unit_id: PWIZ-118
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The layout applies only to a product with more than one feature and a part that must stay fast, such as a screen
  that draws or a worker that must answer quickly. A part must stay fast when the user's words or an acceptance item
  promise it, or when it goes on drawing or answering while other work runs. A page that only shows content and sends
  forms is no such part. The layout does not apply to a handful of scripts or a simple
  command-line tool. In those cases the plan records why it does not apply and plans no feature folders or walls. The
  planning run determines whether the layout applies from the project-context snapshot in PWIZ-008 and the plan's
  requirements. If the evidence cannot tell whether a named part must stay fast, the planning run asks only that plain
  product question. It never asks the user to choose the layout, as PWIZ-115 requires.

  Where the layout applies, the plan calls for each feature's code to live in one folder. The product registers
  features the way its own framework does. Only if the product has no such way does it discover features by reserved
  file names, and then a missing piece or a name used twice fails the build with a message. Adding a feature adds a
  folder without editing a shared list.

  The plan names the walls that protect the parts that must stay fast. For each piece of saved or shared state, it
  names the one writer that owns it. Every other part reads the state and sends requests to the owner. The plan names
  a shared place that holds only the types and contracts both sides of a wall use and imports from neither side. Both
  sides may import from that shared place, and an import into it from either side fails the build with a message
  naming the right owner. Nothing may be imported across a wall, directly or through another file, "not even types",
  and a crossing fails the build with a message naming where the thing belongs. Each wall's check ships with one
  example crossing that must fail and one legal neighbour that must pass, and the plan names both. Where the product
  says heavy work runs away from the part that draws, the plan names which actions must have their handlers run away
  from it. For each such action, one check drives the action and observes where its handler ran: a handler placed on
  the drawing part on purpose must fail it, and an allowed call across the wall must still pass. The plan calls for
  hot paths to be marked in their file names, with a check that bans there the slow things the language lets it catch,
  such as a blocking file read in a drawing path, and for strict compiler and type-checker settings. It applies the
  project's effective comment rule from PWIZ-121, with the comment check on unless the user turned the rule off for
  the project.

  Each unit of work names the place it owns: its feature folder where the layout applies, and otherwise the
  directories or files it changes or creates. Units that can be built side by side own no file in common (PWIZ-156). A unit that changes no project file, such as one that proves an existing
  driver under PWIZ-117, names the part of the project it verifies. Where the layout does not apply, the plan adds no
  folder for the layout's sake. A unit that needs something across a wall says so and names its legal way: the shared
  place, or a request at run time. A crossing is never an import, and the plan grants no exception to a wall. A new
  product's first unit sets up the layout and, unless the user turned the comment rule off, the comment check. In an
  existing product, the layout applies only to new features and features the work touches. Old code moves only in a
  unit of its own, planned when a failing example shows why. A folder alone proves nothing about speed. Measure any
  claim that something got faster as PWIZ-120 specifies. The gates for user projects in Plans/Progression_Gates.md own
  the checks that enforce the walls. The Planning Wizard records the layout those checks enforce.
gui_related: false
gui_classification_reason: The layout is planning output shown in the existing plan review; the only user question uses the existing plain decision cards.
depends_on: [DL-2615, PWIZ-008, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-122]
acceptance_criteria:
  - "A plan for a product without more than one feature and a part that must stay fast records that the layout does not apply, with its reason, and plans no feature folders or walls."
  - "Where the layout applies, the plan names each feature's folder and its registration, with a build failure and message for a missing piece or a name used twice where features are found by reserved file names, the walls and what they protect, one writer per piece of saved or shared state, the shared place, which holds only types and contracts and imports from neither side, the hot paths with a check banning the slow things the language lets it catch there, strict compiler and type-checker settings and the project's effective comment rule."
  - "Each wall in the plan names one crossing example that must fail and one legal neighbour that must pass, and each action whose handler must run away from the drawing part has a check that observes where its handler ran."
  - "A unit that needs something across a wall names its legal way, the shared place or a request at run time; no import across a wall and no exception to a wall is planned."
  - "In an existing product the layout covers only new and touched features, and old code moves only in a unit of its own with a failing example."
  - "Every unit of work names the place it owns: its feature folder where the layout applies, otherwise the directories or files it changes or creates, or, for a unit that changes no project file, the part of the project it verifies."
  - "The user is asked at most whether a named part must stay fast, and only when the evidence cannot tell; never about the layout."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A4; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 9; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "feature folder"
  - "not even types"
negative_constraints:
  - Do not plan feature folders or walls for a product the layout does not apply to.
  - Do not plan moving untouched old code into feature folders.
  - Do not ask the user a layout question.
  - Do not plan an import across a wall or grant an exception to one.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-008, ContractName:Plans/Planning_Wizard.md#PWIZ-115

### PWIZ-119 - The Frozen Plan Lists Every Required Silencing Switch, And Every Builder Change Is Audited Against It

```yaml
plan_unit_id: PWIZ-119
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A silencing switch is a line or setting that turns off or lowers a check, skips a test or marks a test as expected
  to fail. Examples are lint suppressions, type-checker ignores, allowances for compiler warnings, test skips and
  markers for expected failures. A formatter switch such as // prettier-ignore is not a silencing switch.

  Before Approve And Build, the plan lists every silencing switch it requires, so each is in the ApprovedPlanPack. For
  each switch, the list gives the line or setting, the check it silences, its unit of work, its file or path, the
  scope inside that file or path, and why the silenced rule is wrong at that place. A switch of any kind is admissible
  only where the rule it silences is faulty, pedantic or style-only at that place. The list freezes with the
  ApprovedPlanPack and changes only in a successor version of the plan. A plan that requires no switches records an
  empty list.

  Each unit names the switches listed for its places. Naming a switch in the plan admits nothing by itself. Before the
  build, the session that accepts checks under PWIZ-124, never the builder, approves a listed switch only when the
  rule it silences is faulty, pedantic or style-only at that place. It refuses a switch that hides a real fault, such
  as an unawaited save. The unit then changes before it is built: the refused switch leaves the unit through a
  successor version of the plan, and the code is fixed instead. The gate fails a change that carries a switch its unit
  does not name or that was not approved. During the build, a builder adds a switch only when it sees no other way and
  names the line, the check it silences and why. The same session must approve it by the same test, and the builder
  cannot approve it alone. On a refusal the line comes out and the code is fixed. An approved switch is recorded with
  the unit, with its check and place. It does not change the frozen list, and the feature's summary names it. The
  gates for user projects in Plans/Progression_Gates.md own that gate. The planning run never plans a switch to make a
  planned check pass.

  Before test receipts are accepted, a deterministic check, not a model, audits every change a builder makes against
  the frozen plan. A change fails the audit when it edits a protected test harness or test helper or any other file a
  check is judged by, weakens or skips an assertion, turns off an error check, or adds a silencing switch, unless the
  session that accepts checks under
  PWIZ-124, never its builder, approved it: before the build for a change the frozen plan named with the check it
  affects and its place, or during the build. A change the plan named but that session did not approve still fails. A
  change that alters what an accepted check proves goes through that acceptance again. The plan names the protected
  test harnesses and helpers: the files that the accepted checks of PWIZ-124 run through. The other files a check is
  judged by, such as a lint setting, a list of old faults or an expected picture, stand in no list of the plan:
  Plans/Progression_Gates.md#PG-063 pair 3 names them for every project. The gates for user projects
  in Plans/Progression_Gates.md own this audit (PG-062).

  For an existing project, the planning run records switches found during project discovery as existing and shows them
  in plan review. It does not remove them on a guess or count them as switches the plan requires.
gui_related: false
gui_classification_reason: The switch list is planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-010, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-123]
acceptance_criteria:
  - "Every silencing switch the plan requires is listed before Approve And Build with its line or setting, the check it silences, its unit, file or path and scope, and why the silenced rule is wrong at that place, and the list is frozen with the ApprovedPlanPack; a plan with none records an empty list."
  - "Each unit of work names the switches the list gives for its places; the plan states that naming a switch admits nothing by itself, that the session that accepts checks approves a listed switch before the build only when the silenced rule is faulty, pedantic or style-only at that place and refuses one that hides a real fault, that the gate fails a change carrying a switch its unit does not name or that was not approved, and that a switch asked for during the build is admitted only with that session's yes by the same test, never by its builder alone."
  - "The plan names the protected test harnesses and helpers and states that every builder change is audited before test receipts are accepted, failing on an edit to them or to any other file a check is judged by (PG-063 pair 3), a weakened or skipped assertion, a disabled error check or a silencing switch, unless the session that accepts checks approved it, before the build for a change the frozen plan named or during the build."
  - "A builder loosens a rule in the project's lint setting so that its own change passes. The plan names no such edit and the audit fails the change. Wrong: it passes because the setting is neither a test harness nor a test helper. The same edit passes with the yes of the session that accepts checks, and a change of ordinary code needs none."
  - "A formatter switch is not listed as a silencing switch, and switches already present in an existing project are recorded as existing and not counted as required by this plan."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A7; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4c, the bullet on switches; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "silencing switch"
negative_constraints:
  - Do not plan a silencing switch to make a planned check pass.
  - Do not let the switch list change after approval except through a successor plan version.
  - Do not remove switches already in an existing project on a guess.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-010

### PWIZ-120 - Test Depth Follows The Risk Sort And The Item's Claim, Never A Default

```yaml
plan_unit_id: PWIZ-120
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every acceptance item gets the check described by its four parts under PWIZ-113. Heavier testing applies only when a
  requirement's risk or an acceptance item's claim calls for it. The plan records, for every requirement, which kinds
  of heavier testing apply and what triggers each one. A requirement with no trigger gets none.

  A requirement that adds or changes a parser, or changes in any way the data the product saves or exchanges, gets
  property-based and fuzz checks with generated inputs. Such a change includes, for example, a new format, changed
  saved values, as in a migration, a change to how values are translated on the way in or out, and a change to which
  records an existing surface returns or accepts, such as a date filter whose end date becomes exclusive. The generated
  inputs run inside the item's one check, after its Action, from a recorded start value and within PWIZ-111's budget.
  The session that accepts checks refuses a check that needs them and has none. An item that
  promises a restyle or move "looks the same" gets an exact picture match. Freeze the viewport, theme, data, scale and
  fonts, and check the real consumers of the changed styles too.

  For a speed claim, first measure the unchanged build's own variation. Report a difference within that variation as
  inconclusive. Measure both builds in alternating runs on the same workload and count the work each finishes. Accept
  a comparison only when both builds completed equal work; a run that completed less is reported as such, never as
  faster. Report the measures that stayed the same too.

  A promise about order, concurrency or retries that the plan names as costly to get wrong, such as a retry that
  must never give two owners, gets the check that Plans/Automated_Testing_System.md#ATS-403 gives its kind: a
  deterministic replay for one known order, and a bounded model check for every order or for something that must
  always get finished. The plan records which kind the promise is and, for a model, its bounds, fairness and
  assumptions. Pair the model check or replay with a real counterexample test on the code. Show a retry check
  failing on a variant broken on purpose and committing once on the fix.

  A bug item needs proof on the same path before and after the fix. Show the symptom on the unfixed build with the
  failing input. Repeat that only if the symptom comes and goes or the first look was unclear. Add a failing
  regression test before making the fix and show the same input passing after the fix.

  PWIZ-111 sorts contracts by four risk properties and defines the referee cases. This unit adds no default depth to a
  requirement the sort and the claims leave alone. Visual and motion proof uses Puppet Master's native
  TestCaptureService with the producer that Plans/Automated_Testing_System.md#ATS-035 allows for the surface, such as
  BrowserRuntimeService for a web project (ATS-004) or a device producer for a mobile app. A user project's own
  external test suite may attach artifacts but never becomes a second Puppet Master browser owner. Visual and motion
  evidence pins the commit, target, raw media, action timing, cadence and derived frames. A wrong window, dropped
  frames or proof from a trace alone fails a visual claim.

  Plans/Automated_Testing_System.md owns the test strategy in ATS-003. It and
  Plans/Test_Capture_and_Motion_Evidence.md own the machinery. The Planning Wizard records the triggers and the kinds
  of testing they call for.
gui_related: false
gui_classification_reason: The test depth per requirement is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-009, PWIZ-111, PWIZ-113]
unblocks: [PWIZ-122, PWIZ-123]
acceptance_criteria:
  - "Each requirement records the heavier testing kinds that apply, each with its trigger, and a requirement with no trigger records none."
  - "Generated inputs are planned for a requirement that adds or changes a parser or changes in any way the data the product saves or exchanges, including which records an existing surface returns or accepts, not only its format, its saved values or its translation."
  - "A speed claim's plan measures the unchanged build's own variation first, alternates the builds with completed work counted on both, accepts a comparison only when both completed equal work, and reports unchanged measures; a bug item's plan shows the symptom with its failing input before the fix, adds a failing regression test first and reruns the same input after."
  - "A bounded model check or deterministic replay is planned only for a promise about order, concurrency or retries the plan names as costly to get wrong. A promise about every order gets a model with its bounds, fairness and assumptions, never one replay."
  - "Visual and motion proof names TestCaptureService with a producer ATS-035 allows for the surface."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A9; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 1; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "looks the same"
  - "BrowserRuntimeService"
  - "TestCaptureService"
negative_constraints:
  - Do not add heavier testing to a requirement that no risk property or claim calls for.
  - Do not plan a project-wide default test depth.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-035

### PWIZ-121 - No Comments And No Unasked Documents By Default, And Plans Kept In Puppet Master Storage

```yaml
plan_unit_id: PWIZ-121
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every project and every plan starts with two default rules for what Puppet Master builds. The plan gives both rules
  to every unit of work, so a builder who sees only its own unit still has them. Plans/Plan_To_Node_Compilation.md
  owns how a compiled unit carries the rules.

  Code Puppet Master writes for the user's project carries no comments except five kept kinds. The first is a legal or
  license header, kept whole; a one-line copyright notice counts as one. The second explains behaviour that is hard to
  see from the code and that an external dependency, platform, vendor or protocol forces on the project. Keep it only
  if the project cannot change that constraint and the comment includes an http or https link to a source outside the
  repository. Only the dependency's, platform's, vendor's or protocol's own page, an RFC, or an issue in someone
  else's tracker counts as outside. A link to a file of the repository, or to the project's own issues or pull
  requests, does not count, because a quirk tracked in the project's own tracker is the project's own code. The third
  is a formatter switch such as // prettier-ignore. A lint suppression is a silencing switch under PWIZ-119 and stays
  only when the silenced rule is faulty, pedantic or style-only there and it was approved as PWIZ-119 says. The fourth
  is a doc comment defining a public API contract. Keep it only inside the paths the project declares as its published
  API. The fifth links to an issue or RFC that explains a constraint the code cannot express. Keep it only with that
  outside link. Of a comment kept for its link, only the sentence that carries the link stays, so the constraint and
  its link are written as one sentence; a second sentence beside it is an ordinary comment. A surprise in the
  project's own code is never a kept kind: the code changes until it needs no comment. Drop a comment when it is
  unclear whether one of the kept kinds applies.

  These are not comments, so the rule leaves them in place: it keeps the first line that names the interpreter,
  switches for a linter, type checker, compiler or build, the marker on generated code, and a license header the
  license requires. It also leaves text the program prints, text inside strings, and settings and data files in place.
  A docstring counts as a comment unless the program prints it or it is one of the kept kinds. Third-party code and
  the output of a code generator are left alone. Put what a comment would have said into a name, a type, a test or a
  check. When the user asks for existing comments to be removed, an old comment about behaviour forced from outside
  stays only if its outside link can be added and the constraint and its link written as one sentence. Each rule a
  removed comment carried is listed and stays open until it becomes a name, a type, a test or a check. Such a cleanup
  is done only when a listing of the whole scope the user asked to clean shows nothing more to remove and no code file
  in that scope is left unchecked or skipped. A file the comment check cannot read is reported as not checked, never
  as clean.

  The second rule covers documents. Create a README, notes, a summary, a design, a changelog or any other document
  file in the user's project only when it is a feature-map entry or driver file the unit adds or corrects under
  PWIZ-117, or a document the user's request asks for as part of the product. Create that requested document. Each
  unit of work names every document it adds to the user's repository, and the plan names no other kind; a planner
  never adds a document on its own. The document check fails a change that adds a document its unit does not name.
  Puppet Master's own planning and run records, such as plan drafts, review reports and handoffs, are never named as
  product files.

  The comment rule is on by default. Jared's answer to option A on card WF14 lets the user loosen it for one project
  in either of two ways. They can declare paths for the project's published API, which allows doc comments on public
  functions only inside those paths. They can also turn the comment rule off for that project. The plan records the
  rule that applies to the project and any such paths the user declared. While the rule is on and no such paths are
  declared, no public API doc comment is kept. When the user turns the rule off for a project, its comment check does
  not run on that project. Plans/Settings_System.md owns the setting for the user's choice. The planning run reads it
  and never loosens the rule on its own. The gates for user projects in Plans/Progression_Gates.md own the comment and
  document checks on the code Puppet Master writes.

  Plans stay in Puppet Master's storage. PWIZ-010 and Plans/Project_Output_Artifacts.md, which owns the Project Plan
  Package, say how to keep the Topic Plan Drafts, the Final Plan Pack and the ApprovedPlanPack. A unit of work does
  not name a plan document as a product file. A plan document is committed into the user's code repository only if the
  user asks for it as part of the product, such as an exported plan they want in the repository.
gui_related: false
gui_classification_reason: The effective rules appear in the existing plan review; the loosening control belongs to Plans/Settings_System.md.
depends_on: [DL-2615, PWIZ-010, PWIZ-117, PWIZ-118, PWIZ-119]
unblocks: []
acceptance_criteria:
  - "Every plan records the effective comment rule (the default, public-function doc comments allowed inside declared published-API paths, or off) and the document rule, and the default for a project with no user choice is the full comment rule."
  - "Every unit of work names each document it adds to the user's repository; each named document is a feature-map entry or driver file under PWIZ-117 or a document the user's request asks for as part of the product, and no plan document is named as a product file unless the user asked for it as part of the product."
  - "Under the default rule a docstring the program does not print counts as a comment."
  - "The planning run never loosens the comment rule without the user's recorded setting."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/Project_Output_Artifacts.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A11 and Jared's decision on card WF14; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, sections 2, 4c and 4d rule 11; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "/mnt/Cursor/agent-reports/v1/writers/windows.workflow-talk/cards/windows.workflow-talk--WF14.json (withdrawn with Jared's answer); SHA-256 4f96a5ea8442fcab861406870e79e8319b43dfdb0efe69acb48c901d7eed0b7d"
preserved_exact_tokens:
  - "kept kinds"
  - "// prettier-ignore"
  - "published API"
  - "WF14"
negative_constraints:
  - Do not plan a comment outside the project's effective comment rule, and do not keep one when unsure whether a kept kind applies.
  - Do not create a document nobody asked for, and do not refuse one the user asks for.
  - Do not loosen the comment rule without the user's setting for that project.
  - Do not name a plan document as a product file unless the user asked for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/Project_Output_Artifacts.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-119

### PWIZ-122 - Heavy Practices Stay Off By Default

```yaml
plan_unit_id: PWIZ-122
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The planning run leaves heavy practices out by default and never adds any on its own. This covers a swarm of agents
  fuzzing a build, rival builds competing in an arena, and landing or merging because nobody objected within a set
  time. It also covers loading a large bundle of skills into the user's agents, requiring a formal proof or a full
  video pass for every small change, adding a bot, dashboard, watcher or store for running the work, using an
  integration branch per feature, and moving untouched old code into new folders.

  A small task gets a lean brief and the cheapest proof that matches its risk under PWIZ-120. If the user asks for one
  of the testing practices for named work, the plan records the user's choice and its cost. The plan never calls for
  landing work without an approval the project requires.
gui_related: false
gui_classification_reason: Planning default only; no new control or GUI state.
depends_on: [DL-2615, PWIZ-118, PWIZ-120]
unblocks: []
acceptance_criteria:
  - "A plan for a small task names none of the listed practices, including a new bot, dashboard, watcher or store for running the work and an integration branch per feature, unless the user asked for one for named work, which the plan records as the user's choice."
  - "No plan lands or merges work past an approval the project requires."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A13 and 'What was left out, and why'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 12, the research of 2026-12-02; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "cheapest proof"
negative_constraints:
  - Do not add a listed heavy practice to a plan unless the user asked for it for named work.
  - Do not plan landing or merging past a required approval.
owner_hints: [Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-120

### PWIZ-123 - The Plan Says How The Project Will Be Checked, In Six Testing Stages

```yaml
plan_unit_id: PWIZ-123
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every plan the Planning Wizard writes includes a verification section from its first draft. It says what the user's
  project will be checked against and how, in six testing stages. Each stage names the records it uses and the owner
  document for the machinery that runs it.

  Stage 1 covers the driver and the feature map. It uses the capability states, driver unit and map entries from
  PWIZ-117. Plans/Automated_Testing_System.md owns the machinery for this stage. The stage applies whenever an
  acceptance item needs a surface the project must drive.

  Stage 2 covers the independent replay. It uses the journey replay in PWIZ-125 and runs under the gates for user
  projects in Plans/Progression_Gates.md. It applies whenever a feature's work ends up in more than one compiled unit
  of work, whether the plan or compilation split it, and so has a journey under PWIZ-114 that no single unit's
  completion includes. A feature whose units compilation merges into one keeps its journey as a check of that unit,
  and Stage 2 does not apply to it.

  Stage 3 keeps people from weakening the tests. It uses the frozen list of every silencing switch and the audit of
  every builder change under PWIZ-119, and the protection for accepted checks under PWIZ-124. The gates for user
  projects in Plans/Progression_Gates.md own this stage. It always applies.

  Stage 4 requires blocking findings to carry evidence under PWIZ-126. This stage is for the Auditor defined in
  Plans/Models_System.md and the gates for user projects in Plans/Progression_Gates.md. It always applies.

  Stage 5 adds heavier testing according to risk. It uses the triggers and kinds of testing in PWIZ-120, with
  machinery owned by Plans/Automated_Testing_System.md and Plans/Test_Capture_and_Motion_Evidence.md. It applies only
  where PWIZ-120 records a trigger.

  Stage 6 covers proof before and after bug fixes. It uses the bug items from PWIZ-113 and PWIZ-120 under the loop in
  PWIZ-124. Plans/Automated_Testing_System.md and Plans/Executor_Protocol.md own the machinery. This stage applies
  only to bug items.

  The verification section says whether each stage applies to the plan and gives the reason either way. The loop for
  each unit, with one accepted check per item under PWIZ-124, and honest results under PWIZ-128 always apply. The
  section gets its content from the plan's records and the project-context snapshot in PWIZ-008. It asks the user
  nothing. The ApprovedPlanPack carries it with the plan's testing requirements under PWIZ-010. The user sees it in
  the Testing topic under PWIZ-009.
gui_related: false
gui_classification_reason: The verification section is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-010, PWIZ-117, PWIZ-119, PWIZ-120]
unblocks: [PWIZ-124, PWIZ-125, PWIZ-126, PWIZ-127, PWIZ-128]
acceptance_criteria:
  - "Every plan has a verification section with all six stages, each naming the plan records it uses, its owner document, and whether it applies with the reason."
  - "Stages 3 and 4 always apply; Stage 1 applies exactly where an acceptance item needs a driven surface, Stage 2 exactly where a feature's journey crosses more than one compiled unit, Stage 5 exactly where a PWIZ-120 trigger is recorded and Stage 6 exactly for bug items."
  - "Building the section asks the user nothing."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Progression_Gates.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Models_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A, 'The six testing stages'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "verification section"
  - "six testing stages"
negative_constraints:
  - Do not leave a stage out of the verification section; a stage that does not apply says so with its reason.
  - Do not ask the user anything to build the verification section.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-009, ContractName:Plans/Planning_Wizard.md#PWIZ-010

### PWIZ-124 - One Check Per Item, Accepted Before The Build: Fail First, Build, Pass, Then The Second Look

```yaml
plan_unit_id: PWIZ-124
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan states the loop every unit of work follows and the rules for accepting every check. Each acceptance item
  records whether it covers behaviour that changes or behaviour that must stay the same.

  Each acceptance item, including a journey under PWIZ-114, has exactly one check. The check carries the item's ID.
  For behaviour that changes, write the item's check first from the requirement and use the product's real surface.
  The check must fail on the unchanged build for the right reason. On a surface that is new to the project, the driver
  unit of PWIZ-117 comes first and proves the driver with its own acceptance items. Every other check on that surface
  first shows that the driver reaches the intended target, so that it fails because the behaviour is missing, not
  because nothing starts. For behaviour that must stay the same, the check must first pass on the unchanged build and
  must be shown to fail on a copy broken on purpose. Then build the change, run the same check again and verify both
  Result and Second look.

  The plan divides the work into units small enough that each can be checked on its own. For each acceptance item, the
  plan records what its check needs: the check's id, taken from the item's id, so that two items keep separate proof
  even when their observed values match; the real surface named by the item's Action, never unit tests alone; the
  inputs; the expected result, from the item's Result and Second look; and the evidence the check must leave.
  Plans/Plan_To_Node_Compilation.md binds these records into compiled units of work, with the command that runs each
  check, the one driver entry each unit needs and the place each unit owns under PWIZ-118.

  A session that did not write the check must accept it before the build. To accept it, confirm that it performs the
  item's Action through the real surface and takes its Second look. The expected result must come from the item's
  Result and Second look without reading the code or using an observed outcome. The check must be able to fail when
  the behaviour is wrong. Having no check is better than having one that cannot fail. The plan gives these rules with
  the acceptance items, so whoever writes a check writes it to pass them. Each check is accepted before the unit it
  proves is built. This includes the driver unit's own checks under PWIZ-117, which prove the driver inside that unit.
  On a surface that needs a driver unit, the acceptance of the other units' checks that use the driver, including a
  journey, is complete after the driver unit has proved it. The recording recipe for screen work and any journey
  checks are
  accepted with the other checks. Before the build, the same session also approves or refuses each silencing switch
  the plan lists, under PWIZ-119. Once a check is accepted, a builder cannot edit, replace or weaken it alone. A
  replacement, or any change that alters what an accepted check proves, including a change to a harness or helper it
  runs through, goes through the same acceptance. Plans/Plan_To_Node_Compilation.md#PNC-043 says who writes the checks,
  when each part of the acceptance happens and how a refusal travels back. Plans/Plan_To_Node_Compilation.md#PNC-044
  says what a
  builder sees of a check: what it looks for and how it ended, never its source.

  Use the real surface for the product. For a screen, use its real controls. For a back end, use its public API. Where
  the item promises saved state, cause that state through the product's real surface, such as a write through the API
  or an event the service records by itself, and read the saved state back through the API. Where the product offers
  no way to read that state, show it through an outcome its users can observe that only the saved state explains, such
  as a job delivered again that sends no second email while a new job still sends one. Do either after a restart where
  the item promises that the state survives one. Where it promises a result that is not saved, such as a conversion,
  check that result through the API. For a command-line tool, check its exit status, output and effects on files. For
  a library, use the contract its consumers use. A check that only looks inside the code or uses a stand-in for the
  thing under test never counts for an item a user can see. When the project has no way yet to perform the action,
  build the driver first under PWIZ-117. A stand-in never substitutes for the driver.

  Mark a unit of work as screen work if it has an acceptance item seen on a screen. Give it a recording recipe written
  before the build. The recipe first confirms that it is on the intended build and a throwaway profile. In one capture
  it performs Action, asserts in code that Result was reached and Second look holds, and films every affected view and
  state at 60 fps, the motion cadence that Plans/Test_Capture_and_Motion_Evidence.md requests. It makes frame sheets
  that show every frame of the film, with none picked out or dropped, and names the film, sheets and assertion results
  together. A fresh session that did not build the unit makes the capture and follows the accepted recipe without
  editing it. A view the product keeps outside automation on purpose, such as a protected sign-in window under
  Plans/Automated_Testing_System.md#ATS-004, is never driven or filmed. The recipe films the handoff into it and the
  return from it, and the check proves only that permitted boundary, as Plans/Plan_To_Node_Compilation.md#PNC-038
  binds for an action only a person may take. Refuse a recipe that only films or lacks either the build and profile
  confirmation or the assertions in code. Screen evidence counts only if the film, every frame sheet and the passing
  assertions come from that single capture at the candidate commit and its effective cadence is confirmed at 60 fps.
  When the target cannot film at that rate, the item follows the missing-capability decision of PWIZ-117 instead of
  counting a slower film.

  Plans/Automated_Testing_System.md owns the test oracle policy and test binding. It,
  Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md and the gates for user projects in
  Plans/Progression_Gates.md own the machinery. Plans/Plan_To_Node_Compilation.md owns how a compiled unit binds its
  checks. The Planning Wizard records each item's kind, its one check, the recording recipes and the rules above.
gui_related: false
gui_classification_reason: The loop, each item's kind, its check and its recording recipe are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: [PWIZ-128]
acceptance_criteria:
  - "Every acceptance item records whether its behaviour changes or must stay the same and has exactly one check, which carries the item's id."
  - "For each acceptance item the plan records the check's id from the item's id, the surface the item's Action names, the inputs, the expected result from its Result and Second look, and the evidence the check must leave."
  - "The plan states that a changes item's check fails first on the unchanged build for the right reason, that on a new surface the driver unit comes first and every other check first shows the driver reaches the target, and that a stays-the-same item's check passes on the unchanged build and fails on a copy broken on purpose, before the change is built and both Result and Second look are verified."
  - "The plan states the rules a check is accepted by before the unit it proves is built, by a session that did not write it: the Action through the real surface, an expected result stated from the Result and Second look without reading the code, the Second look taken, and the ability to fail; a driver unit's own checks are accepted before that unit is built, and checks of other units that use its driver, including a journey, after that unit has proved it; recording recipes and journey checks are accepted with the others; the same session approves or refuses each listed silencing switch before the build; and a replacement or any change to what an accepted check proves goes through the same acceptance."
  - "Every unit with an item seen on a screen carries a recording recipe written before the build that confirms the build and a throwaway profile, then in one capture does the Action, asserts the Result and Second look in code, films every affected view and state at 60 fps, and makes frame sheets of every frame; a view kept outside automation on purpose, such as a protected sign-in window, is never driven or filmed, and its handoff and return are filmed instead; a fresh session that did not build the unit runs the recipe unchanged, and a recipe that only films is refused."
  - "No item a user can see is planned with a check that only looks inside the code or uses a stand-in for the thing under test."
  - "A back-end item that promises saved state is checked by causing that state through the product's real surface, such as a write through the public API or an event the service records by itself, and reading the saved state back through the API, or, where the product offers no way to read that state, through an outcome its users can observe that only the saved state explains, after a restart where the item promises that it survives one; one that promises a result the product does not save is checked through that API."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A5; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rules 2, 3 and 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "/mnt/Cursor/share/t3-code/2026-12-02-build-practices-research/wording-2-cards.md, cards/plan-form.md, cards/check-rules.md, cards/layout.md and cards/acceptor.md; SHA-256 2d6f2ddd00c61b7665c455954168c3aa2b29f4d7e43d4397a17d08b82c603ae1"
preserved_exact_tokens:
  - "copy broken on purpose"
  - "recording recipe"
  - "throwaway profile"
negative_constraints:
  - Do not plan a check for an item a user can see that only looks inside the code or uses a stand-in.
  - Do not plan a changes item's check that is not shown failing first, or a stays-the-same item's check that is not shown failing on a broken copy.
  - Do not plan more than one check for an acceptance item, or a check that does not carry its item's id.
  - Do not accept a recording recipe that only films.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-044

### PWIZ-125 - Someone Else Replays The Journey Before The Feature Is Done

```yaml
plan_unit_id: PWIZ-125
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan requires an independent replay before any feature whose journey under PWIZ-114 crosses more than one
  compiled unit of work is marked done. A journey that compilation merged into one compiled unit is an ordinary check
  of that unit and needs no separate replay. A fresh agent session that built none of the feature's units replays its
  journey on the exact joined build under final review, identified by its commit, or by the fixed identity PWIZ-128
  gives a project that is not under Git. The replay runs before the final review's reviewers read, and it runs again
  after any later change to that build, such as a fix. The replay covers the roles, failure paths, retries and timing
  the plan names for that feature. If the plan names none of those, the replay covers the journey's own Action, Result
  and Second look. The builders' own checks and passing unit checks alone cannot satisfy the replay requirement.

  If only one model is available, a fresh session of that model replays the journey after the builders finish. The
  feature's summary says that the verifier used the same model. When a capability the replay needs is truly
  unavailable, follow Puppet Master's existing decision for that case in PWIZ-117,
  Plans/Automated_Testing_System.md#ATS-004 and #ATS-005. A replay that could not run cannot show the feature is done.

  The plan lists what the replay covers for each feature. The replay runs under the gates for user projects in
  Plans/Progression_Gates.md, with the verifier and Auditor roles defined in Plans/Models_System.md. The Planning
  Wizard records only what the replay covers and what it takes for the feature to be done.
gui_related: false
gui_classification_reason: The done condition and what the replay covers are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every feature whose journey crosses more than one compiled unit has a done condition that requires a replay of the journey, by a fresh session that built none of its units, on the exact joined build under final review, before that review's reviewers read, and again after any later change to that build, covering the roles, failure paths, retries and timing the plan names, or the journey's own parts when none are named; a journey that compilation merged into one unit needs no separate replay."
  - "With one model available the plan allows a fresh session of that model after the builders finish and requires the summary to say so; a replay that could not run never makes the feature done."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md, Plans/Models_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A6; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "independent replay"
  - "joined build"
negative_constraints:
  - Do not let the builders' own checks or green unit checks alone make a feature whose journey crosses more than one compiled unit done.
  - Do not report a feature done on a replay that could not run.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md, Plans/Models_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005

### PWIZ-126 - A Blocking Finding Carries Its Evidence

```yaml
plan_unit_id: PWIZ-126
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A finding can block only if it carries one of three kinds of evidence. A run gives the steps or command, the input,
  what happened and what should have happened. A film frame from the reviewed commit gives its frame number and frame
  sheet. The lines of the change are enough when a check was silenced or weakened, when a written rule was broken, or
  when causing the harm on purpose would be unsafe.

  Whoever judges findings decides whether the evidence shows the consequence. A command whose output shows nothing
  about the fault is not evidence. A blocking claim without evidence never starts a repair round. Findings about
  style, naming or structure and unproven what-ifs are listed once and never block. A fault older than the commit the
  work started from, that no acceptance item and no journey needs, is listed once, does not block and starts no work
  by itself. A failed acceptance item or journey stays open whatever its cause, old code included.

  The plan records this rule for the build. The Auditor's blocking findings on the user's project follow the three
  kinds of evidence under the Auditor role in Plans/Models_System.md. The gates for user projects in
  Plans/Progression_Gates.md own the check that the evidence is present.

  The Planning Wizard's audits follow the same rule under PWIZ-006, PWIZ-110, PWIZ-111 and the bounded review of
  PWIZ-028. A blocking finding on plan text concerns a broken written rule. It quotes the plan words at issue and
  gives the case that goes wrong. A technical doubt names the trial that would settle it under PWIZ-115. A finding
  made by code gives its check's output as the evidence from a run. A finding without its evidence is recorded as an
  open question under PWIZ-028 and does not block.
gui_related: false
gui_classification_reason: Findings reach the user only through the existing plan review and plain decision cards.
depends_on: [DL-2615, PWIZ-006, PWIZ-028, PWIZ-110, PWIZ-111, PWIZ-115, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every blocking finding, in the Planning Wizard's audits and in the build rule the plan records, carries a run, a film frame at the reviewed commit, or the lines of the change; one without evidence does not start a repair round and is recorded as an open question."
  - "A blocking finding on plan text quotes the plan words and gives the case that goes wrong, and a technical doubt names the trial that would settle it."
  - "Style, naming, structure and unproven what-ifs are listed once and never block, and an old fault that no acceptance item and no journey needs is listed once and does not block, while a failed item or journey stays open whatever its cause."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A8; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 5; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "film frame"
  - "lines of the change"
negative_constraints:
  - Do not start a repair round from a blocking claim without evidence.
  - Do not let style, naming, structure or an unproven what-if block.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-006, ContractName:Plans/Planning_Wizard.md#PWIZ-028

### PWIZ-127 - A Repeated Mistake Climbs To A Stronger Guard

```yaml
plan_unit_id: PWIZ-127
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says how to handle mistakes that recur during the build. The Planning Wizard asks the user nothing and sets
  nothing for this rule.

  When the same mistake occurs across attempts, use the first safeguard in this order that can enforce the fix.
  Removing the wrong path comes first, followed by using a type. A build or gate check comes next, then a test. A
  written rule such as a line in AGENTS.md comes last. Show each new safeguard failing on the actual earlier mistake
  and passing on a legal neighbour. Delete the line of the written rule it replaces. After a milestone, a cleanup pass
  brings the duplicate patterns the work created back to one path.

  Plans/Executor_Protocol.md owns the machinery for recognising repeated failure signatures.
  Plans/agent-rules-context.md owns the machinery for promoting learnings.
gui_related: false
gui_classification_reason: Plan statement only; no question, setting or GUI state.
depends_on: [DL-2615, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "The plan states the guard order for a repeated mistake, that each new guard fails on the real earlier mistake and passes on a legal neighbour, and that the replaced rule line is deleted."
  - "The Planning Wizard asks no question and sets no setting for this unit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md, Plans/agent-rules-context.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 10; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "legal neighbour"
negative_constraints:
  - Do not add a written rule where a removed path, a type, a check or a test can hold the fix.
  - Do not ask the user about this unit or add a setting for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md, Plans/agent-rules-context.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Executor_Protocol.md#EP-102

### PWIZ-128 - Honest Results

```yaml
plan_unit_id: PWIZ-128
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says how to report results. The Planning Wizard asks the user nothing and sets nothing for this rule.
  Skipped never counts as passed. Failed, cancelled and inconclusive stay separate. Blocked is never a final state.
  Keep the raw evidence and anything made from it, such as frame sheets, and tie both to the exact commit. A project
  that is not under Git may stay that way (Plans/FileSafe.md#F2-190). For such a project, every commit these
  build-practice units name means a fixed identity of the exact source and build that were tested, such as their
  hashes. Classify drift in the test harness or its selectors separately from bugs in the product. Give the user one
  plain summary of what was done and what came out.

  Report an acceptance item as shown working only from the result of the check with its ID under PWIZ-124, run at the
  reported commit. State what was done, what was seen and where the proof is kept. The plan's expected text and a
  gate's overall pass cannot show that an item worked. An item whose check did not run is not shown, and a feature
  with such an item is not done. Two items whose checks pass with the same observed value are each shown working from
  their own check; a matching value never merges them. If an item is taken out after approval, list it with the user
  decision or accepted Planning Amendment that removed it and count it as skipped. For a unit with several items,
  judge each item on its own evidence. A spot check never closes a batch.

  A check recorded in the plan as not run under PWIZ-117 is reported as not run, and it never counts as passed. The
  check's own outcome and the work's current state are reported separately. Work that waits only on a check that
  cannot run is reported as blocked. An approved testing_policy_override that names the item does not complete the
  work by itself. Once the rest of the work is done, its other checks have run and its acceptance dispositions are
  recorded, the affected work is marked completed_with_approved_verification_exception, as
  Plans/Automated_Testing_System.md#ATS-005 requires. The item is then not shown working, its check keeps its own
  outcome, such as not run, and the feature's summary lists it. If the surface becomes reachable first, the check runs
  on the ordinary path and its own result decides the item. If the work is cancelled, it is reported as cancelled and
  the item as not shown working. A Goal-bound Workflow reports its own exception decision under
  Plans/Executor_Protocol.md#EP-1120. The verification section under PWIZ-123 uses these terms for results.

  Plans/Automated_Testing_System.md (ATS-005, ATS-026 and ATS-027), Plans/Executor_Protocol.md (EP-012, EP-101 and
  EP-1120), Plans/Test_Capture_and_Motion_Evidence.md and the gates for user projects in Plans/Progression_Gates.md
  own these rules.
gui_related: false
gui_classification_reason: Plan statement only; no question, setting or GUI state.
depends_on: [DL-2615, PWIZ-117, PWIZ-123, PWIZ-124]
unblocks: []
acceptance_criteria:
  - "The plan states that skipped never counts as passed, that failed, cancelled and inconclusive stay separate, that blocked is never final, that raw and derived evidence are kept and tied to the exact commit, or for a project not under Git to a fixed identity of the tested source and build, and that harness or selector drift is classified apart from product bugs."
  - "Each acceptance item is reported shown working only from its own check's result at the reported commit, an item whose check did not run is not shown, and a feature with such an item is not done."
  - "A check recorded as not run is reported as not run and never as passed, and the work's state is reported apart from it; work waiting only on that check is blocked; an approved testing_policy_override alone does not complete it; the affected work is marked completed_with_approved_verification_exception under ATS-005 only once the rest of the work is done; a check whose surface becomes reachable runs on the ordinary path; cancelled work is reported as cancelled with the item not shown working; the Planning Wizard asks no question and sets no setting for this unit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A12; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "Skipped never counts as passed"
negative_constraints:
  - Do not report a skipped or not-run check as passed.
  - Do not ask the user about this unit or add a setting for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Executor_Protocol.md#EP-012, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/FileSafe.md#F2-190
