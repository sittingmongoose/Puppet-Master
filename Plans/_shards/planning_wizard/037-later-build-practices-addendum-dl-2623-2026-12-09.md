# Shard 037: Later build practices addendum (DL-2623, 2026-12-09)

Source: `Plans/Planning_Wizard.md`

Source lines: L6635-L6908

Source SHA256: `36008fd01fb034250a312d9e8ff44cef6172fa241f113b049e8751fcaef146ba`

---

## Later build practices addendum (DL-2623, 2026-12-09)

After the build practices of 2026-12-02, Jared adopted three more for his agent process: reuse of code forced by two checks, nothing asked for dropped without his own words, and questioning the premise after two failed rounds on one kind of mistake. On 2026-12-09 he chose that the plans the Planning Wizard writes for users carry all three. Plans/Decision_Log.md#DL-2623 records his words. These units add them to the build practices of DL-2615 by roles, and change no earlier unit.

### PWIZ-130 - Reuse Held By Two Checks: The Must-Call List And No Second Copy

```yaml
plan_unit_id: PWIZ-130
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan makes the build reuse code through two checks that a tool runs, never through advice. Both hold for every
  size of work in every project the plan covers. The Planning Wizard asks the user nothing and sets nothing for them.

  The first check is the must-call list. Each unit of work lists the existing code its new code must call, each entry
  as a name and the file it comes from, or says that it calls nothing. Before writing a unit, the planning run looks
  in the project for code that already does part of the work. It lists every piece the unit's new code must call
  and only those pieces. When a later unit of a feature needs a piece that an earlier unit of the same feature
  builds, the earlier unit names the piece and its file, and the later unit lists it. A unit without the list is
  incomplete and goes back to the planning run before the plan freezes.

  For each entry the gate must show that the code the change adds calls the named implementation from the listed
  file on the path that does the work. A direct call or an indirect call the gate can verify counts. The name must
  resolve to a real identifier in that file. Text in a string, a reference without a call or a call only on an
  unrelated path fails the check.

  After the plan freezes, a unit's list changes only with the yes of the session that accepts checks under PWIZ-124,
  recorded with the unit, never by the builder. A builder that finds a listed piece missing or unfit stops and
  records why. That session says yes only when the builder shows that the piece is not there under that name, or
  that it cannot do what the unit needs without a change the unit does not allow. More work is no reason. On a
  refusal the list stays and the change calls the listed piece. An approved change to the list goes into a successor
  version of the ApprovedPlanPack under PNC-015. The frozen original under PWIZ-010 stays unchanged.

  A change that names or calls a listed piece only for show and does that piece's job with code of its own breaks
  the unit's list. A reviewer shows it by the lines of the change, and it is a finding that matters.

  The second check finds a second copy. At the gate it runs on every change against the newest version of the
  project's main line. For a project outside Git it uses the fixed identity of the latest source and build under
  PWIZ-128. It fails a change that adds a near-copy of code already there or of other code in the same change.
  Copies already in the tree never fail it. It reports both places of each copy with a mark that stays the
  same when lines move, and the fix gets that report. What counts as a near-copy is set in the project's own settings
  for the check, found by running it on the project's real tree; the plan sets no values. Those settings are
  protected: a builder change that edits them fails the gate. A file in a language the check cannot read is listed as
  not checked; it neither fails the change nor counts as clean.

  A copy that has to stay goes the way of a silencing switch under PWIZ-119. The builder keeps it and names its mark
  and why calling the existing piece is wrong at that place. The session that accepts checks says yes only when the
  existing piece cannot be called by a legal way, such as across a wall of PWIZ-118, or when the two pieces only look
  alike and must stay free to change apart. A copy that was only quicker to write is refused, and the code then calls
  the existing piece. The gate stays failed for each mark, even a disputed one, until that yes is recorded with the
  unit and the mark or a rerun after a correction no longer flags it. The builder never accepts a copy alone. A
  plan may say that a copy is expected and why, but that admits nothing.

  A copy that the check passed never blocks a review: a reviewer that sees one lists it once with both places under
  PWIZ-126. A fault of the check itself, such as calling something a copy that is not one, is recorded for its
  settings. Recording the fault adds no separate hold and cannot clear a failed gate. Copies already in an existing
  project stay, and the plan orders no cleanup of them unless the user asks. The cleanup pass of PWIZ-127 covers
  only the duplicate patterns the work created. The gates for user projects in Plans/Progression_Gates.md own both
  checks, the copy check's settings and the record of accepted copies.
gui_related: false
gui_classification_reason: Both checks run at the gate on the user's project; no screen changes, and the plan review shows each unit's list with the unit's other bounds.
depends_on: [DL-2623, PWIZ-010, PWIZ-118, PWIZ-119, PWIZ-124, PWIZ-126, PWIZ-127, PWIZ-128, PNC-015]
unblocks: []
acceptance_criteria:
  - "Each unit of work lists the existing code its new code must call, as a name and a file, or says it calls nothing, and a unit without the list goes back to the planning run before freeze."
  - "Before writing a unit, the planning run finds a known helper the new code must call and lists its name and file. When an earlier unit builds a helper a later unit needs, the earlier unit names it and its file and the later unit lists both. In both cases a list that says the caller needs nothing fails."
  - "Importing the listed formatter and keeping it in a registry while the export calls a different formatter fails the gate. A string, a call to the same name from another file or a call only outside the export path also fails. A direct or verified indirect call to the listed implementation on the export path passes the must-call check."
  - "A reviewer who shows from the changed lines that the code calls the helper only for show and does the work itself has shown a finding that matters."
  - "After freeze the builder stops and records why a listed piece is missing or unfit. Only the session that accepts checks may approve a change, with proof that the name is missing or that using the piece requires a change the unit forbids. Its yes is recorded with the unit and the new list goes into a successor ApprovedPlanPack, leaving the original intact. Extra work alone gets a refusal and the gate still requires the original call."
  - "The gate fails a change that adds a near-copy of existing code, even when the original reached the main line after planning, or of other code in the same change. The same comparison outside Git uses PWIZ-128's fixed identity for the latest source and build. Copies already in the tree never fail the change."
  - "The fix receives both locations of each copy and its mark. Moving the lines changes the locations but leaves the mark unchanged. A file in an unsupported language is listed as not checked and neither fails the change nor counts as clean."
  - "A copy that has to stay passes only with the yes of the session that accepts checks recorded with its mark, never on the builder's word, and a copy that was only quicker to write is refused."
  - "That session may accept a mark only when there is no legal way to call the existing piece or when the pieces only look alike and must be free to change apart. A wall with a legal way to make the call does not by itself justify a copy."
  - "A disputed mark still fails the gate after a checker fault is logged. That same mark stops blocking only with independent approval recorded against the unit and mark or when a corrected rerun clears it. The logged fault adds no hold of its own."
  - "A copy the check passed never blocks a review, and the plan orders no cleanup of old copies unless the user asks."
  - "The copy check's settings are protected: a builder change that edits them fails the gate."
  - "The Planning Wizard asks no question and sets no setting for either reuse check."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"Reuse is forced by two checks, both before the live run\" (card WF22) and section 4e"
preserved_exact_tokens:
  - "must-call list"
  - "near-copy"
negative_constraints:
  - Do not let a builder change a unit's must-call list or accept a copy on its own.
  - Do not fail a change for copies that were already in the tree.
  - Do not set the copy check's thresholds in the plan.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-127, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015

### PWIZ-131 - Nothing Asked For Is Dropped Without The User's Own Words

```yaml
plan_unit_id: PWIZ-131
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  No fix, review finding, recovery, plan change or recommendation removes, weakens, narrows or postpones a feature or
  an acceptance item that the user asked for or the approved plan holds, unless the user approves that exact cut in
  their own words. The record of the cut quotes those words and says where the user gave them, such as an answer to a
  decision or a Planning Amendment the user accepted. No agent decides a cut: not the builder, a reviewer, whoever
  judges findings, the Auditor or the planning run. The Planning Wizard asks the user nothing and sets nothing for
  this rule.

  An item that cannot be delivered as asked stays open. The feature's summary says exactly what blocks it and proposes
  ways to deliver it, and the question reaches the user as a plain decision; until the user answers, the item stays
  open and the feature is not done. An item moves to a later unit of work only when the plan names that unit and the
  unit carries the item with its check, so the item is still checked. Moving an item out of the feature is a cut. An
  item that stops real use blocks the feature until it works or the user cuts it in their own words.

  Ending a failed trial under PWIZ-115, removing duplicate code, or retiring what the plan itself retires is not a
  cut. A cut the user approved counts as skipped under PWIZ-128, and the feature's summary lists it with the user's
  words. The gates for user projects in Plans/Progression_Gates.md own the check that a feature reported done has
  every item shown working under PWIZ-128 or cut in the user's own words. Accepting a review with findings open
  approves no cut by itself. An approved verification exception keeps its separate outcome under PWIZ-128.
