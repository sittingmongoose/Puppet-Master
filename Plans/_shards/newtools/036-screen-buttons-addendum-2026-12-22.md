# Shard 036: Screen buttons addendum (2026-12-22)

Source: `Plans/newtools.md`

Source lines: L10513-L10655

Source SHA256: `47059c1e77bb00599b8afa6403276d1f748e685b40ffda2d44783292644a491e`

---

## Screen buttons addendum (2026-12-22)

### N2-244 - Check Buttons On A Settings Page

```yaml
plan_unit_id: N2-244
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  A check button on a Settings page runs exact Doctor checks through ui.doctor.run_check. It has no command of
  its own.
  Check on one item sends the one check that the Doctor table (section 14.10) declares for that kind of item,
  with that item as its target.
  Check every takes the items of that page that are switched on, in the order the page lists them, and sends
  one ui.doctor.run_check for each of them. It never sends a check without a target and never sends
  cmd.doctor.run_all.
  Each item shows its own outcome and the time of that run as soon as it has one. One failure does not stop
  the checks after it.
  A second press while an item is being checked joins the run that is under way.
  With nothing switched on, Check every is greyed out and says: Nothing is switched on here to check.
  An item that cannot be reached shows Not reached together with its last known outcome and time. It never
  shows a good outcome from this run.
  Without permission for the check, the item says Not allowed to check this and nothing is sent.
  Leaving the page closes the view only. The checks go on and their outcomes stand there when the person
  returns.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-151, N2-152, N2-153, SSYS-015]
unblocks: []
acceptance_criteria:
  - "Four web abilities exist and three are on: Check every web ability sends three checks with three different targets. Wrong: one check without a target, or a fourth check for the ability that is off."
  - "The second of three checks fails: the third still runs and shows its own outcome and time. Wrong: one shared outcome for the page."
  - "Check on one item sends one check for that item. Wrong: the other items show a new time."
  - "Two quick presses on the same item give one run. Wrong: two requests to the service."
  - "Nothing is on: the button is greyed out with its sentence and nothing is sent. Wrong: a run that ends with a good outcome over zero items."
  - "Offline: the item shows Not reached and the outcome of yesterday with yesterday's time. Wrong: yesterday's good outcome with the time of now."
  - "Permission is missing: the item names that and no check is sent. Wrong: the item shows Not reached."
  - "The person leaves the page during the second check and comes back: all three outcomes are there. Wrong: the checks after the second were cancelled."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: page_check_turns_into_unbounded_sweep
reasoning_tier: standard
context_scope: settings_check_buttons
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 1, 2, 3, 4, 5, 17"
  - "Concepts/PMConcept7.html, pm51-web-diagnostics, pm51-media-diagnostics (concept page)"
preserved_exact_tokens:
  - "N2-244"
  - "ui.doctor.run_check"
  - "cmd.doctor.run_all"
negative_constraints:
  - "Do not give a check button a command of its own."
  - "Do not run a check over all of Doctor from a Settings page."
owner_hints:
  - Plans/newtools.md
```

ContractRef: ContractName:Plans/newtools.md#N2-152, ContractName:Plans/newtools.md#N2-153, ContractName:Plans/Settings_System.md#SSYS-015

### N2-245 - Five Checks For Settings Pages

```yaml
plan_unit_id: N2-245
unit_type: requirement
status: accepted
owner_doc: Plans/newtools.md
canonical_text: >-
  Doctor has five more read-only checks. Their rows stand in section 14.10 and each has its Settings page's
  owner document as owner.
  doctor.media.ability takes one media ability. It reads the chosen model, the account, whether a key is
  stored, the quota left and the last verified state of the route. It makes no media and spends nothing. A
  real try stays with cmd.media.route.verify on the route's own row.
  doctor.bsd.advisor takes the chosen advisor. It sends one short request to that model and passes when an
  answer comes back within the time limit. Its cost class is expensive_explicit, so it runs only when the
  person presses the button.
  doctor.web.ability takes one web ability: search, read pages, extract, research, crawl or map. It sends one
  small request through the services of that ability in their set order, stops at the first that answers, and
  names the service that answered. Its cost class is expensive_explicit. doctor.websearch.cited stays the
  check of cited search.
  doctor.permissions.valid takes the permission rules of one scope. PS-170 owns what it reports.
  doctor.update.readiness takes this computer. It reads whether the update address answers, whether the
  signature of the newest listed version can be verified, and whether a version to go back to is stored. It
  downloads and installs nothing. Looking for a new version stays with cmd.update.app.check.
  A check whose part is not chosen, such as an advisor that is not set, says Not set up and sends nothing.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [N2-152, N2-244, MGAC-020, BSD-013, RSC-014, PS-170]
unblocks: []
acceptance_criteria:
  - "A media ability with a model but no stored key shows that the key is missing. Wrong: the check makes a picture to find out."
  - "The media check of an ability that was never tried says Not tried yet. Wrong: it says Working because model and key are there."
  - "The advisor does not answer within the time limit: the outcome says so and names the model. Wrong: the check passes because the account is signed in."
  - "The first web service refuses and the second answers: the outcome names the second as the one that answered and the first as the one that refused. Wrong: a pass that names neither."
  - "Opening a Settings page starts neither the advisor check nor the web check. Wrong: a request is sent before anybody presses a button."
  - "The update address answers and nothing is stored to go back to: the outcome names the missing step back. Wrong: a pass because a newer version was found."
  - "No advisor is chosen: the outcome says Not set up. Wrong: a failure after waiting."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: check_costs_money_or_passes_without_proof
reasoning_tier: standard
context_scope: settings_page_doctor_checks
implementation_surfaces:
  - Plans/newtools.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 1 to 5, 17"
  - "Concepts/PMConcept7.html, pm51-media-diagnostics, pm51-bsd-diagnostics, pm51-web-check, pm51-updates-diagnostics (concept page)"
preserved_exact_tokens:
  - "N2-245"
  - "doctor.media.ability"
  - "doctor.bsd.advisor"
  - "doctor.web.ability"
  - "doctor.permissions.valid"
  - "doctor.update.readiness"
  - "doctor.websearch.cited"
negative_constraints:
  - "Do not make media, change a rule or install a version from a check."
  - "Do not show a stored state as the outcome of a new run."
owner_hints:
  - Plans/newtools.md
  - Plans/Media_Generation_and_Capabilities.md
  - Plans/Back_Seat_Driver.md
  - Plans/External_Research.md
  - Plans/Release_Supply_Chain.md
```

ContractRef: ContractName:Plans/newtools.md#N2-244, ContractName:Plans/Back_Seat_Driver.md#BSD-013, ContractName:Plans/Release_Supply_Chain.md#RSC-014, ContractName:Plans/Permissions_System.md#PS-170
