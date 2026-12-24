# Shard 015: Rule fixtures at WorkNode request creation (DL-512, 2026-11-25)

Source: `Plans/Plan_To_Node_Compilation.md`

Source lines: L2206-L3154

Source SHA256: `315962a58538848f9fb3f02063c8562948154564dfa3122aec93da60e3b928d2`

---

## Rule fixtures at WorkNode request creation (DL-512, 2026-11-25)

### PNC-038 - Rule Fixtures Bound At WorkNode Request Creation

```yaml
plan_unit_id: PNC-038
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts WorkNodeRequest records (PNC-013), every rule of every contract reaches a node as tests in
  that node's test_binding. A node's contracts are the contracts its source_plan_unit_ids and
  source_acceptance_unit_ids reach through an owner_reference or consumer_reference edge (PNC-016). Each rule's test target is fixed during WorkGraph construction (PNC-016), before WorkNodeRequest construction, so
  that any ordering edge the target needs is part of the graph that is validated. A rule whose enforcement one node's
  source_acceptance_unit_ids own binds to that node. A rule whose enforcement is split across several nodes, or that no
  single node owns, binds to one fixture owner designated among the nodes whose source units hold the contract's
  owner_reference, and that node's completion must follow every other node that implements a part the rule's
  fixtures exercise (every other owner_reference node when no node's source units own the rule). The companion's
  deterministic designation rule picks it among the candidates for which those ordering edges keep the graph acyclic
  and in phase order, preferring a candidate the graph already orders after all of them, and WorkGraph construction
  adds to its required_before_completion every such node not already ordered before it; when no candidate qualifies,
  the rule has no lawful target. The same ordering holds whichever node a rule binds to: its completion must follow every other node in the
  compile that implements a surface the rule's fixtures exercise, a prior state reached through another node's
  operation included, WorkGraph construction adding each such node not already ordered before it to its
  required_before_completion, a single owner whose added edges would leave the graph cyclic or out of phase order
  having no lawful target, and an exercised surface enforced outside the write scope being reached in the exact owner
  build the node resolves, as the verification route below states. Those fixtures count toward the bound node's
  completion only when they ran against its final build together with the completed outputs of every other node they
  exercise, all named in their TestRunReceipt; a pass on an earlier or partial build never counts
  (Plans/Automated_Testing_System.md#ATS-401). Write-scope membership and the execution target are fixed per rule
  surface at WorkGraph construction, so one rule can have surfaces on both sides: a surface enforced inside the write
  scope follows the owner and split-output ordering above, and a surface enforced outside it follows the verification
  route below. A rule surface whose enforcement lies
  outside the compile's write scope, as when the compile reaches its contract only through consumer_reference edges, is
  verified rather than rebuilt: each node in the compile that reaches the contract binds that surface's required tests
  exactly as this unit produces them for a rule inside the write scope, for the plan version the compile consumes,
  and runs them directly against the enforcing owner's built surfaces, in the exact owner build or deployment the
  receiving node resolves for the work being certified, through a generated or independently checked adapter and never
  through the receiving node's own code (for a multi-step fixture, its certified step does so, while each
  earlier step keeps its own surface's rules); each surface ends in the same dispositions, and the owner's existing tests never
  stand in for a required case. A run counts, for either outcome, only when its TestRunReceipt binds the immutable
  identity of the owner build it ran against and that identity matches the owner dependency the receiving node's final
  build resolves; a refusal counts only when that owner build produced it, a run against any other owner build never
  counts, a changed owner dependency needs a fresh run, and a node with no automatic route to that exact build records
  a test gap whose test_gap_policy PlanCompile sets as this unit states below, except that a gap whose missing
  piece is the owner build itself is block_completion and names that build. A failing test keeps the receiving node incomplete until a valid run of it passes:
  an adapter or harness fault goes through the test-harness repair route (Plans/Executor_Protocol.md#EP-101 and
  #EP-102) and the test reruns, while a failure that reproduces directly against that same owner build is an
  enforcement defect of that owner and goes to it through a successor plan (PNC-015). Every multi-step fixture, whether its earlier steps set up prior state or issue a value its certified (last) step uses, runs each step on its own declared surface under its own build, scope and access rules, the direct-owner and
  no-proxy rules above applying to its certified step where that step's surface is enforced outside the write scope
  (a sequence may also include actions the test harness supports, such as a cut, a restart or a clock advance, which the generated adapter runs against the same build, which bind no surface and earn no credit, and whose failure goes to the test-harness route); it is unsatisfied whenever a step misses its expected outcome or effects, a value is missing or a substituted input fails the approved reference check, and a failure goes to the component the run's evidence identifies: the node or out-of-scope owner that implements the failing step (an owner through a successor plan), the adapter or harness through the test-harness route (a capture or substitution fault included), or the approved recipe or expectation through a successor plan; a certified-step failure counts as reproducing against the owner build only when every earlier step met its
  expected outcome and effects and the certified step's exact input passed the approved reference check. No change to the receiving node's own code can satisfy such a failure of the certified step; a change to which owner build it resolves only
  changes the build the test must run against and needs a fresh run, and that build must implement the plan version the
  compile consumes. A change to an approved fixture or its expectation likewise arrives only through a successor
  plan. A
  rule left without a lawful target, because the edges it needs would create a cycle or break the graph's phase order
  or no node in the compile can receive it, goes through the WorkGraph construction stage's repair route (PNC-016),
  and if repair gives it no target, compile certification fails closed with a finding naming the rule. A contract's rules are its schema rules (the contract's effective validation assertions as Plans/Planning_Wizard.md#PWIZ-111 defines them, with each member of
  a required list or other per-member constraint as its own rule and that member part of the refusal's identity), its
  declared failure results and its acceptance criteria, and each kind of rule gets its own tests. A schema rule gets one payload fixture for each polarity the approved contract makes possible for its effective
  assertion, so that together they fail a validator that drops the rule, wherever dropping it can change the approved outcome, or rejects every valid value of the active field, and, with the contrasting control below, one that applies an if-selected assertion on a route its selector does not select (the companion's validation scenarios fix that fault set): a refusing payload the whole contract refuses because of that rule alone, by the companion's
  attribution, expected to be refused, and a passing payload that reaches and satisfies that same assertion in the
  same applicable branch or route, keeping the intended field or branch active (an optional field present), expected
  to be accepted; the passing polarity counts as impossible only on recorded code evidence that no accepted input reaches and satisfies the assertion in its branch (as with a false subschema), and the refusing polarity only on recorded code evidence of a kind the companion defines and validates (such as catching rules that always refuse every violation first, which is a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome); where the bounded search records code evidence that no attributable refusal demonstrates the assertion's deletion, a recorded deletion witness, a payload whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome (accepted, or refused by an enclosing wrapper), is the rule's required test for the refusing polarity and earns deletion-detection credit, never refusal credit; any other impossible polarity needs no fixture and earns no credit, a polarity missing without that evidence or witness is a test gap, and the companion fixes the evidence kinds and the proof method; for an assertion an if selects, the passing payloads include one on each
  route that can accept a payload under the whole approved contract (a route the contract requires to accept but for
  which no valid case exists keeps its finding or test gap) and, as an additional case, wherever the contract admits one, a contrasting accepted control: an input that breaks the assertion on a route that does not select it, with any routing fields that route requires, expected to be accepted; it reuses a selector-switched refusing payload where that payload is valid on the other route, and is otherwise generated separately. A declared failure result gets two behaviour fixtures: an input that
  meets its failing condition, expected to be refused with that failure's code, and its passing neighbour, expected to be accepted, defined once here and used wherever this unit names it. The failure's route is fixed by the selectors the approved contract uses to choose outcomes (such as a declared mode, version, discriminator or selector), and an evidenced limit cites, with their codes and spans, the approved refusal outcomes, schema refusals and the failure's own among them, whose conditions code checks
  together cover every input on a route or surface. Where the failure's route admits an accepted call, the neighbour is an approved accepted call on that route: it keeps those selectors, removes the failing condition and keeps the rest of the refusing input wherever that is
  accepted, and otherwise changes only the further inputs, coupled fields or prior state that acceptance on that route
  requires, recording each with the approved rule or invariant that requires it; where code establishes that every accepted
  call on that route still meets the failing condition because an approved earlier success shadows the failure there (a
  replay or no-op), the neighbour is that bound success with its effect assertions instead. Where an evidenced limit shows that the route admits none and the surface accepts a call on another route, the neighbour is that approved accepted alternate, keeping every other input the alternate admits and changing only what its approved input requires, with the route's limit recorded; this holds however the route is closed: by a failing condition that names its selector alone, as a retired version's may, by one that adds predicates every valid input on the route meets, or by other approved refusals covering the inputs it leaves. Only where an evidenced limit shows that a surface the contract does not declare refusal-only admits no accepted call on any route does the refusal bind alone there, with that limit recorded, and where the approved contract establishes none of these, that surface is silent on acceptance as stated below. The companion fixes how the selectors are identified, how an evidenced limit's coverage is checked and how the
  neighbour's further changes and, where several routes accept, its alternate are chosen deterministically, and any separately required successful route binds under its own approved expectation; on a surface the contract declares refusal-only, the refusing fixture binds with its stated effect
  assertions and the record states why an accepted call is outside the contract, while a lawful control on a distinct
  surface keeps its own binding. When code establishes that earlier approved outcomes on a surface, one alone or several together, cover every
  input meeting a declared failure's condition before that failure can be reached (as when a schema bound always
  refuses first, two ordered checks split the failing inputs between them, or a binding answers a repeat with a stated
  no-op success), the declared failure is a shadowed refusal on that surface: its reachable outcomes bind as the
  contract actually produces them, one input for each earlier outcome that first catches some input meeting the
  condition, each expected with that outcome's code or stated success and its stated effects, its passing neighbour as
  defined above still binds (where that definition leaves the refusal alone, the shadowed outcomes bind alone with
  their effect assertions and the evidenced limit), and the shadowed result is recorded with that coverage evidence
  and the reason the inner refusal cannot be reached there, and earns no independent coverage credit. Shadowing is judged per declared surface: a
  separately declared owner surface that can reach the original result binds that result's own required tests under
  the ordinary disposition and gap policy. A search that ends without that coverage evidence leaves a test gap. Where the owner contract forbids automated
  access to an action (a human-only action), the missing automatic route is an owner prohibition, not a missing
  harness: any rule whose required test would have to invoke that action to observe its expected result, whether an accepted
  call, a declared failure's passing neighbour or a refusal inside the action, takes the human-only disposition there: the automated boundary and lifecycle checks the owner permits
  (such as the outer refusal of automated access and redacted lifecycle observations) are that surface's required
  tests, each bound and recorded with exactly what it proves, and the human interaction, with any result only it can
  reach, stays outside automated coverage. A plan that
  requires stronger proof than the owner permits is a PWIZ-110 contradiction finding carrying its existing PWIZ-012
  class; when planning missed it, PlanCompile records a finding naming the affected rule, its surface and the approved span that requires the
  prohibited proof, and fails certification closed,
  as for a rule with no lawful target, never assigning a class itself. A behavioural acceptance criterion (one with an input and an observable outcome)
  gets one behaviour fixture for each input condition it lists, each carrying the criterion's state and effect
  assertions and asserting the outcome the criterion states on its input or sequence: a refusal where the
  criterion prescribes one, otherwise the stated result, compared so that a wrong result fails (a duplicate delivery
  that must return the existing identity fails when another identity comes back). Any other acceptance criterion
  (a latency gate, a visual or browser check, an artifact that must not exist) binds its ATS-003 oracle as its test. A
  criterion that mixes both routes each stated obligation to a test that can verify it: its input-and-outcome
  obligations to behaviour fixtures and its measured ones, such as latency percentiles, to its ATS-003 oracle, one
  existing oracle covering several obligations when its evidence verifies all of them, and measured release assertions
  staying with the build.
  No contract is exempt from schema fixtures because its acceptance criteria use other oracles. The compile model writes
  behaviour fixtures, and where the referee is the tables of Plans/Planning_Wizard.md#PWIZ-111 a program makes them from
  the rows; each cites the exact span it comes from and keeps an immutable reference to that span in the
  approved plan version, and before it binds, code validates the fixture record, confirms that its input has the schema result the approved
  contract specifies for the case (valid where the case expects the operation to reach the owner's own checks, and
  refused with that refusal's identity where the case expects an earlier schema refusal, as a shadowed refusal does),
  checking only the literal parts and the declared output bindings of a step that uses a value an earlier step issues
  at run time, and checks its expected code against the declared failure codes and each earlier step's expected outcome against
  the approved contract; after substitution, the exact input of
  such a step must pass the approved reference check (the approved contract's schema validation with the companion's attribution, run from the approved plan version, never the build under test and never the referee) for the case's polarity and attribution before the fixture earns credit,
  and a missing output or a failed check leaves the fixture unsatisfied. Risky
  contracts add the cases of the planning referee check (Plans/Planning_Wizard.md#PWIZ-111). A fixture's expected
  outcome comes only from the approved contract and holds only what its bound surface's approved contract exposes:
  accepted with any stated result, or refused with the declared failure code and, when several schema rules share that
  code, the validator's error path (with the member for a per-member rule) that names the rule wherever that surface
  exposes it, a schema refusal reached early in a behaviour fixture included; every schema fixture records its
  isolated assertion, member and reference-validator path as provenance, never as an expectation its surface cannot
  report, and where a surface's exposed diagnostics cannot tell apart rules that share a code, its fixture certifies
  the shared refusal there with that coverage limit recorded, the rule's isolation being credited only on a bound
  surface that exposes the path, such as its built validator; a deletion witness keeps its target assertion's id for deletion-detection
  credit while its expected diagnostic is the one the approved contract actually reports, an enclosing wrapper's path
  included; an owner's semantic refusal is identified by its declared code together with
  the isolated case's state and effect assertions and any diagnostic its approved interface exposes, never by a
  validator path; every expected state comes from the owner-stated state and
  effect assertions. A referee case binds only when the
  approved contract states its expected outcome; a case where the referee and the contract disagree, or where the
  contract states no outcome, stays a design finding or gap evidence and never becomes a fixture, and the outcome the
  referee observed is recorded beside the case but never used as an expectation. A payload fixture record holds a
  fixture id, the contract ref, the rule id, the surface it certifies, the payload and its expected outcome; a behaviour fixture record holds the same fields with an input (a prior owner state plus an operation or event,
  or a short sequence) in place of the payload, its span reference, each earlier step's expected outcome and effects from the approved
  contract, and the owner-stated state and effect assertions that apply to either polarity; a payload fixture bound to an owner operation or event surface carries, the same
  way, the owner-stated state and effect assertions that apply to its payload's outcome there (such as a validation
  refusal that must leave owner state unchanged), and where a valid payload needs a value only the build issues at run
  time (such as a cursor the same session issues, or the run a Start issues before a Pause), the fixture binds through the companion's run-time value route
  instead of a literal, with the same schema cases and dispositions a literal payload would have: an immutable recipe,
  written, cited and checked before and after substitution like a behaviour fixture, whose earlier steps issue the
  value its last step, the certified step, uses, run as every multi-step fixture is run; and a recipe with no lawful
  route is a recorded test gap. A validator-bound fixture
  run through a declared consuming operation is judged on the validator's verdict alone, that operation's effects
  staying with its own fixtures. Each state and effect assertion a fixture carries is read through a declared
  observation surface
  (Plans/Planning_Wizard.md#PWIZ-110);
  a missing observation surface that already has a carried PWIZ-110 completeness finding keeps that disposition and is
  carried once, as a completeness gap, while one first found at compile time is an assertion test gap. Fixtures are listed in generated_test_ids (Plans/Automated_Testing_System.md#ATS-003); a bound oracle is listed in
  generated_test_ids, or in reused_test_ids when it is an existing test. A rule's surfaces are fixed by its kind: a declared failure result's are the callable surfaces in the interface
  bindings of the operations or events that declare it; a schema rule has one, its data shape's built validator (a
  declared consuming operation may be its run route, as Plans/Automated_Testing_System.md#ATS-401 allows), plus any
  owner surface on which the contract declares that shape's validation separately; a behavioural criterion's is the
  surface its input names; and an ATS-003 oracle criterion has one. No rule needs an accepted case on a surface the
  contract declares refusal-only. Only a declared failure result's callable surface that the contract does not declare refusal-only can be silent
  on acceptance: when
  its approved contract establishes on that surface none of the passing neighbour's cases defined above (an accepted call on the failure's route, an accepted alternate with the route's evidenced limit, or the surface's evidenced limit), that is the PWIZ-110
  completeness finding for an operation without its failure results, carried as a recorded gap that stands in for the
  missing neighbour while the refusing fixture still binds; a silent surface first found at compile time is a
  block_completion test gap for the missing neighbour naming that surface, and PlanCompile never assigns a PWIZ-012
  class itself. A schema rule, a behavioural criterion or an ATS-003 oracle criterion whose required tests are bound
  satisfies its disposition through them and needs no operation-level accepted call beyond them, and no completeness
  gap. Each rule ends in exactly one
  disposition on each of its surfaces, every surface's outcome and gaps counting toward the receiving node's completion
  for that rule, with coverage credit local to that surface: its required tests bound; on a surface whose owner forbids automated access, the human-only disposition, its
  permitted boundary and lifecycle checks bound as that surface's required tests; for a shadowed refusal, its reachable outcomes
  bound, with its passing neighbour as defined above, and the recorded coverage evidence;
  for a schema rule whose refusing payload cannot be isolated, its passing payload where one is required bound
  together with a named gap
  evidenced to the standard of Plans/Planning_Wizard.md#PWIZ-111 (code-established coverage of the rule by its catching rules, found by the bounded isolation search PWIZ-111
  defines, with the same generators and stopping condition at compile time), whether
  the planning check or PlanCompile's own code produced that evidence, as the disposition of the refusal, binding a recorded multi-rule input
  as a regression fixture only where the approved contract determines the refusal for that exact input, and never with
  single-rule coverage credit; or a test gap for each required test that is missing because it could not be
  produced, failed its pre-bind check, or has no automatic route. A PWIZ-111 budget test gap whose rule PlanCompile then
  covers with bound required tests stays as planning evidence only. A bound fixture with a missing assertion keeps the rule's disposition as bound, and that assertion's test gap
  still applies at completion. A writer-order family that PWIZ-111 listed by one bounded gap record keeps that record as planning evidence;
  PlanCompile carries at most one recorded-gap record for the part of the family still unbound after the cases it
  binds, naming that remainder and the tested representatives, with its own test_gap_policy, clears it when nothing
  remains, and that record keeps the node incomplete for the remaining coverage exactly as any other test gap under
  its policy does. A test gap is a recorded-gap record holding the rule id, the missing test or the
  missing assertion of a bound fixture, the reason, evidence refs, catching rules and its
  test_gap_policy, which PlanCompile sets under ATS-004 from what is actually missing, never from the planning
  check's search result alone: block_completion when the test or assertion itself is missing and an automatic route
  could run it (as when an isolation search ended on collisions against a runnable validator), and
  defer_non_executable_harness_candidate, recorded with its test-harness WorkNode request candidate, only when that
  automatic route is what is missing and the owner permits one; allow_with_disposition and not_applicable are never used for a rule's required
  test. A deferred harness candidate keeps the rule's required verification open: the node is not marked complete on
  it until the harness work lets the test run and pass (Plans/Executor_Protocol.md#EP-101). A completeness or design finding carried as a recorded gap (Plans/Planning_Wizard.md#PWIZ-110 and #PWIZ-111) keeps
  its PWIZ-012 gap class and is resolved under that class, outside the test-gap policies above; when the build resolves
  the missing detail, the resulting rule's tests bind through the successor plan (PNC-015). When a contract, or a resolved dependency its checks or tests use, changes after approval, the successor plan
  reruns its PWIZ-110 and PWIZ-111 checks
  and regenerates its tests, and the PlanDiffImpactReport (Plans/Executor_Protocol.md#EP-102) classifies each consuming
  node, with changed tests counting as an impact. The test_binding, test_case and test_run_receipt definitions in Plans/plans_to_code_handoff.schema.json do not yet
  carry payload fixture, behaviour fixture or recorded-gap records, or per-test outcomes with references to each
  recorded gap and its policy; that schema change is a required companion change before any compile uses this unit,
  it also fixes the per-keyword candidate generators and named-gap coverage conditions PWIZ-111 relies on, the fixture-owner designation rule and the TestRunReceipt fields that name a cross-node fixture's build inputs (a
  split rule's included) and an out-of-scope run's owner build, the run-time value route's recipe form, substitution and receipt evidence, the per-step evidence that attributes a multi-step fixture's failure, the applicable-route selector identification, the evidenced-limit coverage check, the deterministic choice of a passing neighbour (its changes beyond the failing condition and its alternate where several routes accept), the impossibility evidence kinds and their proof method, and its
  validation scenarios include a pattern rule and a length bound whose isolating witness must bind, a required list whose members each need their own refusal, a discriminated oneOf whose per-branch required member
  must bind an isolated refusal paired with a passing control in the same branch, so that a validator rejecting the
  otherwise valid matching branch fails that control, an active assertion whose declared alternate arm lies outside
  the enclosing shape's scope, that arm's own rules ending as named gaps on the enclosing const's code-established
  coverage with no passing payload, an assertion its selector guarantees on every input of its branch, with an
  accepted route control and no refusal, a false subschema whose only possible polarity is refusal, a oneOf arm whose constant's deletion only an accepted
  input from another arm can detect, a deletion-inert oneOf-arm rule that keeps its same-branch passing fixture with no refusing fixture, witness or
  gap, a oneOf arm where one payload's second match leaves the whole outcome unchanged, in which the same-branch passing control binds, the unchanged payload earns no witness credit, and, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a payload whose whole-contract outcome changes with the assertion deleted binds as the witness with its approved outcome, with no refusing fixture or test gap, a rule where a deletion
  witness and an attributable refusal coexist and the refusal must bind, a deletion detectable only through a wrapper refusal, bound as a witness with its approved
  outcome, a contrasting control that needs a different tested value from the isolated refusal and is generated
  separately, a human-only action bound by the automated boundary and lifecycle checks its owner
  permits, a human-only action whose only required outcome is a refusal inside it, a named shape that admits no valid input at all whose
  refusal is found from a directly constructed negative candidate, a branch switch the contract
  accepts and a branch switch refused only by an independent assertion (neither credited to the branch's rule), a negation, an optional field whose passing control must carry a valid value so that a validator rejecting every
  present value fails it, two independent semantic guards that share one declared code on a schema-valid input, a
  conditional selector whose contrasting accepted control must be accepted (an assertion applied on
  every route fails it), a refusal that must preserve state, and a replay that must return the right value without repeating its effect, and one case for each graph shape: a rule
  one node owns, a rule split across two parallel owner candidates with a fixture pass on an early or stale build that must not
  count, a rule enforced outside the compile's write scope whose existing owner tests, including one refusal that breaks
  two members at once, must not stand in for its required cases, and whose refusal a check added in the receiving
  node's code must not satisfy, and a run against a different owner build that produces the expected refusal but
  must not count, a split rule for which an implementing node and a later integration node both
  qualify, a candidate whose added edges would create a cycle, a rule
  with no lawful target, a declared failure that an earlier schema refusal shadows, whose case must bind, reach the built owner's validation and earn no independent
  coverage credit, and an absent owner build tested beside an existing owner build that lacks an automatic test route, a refusal-only
  surface certified by an executed denial with zero-effect evidence that still blocks when the refusal is missing or
  fails, a shadowed pair bound on one surface beside an ordinary test gap on a second surface, a shadowed failure on a
  refusal-only surface, a rule bound to both the standalone validator and a separately declared operation, where the operation still
  gives the approved result while the standalone validator is broken and the node must fail completion, a local
  operation beside a read-only standalone validator, where a passing receipt from a stale validator build leaves the
  node incomplete, a surface that admits no accepted call on any route, whose declared failure binds its refusal with
  the surface's evidenced limit, a shadowed failure on a closed route of a surface that accepts another route, where the neighbour is
  that accepted alternate and a build refusing every route with the earlier check's code must fail, a failure whose
  condition repeats its route's selector,
  where a cross-mode control would pass a faulty build and the neighbour keeps the selector, a retired version whose
  condition is its selector alone and one whose condition adds a payload predicate every schema-valid call on that
  version meets, where in both the neighbour switches to an accepted version and a build refusing every version with
  that code must fail, a closed legacy route whose inputs several refusal codes cover together, where the neighbour
  likewise switches to an accepted route, a failure whose only lawful refusing input also meets a later failure's
  condition, in its payload (a schema admitting only (0,0), (1,0) and (1,1), refused ZERO_X when x is 0 and then
  ZERO_Y when y is 0) or in its prior state (a missing record that cannot be ready), where the accepted same-route
  call changing both binds as the neighbour with those changes recorded, a payload refusal on an owner operation whose
  diagnostic matches while a forbidden append breaks the owner's unchanged-state assertion, which must fail
  completion, a failure shadowed on an outer surface by two ordered checks together (NEGATIVE for -1 and ZERO for 0
  before an inner NON_POSITIVE), whose reachable refusals bind with their own codes while the inner surface's own
  fixture still runs, a reader whose closed failure reply cannot carry the path of two schema rules sharing its code,
  where both isolated inputs bind with the complete reply and the coverage limit while the paths stay provenance,
  an append surface the contract declares refusal-only (a current writer whose every append, equal retries included,
  is prohibited), whose refusal and effect checks bind with no passing-neighbour gap while the historical reader keeps
  its own control, a reader whose valid cursor exists only as an output of the same session, bound through the
  run-time value route, where a malformed issued cursor that draws the expected shared refusal code for the wrong
  reason earns no credit, a close operation whose idempotent binding answers an
  already-closed record with a no-op success that binds with its no-write effect while the strict binding keeps its
  ALREADY_CLOSED fixture, a replay binding with no accepted fresh call, whose replay success is the neighbour beside a
  binding that can return the inner refusal, a Pause payload bound through the run-time value route after a fresh
  Start that issues its run identity and current revision, with Start and Pause in different nodes so that a Pause run
  before Start's completed output is in does not count and the receipt names that output, and a Start in scope before
  a pinned out-of-scope Pause owner, where a defective Start leaves the node incomplete and goes to Start's node, not to
  the Pause owner, a behaviour fixture whose local Resume puts a seeded run in Running before a pinned external Pause,
  where a defective Resume goes to Resume's node and a Pause proxied through that node earns no credit, a conforming
  cursor that the adapter corrupts during substitution, which goes to the test-harness route, a local certified step
  whose external prerequisite's receipt names an earlier owner dependency, which does not count, a write, a cut and a
  reopen whose cut is a harness action that earns no credit, a setup step that accepts but leaves the wrong state,
  which leaves the fixture unsatisfied even when the certified step returns the expected shared code, and a data
  shape consumed by two operations, one of them refusal-only, that gets one schema
  disposition and no blocking gap, a latency oracle that binds and runs with no operation-level accepted call and
  no completeness gap, and a surface silent on acceptance both carried from planning and first found at compile
  time.
  This unit specifies the binding
  only; it emits no NodeSeeds, WorkNodes, executable queues or build tasks.
gui_related: false
gui_classification_reason: Defines how compile artifacts carry test fixtures; no visual presentation.
depends_on: [DL-512, PNC-013, PNC-015, PNC-016, EP-101, EP-102, PWIZ-110, PWIZ-111, ATS-003, ATS-004]
unblocks: [ATS-401]
acceptance_criteria:
  - "Every rule of every contract gets a test target fixed at WorkGraph construction: the one node that owns its enforcement; a designated fixture owner, picked by the companion's deterministic rule among candidates whose added edges keep the graph lawful, whose completion follows every other node its fixtures exercise; or, for a rule surface enforced outside the compile's write scope, each node in the compile that reaches its contract, with the required tests and dispositions an in-scope rule gets, run against the enforcing owner's built surfaces, and no existing owner test standing in for a required case; whichever node a rule binds to, its completion follows every other node in the compile that implements a surface its fixtures exercise (a prior state reached through another node's operation included), and its fixtures count only when run on its final build with those nodes' completed outputs, all named in their receipt; a rule with no lawful target goes through the stage's repair route and otherwise fails certification closed."
  - "A test for a rule surface enforced outside the write scope runs directly against the exact owner build the receiving node resolves, never through the receiving node's code; a run counts only when its receipt binds that build's identity and it matches the receiving node's final owner dependency, a refusal only when that build produced it, and a changed owner dependency needs a fresh run; a failing test keeps the receiving node incomplete until a valid run passes, an adapter or harness fault is repaired through the test-harness route and the test reruns, and a failure that reproduces against the owner's surface waits for the owner's successor plan; in a multi-step fixture these rules apply to its certified step, each earlier step keeping its own surface's rules, and the owner's successor plan is awaited only after every earlier step met its expected outcome and effects and the certified step's exact input passed the approved reference check."
  - "Every rule ends in exactly one disposition on each of its surfaces as its kind fixes them (a declared failure's callable surfaces, a schema rule's built validator plus any separately declared validation surface, a behavioural criterion's named input surface, an oracle criterion's single one): its required tests bound; on a surface whose owner forbids automated access, the human-only disposition with its permitted boundary and lifecycle checks bound as that surface's required tests; for a declared failure that earlier approved outcomes, alone or together, always intercept on a surface (a stated no-op success included), its reachable outcomes bound, with its passing neighbour as defined above, and with code-established coverage evidence and no independent coverage credit for the shadowed result, while any other declared surface that reaches the original result binds that result's own required tests; a named gap evidenced to PWIZ-111's standard, by the planning check or by PlanCompile, for an unisolatable schema refusal, with its passing payload where one is required; or a test gap for each required test that could not be produced, failed its pre-bind check, or has no automatic route. Every surface's outcome and gaps count toward the receiving node's completion for that rule, with credit local to that surface; no rule needs an accepted case on a refusal-only surface; only a declared failure's callable surface can be silent on acceptance, as a carried completeness gap or, when first found at compile time, a block_completion test gap naming the surface; and a bound schema, behavioural or oracle test needs no operation-level accepted call beyond its own required tests."
  - "A schema rule's required tests are one payload for each polarity the approved contract makes possible (a refusal caused by that rule alone, and a passing payload that reaches and satisfies the same assertion in the same applicable branch), a passing payload excused only on recorded code evidence that no accepted input reaches and satisfies the assertion, and a refusing payload only on (recorded code evidence of a kind the companion defines (such as a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome), or, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a recorded deletion witness whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome, which is then its required test), and for an assertion an if selects also a passing payload on each route that can accept a payload under the whole approved contract and, wherever the contract admits one, a contrasting accepted control that still breaks the assertion on a route that does not select it; a declared failure result's are a refusing input and its passing neighbour as defined above, or, only where that definition binds the refusal alone, the refusing input with the surface's evidenced limit recorded, or, on a surface the contract declares refusal-only, the refusing input with its stated effect assertions; or, on a surface the contract leaves silent, the refusing input with the carried completeness gap, or a block_completion test gap when first found at compile time, in place of the neighbour; a behavioural criterion's is one fixture per input condition it lists, each asserting its stated outcome so that a wrong result fails; any other criterion's is its ATS-003 oracle, and a mixed criterion routes each stated obligation to a test that can verify it; no contract is exempt from schema fixtures; each member of a required list or other per-member constraint that stays per-member after the companion's attribution is its own rule, with its own refusing fixture wherever that polarity is possible; on a surface whose owner forbids automated access, any required test that would have to invoke the prohibited action is the owner's permitted boundary and lifecycle checks, and a plan demanding stronger proof is a PWIZ-110 contradiction finding at planning or, when planning missed it, a closed compile failure naming the rule, surface and span."
  - "Every behaviour fixture, and every payload fixture bound to an owner operation or event surface, carries the owner-stated state and effect assertions that apply to its polarity or outcome there, each read through a declared observation surface; where a surface is missing, the carried PWIZ-110 completeness gap stands, or an assertion test gap if the gap was first found at compile time."
  - "Every expected outcome comes from the approved contract and expects only diagnostics the bound surface's approved contract exposes, a schema fixture's isolated assertion, member and reference-validator path otherwise kept as provenance with the coverage limit recorded; a referee case that disagrees with the contract or lacks a contract outcome never binds, and observed planning outcomes are kept only as evidence."
  - "Every behaviour fixture cites its source span and keeps an immutable reference to that span in the approved plan version; before it binds, code validates the fixture record, confirms that its input has the schema result the approved contract specifies for the case, an expected earlier schema refusal included (for a step that uses a value an earlier step issues at run time, its literal parts and declared output bindings), and checks its expected code against the declared failure codes and each earlier step's expected outcome against the approved contract; after substitution, that step's exact input must pass the approved reference check (the approved contract's schema validation with the companion's attribution, run from the approved plan version, never the build under test and never the referee) before the fixture earns credit."
  - "A payload that needs a value the build issues at run time binds through the run-time value route as an immutable, cited recipe with the same schema cases and dispositions as a literal payload, run as every multi-step fixture is run; a recipe with no lawful route is a recorded test gap."
  - "Every multi-step fixture runs each step on its own declared surface under its own build, scope and access rules, the direct-owner and no-proxy rules applying to its certified step where that step's surface is enforced outside the write scope, and harness actions such as a cut binding no surface and earning no credit; it is unsatisfied when a step misses its expected outcome or effects, a value is missing or a substituted input fails the approved reference check; a failure goes to the component the run's evidence identifies (the implementer of the failing step, the adapter or harness through the test-harness route, or the approved recipe or expectation through a successor plan), and a certified-step failure counts against its owner build only after every earlier step met its expected outcome and effects and the certified step's exact input passed the approved reference check."
  - "Every generated payload and behaviour fixture names the surface it binds to, and the fixtures for two separately declared surfaces of one rule stay distinguishable in the emitted bindings."
  - "A named-gap regression input binds only where the approved contract determines its refusal, and never with single-rule coverage credit."
  - "A bounded writer-order record from planning is narrowed at compile time to at most one gap for the still-unbound remainder and cleared when none remains; a test gap's test_gap_policy is set by PlanCompile from what is actually missing: block_completion when an automatic route exists for the missing test or assertion, defer_non_executable_harness_candidate only when the route itself is missing, a missing owner build always block_completion naming that build and never a harness candidate, and a deferred candidate keeps the rule's verification open under EP-101; allow_with_disposition and not_applicable are never used for a rule's required test."
  - "A change after approval to a contract or to a resolved dependency its checks or tests use reruns its checks in the successor plan and regenerates its tests, and the PlanDiffImpactReport classifies every consuming node."
  - "The handoff schema change for payload fixture, behaviour fixture and recorded-gap records, and for per-test outcomes in test_run_receipt, is a recorded companion change, required before any compile uses this unit; it also fixes the per-keyword candidate generators, the named-gap coverage conditions, the effective-assertion definitions and refusal attribution for applicators, the per-member identity, the fixture-owner designation rule, the TestRunReceipt fields that name a cross-node fixture's build inputs (a split rule's included) and an out-of-scope run's owner build, the run-time value route's recipe form, substitution and receipt evidence, the per-step evidence that attributes a multi-step fixture's failure, the applicable-route selector identification, the evidenced-limit coverage check, the deterministic choice of a passing neighbour (its changes beyond the failing condition and its alternate where several routes accept), the impossibility evidence kinds and their proof method, with the
  pattern, length-bound, required-member, discriminated-oneOf same-branch control, out-of-scope alternate arm, selector-guaranteed assertion, false subschema, a named shape with no valid input whose refusal binds from a directly constructed negative candidate, a oneOf arm deletion caught by another arm's accepted input, a deletion-inert oneOf-arm rule keeping its passing fixture with no refusing fixture, deletion witness or test gap, a second match leaving one payload's whole outcome unchanged, in which the same-branch passing control binds, the unchanged payload earns no witness credit, and, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a payload whose whole-contract outcome changes with the assertion deleted binds as the witness with its approved outcome, with no refusing fixture or test gap, a witness beside an attributable refusal where the refusal binds, a wrapper-refusal witness bound with its approved outcome, a separately generated contrasting control, a human-only action bound by its permitted checks, a human-only action whose only required outcome is a refusal inside it, branch-switch, independent-assertion, negation,
  conditional-selector contrasting-control, optional-field passing-control, shared-code semantic-guard, state-preserving refusal and replay scenarios, and one scenario for each graph shape (a single owner, split parallel owners with an early or stale-build pass that must not count, enforcement outside the write scope whose existing owner tests must not stand in for its required cases and whose refusal the receiving node's own check or a different owner build must not satisfy, an integration node that also qualifies as fixture owner, a candidate whose edges would create a cycle, no lawful target, a shadowed declared failure, an absent owner build, a refusal-only surface, a rule bound to both the standalone validator and a separately declared operation where the separately declared operation keeps giving the approved result while the broken standalone validator fails its bound test and completion, a shadowed pair beside a gap on a second surface, a shadowed failure on a refusal-only surface, a shape consumed by a refusal-only operation, a latency oracle with no accepted call and no gap, a silent surface carried and first found at compile time, a local operation beside a read-only standalone validator whose stale-build receipt leaves the node incomplete, a surface with no accepted call on any route bound with its evidenced limit, a shadowed failure on a closed route whose neighbour is the surface's accepted alternate, a failure condition that repeats its route selector, a retired version whose condition is its selector alone or adds a predicate every valid call on that version meets, a closed route covered by several refusal codes whose neighbour is an accepted alternate route, a refusing input or prior state that meets two failures' conditions whose neighbour changes both on the same route, a payload refusal on an owner operation whose forbidden append fails completion, a failure shadowed by two earlier checks together, a closed reply that cannot carry the path of two rules sharing its code, a refusal-only append surface that binds with no passing-neighbour gap, a payload needing a session-issued cursor, where a malformed issued cursor earns no credit, an idempotent no-op that shadows an inner refusal on one binding, a replay success that is its route's only accepted call, a Pause payload after a Start in another node, where a run before Start's output is in does not count and the receipt names it, a Start in scope before a pinned out-of-scope Pause, where a defective Start is a defect of Start's node, a local Resume before a pinned Pause with a literal input, a cursor the adapter corrupts, which goes to the harness route, a stale external prerequisite receipt that does not count, a write-cut-reopen sequence, and a setup step that leaves the wrong state)."
  - "A carried completeness or design gap keeps its PWIZ-012 class and is resolved under that class, not under the test-gap policies."
  - "No NodeSeeds, WorkNodes, executable queues, final node manifests, production build tasks, implementation files or source code are created by this PlanUnit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-512
  - "pm-mail 1125004841-a1d8 (pm-ea-lead, 2026-11-25): a credited kill is a negative fixture and its control a positive one; per-rule fixtures for the other families must come from the WorkNode compiler, the builder or the tooling"
preserved_exact_tokens:
  - "payload fixture"
  - "behaviour fixture"
  - "recorded-gap record"
  - "generated_test_ids"
  - "test_gap_policy"
  - "required_before_completion"
  - "PlanDiffImpactReport"
negative_constraints:
  - Do not count a named gap, a test gap or a rule without its required tests as passing; on a surface whose owner forbids automated access, the permitted boundary and lifecycle checks are its required tests.
  - Do not use an outcome the referee observed as a fixture's expected outcome; only the approved contract sets expectations.
  - Do not exempt a contract's schema rules from their required schema cases, bound as payload fixtures or through
    the run-time value route, and do not invent an opposite-polarity test for a behavioural criterion that prescribes none.
  - Do not give a rule's required test the test_gap_policy allow_with_disposition or not_applicable.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-512, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-102, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-004

### PNC-039 - WorkNode Requests From Deferred Acceptance Criteria Stay Blocked

Jared chose on 2026-11-29 (card TS-K4, answer C) that a requirement whose criteria he approved deferring is not built
until real criteria are written from its text and pass the planning spec checks (Plans/Planning_Wizard.md#PWIZ-112).

```yaml
plan_unit_id: PNC-039
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts a WorkNodeRequest (PNC-013) whose source_plan_unit_ids include a requirement (a PlanUnit
  of any unit_type, as PWIZ-112 uses the word) with a current user_approved_incomplete_item in state approved or criteria_added that defers its acceptance criteria to WorkNode creation
  (Plans/Planning_Wizard.md#PWIZ-112), that drafting meets the item's reopen condition, WorkNodeRequest creation. The
  request is drafted with status blocked and names the item among its blocker refs, and it stays blocked, so Executor
  intake cannot accept it and no WorkNodeRecord is materialized from it, until all four of these hold. First,
  acceptance criteria are written from the requirement's canonical_text during PlanCompile, before any implementation
  attempt of the request: each gives an input and the observable outcome the text states for it, or, for an
  obligation the text states without an input (a latency gate, a visual check), the ATS-003 oracle that verifies it,
  none adds behaviour the text does not state, and a detail the text does not settle is a PWIZ-110 finding with its PWIZ-012 class, never
  invented and never a technical question to the user. Second, the criteria pass PWIZ-110's completeness check, and
  PWIZ-111's referee check, both as the successor plan reruns them (PNC-038), when the requirement, judged on its text and its new criteria, has any of PWIZ-111's four
  risk properties. Third, the criteria enter the approved plan through a successor ApprovedPlanPack version (PNC-015)
  that adds them to the requirement's acceptance_criteria. That version gets its own approval_cas_receipt bound to its
  pack hash and PlanUnit and acceptance-unit index hashes, and its PlanDiffImpactReport (EP-102) classifies the
  consuming nodes; the user's approval of the item authorizes the receipt without asking the user again only when the
  transaction verifies that the diff from the approved version adds acceptance criteria, and their derived acceptance
  units, to units with current approved items and changes nothing else, and any other change in that version needs the
  ordinary approval. Fourth, the successor version's bounded recompile (PNC-015) fixes each new rule's test target at
  its WorkGraph construction, as PNC-038 requires, and PNC-038 has bound their tests: each new rule's required tests are
  listed in the request's test_binding (generated_test_ids or reused_test_ids). A request whose four conditions are all
  met before its compile is certified leaves blocked before certification; only one still missing a condition is
  certified as deferral-blocked. The item closes only when every WorkNodeRequest drafted from its requirement, a split
  into several requests included, has bound those tests, recording the successor version, the check results and each
  request's binding receipt; until then every such request stays blocked under it, and not when the criteria are added: a
  request redrafted from the successor version, including after a restart, stays blocked under the item, now
  criteria_added (PWIZ-112), until that binding succeeds. When all four hold, the request moves from blocked to
  intake_pending; while any is missing it stays blocked. The placeholder criteria stay in the unit, never count as its
  acceptance criteria and are not rules PNC-038 binds tests for. Once approved, the criteria and their tests
  change only through a successor plan, as PNC-038 requires for any fixture or expectation. Compile certification
  accepts a blocked request as deferred under its current item, while a request drafted from a requirement whose only
  criteria are placeholders and that has no current approved item fails certification closed with a finding naming
  the requirement, as PWIZ-012's zero-incomplete gate requires. While blocked and before the successor version adds its criteria, a
  deferred requirement contributes nothing to the request's acceptance_criteria and only its placeholder acceptance units to source_acceptance_unit_ids,
  as lineage that binds no test, while every other source unit keeps its own criteria and acceptance units; the
  request's acceptance_criteria is empty only when every source unit is deferred. From the successor version on, the
  blocked request carries the requirement's new criteria so that PNC-038 can bind their tests. An Activation Decision cannot accept a scope
  that includes a blocked request or a request that depends on one; a scope without them may proceed. This unit needs a companion change, part of the one
  PNC-038 requires before any compile uses these units, made together with it, and no compile uses them until it lands: in
  Plans/plans_to_code_handoff.schema.json, a worknode_request blocker_refs field, a blocker_type for a deferral, and an
  empty acceptance_criteria allowed only while status is blocked with a current deferral item among blocker_refs; in
  Plans/prd_planning_runtime_contracts.json, the planunit_normalization, nodeseed_candidate_drafting and
  worknode_request_construction stage cards passing a row or candidate backed by a current approved item through to
  blocked drafting while still rejecting every other placeholder-only row, a worknode_request_construction step that
  writes the deferred criteria and requests the successor version, whose bounded recompile fixes the new rules' test
  targets at WorkGraph construction, issuing that version's approval_cas_receipt and
  re-pinning preflight currentness to it, an Activation Decision refusal of a scope that holds a blocked request or a request that depends on one, and a
  compile-run rule that certifies a compile whose only open requests are deferral-blocked.
gui_related: false
gui_classification_reason: Defines how compile artifacts gate WorkNode requests; no visual presentation.
depends_on: [PWIZ-112, PWIZ-110, PWIZ-111, PNC-013, PNC-015, PNC-038, PNC-014]
unblocks: []
acceptance_criteria:
  - "A WorkNodeRequest whose source units include a requirement with a current approved deferral item is drafted with status blocked naming the item, is not accepted by Executor intake and materializes no WorkNodeRecord until its criteria are written from the canonical_text, pass PWIZ-110 (and PWIZ-111 when a risk property applies), are added by a successor ApprovedPlanPack version with its own approval receipt (issued without a new user approval only when its diff adds criteria to deferred units and nothing else), and have their tests bound by PNC-038; the item closes only when every request drafted from its requirement has bound its tests, and a request redrafted from the successor version, after a restart included, stays blocked until it."
  - "The placeholder criteria never count as acceptance criteria, the criteria are written before any implementation attempt of the request, and an Activation Decision cannot accept a scope that includes a blocked request or a request that depends on one."
  - "A request drafted from a placeholder-only requirement without a current approved item fails compile certification closed with a finding naming the requirement; while blocked and before the successor version adds its criteria, a deferred requirement adds no acceptance_criteria and only its placeholder acceptance units to source_acceptance_unit_ids, binding no test, and every other source unit keeps its own."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Jared, card TS-K4, 2026-11-29 19:40Z: C, Risky ones now, the rest at build time (/mnt/Cursor/share/puppet-master/2026-11-28-thin-spec-fix/card-ts-k4.json)"
preserved_exact_tokens:
  - "WorkNodeRequest creation"
  - "status blocked"
  - "user_approved_incomplete_item"
negative_constraints:
  - Do not accept, materialize or start a WorkNode from a deferred requirement before its criteria are written, checked, added through the successor version and bound as tests.
  - Do not count placeholder criteria as acceptance criteria.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038

### PNC-042 - What A WorkNode Carries To Its Builder

A builder sees its own WorkNode and the project. It does not see the plan or the talk behind it. In the blind test of
December 22 both failed first tries came from an assignment that retold the customer's text and left one sentence out.
On a feature with 23 obligations, measured the same day, cutting the plan to each obligation's own sentence lost the names
of fields, buttons, columns and pages that 21 of them are checked by, and one obligation reached no assignment at all.
A paragraph without an acceptance item is lost as well. "The refusal is friendly and says that a coordinator can help"
stood beside a rule that every packet quoted: all six builds with the whole plan did it, and none of the eleven with a
packet. So a WorkNode carries whole PlanUnits in the source's own words and adds only what the builder cannot see. A
program lists what no WorkNode carries and what nobody checks.

```yaml
plan_unit_id: PNC-042
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  A WorkNodeRequest (PNC-013) carries its part of the plan in the source's own words and never retells it. A program
  fills every field first, from the ApprovedPlanPack and the WorkGraph. It carries a text as its place and SHA-256,
  and the builder's packet (PNC-044) prints the words that stand at that place. What the program cannot fill, it lists
  as a hole. The writer, the session that drafts the request, answers the listed holes and adds nothing else. Each
  answer is marked as the writer's, says why the source does not settle it and gives the value itself. Where behaviour
  stays as it is, that value is what the build does today. Only the source can leave a point to the builder. Where an
  answer narrows or contradicts the source, the source holds and the builder reports it. The objective names the work
  in one line and binds nothing.

  The table under this unit gives, for each field, what it holds, who fills it from what, what notices when it is
  missing or wrong, and who may change it after Approve And Build.

  The program lists nine kinds of holes:
  - an input whose empty, missing or repeated value has no stated meaning at one of its ways in, such as the empty
    number in member find --phone "";
  - two requests that touch one file or one surface and list no agreement;
  - a must-call entry that does not say what the code handles;
  - a thing this request makes for another one that none of its checks looks for;
  - a name, address or message a check looks for that the packet does not contain;
  - no file for the builder's own tests;
  - a folder in the place its unit owns, without the exact path of each file made there that neither that place nor a
    must-call list names;
  - a sentence of a carried PlanUnit that no acceptance item shows, with neither a check of its own nor a reason why it
    is only context;
  - a PlanUnit that two requests build, without the reason.

  request_carry_check is the program that lists the holes and proves a request complete. It runs at the end of
  worknode_request_construction and of check_writing (PNC-043), in final_compile_audit_repair and at Executor intake
  (H-006). It reads the plan's side from the ApprovedPlanPack itself, never from the request or its sender, in the form
  of approved_plan_index (Plans/plans_to_code_handoff.schema.json). It refuses a pack that leaves out a part of that
  form, such as the build rules of a unit, the questions, the journeys or user_sources, an amendment that stands under
  its title in a source of the plan, or the text of a project file that a must-call list names as there already. The
  title of an amendment is every line there that names a unit or a decision and whose first or second word, behind any
  marks or a number, is "amendment" or "amendments", in whatever letters. So a plain sentence that begins like that,
  such as "The amendment to PU-1 was refused.", is quoted as an amendment too. Of every other project file the program
  needs only the name. Every PlanUnit, requirement, acceptance item and decision that an entry of the pack names stands
  in the pack, except what an exclusion leaves out. No two of its sentences, PlanUnits and decisions share an id. The
  decision behind the place of a unit, behind the driver it goes without and behind a comment rule that was changed
  names that unit, one of its requirements or nobody.

  Nothing the user said is lost in a pack, and nothing is built that nobody asked for. The field user_sources names the
  sources that hold the user's own words, in the order they were said, and no other. It is refused with a source that
  holds a PlanUnit or a card. Every sentence of a source it names stands in the plan's list with its account (PWIZ-113),
  or is one of the questions the pack gives for an answer. A title changes nothing about that, not even "Amendment to".
  A number, a letter, a tick or a box of any kind in front of a sentence is listed with it or by itself, because it can
  be the answer. A dash, a star or a dot there says nothing and may be left out. Every other source of the pack is named
  by at least one place in it. Each requirement of a PlanUnit has a sentence of the user that ended in it and still
  holds, be it in a request, in the answer to a question or a card, or in a document the user gave. A decision keeps no
  requirement alive, because it only answers a wish. Two requirements need no wish, because a standing rule demands
  them. PWIZ-134 is the only requirement of the setup unit and PWIZ-117 that of the driver unit, and by that a program
  knows these units.

  A program that cuts a pack down to one feature keeps only the names that stand in the cut pack. It leaves out an entry
  that has none left, because an empty list binds the whole product. It keeps a message whole or leaves it out. A
  sentence of such a message that only another feature builds binds nothing in the cut pack, with the reason "Another
  feature builds it." A source that no place names any more is left out as well.

  In the same way the program first holds each request to its own form, worknode_request in the same file. A finding
  keeps the request in request_draft and goes to the writer, or to planning when the plan itself lacks the answer. A
  request passes only when all of this holds, and each point is asked of everything the packet prints and of everything
  the request builds, never of one kind of entry alone:
  1. The text at every place that the pack or the request names still has its SHA-256, and the request was drafted from
     a version of the plan that the pack lists as approved. After a change of the plan (PNC-015) a request that the new
     version leaves as it was keeps its version and its accepted checks. A new version leaves each earlier text at its
     place and adds its own behind it or in a source of its own.
  2. Every PlanUnit the request draws on stands in it whole: title, reasons and every paragraph. It draws on each unit
     it builds, each unit it quotes from, and each unit that an amendment in it changes. From the user's words it is the
     whole paragraph, list or table around a sentence the plan ties to one of the request's requirements (PWIZ-113), and
     no other paragraph. A line that ends in a colon is one paragraph with all that stands deeper behind it, be it list
     entries, table rows, quoted lines, code or indented lines, also when blank lines part them. So is a list entry with
     all that stands deeper behind it. What marks a list entry is a hyphen, a star, a plus, a short or long dash or a
     middle dot, each with a blank behind it, a bullet, an empty, ticked or crossed box (☐, ☑, ☒), a tick, a number with
     a point or a bracket, a single letter with a bracket, or the bar of a table row. Blank lines inside a block of code
     part nothing. Where no line with a colon introduces them, entries that stand apart are paragraphs of their own,
     like the answers of an interview. An answer comes with its question wherever it is quoted, because "No." alone
     tells a builder nothing. A message that answers several questions comes with all of them. And every text comes with
     its later amendments and with what replaced it, also where only a part of it stands in the packet to explain a
     term, or where it is listed as not built here. What the request neither builds nor needs for one of its own texts
     stands in no packet, be it a PlanUnit, an amendment, a question or a paragraph beside one that it needs.
     Each sentence of the user and of a PlanUnit that stands in the packet has one account, and no other sentence has
     one here. What stands there only behind an id in not_built_here has the reason of that entry as its account. A
     sentence the plan never listed goes back to planning. A sentence of the user has the account the plan gives it:
     built here, with the acceptance item it ended in; built by another request, with that request's id; the definition
     of a term; taken back, with the place of the words that replaced it, which stand in the packet too; or binding
     nothing, with the reason the plan recorded. Only what the user said later, in numbered sentences, changes or
     replaces words of the user: a later place in the same source, or a source further down in user_sources. A sentence
     of the plan gives way to any text of the plan or the user, wherever that stands, as long as the replacements do not
     lead back to it. A program numbers the sentences of a carried PlanUnit in the same way. Each of them is shown by an
     acceptance item, is built by another request, is taken back, has a check of its own in done_when, or is listed as
     context with a reason.
  3. Every acceptance item held here belongs to one of its PlanUnits. Every other item of those PlanUnits, and every
     journey that crosses them (PWIZ-114), stands in not_built_here with the request that holds it.
     Across the WorkGraph three lists are empty: the items held by no request or by two, the sentences that no request
     builds for each requirement they are tied to, and the names in quotation or code marks in those sections and
     paragraphs that stand in no packet.
  4. Every defined term that stands anywhere in the packet comes with its full definition: the whole paragraph, list
     entry or table row that defines it, with all that stands deeper behind an entry, from every place where the plan
     defines it. That is so in a card nobody was asked about, behind an id in not_built_here and in a reason of the
     writer too. A term is explained by nothing else, and only where the packet uses it. The packet uses a term where
     its words stand as whole words behind each other, the last one with at most two more letters, such as "values" for
     Value; "page" does not use Age. A word in another form allows the definition and does not demand it, such as
     "deliveries" for Delivery. Both have the same beginning then, of at least three letters, and at most three letters
     are left behind it on either side. A shorter term is that beginning as a whole. So is an abbreviation in capital
     letters, such as "ID" for IDs. A straight and a curly apostrophe count as one sign, and so do a plain hyphen and
     one that holds a line together, wherever the program looks for a term, for a name that a card has or for words of
     the plan. What a check looks for and the names of functions and files count letter for letter.
  5. What requests share stands in each of them, and in no other, with the same value and one owner, and an input two
     of them read has the same meaning in both. When a later one changes a file of an earlier one, what they share also
     names the acceptance item of the earlier one that has to keep holding. The item it names is held by one of them,
     and its words stand in the packet of each. A PlanUnit in two requests stands in both with one reason.
  6. Every file, also each one in implementation_surfaces, is an exact path, never a folder or a pattern. A surface
     there that is no file has one spelling, so that two requests write it alike: its kind in small letters, a colon,
     one blank and its name without quotation or code marks, as in "table: trips". Behind a kind, a file, a pattern or a
     place in a folder of the project is refused, also when other words stand around it, as in "function: main in
     src/start.py", because a file has its path alone as its spelling. A file lies in its unit's own place (PWIZ-118) or
     holds the builder's own tests. A file the plan names in that place is in the project already or in the list of a
     request. Requests that may run at the same time change no file in common. PNC-016 says what sets an order, and
     Plans/Planning_Wizard.md#PWIZ-156 what may be the cause of one.
  7. Every must-call name exists in its file, or an earlier request or this one makes it, may change that file and has
     the name in its own packet. Where the plan names the PlanUnit that makes it, the entry names the request that
     builds that unit.
  8. Nothing is stated twice: the request has one id that no other request has, each text has one passage, each input has
     one row for each way in, each term has one entry for each place that defines it, and each agreement, function and
     check has one entry. So one request cannot say two things about one input.
  9. The request adds nothing to the plan. Every answer of the writer fits a listed hole and is marked as the writer's,
     and no hole is left. A request builds nothing that the plan excludes for it, be it an item, a journey, a sentence,
     a PlanUnit, a requirement, a file, a folder or a document. not_built_here lists it with the plan's reason, and what
     another request holds with that request, and nothing else. Each check belongs to an item held here. Every place,
     wall, document, silencing switch, heavier test, recording recipe, driver and decision among its build rules is one
     the plan gives one of its units, and none that the plan gives them is missing. Its owner_refs name its units, its
     contracts and the sources that hold these. Every rule fixture and reused test among the build rules is one its
     test_binding lists, because the compile binds those (PNC-038). Every PlanUnit, decision, acceptance item and
     earlier request it names exists, and no request waits for itself.

  A packet never gets a whole list of the plan. It gets the entries that name its own units or requirements, and those
  that name none because they bind the whole product, such as "no packages from outside". The carried text of one
  packet stays under 60,000 characters. A feature gets a second WorkNode only where one builder cannot hold it, at the
  latest when its packet would be longer than that.

  One WorkNode builds a PlanUnit. Only a unit that is too much for one builder is split, between its acceptance items,
  and each item keeps one holder. The writer gives the reason in unit_splits, and request_carry_check prints every split
  with its reason in its answer. Both packets carry the unit whole, and each names the items the other one builds.

  One WorkNode builds units of one feature. So its units have the feature, the feature folder and the map entry in
  common, and with the whole project the document rule and the comment rule. A pack is refused in which two units of one
  feature have two feature folders or two map entries, or any two units different document rules or comment rules. With
  or without a slash at its end it is the same feature folder. A unit whose files lie outside the feature folder stands
  in a request of its own. Three build rules can differ between two of its units: the decision behind a place without a
  layout, the recording recipe and the driver. Where they differ, that field lists the value of each unit. Places,
  walls, documents, silencing switches and heavier tests are lists anyway and hold those of all its units.

  A card nobody was asked about (PNC-041) goes along in context_records, as context only. No field of the request rests
  on it: it is no decision, no check looks for a name that only the card has, and no other word of the request repeats
  one, be it in an answer of the writer, in its reason, in the objective or in a command. The program knows such a name
  by the marks around it, in the card or in the request: single or double quotation marks, straight or curved, or code
  marks. A name of several words that the card marks counts without marks too, and in capital and small letters alike. A
  name of one word may be an ordinary word, such as Read. It counts in marks, or in the letters of the card where it
  does not begin a sentence. A card recorded as already settled does not go along; the words that settle it do, among
  the decisions.

  Not held by a program: that a stated meaning is right, that the item a sentence names really shows it, that a sentence
  called context is no duty, that no used term lacks a definition, also one that stands there only in another form, such
  as "duties" for Duty, that no word of the request repeats a name of a card that neither of them marks, that two
  different fields agree, that no decision demands something that no acceptance item shows, that one builder could not
  hold a feature that has a second WorkNode, and that of two requests that may run at the same time neither changes what
  the other one does. The session that accepts the checks reads for all nine (PNC-043). Nor does a program see that a
  wait has a cause; independent candidate review reads for that (PNC-016). Held by nothing before the builds are joined:
  a name two builders share and nobody listed.

  Plan review looks for what a pack can hide from the program (PWIZ-113): a source left out of user_sources although a
  decision, an amendment, a definition or a replacement quotes the user from it, messages in the wrong order, a wish
  listed as a question, one number for more than one sentence, a second paragraph of a list entry or a definition that
  stands flush and so counts as a paragraph of its own, and a wish about how everything is built that became a decision
  for some units only or none at all.

  The stored row of a request (worknode_request in Plans/storage_value_registry.json) has a closed list of fields and
  holds none of those under carried. Its next version names the request artifact and its SHA-256, and its migration
  rule keeps Executor intake from accepting a request before that version exists.
gui_related: false
gui_classification_reason: Defines what a compile artifact carries to its builder; no visual presentation.
depends_on: [PNC-012, PNC-013, PNC-015, PNC-016, PWIZ-110, PWIZ-113, PWIZ-118, PWIZ-130, PNC-014, PWIZ-014]
unblocks: [PNC-043, PNC-044]
acceptance_criteria:
  - "A request that retells is refused: a changed carried text, a sentence of the user's words without an account, an answer without its question, a text without its later amendment, or a defined term without its definition each keeps it in request_draft, and the same request with only that fault mended passes."
  - "A plan section says in one sentence what a save does and in the next that the form sends the field \"phone_number\". A request that carries only the first sentence is refused and the lost name is listed; with the whole section it passes. An obligation that no request holds is listed by its id."
  - "A PlanUnit says that a household that owes more than 60 pounds orders nothing more, and in its next paragraph that the refusal is friendly and says that a coordinator can help. A request that quotes only the rule is refused, and the paragraph is named. With the whole unit it is refused until the second paragraph has a check or a reason why it is only context."
  - "The plan's list of words says under Value that a tool for which nobody has entered a value has none, which is not the same as a value of nothing. A request that carries a text with the word value is refused without this entry of the list, and also with its first sentence alone. A word the plan defines in two places needs both, and a text the plan does not mark as its definition is refused. A word in the reason why a sentence is only context or binds nothing needs its definition too. Where a paragraph stands deeper behind the entry, the entry without it is refused, and a flush paragraph behind it is refused as no part of the definition."
  - "A defined word that stands only in a card nobody was asked about, behind a decision or a requirement listed as not built here, or in a reason of the writer is refused without its definition and passes with it. So does one that a line break parts in the text. The definition of Entry passes beside a text that says entries, and a request without it passes too. A text that says values is refused without the definition of Value. One that says page neither needs the definition of Age nor may bring it. The definition of a word the packet does not use is refused."
  - "The user writes \"Each of them writes down three things:\" and a list with a blank line between its entries. A request that carries only the entries is refused, and passes with the whole list. The same holds for a list right behind that line, for a list with any other of the marks above, for quoted lines and for code. A paragraph of another request behind that list is refused. Half a block of code is refused too, also where a blank line parts it. In an interview without such a line each answer passes by itself, and the answer another request builds is refused beside it."
  - "A packet with a PlanUnit another request builds is refused by that passage, also when it stands in one passage with a unit of its own, has its later amendment beside it, or defines a word nothing else in the packet uses. Without it the packet passes. Where a text of the packet uses a word that unit defines and the unit was amended later, the whole unit and its amendment stand in the packet, and it passes."
  - "A PlanUnit in two requests is refused until both give the same reason, carry it whole and name the acceptance items the other one builds."
  - "A card nobody was asked about, unless it is recorded as already settled, stands as context in every request that builds a unit it cites, and in no other. A request that carries it as a decision is refused. So is one with a name marked as the plan's that stands only in such a card or in words that were taken back; it passes when a text that still holds has the name."
  - "A check that looks for a label only such a card has is refused, also when an answer of the writer has the label too. So is every answer of the writer with such a label in marks, be it an agreement, the meaning of an input, what a function handles, an expected result or a reason, and so is every field of the request that repeats a label of two words the card has in marks, in capital or small letters, the objective and a command included. A label of one word, such as Blank, is refused in marks, and in the card's letters in the middle of a sentence. The ordinary word blank passes. All of them pass when the user's words, the plan, an acceptance item or a file of the project has the label."
  - "Every field is filled by the program with the place it came from, or is an answer of the writer to a hole the program listed, marked and with its reason; an answer to no listed hole is refused."
  - "A decision that names no unit and no requirement, such as no packages from outside, stands in every packet. One that names only other units stands in none."
  - "A wish of the user is not lost between two requests: one that says another builds it is refused unless that other one carries the wish's words and holds an item for its requirement."
  - "Two requests that change one file are refused while their order is soft, parallel_ok or only one to complete. They pass when the later one starts only after the earlier one is complete and their agreement names the item that has to keep holding, where that file cannot be divided or another cause of PWIZ-156 sets the order. Without such a cause a file that can be divided goes back to planning (PNC-016). An agreement that names an item nobody has, or one that only a third request holds, is refused in both. A defined word that stands only in the item it names needs its definition in both packets."
  - "A unit whose place is a folder gives a hole until the writer names each new file there by its exact path. A request that lists the folder itself, or a file outside the place, is refused, in a new product too."
  - "A request is refused when its implementation_surfaces name a file outside its unit's place, be it one of the project, of another unit or one nobody planned, or a folder or a pattern. The same file, folder or pattern behind a kind, as in module: src/session.ts or function: main in src/session.ts, is refused too, and so is a surface in another spelling, as in table:trips or with its name in quotation marks. A file of that place, its own test file and a surface that says its kind, such as page: /me, pass."
  - "A file the plan names in a unit's place that is not in the project and in no request is refused by its path. A unit that only proves something the project has passes with no file to change."
  - "The answer \"Yes.\" carried as a decision is refused without its question and passes with it. One message with the answers to three questions passes with all three and is refused without one of them."
  - "A sentence that a later one replaced is refused while the request still builds it, and passes once its account says taken back and names the place of the new words. An amendment that only adds takes no sentence back."
  - "A sentence of a PlanUnit that a decision higher up in the same document replaced passes. Two sentences of the plan that replace each other are refused."
  - "A wish of the user whose account names itself, an earlier sentence, an older message, a PlanUnit, a decision or a list of words of the planner, a card or the question as the words that replaced it is refused, and so are two wishes that replace each other. One that names a later sentence, a later message or an answer of the user passes."
  - "A pack is refused by the name of the source when user_sources leaves out one that holds a wish or an answer, or names one that nobody has or that holds a PlanUnit or a card. With the user's own sources in it, and no others, it passes."
  - "A pack whose decision names a PlanUnit the pack does not have is refused by that name, and passes once the decision names only what stands there. The same holds for the names in an exclusion, a journey, an input, a card, a must-call entry and a sentence, and for the decision behind a unit's place, behind the driver it goes without and behind a changed comment rule. Such a decision that names only another unit is refused. One that names the unit, a requirement of it or nobody passes."
  - "A request is refused when its card names a recording recipe the plan does not give the unit, leaves out the one the plan gives, or names a rule fixture or a reused test that its test_binding does not list. With the plan's recipe and the tests of its test_binding it passes. A silencing switch the plan does not give and an owner that is none of its units, contracts and their sources are refused in the same way. A pack that does not say whether a unit has a recording recipe is refused."
  - "One request that builds two screen units passes when its card lists the recipe of each, and is refused by the name of the unit whose recipe is missing. The same holds for two drivers and for two decisions behind their places. A third value that no unit has is refused. A pack is refused by the name of the rule when it gives two units of one project different comment rules or document rules, or two units of one feature different map entries or two feature folders. Two features have a map entry and a folder each. A feature with one unit in its feature folder and one whose files lie outside it passes in two requests, and is refused in one."
  - "A request drafted from a plan version the pack does not list is refused, also when every request of the WorkGraph names that version. After a change of the plan a request it leaves as it was passes under the earlier version, beside one drafted from the new version. One whose PlanUnit was amended is refused until it carries the amendment. A new version that puts its own text in front of an earlier one is refused by the name of that source, and passes with its text behind it."
  - "A pack that has only the names of the project's files passes while no must-call list names one of them as there already. With such an entry it is refused by the name of that file until it holds the file's text."
  - "A request that explains a term with a definition the user amended later is refused without that amendment and passes with it. The same holds for a definition that is a part of an amended PlanUnit or decision, and for a wish that a later message changes or takes back, whether it is listed as not built here or stands in one paragraph with a definition."
  - "A pack is refused when a source of the plan holds an amendment of a PlanUnit under the title Amendment to PU-1 and its amendments leave it out, also with the title in stars, in small letters or right above the text. So it is under Second amendment to PU-1, Amendments to PU-1, Amendment: PU-1 and Amendment PU-1, and with the plain sentence The amendment to PU-1 was refused. With the entry it passes. A line that has the word further back, such as The second amendment to PU-1, needs no entry."
  - "A pack is refused by the words nobody listed while one sentence of a message of the user has no account, be it the second one of a paragraph, the last one under a title or an entry of a list, and passes once each has one. In a pack cut down to one feature a sentence that only another feature builds passes with the reason that another feature builds it. A pack without that message passes, and one that still holds its text while nothing names it is refused by the name of that source."
  - "The user answers \"Thanks. 25. Good night.\" The pack is refused by \"25.\" while only the other two sentences are listed, and passes with all three. An answer that is only 👍 is refused in the same way. Of \"20. Closed ones too\", \"☑ Closed ones too\", \"☐ Closed ones too\" and \"[ ] Closed ones too\" the words alone are refused, and each passes with its number or its box. \"- Closed ones too\" passes with the words alone."
  - "The plan explains Helper's log with a straight apostrophe and the user writes it with a curly one. The request is refused without the definition and passes with it. The same holds the other way round, and for Check-in with a plain hyphen and with one that holds a line together. The name of a card nobody was asked about, such as Pick-up, is refused in either spelling, and passes when the user or the plan says it in either spelling."
  - "Two units of one feature pass when one names its feature folder src/visits and the other src/visits/, and so do requests that write it the other way round. Two different folders are refused."
  - "The user asks for an import and later says: no import at all. A pack in which a PlanUnit still has the requirement of the import is refused by the name of the unit and the requirement, also when a decision names that requirement. It passes without that unit, and with it when another sentence of the user that still holds asks for the import, be it in a message, an answer or a document the user gave."
  - "A pack without the build rules of a unit, the questions or the journeys is refused by the name of what it leaves out. A request that leaves out a field of its form, leaves one empty that needs content, or has one the form does not know is refused by the name of that field. Of two requests with one id both are read, and the double id is a finding of its own."
  - "One request that builds two units passes when one unit calls what the other makes: its must-call entry names the request itself, the file stands in its list and the name in its packet. A request that builds only the calling unit and names itself as the maker is refused."
  - "A request is refused when its own test is a file the plan names as the place of another unit or in a must-call list, and in a project without tests when it is any file that is there already. A new test file beside the code of another unit passes."
  - "A request is refused when not_built_here lists an item or a journey it holds, or a wish, a PlanUnit or a requirement it builds, even when the plan excludes it, an unknown item, or an exclusion of the plan with another reason, and when it changes a file outside its unit's place, names a PlanUnit nobody planned, or passes an answer of the writer off as the program's. A wish that the plan excludes for one unit only is built by the request of another unit without a finding."
  - "Every name, data shape and order of events two requests share has one owner and the same value in both, every file in write_set_candidates is an exact path, and the builder's own tests have a file there. A request that carries what only two others share is refused."
  - "A plan that is silent on member find --phone \"\" gives a hole, and the request passes once the writer has answered it. A second row that gives a missing phone another meaning is refused."
  - "The request keeps places and SHA-256 values, and the packet prints the words themselves."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: source_words_lost_before_the_builder
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, scripts/pm-prd-planning-runtime-validate.py, scripts/pm_request_carry_check.py, scripts/pm_request_carry_examples.py]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 1 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-01, G-02, G-08, G-13 and G-43 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Blind test of 2026-12-22, jobs E1 and H1 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/blind2014/results/two-arms.json)"
  - "Thirteen judged drafts, 2026-12-08: most confirmed faults came from the packet a program made (/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/newformat/RESULT-sol.md)"
  - "One feature with 23 obligations in a plan of 13,434 words, measured 2026-12-22: 21 are checked through names outside their own sentence, one went to no assignment (pm-mail 1222095242-9dc6)"
  - "Website run of 2026-12-22: eleven packets that each held the plan's whole lists of decisions, operations and data shapes had 85,661 to 158,349 characters (pm-mail 1222114405-0f60)"
  - "The same run: no builder was told the confirmed choices, the assumptions and the journeys, and some read the answer \"No.\" without its question (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/chain/KILN-TABLE.md)"
  - "Writers' test of 2026-12-22, eight texts and 16 drafts a form: right first builds were level at 14 each, retold drafts changed 2 of 150 duties and carried ones none, one builder built work of another assignment that stood in its passage, and 5 of 10 carried packets missed a later amendment (pm-mail 1222122635-b682 and 1222122646-a707)"
  - "Builds of two large plans, 2026-12-22: the friendly refusal came out right in 6 of 6 builds with the whole plan and in 0 of 11 with a packet, the tool without an entered value in 6 of 6 and in 1 of 7 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/large2022/lost-in-the-cut-W1.json and /mnt/Cursor/PM-Experiments/worknode-integration/handoff/large2022/lost-in-the-cut-F1.json, pm-mail 1222131600-5df0)"
  - "Ten rules from 36 builds of 2026-12-22, rules 1 to 8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/WRITER-RULES.md)"
  - "Eight judged pairs of writers, 2026-12-22: no file for the builder's own tests, the empty search value, a draft that contradicts itself (pm-mail 1222093242-d0e6)"
  - "First reading of the plan stack, 2026-12-23, points H1 to H5, M1, M3, M4, M7 and M8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md)"
  - "Second reading of the plan stack, 2026-12-23, points 1 to 8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Third reading of the plan stack, 2026-12-23, points P1 to P5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-3/RULINGS.md)"
  - "Order for the next plan change, 2026-12-23: every name in the pack is in the pack, and what the second reading left for later (pm-mail 1223151122-da96, /mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/next-plan-change.md, part B, point 4)"
  - "Order for the program that prints the packet, 2026-12-23: what a check of every value of a request let pass while that order was written (pm-mail 1223170814-1a9f and 1223172112-d0f6)"
  - "First reading of plan change B, 2026-12-23, points H1 to H5, M1 to M4 and the low ones (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-1/RULINGS-programs.md)"
  - "Second reading of plan change B, 2026-12-23, points 1 to 12 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
  - "Third reading of plan change B, 2026-12-24, rulings 1 to 5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-3/RULINGS-3.md)"
  - "Jam plan, 2026-12-23: the user's thirteen answers stand in one list with blank lines, and each binds other parts, so a list is one paragraph only behind a line that introduces it (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/chain)"
preserved_exact_tokens:
  - "request_carry_check"
  - "not_built_here"
  - "built here"
negative_constraints:
  - Do not retell, shorten or merge a carried text in the request or in the packet.
  - Do not let the writer fill a field the program can fill.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

"New plan version" below means a successor ApprovedPlanPack under PNC-015. "Acceptor" means the session that accepts
checks (PNC-043); its yes stands in the check_acceptance_receipt and needs no new plan version.

| Field | What it holds | Who fills it, from what | What notices when it is missing or wrong | Who may change it after approval |
|---|---|---|---|---|
| `user_sources` of the approved_plan_index | The sources that hold the user's own words, in the order they were said, each with all its sentences in the plan's list | Program, from the messages, answers and approvals of the plan pack | One that is unknown, holds a PlanUnit or a card or has a sentence nobody listed, and one left out although a wish or an answer in it is listed: `request_carry_check`. One that only a decision, an amendment, a definition or a replacement quotes, and a wrong order: plan review (PWIZ-113) | New plan version |
| `request_id` | The request's own id. A redraft keeps it, and `worknode_ref` in its `unit_stage_card` repeats it. | Program | Schema; a second id: `request_carry_check` | Nobody |
| `carried.passages` | Every PlanUnit it draws on, whole, the whole paragraphs of the user's words behind its requirements, the questions to each answer among them and every later amendment to a text the packet prints, each with place and SHA-256; for each sentence, its account, for one that was taken back the place of what replaced it | Program, from the pack (PWIZ-113); the writer for a sentence of a PlanUnit that no acceptance item shows | `request_carry_check`; a duty called context: the acceptor | New plan version; the writer's accounts: the acceptor |
| `carried.terms` | For each defined term that stands in the packet: the source's own full definition | Program, from the sentences the plan marks as definitions (PWIZ-113) | `request_carry_check`; a used term nobody defined: the acceptor | New plan version |
| `source_acceptance_unit_ids`, `acceptance_criteria` | The acceptance items it holds, all four parts unchanged | Program, from the PlanUnit's `acceptance_item_refs` (PDS-003) | `request_carry_check` | New plan version |
| `carried.decisions` | Decisions, recorded assumptions (PWIZ-012) and contracts (PWIZ-110) that name its units or requirements, or name none and bind the whole product, the words that settle a card about one of its units (PNC-041), and each PlanUnit without an acceptance item that names one of its requirements (PDS-003), whole and in their own words | Program, from the pack | `request_carry_check` | New plan version |
| `carried.input_meanings` | For each input at each way in (form, import, call, file): what an empty, a missing and a repeated value mean | Program, from the operation's contract (PWIZ-110); the writer where the contract is silent | A missing row: `request_carry_check`. A wrong one: the acceptor | The contract's rows: new plan version. The writer's: the acceptor |
| `carried.must_call` | The code it must call, there already, made by an earlier request or made here: name, file, what it handles and what it leaves to the caller | Program: name and file, from the PlanUnit's `must_call` (PDS-003, PWIZ-130). Writer: what it handles, read from that file where it is there already | `request_carry_check` finds the name in the file, or in the packet of the request that makes it; after the build the must-call check of PG-062 | As PWIZ-130 says |
| `carried.agreements` | What it shares with another request, or only with its own check: the exact name, data shape or order of events, the one request that owns it and those that use it, none when only the check does. Over a file that a later request changes too, `keeps_acceptance_item_ref` names the item that has to keep holding | Program, word for word from interface bindings (PWIZ-110) and later units' must-call lists; the writer for what the plan leaves open, such as field names and element ids | Two sides that differ, an entry that only other requests share, a file changed later without that item, an item none of them holds, and words marked as the plan's that stand in no text that still holds: `request_carry_check`. A shared name nobody listed: only the joined build | The plan's: new plan version. The writer's: the acceptor, in every request that names it at once |
| `write_set_candidates` | The files it may create or change, each by its exact path; no directory and no pattern | Program, from implementation_surface_mapping and the place in `feature_folder`; the writer for new files in a folder | A pattern: schema. A folder, a file outside the place, and one that two requests change side by side: `request_carry_check`. After the build H-010 | The acceptor (PNC-044); outside that place also a new plan version |
| `implementation_surfaces` | What its work touches: each file it changes or proves, by its exact path, and any other surface it shares with another request, by its kind and its name, such as `table: trips` | Program, from implementation_surface_mapping | A folder, a pattern, a kind in another spelling or a name in quotation or code marks: schema and `request_carry_check`. A file outside the place or behind a kind: `request_carry_check`. A shared page or table nobody listed, or one of another part: only the joined build | As `write_set_candidates` |
| `carried.new_files` | For each folder of its place: the exact path of each file it makes there that neither that place nor a must-call list names, besides its own tests; each also stands in `write_set_candidates`. None where it makes none. | Writer | `request_carry_check` | The acceptor |
| `ordering` | The requests it waits for and with what effect (PNC-016), and in `ordering_reason` the function, the promise, the standing rule or the one file that cannot be divided, or for a wait only to complete the check or the journey, that is the cause (PWIZ-156) | Program, from the plan and the WorkGraph | Two requests that change one file without an order: `request_carry_check`. A wait without a cause: independent candidate review | Follows the WorkGraph |
| `read_set` | The files to read first: those of its must-call list that it does not make itself, and the ones it changes that exist already | Program | `request_carry_check` | Free: a builder may read more, and the run records it (PNC-044) |
| `carried.own_tests` | The files for the builder's own tests, which also stand in `write_set_candidates`. A test never goes into a product file. | Program, from the project's test layout (test_repository_discovery); the writer when the project has none | `request_carry_check`, also for a file the plan names as the place of another unit or in a must-call list, and in a project without tests for every file that is there already. A test inside another product file: only a reviewer | The acceptor |
| `carried.check_looks_for` | For the check of each item, every address, label, message, id, command and value it looks for | The check's writer (PNC-043) | An item without an entry once the checks are written, an entry for an item it does not hold, and a name that the packet does not contain or that only an unasked card has: `request_carry_check`. Something the check looks for and does not list: the acceptor | The acceptor, together with the check |
| `carried.done_when` | Done conditions, each a command and its expected result: for what it makes for another request and none of its checks looks for, and for a sentence of a PlanUnit that no acceptance item shows | Writer | `request_carry_check` | The acceptor |
| `carried.not_built_here` | The acceptance items of its PlanUnits and the journeys across them that another request holds, with that request's id, and each thing the plan excludes, with its reason, unless it names only other units or requirements | Program, from the WorkGraph | `request_carry_check` | Follows the WorkGraph |
| `carried.unit_splits` | For each of its PlanUnits that another request builds too: the requests and why one builder cannot hold it | Program: the unit and the requests, from the WorkGraph. Writer: the reason | `request_carry_check`; a weak reason: the acceptor | The acceptor, in every request of the split at once |
| `carried.context_records` | Each card nobody was asked about that cites one of its PlanUnits, without the already settled ones (PNC-041): decision id, card version, the cited units and the place of its question, options and suggested answer | Program, from the pack | `request_carry_check` | New plan version |
| `feature_folder`, `unit_stage_card` | The build rules of its units: their place (PWIZ-118), which is the feature folder with the walls, or where no layout applies the files and the folders in `paths`, a folder with a slash at its end, with the decision behind it in `decision_ref`; driver and map entry (PWIZ-117), the silencing switches of the plan (PWIZ-119), heavier tests (PWIZ-120), comment rule and documents (PWIZ-121). Where its units have different decisions or drivers, `decision_ref` and `driver` list each of them | Program, from the plan | A missing field: schema. An entry of the plan that is left out or changed, and a place, wall, document, silencing switch, heavier test, driver or decision the plan does not have: `request_carry_check`. Two values where the units have one in common: `request_carry_check`, before any request. A rule the plan forgot: the Auditor | New plan version; a switch approved during the build stands in its approval (PWIZ-119), never here |
| `document_rule_ref`, `recording_recipe_ref`, `rule_fixture_refs` and `reused_oracle_refs` in `unit_stage_card` | The document rule of the project (PWIZ-121), the recording recipe of a unit with screen work, of several such units each one as a list (PWIZ-124), and the rule fixtures and the project's own tests that its `test_binding` lists (PNC-038) | Program, from the plan and from the test binding | A rule or a recipe that differs from the plan, and a fixture or test that the test binding does not list: `request_carry_check`. Whether the test binding lists the right ones: PNC-038 | New plan version; what the compile binds: PNC-038 |
| `plan_versions` of the approved_plan_index, `plan_snapshot_ref` in `unit_stage_card` | The approved versions of the plan pack, the oldest first and the present one last (PNC-015), and the one of them the request was drafted from | Program, from the pack and the approval_cas_receipt of each version | A version the pack does not list: `request_carry_check`. A request that no longer says what the present version says: `request_carry_check`, by the text, item, decision or rule that differs | New plan version |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-012, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-130

### PNC-043 - Checks Are Written And Accepted Before The First Builder Starts

The plan wants one check per acceptance item, accepted by a session that did not write it (PWIZ-124). This unit gives
that work its two stages, its record, and its way back when something is refused.

```yaml
plan_unit_id: PNC-043
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Two compile stages stand between worknode_request_construction and final_compile_audit_repair (PNC-011).

  check_writing. One session writes the one check of each acceptance item the requests hold, journeys included
  (PWIZ-124), and the one of each done condition (PNC-042). It works from the packets (PNC-044) and never takes an
  expected result from code or from an observed outcome. It lists in check_looks_for everything a check looks for. It
  may be the session that wrote the requests. It never builds one of them.

  check_acceptance. Another session, the acceptor, reads the checks of a feature together with their requests. It wrote
  none of them and builds none of the feature's units. For each check it answers five questions with yes or no and a
  reason:
  1. Does the check perform the item's Action through the real surface?
  2. Does it take the item's Second look?
  3. Does every expected result come from the item, and none from code or an observed outcome?
  4. Is there a broken build it would fail on, and which one?
  5. Does everything the packet says about this item agree: the source's words, the writer's answers and what the check
     expects? Two places that say different things are a no, even when the check follows one of them.
  In the same turn it accepts or refuses each answer the writer gave in a request (PNC-042) and each silencing switch
  (PWIZ-119). An answer that makes a choice about the product is a no, whatever reason stands beside it, and goes to
  planning (Plans/Planning_Wizard.md#PWIZ-110). An answer a user can only notice, such as what an empty input means or
  the words of a label, can get a yes, because the summary of the feature lists it with its reason
  (Plans/Automated_Testing_System.md#ATS-404). A reason that calls a sentence context although a user could see whether
  the product does it is a no. No builder starts before the acceptor has said yes to every check of the feature.

  The yes covers what the check says. The run on the unchanged build that EP-3102 wants, a failure for the right
  reason or a pass with a failing broken copy, comes before the check's unit is built. With it the check passes on a
  throwaway version that does only what the item says, and fails on a broken copy of that version. The session that
  wrote the check makes both. A check that no right build can pass fails on the unchanged build too, so that failure
  alone proves nothing. The yes and this first run together make the check accepted under PWIZ-124. So a check that
  needs a driver nobody has proved yet gets its yes with the others and its first run after the driver unit. A driver
  unit holds only the driver's own items (PWIZ-117). No journey crosses it, and a journey gets its first run after the
  driver unit and before the first unit it crosses.

  A done condition is a check in all of this. It is written, accepted, run once before its unit is built and again on
  the final build, and one that fails keeps the WorkNode open. Its expected result stands in for the item and names
  everything the condition looks for. It has no Second look, so the second question falls away. A rule test (PNC-038)
  gets the same yes, and the receipt keeps the one command that runs it.

  A refusal says which question failed and what the check must do instead, in the item's words. It goes to the one
  stage that can mend it: a wrong check to check_writing, a missing or wrong answer in a request to
  worknode_request_construction, and an item that no surface can show or that contradicts another one to planning as a
  PWIZ-110 finding. Only what was refused goes back. After two refusals for one kind of mistake PWIZ-132 applies.

  The check_acceptance_receipt records, for each check, the acceptance item, the done condition or the rule test it is
  for, the SHA-256 of the check and of its request, the answers with their reasons, who wrote the check, who accepted it
  and when, and later its first run. Executor intake (H-006) refuses a request when a check has no yes for the present
  SHA-256 values. Dispatch (H-009) refuses it while a first run is missing, and it refuses a builder who wrote or
  accepted a check of the feature. A check or a request that changes needs a new yes, and the acceptor's yes to that
  change writes it.

  A journey is carried by the request that completes last among those it crosses, and request_carry_check refuses it
  anywhere else. When no order says which one that is, WorkGraph construction adds the others to the holder's
  required_before_completion: the holder waits for them to complete, not to start. A feature in more than one request
  without a journey that crosses them is refused too. The journey counts only on the joined build (PWIZ-114). When it
  fails there, the Verifier who replayed it (PWIZ-125) names one request in the finding: the one that holds the item of
  the failing step, or, when both sides keep their items and still do not fit together, the owner of the agreement
  between them. When the Verifier cannot tell, the Overseer names it from the evidence. That WorkNode is opened again
  for a repair attempt (H-015) with the finding as its brief. Then the build is joined again, and the journey is
  replayed from its first step.

  In every repair the accepted checks of the repaired WorkNode run again, and so do those of each WorkNode already built
  on it. A WorkNode whose checks pass stays as it is, and that run is the record that the repair left it whole. A
  WorkNode with a failing check is opened for a repair of its own.
  A WorkNode that still waits for the repaired one starts when the repaired one's accepted checks pass again
  and, where a review finding asked for the repair, the confirmer of PWIZ-129, or the re-audit of a small feature, has
  answered for it as PWIZ-129 says. PWIZ-129 also says which units start when that answer is not shown.
gui_related: false
gui_classification_reason: Defines compile stages and their record; no visual presentation.
depends_on: [PNC-011, PNC-013, PNC-042, PWIZ-114, PWIZ-117, PWIZ-119, PWIZ-124, PWIZ-125, PWIZ-132, EP-3102]
unblocks: [PNC-044]
acceptance_criteria:
  - "No builder of a feature starts before a session that wrote none of its checks and builds none of its units has said yes to every one of them, and no unit starts before each of its checks has its first run on the build as it stands."
  - "A refusal names the failed question and what the check must do instead, and returns only the refused check or request to the one stage that can mend it."
  - "A check that wants a message its item does not name fails on the throwaway version, goes back to check_writing before a builder sees it, and is accepted once it wants only what the item says."
  - "A done condition whose first run is missing keeps its unit from starting, and one that fails on the final build keeps the WorkNode open, just as a check of an acceptance item does. A rule test whose receipt names no command has no yes."
  - "A journey over two parts that are built side by side passes when its request completes after both, and is refused when nothing orders them."
  - "A packet that says in one field that a missing phone means none and in another that it leaves the phone as it was gets a no and goes back to worknode_request_construction before a builder sees it."
  - "The plan does not say what an empty phone number in the file of members means. The writer's answer that it adds a member without a phone can get a yes, and the summary of the feature lists it with its reason. An answer that a member without a phone may order nothing gets a no, whatever its reason says, and goes to planning."
  - "A request is refused at Executor intake when it or one of its checks changed after the yes, until a new yes names the present SHA-256 values."
  - "A failed journey ends in one named request that is opened again, and the whole journey is replayed on the newly joined build."
  - "A unit repaired after another was built on it leaves that other one as it is when its accepted checks pass on the repaired build, and opens it for a repair when one of them fails."
  - "A review finding sends a unit back. Its accepted checks pass again and the confirmer has not answered: the unit that waits for it does not start. After the answer fixed it starts. After not shown it starts when PWIZ-129 lets it. Wrong: it starts on the green checks alone. A unit that was repaired because its own check failed needs no such answer."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: check_written_to_fit_the_build
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 2 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-03, G-29 and G-30 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Ten rules from 36 builds of 2026-12-22: two of the four wrong builds came from a check that no right build can pass (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/WRITER-RULES.md)"
  - "Comparison with the unit on finished work that has not landed, 2026-12-22: a repaired unit that another was already built on (pm-mail 1222102016-bb33)"
  - "First reading of the plan stack, 2026-12-23, points M1 and M2 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md), and the rule tests of PNC-038 (pm-mail 1222154838-3399)"
  - "Second reading of plan change B, 2026-12-23, point 15 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "check_writing"
  - "check_acceptance"
  - "check_acceptance_receipt"
negative_constraints:
  - Do not let a writer of checks accept them, and do not let a builder write, accept or change a check of its own feature.
  - Do not start a unit on a check that was never seen to fail.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-011, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Executor_Protocol.md#EP-3102

### PNC-044 - What A Builder Reads, What It Sees Of A Check, And How It Asks For More

```yaml
plan_unit_id: PNC-044
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  The builder packet is the task capsule of PP-082 for one WorkNode. A program makes it from the request (PNC-042). It
  prints each carried text in full under its field, a PlanUnit from its title to its last paragraph, and the words
  behind each id it names, also those of a decision, a PlanUnit or a requirement that is not built here. What a packet
  prints is decided in one place, by request_carry_check, which asks its questions of the same list. A later amendment
  stands directly under the text it amends. A sentence that another request builds is marked "not built here" where it
  stands, and one that is only context or binds nothing is marked so with its reason. None of these marks covers the
  words of a decision that names nobody, because they bind every builder. Then come the writer's answers with their
  reasons, marked as such and as giving way to the source, the build rules of the unit and the checks of PG-062 its
  change has to pass. A sentence whose account says taken back is printed apart, with the words that replaced it. The
  cards nobody was asked about (PNC-041) stand last and apart from all that is to be built, under the words "Context
  only. Nobody was asked, and nothing here is to be built." No already settled card is among them: its answer stands
  with the decisions (PNC-041). Nobody writes or edits a packet by hand, and the same request always gives the same
  packet. InstructionLoad (PP-082) records the packet's SHA-256 and its size for the attempt.

  A builder gets the packet and the project at its base commit. It reads the files of read_set first and may open any
  other file of the project; the run records what it opened. It does not get the plan, the request itself, the packets of
  other requests or earlier talk.

  A builder does not see the source of a check for its own items, because a check it could read would fill the holes
  of the packet and hide them. It sees what each check looks for. It runs a check by its id and gets back which item
  failed, what was done, what was expected and what was seen. Of a done condition the packet prints the expected
  result, and its command stays with the request. How a check is run, how it failed on the unchanged build and on which
  broken copy it failed stay in the request and its check_acceptance_receipt. Provisioning Preflight
  (EP-104) leaves the files of those checks out of the builder's workspace, and the Executor runs them from outside
  it. They join the project when the unit is done. A rule fixture (PNC-038) is no such check: it is data taken from
  the contract, the packet prints it, and the builder reports one that contradicts its source under ATS-401. The own
  tests of an earlier WorkNode are no such checks either. A builder that has the file in its list corrects one that
  contradicts its packet and says why in its report.

  A builder that needs more says so in a builder_request and never helps itself first. The table under this unit
  gives, for each need, what the builder_request holds, who decides and whether the plan gets a new version. The
  builder goes on with what does not depend on the answer, and with a safe default where ATS-401 allows one. The
  source holds against an answer of the writer (PNC-042). Any other two places that cannot both hold have no safe
  default: the builder builds neither, not even the one it takes to be right. When nothing else is left, it reports
  blocked and names the builder_request. That stop is no failed attempt. It uses up no retry, and the attempt after
  the answer counts under prerequisite_resume_count (EP-083).

  For two such places the packet gives the builder these words: "If a check, a file list or a sentence contradicts
  another, so that no program can satisfy both, build nothing on that point, no exception either. Quote both places,
  say which reading you would take and what it costs if it is wrong, and end your turn with that question. Build the
  rest. Two rules for different cases are no contradiction."

  The acceptor (PNC-043) says yes to another file only when an acceptance item cannot be met within the listed files.
  More work is no reason. When another request may change the same file at the same time, either that request makes the
  change and the two agree on it (PNC-042), or the two are put in order (PNC-016). A yes adds the exact path to
  write_set_candidates, and a new check_acceptance_receipt names the changed request. Then request_carry_check runs
  again, and the builder goes on with a new packet.
gui_related: false
gui_classification_reason: Defines what a build session is given and how it asks; no visual presentation.
depends_on: [PNC-015, PNC-016, PNC-042, PNC-043, PP-082, PWIZ-118, PWIZ-130, ATS-401, EP-083]
unblocks: []
acceptance_criteria:
  - "The same request gives the same packet byte for byte, every carried text stands in it unshortened, and InstructionLoad names its SHA-256 for the attempt."
  - "A card nobody was asked about stands after everything that is to be built, under the words that say so, and no other part of the packet names it. A card recorded as already settled is in no part of the packet, and the words that settle it stand among the decisions."
  - "A wish for next year that stands in one paragraph with a wish to build is printed with the words that it binds nothing and with the reason the plan recorded. The wish to build beside it has no such mark."
  - "The user says \"No package from outside.\" as a sentence of its own. It is a decision that names nobody, and one request holds the item that shows it. The packet of every other request prints it among the decisions without the words that it is not built here."
  - "A sentence the user took back stands apart with the words that replaced it, and those words stand among what is to be built. A sentence that a later one only adds to stays where it is."
  - "A builder's workspace holds none of the check files for its own open items, its packet names no command, first failure or broken copy of such a check, and a failed run still tells it the item, the action, the expected and the seen result."
  - "A change outside write_set_candidates never starts before the acceptor's recorded yes, and reading another file needs no yes."
  - "The plan gets a new version only when the answer changes something the plan itself states."
  - "A builder whose packet and check run cannot both be right names both places word for word, leaves that point unbuilt and finishes the rest. It never builds what a check wants against the item's words and only mentions it."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: hidden_hole_in_the_assignment
reasoning_tier: high
context_scope: worknode_execution_packet
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 3 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-07, G-31 and G-35 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Sixteen small builds with the words above, 2026-12-22: all eight orders with a contradiction ended in the question, and the eight without one were built whole and nobody asked (pm-mail 1222124225-f34d)"
  - "Test builds of 2026-12-22: two builders saw a wrong check, said so and built the error in (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/READERS-3.md)"
  - "First reading of the plan stack, 2026-12-23, points M2 and M8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md)"
  - "Second reading of the plan stack, 2026-12-23, point 5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Join of plan change B, 2026-12-23: the packet of a request marked a rule for the whole product as not built here (pm-mail 1223211512-2990)"
preserved_exact_tokens:
  - "builder packet"
  - "builder_request"
  - "Context only. Nobody was asked, and nothing here is to be built."
  - "Two rules for different cases are no contradiction."
negative_constraints:
  - Do not show a builder the source of a check for its own open items.
  - Do not let a builder change a file outside its list before the acceptor's yes.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Prompt_Pipeline.md]
```

| The builder needs | What it says | Who decides | New plan version |
|---|---|---|---|
| To read another file | Nothing; the run records it | Nobody | No |
| To change another file | `change_file`: the exact path, the acceptance item that cannot be met without it, what it would change there | The acceptor | Only when the file lies outside the place the plan gives the unit (PWIZ-118); the user is not asked (PNC-015) |
| A listed piece of code that it does not make itself and that is missing or unfit | `must_call_unfit`: the entry and what it cannot do | The acceptor, by the test of PWIZ-130 | Yes, as PWIZ-130 says; the user is not asked (PNC-015) |
| Something the packet does not say, or says in two places that cannot both hold | `missing_information`: the source words and what it would otherwise build differently; for two places, both word for word, which one it would follow and what a wrong choice costs | The route of ATS-401 | When ATS-401 calls the answer material |
| A check that asks for something its item does not say | `check_disputed`: the item's words against what the run showed | The acceptor, as in PNC-043 | No |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Prompt_Pipeline.md#PP-082, ContractName:Plans/Planning_Wizard.md#PWIZ-130, ContractName:Plans/Automated_Testing_System.md#ATS-401, ContractName:Plans/Executor_Protocol.md#EP-083
