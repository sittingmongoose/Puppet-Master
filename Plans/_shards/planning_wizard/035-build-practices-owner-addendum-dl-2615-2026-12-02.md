# Shard 035: Build practices owner addendum (DL-2615, 2026-12-02)

Source: `Plans/Planning_Wizard.md`

Source lines: L5263-L6187

Source SHA256: `96eff022ffdbfb610918a4ce90a726e5a49bff5bb42f1c75658b9563353cc091`

---

## Build practices owner addendum (DL-2615, 2026-12-02)

Jared asked on 2026-12-02 that the build practices from that day's research be used by Puppet Master "for users out of the box", that "All of these changes will also need to be baked in the planning wizard flow", and then that the planning flow carry the verification practices as well: "Most of it gets used from the start." Plans/Decision_Log.md#DL-2615 records his words. The units below are the Planning Wizard's part of all of them, items A1 to A13 of the build-practices handoff and its six testing stages: what the wizard asks, what it records in the plan, and what it sets by default for the software Puppet Master builds for a user. PWIZ-123 is the plan's verification section, which says from the first draft what the user's project will be checked against and how. The machinery that runs the checks belongs to the owner documents each unit names. These units apply to plans the Planning Wizard writes. They do not rewrite this repository's own Plans, and they create no WorkNodes, NodeSeeds, executable queues or implementation files.

### PWIZ-113 - The User's Words, The Restated Goal, And Acceptance Items Through The Real Surface

```yaml
plan_unit_id: PWIZ-113
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The PlanningRun keeps the user's request in the user's exact words. The text of each request message, imported
  document or handoff seed is stored unchanged with its source identity and SHA-256, and planning records point to
  that text instead of replacing it with a paraphrase. The preserved text is exactly what the user gave, so the same
  text given by chat and given by import yields the same preserved text and the same hash; only the source identity
  differs. Under the user's words the plan opens with
  one or two plain lines that state what the planning run takes the goal to be and how the user will know it is done.
  They are visible from the plan's first topic onward, they ask the user nothing, and they need no acknowledgment. A
  correction the user makes to them is a user planning answer under PWIZ-004 and PWIZ-005.

  Each acceptance criterion in a plan the Planning Wizard writes is an acceptance item with a stable id and four
  labelled parts. Action: what a user does, through the product's real surface; where the work has no screen, the
  command, call or file a user of it uses. Result: what is seen when it works, and how a broken build differs.
  Second look: a reading that only the promised behaviour can satisfy, such as reading the value again after closing
  and reopening the product, in a fresh session or profile, or through another surface, so that a build that keeps the
  value only in a cache, or shows a success message with no saved record behind it, fails. Still works: what must
  keep working beside it. A bug item's Action is the steps of the report, and its Result says what is seen once it is
  fixed and names the symptom its check shows on the unfixed build. An item with nothing a user can see, such as a refactor, says so under Action; its
  Result is the behaviour that must stay the same, and its Second look reads that behaviour a second way. An item
  that claims speed names its workload and its measure under Result, and PWIZ-120 states how it is measured.

  An acceptance item that lacks its Action, Result or Second look is a requirement without acceptance criteria for
  PWIZ-110. The topic's planning agent writes the missing part from the requirement's text and evidence; only a part
  whose expected result is a product-policy choice with no safe inference reaches the user, as a plain decision. A
  missing Still works line is a non-blocking note from the PWIZ-006 Auditor, never a blocker. Where PWIZ-111 tests an
  item as a behavioural acceptance criterion, its Action is the input and its Result with its Second look is the
  observable outcome with its state and effect assertions; an item that claims speed or a visual match keeps its
  ATS-003 oracle, as PWIZ-111 states for criteria without an input and an outcome. A requirement whose criteria the user deferred under PWIZ-112 gets its
  four-part items when Plans/Plan_To_Node_Compilation.md#PNC-039 writes them.
gui_related: false
gui_classification_reason: The restated goal and the acceptance items appear in the existing plan preview and plan review; no new control or GUI state.
depends_on: [DL-2615, PWIZ-001, PWIZ-004, PWIZ-005, PWIZ-006, PWIZ-110, PWIZ-111, PWIZ-112]
unblocks: [PWIZ-114, PWIZ-117, PWIZ-120, PWIZ-124]
acceptance_criteria:
  - "Each request message, imported document and handoff seed is stored unchanged with its source identity and SHA-256, and the same text given by chat and by import has equal preserved text and hash, differing only in source identity."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2 and 'For the planning wizard flow'; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rules 1 and 8; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-112

### PWIZ-114 - One Journey Across The Requirements Of A Feature

```yaml
plan_unit_id: PWIZ-114
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  For each user feature, meaning a capability the user's words or the Approved PRD Pack name, that the plan delivers
  through more than one requirement, the plan carries one journey: the main thing a user does that needs those
  requirements working together. The journey is an acceptance item with its own id and the four PWIZ-113 parts, and it
  names the requirements it crosses. A feature delivered by one requirement has no separate journey; its own
  acceptance items are its proof. PWIZ-110 checks the journey like any acceptance item, and at final integration the
  Final Plan Pack audit (PWIZ-007, PWIZ-011) confirms that each such feature has exactly one journey and that every
  requirement it names exists in the plan.

  The journey's check is accepted with the feature's other checks before the first unit of the feature is built, and
  it fails on the unchanged build (PWIZ-124). When the feature's requirements are built in more than one unit of work,
  the journey can pass only once all of them are built, so it is part of no single unit's own completion; it is
  replayed independently before the feature is done (PWIZ-125). How the journey is bound to compiled units of work
  belongs to Plans/Plan_To_Node_Compilation.md.
