# Shard 036: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Progression_Gates.md`

Source lines: L3766-L3992

Source SHA256: `5066c2722ca2977a570823a8555e1e23bd0ff5a57c6b6e3f705116ccbff622e2`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds in a user's project. This addendum defines the gate for walls, independent replay, the diff audit, comments and documents, and evidence for blocking findings. It creates no WorkNodes, NodeSeeds or build tasks.

### PG-062 - User-project build practice gate

```yaml
plan_unit_id: PG-062
unit_type: requirement
status: accepted
owner_doc: Plans/Progression_Gates.md
canonical_text: >-
  The Verifier runs this gate on work Puppet Master builds for a user, within PG-017's scope boundary. Checks 1, 3,
  4, 5 and 6 govern the applicable WorkNode's completion. The diff audit runs before the Verifier accepts TestRunReceipts
  for the change. Check 2 applies when the feature's PWIZ-114 journey crosses more than one compiled WorkNode. It runs on the joined
  build before the feature is marked done. The WorkNode selected under Plans/Plan_To_Node_Compilation.md
  carries the journey binding and its evidence. Evaluate the replay's PASS or non-pass at feature completion only.
  Each individual WorkNode can finish from its own checks independently of that replay. When compilation merges
  the journey into one WorkNode, check 2 is inapplicable and the journey remains an accepted check of that
  WorkNode, with its assertions unchanged, counts for that WorkNode's completion and needs no separate replay. Use EP-101, EP-104 and EP-106
  for the existing verification
  handoff. Its result is available to package, seam and lane progression (PG-021, PG-022 and PG-023). The
  feature-seam overseer still judges cross-package integration. GATE-005 (PG-028) still owns completion evidence,
  GATE-010 (PG-031) still owns wiring validation, and GATE-011 (PG-033) still owns traceability. A green repo-local
  run-gates result supplies no result for this gate.

  The gate records a separate machine-readable state for each of its six checks, with the evidence or the reason
  the plan makes that part inapplicable. The Verifier applies PG-018: only PASS allows normal progression. The
  wall check can pass as inapplicable when the Verifier confirms the plan declines the layout. Its compatibility check with earlier saved data and older clients runs all the same. At feature
  completion, check 2 can pass as inapplicable only when the accepted compile places the feature, or its journey,
  in one WorkNode, where a former journey is an ordinary check of that unit. A feature spanning multiple compiled
  WorkNodes needs its required journey and, while that journey crosses more than one compiled WorkNode, its
  joined-build replay. If either is missing, check 2 stays non-passing for that feature. A sibling that does not carry the binding can record replay as inapplicable for its own WorkNode.
  The Verifier records each reason for inapplicability. This records no test run. An applicable check that could
  not run remains a blocking non-pass for normal progression.

  1. Wall check. Apply PWIZ-118's recorded layout, limited to new and touched features in an existing project. The
  shared place holds only types and contracts and imports neither side, and both sides may import it. An import
  into the shared place from either side fails. An import straight across the wall fails, direct or passed along
  through a re-export, types included. Each failure names the right owner. A unit that needs something across the
  wall goes through the shared place or asks at run time; the plan records that decision and its reason, and the
  record grants no import.
  Each wall check ships with the failing example and legal neighbour the plan names. For each action the plan
  says runs away from the part that draws, drive it and observe where its handler ran: a handler placed on the
  drawing part on purpose fails, and an allowed call across the wall still passes. Where features are found by
  reserved file names, a missing piece or a name used twice fails the build with a message. A hot-path file fails
  on the slow things the plan's check bans there. Check the single writer for each piece of saved or shared state. When the project has earlier saved data or
  a prior persisted format, load that data or a representative prior-format fixture and record the result. When none
  exists, record that reason for this compatibility check and continue the applicable wall checks. Where the plan names older
  clients or older data a contract still supports, run one request and one saved record of each supported version
  through the new build. Each still gets its stated answer. A handful of scripts or simple command-line tool for which the plan declines the layout gets no wall
  machinery. It still owes the compatibility check when it has saved data or a supported older client.

  2. Independent replay. Run PWIZ-125's independent replay on the single WorkNode that carries the PWIZ-114
  feature journey's compiled check binding under Plans/Plan_To_Node_Compilation.md. A fresh Verifier session that
  built none of the feature's units runs it on that WorkNode's final build after the builders finish and the
  completed outputs of all sibling WorkNodes of that feature are joined. It runs before the final review's reviewers
  read and again after any later change to that build. The TestRunReceipt identifies the journey check, the final build by its commit, or by the fixed identity PWIZ-128 gives a project not under Git, and every joined sibling
  output. A replay of an earlier build supplies no pass. Cover the plan's relevant roles, failure paths, retries
  and timing, or the journey's own action, result and second look when the plan names none. The feature summary records when the fresh session used the same model because only one model was
  available. Author self-checks and green unit checks alone cannot pass. If a required capability is truly absent,
  record ATS-004's test capability blocker and the non-terminal blocked result under ATS-027, and keep both for
  normal progression. An exact ATS-005 exception, as PWIZ-117 and PWIZ-125 specify, may settle the affected work
  only through the owning exception path once the rest of the work is done, with EP-1120 for a Goal-bound
  Workflow, and supplies no passing receipt, passing replay or ordinary verified transition.

  3. Diff audit. Deterministically check every builder change before accepting test receipts. Fail an edit to a
  protected test harness or helper, meaning a file the plan names that PWIZ-124's accepted checks run through, or to
  any other file a check is judged by, as PG-063 pair 3 lists them, an
  assertion weakened or skipped, an error check disabled, or a new silencing switch. A lint suppression, type-checker
  ignore, compiler warning allowance, test skip or expected-failure marker is a silencing switch; a formatter switch
  is not. A planned change of this kind passes only when the frozen plan names the change, its affected check
  and its place under PWIZ-119. The PWIZ-124 session that accepts checks must be independent of the builder
  and approve the change before the build. For a planned silencing switch, also match the unit's named line or
  setting to the frozen entry for its file or path and scope. A change the plan named that this session did not
  approve still fails. If a listed
  silencing switch is refused before the build, remove it from the unit through a successor version under PWIZ-119
  before building the unit and fix the code. If a switch asked for during the build is refused, remove the line and
  fix the code. A change asked for during the build passes only when the session that accepts checks under PWIZ-124,
  not the builder, accepts the exact change
  before receipts are accepted, and the receipt records who accepted it. Any change to what an accepted check
  proves, including through its harness or helper, goes through that acceptance again. A silencing switch also
  needs that session's decision that the rule it silences is faulty, pedantic or style-only at that place. For a
  planned switch the decision is made where the plan's checks are accepted, and the plan says why the rule is wrong
  there. Naming a switch alone admits nothing, and a switch that hides a real fault, such as an unawaited save, is
  refused. A during-build approval is recorded with its unit and the feature's summary, and the frozen list stays
  unchanged. Bound rule fixtures keep ATS-401's protection. The Verifier consumes the existing successor-plan route
  for that fixture. Changes that leave
  the checks intact pass.

  4. Comment and document check. Judge what the build adds to the user's project under PWIZ-121 and SSYS-078. In
  the default mode apply the kept kinds, with no public API doc comment kept. A legal or license header stays whole,
  and a one-line copyright notice is a legal header. A comment on behaviour forced by an outside dependency,
  platform, vendor or protocol, or an issue or RFC link explaining a constraint, stays only when it carries an http
  or https link to a source outside the project's repository, and only the sentence that carries the link stays.
  The project's own files, issues and pull requests are not outside sources. A second sentence beside a linked
  comment is an ordinary comment, and a surprise in the project's own code is never a kept kind. Tool-read lines,
  such as a formatter switch, text the program prints and strings are not comments. A file the comment check cannot
  read is recorded as not checked, never as clean, and the check does not pass. In the published-API mode, also allow doc comments
  that define a public function's API contract, only inside the project's declared published-API paths. In off mode
  skip the comment inspection for that project. The document check and the diff audit, including silencing
  switches, apply in all three modes. Leave the user's
  pre-existing comments alone unless the work order asks for cleanup. A requested cleanup passes only when a listing
  of the whole scope the user asked to clean shows nothing more to remove and no code file in that scope is left
  unchecked or skipped. Fail a change that adds a document file its
  unit does not name under PWIZ-121. A unit names only feature-map entries and driver files under PWIZ-117 and
  ATS-402 and documents the user's request asks for as part of the product, never Puppet Master's own planning and
  run records.

  5. Evidence presence. Before an Auditor finding can block or start a repair loop, check that it carries one of
  MS-200's three evidence kinds. Exclude a claim without evidence from blocking and repair. This check passes when
  unsupported claims have been excluded from blocking and repair. The role that accepts findings into the repair loop
  decides whether the evidence shows the claimed consequence, as MS-200 specifies.

  6. Reuse. Run PWIZ-130's two checks on the change. The must-call check takes each entry of the request's list
  (Plans/Plan_To_Node_Compilation.md#PNC-042) and names each one the change does not call. The copy check names both
  places of each near-copy with its mark. Its settings are protected like a harness under check 3. A copy that stays
  is recorded here with its mark and the yes of the session that accepts checks. A file the copy check cannot read is
  recorded as not checked and does not fail the check.
gui_related: false
gui_classification_reason: The gate produces machine-readable verification evidence and defines no visual surface.
depends_on: ["DL-2615", "PG-017", "PG-018", "PG-021", "PG-022", "PG-023", "PG-028", "PG-031", "PG-033", "PWIZ-114", "PWIZ-117", "PWIZ-118", "PWIZ-119", "PWIZ-121", "PWIZ-123", "PWIZ-125", "PWIZ-126", "ATS-004", "ATS-005", "ATS-027", "ATS-401", "SSYS-078", "EP-1120", "PWIZ-124", "PWIZ-128", "PWIZ-130", "PNC-042"]
unblocks: []
acceptance_criteria:
  - "Register a second app feature through the framework route, or through reserved names in a fixture with no framework route. The wall evidence passes an import from the shared place, fails direct and re-exported cross-wall imports of values and types and an import into the shared place from either side, and names the owner in each failure. Each wall check has a failing example and a legal neighbour."
  - "Drive the same heavy action with its handler on the drawing thread and on the allowed worker. Its wall evidence fails the first run and passes the second. Verify one writer per piece of saved or shared state and read old saved data, or a representative prior-format fixture, through the build. In a new product with no earlier data, the evidence records why that comparison does not apply. Where the plan names a supported older client, its request still gets the stated answer, and a build that drops that version fails."
  - "Run the gate on a simple CLI whose plan declines the layout and on an existing app with an untouched legacy feature. The wall evidence gives the CLI's reason and shows no wall machinery was added, and confines the existing-app check to new and touched features."
  - "Join two separately green units with a broken integration. The independent replay catches the break on the joined build and keeps the feature open while both units keep their own results, including a re-open and a two-client case that reads the expected state on the second client and detects wrong routing, stale state or duplicate effects."
  - "Before enabling independent replay by default, demonstrate both paths in an ordinary user project. With one model, run the journey in a fresh session after the build and verify the feature summary identifies the same model. Remove a required capability and verify the ATS-004 blocker and non-pass. An ATS-005 verification exception never produces a passing receipt or passing replay."
  - "Submit new lint-off, test-skip and expected-failure lines, a weakened assertion, a disabled error check, a protected helper edit and an edited list of old faults. The diff audit rejects each before accepting receipts. It fails a switch the plan named that the check-accepting session did not approve, refuses a named switch that hides an unawaited save, does not flag a formatter switch, accepts a switch whose silenced rule the check-accepting session judged faulty, pedantic or style-only at that place, in the frozen plan or during the build with that session's identity recorded, and accepts ordinary code changes that leave checks intact. A switch added during the build without non-builder approval fails."
  - "Run a normal build with a planted disallowed comment and a notes file its unit does not name. Check both failures, then check the clean build, a requested README or plan export its unit names and the named feature-map and driver files. Each allowed file passes. Confirm pre-existing comments are left alone and the stored plan remains available."
  - "On work bound to the default rule, add a constraint comment linking an outside RFC, one linking the project's own issue, a one-line copyright notice and an unnamed notes file. The gate keeps the RFC sentence and the copyright notice and rejects the own-issue comment and notes file. Set the project rule to off and repeat the same changes on work bound to that choice. Observe the Verifier skip comment inspection, reject the notes file in the document check and run the diff audit."
  - "Give the gate a blocking claim without evidence on an otherwise clean candidate. Check that no repair begins, check 5 records PASS and the candidate progresses. Give it a claim with an unrelated command result and verify that the presence check lets the judge examine it and the MS-200 judge rejects it. With a clean audited change, verify no blocking finding is produced."
  - "Run the gate on a change that leaves out a listed call, on one that adds a near-copy, and on a clean one. Check 6 fails the first with the entry and the second with both places and the mark, and passes the third. With an accepted copy recorded, the second passes."
  - "Observe the six machine-readable states for a passing candidate and a candidate with an applicable non-PASS check. The Verifier progresses the first and blocks the second while preserving that check's state."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: progression_gate_drift
reasoning_tier: high
context_scope: progression_gates
implementation_surfaces: ["Plans/Progression_Gates.md"]
node_compile_hint: {mode: constraint, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A4, A6, A7, A11 and A8"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "PASS"
  - "TestRunReceipts"
  - "joined build"
  - "legal neighbour"
  - "test capability blocker"
  - "blocked"
  - "silencing switch"
  - "published-API paths"
  - "Evidence presence"
negative_constraints:
  - "Do not count a required replay that did not run as passed."
  - "Do not use a builder's own run as the independent replay."
  - "Do not accept a builder's self-approval for a diff-audit exception."
  - "Do not let an unsupported Auditor claim block or start repair."
owner_hints: ["Plans/Progression_Gates.md", "Plans/Executor_Protocol.md", "Plans/Automated_Testing_System.md", "Plans/Models_System.md", "Plans/Settings_System.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Progression_Gates.md#PG-017, ContractName:Plans/Progression_Gates.md#PG-018, ContractName:Plans/Progression_Gates.md#PG-021, ContractName:Plans/Progression_Gates.md#PG-022, ContractName:Plans/Progression_Gates.md#PG-023, ContractName:Plans/Progression_Gates.md#PG-028, ContractName:Plans/Progression_Gates.md#PG-031, ContractName:Plans/Progression_Gates.md#PG-033, ContractName:Plans/Progression_Gates.md#GATE-005, ContractName:Plans/Progression_Gates.md#GATE-010, ContractName:Plans/Progression_Gates.md#GATE-011, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Planning_Wizard.md#PWIZ-123, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Automated_Testing_System.md#ATS-401, ContractName:Plans/Automated_Testing_System.md#ATS-402, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-104, ContractName:Plans/Executor_Protocol.md#EP-106, ContractName:Plans/Models_System.md#MS-200, ContractName:Plans/Settings_System.md#SSYS-078, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Planning_Wizard.md#PWIZ-130, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042

### PG-063 - Thirteen pairs the user-project gate must tell apart

```yaml
plan_unit_id: PG-063
unit_type: requirement
status: accepted
owner_doc: Plans/Progression_Gates.md
canonical_text: |-
  The gate for user projects is trusted only after it tells these thirteen pairs apart. Each pair has one bad case it must refuse for the named reason and one good case it must let through. Both run through the same gate a real project uses, on a project of each kind the release claims to support. The gate runs all pairs again when its own code, a tool version or a rule it applies changes. A pair the gate cannot run yet is reported as not run and keeps the gate from being called ready for that kind of project. A pair that does not exist for a kind, such as a feature switch in a command-line tool, is reported as not applicable with its reason and does not count against it.

  PG-062 and the units named below own the rules. This unit adds the rules marked "New" because no other unit states them for a user's project.

  1. No real test. Bad: a required run executed no test, compared nothing, or its tool answered "not checked". Good: a library without a screen shows its screen checks as not applicable while its own tests run and pass. New: a required test run counts only when it reports how many tests ran, that number is above zero, and each accepted check ran by its id. ATS-028 already keeps a run without tests from showing green.
  2. Borrowed approval. Bad: an approval past its end date, or one given for another item. Good: a current approval lets its own item through, and that item still shows no pass. Rule: ATS-005.
  3. Changed judge. Bad: a change edits a test helper, a lint setting, a saved list of old faults, an expected picture or output, a build-server input or the bound of a model without a yes, or adds a second such edit beside an approved one. Good: the same edit with the yes of PWIZ-119 or of the PWIZ-124 session, followed by a fresh run. New: PG-062's diff audit protects all of these files, not only harnesses and helpers. The gate reads every one of them from the base commit, with two exceptions, each bound to the exact bytes: the edit that yes names, and what ATS-407's setup adds where the project had none, a check's first list of old faults included. ATS-407's checks are judged this way too.
  4. Impossible state. Bad: a finished job starts again, an operation has an effect the plan does not state, a model can never reach a named state or gets stuck, or a proof rests on conditions that cannot occur. Good: every legal path of the plan's state table runs on the real build with the stated result. Rules: PWIZ-111 and ATS-406.
  5. Weak test. Bad: a wrong version survives, an input that once failed is gone from the tests, or a user journey runs against a stand-in. Good: the test fails the wrong version, the old failing input is still there, and a fresh session reads the saved result. New: generated-input checks print their seed, and each failing input is kept in its smallest form and runs in every later run. Rules: ATS-403, ATS-406 and PWIZ-124.
  6. Crossed wall. Bad: an import passes a wall through another file, work runs on the drawing thread that may not, or code for an old format stays although nothing calls it. Good: both sides use the shared place, and data saved by the earlier version opens. New: a unit that replaces a path removes it, and an unused leftover fails unless the plan names who outside the project still uses it. Rules: PG-062 check 1 and PWIZ-118.
  7. Hidden chance. Bad: two runs of the same recorded order give different results because code reads the real clock or an unseeded random number, or because the order of work or a fault of the network or the disk is left to the machine. Good: the recorded order shows the failure before the fix and exactly one saved effect after it. New: where ATS-403 calls for a replay, time, chance, the order of work and faults of the network and the disk come in through places the test controls. The recorded order is run twice, and a failing one is kept in its smallest form and runs in every later run. Code without a planned replay owes none of this.
  8. Wrong build. Bad: the tested files had unsaved changes, or the result belongs to another commit, another platform or an older build of a part it uses. Good: matching evidence from a project in Git and from one outside Git. Rules: ATS-404 and PWIZ-128.
  9. Swapped fault. Bad: a new fault is hidden by removing an old one from the list, so the count stays the same. Good: untouched old code passes while a new fault in changed code fails. New: each old fault in an existing project is listed by its check, rule, file and line text. It counts as old only while it is in the list and that line is still in the base commit. Each entry counts once, so a second copy of the same line is a new fault. Both versions of a file are laid out by the project's formatter first, where it has one, and then compared without spaces and line breaks. An entry follows its line within the file and its file through a rename, so a change that only moves or formats the line keeps it old. A difference between two builds counts as old only for the built file it is listed with. The entry also says how many places of the file differ. More places than that are a new fault.
  10. Lost gate. Bad: after a change of provider, computer or session, or after a resume, a unit finishes without a gate result. Good: the same unit gets the same checks on the new one and says where they ran. New: the list of required checks belongs to the WorkNode, not to the session, and completion compares results with that list.
  11. Broken switch. Bad: the product fails with a feature switch off, going back loses data, or a switch is past its end date. Good: both paths work, and owner, default, end date, return and removal are on record. Rule: ATS-406.
  12. Words as proof. Bad: a contract exists only as text, or a note is handed in as evidence. Good: a declared check or proof file that ran, with charts made from the table the code uses. Rules: PWIZ-121 and PWIZ-124.
  13. Repeated mistake. Bad: a changed prompt or rule makes results worse, or a mistake made twice is answered with another sentence. Good: a check that fails on the real earlier mistake and passes on its neighbour. New: when the product itself contains prompts or model rules, a change to them runs on a set of examples its author has not seen, before and after. Rule: PWIZ-127.