gui_related: false
gui_classification_reason: A cut reaches the user only as a plain decision and in the feature's summary, both existing surfaces.
depends_on: [DL-2623, PWIZ-115, PWIZ-128]
unblocks: []
acceptance_criteria:
  - "A feature or acceptance item is removed, weakened, narrowed or postponed only with the user's approval of that exact cut in their own words, and the record quotes the words and where they were given."
  - "No builder, reviewer, judge, Auditor or planning run decides a cut."
  - "An item that cannot be delivered stays open with what blocks it and proposed ways to deliver it, moves to a later unit only when that unit is named and carries the item with its check, and moving it out of the feature counts as a cut."
  - "The user gets a plain decision about the undeliverable item. Until the user answers, the item stays open and the feature cannot be reported done."
  - "The gate refuses to report the feature done if even one item is neither shown working nor expressly cut by the user. This holds when its check ran and failed and even when the user accepted the review with findings open."
  - "A cut the user approved counts as skipped and is listed in the feature's summary with the user's words."
  - "An approved verification exception alone cannot complete the work. When PWIZ-128's conditions are met, the work is reported as completed_with_approved_verification_exception, the check keeps its outcome and the item is neither shown working nor counted as a cut."
  - "The Planning Wizard asks no question and sets no setting to apply this rule. The user still decides what to do about an item that cannot be delivered."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_decision_fidelity
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"Nothing asked for is dropped without his approval in his own words\" (card NODROP-1) and section 4b, rule 7"
preserved_exact_tokens:
  - "own words"