gui_related: false
gui_classification_reason: The journey is one more acceptance item in the existing plan preview and plan review.
depends_on: [DL-2615, PWIZ-007, PWIZ-011, PWIZ-110, PWIZ-113]
unblocks: [PWIZ-124, PWIZ-125]
acceptance_criteria:
  - "Every feature delivered through more than one requirement has exactly one journey with an id, the four PWIZ-113 parts and the requirements it crosses, and every requirement it names exists in the plan."
  - "A feature delivered through one requirement has no separate journey."
  - "A journey's check is accepted with the feature's other checks before the feature's first unit is built, and when the feature is built in more than one unit it is part of no single unit's own completion."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A2 and A6; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 6; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
preserved_exact_tokens:
  - "journey"
negative_constraints:
  - Do not write more than one journey for a feature, and do not write one for a feature delivered through one requirement.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125

### PWIZ-115 - Technical Questions Stay Off The User's Cards, And A Small Trial Settles A Plan-Shaping Unknown

```yaml
plan_unit_id: PWIZ-115
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A technical choice never becomes a question for the user. How to build something, which library, pattern or test
  to use, the layout (PWIZ-118) and any silencing switch (PWIZ-119) are the planning run's to settle from evidence,
  research, a trial or a safe default with a recorded assumption, as PWIZ-004 and PWIZ-012 already require. A choice
  that risks losing data, spends money, touches privacy or cannot be undone keeps the existing card policy (PWIZ-004,
  PWIZ-006 and PWIZ-012's requires_user_risk_acceptance) and reaches the user as a plain decision, even when the
  choice also has a technical side.

  When the shape of the plan depends on a technical unknown, meaning the answer would change which requirements or
  units exist, their order, a data shape or the surface a check uses, the topic's planning agent settles it with the
  smallest throwaway trial that answers it, instead of arguing it or asking the user. The trial runs in a scratch
  workspace the planning run owns, outside the user's project, under the project's command and network permission
  policy, with the models the planning run already uses and no additional agent, and within 10 minutes of machine time
  by default. It never writes to the user's project, never uses the user's credentials or accounts, never spends money
  and never causes an effect outside its workspace; a trial that would need any of these is not run, and its unknown
  follows the card policy above or becomes a typed blocker. The plan records what was run, where, what came out and
  which plan choice it settled, as planning evidence beside that choice. The trial's code is deleted once its result
  is recorded and never becomes product code, a unit's surface or a reused test. An unknown that would not change the
  plan's shape takes the choice that is easiest to undo, recorded as safe_default_with_assumption. A trial that cannot
  answer within its budget leaves the unknown recorded with the easiest choice to undo as an assumption and a PWIZ-012
  class of defer_to_plan_compile or defer_to_worknode_system, or a typed infrastructure blocker when no choice can be
  made; it never becomes a question for the user.
gui_related: false
gui_classification_reason: Trials run in the background as planning evidence; the user sees only existing plain decision cards.
depends_on: [DL-2615, PWIZ-004, PWIZ-006, PWIZ-008, PWIZ-012]
unblocks: [PWIZ-116, PWIZ-118, PWIZ-119]
acceptance_criteria:
  - "No card the user sees asks a technical choice; a choice with data-loss, money, privacy or irreversible risk reaches the user as a plain decision under the existing card policy."
  - "A technical unknown that changes the plan's shape is settled by a trial in a planning-owned scratch workspace outside the user's project, within its budget, and the plan records what ran, where, what came out and the choice it settled; the trial's code is deleted and appears in no unit's surfaces."
  - "A trial that would write to the user's project, use the user's credentials or accounts, spend money or cause an outside effect is not run."
  - "An unknown that does not change the plan's shape, or that a trial cannot answer, is recorded as an assumption with the easiest choice to undo, a downstream PWIZ-012 class, or a typed infrastructure blocker, never as a user question."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Permissions_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 7; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  Output of an exploratory pass is planning evidence and never an accepted requirement by itself. That covers
  Wonderer's leads, Grill Me's widened questions, Back Seat Driver's advisory notes, research and scout excerpts, and
  what a trial (PWIZ-115) notices beyond the question it answered. A requirement, acceptance item or scope item enters
  the plan only from the sources PWIZ-012 names: the Approved PRD Pack, a user planning answer, an accepted Planning
  Amendment, a repository fact, a reference artifact, an explicit system policy or a recorded assumption. A lead that
  would add to or widen what the product does is product direction: the controller either records it as not taken or
  brings it to the user as a plain decision through PWIZ-005's materiality routing, and it becomes a requirement only
  on the user's answer. A lead that changes only how an existing requirement is met is settled like any technical
  choice under PWIZ-115 and adds no requirement. The PWIZ-006 Auditor and the Final Plan Pack audit treat a
  requirement whose only source lineage is exploratory output as an unsupported claim under PWIZ-012, and repair either
  removes it or routes it to the user; it never stays in the plan on the lead's authority.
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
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
  The plan promises no check through a screen surface (a web page, a desktop window, a mobile app or a device) until
  the capability probe for that surface has passed on the user's project: Test Capability Discovery and the Test
  Harness Probe (Plans/Automated_Testing_System.md#ATS-002), with the driver proof that
  Plans/Automated_Testing_System.md owns, in which a known build of the project starts on a throwaway profile with its
  own port and data and one real user action is done through it. For each surface the plan's acceptance items need,
  the plan records one of three states. Passed: a current probe receipt (ATS-010) is cited, and the plan may promise
  checks on that surface. The Planning Wizard starts no probe that would change the user's project; a surface that
  can only be proven that way is not yet available. Not yet available: the project has no build or no driver for the surface yet, as in a new product; the
  feature's first unit of work makes the driver, with its own acceptance items (it starts the exact build on a
  throwaway profile with its own port and data, refuses a wrong build, instance or account and says which, and does
  one real user action), and every check on that surface depends on that unit. Unreachable: the plan records the
  reason, such as no simulator, no display, no configured back end, or a needed tool the user declined to install
  (Plans/Automated_Testing_System.md#ATS-007); every acceptance item whose check needs the surface is recorded as not
  run, with no planned passing evidence. When such work runs, ATS-004's test capability blocker keeps it blocked
  rather than passed (ATS-027), unless the user approves an ATS-005 testing_policy_override that names exactly those
  items, which then complete as completed_with_approved_verification_exception and never as passed. A check through
  another surface, such as a command-line smoke test or a unit test, never stands in for an item on a screen surface.

  For each user feature the work touches, the plan names the feature-map entry the work adds or corrects (how a user
  reaches the flow, how the driver does it, what to expect, and its known traps) and the driver command the entry
  needs. The map and the driver are the project's own files beside its checks; the plan names them, so PWIZ-121's
  document rule allows them, and the map grows only for flows the work touches. The driver and map runtime belong to
  Plans/Automated_Testing_System.md; the Planning Wizard only records the states, entries and dependencies above.
gui_related: false
gui_classification_reason: Capability states and map entries appear in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-113]
unblocks: [PWIZ-123, PWIZ-124, PWIZ-125, PWIZ-128]
acceptance_criteria:
  - "Each surface an acceptance item needs is recorded as passed with a current probe receipt, not yet available with a driver unit that every check on it depends on, or unreachable with its reason; the Planning Wizard starts no probe that would change the user's project."
  - "An acceptance item whose surface is unreachable is recorded as not run with no planned passing evidence; it completes only as blocked or, under an approved testing_policy_override naming it, as completed_with_approved_verification_exception, never as passed."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A1; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 4; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-027

### PWIZ-118 - Feature Folders And Walls, Only Where The Layout Applies

```yaml
plan_unit_id: PWIZ-118
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The layout applies only to a product with more than one feature and a part that must stay fast: a screen that
  draws, or a worker that must answer quickly. It does not apply to a handful of scripts or a simple command-line
  tool; there the plan records that the layout does not apply, with the reason, and plans no folders or walls. The
  planning run decides whether it applies from the project-context snapshot (PWIZ-008) and the plan's requirements. It
  asks the user only whether a named part must stay fast, as a plain product question, when the evidence cannot tell,
  and it never asks the user about the layout itself (PWIZ-115).

  Where the layout applies, the plan sets out: each feature's code in one folder, registered the way the product's own
  framework registers features, or, only where the product has no such way, found by reserved file names, so that
  adding a feature adds a folder without editing a shared list; the walls, which protect whatever must stay fast in
  that product; for each piece of saved or shared state, the one writer that owns it, with every other part reading it
  and sending the owner a request; the shared place for what both sides of a wall share, types included, which both
  sides may import, with nothing imported straight across a wall, directly or passed along through another file, types
  included ("not even types"); where the product says heavy work runs away from the part that draws, the actions whose handlers must run
  away from it; the hot paths, marked in their file names; strict compiler and type-checker settings; and the comment
  check of PWIZ-121 turned on. Each unit of work names its feature folder. A unit that must cross a wall says so, and
  the plan records the decision and its reason. A new product's first unit of work sets up the layout and the comment
  check. In an existing product only new features and features the work touches follow the layout; old code moves
  only in a unit of its own, planned when a failing example shows why. A folder alone proves nothing about speed; a
  claim that something got faster is measured as PWIZ-120 states. The checks that enforce the walls belong to the
  user-project gates of Plans/Progression_Gates.md; the Planning Wizard records the layout they enforce.
