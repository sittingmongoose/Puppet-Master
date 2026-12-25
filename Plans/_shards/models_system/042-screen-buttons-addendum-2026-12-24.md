# Shard 042: Screen buttons addendum (2026-12-24)

Source: `Plans/Models_System.md`

Source lines: L10995-L11158

Source SHA256: `25cab78cb65e583869b5da3583480ac9c0192c6f083e081133d1d9b8e509f920`

---

## Screen buttons addendum (2026-12-24)

### MS-222 - Turn A Free Route On

```yaml
plan_unit_id: MS-222
unit_type: command_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Turn on at a free route sends cmd.free_models.route.enable. It is the other half of cmd.free_models.route.disable
  (MS-121, UCC-213): the same owner, the same route, service and policy scope, the same two generations, and a change for
  future choices only.
  First the owner checks that the route is in the current catalog, that it is still free, and that its service is set
  up. If all three hold, the route is on. Its place in the saved order stays as it was. Whether it is rate limited or
  offline at that moment does not matter: it is on and its row says so.
  When the service is not set up, nothing is turned on. The answer is refused with needs_setup, and the page opens
  the setup of that service that MS-121 names. When the person comes back with it done, the page reads the catalog and the
  policy anew and sends Turn on again as a new request, with a new idempotency_key and the generations of that moment.
  When they come back without it, the route stays off.
  A route that is no longer free is refused with no_longer_free. A route that is on already answers already_enabled and
  changes nothing.
  The shapes are enable_request and enable_result in Plans/free_models_route_contracts.schema.json.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MS-121, UCC-213]
unblocks: []
acceptance_criteria:
  - "The service of the route is signed in: Turn on makes the route on, and the next choice may use it. Work that already runs keeps its route. Wrong: a running answer changes its route."
  - "The service needs a sign-in: the setup opens, and after it is done the route is on. Wrong: the route is shown as on while nobody is signed in."
  - "The setup is done and the catalog has moved on meanwhile: the second request carries the new generations and the route is on. Wrong: the first request is sent again and answers needs_setup or stale_generation."
  - "The person cancels the setup: the route is off and the order of the list is as before. Wrong: the route goes to the end of the list."
  - "The route costs money since yesterday: no_longer_free and it stays off. Wrong: it is on and costs money."
  - "The list on the page is older than the catalog: stale_generation and nothing changes. Wrong: the wrong route is on."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: free_route_used_before_it_is_ready
reasoning_tier: standard
context_scope: free_route_enable
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 15"
preserved_exact_tokens:
  - "MS-222"
  - "cmd.free_models.route.enable"
  - "cmd.free_models.route.disable"
  - "enable_request"
  - "enable_result"
  - "needs_setup"
  - "no_longer_free"
  - "already_enabled"
negative_constraints:
  - "Do not turn a whole service on with this button."
  - "Do not create an account or keep a key here."
owner_hints:
  - Plans/Models_System.md
```

ContractRef: ContractName:Plans/Models_System.md#MS-121, ContractName:Plans/UI_Command_Catalog.md#UCC-213, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### MS-223 - Save And Delete A Crew

