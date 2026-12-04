# Shard 031: Docker Desktop Engine Detection And Bind-Mount Preflight Addendum - 2026-12-02

Source: `Plans/Containers_Registry_and_Unraid.md`

Source lines: L10167-L10414

Source SHA256: `d1a3009b0cb10d814548d58084208060b0f0a274df998b50944d2fa1b9b41e71`

---

## Docker Desktop Engine Detection And Bind-Mount Preflight Addendum - 2026-12-02

This addendum extends the `Docker/Compose` row of `CRAU-091`'s `RuntimeHostFamilyProfile` matrix for local Docker engine discovery, project-location classification, bind-mount preflight, and plain Docker Manager disclosure (`DL-2614`). It is an extension of the existing `Docker/Compose` row, not a new subsystem, shell slot, permanent tab, Settings row, command family, or event family. No existing PlanUnit body is rewritten, and no WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, native execution proofs, or governance reseals are created here.

ContractRef: ContractName:Plans/Decision_Log.md#DL-2614, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-091, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-092, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-095, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-098, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-099, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-100, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-101, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-103, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-116, ContractName:Plans/newtools.md#N2-151, ContractName:Plans/FinalGUISpec.md#F3-095, ContractName:Plans/Contracts_V0.md#CV-303

### CRAU-117 - Docker/Compose Row: Docker Desktop Engine Detection And Bind-Mount Preflight

