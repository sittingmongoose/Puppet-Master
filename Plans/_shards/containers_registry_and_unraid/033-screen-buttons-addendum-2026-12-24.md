# Shard 033: Screen buttons addendum (2026-12-24)

Source: `Plans/Containers_Registry_and_Unraid.md`

Source lines: L10615-L10688

Source SHA256: `683759e30cf2edebea351c7c90b227ae221fc6af5147d20df17750f64f182e1a`

---

## Screen buttons addendum (2026-12-24)

### CRAU-142 - Start Docker And Try Again

```yaml
plan_unit_id: CRAU-142
unit_type: command_contract
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Where Docker is installed and not running (not_running, CRAU-099), the one button of that state is Start Docker and
  try again. It sends cmd.docker.engine.start with the runtime context the panel shows.
  It starts one of three programs and no other: Docker Desktop, the Docker service, or Colima. The handler has the start
  of each of them built in and picks the one the context belongs to. Nothing that a context names is ever run as a command.
  Another engine is named with the words: Start it yourself, then press Try again. The button is then Try again and can be
  pressed. It sends the same command, which starts nothing for such an engine and only asks it once more.
  The program is started on the computer where the context runs. On this computer, and on one that runs a Puppet
  Master server or Execution Host of the person, the press is enough. A computer that is reached over SSH only, an Unraid
  server among them, needs a yes first: the question names the computer and the program that will be started there, and
  the request carries that computer as confirmed_host_ref. Without the yes nothing is sent to it.
  Only a person starts an engine. An agent gets permission_required in every mode, also in YOLO.
  Starting it starts no container by itself and changes no context.
  Afterwards the handler asks the engine itself again, until it answers or 120 seconds are over. Only that answer
  ends the state. A program that has started and does not answer yet is still not running.
  The button says Starting while this goes on, and a second press joins the start under way. When Puppet Master ends
  meanwhile, it asks the engine once at the next start and does not start it a second time by itself.
  When the start needs rights that Puppet Master does not have, nothing is started. The answer is
  permission_required and names the program and what the person can do on that computer. Puppet Master asks for
  no administrator password here.
  When it does not answer in time, the answer is unreachable, and the last known containers stay on view as old.
  cmd.docker.host.instance.start is another thing: it starts one host instance of a Host Lab and needs its
  host_instance_id.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [CRAU-095, CRAU-099]
unblocks: []
acceptance_criteria:
  - "Colima is installed and not running: the press starts Colima, the engine answers, and the list of containers is fresh. Wrong: Docker Desktop is started, or the person is sent to a guide."
  - "The program runs after 5 seconds and the engine answers after 20: the button says Starting for 20 seconds. Wrong: Running after 5 seconds with an old list."
  - "The Docker service needs an administrator: permission_required, and nothing has changed on the computer. Wrong: a window asks for the administrator password."
  - "Docker on an Unraid server is reached over SSH and stopped: the question names that server and the Docker service, and only the yes starts it. Wrong: it is started without a question, or a command stands in the context and is run."
  - "The context belongs to an engine that is none of the three: it is named, and nothing is started. Wrong: its program is run because the context names a path."
  - "An agent in YOLO sends the command: permission_required, and the engine is as before. Wrong: it starts because YOLO allows commands."
  - "The engine never answers: after 120 seconds the answer is unreachable. Wrong: the button says Starting for ever."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: started_engine_is_reported_as_reachable
reasoning_tier: standard
context_scope: docker_engine_start
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "wholeplan lane 2026-12-24, open point 1: CRAU-099 offers start-and-retry and names no command"
preserved_exact_tokens:
  - "CRAU-142"
  - "cmd.docker.engine.start"
  - "cmd.docker.host.instance.start"
  - "confirmed_host_ref"
  - "Start Docker and try again"
negative_constraints:
  - "Do not start a container or change the context with this button."
  - "Do not run a command or path that a context names."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
```

ContractRef: ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-095, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-099, ContractName:Plans/UI_Command_Catalog.md#UCC-253