```yaml
plan_unit_id: MS-223
unit_type: command_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  New crew, Edit, Add member, Duplicate and Delete on Settings, Personas, Crews send cmd.crew.change with operation save or delete.
  The set-up asks for a name, the members, the lead, what members hand on, how work is shared and how many work at once.
  save writes the whole crew: the name, the members in order with one lead or Nobody (saved_crew_lineup), and these three:
  assignment_strategy, which is manager_directed (Manager directed), member_claim (Members claim work) or same_task (Same task for everyone), the three choices of branching.crew.crew-assignment-strategy; parallelism, 1 to 8, with the meaning of
  branching.crew.crew-parallelism; and member_handoff, which is task_summary (what was asked, done, checked and left),
  test_results, screens_and_findings (screenshots with notes) or full_notes (everything the member wrote down).
  Nobody means that each member works alone and the assistant of the chat collects the results (MS-097).
  A crew has at least two members and no Persona twice. The server may run fewer at once than parallelism says
  (branching.crew.max-agents-per-crew), and the page says so.
  Without a crew_id save makes a crew. With one it changes that crew, and expected_revision must be the revision the
  person saw. The answer names the crew_id and the new revision.
  New crew starts from the group New crews start with: branching.crew.crew-members and the values beside it. The lead, or
  Nobody, is the one of that group. When the group is empty, the person picks the members in the form.
  Who leads (branching.crew.crew-coordinator) says who leads then: with a dedicated coordinator the first one that is picked, and with
  the assistant or nobody it is Nobody. The person can pick another.
  What members hand on has no setting and starts with task_summary. All of this is
  copied. Changing them later changes no crew that exists.
  Add member puts one more Persona into the form. Beside a crew that exists it adds the one that is picked at the end of its
  members and is one save of that crew, with its crew_id, the revision the person saw and everything else as it was. Duplicate opens the form with all of that crew and a free name, and saving it
  is a save without a crew_id, so the first crew stays as it is.
  A crew holds no model and no route (MS-097). It is there in every project and in chats without one.
  delete takes the crew_id and expected_revision, asks once and names the crew. A crew that is at work goes on with what
  it started with, because a start takes its own copy (CWR-037).
  A name that is empty or taken, fewer than two members, the same Persona twice, two leads, and an old revision save
  nothing. The form stays open with what was typed and names the fault. A member whose Persona was deleted since is marked,
  and a save with it is refused.
  When Use crews (branching.crew.crew-enabled) is off, crews can still be made and changed. Starting one stays with the
  Crew sheet.
  The commands for a crew template that an old packet named stay rejected. No button sends them.
  Not yet: no stored record holds a saved crew. branching.crew.crew-members is one lineup for new crews and not a list of
  crews. SP-3208 is the step that brings the record. Until it is done, New crew, Edit, Add member, Duplicate and Delete are greyed
  out with handler_unavailable and save nothing. A run knows manager_directed today and not yet the two others. The same step
  brings member_claim and same_task to it, in a project and in a chat without one, and the run's own explicit_static and adaptive
  stay. It also brings member_handoff to the run. A start copies it from the crew. When a member has done its part, that is what
  it hands to the next member and to whoever leads or collects the results.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MS-097, CWR-037, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: New crew is greyed out and says why, and branching.crew.crew-members is unchanged. Wrong: the form opens and the crew is gone after a restart."
  - "Docs Crew with Planner, Builder and Tester and Tester as lead, handing on test results, 2 at once: after a restart it is in the list with all of that. Wrong: Planner leads because it is first, or what members hand on is lost."
  - "A crew with one member, and one with Planner twice: both are refused and the form names the fault. Wrong: they are saved."
  - "New crews start with has Planner and Tester with Tester as lead, and Who leads says the assistant: New crew opens with Tester as lead. Wrong: the group's lead is overruled."
  - "Members claim work is chosen: the saved crew has member_claim, and after a restart the form shows that choice. Wrong: adaptive, or Manager directed."
  - "Docs Crew is duplicated and the copy gets another lead: Docs Crew has its lead as before. Wrong: both change."
  - "The person changes New crews start with: Docs Crew is as before. Wrong: it has the new members."
  - "Two windows change Docs Crew: the second save is refused and what was typed is still there. Wrong: the last one wins without a word."
  - "Docs Crew is deleted while it works: the work ends as it was started, and the crew is no longer offered. Wrong: the work stops."
  - "A request names a model for a member: invalid_args. Wrong: the crew keeps a model."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: crew_saved_without_a_lead_or_with_models
reasoning_tier: standard
context_scope: saved_crew_change
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 7"
preserved_exact_tokens:
  - "MS-223"
  - "cmd.crew.change"
  - "saved_crew_lineup"
  - "branching.crew.crew-members"
  - "branching.crew.crew-assignment-strategy"
  - "branching.crew.crew-parallelism"
  - "branching.crew.max-agents-per-crew"
  - "branching.crew.crew-enabled"
  - "member_handoff"
  - "member_claim"
  - "same_task"
  - "expected_revision"
  - "SP-3208"
negative_constraints:
  - "Do not start a crew with this command."
  - "Do not keep a model or a route in a crew."
owner_hints:
  - Plans/Models_System.md
```

ContractRef: ContractName:Plans/Models_System.md#MS-097, ContractName:Plans/Collaborative_Workflows.md#CWR-037, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-253