```yaml
plan_unit_id: CRAU-117
unit_type: requirement
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Under the Docker/Compose row of CRAU-091's RuntimeHostFamilyProfile matrix, local Docker discovery distinguishes
  Docker Desktop from plain Docker Engine (and records unknown when live host or daemon metadata does not prove the
  distribution) and records which virtual machine or engine layer is actually running as requested-vs-effective
  runtime state. On Docker Desktop hosts, the recognized effective engine values are Docker VMM, WSL 2, Hyper-V,
  Windows containers (when Docker Desktop targets the Windows-container daemon where no Linux VM backend applies), or
  unknown on Windows; Docker VMM, Apple Virtualization, legacy HyperKit (for Intel-based Macs), legacy QEMU (for Apple
  silicon Macs prior to Docker Desktop 4.44.0), or unknown on macOS; and Docker VMM, another detected Docker Desktop VM
  backend such as QEMU, or unknown on Linux. Plain Docker Engine is a separate runtime distribution (not Docker Desktop) whose
  effective engine is plain Linux engine when native Linux Docker Engine runs directly on a Linux host or inside an
  attached WSL 2 distribution under CRAU-101 without Docker Desktop, Windows containers when a non-Desktop native
  Windows Docker Engine daemon runs, or unknown if live metadata does not prove the distribution or engine. unknown is
  a real first-class value: discovery never fills it in from OS defaults, cached prior sessions, or unverified
  settings files, and never projects Ready from an unknown required capability (CRAU-103). Requested state reflects
  the active local Docker context and any user-configured expectation (or engine-unspecified/auto when the user never
  opened Docker settings); effective state reflects the live running engine bound to the current ExecutionHostId,
  ExecutionEnvironmentId, runtime_context, and daemon session. When the daemon is unreachable, cached last-known
  engine state remains read-only with a stale marker (CRAU-099). Discovery re-detects the running engine and
  invalidates (marks stale) cached bind-mount and sync probe proof whenever Docker Desktop restarts (daemon session
  change or recovery from unreachable), whenever the user switches engines or active Docker context, when the project
  root changes, or on non-mutating host refresh (cmd.docker.host.refresh under CRAU-116), without introducing a
  startup probe storm (CRAU-102) and without creating or deleting probe files during refresh. Renewing active
  bind-mount and write-sync proof runs only during authorized Containers preflight (such as before a mount-dependent
  launch or mutation, or an explicit authorized Containers preflight run such as cmd.docker.host.preflight). Remote
  Docker over SSH remains on its own CRAU-091 row and never guesses local Docker Desktop engines.

  Preflight probes what matters for the project rather than assuming bind mounts work because the daemon responds. For
  operations that depend on bind-mounting the project folder (including local Compose runs, preview runs, bind-mounted
  dev or test containers, and explicit authorized Containers preflight runs), authorized Containers preflight under
  CRAU-039 and host-local governor admission (CRAU-102): (1) records where the project lives relative to the Execution
  Host and Execution Environment (consuming CRAU-100/CRAU-101 topology without moving or copying files) — Windows host
  drive versus inside WSL (recording the WSL distribution identity when known) versus network/other or unknown on
  Windows, and local host filesystem versus network/other or unknown on macOS and Linux; and (2) runs a bounded,
  non-destructive probe verifying that a bind mount of the active project folder actually mounts with expected project
  visibility on the effective engine and stays in sync across the host-container boundary. Where host permissions and
  FileSafe permit bounded write probing in authorized Containers preflight, the sync check uses an isolated,
  immediately cleaned-up probe target outside tracked project files so Git worktrees stay clean; where the workspace
  is read-only or FileSafe/permissions disallow write probing, preflight verifies read-only mount visibility and
  records write-sync verification explicitly as unknown/unverified rather than claiming sync passed. Doctor checks
  under N2-151 (Plans/newtools.md) remain strictly read_only regardless of workspace write permissions: Doctor
  consumes a read-only projection of Containers-owned engine discovery and latest preflight proof, never creates or
  deletes probe files, and reports sync verification as unknown/unverified when current Containers preflight proof is
  unavailable. Probe outcomes classify as passed, degraded, blocked, or unknown. A failing bind-mount or sync probe
  emits a visible blocked or degraded preflight state (blocked_preflight when blocking a launch or mutation under
  CRAU-039) with typed payload extension fields (effective distribution, effective engine, project location class,
  mount/sync failure class) under CRAU-095's canonical local-runtime reason-code rules, ordered allowed_action_ids[]
  from existing owner-admitted recovery actions (CV-303), and a plain next step — never a silent fallback (never
  silently copying project files into a Docker volume, never silently switching engines or runtimes, and never
  proceeding with an empty or out-of-sync mount). Non-mount operations such as cached inspection, image listing, or
  registry browsing stay usable when bind-mount preflight fails.
gui_related: false
gui_classification_reason: Local Docker engine discovery, project-location classification, re-detection invalidation, and bind-mount preflight probes are backend runtime-matrix contracts; user-visible presentation is owned by CRAU-118.
split_recommended: false
depends_on:
  - CRAU-017
  - CRAU-039
  - CRAU-091
  - CRAU-095
  - CRAU-099
  - CRAU-100
  - CRAU-101
  - CRAU-102
  - CRAU-103
  - CRAU-116
  - CV-303
  - N2-151
unblocks:
  - CRAU-118
acceptance_criteria:
  - "Local Docker/Compose discovery distinguishes Docker Desktop from plain Docker Engine (and unknown): Docker Desktop records effective engine as Docker VMM, WSL 2, Hyper-V, Windows containers (when targeting the Windows-container daemon), or unknown on Windows; Docker VMM, Apple Virtualization, legacy HyperKit (on Intel-based Macs), legacy QEMU (on Apple silicon Macs before Docker Desktop 4.44.0), or unknown on macOS; and Docker VMM, another detected Docker Desktop VM backend such as QEMU, or unknown on Linux; plain Docker Engine is recorded separately as plain Linux engine on Linux hosts or inside an attached WSL 2 distribution without Docker Desktop, Windows containers for a non-Desktop native Windows daemon, or unknown if live metadata does not prove it."
  - "Engine state is carried as requested-vs-effective runtime state with unknown as a real first-class value; unavailable or unverified live engine identity is never filled from OS defaults or cached sessions, and unreachable daemons render cached last-known engine only with a stale marker and read-only posture."
  - "Docker Desktop restarts, engine or active Docker context switches, project-root changes, and non-mutating host refresh (cmd.docker.host.refresh under CRAU-116) re-detect the running engine and mark prior bind-mount and sync proof stale without mutating files or causing a startup probe storm; active bind-mount and write-sync proof is renewed only during authorized Containers preflight."
  - "Preflight records where the project lives (Windows host drive vs inside WSL with distro identity when known vs network/other or unknown on Windows; local host filesystem vs network/other or unknown on macOS/Linux) without moving, duplicating, or relocating project files."
  - "For mount-dependent local Docker/Compose operations, authorized Containers preflight probes that a bind mount of the active project folder mounts with visibility and stays in sync on the effective engine, keeping Git worktrees clean and reporting write-sync as unknown/unverified when read-only or FileSafe/permission rules disallow write probing."
  - "Doctor checks under N2-151 stay strictly read_only regardless of write permission, projecting the Containers-owned discovery and latest preflight result and reporting sync as unknown/unverified whenever current Containers preflight proof is unavailable."
  - "A failing or degraded bind-mount probe produces a visible blocked or degraded preflight outcome (blocked_preflight when blocking launch/mutation) with typed payload extension fields under CRAU-095, ordered allowed_action_ids[] from existing owner-admitted recovery actions (CV-303), and a plain next step, with no silent fallback and without blocking unrelated non-mount operations."
  - "Remote Docker over SSH stays on its own CRAU-091 row and does not infer local Docker Desktop engines; native Windows with WSL Off remains healthy under CRAU-101."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - future RuntimeHostFamilyProfile Docker/Compose engine-detection and bind-mount preflight fixtures (Windows, macOS, Linux; Docker Desktop including Windows containers, HyperKit on Intel Macs, and legacy QEMU on Apple silicon Macs before Docker Desktop 4.44.0, plus plain Docker Engine; restart/switch/non-mutating refresh invalidation; read-only Doctor projection; blocked/degraded probe negatives)
risk_class: runtime_engine_detection_and_mount_preflight_drift
reasoning_tier: high
context_scope: docker_desktop_engine_detection_and_mount_preflight
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
node_compile_hint:
  mode: docker_compose_row_engine_detection_extension
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-2614
  - Plans/Containers_Registry_and_Unraid.md#CRAU-091
  - "/mnt/Cursor/share/puppet-master/2026-11-04-program/streams/TOOLS/W-plans-docker-desktop-engine-20261202.md (SHA-256 c6dc174c64198d41af9e4514d95ca22bce1b3028b5a2df3328a3459ed7c05d2f)"
decision_refs:
  - DL-2614
preserved_exact_tokens:
  - "Docker/Compose"
  - "Docker Desktop"
  - "plain Docker Engine"
  - "Docker VMM"
  - "WSL 2"
  - "Hyper-V"
  - "Windows containers"
  - "Apple Virtualization"
  - "QEMU"
  - "HyperKit"
  - "plain Linux engine"
  - "unknown"
  - "cmd.docker.host.refresh"
  - "read_only"
  - "blocked_preflight"
  - "allowed_action_ids[]"
negative_constraints:
  - "Do not treat Docker/Compose as a single opaque local path that ignores which Docker Desktop engine is running."
  - "Do not guess or fabricate an effective engine when live discovery returns unknown, and do not promote cached stale state to live Ready."
  - "Do not perform file-writing bind-mount or sync probes during non-mutating host refresh (cmd.docker.host.refresh under CRAU-116); refresh re-detects engine state and invalidates stale mount proof only."
  - "Do not let Doctor perform mutating or file-writing sync probes (N2-151 requires read_only Doctor checks regardless of write permission)."
  - "Do not silently fall back from a failed bind-mount or sync probe (no silent volume copy, no silent engine or runtime switch, no silent continuation on an empty or stale mount)."
  - "Do not dirty tracked project files during bind-mount sync probing, and do not move, copy, or relocate project folders between host drives and WSL."
  - "Do not add a second canonical local-runtime reason-code base enum (CRAU-095), a parallel doctor ID, a new command ID, a new Settings row, or a new registered EventRecord family."
  - "Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, native execution proofs, or governance reseals."
owner_boundary_notes:
  - "This unit extends the Docker/Compose row of CRAU-091 and consumes CRAU-100/CRAU-101/CRAU-103 shared runtime topology and capability projections without creating a new subsystem or duplicating Shared Integration Runtime lifecycle truth."
  - "Containers owns active authorized bind-mount/sync preflight; non-mutating host refresh (cmd.docker.host.refresh under CRAU-116) only re-detects engine state and marks prior mount proof stale, and Doctor (N2-151, Plans/newtools.md) consumes only a read_only projection of Containers-owned discovery and preflight proof."
  - "Project Sync/Backbone retains sole ownership of moving or copying project content; Containers only classifies project location and probes bind-mount behavior."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/Shared_Integration_Runtime.md
  - Plans/FileSafe.md
  - Plans/newtools.md
```

