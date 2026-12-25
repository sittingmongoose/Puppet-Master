# Shard 032: Screen buttons addendum (2026-12-22)

Source: `Plans/Containers_Registry_and_Unraid.md`

Source lines: L10424-L10613

Source SHA256: `683759e30cf2edebea351c7c90b227ae221fc6af5147d20df17750f64f182e1a`

---

## Screen buttons addendum (2026-12-22)

### CRAU-139 - Pull An Image

```yaml
plan_unit_id: CRAU-139
unit_type: command_contract
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Pull on Docker, Images fetches the newest version of the chosen image under its tag. It sends
  cmd.docker.image.pull with the registry, the repository, the tag or the digest, and the platform when the
  person chose one.
  The row shows the progress of the layers. When it ends it shows the new digest, or says: Already up to date.
  A running container keeps the image it was started with. The row says how many containers still use the
  older one.
  The person can leave the page and the pull goes on. A second press on the same image joins the pull that
  runs.
  Pull is greyed out with the reason when Docker is not reachable, when the image has no registry it came
  from, or when permission is missing.
  A refused sign-in says so and offers Reconnect (CRAU-141). A tag that does not exist, a lost connection and
  a full disk are named as such, and the image that was there stays usable.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [CRAU-011, CRAU-141]
unblocks: []
acceptance_criteria:
  - "The tag 16 moved to a new digest: the row shows the new digest and two containers on the older one. Wrong: the containers are restarted."
  - "The digest is the same: Already up to date. Wrong: a new time that looks like a new version."
  - "The connection is lost in the middle: the old image still starts. Wrong: the row is empty."
  - "An image built here without a registry: greyed out with the reason. Wrong: a try at Docker Hub under the same name."
  - "Two presses give one pull. Wrong: two progress lines for one image."
  - "The registry refuses the sign-in: the row offers Reconnect. Wrong: it says that the tag does not exist."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: pull_breaks_or_replaces_a_working_image
reasoning_tier: standard
context_scope: docker_image_pull
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 21"
  - "Concepts/PMConcept7.html, Pull latest (concept page)"
preserved_exact_tokens:
  - "CRAU-139"
  - "cmd.docker.image.pull"
  - "Already up to date"
negative_constraints:
  - "Do not restart a container after a pull."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
```

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/UI_Command_Catalog.md#UCC-252

### CRAU-140 - Browse A Registry

```yaml
plan_unit_id: CRAU-140
unit_type: command_contract
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Browse on Docker, Registries lists the images of a registry and, for a chosen image, its versions. It sends
  cmd.docker.registry.browse, which only reads.
  The list comes in pages. Each version shows its tag, its digest, its size and its date where the registry
  gives them, and Unknown where it does not. Pull on a version is CRAU-139.
  An empty registry says: No images here yet. A registry that does not allow a list says: This registry does
  not list its images, and offers a field for the exact name.
  Offline, the last list is shown with its time and with Pull greyed out. Without an earlier list the page
  says that the registry was not reached.
  A refused sign-in offers Reconnect (CRAU-141). Without permission to browse, Browse is greyed out with that
  reason.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [CRAU-011, CRAU-139, CRAU-141]
unblocks: []
acceptance_criteria:
  - "A registry with 300 images: the first page appears and the next one comes on request. Wrong: nothing is shown until all 300 are read."
  - "The registry does not allow a list: the sentence and the field are shown. Wrong: No images here yet."
  - "Offline with a list of yesterday: the list carries yesterday's time and Pull is greyed out. Wrong: the list looks fresh."
  - "The registry gives no size: Unknown. Wrong: 0 MB."
  - "Browsing changes no image, no container and no setting. Wrong: the opened image is pulled."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: refusal_or_old_list_looks_like_truth
reasoning_tier: standard
context_scope: docker_registry_browse
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 22"
  - "Concepts/PMConcept7.html, Browsing (concept page)"
preserved_exact_tokens:
  - "CRAU-140"
  - "cmd.docker.registry.browse"
negative_constraints:
  - "Do not show an old list without its time."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
```

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-139, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/UI_Command_Catalog.md#UCC-252

### CRAU-141 - Reconnect A Registry

```yaml
plan_unit_id: CRAU-141
unit_type: integration_contract
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Reconnect on Docker, Registries sends cmd.integration.connection.test for the connection of that registry.
  No command of its own exists.
  When the test passes, the registry says Connected with the time.
  When the sign-in was refused, the row offers Sign in again. That is cmd.docker.browser_login for Docker Hub
  in the browser and cmd.auth_profile.sign_in with the profile of that registry for the others. Only a sign-in that was
  begun and broke off is taken up again with cmd.auth_profile.retry. When the address was wrong, the row offers Change
  address, which is cmd.integration.connection.update. After either, the test runs once more.
  Pull, Push and Browse of this registry stay greyed out until a test has passed. Other registries are not
  touched.
  Offline says that the registry was not reached and offers no new sign-in, because the sign-in may be fine.
  Without permission to change connections, Reconnect still tests, and Sign in again and Change address are
  greyed out with that reason.
  Add registry on the same page sets up a registry other than Docker Hub for the first time. It sends
  cmd.integration.connection.add with connection_kind other_registered (SIR-077).
  Not yet: the draft record does not take that kind. SP-3208 is the step that changes it. Until it is done, Add
  registry is greyed out with handler_unavailable and says: Not available yet. No form opens, and no draft and no
  sign-in is saved. Docker Hub and every registry that is already there work as before.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SIR-019, SIR-077]
unblocks: []
acceptance_criteria:
  - "The network was down and is back: one test, Connected, no sign-in. Wrong: the person must sign in again."
  - "The token ran out: Sign in again is offered, then the test passes. Wrong: Connected right after the sign-in without a test."
  - "The address moved: Change address keeps the account. Wrong: the registry is removed and added."
  - "Offline: not reached, and the stored sign-in is kept. Wrong: the sign-in is deleted."
  - "Docker Hub fails and a second registry works: only Docker Hub is greyed out. Wrong: both are."
  - "Before SP-3208 is done: Add registry is greyed out and says Not available yet, and no draft and no sign-in exist. A registry that is already there is still tested, browsed and pulled from. Wrong: the form opens and loses what was typed, or a draft with the kind forge is saved."
  - "After SP-3208 is done: a registry with a good address and sign-in is saved as a draft with the kind other_registered, and it can be browsed after its test has passed. Wrong: it can be browsed before the test."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: working_sign_in_is_thrown_away
reasoning_tier: standard
context_scope: docker_registry_reconnect
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 23"
  - "Concepts/PMConcept7.html, Reconnecting (concept page)"
preserved_exact_tokens:
  - "CRAU-141"
  - "cmd.integration.connection.test"
  - "cmd.integration.connection.update"
  - "cmd.integration.connection.add"
  - "other_registered"
  - "handler_unavailable"
  - "SP-3208"
  - "cmd.docker.browser_login"
  - "cmd.auth_profile.retry"
negative_constraints:
  - "Do not register cmd.registry_connection.* or a Reconnect command."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/Shared_Integration_Runtime.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-019, ContractName:Plans/Shared_Integration_Runtime.md#SIR-077, ContractName:Plans/UI_Command_Catalog.md#UCC-252