gui_related: false
gui_classification_reason: The layout is planning output shown in the existing plan review; the only user question uses the existing plain decision cards.
depends_on: [DL-2615, PWIZ-008, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-122]
acceptance_criteria:
  - "A plan for a product without more than one feature and a part that must stay fast records that the layout does not apply, with its reason, and plans no feature folders or walls."
  - "Where the layout applies, the plan names each feature's folder and its registration, the walls and what they protect, one writer per piece of saved or shared state, the shared place for shared types, the hot paths, strict compiler and type-checker settings and the comment check, and every unit of work names its feature folder."
  - "In an existing product the layout covers only new and touched features, and old code moves only in a unit of its own with a failing example."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A4; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 9; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
preserved_exact_tokens:
  - "feature folder"
  - "not even types"
negative_constraints:
  - Do not plan feature folders or walls for a product the layout does not apply to.
  - Do not plan moving untouched old code into feature folders.
  - Do not ask the user a layout question.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-008, ContractName:Plans/Planning_Wizard.md#PWIZ-115

### PWIZ-119 - The Frozen Plan Lists Every Required Silencing Switch

```yaml
plan_unit_id: PWIZ-119
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A silencing switch is a line or setting that turns a check off or lowers it, or that skips a test or marks it as
  expected to fail: a lint suppression, a type-checker ignore, a compiler warning allowance, a test skip or an
  expected-failure marker. A formatter switch such as // prettier-ignore is not one. Every silencing switch the plan
  requires is listed in the plan before Approve And Build, and so in the ApprovedPlanPack, each with the check it
  silences, its place (the unit of work, the file or path, and the scope inside it) and why it is needed; for a lint
  suppression the reason is that the silenced rule is faulty, pedantic or style-only at that place. The list is frozen
  with the ApprovedPlanPack and changes only through a successor plan version. A plan that requires no switch records
  an empty list.

  Each unit of work names the switches the list gives for its places. The gate fails a change that carries a switch
  its unit does not name. A switch a builder asks for during the build is admitted only with the yes of the session
  that accepts checks (PWIZ-124), never by its builder alone, and is then recorded with the unit, with its check and
  place. That gate belongs to the user-project gates of Plans/Progression_Gates.md, and the planning run never plans a
  switch to make a planned check pass. In an existing project, the switches already present are recorded from project
  discovery as existing, shown in plan review, and neither removed on a guess nor counted as switches this plan
  requires.
gui_related: false
gui_classification_reason: The switch list is planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-010, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-123]
acceptance_criteria:
  - "Every silencing switch the plan requires is listed before Approve And Build with the check it silences, its unit, file or path and scope, and its reason, and the list is frozen with the ApprovedPlanPack; a plan with none records an empty list."
  - "Each unit of work names the switches the list gives for its places; the plan states that the gate fails a change carrying a switch its unit does not name, and that a switch asked for during the build is admitted only with the yes of the session that accepts checks, never by its builder alone."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A7; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4c, the bullet on switches; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  Every acceptance item gets the check its four parts describe (PWIZ-113). Heavier testing is added only where a
  requirement's risk or an acceptance item's claim calls for it, never by default. For each requirement the plan
  records which heavier kinds apply and the trigger for each; a requirement with no trigger gets none. The triggers and
  what each adds are these. A requirement that adds or changes a parser, or a saved or exchanged data format, gets
  generated inputs: property-based and fuzz checks. An item that promises that a restyle or a move "looks the same"
  gets an exact picture match on a frozen viewport, theme, data, scale and fonts, plus checks of the real consumers of
  the changed styles. An item that claims speed is measured by first measuring the unchanged build's own variation
  (a difference inside that variation is reported as inconclusive), then measuring both builds in alternating runs
  with the completed work counted on both, and reporting the measures that did not change too. A concurrency or retry
  promise the plan names as costly to get wrong, such as a retry that must never give two owners, on a contract
  PWIZ-111 sorts as risky for more than one writer or for writes whose correctness depends on ordering, gets a bounded
  model check or a deterministic replay, paired with a real counterexample test on the code. A bug item gets
  before-and-after proof on the same path: the symptom shown on the unfixed build with its failing input, repeated
  only when the symptom comes and goes or the first look was unclear, a failing regression test added first, and the
  same input passing after the fix. The risk sort is PWIZ-111's sort of contracts by its four risk properties; its
  referee cases stay as PWIZ-111 states, and this unit adds no default depth to a requirement the sort and the claims
  leave alone. Visual and motion proof uses Puppet Master's native BrowserRuntimeService and TestCaptureService; a
  user project's own external test suite may attach artifacts but never becomes a second Puppet Master browser owner
  (ATS-004, ATS-035). Visual and motion evidence pins the commit, the target, the raw media, the action timing, the
  cadence and the derived frames, and a wrong window, dropped frames or proof from a trace alone fails a visual claim.
  A retry check is shown failing on a variant broken on purpose and committing once on the fix. The machinery belongs to Plans/Automated_Testing_System.md (ATS-003's test strategy) and
  Plans/Test_Capture_and_Motion_Evidence.md; the Planning Wizard records the triggers and the kinds they call for.
gui_related: false
gui_classification_reason: The test depth per requirement is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-009, PWIZ-111, PWIZ-113]
unblocks: [PWIZ-122, PWIZ-123]
acceptance_criteria:
  - "Each requirement records the heavier testing kinds that apply, each with its trigger, and a requirement with no trigger records none."
  - "A speed claim's plan measures the unchanged build's own variation first, alternates the builds with completed work counted on both, and reports unchanged measures; a bug item's plan shows the symptom with its failing input before the fix, adds a failing regression test first and reruns the same input after."
  - "A bounded model check or deterministic replay is planned only for a named costly concurrency or retry promise on a contract PWIZ-111 sorts as risky for more than one writer or order-dependent writes."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A9; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 1; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  Every project and every plan starts with two default rules for what Puppet Master builds, and the plan hands both to
  every unit of work, so that a builder shown only its own unit still has them; how a compiled unit carries them
  belongs to Plans/Plan_To_Node_Compilation.md.

  The comment rule: generated code carries no comments except five kept kinds. They are a legal or license header;
  non-obvious behaviour forced by an external dependency, platform, vendor or protocol the project cannot reshape,
  kept only with an http or https link to a source outside the repository; a formatter switch such as //
  prettier-ignore, while a lint suppression is a silencing switch under PWIZ-119 and is kept only when the silenced
  rule is faulty, pedantic or style-only; a doc comment that defines a public API contract, kept only inside the paths
  the project declares as its published API; and an issue or RFC link that explains a constraint the code cannot
  express, kept only with that outside link. When it is unsure whether a kept kind applies, the comment is dropped.
  These are not comments and stay: the first line that names the interpreter; a switch for a linter, type checker,
  compiler or build; the marker on generated code; a license header the license requires; text the program prints;
  text inside a string; settings and data files; and third-party or generated code, which is left alone. What a
  comment would have said goes into a name, a type, a test or a check.

  The document rule: no README, notes, summary, design, changelog or other document file is created in the user's
  project unless the user, the plan or a named step of the work asks for it. Each unit of work names every document it
  adds to the user's repository: a feature-map entry or driver file it adds or corrects (PWIZ-117), or a document the
  user's request asks for as part of the product, which is then created. The document check fails a change that adds a
  document its unit does not name. Puppet Master's own planning and run records, such as plan drafts, review reports
  and handoffs, are never named as files of the product.

  The comment rule is on by default and the user can loosen it for one project (Jared, card WF14, option A) in one of
  two ways: declare published-API paths for that project, which allows doc comments on public functions inside those
  paths only, or turn the comment rule off for that project. The plan records the project's effective comment rule and
  any published-API paths the user declared; with none declared, no public API doc comment is kept. The setting that
  holds the user's choice belongs to Plans/Settings_System.md; the planning run reads it and never loosens it by
  itself. The comment check and the document check on generated code belong to the user-project gates of
  Plans/Progression_Gates.md.

  Plans stay in Puppet Master's storage. The Topic Plan Drafts, the Final Plan Pack and the ApprovedPlanPack are kept
  as PWIZ-010 and the Project Plan Package owner, Plans/Project_Output_Artifacts.md, state. No unit of work names a
  plan document as a file of the product, so no plan document is committed into the user's code repository unless the
  user asks for it as part of the product, such as an exported plan they want in the repository.
gui_related: false
gui_classification_reason: The effective rules appear in the existing plan review; the loosening control belongs to Plans/Settings_System.md.
depends_on: [DL-2615, PWIZ-010, PWIZ-117, PWIZ-118, PWIZ-119]
unblocks: []
acceptance_criteria:
  - "Every plan records the effective comment rule (the default, public-function doc comments allowed inside declared published-API paths, or off) and the document rule, and the default for a project with no user choice is the full comment rule."
  - "No unit of work names a document file the user, the plan or a named step did not ask for, and no unit of work names a plan document as a product file unless the user asked for it as part of the product."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A11 and Jared's decision on card WF14; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, sections 2, 4c and 4d rule 11; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
  - "/mnt/Cursor/agent-reports/v1/writers/windows.workflow-talk/cards/windows.workflow-talk--WF14.json (withdrawn with Jared's answer); SHA-256 4f96a5ea8442fcab861406870e79e8319b43dfdb0efe69acb48c901d7eed0b7d"
preserved_exact_tokens:
  - "kept kinds"
  - "// prettier-ignore"
  - "published API"
  - "WF14"
negative_constraints:
  - Do not plan a comment outside the five kept kinds, and do not keep one when unsure whether a kept kind applies.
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
  None of these is part of a plan by default, and the planning run never adds one by itself: a swarm of agents
  fuzzing a build; rival builds competing in an arena; landing or merging work because nobody objected within a set
  time; a large bundle of skills loaded into the user's agents; a formal proof or a full video pass for every small
  change; an extra bot or dashboard; and moving untouched old code into new folders. A small task gets a lean brief and
  the cheapest proof that matches its risk (PWIZ-120). A user may ask for one of the testing practices for named work;
  the plan then records it as the user's choice, with its cost. Landing work past an approval the project requires is
  never planned.
gui_related: false
gui_classification_reason: Planning default only; no new control or GUI state.
depends_on: [DL-2615, PWIZ-118, PWIZ-120]
unblocks: []
acceptance_criteria:
  - "A plan for a small task names none of the listed practices unless the user asked for one for named work, which the plan records as the user's choice."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A13 and 'What was left out, and why'; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 12, the research of 2026-12-02; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  Every plan the Planning Wizard writes carries, from its first draft, a verification section that says what the
  user's project will be checked against and how, in six testing stages. Each stage names the plan records it uses and
  the owner document whose machinery runs it. Stage 1, the driver and the feature map: the capability states, driver
  unit and map entries of PWIZ-117, run by Plans/Automated_Testing_System.md. Stage 2, the independent replay: the
  journey replay of PWIZ-125, run under the user-project gates of Plans/Progression_Gates.md. Stage 3, nobody weakens
  the tests: the frozen silencing-switch list of PWIZ-119 and the protection of accepted checks in PWIZ-124, held by
  the user-project gates of Plans/Progression_Gates.md. Stage 4, findings shown by evidence: PWIZ-126, for the Auditor
  of Plans/Models_System.md and the user-project gates of Plans/Progression_Gates.md. Stage 5, heavier testing by
  risk: the triggers and kinds of PWIZ-120, run by Plans/Automated_Testing_System.md and
  Plans/Test_Capture_and_Motion_Evidence.md. Stage 6, before-and-after bug proof: the bug items of PWIZ-113 and
  PWIZ-120 under the loop of PWIZ-124, run by Plans/Automated_Testing_System.md and Plans/Executor_Protocol.md.

  For each stage the section says whether it applies to this plan and why. Stage 1 applies wherever an acceptance item
  needs a surface the project must drive. Stage 2 applies wherever a feature has a journey (PWIZ-114). Stages 3 and 4
  always apply, as do the per-unit loop with its one accepted check per item (PWIZ-124) and honest results (PWIZ-128).
  Stage 5 applies only where PWIZ-120 records a trigger, and Stage 6 only to bug items. A stage that does not apply
  says so, with its reason. The section asks the user nothing: its content comes from the plan's own records and the
  project-context snapshot (PWIZ-008). The ApprovedPlanPack carries it with the plan's testing requirements
  (PWIZ-010), and the Testing topic (PWIZ-009) is where the user sees it.
gui_related: false
gui_classification_reason: The verification section is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-010, PWIZ-117, PWIZ-119, PWIZ-120]
unblocks: [PWIZ-124, PWIZ-125, PWIZ-126, PWIZ-127, PWIZ-128]
acceptance_criteria:
  - "Every plan has a verification section with all six stages, each naming the plan records it uses, its owner document, and whether it applies with the reason."
  - "Stages 3 and 4 always apply; Stage 1 applies exactly where an acceptance item needs a driven surface, Stage 2 exactly where a feature has a journey, Stage 5 exactly where a PWIZ-120 trigger is recorded and Stage 6 exactly for bug items."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A, 'The six testing stages'; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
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
  The plan states the loop every unit of work follows and the rules every check is accepted by, and each acceptance
  item records which of two kinds it is.

  Each acceptance item has exactly one check, and that check carries the item's id; a journey (PWIZ-114) is one such
  item. For behaviour that changes, the item's check is written from the requirement first, through the real surface,
  and must fail on the unchanged build for the right reason; on a surface that is new, the driver is first shown to
  reach the intended target, so that the check fails because the behaviour is missing and not because nothing starts.
  For behaviour that must stay the same, the check must pass on the unchanged build first and must be shown to fail on
  a copy broken on purpose. Then the change is built, the same check runs again, and both the Result and the Second
  look are verified.

  A check is accepted before the build, by a session that did not write it, only when it does the item's Action
  through the real surface; expects a result stated from the item's Result and Second look without reading the code,
  never one taken from an observed outcome; takes the Second look; and can fail when the behaviour is wrong, because
  no check is better than one that cannot fail. The plan carries these rules with its acceptance items, so whoever
  writes a check writes it to pass them. Recording recipes and journey checks are accepted with the other checks
  before the first build. An accepted check is protected: a builder never edits, replaces or weakens it alone, and a
  replacement check is admitted only through the same acceptance.

  The real surface depends on the product: a screen is driven through its real controls; a back end is written through
  its API and its saved state is read back; a command-line tool is checked by its exit status, output and file
  effects; a library is checked through the contract its consumers use. A check that only looks inside the code, or
  replaces the thing under test with a stand-in, never counts for an item a user can see. Where the project has no way
  yet to do the action, the driver is built first (PWIZ-117) and is never worked around with a stand-in.

  A unit of work with an acceptance item seen on a screen is marked as screen work and carries a recording recipe
  written before the build. The recipe first confirms that it is on the intended build and a throwaway profile; then,
  in one capture, it does the Action, asserts in code that the Result was reached and that the Second look holds,
  films every affected view and state at the cadence Plans/Test_Capture_and_Motion_Evidence.md requests for it, and
  makes the frame sheets, naming the film, the sheets and the assertion results together. A recipe that only films, or
  that lacks the confirmation of build and profile or the assertions in code, is refused. Screen evidence counts only
  when the film, every frame sheet and the passing assertions belong to that one capture at the candidate commit, with
  its effective cadence recorded.

  The machinery belongs to Plans/Automated_Testing_System.md (its test oracle policy and test binding),
  Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md and the user-project gates of
  Plans/Progression_Gates.md, and how a compiled unit binds its checks belongs to Plans/Plan_To_Node_Compilation.md.
  The Planning Wizard records each item's kind, its one check, the recording recipes and the rules above.
gui_related: false
gui_classification_reason: The loop, each item's kind, its check and its recording recipe are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: [PWIZ-128]
acceptance_criteria:
  - "Every acceptance item records whether its behaviour changes or must stay the same and has exactly one check, which carries the item's id."
  - "The plan states that a changes item's check fails first on the unchanged build for the right reason, with the driver first shown to reach the target on a new surface, and that a stays-the-same item's check passes on the unchanged build and fails on a copy broken on purpose, before the change is built and both Result and Second look are verified."
  - "The plan states the rules a check is accepted by before the build, by a session that did not write it: the Action through the real surface, an expected result stated from the Result and Second look without reading the code, the Second look taken, and the ability to fail; recording recipes and journey checks are accepted with the others, and an accepted check changes only through the same acceptance."
  - "Every unit with an item seen on a screen carries a recording recipe written before the build that confirms the build and a throwaway profile, then in one capture does the Action, asserts the Result and Second look in code, films every affected view and state, and makes the frame sheets; a recipe that only films is refused."
  - "No item a user can see is planned with a check that only looks inside the code or uses a stand-in for the thing under test."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A5; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rules 2, 3 and 6; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
  - "/mnt/Cursor/share/t3-code/2026-12-02-build-practices-research/wording-2-cards.md, cards/plan-form.md and cards/acceptor.md; SHA-256 3ae65daeafb757d4b1c9b7ac2eeb0dd1b429676979a9513ff23774c05ff06df7"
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

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117

### PWIZ-125 - Someone Else Replays The Journey Before The Feature Is Done

```yaml
plan_unit_id: PWIZ-125
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  For each feature with a journey (PWIZ-114), the plan's done condition includes an independent replay. Before the
  feature is marked done, a fresh agent session that built none of the feature's units replays the journey on the
  joined build, covering the roles, failure paths, retries and timing the plan names for that feature; with none
  named, the replay covers the journey's own Action, Result and Second look. The builders' own checks and green unit
  checks alone never meet this condition. When only one model is available, a fresh session of that model replays the
  journey after the builders have finished, and the feature's summary says that the verifier was the same model. When
  a capability the replay needs is truly not there, Puppet Master's existing decision for a missing capability applies
  (PWIZ-117, Plans/Automated_Testing_System.md#ATS-004 and #ATS-005), and the feature is not reported done on the
  strength of a replay that could not run. The plan lists, for each feature, what its replay covers. The replay runs
  under the user-project gates of Plans/Progression_Gates.md, with the verifier and Auditor roles of
  Plans/Models_System.md; the Planning Wizard records only what the replay covers and the done condition.
gui_related: false
gui_classification_reason: The done condition and what the replay covers are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every feature with a journey has a done condition that requires a replay of the journey on the joined build by a fresh session that built none of its units, with the roles, failure paths, retries and timing the replay covers, or the journey's own parts when none are named."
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A6; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 6; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
preserved_exact_tokens:
  - "independent replay"
  - "joined build"
negative_constraints:
  - Do not let the builders' own checks or green unit checks alone make a feature with a journey done.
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
  A finding that blocks carries evidence of one of three kinds: a run (the steps or command, the input, what came out
  and what should have come out); a film frame at the reviewed commit (its frame number and frame sheet); or the lines
  of the change, which is enough for a check that was silenced or weakened, for a broken written rule, and for a harm
  that would be unsafe to cause on purpose. Whoever judges findings decides whether the evidence shows the
  consequence; a command whose output shows nothing about the fault is not evidence. A blocking claim without
  evidence never starts a repair round. Style, naming, structure and unproven what-ifs are listed once and never block.
  The plan records this rule for the build: the Auditor's blocking findings on the user's project follow the three
  kinds, under the Auditor role of Plans/Models_System.md, and the check that evidence is present belongs to the
  user-project gates of Plans/Progression_Gates.md. The Planning Wizard's own audits follow it too (PWIZ-006, PWIZ-110,
  PWIZ-111 and the bounded review of PWIZ-028): a blocking finding on plan text is a broken written rule, so it quotes
  the plan words it is about and gives the case that goes wrong, and a technical doubt names the trial that would
  settle it (PWIZ-115). A code-found finding carries its check's output as its run. A finding without its evidence is
  recorded as a PWIZ-028 open question and does not block.