gui_related: false
gui_classification_reason: Qualifies the gate with planted cases and adds machine-readable results only.
depends_on: ["DL-2640", "PG-062", "PWIZ-111", "PWIZ-118", "PWIZ-119", "PWIZ-121", "PWIZ-124", "PWIZ-127", "PWIZ-128", "ATS-005", "ATS-028", "ATS-403", "ATS-404", "ATS-406", "ATS-407"]
unblocks: []
acceptance_criteria:
  - "Run all thirteen bad cases one at a time, each with that one fault only. Each is refused, and the result names the reason of its own pair. Run the thirteen good cases. Each passes or, for pair 2, goes on without a pass for the excused item."
  - "Take out the rule behind one pair and run all pairs. That pair's bad case is let through and the other twelve keep their results, which shows the pair tests its own rule."
  - "Run the pairs on a command-line tool, on a website with saved data and on a service with retries, in at least two languages. A case that does not exist for one of them is reported with its reason and not as passed."
  - "Run a required test command that exits 0 after running no test. The gate refuses it. Run the same command with one real test and it passes."
  - "In an existing project with three listed old faults, remove one from the list and add a new one elsewhere. The count is unchanged and the gate refuses the new fault by file and line. Fix an old fault and the gate passes with two left."
  - "In the same project, format and move the line of an old fault. The gate passes. Copy that line and the gate refuses the copy."
  - "In the same project, list a built file whose two builds differ in one place. The gate passes while they differ in one place. Let them differ in two places of that file and the gate refuses it by the file."
  - "Approve one new expected picture. The gate passes with it. Change a second picture, or one more byte of the approved one, in the same commit without a yes. The gate refuses that edit by name. In a project without a formatter, the setup's own format settings are used, and a later unit that edits them is refused."
  - "Drop the connection at a recorded point of a planned replay. Both runs of the recorded order give the same result. Leave that fault to the machine and the pair is refused as hidden chance."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: progression_gate_drift
reasoning_tier: high
context_scope: progression_gates
implementation_surfaces: ["Plans/Progression_Gates.md"]
node_compile_hint: {mode: constraint, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2640"
  - "/mnt/Cursor/share/t3-code/2026-12-15-quality-defaults/README.md, 'Thirteen adversarial acceptance pairs from the independent review'; SHA-256 71f54d2a51b36406f4cb59d5e800781c699b604aa7274125a9fa8889f6aa9f91"
preserved_exact_tokens:
  - "not checked"
  - "not run"
  - "base commit"
negative_constraints:
  - "Do not call the gate ready for a kind of project on which a pair that exists for it did not run."
  - "Do not judge a change by settings the change itself brings, beyond the two exceptions of pair 3."
  - "Do not count an exit code of 0 without tests as a pass."
owner_hints: ["Plans/Progression_Gates.md", "Plans/Automated_Testing_System.md", "Plans/Planning_Wizard.md", "Plans/Executor_Protocol.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2640, ContractName:Plans/Progression_Gates.md#PG-062, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-127, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-028, ContractName:Plans/Automated_Testing_System.md#ATS-403, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Automated_Testing_System.md#ATS-406, ContractName:Plans/Automated_Testing_System.md#ATS-407
