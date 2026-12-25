# Shard 036: Review order for big work addendum (DL-2616, 2026-12-03)

Source: `Plans/Planning_Wizard.md`

Source lines: L6555-L6770

Source SHA256: `131c82d0bab75c67d2e72b4469a2fddcdffc8aaa4f07c1091006b8d3a23efaec`

---

## Review order for big work addendum (DL-2616, 2026-12-03)

On the evening of 2026-12-02, Jared set the order of the last review for big work in his agent process and added "And I want to make sure nits dont block us." He then chose that the plans the Planning Wizard writes for users carry the same order, by roles, and wrote "The user can specify what models review for these rounds." On 2026-12-04 he chose on card WF21 that the reviewer that finds a lot reads big work once and a different reviewer confirms that its findings were fixed. On 2026-12-16 he limited the review of each piece of work to three rounds in all, across every version and fix, and on 2026-12-19 he dropped the requirement for any one reviewing model. Plans/Decision_Log.md#DL-2616 records his words. This unit adds that order, within his limit, to the verification the plan records under DL-2615. The only earlier change is that the replay of PWIZ-125 and PG-062 no longer runs for a fresh start of the final review, since the final review never starts over.

### PWIZ-129 - Review Limits And The Order Of A Feature Review

```yaml
plan_unit_id: PWIZ-129
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  This unit owns the review limits of every feature the user asks PM to build, big or small, and
  Plans/Models_System.md#MS-110 and the build surfaces refer to it. Each feature gets at most three review rounds in
  all, counted for the feature the user asked for from its first build until it is accepted. Every substantive read
  that judges the work counts: the reads of its units, each Auditor audit and re-audit under MS-110, the wide read,
  the better-way read, each confirmation of a fix and the final review. A judgment of the work's merits is a review
  read whatever it is called, even when it is run or named as QA or a test. A fix, a successor version of the plan, a
  rebuilt approach, a new name or a new build of the same feature keeps the count and never starts it again. Reads
  share a round only when the plan declares them together as one panel before any of them reports, each on work that
  does not change while the panel reads it. A reader added after findings, or a read of changed work, uses the next
  round. The builders' own checks, reruns of deterministic tests, QA and test runs that only run checks already
  defined, the research done before a build, and the replay of PWIZ-125 are not review rounds and keep their own
  scopes. Three is a ceiling, not a target: review stops as soon as its required reads pass, and no rule, stand-in or
  shortage of models adds a round. A stricter limit stays exactly as it is and stops review sooner, such as the
  bounded seal acceptance of PWIZ-028 or the bounds Plans/Decision_Policy.md gives the Auditor's requirements loop
  over the project pack.

  A feature is big when its journey under PWIZ-114 crosses more than one compiled unit of work, or when it crosses a
  contract that PWIZ-111 records as risky. Every other feature is small. A small feature's review starts with one
  lower-cost independent read: a single reader that built none of the work, chosen through the existing model
  selection of Checking finished work under MS-110 and run at its configured effort, never a panel. That read is the
  Auditor's first audit. When it is clean, the review stops there. When it shows a finding that matters, the builders
  repair it and a re-audit in the next round confirms the fix, within the three rounds. When a re-audit cannot show
  whether a fix holds, it answers not shown, and the rule for waiting units applies with the next re-audit in place of
  the final review. With no round left the feature is held as a failed last round. This adds no setting, changes no
  user override and sets no default.

  When the last round a feature may use leaves a finding that matters open, review is over for that feature: no read
  repeats and no reader is added. The Overseer leads the diagnosis from the evidence already captured, which is
  routing under MS-110 and not a review read, and records that evidence. It gives the work back to its author for one
  bounded repair: replacing the tangled layer at its owner, fixing a single shown defect, or retrying a sound
  implementation with a stated testable hypothesis and a measurable stop, and it records the repair and its stop. When
  the diagnosis does not show the cause, no repair is tried and the work stays held. The author reruns the
  deterministic checks and any replay PWIZ-125 requires, but no reader reads that repair, and the fix and its checks
  never sign the feature off. The feature keeps its findings, evidence, status, unresolved blockers and required
  approvals and is reported blocked under PWIZ-128 with its open findings, the Overseer's evidence, any repair made
  after the last round with its check results, and the missing verdict. It is never reported done or passed by
  default. Only a reviewer's pass is limited this way: the user's own decision to accept the feature with findings
  open ends the review, and the feature's summary records that decision in the user's words and lists each open
  finding.

  For a big feature, the plan records the order of its review by roles, never by model.

  A finding matters when it shows a wrong result, a crash, lost work, a security hole, a decision of the user's
  broken, the feature unfinished, or the feature or its look made worse. Only a finding that is shown under PWIZ-126
  and matters can start a fix, call for a confirmation or hold the feature. A fault older than the commit the work
  started from, that no acceptance item and no journey needs, is listed once under PWIZ-126 and never matters here; a
  failed acceptance item or journey matters whatever its cause.

  Round one is the review each unit of work gets while it is built. The plan declares those reads as one panel before
  the build starts, with a reader for each unit that built none of it, so they share one round. Each reads its own
  unit. No other pass of that kind runs over the finished feature. A fix that one of them asks for is confirmed in
  round two.

  Round two runs on the finished feature, on the build that joins its units, after the independent replay of PWIZ-125
  where the feature has a journey that needs one. The plan declares its reads as one panel. The wide reader reads the
  whole feature once, starting from the journey's result where there is one, and hunts for faults. It returns findings
  and gives no verdict. Beside it, the better-way reader reads the feature once for better ways to build it. It gives
  no verdict, never blocks and never calls for a confirmation. A suggestion that is taken becomes work of its own, and
  a big one reaches the user as a choice before the fixes and the final review. Where an acceptance item claims speed
  or memory, the better-way reader also looks for speed and memory gains there and gives each one as numbers measured
  before and after on the same workload and the same computer. A speed or memory number that an acceptance item states
  is held by that item's own check, not by this read. When a fix from round one waits for confirmation, the confirmer
  sits in the same panel. The plan declares that seat before the build, so the confirmer may answer for a fixed unit as
  soon as that unit's accepted checks pass, and the units that wait for it are built on a confirmed fix. It answers once
  for each fix, on that unit as it then stands, and its answers count in round two. Neither the wide read nor the
  better-way read ever runs again.

  A unit that waits for the repaired one starts once the confirmer has answered fixed. When it answers not fixed while
  the feature is still being built, the next fix is confirmed the same way by round three's confirmer, whose seat the
  plan declares before the build too, and that answer counts in round three. Such an early answer runs no part out of
  order. When the answer is not shown, a waiting unit starts if the final review that settles the finding
  cannot come before that unit is built. That is so for a unit of the same feature, and for one that this feature
  waits for. Any other unit waits for that review, or for a small feature's next re-audit. When round three's confirmer also answers
  not fixed, the feature is held as a failed last round.

  The confirmer is given only the findings whose fixes are due and the fixes made for them. For each finding it
  answers fixed or not fixed with PWIZ-126 evidence, or marks it not shown, and it raises nothing else; anything else
  it hands in is listed and starts no fix. Only a finding marked fixed with evidence closes. A finding marked not
  shown closes nothing and starts no fix, and the final review settles it. A finding from round two that is shown and
  matters, and a finding answered not fixed, become fixes before round three. The model that did the wide read never
  makes a fix for one of its findings.

  Round three is the final review and gives the verdict. The plan declares its panel together on the fixed build. The
  two verdict reviewers, two different models, each read the whole feature, including every fix made since round two,
  and each gives a verdict. They also settle any finding the confirmer marked not shown. When a finding of the wide
  read that is shown and matters, or a finding answered not fixed, waits for confirmation, the confirmer sits in the
  same panel and answers for it as in round two. The feature passes when neither verdict reviewer leaves a finding
  that matters open and every finding due for confirmation is closed as fixed with evidence.

  Small findings never block. Findings about style, naming or structure and unproven what-ifs are listed once under
  PWIZ-126. What an earlier reader of the feature listed as not blocking is handed to later readers as already listed,
  and they do not raise it again. A repeat starts no fix and no round.

  When rounds one and two fail on one kind of mistake, the premise is questioned under PWIZ-132 before round three is
  spent, so the last round reads what that question decided. The question belongs to the repair brief; it is not a
  review read and adds no round.

  Round three is the last. No round starts after it: no fresh start of the final review, no repeat of any read, no
  review of a redesign and no reader added after its findings. If every finding still open needs made-up or impossible
  input, the feature passes and each finding is recorded with its reason. If a finding that matters is still open,
  every finding stays recorded and the feature is held as a failed last round, as set out above.

  A feature that crosses a risky contract under PWIZ-111 waits for the user's yes to the final review's result only
  where the user has turned on an approval of Plans/human-in-the-loop.md that covers it, and it waits at that
  approval's decision point. Approvals stay off by default, as Plans/human-in-the-loop.md#HITL-014 says. Whenever no
  approval covers that result, even if other approvals are on, the feature finishes without the user's yes. Its
  summary says in plain words that the feature touched something risky and why it finished without that yes. For
  example, "This feature touched something risky. It was finished without your yes because no approval was set for
  this step." No part of this order depends on a person deciding mid-run, as Plans/Decision_Policy.md section 4
  requires.

  No model gives a verdict on its own work. In the final review, every unit of the feature, fixes included, is read by
  at least one verdict reviewer that built none of it. Nobody confirms a fix it built. The model chosen as wide reader
  never confirms or gives a verdict, even as a stand-in. A stand-in that did the wide read in its place may still
  confirm under the other rules. No model holds two seats of a pair: the two verdict reviewers, or the confirmer and a
  verdict reviewer in the same round. Each role has a stand-in that takes its seat when the role's model is
  unavailable or barred by these rules, as when the user picks one model for both verdict reviewers. When the user's
  models are too few for these rules, as with a single model, fresh sessions of the available models take the seats
  and the feature's summary says which rule could not be met. No role requires any particular model.

  The plan names the roles, the wide reader, the better-way reader, the confirmer and the two verdict reviewers, and a
  stand-in for each, never a model. In the one Default models list of Plans/Settings_System.md#SSYS-077, the user
  opens the advanced Review roles list under Checking finished work. It starts collapsed. The user can choose a
  different model for each role and each stand-in. Each override starts blank and shows the model and depth it
  inherits from Checking finished work. If that job is blank too, it follows Everyday model under MS-109. Clearing an
  override restores inheritance. The same stand-in and independence rules apply to chosen and inherited models. No
  reader reviews its own work.

  Plans/Settings_System.md owns how the list offers these choices. The Planning Wizard asks no question about them
  under PWIZ-115. Plans/Models_System.md owns how each role resolves to a model under the Auditor Model of MS-110 and
  owns the Auditor's audit-to-repair loop that runs this order. A role left with no usable model leaves the work
  blocked as MS-109 says, never passed. The gates for user projects in Plans/Progression_Gates.md own the check that
  each part ran in order. The plan's verification section records this order with Stage 4 of PWIZ-123. The Planning
  Wizard's own audits of plan text keep the bounded review of PWIZ-028.
gui_related: true
gui_classification_reason: The plan and feature summary name the roles. Settings shows their overrides and inherited models under Checking finished work.
depends_on: [DL-2616, PWIZ-111, PWIZ-114, PWIZ-115, PWIZ-123, PWIZ-125, PWIZ-126, PWIZ-128, HITL-014]
unblocks: []
acceptance_criteria:
  - "For each feature whose journey crosses more than one compiled unit or that crosses a risky contract under PWIZ-111, the plan records at most three review rounds: round one, the units' own reads declared before the build as one panel; round two, after any PWIZ-125 replay the feature needs, the wide reader's single read with the better-way reader once beside it and the confirmer for any fix from round one, which may answer for a fixed unit as soon as that unit's accepted checks pass; and round three, the final review by two verdict reviewers that gives the verdict, with the confirmer for any fix still due for confirmation."
  - "A small feature's review starts with one lower-cost independent read through the existing selection of Checking finished work at its configured effort, never a panel, and stops at once when that read is clean. Its reads, Auditor re-audits included, stop at three review rounds in all under this unit, and running out of rounds never certifies the feature. No setting, user override or default is added."
  - "PWIZ-129 is the one owner of the review limits of every feature. MS-110 and F3-396 refer to it and state no limit of their own."
  - "When the last round a feature may use fails, no reader is added. The Overseer diagnoses from the captured evidence and records it; the author makes one bounded repair, the tangled layer replaced at its owner, a single shown defect fixed, or a sound retry with a testable hypothesis and a measurable stop, that only deterministic checks follow; a cause that is not shown stays held, reported blocked under PWIZ-128."
  - "A judgment of the work's merits counts as a review read even when it is called QA or a test. Deterministic reruns, QA and test runs of defined checks and pre-build research keep their own scopes. PWIZ-028 and the requirements loop of Plans/Decision_Policy.md keep their stricter bounds unchanged."
  - "The verification section records the order with Stage 4 of PWIZ-123. The gate refuses a review that misses a required part, runs the parts out of order or runs a review round after the third."
  - "Every read that judges the feature counts toward the three rounds, including the units' reads, the wide read, the better-way read and every confirmation. Reads share a round only when the plan declared them together as one panel before any of them reported; a reader added after findings, or a read of changed work, uses the next round. The builders' checks, deterministic reruns and the PWIZ-125 replay use no round."
  - "A fix, a successor plan version, a rebuilt approach, a new name or a new build of the same feature keeps the feature's round count. No stand-in, fresh session or shortage of models adds a round."
  - "An accepted suggestion from the better-way reader becomes work of its own. A big suggestion reaches the user as a choice before the fixes and the final review. For an item that claims speed or memory, the reader looks for gains and gives before and after numbers for each gain on the same workload and computer. The item's own check still holds its target."
  - "The confirmer answers only on the findings whose fixes are due and their fixes, with fixed, not fixed or not shown, in the round after the fix: round two for fixes from round one, round three for fixes from round two. No read repeats."
  - "A unit whose fix from round one passes its accepted checks is confirmed before a unit that waits for it starts, and that answer counts in round two: the feature still has at most three rounds, and no fix is confirmed twice. Wrong: three pages are built on the repaired address check, and the confirmer then finds that it still lets a wrong address through."
  - "The confirmer cannot show either way whether the fix of the address check holds. A page of the same feature that waits for it starts, and the final review settles the finding. The sign-up of another feature waits for that review, unless a later unit of this feature needs the sign-up: then it starts too. Wrong: the page waits for the final review, and the final review waits for the page."
  - "The re-audit of a small feature in round two cannot show whether the fix holds: it answers not shown, a unit that waits starts as that rule says, and the re-audit of round three settles the finding. Wrong: the feature is done because nobody said not fixed, or the waiting unit has no answer."
  - "The re-audit of a small feature in round three answers not shown: the feature is held as a failed last round. Wrong: a fourth read, or a pass."
  - "The model that did the wide read makes none of the fixes for its findings. The confirmer must show PWIZ-126 evidence for both fixed and not fixed. Fixed closes the finding, not fixed sends it back for a fix, and not shown closes nothing and starts no fix."
  - "In round three both verdict reviewers read the whole feature, including every fix made since round two, and settle every finding the confirmer marked not shown. The feature passes when neither has an open finding that matters and every finding due for confirmation is closed as fixed with evidence."
  - "The plan names the wide reader, the better-way reader, the confirmer, the two verdict reviewers and a stand-in for each, and names no model; the models come from the one Default models list of SSYS-077, a blank role uses the model of the Checking finished work job of MS-109, which follows MS-109's own rule when it is blank too, and the wizard asks the user nothing about them. No role requires any particular model."
  - "Only a finding with PWIZ-126 evidence that shows a wrong result, a crash, lost work, a security hole, a decision of the user's broken, the feature unfinished, or the feature or its look made worse starts a fix; findings about style, naming or structure, unproven what-ifs, an old fault that no acceptance item and no journey needs, which PWIZ-126 lists once, findings already listed as not blocking and the better-way reader's suggestions never block or start a round, while a failed acceptance item or journey stays open whatever its cause."
  - "No model gives a verdict on work it built or confirms a fix it built, the model chosen as wide reader never takes the confirmer's seat, no model holds both seats of a pair, and too few models leave fresh sessions in the seats with the summary naming the unmet rule."
  - "If the user chooses the primary wide reader for the confirmer's seat or either verdict seat, an eligible stand-in takes that seat when available. The primary wide reader cannot take those seats as a substitute or give a verdict even when the wide read found nothing. A different model that stood in for the wide read may still confirm if otherwise eligible."
  - "When rounds one and two fail on one kind of mistake, the premise question of PWIZ-132 is answered in the repair brief before round three is dispatched, and it adds no round."
  - "At the end of round three, findings that need made-up or impossible input alone let the feature pass with their reasons recorded. If the user accepts the feature with findings open, the review ends and the summary records the decision in the user's words and lists each open finding."
  - "When the units' reads, the wide read and the final review each find a real fault, rounds one, two and three are the only rounds: no fourth read, no fresh start of the final review and no read of a later fix runs. A real finding still open after round three stays recorded; its author may fix it and rerun the deterministic checks and any PWIZ-125 replay, and the feature is reported blocked under PWIZ-128 with its open findings and its missing verdict, never done, unless the user accepts it with findings open."
  - "With approvals off by default or only an unrelated approval on, a risky feature finishes without waiting and its summary says in plain words that it touched something risky and finished without the user's yes. With an unrelated approval on it explains that no approval was set for this step. With a covering approval on, the feature waits for the user's yes to the final review's result at that approval's decision point under Plans/human-in-the-loop.md."
  - "Open Review roles under Checking finished work, choose distinct models for all five roles and their five stand-ins and reload. Each choice survives. Clear any override and it again shows the model and depth inherited from Checking finished work, following Everyday model under MS-109 when both are blank. The seven main settings stay seven."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2616
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, section 2 bullets \"The review order for big work\" and \"Less Astra, and one review rule everywhere\" (card WF21), section 4 (level two for Feature and Risky work) and section 4b, rule 5 (what matters); SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161"
  - "/mnt/Cursor/agent-reports/v1/writers/vm.t3-97774136/cards/vm.t3-97774136--WIZ-REVIEW-ORDER.json (Jared answered option A); SHA-256 35abd4e183e8ba6436a5e073bb05fd3ff44954236e0b34adedf85bc7742db792"
  - "pm-mail 1209172123-a802 (opus-typed-decisions, 2026-12-09): option B for the yes that ends risky work, decided under Plans/Decision_Policy.md section 2"
  - "pm-mail 1216162505-d713 (codex-worknode-synthesis, 2026-12-16): Jared directed three review rounds total across all versions and fixes of the same work"
  - "pm-mail 1219195932-2ef1 (codex-worknode-synthesis, 2026-12-19): Jared's words dropping the Sol review requirement, 19:58Z"
  - "/mnt/Cursor/Agent-Guides/review-rounds.md, the shared rule for the limit of 2026-12-16 and the removal of 2026-12-19; SHA-256 59c07ecd4463424a8a10eac4421d0e7f269917a118e7dad453dc02e6c585845e"
  - "pm-mail 1219231201-67fb (codex-worknode-synthesis, 2026-12-19, D863): users' plans follow the three-round limit and the fresh start of the final review is withdrawn"
  - "pm-mail 1220063031-091c (codex-worknode-synthesis, 2026-12-20, D1070): every feature of a user's build shares the ceiling under one owner; small work starts with one lower-cost independent read; a failed final goes to diagnosis, never an extra reader"
  - "T3 message from codex-worknode-synthesis (2026-12-20, D1071): the Overseer leads that diagnosis and records the evidence, the repair and a measurable stop; the first read uses existing selection and configured effort; heading Review limits and the order of a feature review"
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card plan-rules (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--plan-rules.json), rule 4: a repair is confirmed before anyone builds on it.'
preserved_exact_tokens:
  - "wide reader"
  - "better-way reader"
  - "confirmer"
  - "verdict reviewers"
negative_constraints:
  - Do not name a model in the plan's review order, require any particular model for a role, or ask the user which model reviews.
  - Do not start the final review over, run a fourth review round, or reset the round count for a fix, a new version, a new name or a rebuild.
  - Do not leave the wide read, the better-way read or any confirmation out of the three-round count, and do not repeat any of them.
  - Do not let fixes made after round three, or their deterministic checks, sign the feature off.
  - Do not give the confirmer's seat to the model chosen as wide reader or to a model that built one of the fixes it confirms.
  - Do not assign the model chosen as wide reader to the confirmer's seat or either verdict seat, even as a stand-in.
  - Do not let a finding already listed as not blocking, or a suggestion of the better-way reader, block a later round.
  - Do not make a risky feature wait for a person while the user's approvals are off.
  - Do not add a reader, a read or a round after the last round a feature may use, even to diagnose a failure.
  - Do not add a model setting, change a user override or set a default for the first read of a small feature.
  - Do not treat a judgment of the work's merits as QA or a test to keep it out of the count.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2616, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Settings_System.md#SSYS-077, ContractName:Plans/Models_System.md#MS-109, ContractName:Plans/Models_System.md#MS-110, ContractName:Plans/human-in-the-loop.md#HITL-014, PolicyRule:Decision_Policy.md§4