gui_related: false
gui_classification_reason: Findings reach the user only through the existing plan review and plain decision cards.
depends_on: [DL-2615, PWIZ-006, PWIZ-028, PWIZ-110, PWIZ-111, PWIZ-115, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every blocking finding, in the Planning Wizard's audits and in the build rule the plan records, carries a run, a film frame at the reviewed commit, or the lines of the change; one without evidence does not start a repair round and is recorded as an open question."
  - "A blocking finding on plan text quotes the plan words and gives the case that goes wrong, and a technical doubt names the trial that would settle it."
  - "Style, naming, structure and unproven what-ifs are listed once and never block."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A8; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 5; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  The plan records how repeated mistakes are handled during the build; the Planning Wizard asks the user nothing and
  sets nothing for it. When a mistake repeats across attempts, its fix is pushed to the highest guard that can hold
  it, in this order: remove the wrong path, then a type, then a build or gate check, then a test, and a written rule,
  such as a line in AGENTS.md, only last. Each new guard is shown failing on the real earlier mistake and passing on a
  legal neighbour, and the written rule line it replaces is deleted. A cleanup pass after a milestone folds duplicate
  patterns the work created back onto one path. The machinery belongs to Plans/Executor_Protocol.md (repeated failure
  signatures) and Plans/agent-rules-context.md (promotion of learnings).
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
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.1, section 4d rule 10; SHA-256 f6b41ee5aca943f0d24e75ac447b4ccbbefd4f8c4669490157b78dc0296ade48"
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
  The plan records how results are reported; the Planning Wizard asks the user nothing and sets nothing for it.
  Skipped never counts as passed. Failed, cancelled and inconclusive stay separate. Blocked is never a final state.
  Raw evidence and the files derived from it, such as frame sheets, are both kept and tied to the exact commit. Drift
  in the test harness or its selectors is classified apart from bugs in the product. The user gets one plain summary
  of what was done and what came out.

  Each acceptance item is reported as shown working only from the result of the check that carries its id (PWIZ-124),
  run at the reported commit, with what was done, what was seen and where the proof is kept; never from the plan's
  expected text and never from a gate's overall pass. An item whose check did not run is not shown, and a feature with
  such an item is not done. Two items whose checks truly return the same value are both shown. An item taken out after
  approval is listed with the user decision or accepted Planning Amendment that took it out, and counted as skipped. A
  unit with several items is judged item by item from each item's evidence, and a spot check never closes a batch. A
  check the plan records as not run (PWIZ-117) is reported as not run, or as blocked once its work runs, and never as
  passed, and the verification section (PWIZ-123) states results in these terms.

  The rules belong to Plans/Automated_Testing_System.md (ATS-026 and ATS-027), Plans/Executor_Protocol.md (EP-012 and
  EP-101), Plans/Test_Capture_and_Motion_Evidence.md and Plans/Progression_Gates.md (GATE-005).
gui_related: false
gui_classification_reason: Plan statement only; no question, setting or GUI state.
depends_on: [DL-2615, PWIZ-117, PWIZ-123, PWIZ-124]
unblocks: []
acceptance_criteria:
  - "The plan states that skipped never counts as passed, that failed, cancelled and inconclusive stay separate, that blocked is never final, that raw and derived evidence are kept and tied to the exact commit, and that harness or selector drift is classified apart from product bugs."
  - "A check recorded as not run is reported as not run, or as blocked once its work runs, never as passed, and the Planning Wizard asks no question and sets no setting for this unit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A12; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
preserved_exact_tokens:
  - "Skipped never counts as passed"
negative_constraints:
  - Do not report a skipped or not-run check as passed.
  - Do not ask the user about this unit or add a setting for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Executor_Protocol.md#EP-012, ContractName:Plans/Executor_Protocol.md#EP-101
