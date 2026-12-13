# Shard 017: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Plan_To_Node_Compilation.md`

Source lines: L2610-L2803

Source SHA256: `8658ec1ac4f5d30dc251c494f93d23ff1c94b20c5b1a44062bd84bee79edb28d`

---

## Build practices addendum (DL-2615, 2026-12-02)

Plans/Decision_Log.md#DL-2615 records Jared's 2026-12-02 request that the build practices be Puppet Master defaults for the software it builds for users. Plans/Planning_Wizard.md#PWIZ-113 to #PWIZ-128 say what the plan records. This unit says what each compiled unit of work carries from it. It creates no WorkNodes, NodeSeeds, executable queues or build tasks.

### PNC-040 - Build practices and evidence on each compiled request

```yaml
plan_unit_id: PNC-040
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts WorkNodeRequest records (PNC-013) from a plan that carries the Planning Wizard's
  build-practice records (Plans/Planning_Wizard.md#PWIZ-113 to #PWIZ-128), each request binds the following.

  Bind the feature folder from the plan's layout (PWIZ-118) or the plan's record that the layout does not apply.

  Each request is small and independently verifiable: every acceptance item it proves, except a journey bound as
  stated below, can pass or fail once the request and the requests ordered before it are built, without waiting for a
  request that is not ordered before it, and the split_merge_sizing stage (PNC-011) splits a request whose items
  cannot.

  Each acceptance item it proves (PWIZ-113) gets one check entry in test_binding. Derive a stable check ID
  from the item's ID so that items with the same observed value keep separate proof. Bind the loop kind for
  behaviour that changes or must stay the same (PWIZ-124), the real surface the Action names, inputs, the
  expected result from the approved Result and Second look, the completion command and the required artifact.
  An observed outcome cannot supply the expectation. Preserve generated_test_ids, reused_test_ids,
  completion_commands, browser_session_required, emulator_required, visual_evidence_required and
  expected_artifacts. The tests PNC-038 binds for the same contracts keep their own entries. List
  fixture IDs as generated tests and existing reused oracles as reused tests. Its fixture
  and recorded-gap companion remains a separate prerequisite wherever PNC-038 applies.

  A request is not ready while an acceptance item it proves has no bound check on the surface its Action names. A
  check through another surface, a unit-level check alone or a static fixture alone never counts for an item a user
  can see, and compile certification fails closed with a finding naming the item. The one exception is an item the
  plan records as not run because its surface is unreachable (PWIZ-117). Bind it with that record. It completes
  only as Plans/Automated_Testing_System.md#ATS-004 and #ATS-005 allow, never as passed.

  Its stage card (PNC-011) carries only the feature-map entry and driver command the unit needs (PWIZ-117), together
  with the plan-wide rules that bind the unit, so that a builder shown only its packet still has them: the project's
  effective comment rule, its declared published-API paths when the published-API mode applies, and its document
  rule (PWIZ-121), the silencing switches the frozen plan names for the unit's places (PWIZ-119), its feature folder
  and the walls it must respect (PWIZ-118), and the heavier testing PWIZ-120 records for its requirements.

  When sizing or a planner split (PNC-016) turns a single planned unit for a feature into more than one
  request, compilation writes that feature's journey from its acceptance items under PWIZ-113 and PWIZ-114.
  Follow PWIZ-124 for check acceptance after the prerequisite driver proof and before any request the journey
  covers runs. When a feature with a journey compiles into one request, the journey becomes an ordinary check
  of that request. When the feature compiles into more than one request, use PNC-038's ownership rule for a
  check split across several nodes. Bind the journey to one designated request of the feature, whose
  completion WorkGraph construction orders after every other request of the feature by direct or transitive
  executable ordering edges. Ownership records where to find the check. The split journey gates the feature's
  final review and completion. No individual request, including the owner, waits for it. It counts only when it ran
  against that request's final build together with the completed outputs of every other request of the feature, all
  named in its TestRunReceipt (Plans/Automated_Testing_System.md#ATS-401).
  When no request can be designated without making the graph cyclic or breaking its phase order, the
  journey goes through the WorkGraph construction stage's repair route (PNC-016), and if repair gives it no target,
  compile certification fails closed with a finding naming the journey.

  Requests in different feature folders need no write-conflict serialization (PNC-016) for registering their
  features, because adding a feature edits no shared list. A request that writes a shared place, such as the shared
  types or a registry the product's framework requires, keeps its ordinary write-conflict edge.

  WorkNodeRequest.feature_folder records the feature path and its walls or the plan decision that the layout
  does not apply. The unit_stage_card binds that layout to the compiled request, plan snapshot, feature, map entry
  and the rules above. The published-API comment mode alone carries the project's declared paths. Resolve each
  rule and driver reference from the frozen inputs. Keep this unit's map entry and driver command available
  even when a builder sees only this unit. A driver unit proves the driver with its own approved checks first.
  No dependent check, including a journey, is accepted before that proof.

  Construct the binding inventory independently of the proposed requests, from the frozen plan, accepted splits
  and graph. Retain each approved item's owner and check identity through repair and restart. At construction,
  final audit and Executor intake (Plans/Executor_Protocol.md#EP-101), compare against that inventory, including
  the source IDs, item assignments, feature membership, dependency order, layout and stage cards. A missing card
  or an empty test list cannot opt a request out. Report missing, duplicate, changed and extra bindings with the
  affected item or unit. PNC-039 still controls blocked drafts and deferred sources. A stub is lineage until
  the approved successor supplies real criteria. A test of a different item never releases that block.
  Reconcile each source acceptance unit with its live items, PNC-038 rule tests or PNC-039 deferral lineage.
  Resolve the approved test cases for each observation. Check the entire enclosing test binding against its
  pinned requirements plus those assignments, including harnesses, capabilities, commands and artifacts.

  The request carries one logical check entry per assigned item in test_binding.check_entries. It preserves
  Action, any Still works line, loop_kind, surface, inputs, expected_result (Result and Second look), completion_command,
  required_artifact, test identity and oracle. A missing Still works line is an Auditor note under PWIZ-113
  and never a reason to block. Preserve the reason a changes check fails on the base or the broken
  copy that demonstrates a stays check can fail (PWIZ-124). If one check needs several observations, bind each
  additional one by its own ID under that entry, with its surface, inputs, expectation, oracle, test, command and
  evidence. Do not collapse equal outputs, discard a secondary surface or count a partial observation as the
  item's proof. Keep the generated and reused test IDs, commands and required artifacts in the enclosing binding
  in agreement. A PWIZ-117 not-run binding names the item, surface, plan record and blocker without inventing a
  passing run. If the surface becomes reachable, replace it through the ordinary acceptance route. An approved
  ATS-005 exception preserves the not-run disposition and cannot stand in for passing evidence. Resolve its
  testing_policy_override_ref against current durable user approval for the exact scope. Where one approval
  names several items, match each separately against its own scope entry. This permits the
  remaining checks to run. When all other work is complete, project completed_with_approved_verification_exception,
  never full certification. A blocked receipt stays blocked. Join its not_run_binding by request, item,
  check, plan record and blocker. Keep the exception disposition separate from run status at unit, feature
  and summary levels. An exception for one item cannot excuse a missing feature replay or finish another
  unit. Expiry, withdrawal or a reopen condition requires a fresh determination.

  The independent check acceptance covers the exact check and the helpers and harness it uses. A changed proof
  reopens acceptance. Bind the program and harness identities and digests and each helper identity and digest
  to the entry. Recompute accepted_check_sha256 from the accepted binding and actual execution inputs at the
  evidence join. Hash a JSON object with keys binding and execution_inputs. Use compact UTF-8 JSON, sort
  object keys by Unicode code point, preserve arrays in order and leave non-ASCII characters unescaped.
  The attempt records what the executor loaded. Treat a caller-supplied copy of the expected digest as
  insufficient. Compare against the independent acceptance record. Check the pre-build baseline and the
  coordinator's ordered events for driver proof, check acceptance, build start, final output, sibling completion
  and replay. Preserve the original independent acceptance before building. Keep a linked acceptance for each
  changed check, harness or helper, with its own independent approver and evidence before use. Neither the
  check writer nor any affected builder may approve that revision.

  Resolve prior_receipt_refs against the actual runs for that approved revision, baseline, cases and surface.
  Match each cited receipt to the Executor's independently retained digest for its run, computed over the
  complete receipt using the same JSON encoding. Check that its evidence survives handoff. Derive those pins
  at execution from the run and its retained artifacts. Never rebuild them from the submission being checked.
  Compare the ordered run times as well as the coordinator events. Prior runs cannot overlap a later attempt.
  Before the initial build, show a changes check failing for the planned reason on the unchanged baseline.
  For stays, show it passing there and failing on the distinct, deliberately broken copy for the stated reason.
  Repeat the applicable proof for a changed revision before counting its result. Only the named items that
  prove the driver itself need no earlier proof of that driver. On a first build without a prior build,
  resolve no_prior_build_ref to the recorded absence and require those accepted items' passing driver proof
  on the first build in place of prior runs. This exception never covers a dependent check or journey.
  Where a check claims
  that one recorded fact decides the outcome, distinguish that fact
  from a duplicate in the setup and vary it independently with other applicable facts fixed. Keep the matching
  working case and the plan's joint cases. Check the observable effect and Second look. An imported binding needs the
  same approved source, complete observations and independent acceptance before it can count. Static fixtures and old result summaries cannot establish that the behaviour ran.

  For a journey spanning multiple requests, a fresh Verifier session that built none of the feature's units
  performs PWIZ-125's replay on the designated request after the final outputs are joined. Check the journey
  ID, final build and every completed sibling output against their independent records. Bind every joined
  sibling's final build, output and completion receipt. Check every participant's Executor acceptance and actual
  start and completion order against the graph. Provisional outputs cannot count. Bind the replay and its
  Verifier to the current final review round and run it before that round's reviewers read. A changed build
  or restarted final review requires fresh replay evidence, even at the same commit.
  The Verifier may record the corresponding check as inapplicable only after confirming the
  plan declines the layout, the feature has no journey, or the accepted graph binds that journey elsewhere,
  as appropriate for the check. This records no test run. An applicable check that could not run remains
  a blocking non-pass for normal progression. A journey merged into one request follows the ordinary check loop.

  Carry the complete TestRunReceipt (Plans/Automated_Testing_System.md#ATS-026) with its ATS-027 status through
  Executor handoff and every projection. A containerized run carries the host profile ID or the required host
  shape and the other conditional ATS-026 host fields. For a bound run, check_execution identifies the request, acceptance
  item, accepted check and revision, session, final build, observation evidence and any joined outputs. Check
  these against the accepted records. Preserve counts, artifacts and the cleanup or retention receipt on
  cancellation. Preserve the blocked reason and ordered allowed actions while blocked. Keep queued, running,
  passed, failed, skipped, cancelled, blocked and inconclusive distinct at unit, feature and summary levels.
  Only passed can supply passing proof. In plans_to_code_handoff.schema.json the old result field is a
  compatibility view for pass, fail, blocked or skipped when the matching status exists. A result-only historical
  record is readable as that limited view. It cannot certify a bound check, and other statuses have no such
  projection. The design-only boundary of PNC-013 and PNC-019 remains in force.
gui_related: false
gui_classification_reason: The compiler contract does not change a GUI surface.
depends_on: [DL-2615, PNC-011, PNC-013, PNC-016, PNC-038, PNC-039, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-118, PWIZ-119, PWIZ-120, PWIZ-121, PWIZ-124, PWIZ-125, ATS-026, ATS-027, ATS-401, EP-101]
unblocks: []
acceptance_criteria:
  - "Every WorkNodeRequest drafted from a plan with build-practice records names its feature folder or the record that the layout does not apply."
  - "Every acceptance item a request proves has a check entry with a check id derived from the item's id, the surface its Action names, inputs, an expected result from the approved text, a completion command and a required artifact. Two items with different ids never share one entry."
  - "Compile certification fails closed, naming the item, when an acceptance item has no bound check on its Action's surface. A check on another surface, a unit-level check alone or a static fixture alone does not count, and an item recorded as unreachable is bound with that record and never completes as passed."
  - "Each stage card carries the unit's map entry and driver command and the applicable plan-wide rules including the effective comment and document rules, the declared published-API paths when the published-API mode applies and never in another mode, the named silencing switches for its places, its feature folder and walls, and its heavier testing."
  - "A feature the plan built in one unit that compiles into more than one request gets a journey written from its acceptance items and accepted after any required driver proof and before the requests it covers run."
  - "A journey of a feature compiled into more than one request binds to one designated request ordered after every other request of the feature and counts only on a run against the joined final builds. It is in no other request's completion."
  - "Recheck the independent item and observation roster on restart or repair. Dropping a secondary surface, substituting an observed result or stripping the card fails certification."
  - "An inapplicable sibling replay records no test. The designated replay rejects a missing or stale joined output and any session that built a unit of the feature."
  - "A changed check program, harness, helper, baseline, premature acceptance or provisional sibling output cannot satisfy the binding. A prerequisite driver is proven first."
  - "A user-approved testing exception releases only the covered block. The other checks can run, the exception remains visible and the affected item never counts as passed."
  - "All eight ATS-027 statuses survive the handoff. Cancelled, failed, skipped, blocked and inconclusive remain distinct, and only an independently accepted check with complete evidence and passed status can count."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json, Plans/build_practice_handoff_fixtures.json, scripts/pm-prd-planning-runtime-validate.py, scripts/pm_build_practice_contracts.py]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A3, SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/puppet-master/2026-11-30-long-plan-check/REPORT.md, section 7 (a builder shown one part lost every plan-wide rule outside it), SHA-256 819d0c613649afdb48d5ad93542439c0304867306e559bb52c466eb643eb55d7"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/build-practices-20261202/E-READ-A5-A6-A12.md, F2 and F5, SHA-256 d7441d784002c6b87f6be7f559cf5fdf69ade3a684372e2497445fcac0f5c75d"
preserved_exact_tokens:
  - "check entry"
  - "feature_folder"
  - "test_binding"
negative_constraints:
  - Do not certify a request whose user-visible acceptance item has no bound check on the surface its Action names.
  - Do not take a check's expected result from an observed outcome.
  - Do not leave the plan-wide rules out of a unit's stage card.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-011, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Executor_Protocol.md#EP-101