### CRAU-118 - Docker Manager Engine Disclosure, Known-Limits Guidance, And No Auto-Switch

```yaml
plan_unit_id: CRAU-118
unit_type: requirement
status: accepted
owner_doc: Plans/Containers_Registry_and_Unraid.md
canonical_text: >-
  Docker Manager and the Docker/Hosts routed page (including its Runtime Matrix and context/overview disclosures under
  CRAU-092) disclose the effective local Docker runtime distribution (Docker Desktop, plain Docker Engine, or unknown),
  the effective engine (or unknown, and a stale marker over cached last-known state when the daemon is unreachable
  under CRAU-099), the project location summary where relevant (for example, Windows host drive versus inside WSL on
  Windows), and the latest bind-mount preflight status. When requested and effective engine or context state diverge,
  both stay visible using Docker Manager's requested-vs-effective disclosure grammar.

  Known limits and trade-offs are stated plainly in Plain English by default, with technical probe and runtime details
  available through Explain this state (F3-095, Expert mode) without requiring prior knowledge of Docker Desktop
  settings: cross-boundary file-sharing trade-offs (such as Windows host drive versus inside-WSL project placement
  across engines), reported folder-sharing and bind-mount reliability caveats (including under Docker VMM or unshared
  host paths) that preflight verifies directly, and the fact that container network throughput can differ materially
  across engines. For plain Docker Engine on Linux (and plain Linux engine contexts without Docker Desktop), Docker
  Manager clearly identifies the native Linux engine and omits inapplicable Docker Desktop VM-engine caveats and
  engine-switch suggestions; for Windows containers daemon mode, it omits inapplicable Linux-VM engine caveats. Docker
  Manager may suggest an optional project layout change or, where supported on the host platform, architecture, and
  installed Docker Desktop version, considering an engine change in Docker Desktop Settings, with plain trade-offs and
  a clear next step for users who have never opened Docker's settings. Docker Manager never claims vendor speed
  numbers, benchmark multipliers, or guaranteed network throughput figures; never switches Docker Desktop's engine
  automatically; never edits Docker Desktop configuration files or global .wslconfig; and never moves, copies, or
  relocates the user's project folder automatically. When bind-mount preflight fails or degrades, the blocked or
  degraded reason remains visible outside collapsed expander bodies (CRAU-098) with a plain next step tailored to the
  observed engine and project location (for example, when Docker VMM on Windows cannot bind-mount a project stored
  inside a WSL distribution, explaining that layout/engine incompatibility directly rather than suggesting a
  folder-sharing retry that cannot resolve it), ordered allowed_action_ids[] populated solely from existing
  owner-admitted recovery actions for that specific block (CV-303, such as re-running authorized Containers preflight
  or switching context), and the Explain this state GUI affordance (F3-095) rendered alongside those recovery controls
  rather than listed as an allowed_action_ids[] entry, covering Windows, macOS, and Linux users across both Docker
  Desktop and plain Docker Engine without adding any new Activity Bar slot, seventh permanent Docker Manager tab, new
  command ID, or new Settings inventory row.
gui_related: true
gui_classification_reason: Displaying effective engine state, project location, known limits, trade-off suggestions, and visible blocked/degraded probe next steps are user-visible Docker Manager and Docker/Hosts presentation behavior.
split_recommended: false
depends_on:
  - CRAU-008
  - CRAU-091
  - CRAU-092
  - CRAU-098
  - CRAU-099
  - CRAU-117
  - CV-303
  - F3-095
unblocks: []
acceptance_criteria:
  - "Docker Manager and Docker/Hosts Runtime Matrix show the effective runtime distribution (Docker Desktop vs plain Docker Engine vs unknown), effective engine (or unknown, plus stale marker when unreachable), relevant project location, and bind-mount preflight status, with requested-vs-effective divergence visible when they differ."
  - "Known engine trade-offs and limits (file-sharing behavior by project location, reported folder-sharing/bind-mount caveats verified by preflight, and engine-dependent container network throughput differences) are stated plainly in Plain English first, with raw probe detail behind Explain this state (F3-095), and without assuming the user has ever opened Docker settings."
  - "Docker Manager may suggest an optional layout change or, where supported on the host platform, architecture, and installed Docker Desktop version, a Docker Desktop engine change with plain trade-offs, but never quotes vendor speed numbers, benchmark multipliers, or guaranteed throughput targets, and never switches the Docker Desktop engine, modifies Docker/WSL config files, or moves project files for the user."
  - "Failing or degraded bind-mount preflight states stay visible outside collapsed expander bodies with a plain actionable next step matching the observed engine and project location (for example, explaining that Docker VMM on Windows cannot bind-mount a project stored inside a WSL distribution rather than suggesting a futile folder-sharing retry), ordered allowed_action_ids[] populated only from existing owner-admitted recovery actions for that specific block (CV-303), and Explain this state (F3-095) rendered alongside the recovery controls rather than inside allowed_action_ids[], while plain Linux Docker Engine and Windows containers daemon users do not see inapplicable Linux-VM or Docker Desktop prompts."
  - "The disclosure fits inside existing Docker Manager and Docker/Hosts surfaces with no new Activity Bar slot, no seventh permanent tab, no new command ID, and no new Settings inventory row."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - future Docker Manager and Docker/Hosts engine-disclosure, known-limits copy, and blocked-probe presentation fixtures (Windows, macOS, Linux; Docker Desktop and plain Docker Engine)
risk_class: runtime_engine_disclosure_and_ux_drift
reasoning_tier: medium
context_scope: docker_manager_engine_disclosure_and_guidance
implementation_surfaces:
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: docker_manager_engine_disclosure_extension
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-2614
  - Plans/Containers_Registry_and_Unraid.md#CRAU-091
  - Plans/Containers_Registry_and_Unraid.md#CRAU-092
  - "/mnt/Cursor/share/puppet-master/2026-11-04-program/streams/TOOLS/W-plans-docker-desktop-engine-20261202.md (SHA-256 c6dc174c64198d41af9e4514d95ca22bce1b3028b5a2df3328a3459ed7c05d2f)"
decision_refs:
  - DL-2614
preserved_exact_tokens:
  - "Docker Manager"
  - "Docker/Hosts"
  - "Runtime Matrix"
  - "Docker Desktop"
  - "plain Docker Engine"
  - "Explain this state"
  - "allowed_action_ids[]"
negative_constraints:
  - "Do not claim vendor benchmark multipliers, vendor speed numbers, or guaranteed throughput figures in Docker Manager UI copy, suggestions, or acceptance requirements."
  - "Do not automatically switch Docker Desktop's engine, edit Docker Desktop settings files or global .wslconfig, or move/copy project files on the user's behalf."
  - "Do not list the Explain this state GUI affordance (F3-095) as an allowed_action_ids[] recovery action ID; render it alongside existing owner-admitted recovery actions (CV-303)."
  - "Do not hide failing bind-mount preflight reasons inside collapsed expander bodies or emit free-form prose outside canonical blocked/degraded payloads."
  - "Do not show inapplicable Linux-VM or Docker Desktop VM-engine switch prompts to users running plain native Linux Docker Engine or Windows containers daemon mode, and do not suggest a futile folder-sharing retry when Docker VMM on Windows cannot bind-mount a project stored inside a WSL distribution."
  - "Do not add a new Activity Bar slot, a seventh permanent Docker Manager tab, a new command ID, a new Settings row, or a new registered EventRecord family."
  - "Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, native execution proofs, or governance reseals."
owner_boundary_notes:
  - "Docker Manager and Docker/Hosts consume the shared unified expander, Plain English / Expert Explain-this-state affordance (F3-095), and blocked-state payload rules (CV-303) owned by FinalGUISpec and Contracts_V0 without re-owning them."
owner_hints:
  - Plans/Containers_Registry_and_Unraid.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2614, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-091, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-092, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-116, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-117, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-118, ContractName:Plans/FinalGUISpec.md#F3-095, ContractName:Plans/Contracts_V0.md#CV-303, ContractName:Plans/newtools.md#N2-151