negative_constraints:
  - Do not treat an agent's recommendation, a review finding or a recovery step as approval to drop or weaken what was asked for.
  - Do not move an item to a later unit that the plan does not name or that does not carry the item's check.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-115, ContractName:Plans/Planning_Wizard.md#PWIZ-128

### PWIZ-132 - After Two Failed Rounds On One Kind Of Mistake, The Next Round Questions The Premise

```yaml
plan_unit_id: PWIZ-132
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan carries this rule for every repair loop of the build: a unit's own review rounds, the review rounds of
  PWIZ-129, the acceptance of checks under PWIZ-124 and the Auditor's audit-to-repair loop. After two failed rounds on
  one kind of mistake, the next round attacks the premise: before anyone tries the same kind of fix again, it asks
  whether the unit of work, the check, or the approach is wrong. Where a limit leaves only one more review round, as
  when rounds one and two of PWIZ-129 fail on one kind of mistake, the question is answered before that last round is
  spent, so the last round reads what it decided. The Planning Wizard asks the user nothing and sets nothing for this
  rule.

  The brief for that round says that two rounds failed on that kind of mistake and carries the question. Its answer
  goes the way the plan already sets: a wrong unit of work changes through a successor version of the plan, a wrong
  check goes back through acceptance under PWIZ-124, and a wrong approach is rebuilt from one combined brief.
  Questioning the premise never cuts what was asked for, since a cut still needs the user's own words under PWIZ-131.
  It is the author's work in the repair brief, not a review read, and it adds no round to any limit: a successor
  version, a check sent back or a rebuilt approach keeps the round count it had.

  Plans/Executor_Protocol.md owns recognising that two failed rounds share one kind of mistake, through the repeated
  failure signatures it owns under PWIZ-127. Once the right fix is known, PWIZ-127 still moves a repeated mistake to a
  stronger guard.
gui_related: false
gui_classification_reason: It changes the brief of a repair round only; no screen changes.
depends_on: [DL-2623, PWIZ-124, PWIZ-127, PWIZ-129, PWIZ-131]
unblocks: []
acceptance_criteria:
  - "After two failed rounds on one kind of mistake in any repair loop of the build, the next round's brief says so and asks whether the unit of work, the check or the approach is wrong before the same kind of fix is tried again."
  - "Its answer changes the unit through a successor plan version, sends the check back through acceptance, or rebuilds the approach from one combined brief, and it adds no round and cuts nothing."
  - "Where the next review round is the last one a limit allows, as round three of PWIZ-129, the premise is questioned and answered in the repair brief before that round is dispatched. A successor plan version, a check sent back or a rebuilt approach keeps the round count it had."
  - "The Planning Wizard asks no question and sets no setting for this rule."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"The six picks\" and section 4b, rule 5"
preserved_exact_tokens:
  - "attacks the premise"
negative_constraints:
  - Do not try the same kind of fix a third time before the premise has been questioned.
  - Do not use questioning the premise to drop or weaken what was asked for.
  - Do not spend the last review round a limit allows before the premise has been questioned.
owner_hints: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-127, ContractName:Plans/Planning_Wizard.md#PWIZ-129, ContractName:Plans/Planning_Wizard.md#PWIZ-131

### PWIZ-134 - The Plan Sets Up The Basic Checks First And Records Which Further Practices Apply

```yaml
plan_unit_id: PWIZ-134
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Plans/Automated_Testing_System.md#ATS-407 owns the seven basic checks. The planning run makes their setup the first
  unit of the plan, and every unit that adds a feature depends on it. For a new product PWIZ-118 gives a layout, that
  same unit also sets up the layout. A plan for a project whose checks are already set up records them and plans no
  second setup. Plan review names each check that is turned off, and each old fault stays listed as ATS-407 says.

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
  - "The first unit of a plan for a new project sets up the seven basic checks, and every feature unit depends on it. The next plan for the same project plans no second setup."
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
