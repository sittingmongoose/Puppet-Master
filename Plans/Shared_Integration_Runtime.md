# Shared Integration Runtime (Canonical Owner)

> **Compliance:** This document follows `Plans/DRY_Rules.md`, consumes the cross-surface envelopes in `Plans/Contracts_V0.md`, and preserves deterministic defaults under `Plans/Decision_Policy.md`. Puppet Master is the only product name.

## 1. Authority and scope

This document is the sole canonical owner for the shared lifecycle and coordination primitives that were previously unowned across provider setup, durable client/server operation, developer services, resource governance, operational awareness, and agent advisory behavior. It owns the shared mechanisms for the following approved accountability rows:

`PROV-004`, `PROV-005`, `PROV-007`, `PROV-009`, `PROV-010`, `PROV-012`, `PROV-023`, `PROV-024`, `CTX-020`, `AGT-014`, `AGT-016`, `AGT-020`, `PRM-010`, `PRM-011`, `PRM-012`, `PRM-016`, `PRM-017`, `PRM-018`, `PRM-019`, `PRM-020`, and `PRM-022`.

`Plans/runtime_integration_disposition.json` records the complete 163-row routing decision. That register is traceability evidence; this document is canonical product prose for the 21 adopted rows.

ContractRef: ContractName:Plans/runtime_integration_disposition.json, ContractName:Plans/Contracts_V0.md, Primitive:DRYRules

This owner defines shared state machines, identities, fencing, leases, receipts, and failure semantics. It does not take over the domain semantics or visible surfaces of the owners listed below.

### 1.1 Non-ownership boundaries

| Domain | Canonical owner retained | Shared Integration Runtime role |
|---|---|---|
| Project content, Vault content, sync, move, and source-control semantics | `Plans/Project_Sync_and_Backbone.md`, `Plans/Source_Control_System.md`, `Plans/WorktreeGitImprovement.md`, and `Plans/Jujutsu_Integration.md` | Bind execution to canonical topology identities; common source-control semantics remain Source Control, Git/worktree semantics remain WorktreeGitImprovement, and JJ-native semantics remain Jujutsu Integration; never become a second content, sync, move, Git, or Jujutsu authority. The separately owned internal Jujutsu adapter service retains JJI-009 semantics and SCS-018 admission gates while shared lifecycle and ObservableWork remain here. |
| Provider/model/account/auth policy | `Plans/Models_System.md`, `Plans/Multi-Account.md`, provider-specific plans | Execute approved installation, connection, and admission lifecycles; never select an account or weaken provider policy. |
| Provider CLI acquisition policy | `Plans/CLI_Bridged_Providers.md`, `Plans/Release_Supply_Chain.md` | Enforce explicit consent and exact-target proofs; never silently acquire a provider CLI. |
| Prompt construction and compaction policy | `Plans/Prompt_Pipeline.md` | Supply fenced operation, permit, artifact, and conditional-rule mechanics. |
| Chat, Goal, mode, and orchestration policy | `Plans/assistant-chat-design.md`, `Plans/Goal_Runtime_System.md`, `Plans/Run_Modes.md`, `Plans/orchestrator-subagent-integration.md` | Maintain durable execution and advisory lifecycles; visible controls remain consumers. |
| LSP, DAP, Eval tool policy, MCP, and Browser behavior | `Plans/LSPSupport.md`, `Plans/Automated_Testing_System.md`, `Plans/Tools.md`, `Plans/MCP_Integration.md`, `Plans/Section15_MVP_Promoted_Features_Spec.md` | Own shared session records, leases, fencing, recovery, and host/environment binding only. |
| Commands and visible wiring | `Plans/Commands_System.md`, `Plans/UI_Command_Catalog.md`, `Plans/UI_Wiring_Rules.md`, `Plans/Wiring_Matrix.production.json` | Implement canonical handlers and state effects behind registered commands. |
| Envelope vocabulary and persistence | `Plans/Contracts_V0.md`, `Plans/storage-plan.md` | Produce typed values and receipts; never create a peer event log, database, or migration actor. |
| Permissions, filesystem safety, secrets, and release provenance | `Plans/Permissions_System.md`, `Plans/FileSafe.md`, `Plans/Release_Supply_Chain.md` | Consume independent decisions and receipts; never self-authorize. |
| Usage accounting and GUI projection | `Plans/usage-feature.md`, `Plans/FinalGUISpec.md`, owning feature plans | Emit attributable facts and read models; never invent cost or visual policy. |

ContractRef: ContractName:Plans/DRY_Rules.md#2, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md

## 2. Platform invariants

1. Puppet Master is Server-first. Every Project has one Project Home Server and one physical Project Vault. New Project work defaults to Auto under SIR-056 among the Project's allowed Computers; each Project also has a default Computer for ties. The Home Server remains the records home, not a mandatory worker. Every operation binds an exact Execution Host, Execution Environment, and Source Location before admission.
2. Native Windows, macOS, and Linux hosts, standalone Servers, and supported container Servers are execution-capable. WSL is optional and environment-specific. Kubernetes execution is namespace-scoped unless a separately approved owner policy grants narrower capabilities; silent host or namespace fallback is prohibited.
3. `RuntimeResourceGovernor` is the single shared resource-policy and admission mechanism. Enforcement is host-local even when policy originates on the Home Server.
4. `ObservableWork` is the single shared truth for phase, wait reason, progress, cancellation, and terminal outcome. A spinner, command dispatch receipt, or connection state is not work truth.
5. The storage stack is seglog for canonical events/history, redb for canonical KV and projections, and Tantivy for derived search. Puppet Master does not use SQLite.
6. PM-native Browser Program and protected `AuthBrowserSession` remain the Browser architecture. This runtime exposes no Playwright runtime, facade, compatibility namespace, package, port, MCP server, command family, or capture engine.
7. Initial provider-CLI acquisition is never core, default-baseline, preseeded, or silent. It requires an explicit user setup action, the provider's official source, and the exact Host/Environment. Verified post-consent update, repair, and rollback may be lifecycle-managed.
8. Secrets remain in the operating-system credential store. Runtime records contain only non-secret references, redacted metadata, hashes, and proof identities.
9. Every mutation independently satisfies Permissions and FileSafe. A provider permit, lease, readiness result, or user-visible approval cannot substitute for either authority.
10. Generation, epoch, CAS revision, holder, and exact topology identity fence every durable or remotely resumed operation.

ContractRef: Invariant:ServerFirstTopology, Invariant:HostLocalRuntimeResourceGovernor, Invariant:ObservableWorkTruth, Invariant:NoSQLite, ContractName:Plans/FileSafe.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

## 3. Canonical shared identities

The shared runtime uses the following identities without replacing domain-owned records:

| Identity | Purpose |
|---|---|
| `ProjectHomeServerId` | The Project's sole control-plane Server identity. |
| `ProjectVaultId` | The sole physical Vault identity; never a path alias. |
| `ExecutionHostId` | Native, standalone-server, remote, WSL host-side, container-server, or Kubernetes execution authority. |
| `ExecutionEnvironmentId` | Exact native, WSL distribution, container, Kubernetes namespace/pod class, SSH environment, or sandbox identity. |
| `SourceLocationId` | Domain-owned source identity, including worktree/repository binding by reference. |
| `TopologyGeneration` | Monotonic generation changed by authoritative topology replacement. |
| `OperationId` | Stable logical operation identity across retry, restart, and projection. |
| `AttemptId` | One bounded attempt beneath an operation. |
| `LeaseId` | Exclusive or shared reservation identity with holder, epoch, expiry, and reconciliation state. |
| `ObservableWorkId` | Stable work projection identity. |

Every executable request declares the shared explicit scope. Project work carries its actual `project_id`/`project_home_server_id`; app work carries those fields null plus real Server/thread/Computer/working roots and its app storage writer/lease (SIR-055). Both bind exact execution Host/Environment, source where applicable, topology generation and capability/permission/Stop evidence. Equal path/executable names on different Hosts are not interchangeable; missing actual target never resolves from UI focus.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Containers_Registry_and_Unraid.md

### 3.1 Topology projection

`RuntimeTopologyProjection` is a compact, read-only execution projection. Its states are `unavailable`, `cached`, `synchronizing`, `current`, `stale`, and `conflicted`. It carries provenance and freshness for the Home Server, Vault, Hosts, Environments, and Sources. It cannot create, move, merge, or synchronize Project content.

When authoritative topology is unavailable or conflicted, operations that require it are blocked with a typed reason. The runtime does not guess the local host, mount, WSL distribution, container, namespace, or source path.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#3, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Containers_Registry_and_Unraid.md

## 4. Installation and capability lifecycle

### 4.1 Resource model

The shared runtime distinguishes `ToolProduct`, `ToolPackage`, `Installation`, `Launcher`, `Executable`, `Profile`, `Connection`, `CapabilitySnapshot`, `ProvisioningOperation`, `UpdateTransaction`, `ExecutionHost`, and `ExecutionEnvironment`. GUI consumers may collapse these identities, but receipts and policy decisions do not.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/BinaryLocator_Spec.md, ContractName:Plans/Release_Supply_Chain.md

### 4.2 Installation Resolver

`InstallationResolver` accepts an exact capability need and topology target. It discovers candidates through BinaryLocator and domain adapters, normalizes duplicates and shadows by canonical executable identity, verifies compatibility and provenance, and returns one of `ready`, `setup_required`, `approval_required`, `blocked`, `conflicted`, or `unavailable`.

Discovery success, process exit zero, a PATH hit, version text, authentication state, and usage telemetry are separate evidence layers. None alone proves installation readiness.

ContractRef: ContractName:Plans/BinaryLocator_Spec.md, ContractName:Plans/Release_Supply_Chain.md, SchemaID:pm.shared_runtime.contracts.v1

### 4.3 Provider CLI exception

For a provider CLI with no consented installation record, resolution stops at `setup_required`. Only an explicit user action may begin acquisition. The acquisition plan pins the official source, artifact/package identity, version or channel, hashes/signatures where offered, license/cost/elevation disclosure, and exact Host/Environment. Authentication begins only after installation verification and remains a separate state machine.

After a consented installation exists, policy-approved checks, updates, repair, and rollback may run under the recorded lifecycle policy. A failed automatic maintenance attempt is bounded by retry budget, backoff, circuit state, and user-visible remediation; it cannot loop silently.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Release_Supply_Chain.md

### 4.4 Non-provider Auto/On/Off provisioning

Non-provider capabilities resolve effective `Off`, `Auto`, or `On` from Global and Project policy. `Off` forbids provisioning. `Auto` may provision only after trusted-source, compatibility, license/cost, elevation, Permissions, and current-operation checks pass. `On` requires availability but does not waive those checks. Successful provisioning resumes the originating operation only while its operation ID, generation, and intent remain current.

The effective default and recommended value for non-provider provisioning is `Auto`; the provider-CLI first-acquisition exception below remains mandatory.

This policy never applies to first provider-CLI acquisition.

ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Release_Supply_Chain.md

### 4.5 Transactional update and rollback

`InstallationLifecycleManager` uses `discovered -> planned -> awaiting_consent_or_policy -> acquiring -> verifying -> activating -> ready` with terminal or recoverable branches `cancelled`, `blocked`, `failed`, `rollback_pending`, `rolled_back`, and `recovery_required`. It records before/after installation identities and retains the last verified activation until replacement commits. Update failure never destroys the only verified installation.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Release_Supply_Chain.md, ContractName:Plans/storage-plan.md

### 4.6 Closed inventory and provisioning vocabularies

`InstallationInventoryRecord` is the bounded evidence inventory returned by BinaryLocator-backed discovery. Candidate disposition is exactly `eligible`, `shadowed`, `duplicate`, `incompatible`, `untrusted`, `unverifiable`, or `rejected_by_policy`; selection state is `unselected`, `selected`, or `conflicted`; health is `unknown`, `ready`, `degraded`, `unavailable`, or `invalid`. Every candidate carries exact Host/Environment, executable identity, provenance, validation, ownership-confidence, and failure refs. Inventory is evidence, not permission or acquisition authority.

`CapabilityProvisioningOperation` uses phases `requested`, `resolving`, `awaiting_policy`, `awaiting_permission`, `awaiting_resource`, `provisioning`, `verifying`, `ready`, `blocked`, `failed`, `cancelled`, `rolling_back`, `rolled_back`, and `recovery_required`. Reconciliation disposition is exactly `resume`, `retry_bounded`, `rollback`, `quarantine`, `manual_recovery_required`, or `terminal_no_change`. A provider CLI without prior consent must terminate resolution as `blocked` with the explicit-acquisition reason; it cannot enter `provisioning`.

ContractRef: ContractName:Plans/BinaryLocator_Spec.md, ContractName:Plans/Tools.md, SchemaID:pm.shared_runtime.contracts.v1

### 4.7 Ownership-aware maintenance

Proof-based installation ownership controls maintenance authority. PM-managed Tool Store generations may follow their reviewed automatic-maintenance policy. External, package-manager, user, and organization-managed installations initially default to check-and-notify: discovery and a verified update-available projection are allowed, but download, package-manager invocation, replacement, activation, repair, rollback, configuration mutation, and removal are not. A one-operation human action or a separately reviewed durable delegation may authorize only the exact ownership-compatible plan it names; provisioning `Auto`, `On`, Project demand, provider demand, baseline availability, a successful check, or prior unrelated consent is never delegation. Unknown ownership remains manual-only. Revocation or staleness removes automatic mutation authority before another effect; it never turns background checks or routine notifications back on against the user's saved choices.

The September 9 user correction distinguishes ordinary **update choices** from those internal authority checks. Every installed-tool consumer uses the same choices below; ownership categories are not substitutes for the user-facing update setting.

| User-facing choice | Meaning |
|---|---|
| Check for updates | One manual check now; do not install and do not change the saved automatic policy. |
| Check for updates and install | One manual check followed by the exact approved update transaction if an eligible update exists; this action grants no future automatic-install permission. |
| Automatically check for updates | Permit background checks and report update availability according to the separate notification preference; do not install automatically. |
| Automatically check for updates and install | Permit background checks and eligible update transactions under the recorded, ownership-compatible maintenance policy. |
| Do not check automatically | Disable background update checks, including startup checks; the two manual actions remain available subject to ordinary availability and permission checks. |
| Do not notify | Suppress routine update-available notices independently of checking/installing. It does not hide failures, security warnings, required approvals, or the current update state in Details/ObservableWork. |

`installation_update_preferences` in the existing IRT-008 contract owns `automatic_check_policy=disabled|check_only|check_and_install` and `routine_update_notifications=notify|do_not_notify`. The two check-now choices are actions, not additional persisted automatic modes. The initial external-installation default remains `check_only` plus `notify`; this correction introduces no new check frequency, global application-updater setting, or first-acquisition permission. Settings and other consumers edit the same installation-scoped lifecycle policy for the exact installation/Host/Environment, carrying current policy generation and owner references through the existing lifecycle owner; Project focus, a Client-local copy, and capability provisioning `Off|Auto|On` cannot silently replace it.

Selecting automatic installation is an explicit review of that policy's exact target and allowed effects. For an externally managed installation, the same reviewed choice may establish the required scoped durable delegation; do not also require unrelated one-operation consent on each scheduled update. PM-managed maintenance uses its reviewed policy. A manual check-and-install action instead uses one-operation consent without requiring ongoing delegation. Plain checks and notification preferences require neither mutation grant. Missing ownership-compatible authority leaves requested automatic installation visibly ineffective (`effective_automatic_policy=check_only`, `automatic_install_disabled_reason=approval_required`) rather than dispatching an install; `disabled` remains disabled. The internal `authority_basis=none|pm_managed_policy|one_operation_consent|durable_delegation` is not a second update-mode picker. Unselected authority fields cannot be used as fallback permission.

Automatic installation still rechecks ownership, exact target/current generations, source/provenance/signature, compatibility, license/cost/elevation, Permissions, active-work safety, transactional activation, and rollback. A changed authority scope or newly required approval blocks the effect and remains visible even under `do_not_notify`. Update preferences never grant repair/removal/configuration effects beyond the reviewed plan, never silently acquire a missing provider CLI, and never change Puppet Master's separate app-update/install-and-restart policy. Preference persistence, scheduling, command registration, native handlers, and real update/rollback execution are not proved by this static contract; the retained deferred command inventory below remains binding.

ContractRef: ContractName:Plans/Release_Supply_Chain.md, ContractName:Plans/BinaryLocator_Spec.md, ContractName:Plans/Permissions_System.md

### 4.8 Logical provisioning and update coalescing

Coalescing here is operation-level deduplication inside `InstallationLifecycleManager`/`CapabilityProvisioner`, not presentation batching by `StreamCoalescer`. Provisioning or update requests from different Projects or Clients share one acquisition/update attempt only when operation kind, product/package, requested version or channel, desired effect, source/provenance, artifact hash, exact Host, exact Environment, ownership/delegation generation, and effective policy generation all match. The shared operation has one stable logical operation identity and one `ObservableWork`; every waiter retains its own permission/approval refs, continuation, cancellation, requested/effective result, and currentness check. A waiter cancellation detaches that waiter and does not cancel work still needed by another current waiter. A difference in any fingerprint or authority field, an incompatible permission/license/cost decision, or conflicting desired state prevents coalescing and instead remains separate, serialized under the package-manager-root lease, or blocked with a typed reason.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#7.2, ContractName:Plans/Permissions_System.md, ContractName:Plans/Release_Supply_Chain.md

### 4.9 Persistent Tool Store and isolated profiles

The PM Tool Store and isolated integration-profile roots are explicit durable-volume bindings keyed to the stable Server, Host, and Environment rather than paths inside a replaceable image or pod layer. Profiles remain isolated per product and profile/account identity; sharing a durable volume never merges their homes or permissions. After an image or pod replacement, readiness stays `synchronizing`, `degraded`, or `recovery_required` until the runtime verifies the mounted root identity and generation, schema/migration state, package provenance and hashes, active/previous generations, profile ownership/permissions, and broker references, then writes a restart/reconciliation receipt. A missing, wrong, stale, partially restored, corrupt, or unexpectedly writable root cannot be treated as a fresh empty success and cannot silently reacquire tools. Raw secrets remain outside Tool Store/profile payloads under the credential owner even when the durable root survives.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Release_Supply_Chain.md, ContractName:Plans/Containers_Registry_and_Unraid.md

### 4.10 AuthenticationProfile and CredentialAttachment consumption

Shared Integration Runtime consumes the common `AuthenticationProfile` identity/lifecycle and `CredentialAttachment` value contract retained by Multi-Account; it does not create a second auth-profile registry, connection profile, authentication broker, credential store, or provider-auth policy. An executable operation carries only non-secret profile and credential-source references plus exact provider, Host, Environment, repository when applicable, operation/capability, issued/expiry, revocation and owner-generation fences. The credential owner attenuates that attachment into an operation-scoped broker lease. Expiry, revocation, provider/profile mismatch, Host/Environment or repository mismatch, operation mismatch, stale generation, or requested capability outside the attachment fails closed before launch. Attachments, profiles, Tool Store, durable roots, logs, events, receipts, projections, and continuations never contain raw passwords, tokens, keys, cookies, device codes, or protected authentication content.

ContractRef: ContractName:Plans/Multi-Account_Connection_Spec.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Permissions_System.md

## 5. Durable environment connection and domain synchronization

Exactly one `EnvironmentConnectionSupervisor` exists per `ExecutionEnvironmentId` and supervisor generation. It owns transport creation and replacement, retry/backoff, authentication-block projection, probes, and `offline`, `connecting`, `auth_blocked`, `online`, `degraded`, `reconnecting`, `closing`, and `closed` state.

It does not own domain records, provider authentication policy, or global process/resource pools. Transport health and domain synchronization are independent axes. Threads, Usage, provider catalog, terminal, testing/debug, and other domains each expose `cached`, `synchronizing`, `current`, `stale`, or `failed` projection state even while transport is online.

Connection replacement increments an epoch. Old-epoch responses, subscriptions, retries, and commands are discarded or reconciled by stable identity; they cannot mutate current projection state.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, Invariant:ServerFirstTopology, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Multi-Account.md

## 6. Durable command outbox

`ThreadCommandOutbox` persists commands that must survive offline state, client loss, or restart: messages, question answers, redirects, approvals, Goal controls, thread creation/request, attachments, and exact route/model/mode context.

Each logical command has a stable command instance ID, idempotency key, thread/order key, target generation, payload hash, attachment refs, enqueue time, expiry/cancellation state, and acknowledgement/result refs. Transport may retry an unacknowledged attempt, but one logical command produces at most one server-side effect. Commands preserve in-thread order while independent threads may progress concurrently.

Created thread and child identities are reconciled through stable request IDs. Stale continuation, superseded route, expired approval, cancelled intent, or mismatched topology generation is rejected visibly rather than replayed.

The durable outbox lifecycle is `queued`, `dispatching`, `acknowledged`, `cancel_requested`, `cancelled`, `expired`, `rejected`, or `terminal_unknown`. `acknowledged`, `cancelled`, `expired`, and `rejected` are terminal. `terminal_unknown` requires disclosure and reconciliation and is never silently retried. Retry of `dispatching` is allowed only for the same command instance, payload digest, idempotency key, order key, and target generation; acknowledgement or terminal state permanently forbids redispatch.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/storage-plan.md

## 7. Cursor replay, snapshot, live buffering, and coalescing

### 7.1 Reconnect protocol

`ProjectionReplayCoordinator` establishes a live subscription and buffers new-epoch events before requesting replay or snapshot. It then chooses replay versus snapshot using estimated bytes, decode and projection cost, link quality, device memory, payload shape, cursor validity, and retention coverage. It applies the replay or snapshot, drains buffered live events in sequence, and publishes current state only after the cursor and generation fence converge.

There is no fixed event-count threshold. Missing coverage, epoch conflict, snapshot validation failure, or buffer overflow forces a typed `resnapshot_required` or `degraded` state (amended 2026-11-23, `DL-2601`): recovery resumes strictly from the last durable contiguous `applied` cursor or a verified replacement snapshot—never from a higher unapplied received sequence—while the checkpoint's `buffered cursor range` (whose upper bound is the received high-water mark) remains diagnostic for recovery only. During catch-up replay (bulk projector rebuilds remain owned by `Plans/storage-plan.md`), `ProjectionReplayCoordinator` decodes each stored event once, validates record headers before full payload decode, omits per-row debug tracing during catch-up batches, reads one storage segment/chunk ahead, and deduplicates rollback-rewritten run outcomes in runtime replay metrics. Ordinary thread open remains governed by `Plans/storage-plan.md#SP-338` and never replays thread events.

The durable replay checkpoint lifecycle is `initializing`, `buffering_live`, `replaying`, `applying_snapshot`, `draining_buffer`, `current`, `resnapshot_required`, `degraded`, or `failed`. A checkpoint records connection epoch, domain generation, requested/base/applied/published cursors, buffered cursor range, overflow state, snapshot digest/ref, and currentness evidence. `current` requires a valid contiguous applied range, an empty or fully drained live buffer, matching epoch/generation, and a published cursor equal to the applied high-water mark.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md

### 7.2 Streaming coalescing

`StreamCoalescer` may batch token and progress presentation updates using adaptive latency and pressure budgets. Durable events remain granular where their owners require it. Terminal output order is preserved. Approval, tool transition, failure, cancellation, completion, security, and lease-loss changes bypass ordinary coalescing and are projected immediately.

Coalescing records source count, output count, oldest/newest cursor, delay, dropped superseded presentation frames, and pressure reason. It never drops canonical events.

A terminal frame may publish only after every lower source cursor is emitted or explicitly represented by a supersession count and the coalescer flush barrier is durably acknowledged. Canonical-drop count must remain zero. Security, approval, tool-state, lease-loss, failure, cancellation, and completion frames are never superseded.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, Invariant:ObservableWorkTruth, ContractName:Plans/assistant-chat-design.md

## 8. RuntimeResourceGovernor and ObservableWork

### 8.1 RuntimeResourceGovernor

`RuntimeResourceGovernor` is the sole shared policy/admission service for CPU, memory, process, watcher, descriptor, queue, log, artifact, network, port, test-host, debug, Eval, MCP, and worktree pressure. The Home Server may distribute policy, but the exact Execution Host enforces it and reports effective limits, admission, reduction, preemption, and refusal.

For read/import compatibility of predecessor shared-runtime rows only, legacy admission records use `admitted`, `admitted_reduced`, `queued`, `blocked`, or `rejected` with effective limits, reason, policy generation, host observation, lease refs, and reevaluation trigger. The Full-Thread Performance And Continuity Addendum below owns all new producer/consumer values and the one-time normalization map. A consumer cannot convert a legacy `blocked` value into local best effort or emit a new predecessor admission record.

This owner also defines the shared physical-parent budget tree, reserved control/synthesis/verification capacity, host-pressure backoff, bounded queue admission, idle-resource reaping, low-memory reduction, and Explain/Resume admission evidence. Storage persists governor inputs, decisions, and observations only; Containers, Orchestrator, Testing, Debug, Browser, MCP, and Worktree owners may request domain ceilings but cannot create peer governors or compute an effective host admission independently.

ContractRef: Invariant:HostLocalRuntimeResourceGovernor, SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Run_Modes.md

### 8.2 ObservableWork

For read/import compatibility of predecessor shared-runtime rows only, legacy `ObservableWork` records use `queued`, `preflighting`, `awaiting_permission`, `awaiting_user`, `awaiting_resource`, `running`, `retry_backoff`, `reconciling`, `cancelling`, `succeeded`, `failed`, `cancelled`, and `recovery_required`. The Full-Thread Performance And Continuity Addendum below owns all new producer/consumer values and one-time normalization; these predecessor spellings authorize no new legacy writes. Every nonterminal wait carries a typed wait reason and next reevaluation condition. Progress includes completed/total units only when the producer can defend the denominator; otherwise it uses phase plus bounded activity evidence.

Server-owned providers, Goals, agents, tests, and approved operations continue when a client disconnects. Client projections reattach by identity and cursor; they do not become execution owners.

ContractRef: Invariant:ObservableWorkTruth, SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/usage-feature.md

## 9. Leases and operational awareness

### 9.1 LeaseCoordinator

`LeaseCoordinator` provides typed leases for resources, ports, worktrees, test hosts, DebugSessions, EvalSessions, MCP mutation controllers, and Browser page controllers. A lease records scope, resource identity, holder identity, mode, generation, epoch, acquired/renewed/expires timestamps, policy ref, cleanup strategy, and terminal disposition.

Acquire and renew are CAS operations. Expiry does not by itself prove cleanup; reconciliation observes the underlying resource before reassignment. A stale holder or generation cannot renew, release, or mutate through a replacement lease. Debug authorization grants remain Permissions-owned and are referenced by a DebugSession lease rather than reinterpreted as the lease itself.

Lease mode is exactly `exclusive` or `shared`. Lifecycle state is `requested`, `active`, `renewing`, `release_requested`, `released`, `expired_pending_reconciliation`, `reconciling`, `reconciled`, `revoked`, or `quarantined`. Cleanup strategy is `owner_release`, `process_exit_observation`, `resource_probe`, `worktree_reconcile`, or `manual_recovery`. Terminal disposition is `released_clean`, `reconciled_clean`, `revoked_clean`, `quarantined`, or `manual_recovery_required`. Expiry always enters `expired_pending_reconciliation`; it never proves cleanup or permits reassignment.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Permissions_System.md, ContractName:Plans/WorktreeGitImprovement.md, ContractName:Plans/Automated_Testing_System.md

### 9.2 OperationalAwarenessService

`OperationalAwarenessService` derives a bounded, freshness-labeled projection from canonical owner records. It correlates active operations, agents, files, worktrees, leases, ports, tests, debug/eval sessions, provider processes, environments, resource pressure, and failure/remediation state.

It owns no domain truth and cannot authorize action. Its projection states are `current`, `partial`, `stale`, `unavailable`, and `conflicted`, each with source cursors and observed time. Doctor, Orchestrator, Chat, Source Control, Runtime Artifacts, and Usage consume this projection.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md

## 10. DebugSession and EvalSession shared lifecycle

### 10.1 DebugSession

`DebugSessionRecord` binds classical DAP launch or attach to exact Host/Environment/Source identity, adapter capability snapshot, owner, lease, generation, permission grant, policy, logs, artifacts, and cleanup. Protocol semantics and the concrete `cmd.run_debug.*` command family remain with Testing/Debug owners.

Waiters for stop, termination, output, or immediate adapter events are installed before the operation that can emit them. Late prior-generation events are rejected. Restart or client loss preserves enough state to reconcile or truthfully terminate; it never fabricates a live adapter.

The durable record reuses `dev_session_record.v1`; `dap_session_id` is subordinate and never a peer storage identity. Lifecycle state is `created`, `awaiting_lease`, `launching`, `attaching`, `running`, `paused`, `terminating`, `terminated`, `failed`, `reconciling`, or `recovery_required`. Waiter-arm evidence and trigger time are required before a transition caused by an immediate adapter event. Paused stack frames, variables, and console scrollback are ephemeral and are not persisted in this record.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Commands_System.md

### 10.2 EvalSession

`EvalSessionRecord` represents a product-approved, persistent, sandboxed language kernel. Initial languages are Python, JavaScript, Ruby, and Julia only where the Tools and security owners mark an adapter supported. Sessions retain variables within their explicit scope, stream bounded output, spill redacted full output to artifact storage, and distinguish local compute from external wait.

Nested Puppet Master tool or agent calls require explicit policy and independent provider dispatch admission. Resource, filesystem, permission, credential, and network boundaries remain in force. Hidden global kernels are prohibited. Restart and cleanup are explicit lifecycle transitions with artifact and variable-persistence disposition.

Eval lifecycle state is `created`, `awaiting_lease`, `starting`, `ready`, `executing`, `interrupting`, `restarting`, `stopping`, `stopped`, `failed`, `reconciling`, or `recovery_required`. Variable scope is `session`, `thread`, or `goal`; `global` is forbidden. Variable disposition is `preserved`, `cleared`, `exported_redacted_artifact`, `quarantined`, or `manual_recovery_required`. Output is cursor-bounded and any retained full output is an artifact ref, never an inline unbounded value.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md

## 11. Provider dispatch admission

`ProviderDispatchAdmissionService` evaluates the immutable final provider request bytes and their refs immediately before adapter dispatch. It returns a single-use, short-lived `ProviderRequestPermit` whose durable evidence form is `ProviderDispatchAdmissionReceipt`, bound to request hash, prompt/context epoch, route, model, requested/effective account refs, project/thread/Goal/agent lineage, Host/Environment where relevant, permission snapshot ref, FileSafe receipt refs for mutation-capable work, policy generations, and expiry.

Prompt compilation, permission, FileSafe approval, authentication, provider readiness, budget policy, and dispatch admission remain separate decisions. Adapters cannot self-issue admission. Any change to final bytes, route, account, permission generation, topology generation, or mutation evidence invalidates the receipt. Consumption is atomic and idempotent; rejection occurs before network transmission.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Multi-Account.md

## 12. Time-Traveling conditional rules

`ConditionalRuleEngine` indexes versioned rules by Project, source path, tool, mode, workflow state or stage (Goals have no phases, DL-478), and typed regex/AST predicates. Evaluation uses immutable facts and records rule version, matched facts, emitted instruction or action ID, ContextEpoch impact, retry/steer count, and outcome.

A match may inject one bounded reminder, request a capped steer/retry, produce a receipt, update context-cache impact, or route repeated failure to process repair. It cannot replace deterministic safety, alter canonical state directly, grant permissions, widen authority, or create hidden tool access. Repeated identical matches are suppressed by rule/version/fact digest.

This feature is unrelated to thread rewind, restore points, runtime safe points, or historical pricing snapshots.

Rule state is `enabled`, `disabled`, `superseded`, or `retired`. Evaluation outcome is `not_matched`, `matched_noop`, `instruction_emitted`, `steer_requested`, `retry_requested`, `suppressed_duplicate`, `suppressed_cap`, `blocked_by_policy`, or `failed_closed`. The intervention receipt records the rule/version/fact digest, evaluated scope and immutable-fact refs, requested and effective action, ContextEpoch before/after, retry/steer count, suppression identity, outcome, and authority ceiling. Identical rule/version/fact digests are idempotently suppressed.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Permissions_System.md

## 13. Back Seat Driver

### 13.1 Modes and deterministic default

Back Seat Driver modes are `Off`, `Auto`, and `On`. The effective default and recommended value are `Auto`. A missing or invalid requested value resolves to `Auto` with an explicit resolution reason; existing stored `Off` remains an explicit user choice and is never migrated to `Auto`.

`Auto` evaluates only on owner-defined risk or phase triggers. `On` may evaluate every turn within quota. All modes remain read-only; frequency never grants tools, mutation, protected browser access, or authority.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#13, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/usage-feature.md

### 13.2 Isolation and behavior

Each BSD assignment has an independent assignment ID, cursor, stable prefix, requested/effective route, Usage lineage, fallback, quota, and health state. Input is a bounded delta plus typed refs, not an unbounded transcript. Advice may be emitted or suppressed; duplicate semantic advice is suppressed by digest.

BSD cannot block primary work. Timeout, quota exhaustion, provider failure, malformed output, or loss of route records a terminal advisory outcome and primary work continues. BSD has no access to `AuthBrowserSession`, secrets, unredacted artifacts, mutation tools, approval controls, or hidden memory.

Every attempt, including silent or suppressed advice, records trigger, route, provider/model/account refs, cost and token facts where available, latency, outcome, emitted/suppressed reason, timeout/failure, and override scope. Unknown cost remains unknown rather than zero.

BSD health is `ready`, `degraded`, `unavailable`, `quota_exhausted`, or `disabled`; advisory outcome is `no_call_off`, `silent_no_material_delta`, `advice_emitted`, `duplicate_suppressed`, `policy_suppressed`, `quota_suppressed`, `timeout`, `provider_failed`, `malformed_output`, or `route_unavailable`. `Off` requires `no_call_off` and forbids a provider attempt. No health or outcome may block, mutate, approve, grant a tool, or expose protected-session content.

ContractRef: SchemaID:pm.shared_runtime.contracts.v1, ContractName:Plans/usage-feature.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

## 14. Persistence, recovery, and migration

### 14.1 Storage mapping

Canonical lifecycle transitions and audit history use EventRecord/seglog only after their producer families are individually admitted by Event Authority. Current state, idempotency, leases, outbox, cursors, topology projection, and session records use redb value families. Search over retained canonical source uses Tantivy and is rebuildable. JSON/JSONL is diagnostics or export only. SQLite is not a Puppet Master storage option.

ContractRef: ContractName:Plans/storage-plan.md, SchemaID:pm.event.v0, Invariant:NoSQLite

### 14.2 Recovery

Startup reconciles nonterminal operations against receipts, underlying processes/resources, lease generations, topology generation, and owner truth. Recovery outcomes are `resumed`, `replayed`, `rolled_back`, `cleaned`, `quarantined`, `manual_recovery_required`, or `terminal_unknown_with_disclosure`. Absence of evidence never becomes success.

Provider process, Goal, agent, test, outbox, DebugSession, EvalSession, MCP, worktree, and installation reconciliation is bounded and independently observable.

ContractRef: ContractName:Plans/storage-plan.md, Invariant:ObservableWorkTruth, SchemaID:pm.shared_runtime.contracts.v1

### 14.3 Migration actor

`StorageMigrationCoordinator` remains the only storage migration actor. A shared-runtime migration performs exact preflight, acquires the maintenance lease, records source versions and hashes, creates and verifies a backup before mutation, writes a same-root journal, applies one forward transaction, validates read-back, stamps the new store version last, and emits a migration receipt. Restart uses the journal and byte/evidence digests to choose completion, rollback, quarantine, or manual recovery.

Legacy JSON/JSONL is import-only lineage. Permission TOML remains its owner's deliberate configuration authority with a redb projection. Provider-owned opaque SQLite files are neither adopted nor queried as Puppet Master authority.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Permissions_System.md, Invariant:NoSQLite

## 15. Commands, wiring, DRY, GUI, and Usage

### 15.1 Command reconciliation

The runtime implements canonical command handlers but does not own IDs. The following packet candidates normalize to existing commands:

| Candidate | Canonical command/disposition |
|---|---|
| `cmd.lsp.server.restart` | `cmd.lsp.restart_server` |
| `cmd.lsp.server.diagnose` | `cmd.lsp.open_problems` |
| `cmd.debug.session.start` | `cmd.run_debug.start` |
| `cmd.debug.session.stop` | `cmd.run_debug.stop` |
| `cmd.debug.session.action` | Rejected; use the exact concrete `cmd.run_debug.*` verb. |
| `cmd.worktree.provision` | `cmd.git.worktree.create`, with the existing thread wrapper only for thread scope. |
| `cmd.worktree.release` | `cmd.git.worktree.release` |
| `cmd.context.receipt.open` | `cmd.nav.open_subject` or `cmd.nav.open_usage_subject` |
| `cmd.remote.reconnect` | Exact-`ExecutionEnvironmentId` compatibility wrapper over canonical `cmd.environment.reconnect`; it creates no second lifecycle. |

All 26 approved generalized operations are registered by the command owners. Their machine bindings carry typed request/result refs, state selector, disabled reason, sole handler, receipt-only effect, empty EventRecord expectations while Event Authority remains open, projection, accessibility, recovery, and regression fixtures. Compatibility intents never receive a second production wiring row.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md

### 15.2 DRY services

Consumer code uses these names rather than feature-local peers: `InstallationResolver`, `InstallationLifecycleManager`, `CapabilityProvisioner`, `EnvironmentConnectionSupervisor`, `ThreadCommandOutbox`, `ProjectionReplayCoordinator`, `StreamCoalescer`, `RuntimeResourceGovernor`, `ObservableWork`, `LeaseCoordinator`, `OperationalAwarenessService`, `DebugSessionBroker`, `EvalSessionBroker`, `ProviderDispatchAdmissionService`, `ConditionalRuleEngine`, and `BackSeatDriverService`. Amended 2026-10-31 (DL-270): storage single owners stay in Plans/storage-plan.md and are consumed here, never re-built as feature-local peers: the content-addressed payload store (BLAKE3 pack files, SP-337), the derived render-page store (SP-338, ACD-242), and the Parquet analytics archive with on-demand DuckDB (SP-341). Large bodies, base64 and chat pages go through these owners.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md

### 15.3 GUI projections

GUI owners consume read-only projections with freshness, disabled reason, wait reason, and receipt/artifact drill-through. Thread lists use lightweight shell records; pinned items may use richer bounded summaries; only focused threads subscribe to full detail. Lists never subscribe to every transcript/tool stream. Amended 2026-10-31 (DL-270): a focused thread's detail projection opens from the render-page store (thread_head plus the newest sealed page and hot tail) and offers mandatory load-older paging with the SP-338 first-page gate (p95 150 ms, warm or cold, at most 2 MiB read), owned by FinalGUISpec F3-667. Storage health and its reclaim action (SP-340, F3-457), the last verified backup with restore loss (BRS-031, F3-528) and the record inspector (SP-339, F3-666) are surfaced as read-only projections whose owners are those units.

Protected `AuthBrowserSession` control remains a human-only Browser surface and is excluded from operational-awareness detail, BSD, agents, tools, recordings, DOM, screenshot, console, and network capture.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md

### 15.4 Usage and operational attribution

Each operation emits or links an operational attribution record containing operation/command/purpose, project and optional thread/Goal/Plan/run/agent/crew lineage, exact Host/Environment, status/outcome, timestamps, event/receipt/artifact refs, and time partitions for provider-active, local compute, resource wait, approval wait, offline/outbox wait, reconnect/sync/replay/snapshot, maintenance, and total elapsed.

Install, update, repair, rollback, connection maintenance, and local probes are not model Usage. If a model is called, it creates a separately linked immutable UsageRecord. BSD and context operations carry their additional attribution described above.

ContractRef: ContractName:Plans/usage-feature.md, SchemaID:pm.shared_runtime.contracts.v1

## 16. Verification contract

Implementation evidence is organized by requirement and exact source hash. Static schemas, green validators, or a concept browser do not prove runtime behavior.

The shared runtime test matrix includes:

- functional state-machine and owner-routing tests;
- process-kill restart and cursor convergence at every durable boundary;
- CAS, lease, replay/live-buffer, maintenance, and immediate-event races in both orders;
- cold/warm latency, replay volume, coalescing, CPU, memory, queue, and frame-impact budgets;
- secret, permission, FileSafe, hostile path, malformed input, supply-chain, and sandbox tests;
- delay, loss, jitter, offline, reconnect storm, and bounded retry network profiles;
- constrained CPU/RAM/software-render and old-hardware profiles;
- native Windows, macOS, Linux X11/Wayland, WSL, SSH, Docker, Podman, Compose, TrueNAS/Unraid, and namespace-scoped kind/k3d Kubernetes capability lanes when runners exist;
- ENOSPC, EIO, interrupted fsync, process death, provider outage, clock discontinuity, corrupted journal, and stale-generation failure injection;
- upgrade, rollback, restart, corruption, quarantine, legacy import, and secret-bearing migration tests;
- protected `AuthBrowserSession` negative tests for every prohibited consumer;
- worktree patch survival, failed integration, sibling isolation, and cold revival;
- LSP version/rename, DAP immediate-event, Eval persistence/cleanup, and MCP epoch/retry/subscription rollback tests.

Unavailable external hosts are reported as `not_run` with capability evidence and residual risk, never as pass.

ContractRef: ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Progression_Gates.md, Gate:GATE-009

## 17. Conflict dispositions

| Conflict | Deterministic disposition |
|---|---|
| BSD packet Auto default versus superseded source-lineage Off | Effective default and recommended value are Auto. Explicit stored Off remains Off; absent or invalid requested values resolve to Auto with a recorded reason. |
| Playwright listed as a PM-installable component in older contracts | External user-project dependency only. No PM-owned component or compatibility surface. |
| Secret storage allowances in older Multi-Account/FileSafe/Containers prose | OS credential store is authoritative; runtime stores only non-secret references. Conflicting clauses are superseded by their owners. |
| Provider-request permit absent from current canon | This document owns dispatch admission mechanics; Prompt Pipeline, Permissions, FileSafe, Multi-Account, and adapters remain independent decision owners. |
| No generic Home Server/Host/Environment/Source owner | This document owns runtime identity and topology projection for execution; `Plans/Project_Sync_and_Backbone.md` owns Project/Vault/app-content sync, move, source relocation, and Sync bundles, while Source Control remains with its named owners. |
| Event Authority denominator `UNKNOWN_OPEN` | New producer families remain unregistered and non-emitting until reconciled individually. No bulk registration or inferred closure. |
| PNC-019 hard-disabled runtime | Canonical and schema work may proceed; product runtime activation remains disabled until executable lifecycle and clean-room evidence close the governed gate. |

ContractRef: ContractName:Plans/Decision_Policy.md, ContractName:Plans/00-plans-index.md, ContractName:Plans/Shared_Integration_Runtime.md

## 18. Owner / consumer map

| Owned primitive | Primary consumers |
|---|---|
| Runtime topology identity/projection | Executor, provider lifecycle, LSP/DAP/Eval/MCP, Containers, Worktrees, Usage, Doctor |
| Installation/capability lifecycle | BinaryLocator, provider owners, Tools, Onboarding, Settings, Doctor |
| Environment supervision/domain sync status | Chat, provider catalog, Usage, Terminal, Testing/Debug, Doctor |
| Outbox/replay/coalescing | Assistant Chat, Goal controls, thread projections, Usage |
| Governor/ObservableWork/leases | Executor, Goal Runtime, Orchestrator, Tests, Debug, Eval, MCP, Browser, Worktrees |
| Operational awareness | Orchestrator, Chat, Source Control, Runtime Artifacts, Doctor, Usage |
| Debug/Eval session lifecycle | Testing/Debug, Tools, Chat, Runtime Artifacts, Usage |
| Provider dispatch admission | Prompt Pipeline, Permissions, FileSafe, Multi-Account, provider adapters |
| Conditional rules/BSD | Prompt Pipeline, Goal Runtime, Chat, Run Modes, Usage, Settings |

ContractRef: Primitive:DRYRules, ContractName:Plans/Shared_Integration_Runtime.md#1.1

## 19. PlanUnits

```yaml
plan_unit_id: SIR-001
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Shared Integration Runtime is the sole owner of the 21 adopted shared lifecycle primitives and consumes rather than replaces all named domain owners.
gui_related: false
depends_on: [PDS-003, PNC-001]
unblocks: []
acceptance_criteria:
  - The 21 adopted accountability IDs route here exactly once.
  - Domain, policy, command, GUI, storage, permission, and security owners remain non-duplicated.
validation_surfaces: [runtime integration disposition validation, owner-routing audit]
risk_class: parallel_owner_drift
reasoning_tier: high
context_scope: shared_runtime_owner_boundary
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/runtime_integration_disposition.json]
node_compile_hint: {mode: shared_runtime_owner_boundary, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/DECISION_COVERAGE.json
  - 'Plans/runtime_integration_disposition.json#items[PROV-004,PROV-005,PROV-007,PROV-009,PROV-010,PROV-012,PROV-023,PROV-024,CTX-020,AGT-014,AGT-016,AGT-020,PRM-010,PRM-011,PRM-012,PRM-016,PRM-017,PRM-018,PRM-019,PRM-020,PRM-022]'
```

```yaml
plan_unit_id: SIR-002
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Server-first runtime identity binds one Home Server and physical Vault to explicit Execution Host, Environment, and Source identities without taking over project content or sync semantics.
gui_related: false
depends_on: [SIR-001]
unblocks: []
acceptance_criteria:
  - Every executable operation binds exact topology identities and generation.
  - WSL, container, Kubernetes, SSH, and native identities cannot silently substitute for one another.
validation_surfaces: [topology contract tests, cross-host path-collision tests]
risk_class: execution_topology_drift
reasoning_tier: high
context_scope: server_first_runtime_topology
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Contracts_V0.md]
node_compile_hint: {mode: server_first_runtime_topology, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/01_OWNER_AND_ARCHITECTURE_BOUNDARIES.md#server-first-topology
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/07_SERVER_WSL_CONTAINER_RESOURCE_AND_SECURITY.md#execution-forms
  - 'Plans/runtime_integration_disposition.json#items[PRM-022]'
```

```yaml
plan_unit_id: SIR-003
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: InstallationResolver and InstallationLifecycleManager provide proof-based exact-target installation, update, repair, rollback, and non-provider provisioning while enforcing the explicit provider-CLI first-acquisition exception.
gui_related: false
depends_on: [SIR-002]
unblocks: []
acceptance_criteria:
  - Installation, authentication, readiness, and Usage evidence remain separate.
  - No provider CLI is silently acquired or treated as baseline.
  - Failed replacement preserves or restores the last verified installation.
validation_surfaces: [installation lifecycle tests, provider consent negative tests, rollback tests]
risk_class: installation_authority_or_provenance_drift
reasoning_tier: high
context_scope: shared_runtime_installation_lifecycle
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Release_Supply_Chain.md, Plans/Multi-Account.md]
node_compile_hint: {mode: proof_based_installation_lifecycle, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/06_INSTALLATION_AUTH_UPDATE_AND_CAPABILITY_PROVISIONING.md#shared-lifecycle
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/PROVIDER_CLI_FINAL_ADJUDICATION.md
  - 'Plans/runtime_integration_disposition.json#items[PROV-004,PROV-005,PROV-007,PROV-009,PROV-010,PROV-012,PROV-023,PROV-024]'
```

```yaml
plan_unit_id: SIR-004
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: EnvironmentConnectionSupervisor separates transport health from domain synchronization and fences replacement, retry, authentication block, probes, and reconnect by environment epoch.
gui_related: false
depends_on: [SIR-002]
unblocks: []
acceptance_criteria:
  - Exactly one active supervisor generation exists per environment.
  - Online transport never implies current domain projections.
  - Old-epoch work cannot mutate current state.
validation_surfaces: [connection replacement races, poor-network tests, domain sync independence tests]
risk_class: connection_domain_conflation
reasoning_tier: high
context_scope: environment_connection_supervision
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: durable_environment_connection, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/02_T3_DURABLE_THREADS_NETWORK_AND_OUTBOX.md
  - 'Plans/runtime_integration_disposition.json#items[PRM-016]'
```

```yaml
plan_unit_id: SIR-005
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  ThreadCommandOutbox, ProjectionReplayCoordinator, and StreamCoalescer provide cross-platform durable commands,
  buffered live-before-replay convergence, adaptive replay/snapshot choice, and lossless canonical ordering.
  Amended 2026-11-23 (DL-2601): bounded live-buffer overflow always forces typed resnapshot_required or degraded
  recovery resuming strictly from the last durable contiguous applied cursor or a verified replacement snapshot
  (never from a higher unapplied received sequence; the checkpoint buffered cursor range remains diagnostic only).
  During catch-up replay (bulk projector rebuilds stay under storage-plan), ProjectionReplayCoordinator decodes each
  stored event once, validates record headers before full payload decode, omits per-row debug tracing during catch-up
  batches, reads one storage segment/chunk ahead, and deduplicates rollback-rewritten run outcomes in runtime replay
  metrics. There remains no fixed event-count threshold, and ordinary thread open stays zero-replay over SP-338
  render pages.
gui_related: true
gui_classification_reason: Thread shell/detail state, queued commands, reconnect, and streamed progress are user-visible projections.
depends_on: [SIR-004, SP-338]
unblocks: []
acceptance_criteria:
  - Logical commands have at most one server-side effect and preserve in-thread order.
  - Live buffering begins before replay or snapshot and converges under an epoch fence.
  - Critical state bypasses presentation coalescing and canonical events are never dropped.
  - Live-buffer overflow forces resnapshot_required/degraded resuming from the last durable contiguous applied cursor or verified snapshot (buffered cursor range diagnostic only), and catch-up replay uses single-decode header-first parsing, one-segment/chunk read-ahead, and rollback-deduped replay metrics while keeping ordinary thread open zero-replay (SP-338, DL-2601).
validation_surfaces: [outbox restart tests, replay/live races, coalescing order tests]
risk_class: durable_command_or_projection_loss
reasoning_tier: high
context_scope: durable_outbox_replay_coalescing
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/assistant-chat-design.md, Plans/storage-plan.md]
node_compile_hint: {mode: durable_outbox_replay_coalescing, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/02_T3_DURABLE_THREADS_NETWORK_AND_OUTBOX.md
  - 'Plans/runtime_integration_disposition.json#items[PRM-017,PRM-018,PRM-019]'
  - Plans/Decision_Log.md#DL-2601
```

```yaml
plan_unit_id: SIR-006
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: RuntimeResourceGovernor enforces shared policy on each exact host and ObservableWork is the sole truthful shared phase, wait, progress, cancellation, and outcome projection.
gui_related: true
gui_classification_reason: Observable work state and disabled/wait reasons are visible across product surfaces.
depends_on: [SIR-002]
unblocks: []
acceptance_criteria:
  - Host-local enforcement reports requested and effective limits and admission outcomes.
  - Every wait has a typed reason and reevaluation condition.
  - Client disconnection does not terminate Server-owned work.
validation_surfaces: [resource pressure tests, client-loss tests, progress-truth tests]
risk_class: resource_or_progress_truth_drift
reasoning_tier: high
context_scope: resource_governor_observable_work
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: resource_governor_observable_work, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/07_SERVER_WSL_CONTAINER_RESOURCE_AND_SECURITY.md#performance
  - 'Plans/runtime_integration_disposition.json#items[PRM-020]'
```

```yaml
plan_unit_id: SIR-007
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: LeaseCoordinator and OperationalAwarenessService provide fenced reservation lifecycles and freshness-labeled cross-domain projections without re-owning domain truth or authority.
gui_related: true
gui_classification_reason: Lease conflicts, active work, freshness, and remediation state are projected to visible owners.
depends_on: [SIR-006]
unblocks: []
acceptance_criteria:
  - Resource, port, worktree, test, debug, Eval, MCP, and Browser controller leases use CAS, generation, expiry, and reconciliation.
  - Expiry alone never proves resource cleanup.
  - Awareness projections cannot authorize mutation.
validation_surfaces: [lease races, crash reconciliation, awareness freshness tests]
risk_class: lease_or_awareness_authority_drift
reasoning_tier: high
context_scope: lease_operational_awareness
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Permissions_System.md]
node_compile_hint: {mode: shared_leases_operational_awareness, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/05_BSD_TIME_TRAVEL_GOAL_AND_OPERATIONAL_AWARENESS.md
  - 'Plans/runtime_integration_disposition.json#items[AGT-014,AGT-016]'
```

```yaml
plan_unit_id: SIR-008
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: DebugSession and EvalSession records provide durable exact-target session identity, lease, generation, output/artifact, restart, and cleanup mechanics while protocol and tool policy remain with their domain owners.
gui_related: false
depends_on: [SIR-002, SIR-006, SIR-007]
unblocks: []
acceptance_criteria:
  - DAP immediate-event waiters are armed before triggering operations.
  - Eval kernels are explicit, sandboxed, bounded, and never hidden global state.
  - Restart, cleanup, and late-generation behavior are deterministic and evidenced.
validation_surfaces: [DAP event races, Eval persistence tests, resource and security tests]
risk_class: developer_session_lifecycle_drift
reasoning_tier: high
context_scope: debug_eval_session_lifecycle
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Automated_Testing_System.md, Plans/Tools.md]
node_compile_hint: {mode: debug_eval_session_lifecycle, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/04_LSP_DAP_EVAL_MCP_BROWSER_AND_WORKTREES.md
  - 'Plans/runtime_integration_disposition.json#items[PRM-010,PRM-011]'
```

```yaml
plan_unit_id: SIR-009
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: ProviderRequestPermit and its ProviderDispatchAdmissionReceipt evidence are a single-use independent no-bypass decision bound to immutable request bytes and every effective identity and authority generation.
gui_related: false
depends_on: [SIR-002]
unblocks: []
acceptance_criteria:
  - Adapters cannot self-issue admission.
  - Byte, route, account, permission, topology, or mutation-evidence change invalidates admission.
  - Admission cannot replace Permissions, FileSafe, auth, readiness, or budget policy.
validation_surfaces: [no-bypass tests, immutable-byte binding tests, generation invalidation tests]
risk_class: provider_dispatch_bypass
reasoning_tier: high
context_scope: provider_dispatch_admission
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Prompt_Pipeline.md, Plans/FileSafe.md]
node_compile_hint: {mode: provider_dispatch_admission, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/03_PROVIDER_CONTEXT_TOOLS_RECOVERY_AND_COMPACTION.md
  - 'Plans/runtime_integration_disposition.json#items[PRM-012]'
```

```yaml
plan_unit_id: SIR-010
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: ConditionalRuleEngine and BackSeatDriverService are bounded, receipt-backed, non-authoritative advisory mechanisms; BSD supports Off, Auto, and On with effective default and recommended value Auto.
gui_related: true
gui_classification_reason: BSD mode, advisory output, suppressed state, and conditional-rule effects have user-visible projections.
depends_on: [SIR-009]
unblocks: []
acceptance_criteria:
  - Conditional rules cannot replace safety or mutate canonical state.
  - BSD is read-only, delta-bounded, independently routed, fully attributed, and non-blocking.
  - BSD cannot access AuthBrowserSession, secrets, tools, or approvals.
validation_surfaces: [rule determinism tests, BSD timeout/quota tests, protected-session negative tests, Usage attribution tests]
risk_class: advisory_authority_widening
reasoning_tier: high
context_scope: conditional_rules_bsd
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Prompt_Pipeline.md, Plans/usage-feature.md]
node_compile_hint: {mode: conditional_rules_bsd, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/05_BSD_TIME_TRAVEL_GOAL_AND_OPERATIONAL_AWARENESS.md
  - 'Plans/runtime_integration_disposition.json#items[CTX-020,AGT-020]'
```

```yaml
plan_unit_id: SIR-011
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Shared runtime persistence uses seglog, redb, and Tantivy under the sole StorageMigrationCoordinator with no SQLite, no raw secrets, and crash-decidable migration and recovery.
gui_related: false
depends_on: [SIR-003, SIR-004, SIR-005, SIR-007, SIR-008, SIR-009, SIR-010]
unblocks: []
acceptance_criteria:
  - Canonical events are emitted only after individual Event Authority admission.
  - Migration performs preflight, verified backup, journal, atomic apply, read-back, version-last stamp, and receipt.
  - Missing or conflicting evidence cannot become success.
validation_surfaces: [storage schema tests, restart/failure injection, migration/rollback tests, secret scans]
risk_class: storage_migration_or_secret_drift
reasoning_tier: high
context_scope: shared_runtime_storage_recovery
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/storage-plan.md]
node_compile_hint: {mode: shared_runtime_storage_recovery, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/03_PROVIDER_CONTEXT_TOOLS_RECOVERY_AND_COMPACTION.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/09_TEST_MIGRATION_AND_ACCEPTANCE_MATRIX.md
  - 'Plans/runtime_integration_disposition.json#items[PROV-004,PROV-005,PROV-007,PROV-009,PROV-010,PROV-012,PROV-023,PROV-024,CTX-020,AGT-014,AGT-016,AGT-020,PRM-010,PRM-011,PRM-012,PRM-016,PRM-017,PRM-018,PRM-019,PRM-020,PRM-022]'
```

```yaml
plan_unit_id: SIR-012
unit_type: acceptance
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Shared runtime implementation is complete only with owner, command, wiring, DRY, schema, migration, functional, restart, race, performance, security, network, old-hardware, platform, failure-injection, and migration evidence; unavailable lanes remain explicit gaps.
gui_related: false
depends_on: [SIR-001, SIR-002, SIR-003, SIR-004, SIR-005, SIR-006, SIR-007, SIR-008, SIR-009, SIR-010, SIR-011]
unblocks: []
acceptance_criteria:
  - Every adopted row links current implementation and test evidence.
  - Static validation is never substituted for runtime behavior.
  - Skipped or unavailable external lanes remain non-pass with residual risk.
validation_surfaces: [complete runtime integration matrix, independent fidelity and security audit]
risk_class: false_completion_claim
reasoning_tier: high
context_scope: shared_runtime_acceptance
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, tests]
node_compile_hint: {mode: shared_runtime_acceptance, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/09_TEST_MIGRATION_AND_ACCEPTANCE_MATRIX.md
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json
  - 'Plans/runtime_integration_disposition.json#items[PROV-004,PROV-005,PROV-007,PROV-009,PROV-010,PROV-012,PROV-023,PROV-024,CTX-020,AGT-014,AGT-016,AGT-020,PRM-010,PRM-011,PRM-012,PRM-016,PRM-017,PRM-018,PRM-019,PRM-020,PRM-022]'
```

```yaml
plan_unit_id: SIR-014
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Usage renders offline-outbox wait and reconnect/replay time partitions from the SIR-005 ThreadCommandOutbox, ProjectionReplayCoordinator, and StreamCoalescer receipts, joined by logical operation id, and owns no transport, ordering, buffering, or convergence state; queued and replayed time is operational time rather than provider usage, and replay overlap never creates a second billed attempt.
gui_related: true
gui_classification_reason: Queued-while-offline and reconnect/replay waits are visible explanations on the Usage page for why work took the time it did.
depends_on: [SIR-005, UF-091, UF-092]
unblocks: []
acceptance_criteria:
  - Usage joins outbox and replay receipts by logical operation id and never derives its own transport, ordering, or convergence state.
  - Offline-outbox wait and reconnect/replay partitions remain distinguishable from provider-active time and never become provider usage.
  - Replay or reconnect overlap of one logical operation cannot produce a second attributable attempt in Usage.
validation_surfaces: [python3 scripts/pm-shared-runtime-contracts.py --self-test, python3 scripts/pm-plan-index.py validate, future Usage outbox and replay attribution fixtures]
risk_class: replay_overlap_double_attribution
reasoning_tier: high
context_scope: usage_outbox_replay_attribution
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/usage-feature.md]
node_compile_hint: {mode: usage_outbox_replay_attribution, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Concepts/usage-concepts/QwenUsageConcept/u11-prism.html (u11 Prism II Usage concept; source-lineage-only)"
  - Concepts/usage-concepts/PM_Usage_Independent_Audit_2026-08-17/handoff/HANDOFF_CORRECTIONS.md
preserved_exact_tokens: [ThreadCommandOutbox, ProjectionReplayCoordinator, StreamCoalescer, offline/outbox wait]
negative_constraints:
  - Do not let Usage hold or reimplement transport, ordering, or convergence state.
  - Do not convert queued or replayed operational time into provider usage.
  - Do not attribute a replayed logical operation twice.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/usage-feature.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Automated_Testing_System.md

### SIR-013 - Server Claim And Bootstrap Lifecycle

```yaml
plan_unit_id: SIR-013
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Server Claim and Bootstrap is one idempotent exact-topology lifecycle that proves Server identity and
  access, binds the Project Home Server and one physical Project Vault, records the topology transition,
  requests any Project-content synchronization from Project Sync and Backbone, and exposes restart-safe
  revocation and recovery without making transport reachability or a mounted path proof of ownership. That
  Project claim/bootstrap contract is not app-thread birth. SIR-055 app work uses an already claimed
  connected Server and its app writer/lease without Project Home Server/Vault; no dormant service is
  silently claimed.
gui_related: true
gui_classification_reason: Claim, bootstrap, topology binding, access failure, recovery, and remediation have user-visible onboarding and Doctor projections.
depends_on: [SIR-002, SIR-003, PSB-001]
unblocks: []
acceptance_criteria:
  - A claim record binds stable Server identity, claimant, proof method, permission snapshot, topology generation, Home Server and Vault identities, idempotency key, and recovery refs.
  - Repeating a committed claim returns the same binding; conflicting identity or generation fails closed without a second Home Server or Vault.
  - Bootstrap installation/capability steps use SIR-003, Project content movement uses PSB, and neither path is reimplemented here.
  - Revocation or interrupted bootstrap is restart-decidable and cannot infer success from reachability, path equality, or missing evidence.
validation_surfaces: [server claim schema fixtures, idempotent bootstrap fixtures, topology conflict negative fixtures]
risk_class: server_claim_or_vault_identity_drift
reasoning_tier: high
context_scope: server_claim_bootstrap
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Project_Sync_and_Backbone.md, Plans/Section15_MVP_Promoted_Features_Spec.md]
node_compile_hint: {mode: server_claim_bootstrap_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/01_OWNER_AND_ARCHITECTURE_BOUNDARIES.md"
  - "PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/07_SERVER_WSL_CONTAINER_RESOURCE_AND_SECURITY.md"
  - "PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#ONB-001"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints: [Do not treat transport reachability as claim proof., Do not create a second Project Vault., Do not re-own Project content synchronization.]
```

## 20. Migration coverage

The corrected remaining-runtime packet is compiled into `SIR-001` through `SIR-012`. The 21 adopted IDs are covered as follows:

| PlanUnit | Accountability rows |
|---|---|
| `SIR-002` | `PRM-022` |
| `SIR-003` | `PROV-004`, `PROV-005`, `PROV-007`, `PROV-009`, `PROV-010`, `PROV-012`, `PROV-023`, `PROV-024` |
| `SIR-004` | `PRM-016` |
| `SIR-005` | `PRM-017`, `PRM-018`, `PRM-019` |
| `SIR-006` | `PRM-020` |
| `SIR-007` | `AGT-014`, `AGT-016` |
| `SIR-008` | `PRM-010`, `PRM-011` |
| `SIR-009` | `PRM-012` |
| `SIR-010` | `CTX-020`, `AGT-020` |

This compile does not update generated shards, Spec Lock, evidence bundles, plan-index outputs, auto-decisions, or governance seals. It does not itself prove implementation or lift PNC-019.

ContractRef: ContractName:Plans/runtime_integration_disposition.json, Gate:PNC-019, Primitive:DRYRules

## Full-Thread Performance And Continuity Addendum - 2026-08-31

This addendum compiles the retained Full Thread Performance requirements into the existing shared-runtime owner. It does not create a `ResourceGovernor`, progress service, scheduler, connection manager, Event Authority, or plugin runtime beside the existing `RuntimeResourceGovernor`, `ObservableWork`, `EnvironmentConnectionSupervisor`, `ThreadCommandOutbox`, `ProjectionReplayCoordinator`, and `StreamCoalescer`. The closed value envelopes are `SchemaID:pm.full_thread_runtime.contracts.v1` in `Plans/full_thread_runtime_contracts.schema.json`; they specify durable values and receipts only and do not claim executable handlers or runtime proof.

### Separate decision, command, and work axes

Every admitted operation preserves three independently changing axes. Consumers must not flatten them into one overloaded status:

1. `GovernorDecisionRecord.decision` is exactly `admitted | queued | admitted_degraded | permission_blocked | resource_blocked | cancelled`. It records the requested and effective budgets, physical-parent budget identity, policy generation, host observation, reason, lease refs, and reevaluation trigger. Host-local enforcement of a Home-Server policy is not a second governor.
2. `CommandOutcomeRecord.outcome` is exactly `accepted | acknowledged | executing | succeeded | failed | cancelled | rejected | terminal_unknown`. Acceptance or same-frame acknowledgement proves only that the command entered its durable command lineage; neither value proves that the work started or completed.
3. `ObservableWorkRecord.work_state` is exactly `accepted | queued | starting | running | waiting | retrying | reconnecting | backgrounded | degraded | stalled | committing | verifying | testing-route | migrating-route | rolling-back | completed | failed | cancelled | recovery-required`. A queued or waiting row carries one typed wait reason and next reevaluation condition. Completion remains owner-receipt-backed; command success alone cannot fabricate it.

Every successor work record includes a bounded human `title`, exact owner `subject_refs`, `blocking_scope = none | object | project | application`, `last_activity_at`, nullable `heartbeat_at`, an `activity_evidence_ref`, nullable `parent_work_id`, and bounded unique `child_work_ids`. Parent/child edges must resolve to the same operation's authorized work graph; self edges, parent-as-child, and indirect cycles fail closed. Activity timestamps cannot lie after the observation timestamp. The bounded value oracle checks direct cycles and timestamp order; authoritative graph resolution and indirect-cycle detection remain runtime obligations, not fixture proof.

`progress_source = measured | provider_reported | derived | unknown` is independent of `progress_kind` and has a source reference for determinate progress. Determinate progress requires a known source, a positive denominator, and `0 <= completed_units <= total_units`. `none` or `indeterminate` carries no numerical numerator/denominator and must not display a made-up percentage. Work `completed`/`cancelled` requires an owner result receipt; `failed`/`recovery-required` requires an error/recovery evidence reference. Completed, failed, and cancelled work cannot offer Cancel or Background as live actions.

Command outcomes require a non-null command-instance binding. `acknowledged`, `executing`, and `succeeded` require the acknowledgement receipt and frame identity/offset; a present acknowledgement has zero offset if and only if its frame equals the dispatch frame, and `same_frame_acknowledged` agrees with that comparison. Command `succeeded`/`cancelled` requires a terminal result receipt; `failed`/`rejected`/`terminal_unknown` requires error/reconciliation evidence. Every terminal command outcome additionally binds its actual typed owner result/error through non-null `owner_result_ref`, `owner_result_schema_ref` and `owner_result_sha256`; these three fields are present but null together while no result exists. The hash uses RFC 8785 canonical JSON, and native publication requires authenticating the actual owner and result before joining the CV-333 response. An acknowledgement without a terminal receipt is never success. References must resolve to the same command, operation, target, and generation through the owning result contract; schema shape alone does not prove resolution.

The `testing-route` and `migrating-route` values describe active routed work, not successful testing or migration. `degraded` and `stalled` remain nonterminal until an owner receipt moves them to a terminal state. `backgrounded` changes presentation priority only; it does not cancel, pause, orphan, or weaken durable work.

This addendum supersedes only the closed admission/status spellings in §8.1-§8.2; it does not supersede or duplicate the services. Existing `pm.shared_runtime.contracts.v1` rows are compatibility/import values and normalize once at the owner boundary: `admitted_reduced -> admitted_degraded`; a legacy `blocked` row becomes `permission_blocked` or `resource_blocked` from its mandatory typed reason and otherwise fails migration; `rejected` requires the same reasoned blocked disposition or fails migration. Legacy work values normalize as `preflighting -> starting`, `awaiting_permission -> waiting(permission)`, `awaiting_user -> waiting(user)`, `awaiting_resource -> waiting(resource)`, `retry_backoff -> retrying`, transport `reconciling -> reconnecting`, non-transport `reconciling -> starting` with the preserved reconcile phase, `cancelling -> running` with the human phase `Cancelling` and no further cancel action, `succeeded -> completed`, and `recovery_required -> recovery-required`; unchanged spellings remain unchanged. New producers emit only `pm.full_thread_runtime.contracts.v1` values. Consumers do not expose both vocabularies, and ambiguous legacy rows fail closed rather than inventing a status.

Runtime identity scope is explicit. Every full-thread identity envelope carries `scope_kind = application | project` plus exact `server_id`, `execution_host_id`, `execution_environment_id`, and `topology_generation` bindings. Application scope requires `project_id`, `project_home_server_id`, and `named_plan_id` to be present as null; it never receives a fabricated default Project. Project scope requires non-empty `project_id` and `project_home_server_id`. `named_plan_id` is nullable, is used only when the operation references an actual `NamedPlan`, and when present must resolve through the Named Plan owner to that same Project; other owner-specific Plan identities retain their owner-defined fields and are not broadly renamed. Missing or unknown scope, an unresolved authoritative binding, a cross-Project Named Plan or Project Home Server edge, or a Host/Environment/topology mismatch fails closed. Legacy rows may acquire scope only once at the owner/import boundary when exactly one authoritative binding proves it; ambiguous rows are quarantined. The schema and fixtures close the value shape and deterministic negative cases only; runtime owner lookup, adapter behavior, and migration execution remain unproved.

### Logical concurrency, fairness, and physical budgets

Chats, threads, named Plans, Goals, WorkNodes, Browser tasks, provider attempts, and agents are durable logical state machines rather than dedicated operating-system threads or processes. The canonical execution lanes are the Slint UI thread, a protected interactive control/projection reserve, the async I/O runtime, a bounded CPU work-stealing pool, a bounded blocking/platform/install pool, ordered storage append/projector/index lanes, and governed external-process pools. Consumers may request a domain ceiling, but they may not instantiate a peer pool governor or multiply independent Tokio, Rayon, Tantivy, renderer, CEF, compiler, test, LSP, provider-helper, compression, or image-library budgets without a governor mapping.

The shared physical-parent budget tree prevents native hosts, WSL environments, containers, and Kubernetes workloads from each claiming the full parent CPU, memory, process, network, GPU/media, or storage budget. Admission applies app-or-Project peer fairness then the actual named Plan or thread/workflow child fairness, weighted aging, temporary interaction boost, anti-starvation, completion-aware capacity, and provider/account/model/reset/cost limits. Required specialists and tests run in admitted waves; resource pressure may queue a wave but never silently remove it. App work retains the same weights, aging and limits; opening new no-project chats cannot bypass a shared Computer ceiling.

Resource families include CPU, memory, GPU, media, process, watcher, descriptor, queue, log, artifact, network, port, storage, index, browser, capture, provider, LSP, DAP, Eval, MCP, test host, device, container, worktree, and package-manager-root pressure. These are mapping keys into the one governor, not new resource owners. One seglog writer, one worktree writer per fenced scope, one Browser page mutation controller per page generation, one package-manager-root mutator, one Goal owner epoch, and one activation switch are serialized even while independent owners proceed concurrently.

CPU admission prefers measured physical-core capacity before assuming SMT siblings are equivalent additional cores. It considers heterogeneous-core capability, assigning suitable independent background jobs to slower cores without forcing the interactive critical path behind them. Effective parallelism adapts from measured throughput and latency by work family, not a fixed logical-CPU-count formula. Admission simultaneously respects memory, bandwidth, storage, process, GPU/media, and external-library pool limits; a CPU-only ceiling cannot overrule another exhausted budget. Domain and third-party pools report their own concurrency into this same parent budget, and platform QoS placement remains subordinate to the platform-specific rules below.

### Same-frame acknowledgement and truthful projection

A user command that can be durably accepted must publish a visible pending shell in the dispatch frame where feasible, recording the command frame, acknowledgement frame, command instance, operation, target generation, and acknowledgement receipt. If the durable accept cannot be obtained in that frame, the UI may show only a non-success provisional affordance and must reconcile it to the durable command outcome. Pause, stop, New Plan, connect, install, Browser, and test controls never wait for broad hydration before showing the accepted pending shell, and any later failure rolls that shell back truthfully.

Long lists are stable-ID, bounded, virtualized projections. Producers send narrow deltas and collection generations; consumers render only a bounded visible window plus a bounded overscan and preserve selection by identity. Streamed fragments are frame-batched under `StreamCoalescer`; terminal, approval, security, lease-loss, failure, cancellation, and completion frames bypass ordinary coalescing. Latest-request-wins may cancel obsolete projection work, but it cannot cancel the underlying durable operation unless the owning command explicitly requests cancellation.

The projection contract rejects `window_start > total_item_count`, `window_start + window_count > total_item_count`, or `window_count + overscan_count > total_item_count`. `stable_item_ids` contains exactly the selected window and overscan identities, with no duplicates. Empty collections and a hidden zero-sized window are valid. `projection_generation` is the request generation producing this projection: it equals `latest_request_generation` exactly when `stale_generation_disposition = not_stale`; an older generation is `rejected` or `superseded_projection_only`, and a future generation fails closed. Generation and bounds comparisons supplement JSON Schema and cannot be replaced by case-name coverage.

Inactive, hidden, off-screen, collapsed, and undocked surfaces share owner subscriptions and suppress expensive hydration, paint, animation clocks, media decode, and per-token repaint. Paint suppression never stops Server-owned work, drops canonical events, releases a lease, changes an `ObservableWork` terminal outcome, or suppresses a receipt. Returning visibility rehydrates from the current generation instead of replaying every hidden paint frame.

### Generation fencing, deduplication, and continuity

Every command, projection delta, continuation, retry, subscription, route return, and result binds `OperationId`, command/attempt identity where applicable, owner generation, topology generation, projection generation, and an idempotency or deduplication key. A stale or superseded generation is rejected with an explicit receipt and cannot mutate the current projection. Same-payload retries retain the same logical identity; a genuinely new provider or local attempt receives a new `AttemptId` and links to the parent operation.

Reconnect, process restart, operating-system sleep/wake, and external-return navigation preserve the same logical operation, command instance, durable owner, target object, return route, and continuation generation. They may create a new transport epoch or attempt but do not mint a second logical effect. Startup and return first show the compact cached shell, then reconcile owner truth; absence of a response or a lost client is never converted to cancellation or success. Replay/live overlap, projector retry, reconnect, and duplicate external-return callbacks are deduplicated before projection and Usage attribution.

`ContinuityRecord` compares `prior_identity` with current `identity`, preserves stable scope/operation/command/target/owner bindings, and allows an independently identified attempt to change without treating it as another logical effect. Transport epochs cannot regress. The received continuation generation must equal `expected_continuation_generation` or carry `stale_generation_rejected`; observed duplicate-effect and duplicate-Usage counts must both be zero. These static assertions require future restart, reconnect, sleep, external-return, replay/live-overlap, and projector-retry traces before runtime deduplication is claimed.

### Profile-first optimization and bounded startup/memory

Optimization follows a measured order: profile the user-visible path; eliminate unnecessary work, scans, copies, allocations, and duplicate representations; improve scheduling, data layout, and locality; use proven libraries and measured release/LTO/PGO choices; then consider runtime-dispatched SIMD kernels. Handwritten assembly is the last option and requires a demonstrated remaining bottleneck, maintainable portable fallback, and end-to-end benefit. Neither a microbenchmark nor a more aggressive compiler flag alone proves that startup, input-to-paint, provider receive-to-paint, or total process-tree memory improved.

Candidate measured kernels include stream delimiter scanning/framing, prefix/suffix mismatch and diff comparison, checksums/hashing, redaction, ANSI parsing, Tantivy/vector search, image work, and bitset operations. Each optimized path retains the same portable semantics, bounds, error behavior, and security rules; differential/equivalence tests and fuzzing exercise both selected and fallback paths. Runtime capability detection chooses specialization. The portable x86-64 baseline, older-hardware desktop support, native arm64, and ban on global AVX2/`target-cpu=native` requirements remain intact.

Startup is staged: show the native window; load a compact cached shell; reconcile the live Server/runtime/storage authority; hydrate the selected visible surface; then admit deferred maintenance and inactive-Project work. Startup does not wait for every Vault, provider/CLI, CEF helper, index, Chat/Goal history, backup, integration-version check, or remote host. A cached shell is visibly cached until owner reconciliation; it never fabricates readiness. Security and restore/recovery fences still apply before a protected action or mutation, but unrelated cold data is not an application-wide loading barrier.

Memory has explicit hot/warm/cold residency. Hot data is the visible message window, active edit buffers, selected Plan/Goal projections, active terminal/image state, and current interaction. Warm data is bounded IDs, offsets, headings, summaries, thumbnails, low-cost projections, and working indexes. Cold data is full histories, old tool/video/screenshot bodies, inactive indexes, old diffs, and artifacts; it is demand-loaded by reference and evictable without losing canonical data. Each class has a byte budget and owner-visible eviction/reload behavior; a row-count limit alone is insufficient.

Byte caps and pressure behavior cover async channels, provider fragments, terminal buffers, images/GPU surfaces, video/capture rings, diff/syntax caches, search/index caches, notifications, Browser artifacts, retries, undo histories, log/receipt buffers, connection pools, and process pools. Producers backpressure, coalesce where safe, spill by redacted reference, or reject/degrade explicitly before unbounded growth; security, approval, terminal outcome, and durable-write evidence are never dropped as ordinary repaint traffic. Avoid simultaneously retaining raw provider JSON, normalized events, UI copies, serialized-storage copies, and log copies of the same payload. Use borrowed/pooled buffers with explicit lifetimes, discard raw provider payloads after normalization unless an authorized bounded diagnostic capture retains them, reference blobs instead of embedding base64, deduplicate media by content address, and bound compact-ID interning and job arenas. Exact canonical event/receipt content and required provenance remain recoverable; memory optimization cannot silently delete authority evidence.

### Platform-specific host adapters

These are required adapter and measurement boundaries under the one `RuntimeResourceGovernor`; they are not separate schedulers, portable-proof substitutes, or evidence that an adapter exists. A producer may claim a native path only after capability detection and target-specific runtime evidence. An unavailable or weaker platform path remains explicit and cannot be reported as native success.

**macOS and Apple Silicon**

- First-party helpers are native arm64. macOS QoS/work classification is used instead of hard-pinning presumed performance/efficiency core IDs: interactive controls are `user-interactive` or `user-initiated`; foreground Project work is `user-initiated`; index, download, and validation work is `utility`; cleanup, checks, and backups are `background`. The governor still owns admission and reserve while macOS supplies topology-aware placement.
- Thermal pressure and Low Power Mode reduce speculative work, background fan-out, recording quality, index-merge frequency, and decorative animation while preserving active UI/control, durable writes, the active provider stream, pause/stop/approval, recovery, and rollback.
- One unified-memory budget accounts for Rust state, CEF surfaces/helpers, decoded media, renderer textures, capture rings, simulators, local tools, and readback/encoding buffers.
- FSEvents serves large repository trees without one expensive watcher per file. APFS clones are opportunistic only for same-volume snapshots or disposable test workspaces and retain normal-copy fallback.
- Browser evidence uses CEF/page-native capture. ScreenCaptureKit supplies native Puppet Master, external-app, simulator, emulator, or window capture where appropriate. Dirty-region comparison/encoding may optimize capture only with periodic full keyframes and honest dropped/degraded evidence. Accelerate, vDSP, or BNNS may back image/vector kernels only after measured proof.
- macOS 27 container-machine and Foundation Models integrations remain optional, feature-detected adapters rather than launch assumptions; adoption still requires FileSafe, receipts, networking, lifecycle, and cross-platform provider contracts.

**Windows**

- Sockets, process pipes, PTYs, and high-concurrency file operations use completion-based asynchronous I/O and do not allocate one thread per handle. The admitted packet does not freeze `IOCP` or a particular wait API as a product contract.
- Normal filesystem watching uses `ReadDirectoryChangesW`; NTFS USN data is optional acceleration for overflow, recovery, or long disconnect and always retains a normal fallback.
- Latency-critical controls use high QoS; maintenance uses EcoQoS or equivalent efficiency policy.
- Startup, input-to-paint, provider receive-to-paint, storage, Git, process launch, Browser lifecycle, queues, and workflow stages emit ETW/WPR/WPA-compatible instrumentation. Resource evidence measures the total process tree rather than the primary process alone.
- Large processor-group systems are supported and third-party pool assumptions are tested without indiscriminate affinity.
- Native and standalone Windows are complete execution hosts with WSL off. WSL is an optional selectable execution backend and cannot be a hidden prerequisite or substitute for native Windows proof.

**Linux**

- Asynchronous I/O is epoll-backed. Local change observation uses inotify with bounded reconciliation after overflow or reconnect; remote, NFS, and SMB repositories use local metadata/index caches plus bounded reconciliation and never claim local-watcher guarantees.
- CPU, memory, and I/O pressure response consumes PSI; limits and weights are cgroup-aware when available. The supported minimum libc/runtime floor is explicit rather than inferred from the build host.
- `io_uring`, NUMA, and huge-page specialization are optional and may activate only after end-to-end evidence; the portable path remains available. The admitted packet does not freeze fanotify, timerfd, signalfd, or pidfd as product requirements.
- Full desktop operation remains supported on older Xeon/Ivy Bridge-class systems. A future headless/standalone package may omit GUI assets or renderers but cannot redefine or weaken the desktop-first performance model.

The mechanism names and constraints above are sourced from the Full Thread decision register and its correction/return extracts. Static Plans, schemas, fixtures, or platform-name coverage do not prove native execution, performance, capture, filesystem, power, thermal, or recovery behavior.

### Low-resource and legacy-platform behavior

The compatibility path remains a portable x86-64 baseline and may select measured runtime-dispatched hot kernels; no global AVX2 or `target-cpu=native` requirement is permitted. Native arm64 remains native. Low-memory, battery, thermal, PSI/cgroup, network, and old-hardware profiles first cancel obsolete speculation, pause maintenance, stop prefetch/prewarm, shrink bounded caches and media rings, close idle helpers/readers, reduce background concurrency, and safely defer low-priority waves. They preserve UI/control reserve, active streams, durable commits, rollback, pause/stop, authentication safety, and owner recovery. A reduced profile cannot remove a feature, silently skip a required specialist/test, fabricate completion, or weaken Permissions, FileSafe, authentication, provenance, or public-ingress gates.

### Public ingress authentication and rate gate

Endpoint ownership remains with the Server and security owners. Shared runtime owns only the ordered admission composition for an already-declared endpoint. LAN/private access and explicit public Funnel/reverse-proxy/custom-domain exposure remain distinct; public exposure is explicit, off by default, and never an authentication boundary by itself.

`PublicIngressGateDecision` binds endpoint identity/generation, transport/request identity, exposure class, authentication decision ref, rate-policy decision ref, permission/security refs, and a decision of `admitted | authentication_required | authentication_rejected | rate_limited | blocked_policy | stale_generation`. For public traffic, authentication and rate decisions are mandatory and occur before Project/Vault/provider/plugin hydration, large body handling, Browser/CEF creation, model dispatch, expensive routing, or durable mutation. Rejected unauthenticated or rate-limited traffic receives a bounded redacted response and operational attribution only; it never becomes model Usage or an `ObservableWork` success.

### Commands, events, wiring, and GUI/reverse coverage

No new performance-only command family is introduced. Existing commands dispatch through their existing central IDs and consume the central CV-333 response. Actual durable owner operations return `CommandOutcomeRecord` plus an optional `ObservableWorkRecord` ref; a local-only route/open action or pre-dispatch refusal does not invent an operation or Full Thread identity. `cmd.environment.connect`, `cmd.environment.reconnect`, and `cmd.environment.disconnect` retain connection ownership; installation, authentication, Browser, test, Goal, and Plan controls retain their named owners. A GUI control has exactly one canonical command dispatch, one stable command instance, one same-frame acknowledgement path, one current generation selector, and one actual owner or local-disposition receipt path appropriate to its contract. The packet's conditional `thread.branch` clause (`PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/02_FINAL_DECISION_REGISTER.md` §12, "copy-on-write branching where applicable") is deferred and unadmitted: `Plans/orchestrator-subagent-integration.md` (Durable orchestration and sustainable-capacity addendum, 2026-09-26 owner adjudication) owns the reason and the exact future admission gate, `cmd.chat.branch_from_restore` is a distinct Assistant Chat restore-point application, and no `cmd.thread.branch` row, alias, or handler exists or may be added without that gate plus central registration.

These new records are receipt/projection values. They emit no new EventRecord while Event Authority is open. `event_effect_policy` remains `receipt_only_no_eventrecord_pending_event_authority`; existing admitted producer events remain governed by their existing owner registrations.

| Owner fact | Forward consumers | Reverse proof required |
|---|---|---|
| Governor decision and effective physical budget | Executor, Goal, Orchestrator, Browser, Testing, Plugins, Usage | request identity, policy/host generations, requested/effective budget, decision, reason, reevaluation, lease refs |
| Command outcome and same-frame acknowledgement | every command-driven GUI surface | control role/name, exact command ID, one dispatch, frame IDs, command instance, durable acknowledgement/result refs, rollback fixture |
| Observable work lifecycle and waits | Chat, Orchestrator, Usage, Settings, Doctor, Plugins | all closed work states, typed wait/queue reason, freshness, valid controls, owner result/receipt refs |
| Bounded virtualized projection | long lists, thread shells, Usage ledgers, Plugins inventory | stable IDs, collection/projection generations, bounded window/overscan, narrow-delta and stale-generation fixtures |
| Continuity and deduplication | reconnect/restart/sleep/external return consumers | unchanged logical operation, transport/attempt change evidence, dedupe key, stale-result rejection, no duplicate effect/Usage |
| Hidden-surface suppression | all inactive or off-screen GUI surfaces | paint/hydration/animation suppression plus proof that durable work, events, leases, receipts, and terminal outcomes continue |
| Public ingress gate | Server transport and authenticated native/web clients | public-off default, auth-before-hydration, rate-before-hydration, bounded redacted rejection, no model Usage |

ContractRef: SchemaID:pm.full_thread_runtime.contracts.v1, Invariant:HostLocalRuntimeResourceGovernor, Invariant:ObservableWorkTruth, ContractName:Plans/usage-feature.md, ContractName:Plans/Release_Supply_Chain.md

### SIR-015 - Full-Thread Admission, Command, And Work Axes

```yaml
plan_unit_id: SIR-015
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  The one RuntimeResourceGovernor and one ObservableWork vocabulary preserve separate governor-decision,
  command-outcome, and work-lifecycle axes; every logical operation is generation-fenced, deduplicated,
  restart/reconnect/sleep/external-return stable, and projected through bounded virtualized state.
gui_related: true
gui_classification_reason: Same-frame acknowledgement, wait/progress state, bounded lists, hidden-surface behavior, and continuity are user-visible.
depends_on: [SIR-004, SIR-005, SIR-006, SIR-007, SIR-011]
unblocks: [SIR-016, SIR-017, UF-097]
acceptance_criteria:
  - Governor decision, command outcome, and work lifecycle remain three independent closed axes.
  - Legacy shared-runtime admission/work spellings normalize once through the explicit compatibility map; new producers and consumers expose only the full-thread vocabulary and ambiguous rows fail closed.
  - Application and Project scope remain explicit without a fake Project; every record preserves exact Server, Host, Environment, and topology bindings, and a non-null named_plan_id resolves to a NamedPlan in the same Project or fails closed.
  - ObservableWork accepts every retained state from accepted through recovery-required, including testing-route and migrating-route, without treating a route as successful proof.
  - PMConcept7 shows ObservableWork evidence rows, GovernorDecision outcomes, and the bounded-list families (findings, history, logs, provider, receipts) as the look-and-behaviour reference; each row keeps stable identity, truthful reason/reevaluation metadata and bounded row/byte metadata. This browser-fixture-only reference proves no native or production execution.
  - Same-frame acknowledgement is durable-command acknowledgement only and rolls back truthfully on later failure.
  - Success/cancellation and failure/unknown outcomes require their corresponding terminal evidence; work rows retain title, subject, blocking scope, activity, parent/child, and typed progress provenance.
  - Determinate work progress has a real positive denominator and never exceeds it; terminal controls and queued/waiting reevaluation remain truthful.
  - Stable-ID virtualized projections reject stale generations and hidden-surface paint suppression never cancels durable work.
  - Projection bounds, stable-ID cardinality, acknowledgement frame equality, continuation generation, stable prior/current identity, and duplicate-effect/Usage counts are checked as cross-field laws.
  - Reconnect, restart, sleep, and external return preserve logical identity and deduplicate replay/projector overlap.
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, Plans/shared_runtime_contracts.schema.json, Plans/storage_value_registry.json, tests/test_pm_full_thread_contracts.py, tests/test_pm_runtime_vocabulary_migration.py, tests/test_pm_runtime_identity_scope.py, scripts/pm_full_thread_semantics.py, future native command acknowledgement, stale-generation, virtualization, continuity, and low-resource tests]
risk_class: full_thread_axis_or_identity_conflation
reasoning_tier: high
context_scope: full_thread_runtime_axes_and_continuity
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/full_thread_runtime_contracts.schema.json]
node_compile_hint: {mode: full_thread_runtime_axes_and_continuity, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/02_FINAL_DECISION_REGISTER.md
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/04_DATA_CONTRACTS_AND_STATE_MACHINES.md
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/08_ACCEPTANCE_TEST_AND_FAILURE_MATRIX.md
preserved_exact_tokens: [RuntimeResourceGovernor, ObservableWork, same-frame, testing-route, migrating-route, external-return]
negative_constraints:
  - Do not create a peer governor, scheduler, progress service, connection manager, Event Authority, or OS thread per logical activity.
  - Do not flatten admission, acknowledgement, and lifecycle into one status.
  - Do not let projection cancellation or paint suppression cancel durable owner work.
```

### SIR-016 - Public Authentication And Rate Admission Gate

```yaml
plan_unit_id: SIR-016
unit_type: security_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Explicit public ingress composes endpoint-owner authentication and rate-policy decisions before expensive
  hydration or mutation, fails closed on stale generations, and records only bounded redacted operational
  attribution for rejected traffic without becoming an endpoint, authentication, rate-policy, or Usage owner.
gui_related: false
depends_on: [SIR-002, SIR-015]
unblocks: []
acceptance_criteria:
  - Public exposure remains explicit and off by default and is never treated as an authentication boundary.
  - Authentication and rate decisions precede Project, provider, plugin, Browser, model, and durable-mutation hydration.
  - Rejection is bounded, redacted, generation-fenced, and never counted as model Usage or successful work.
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, future public unauthenticated, rate-limit, stale-endpoint, and hydration-short-circuit tests]
risk_class: public_ingress_pre_auth_hydration
reasoning_tier: high
context_scope: public_ingress_auth_rate_composition
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/full_thread_runtime_contracts.schema.json]
node_compile_hint: {mode: public_ingress_auth_rate_composition, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/02_FINAL_DECISION_REGISTER.md
negative_constraints:
  - Do not treat Funnel, reverse proxy, TLS, endpoint reachability, or public exposure as authentication.
  - Do not hydrate expensive domain state before both required gates admit public traffic.
```

### SIR-017 - Performance And Recovery Evidence Gate

```yaml
plan_unit_id: SIR-017
unit_type: acceptance
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Full-thread runtime acceptance requires measured user-visible latency, process-tree memory, wakeups,
  power/thermal behavior, queue delay, recovery, old-hardware, platform, stale-generation, low-resource,
  and 24-hour-soak evidence; static schema or wiring checks remain pre-build evidence only.
gui_related: false
depends_on: [SIR-012, SIR-015, SIR-016, SIR-018]
unblocks: []
acceptance_criteria:
  - Input acknowledgement, pause/stop acknowledgement, provider-fragment paint, idle, queue, and startup gates use P50/P95/P99, worst-case, and degraded/failure evidence.
  - Workloads cover 1, 10, 50, and 200 logical threads, many named Plans, browser/provider/tool saturation, old x86, Apple Silicon, native Windows without WSL, optional WSL, Linux/container/Kubernetes, low resources, restart, and a 24-hour soak.
  - Portable and optimized hot paths have equivalence, fuzz, boundary, and end-to-end evidence, and no unsupported runner is reported as pass.
validation_surfaces: [future full-thread benchmark matrix, process-tree resource captures, platform receipts, independent runtime audit]
risk_class: static_evidence_promoted_to_performance_proof
reasoning_tier: high
context_scope: full_thread_performance_acceptance
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, tests]
node_compile_hint: {mode: full_thread_performance_acceptance, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/07_PERFORMANCE_PLATFORM_STORAGE_BENCHMARKS.md
  - PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/08_ACCEPTANCE_TEST_AND_FAILURE_MATRIX.md
negative_constraints:
  - Do not report schema, static wiring, concept UI, or an unavailable platform lane as runtime or performance success.
```

**Versioned packet-latency calibration-input register under SIR-017 (revision 1, 2026-09-26) — calibration input, not thresholds.** The 2026-08-08 packet's six provisional latency figures are preserved here as calibration starting input for the future full-thread benchmark matrix, with the packet's own framing preserved verbatim: "All targets are implementation gates to calibrate, not claims of existing performance."

- Register identity: `packet-latency-calibration-inputs.v1`, revision 1 (2026-09-26); source `PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08/07_PERFORMANCE_PLATFORM_STORAGE_BENCHMARKS.md`, "Core latency/behavior gates".
- Input-to-visible acknowledgment: provisional P95 ≤50 ms modern, ≤75 ms legacy.
- Pause/stop acknowledgment under saturation: provisional P95 ≤100 ms modern, ≤150 ms legacy.
- Provider fragment receive-to-paint: provisional P95 ≤50 ms modern, ≤100 ms legacy.

These six values are not SIR-017 acceptance thresholds, not pass/fail gates, not performance claims, and not measured results; no schema, fixture, static check, or release admission may treat them as evidence or as a bound, and the SIR-017 criteria above intentionally freeze no number. Any future hard gate may be produced only by the owner benchmark profile: a versioned scenario/profile/toolchain set with hardware and total-process-tree evidence per `Plans/Release_Supply_Chain.md` ("benchmark scenario/profile/toolchain hashes and raw P50/P95/P99/worst/failure/soak receipts; no static substitution"), measured across the SIR-017 workload matrix above — including 1/10/50/200 logical threads and the 24-hour soak — and reported per gate family as P50/P95/P99 plus worst-case and degraded/failure evidence. Calibration may move any figure in either direction from these inputs; measured evidence plus explicit owner approval of that measured evidence is what admits a threshold, never packet inheritance.

### SIR-018 - Platform-Specific Host Adapter Boundaries

```yaml
plan_unit_id: SIR-018
unit_type: platform_requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Native macOS, Windows, and Linux hosts implement the exact capability-probed I/O, watcher, pressure,
  filesystem, capture, tracing, topology, and compatibility boundaries in the platform-specific host-adapter
  section while retaining the one RuntimeResourceGovernor, portable fallbacks, explicit degraded/unavailable
  outcomes, and target-specific evidence. Unsourced mechanism names are not promoted into product contracts.
gui_related: false
depends_on: [SIR-004, SIR-015]
unblocks: [SIR-017]
acceptance_criteria:
  - macOS preserves native arm64 and QoS classification, thermal and Low Power reduction ordering, unified-memory accounting, FSEvents, same-volume APFS clone fallback, and source-appropriate capture with periodic full-keyframe and degraded-evidence truth.
  - Windows preserves completion-based asynchronous I/O without one thread per handle, ReadDirectoryChangesW plus optional USN recovery acceleration, control QoS plus maintenance EcoQoS, ETW/WPR/WPA-compatible tracing, total process-tree accounting, large-topology testing, and complete native operation with WSL off.
  - Linux preserves epoll and inotify with bounded overflow/reconnect reconciliation, PSI/cgroup pressure response, an explicit runtime/libc floor, bounded remote/NFS/SMB reconciliation, and evidence-gated optional io_uring, NUMA, and huge-page specialization.
  - IOCP, a particular Windows wait API, fanotify, timerfd, signalfd, and pidfd are not claimed as frozen packet requirements; a later adoption requires separate owner evidence and canonical amendment.
  - Static text or schema coverage earns no native runtime, performance, capture, filesystem, power, thermal, or recovery credit.
validation_surfaces: [future macOS Apple-Silicon and Low-Power tests, future native-Windows-without-WSL tests, future Linux minimum-runtime and remote-filesystem tests, future target-specific capture and tracing receipts]
risk_class: platform_adapter_mechanism_or_evidence_overclaim
reasoning_tier: high
context_scope: full_thread_platform_host_adapters
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future native platform adapters and tests]
node_compile_hint: {mode: full_thread_platform_host_adapter_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:PKT-05/02_FINAL_DECISION_REGISTER.md:42-64
  - source_ref:packet:performance_final/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md:210-280
  - source_ref:packet:performance_final/03_RETURN_TO_PROJECT_SYNCING_AND_UPDATES_FULL_THREAD.md:193-219
preserved_exact_tokens: [native arm64, QoS, Low Power Mode, unified memory, FSEvents, APFS clones, ScreenCaptureKit, Accelerate, completion-based asynchronous I/O, ReadDirectoryChangesW, USN, EcoQoS, ETW, WPR, WPA, epoll, inotify, PSI, cgroup, io_uring, NUMA, huge-page]
negative_constraints:
  - Do not create a platform-local governor or a thread per Windows handle.
  - Do not report optional acceleration, a weaker platform substitute, or an unavailable lane as native proof.
  - Do not invent a frozen mechanism name that the admitted packet does not contain.
```

## Command Contract Closure Addendum - Connection Profiles And Installation Selection

This addendum closes only the owner-side machine contracts for six exact shared connection-profile commands and the exact installation-selection command retained by Touch Closure. It preserves the `EnvironmentConnectionSupervisor`, `IntegrationConnectionRegistry`, `InstallationResolver`, and `InstallationLifecycleManager` boundaries above and creates no parallel connection, provider, credential, installation, or authentication runtime.

The closed schema pointers are:

- connection request: `Plans/shared_integration_runtime.schema.json#/$defs/IntegrationConnectionCommandRequest`;
- connection result: `Plans/shared_integration_runtime.schema.json#/$defs/IntegrationConnectionCommandResult`;
- connection availability: `Plans/shared_integration_runtime.schema.json#/$defs/IntegrationConnectionAvailability`;
- shared permission: `Plans/shared_integration_runtime.schema.json#/$defs/SharedIntegrationPermissionDecision`;
- connection error: `Plans/shared_integration_runtime.schema.json#/$defs/IntegrationConnectionCommandError`;
- installation-selection request/result/availability/error: `Plans/shared_integration_runtime.schema.json#/$defs/InstallationSelectCommandRequest`, `#/$defs/InstallationSelectCommandResult`, `#/$defs/InstallationSelectAvailability`, and `#/$defs/InstallationSelectCommandError`.

`cmd.integration.connection.add`, `.activate`, `.update`, `.test`, `.remove`, and `.open_details` carry exact provider/variant/connection/Project/route/Home Server/Host/Environment identity, expected connection and topology generations, permission snapshot, work and return context, and one closed `ConnectionMutation`. Add is the canonical inactive-draft creation route: it accepts typed non-secret configuration and optional broker/profile references, persists the draft in `IntegrationConnectionRegistry`, and can return a protected `auth_continuation_ref` without requiring a preexisting authenticated profile. Activate is separately CAS-fenced and requires the authenticated profile ref, minimum-capability requirement, and non-destructive verification evidence before an atomic registry transition to ready or ready-with-limits. Update requires a bounded patch ref. Test requires probe-policy and capability-requirement refs, returns currentness/freshness through availability plus probe evidence, and performs no write probe. Remove requires explicit confirmation plus credential and remote-data dispositions and never silently deletes provider or Backup data. Open Details for a persisted connection is read-only, bounded, redacted, and carries no `ObservableWork` mutation.

Provider-specific values remain data behind the `connection_kind`, `provider_id`, `provider_variant`, and non-secret setup/profile refs. This contract does not create provider command namespaces or provider-specific handlers. The semantic route remains Shared Integration Runtime connection supervision plus the named provider owner; the native handler route for these exact IDs is not materialized here.

`cmd.installation.select` selects one already discovered, verified, compatible installation for the exact product, Host, and Environment under inventory, installation, and topology generations. Its request fixes `acquisition_allowed=false` and `authentication_allowed=false`. Selection is not install, verify, update, repair, rollback, acquisition, or authentication and cannot silently continue either lifecycle. Initial provider-CLI acquisition remains explicit and separate.

Availability is separately typed. The central catalog and production-intent rows now exist, but all six exact connection IDs remain `handler_unavailable` until native dispatcher/handler registration and evidence exist; installation selection follows its own current central state. Permission decisions assert `credential_material_exposed=false` and `authority_widening=false`. Effects are receipt-only with `event_effect_policy=receipt_only_no_eventrecord_pending_event_authority`; no connection or installation EventRecord family, executable handler, provider effect, or runtime proof is inferred.

GUI consumers are Settings Integrations, setup/onboarding connection rows, installation pickers, palette, and bounded detail views. Headless owner reconciliation may test current connections only under exact scopes and policy; it cannot add, update, remove, open human details, acquire software, authenticate, or select an installation for the user. Reverse coverage must resolve exact control -> command ID -> typed contracts -> central catalog row -> production wiring row -> one native owner -> receipt before enablement.

`Plans/shared_integration_runtime_fixtures.json` covers all seven command request shapes and all seven return-settling results, the persisted first-time inactive draft/auth continuation, ACT-148 through ACT-153 normalization, draft-local details navigation, and negative command/action, configuration, capability, verification, patch/probe/confirmation, successful activation/test evidence, raw-token reference, details-work, acquisition/authentication, return settlement, credential exposure, and authority widening. Static validation is contract evidence only; stale-generation, restart/reconnect, provider failure, credential broker, destructive disposition, immutable-image, native-platform, and recovery behavior remain future runtime evidence.

ContractRef: SchemaID:pm.shared_integration_runtime.command_contracts.v1, ContractName:Plans/Shared_Integration_Runtime.md#4, ContractName:Plans/Release_Supply_Chain.md

### SIR-019 - Shared Connection-Profile Command Contracts

```yaml
plan_unit_id: SIR-019
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Six exact cmd.integration.connection commands share a closed request, result, availability, permission,
  disabled-reason, and error contract with exact provider, connection, Project, route, Server, Host,
  Environment, connection-generation, and topology-generation fencing; provider-specific values remain typed
  data and owner schema closure does not register a command, handler, event, or runtime path.
gui_related: true
gui_classification_reason: Draft creation, activation, update, test, remove, and details are visible integration-profile controls.
depends_on: [SIR-005, SIR-006, SIR-010]
unblocks: []
acceptance_criteria:
  - All six exact IDs have one positive request and result fixture and share the exact schema pointers in this addendum.
  - Add persists an inactive draft and can return a protected authentication continuation without a preexisting profile; activate requires current authenticated-profile, capability-requirement, and verification-evidence refs.
  - Remove requires confirmation and explicit credential/remote-data dispositions; details has no mutation work.
  - Raw credentials, provider-specific command namespaces, undeclared handlers, and event producers are absent.
validation_surfaces: [Plans/shared_integration_runtime_fixtures.json, future central catalog/wiring and native connection fixtures]
risk_class: shared_connection_command_phantom_closure
reasoning_tier: high
context_scope: shared_connection_profile_commands
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime.schema.json]
node_compile_hint: {mode: shared_connection_profile_commands, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:IRT-001, source_ref:egolite-requirement:IRT-011, source_ref:egolite-requirement:IRT-012, source_ref:egolite-requirement:IRT-013, source_ref:egolite-requirement:IRT-014, source_ref:egolite-requirement:IRT-015, source_ref:packet:PKT-04/04_COMMAND_EVENT_WIRING_REGISTER.md:387-412]
negative_constraints:
  - Do not register or enable an exact command from owner prose or schema alone.
  - Do not copy raw credentials, silently delete provider data, or create a provider-local connection runtime.
```

### SIR-020 - Verified Installation Selection Contract

```yaml
plan_unit_id: SIR-020
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  cmd.installation.select binds one already discovered, verified, compatible installation to the exact product,
  Host, Environment, inventory generation, installation generation, topology generation, provenance, and
  compatibility proof while explicitly forbidding acquisition and authentication.
gui_related: true
gui_classification_reason: Installation selection is a visible setup and provider-row choice.
depends_on: [SIR-003, SIR-004]
unblocks: []
acceptance_criteria:
  - The request fixes acquisition_allowed=false and authentication_allowed=false.
  - Successful selection returns non-null activation proof, the exact continuation, and a caller return settlement.
  - Ambiguous, unverified, incompatible, stale, wrong-topology, or policy-denied candidates fail closed with typed availability/error state.
  - Selection has no undeclared alias, native handler, EventRecord producer, or runtime-success claim.
validation_surfaces: [Plans/shared_integration_runtime_fixtures.json, future inventory-generation, topology, immutable-image, activation, and recovery fixtures]
risk_class: installation_selection_acquisition_or_auth_conflation
reasoning_tier: high
context_scope: verified_installation_selection
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime.schema.json]
node_compile_hint: {mode: verified_installation_selection, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:IRT-003, source_ref:egolite-requirement:IRT-005, source_ref:egolite-requirement:IRT-006, source_ref:egolite-requirement:IRT-007, source_ref:egolite-requirement:IRT-008, source_ref:egolite-requirement:IRT-009, source_ref:egolite-requirement:IRT-010, source_ref:egolite-requirement:IRT-013, source_ref:packet:PKT-04/04_COMMAND_EVENT_WIRING_REGISTER.md:361-376]
negative_constraints:
  - Do not acquire, verify, update, repair, rollback, or authenticate as a side effect of selection.
  - Do not infer native activation success from static contract validation.
```

## Retained PKT-04 Candidate Inventory (Deferred, Non-Emitting, Non-Canonical)

Every name below is retained exactly as packet inventory with `canonical=false`, `registered=false`, `emits_eventrecord=false`, `disposition=deferred_non_emitting_event_candidate`, and reason `event_authority_and_native_producer_contract_absent`. Retention does not add an EventRecord family, registry entry, producer, handler, or runtime proof.

- Installation: `installation.discovered`, `installation.selected`, `installation.ownership_proven`, `installation.ambiguous`, `installation.install_requested`, `installation.download_started`, `installation.staged`, `installation.verified`, `installation.activated`, `installation.update_available`, `installation.update_deferred`, `installation.update_started`, `installation.update_completed`, `installation.repair_started`, `installation.repair_completed`, `installation.rollback_started`, `installation.rollback_completed`, `installation.recovery_required`, `installation.external_change_detected`.
- Connection: `integration.connection.added`, `integration.connection.tested`, `integration.connection.updated`, `integration.connection.removed`, `integration.connection.degraded`.
- Capability: `capability.requirement.detected`, `capability.provisioning_started`, `capability.ready`, `capability.blocked`, `capability.continuation_rejected`.

Adjacent installation command candidates are also retained without admission:

| Exact candidate | Disposition | Reason |
|---|---|---|
| `cmd.installation.install` | `existing_canonical_outside_select_contract` | Existing lifecycle command; not redefined by installation-select closure. |
| `cmd.installation.update` | `existing_canonical_outside_select_contract` | Existing lifecycle command; not redefined by installation-select closure. |
| `cmd.installation.repair` | `existing_canonical_outside_select_contract` | Existing lifecycle command; not redefined by installation-select closure. |
| `cmd.installation.rollback` | `existing_canonical_outside_select_contract` | Existing lifecycle command; not redefined by installation-select closure. |
| `cmd.installation.verify` | `existing_canonical_outside_select_contract` | Existing lifecycle command; not redefined by installation-select closure. |
| `cmd.installation.rescan` | `deferred_noncanonical_candidate` | Owner contract, central registration, native route, and runtime evidence are absent. |
| `cmd.installation.check_updates` | `deferred_noncanonical_candidate` | Owner contract, central registration, native route, and runtime evidence are absent. |
| `cmd.installation.remove` | `deferred_noncanonical_candidate` | Destructive ownership/data-disposition contract and native route are absent. |
| `cmd.installation.open_logs` | `deferred_noncanonical_candidate` | Bounded redacted projection contract and native route are absent. |
| `cmd.installation.update_policy.set` | `deferred_noncanonical_candidate` | Section 4.7 specifies preference behavior; exact command registration, request/result binding, permission/persistence implementation, and native route remain absent. |
| `cmd.installation.attach_external` | `deferred_noncanonical_candidate` | External ownership/provenance binding contract and native route are absent. |
| `cmd.installation.detach_external` | `deferred_noncanonical_candidate` | External ownership/data-disposition contract and native route are absent. |
| `cmd.installation.open_details` | `deferred_noncanonical_candidate` | Bounded redacted projection contract and native route are absent. |

For the six closed commands, every result now settles the initiating return context. A successful connection test must return non-null probe evidence, and a successful selected installation must return non-null activation proof while echoing its continuation and caller settlement. These are static result obligations; no provider probe, focus restoration, installation activation, or continuation execution is claimed.

### SIR-021 - Installation Ownership Maintenance Coalescing Persistence And Credential Attachments

```yaml
plan_unit_id: SIR-021
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Installed-tool maintenance offers separate manual check/check-and-install actions, automatic check-only or
  check-and-install policy, disabled background checks, and independent routine update notifications. Externally and
  package-manager managed installations initially default to check-and-notify; Puppet Master may mutate them only
  under a current explicit ownership-compatible action or delegation. Internal authority is not the user-facing update mode. Identical provisioning or update requests across
  Projects and Clients coalesce at the logical installation-operation layer only when every effect, target, artifact,
  authority, and policy fingerprint matches; one attempt fans out separately current results without sharing caller
  authority, and conflicting requests never coalesce. The PM Tool Store and isolated profiles use explicit durable
  roots that survive image and pod replacement and require reconciliation before readiness. Shared Runtime consumes
  rather than redefines the common AuthenticationProfile and CredentialAttachment contract, carrying broker refs only
  and enforcing exact provider, Host, Environment, repository, operation/capability, expiry, revocation, and
  owner-generation attenuation.
gui_related: true
gui_classification_reason: Ownership, check/update state, shared work, persistence, and credential attachment health are visible setup state.
depends_on: [SIR-003, SIR-004, SIR-006, SIR-007, SIR-011, SIR-020, MA-045]
unblocks: [SCS-007]
acceptance_criteria:
  - IRT-008 makes external and package-manager ownership check-and-notify by default; automatic PM maintenance, Auto/On, demand, successful discovery, and baseline presence cannot mutate without a current explicit action or reviewed delegation.
  - IRT-008 positive fixtures separate PM-managed automatic maintenance, external notification, one-operation consent, and delegated maintenance; negatives reject automatic download/package-manager/configuration/activation/removal and unknown-owner mutation.
  - IRT-008 uses installation_update_preferences for disabled, check_only, or check_and_install background policy and an independent notify or do_not_notify preference; manual check/check-and-install never edits those saved choices.
  - IRT-008 authorizes a manual update with current one-operation consent without durable delegation, and a reviewed automatic update with a current PM-managed policy or exact durable delegation without one-operation consent; no-grant checks and muted notifications remain representable.
  - IRT-008 rejects automatic-install effectiveness without current PM-managed policy or delegation, mismatched authority branches, and a preference that re-enables disabled checks or suppresses required approval/failure/security feedback. Grant revocation removes effects without overriding disabled checks or routine-notification suppression.
  - IRT-009 coalesces one identical provisioning/update attempt across Projects/Clients only when operation kind, desired effect, product/package/version/channel, source/provenance/artifact, exact Host/Environment, ownership/delegation generation, and policy generation match.
  - IRT-009 preserves per-waiter permission, approval, continuation, cancellation, currentness, and result; negatives vary each fingerprint/authority dimension, cancel one of two waiters, and submit conflicting install/update/remove states to prove no authority or cancellation fanout.
  - IRT-010 keeps Tool Store and isolated-profile roots on declared durable volumes across image and pod replacement, with product/profile isolation and restart/reconciliation receipts before readiness.
  - IRT-010 positive fixtures replace an image and a pod while retaining verified tool/profile generations; negatives cover missing/wrong/stale mount, corrupt or partial root, cross-profile home reuse, silent reacquisition, and raw secret material.
  - IRT-011 consumes the common AuthenticationProfile/CredentialAttachment contract and attaches only non-secret refs under exact provider/Host/Environment/repository/operation-capability scopes, expiry, revocation, owner generation, and broker enforcement.
  - IRT-011 negatives reject raw secret fields, expired/revoked/stale refs, provider/profile mismatch, Host/Environment/repository mismatch, operation/capability widening, and treating profile attachment as authentication/readiness proof.
  - Static schema/fixture success does not prove package-manager behavior, acquisition, update, persistence across replacement, broker isolation, or runtime recovery.
validation_surfaces: [Plans/egolite_retained_requirement_contracts.schema.json, Plans/egolite_retained_requirement_contract_fixtures.json, Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, tests/test_pm_installation_update_preferences.py, focused Egolite remediation validator, future ownership-maintenance positive/negative fixtures, future multi-Project/multi-Client coalescing matrix, future image/pod replacement recovery matrix, future broker attenuation and secret-isolation tests]
risk_class: installation_ownership_mutation_or_persistence_secret_failure
reasoning_tier: high
context_scope: integration_installation_and_credential_closure
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Multi-Account_Connection_Spec.md, future InstallationLifecycleManager and CapabilityProvisioner, future credential-attachment enforcement]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:IRT-008, source_ref:egolite-requirement:IRT-009, source_ref:egolite-requirement:IRT-010, source_ref:egolite-requirement:IRT-011, source_ref:chat:user-update-options-correction-2026-09-09]
preserved_exact_tokens: [check-and-notify, coalesce identical provisioning/update operations, Tool Store, isolated profiles, image replacement, pod replacement, AuthenticationProfile, CredentialAttachment]
negative_constraints:
  - Do not mutate an externally managed installation under a PM-managed policy; a reviewed, exact durable delegation is required for its automatic updates.
  - Do not substitute ownership/consent categories for ordinary user-facing update choices, conflate manual actions with saved automatic policy, or reset disabled checks and routine-notification preferences when authority is revoked.
  - Do not use StreamCoalescer, equal display text, or partial fingerprints as installation-operation deduplication authority.
  - Do not claim readiness after image/pod replacement until exact durable-root reconciliation succeeds.
  - Do not re-own AuthenticationProfile lifecycle, provider authentication policy, or credential custody.
  - Do not persist raw credential material in Tool Store, profiles, attachments, records, or receipts.
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#4.7, ContractName:Plans/Shared_Integration_Runtime.md#4.8, ContractName:Plans/Shared_Integration_Runtime.md#4.9, ContractName:Plans/Shared_Integration_Runtime.md#4.10, ContractName:Plans/Multi-Account_Connection_Spec.md

### SIR-023 - Human Step Projection Consumption

```yaml
plan_unit_id: SIR-023
unit_type: consumer_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  ObservableWork consumes the owner-authored HumanStepProjection without re-owning Browser or test semantics. It
  preserves stable step identity/revision, bounded user_step_label/detail, requested/effective state, freshness,
  owner receipt refs, and terminal disposition so Chat, Testing, Watch, and timeline projections reconcile the same
  step. Labels remain secret/path/raw-ID/code-free and grant no authority.
gui_related: true
depends_on: [SIR-007, SIR-015, SMPFS-154]
unblocks: []
acceptance_criteria:
  - All five projections retain one stable step identity and revision rather than copying unrelated prose.
  - Stale or missing owner evidence is visible and cannot become a completed step.
  - Client focus, attachment, disconnect, or projection suppression does not cancel server-owned work.
  - Static fixtures do not prove producer emission or consumer rendering.
validation_surfaces: [Plans/egolite_retained_requirement_contracts.schema.json, Plans/egolite_retained_requirement_contract_fixtures.json, focused Egolite remediation validator]
risk_class: human_step_projection_divergence
reasoning_tier: high
context_scope: observable_human_step_projection
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future ObservableWork projector]
node_compile_hint: {mode: shared_runtime_consumer_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:egolite-requirement:HBU-013]
negative_constraints: [Do not re-own Browser or test outcomes., Do not use human copy as payload or authority.]
```

## Server/WAN exact-command owner closure addendum

This addendum supersedes the retained-candidate disposition table above for the exact 91 packet rows enumerated here. It closes the Shared Integration Runtime owner side only: 44 exact commands, 14 typed local UI actions, and 33 packet aliases. Central registration, shared wiring, Touch Closure, PM7/native GUI wiring, and executable native handlers remain separate owner work and are not implied by these static contracts.

`Plans/shared_integration_runtime_expansion_contracts.schema.json` is the single DRY typed source for the four semantic command families. Each family has one request, result, error, availability, and permission-decision contract. `Plans/shared_integration_runtime_expansion_fixtures.json` preserves the packet source line, intended semantics, exact owner component, sole handler, and complete GUI-consumer set for every row. Every new command starts as `handler_unavailable` with no native-handler evidence. Results settle the initiating return context exactly; asynchronous work uses `ObservableWork`; restart reconciliation and current generation are mandatory before success; raw secret material, authority widening, stale-success, conflicting-generation success, duplicate handlers, and inferred runtime success are forbidden. Receipts and projections are the only admitted evidence until Event Authority separately admits an exact domain-event family.

### Exact 44-command inventory

| Exact command | Sole handler target | Intended GUI consumers |
|---|---|---|
| `cmd.credential_attachment.revoke` | `handlers::credential_broker::attachment_revoke` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_attachment.revoke_active` | `handlers::credential_broker::attachment_revoke_active` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_attachment.test` | `handlers::credential_broker::attachment_test` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_attachment.transfer.apply` | `handlers::credential_broker::attachment_transfer_apply` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_attachment.transfer.preview` | `handlers::credential_broker::attachment_transfer_preview` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_source.add` | `handlers::credential_broker::source_add` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_source.remove` | `handlers::credential_broker::source_remove` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_source.test` | `handlers::credential_broker::source_test` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.execution_environment.attach` | `handlers::execution_topology::environment_attach` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.discover` | `handlers::execution_topology::environment_discover` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.provision` | `handlers::execution_topology::environment_provision` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.remove` | `handlers::execution_topology::environment_remove` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.repair` | `handlers::execution_topology::environment_repair` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.resource_policy.apply` | `handlers::execution_topology::environment_resource_policy_apply` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.resource_policy.preview` | `handlers::execution_topology::environment_resource_policy_preview` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.restart` | `handlers::execution_topology::environment_restart` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.rollback` | `handlers::execution_topology::environment_rollback` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.select` | `handlers::execution_topology::environment_select` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.start` | `handlers::execution_topology::environment_start` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.stop` | `handlers::execution_topology::environment_stop` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.update` | `handlers::execution_topology::environment_update` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.verify` | `handlers::execution_topology::environment_verify` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.capabilities.refresh` | `handlers::execution_topology::host_capabilities_refresh` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.disable` | `handlers::execution_topology::host_disable` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.drain` | `handlers::execution_topology::host_drain` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.enable` | `handlers::execution_topology::host_enable` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.register` | `handlers::execution_topology::host_register` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.remove` | `handlers::execution_topology::host_remove` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.set_default` | `handlers::execution_topology::host_set_default` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.test` | `handlers::execution_topology::host_test` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.installation.attach_external` | `handlers::installation::attach_external` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.installation.detach_external` | `handlers::installation::detach_external` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.installation.remove` | `handlers::installation::remove` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.project.execution_host.select` | `handlers::execution_topology::execution_host_select` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.execution_policy.set` | `handlers::execution_topology::execution_policy_set` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.home_server.set` | `handlers::execution_topology::home_server_set` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.source_location.add` | `handlers::execution_topology::source_location_add` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.source_location.remove` | `handlers::execution_topology::source_location_remove` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.source_location.set_primary` | `handlers::execution_topology::source_location_set_primary` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.source_location.test` | `handlers::execution_topology::source_location_test` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.project.source_location.update` | `handlers::execution_topology::source_location_update` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.provider_binding.copy` | `handlers::credential_broker::binding_copy` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.provider_binding.resolve_on_destination` | `handlers::credential_broker::binding_resolve_on_destination` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.tool_package.approve_license` | `handlers::installation::package_approve_license` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |

### Typed local UI actions

These packet command-shaped tokens are not domain commands. The `ui.*` identity is the typed owner-local action; it has current projection/focus/accessibility/return state, no semantic-domain handler, no command registration, and no domain-event emission.

| Packet token | Typed local action | Intended GUI consumers |
|---|---|---|
| `cmd.auth_session.close_secure_browser` | `ui.auth_session.close_secure_browser` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.copy_device_code` | `ui.auth_session.copy_device_code` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.open_details` | `ui.auth_session.open_details` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.credential_attachment.open_consumers` | `ui.credential_attachment.open_consumers` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_attachment.open_details` | `ui.credential_attachment.open_details` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.credential_source.open_details` | `ui.credential_source.open_details` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.execution_environment.open_details` | `ui.execution_environment.open_details` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_environment.open_logs` | `ui.execution_environment.open_logs` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.execution_host.open_details` | `ui.execution_host.open_details` | Settings > Hosting & Files; Server/Execution manager; Add Project; Goal handoff; Doctor; palette/API |
| `cmd.installation.open_details` | `ui.installation.open_details` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.installation.open_logs` | `ui.installation.open_logs` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.project.source_location.open_details` | `ui.project.source_location.open_details` | Settings > Hosting & Files; Projects hosting/source manager; Product Onboarding; Doctor |
| `cmd.tool_package.open_provenance` | `ui.tool_package.open_provenance` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.tool_package.review_license` | `ui.tool_package.review_license` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |

### Pre-policy alias normalization

The 33 packet aliases normalize to their exact target before availability, permission, policy, or dispatch. The source spelling is never registered, has no peer handler or peer availability, and may be preserved only as compatibility/source receipt identity.

| Packet alias | Exact canonical target | Intended GUI consumers |
|---|---|---|
| `cmd.auth_session.cancel` | `cmd.authentication.cancel` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.open_official_page` | `cmd.auth_profile.open_official_page` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.open_secure_browser` | `cmd.authentication.start` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.open_secure_cli` | `cmd.authentication.start` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.resume_callback` | `cmd.authentication.resume` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.retry` | `cmd.authentication.resume` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.start` | `cmd.authentication.start` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.submit_redirect` | `cmd.authentication.resume` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.auth_session.submit_returned_code` | `cmd.authentication.resume` | authentication handoff surface; Product Onboarding owner handoff; Settings > Integrations; Doctor remediation |
| `cmd.cluster_connection.add` | `cmd.integration.connection.add` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.disable` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.edit` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.open_details` | `cmd.integration.connection.open_details` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.refresh_capabilities` | `cmd.integration.connection.test` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.remove` | `cmd.integration.connection.remove` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.select` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.cluster_connection.test` | `cmd.integration.connection.test` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.git_credential_binding.test` | `cmd.integration.connection.test` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.installation.rescan` | `cmd.tool.discover` | K3 Toolchain/Integrations managers; Product Onboarding owner setup; Doctor remediation; palette/API |
| `cmd.registry_connection.add` | `cmd.integration.connection.add` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.registry_connection.edit` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.registry_connection.open_details` | `cmd.integration.connection.open_details` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.registry_connection.remove` | `cmd.integration.connection.remove` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.registry_connection.test` | `cmd.integration.connection.test` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.registry_credential_binding.test` | `cmd.integration.connection.test` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |
| `cmd.runtime_connection.add` | `cmd.integration.connection.add` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.disable` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.edit` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.open_details` | `cmd.integration.connection.open_details` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.remove` | `cmd.integration.connection.remove` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.select` | `cmd.integration.connection.update` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.runtime_connection.test` | `cmd.integration.connection.test` | Settings > Integrations; Product Onboarding owner setup; Doctor; palette/API |
| `cmd.ssh_credential_binding.test` | `cmd.integration.connection.test` | Settings > Integrations/Credentials; Project copy/move readiness; Doctor remediation; connection managers |

### SIR-024 - Credential Attachment And Provider Binding Commands

```yaml
plan_unit_id: SIR-024
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  CredentialBroker owns the ten exact credential-attachment, credential-source, and provider-binding operations in
  the 44-command inventory. Requests carry references only, exact owner/topology generations, idempotency,
  permission and return context; results report requested/effective state, currentness, receipt refs, and exact return.
gui_related: true
depends_on: [SIR-003, SIR-006, SIR-019, SIR-021]
unblocks: []
acceptance_criteria:
  - All ten commands use IntegrationCredential request/result/error/availability/permission contracts and the sole handlers listed above.
  - Transfer never copies secret bytes; it uses compatible references or a separately encrypted user-controlled recovery-envelope reference.
  - Attachment test remains distinct from connection reachability, and revoke-active never deletes the attachment definition.
  - Every command remains handler_unavailable until its exact native handler has evidence.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, focused SIR expansion validator]
risk_class: credential_scope_or_secret_material_leak
reasoning_tier: high
context_scope: integration_credential_commands
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future AuthenticationBroker and CredentialBroker]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [server-command-gap-adjudication rows 33-41 and 134-135]
negative_constraints: [No raw secret bytes., No connection-test substitution., No implicit authority widening.]
```

### SIR-025 - Execution Host And Environment Commands

```yaml
plan_unit_id: SIR-025
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  ExecutionTopologyRegistry owns the 22 exact Host and Environment operations in the inventory, preserves immutable
  identity and generation fences, routes resource policy through RuntimeResourceGovernor, and reconciles restart,
  rollback, drain, removal, and active-work races before reporting effective state.
gui_related: true
depends_on: [SIR-004, SIR-005, SIR-007, SIR-015, SIR-017]
unblocks: []
acceptance_criteria:
  - All 22 commands use ExecutionTopology request/result/error/availability/permission contracts and the sole handlers listed above.
  - Success cannot survive stale owner, topology, or operation generations; restart success requires reconciliation evidence.
  - Remove, stop, drain, rollback, and default selection return explicit active-work and data dispositions.
  - Every command remains handler_unavailable until its exact native handler has evidence.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, focused SIR expansion validator]
risk_class: topology_identity_race_or_unsettled_work
reasoning_tier: high
context_scope: execution_topology_commands
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future ExecutionTopologyRegistry]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [server-command-gap-adjudication rows 51-75]
negative_constraints: [No inferred success., No implicit Project Home Server change., No hidden work cancellation.]
```

### SIR-026 - Project Host And Source Location Commands

```yaml
plan_unit_id: SIR-026
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: |-
  ProjectHostBinding and SourceLocationRegistry own the eight exact Project topology operations in the inventory. Home Server, execution Host, execution policy, and Source Location are separate typed bindings; changing one does not silently change routes, move a Project, delete external source payloads, or select another binding. Repointing a Project after its folder was moved outside Puppet Master uses cmd.project.source_location.test then cmd.project.source_location.update with verified stable identity; it moves no content. Moving content uses PSB-005 cmd.project.move.preflight and cmd.project.move.start with verified copy/cutover/rollback; app chat transfer consumes PSB-007. Read-only repository inspection consumes this topology and stays with Source Control, never the topology owner.

  SIR-056 owns the one placement policy consumed by cmd.project.execution_policy.set, cmd.project.execution_host.select and cmd.execution_host.*. ExecutionTopologyRegistry and ProjectHostBinding keep the sole policy/default/allowed-set state, including the saved allowed-Computer choice at the same policy revision as its actual allowed IDs; Settings is a reviewed editing surface, not a second store or scheduler. A policy or pin mutation uses expected policy/topology generations and actor precedence; a stale pin/dispatch race refuses or reevaluates before effects. Existing native-handler evidence gates still apply.

  cmd.project.execution_policy.set requires project_policy in the active_project_policy save shape, including allowed_computers_policy and the actual allowed IDs. ProjectHostBinding verifies that its project_id matches the exact Project bound by target_refs.project_topology_ref and that expected_owner_generation (the Project policy generation for this command) and expected_topology_generation match the current binding. Apply actor and membership checks and recheck both generations at commit. A missing or unknown choice returns invalid_request, a different Project returns identity_mismatch, and stale generations return stale_generation, each before any policy effect. On successful settlement, requested_state refers to the exact reviewed policy and effective_state refers to its committed revision for the same Project. Readback at that revision returns the saved choice and allowed IDs together.
gui_related: true
depends_on: [SIR-004, SIR-015, SIR-025]
unblocks: []
acceptance_criteria:
- All eight commands use ProjectTopology request/result/error/availability/permission contracts and the sole handlers listed above.
- The policy save settles and reads back both choices with identical starting IDs. A later verified Computer joins only all_my_computers. Missing or unknown choices, a target mismatch and stale policy or topology generations are refused.
- Add/update/remove/set-primary/test settle exact Project and Source Location identities under current generations.
- Removing a binding never implies deletion of the external source payload.
- Every command remains handler_unavailable until its exact native handler has evidence.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, focused SIR expansion validator]
risk_class: project_topology_binding_or_external_data_loss
reasoning_tier: high
context_scope: project_topology_commands
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future ProjectHostBinding and SourceLocationRegistry]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- "share/puppet-master/2026-11-09-settings-feedback/BRIEF-plans-where-work-runs.md; Jared 2026-11-09"
- "server-command-gap-adjudication rows 106-108 and 122-127"
- "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
- "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
- "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints: [No implicit Project Move., No implicit route change., No external payload deletion.]
```

### SIR-027 - Installation Ownership Extension Commands

```yaml
plan_unit_id: SIR-027
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  InstallationLifecycleManager owns attach-external, detach-external, remove, and tool-package license approval as
  distinct exact commands. External provenance and external data remain externally owned; destructive disposition,
  active dependencies, reviewed package/version/license identity, and exact return are explicit.
gui_related: true
depends_on: [SIR-010, SIR-020, SIR-021]
unblocks: []
acceptance_criteria:
  - All four commands use InstallationOwnership request/result/error/availability/permission contracts and the sole handlers listed above.
  - Detach does not delete external data, and remove requires explicit ownership/dependency/data disposition.
  - License approval is valid only for the exact reviewed package, version, provenance, and terms generation.
  - Every command remains handler_unavailable until its exact native handler has evidence.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, focused SIR expansion validator]
risk_class: installation_ownership_or_license_mismatch
reasoning_tier: high
context_scope: installation_ownership_commands
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future InstallationLifecycleManager]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [server-command-gap-adjudication rows 84-88 and 154]
negative_constraints: [No silent external mutation., No implicit external data deletion., No stale license approval.]
```

### SIR-028 - Local Action And Compatibility Normalization Boundary

```yaml
plan_unit_id: SIR-028
unit_type: boundary_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Fourteen presentation and projection behaviors remain typed owner-local UI actions, while 33 packet spellings are
  compatibility inputs that normalize to exact canonical commands before permission and dispatch. Neither group
  creates a peer semantic command, handler, availability owner, or domain event.
gui_related: true
depends_on: [SIR-006, SIR-019, SIR-020, SIR-024, SIR-025, SIR-026, SIR-027]
unblocks: []
acceptance_criteria:
  - Every local action preserves current projection, accessibility description, focus, and exact return settlement without command registration.
  - Protected-auth local actions remain human-only and never expose protected browser content to agents or adapters.
  - Every alias normalizes before availability, permission, policy, and handler dispatch and inherits only its exact target's behavior.
  - Fixtures cover all 47 rows and reject local peer handlers, local domain events, source registration, late normalization, and wrong targets.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, focused SIR expansion validator]
risk_class: duplicate_command_owner_or_protected_ui_boundary_bypass
reasoning_tier: high
context_scope: sir_local_action_and_alias_normalization
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, future owner-local UI controllers, future compatibility normalizer]
node_compile_hint: {mode: shared_runtime_static_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [server-command-gap-adjudication SIR-owned typed_local_ui_action and approved_alias_to_exact rows]
negative_constraints: [No source alias registration., No peer handler., No local domain event., No protected content inspection.]
```

## Shared Connection Central-Route Binding Addendum - 2026-09-01

The central command/wiring closure assigns the six exact shared connection commands to one future `SharedConnectionProfileSupervisor` route each: `cmd.integration.connection.add` -> `handlers::integration_connection::add`, `.activate` -> `handlers::integration_connection::activate`, `.update` -> `handlers::integration_connection::update`, `.test` -> `handlers::integration_connection::test`, `.remove` -> `handlers::integration_connection::remove`, and `.open_details` -> `handlers::integration_connection::open_details`. Each consumes the existing `IntegrationConnectionCommandRequest|IntegrationConnectionCommandResult|IntegrationConnectionCommandError|IntegrationConnectionAvailability|SharedIntegrationPermissionDecision` family from `Plans/shared_integration_runtime.schema.json`. Provider-specific values remain typed data and no provider-specific peer handler is created. These are planned targets only; all six remain `handler_unavailable`, receipt-only/no-new-EventRecord, and unsupported by native execution evidence.

### SIR-029 - Shared Connection Sole Future Handlers

```yaml
plan_unit_id: SIR-029
unit_type: command_binding
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: The six exact cmd.integration.connection commands each have one planned SharedConnectionProfileSupervisor handler target over the existing owner-DRY connection command family; provider-specific values remain typed data and static binding creates no native implementation.
gui_related: true
gui_classification_reason: Settings Integrations, Product Onboarding owner setup, Doctor, connection managers, detail views, and palette/API consumers expose these commands and their exact disabled reasons.
depends_on: [SIR-019, SIR-024, SIR-025, SIR-026]
unblocks: []
acceptance_criteria:
  - Central catalog and production-intent wiring use exactly handlers::integration_connection::add, activate, update, test, remove, and open_details with the existing request/result schema pointers.
  - Draft-create/add, activate, update, test, remove, and details retain their distinct closed mutations, permissions, generation fences, receipt/ObservableWork rules, and exact return settlement.
  - Missing executable Rust and provider-owner evidence keeps every command handler_unavailable and emits no unregistered EventRecord.
validation_surfaces: [Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/Wiring_Matrix.production.json, Plans/touch_closure.json]
risk_class: shared_connection_route_split_or_phantom_handler
reasoning_tier: high
context_scope: shared_connection_central_binding
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: command_binding_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:packet:PKT-04/04_COMMAND_EVENT_WIRING_REGISTER.md:387-391, source_ref:server-command-gap-adjudication:rows-23-30, source_ref:server-command-gap-adjudication:row-76, source_ref:server-command-gap-adjudication:rows-136-141, source_ref:server-command-gap-adjudication:rows-143-149, source_ref:server-command-gap-adjudication:row-153, source_report:scratchpad/pm-integration-20260831/authority-repairs/server-gap-adjudication/production-wiring-manifest/production-wiring-exact-map.json#repair_targets:cmd.integration.connection.*]
negative_constraints:
  - Do not create provider-specific peer common commands or handlers.
  - Do not treat planned handler paths as native, provider, network, authentication, or runtime proof.
```

## Central Sole Future Handler Binding Addendum - 2026-09-01

This owner adjudicates exactly 1 previously unbound primary command. The table is the sole future-route authority; it does not prove a dispatcher, executable handler, durable effect, provider capability, native Slint surface, security result, or runtime certification. Every command remains `handler_unavailable` until source-hashed native evidence closes its typed availability, permission, receipt/ObservableWork, failure, currentness, idempotency, restart, race, accessibility, and reverse-GUI obligations.

| Command | Sole future handler | Request -> result | Error / permission |
|---|---|---|---|
| `cmd.installation.select` | `handlers::installation::select` | `Plans/shared_integration_runtime.schema.json#/$defs/InstallationSelectCommandRequest` -> `Plans/shared_integration_runtime.schema.json#/$defs/InstallationSelectCommandResult` | `Plans/shared_integration_runtime.schema.json#/$defs/InstallationSelectCommandError` / `Plans/shared_integration_runtime.schema.json#/$defs/SharedIntegrationPermissionDecision` |

The central closure emits no new EventRecord type. `expected_event_types=[]` is mandatory until Event Authority registers an owner event and payload. Owner-typed result/receipt/projection records remain required, and asynchronous work must correlate through the owner ObservableWork contract where applicable. Protected authentication, secret bytes, browser content, provider credentials, filesystem authority, trust, readiness, success, and completion are never inferred from dispatch acceptance.

Exact command set: `cmd.installation.select`.

Exact sole future handler set: `handlers::installation::select`.

### SIR-030 - Central Sole Future Handler Bindings

```yaml
plan_unit_id: SIR-030
unit_type: command_binding
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Shared Integration Runtime owns exactly 1 additional central command route. Each command maps to the sole future handler shown in this addendum, consumes the existing owner-DRY request/result/error/availability/permission family, starts handler_unavailable, and earns no native implementation credit from a target string or production-intent row.
gui_related: true
gui_classification_reason: Settings, Onboarding/Doctor, owner workspaces, palette/API, and other named consumers expose some or all of these 1 command and their exact disabled reasons.
depends_on: [SIR-020, SIR-029]
unblocks: []
acceptance_criteria:
- Every exact command ID in this 1-command set maps one-to-one to the table's sole future handler target and no competing handler path exists.
- Every request, result, error, availability, permission, disabled-reason, receipt, ObservableWork, return-route, persistence, migration, and negative-security obligation remains owner-DRY.
- Every central production-intent row starts handler_unavailable, expected_event_types is empty, and static wiring is never represented as native implementation evidence.
- Commands System, UI Command Catalog, production wiring, Touch Closure, and every intended GUI consumer preserve exact reverse coverage without synthetic controls.
- Static schema, fixture, command/handler/GUI/reverse-wiring, accessibility, restart/race/currentness, and no-unregistered-event gates pass.
validation_surfaces:
- python3 scripts/pm-touch-closure-verify.py --json
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-new-contracts-verify.py
risk_class: command_route_authority_and_runtime_claim_boundary
reasoning_tier: high
context_scope: canonical_owner_command_binding
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/Commands_System.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.production.json
- Plans/touch_closure.json
node_compile_hint:
  mode: owner_adjudicated_future_handler_bindings
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/touch_closure.json
- Plans/Wiring_Matrix.production.json
- user-approved Parallel Canon, Settings, and PMConcept7 Integration Plan
negative_constraints:
- Do not claim a native handler, runtime dispatch, durable effect, registered event, security result, readiness, or certification from this Plans-only binding.
- Do not duplicate owner schemas, state machines, repair logic, credentials, or provider operations in Settings, Onboarding, Doctor, or PMConcept7.
- Do not expose protected-auth content, secret bytes, private browser state, or provider credentials to agents, adapters, logs, receipts, capture, or ordinary GUI projections.
compile_disposition: extend_existing_owner
```

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.production.json, ContractName:Plans/touch_closure.json

## Expansion Compatibility Materialization Addendum - 2026-09-01

### SIR-031 - DRY Expansion Compatibility And Local-Action Materialization

```yaml
plan_unit_id: SIR-031
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  shared_integration_runtime_expansion_contracts.schema.json remains the single
  DRY state-machine source for the server-gap expansion. Its fixtures close 44
  canonical command records, 14 typed local UI-action records, 44 disabled-reason
  records, and the pre-dispatch compatibility normalizations the sidecar carries,
  whose count scripts/pm-new-contracts-verify.py reports as its expansion alias
  record count rather than canon freezing a literal. Existing owner schemas
  expose 40 command compatibility records and all 14 local-action aliases through
  narrow external $ref composition; they do not copy the shared state machines or
  transfer domain ownership to Shared Integration Runtime. Local actions are
  deterministic, presentation-only, non-domain, non-persistent, and authority-free.
  Protected-auth actions additionally remain human-only, non-recordable,
  non-inspectable, unavailable to agents and adapters, and incapable of exposing
  protected content. Remote-Link test normalizes under RAS-013 before validation.
gui_related: true
gui_classification_reason: The materialized aliases provide typed requests, exact disabled reasons, and deterministic returns for real Settings, Onboarding, Doctor, and PMConcept7 consumers.
split_recommended: false
depends_on: [SIR-028, SIR-030, RAS-013, SMPFS-157]
unblocks: [CV-326, ATS-042, 0PI-068]
acceptance_criteria:
  - "The expansion fixture pack contains exactly 44 command cases, 14 typed local UI actions, 44 disabled-reason records, and the alias normalizations scripts/pm-new-contracts-verify.py reports as its expansion alias record count; SIR-033 owns the sidecar's approved-alias and total-row denominators and canon carries no literal alias count here."
  - "Owner compatibility validation accepts exactly 240 command records and 28 owner-local records while retaining the expansion sidecar as the sole shared state-machine source."
  - "All 168 schema-bearing adjudication rows resolve and the 3 rejected rows remain action-free; unresolved local and other proposed schema references both equal zero."
  - "Local actions cannot install, authenticate, browse protected content, access files, dispatch providers, persist state, emit domain events, or claim a domain handler."
  - "ProtectedAuth local actions require human_only=true and false recording, inspection, agent, adapter, persistence, and protected-content-exposure capabilities."
  - "Compatibility tokens normalize before permission, availability, typed validation, dispatch, receipts, events, or persistence and receive no peer handler or production row."
validation_surfaces:
  - python3 scripts/pm-server-command-gap-verify.py --json
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-plans-verify.py validate-server-command-gap
  - python3 scripts/pm-plans-verify.py validate-new-contracts
  - python3 scripts/pm-touch-closure-verify.py --json
  - python3 scripts/pm-plan-index.py validate
risk_class: copied_expansion_state_machine_or_local_authority_widening
reasoning_tier: high
context_scope: server_gap_expansion_compatibility_materialization
implementation_surfaces:
  - Plans/Shared_Integration_Runtime.md
  - Plans/shared_integration_runtime_expansion_contracts.schema.json
  - Plans/shared_integration_runtime_expansion_fixtures.json
  - Plans/shared_integration_runtime.schema.json
  - Plans/shared_integration_runtime_fixtures.json
  - Plans/shared_runtime_command_contracts.schema.json
  - Plans/shared_runtime_command_contract_fixtures.json
  - Plans/protected_auth_browser_contracts.schema.json
  - Plans/protected_auth_browser_contract_fixtures.json
  - Plans/remote_access_system_contracts.schema.json
  - Plans/remote_access_system_contract_fixtures.json
node_compile_hint: {mode: shared_expansion_external_ref_materialization_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Shared_Integration_Runtime.md#sir-028---local-action-and-compatibility-normalization-boundary
  - Plans/server_command_gap_adjudication.json
  - Plans/Remote_Access_System.md#ras-013---remote-link-test-pre-dispatch-normalization
preserved_exact_tokens: [shared_integration_runtime_expansion_contracts.schema.json, human_only, content_recording_allowed, content_inspection_allowed, agent_access_allowed, adapter_access_allowed, persistence_allowed, protected_content_exposed]
negative_constraints:
  - "Do not copy the expansion state machines into owner schemas; use narrow external-reference composition."
  - "Do not promote a typed local UI action into a domain command, handler, event, persistence write, or capability grant."
  - "Do not let agents, adapters, capture, recording, inspection, export, replay, or restore cross the protected-auth boundary."
  - "Do not claim native implementation, network behavior, security certification, or readiness from schema and fixture closure."
  - "Do not restore a literal alias-normalization count here; that cardinality belongs to SIR-033 and to what scripts/pm-new-contracts-verify.py reports."
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Remote_Access_System.md, Plans/Section15_MVP_Promoted_Features_Spec.md, Plans/Commands_System.md]
```

## Forge, Backup, Automation, And Embedded-Connector Consumer Addendum - 2026-09-01

Shared Integration Runtime remains the sole owner of the durable command outbox, host-local `RuntimeResourceGovernor`, `ObservableWork`, `LeaseCoordinator`, shared authentication/profile references, and exact-return continuation primitives. Forgejo, Gitea, the provider-neutral `repository_automation` shell, Backup destinations, and the embedded Go tsnet connector consume those primitives by reference. Their semantic owners retain provider capability, `AutomationBinding`, Backup scheduling/crypto/repository behavior, and connector identity/process/IPC state. No peer shared supervisor, auth broker, scheduler, updater, or provider capability pool is created here.

`Plans/shared_integration_runtime.schema.json#/$defs/SharedIntegrationConsumerProjection` carries only owner refs, current generations, shared-primitive refs, and truthful availability. `handler_unavailable` and `read_only` never authorize mutation; `protected` requires a human-only handoff. A Gitea or Forgejo API limit does not erase an independently ready Git transport. `repository_automation` requires its own `automation_binding_ref` and never inherits automation authority from a repository `ForgeBinding`. A Backup destination carries an exact destination/profile/continuation ref without making Shared Integration Runtime the Backup owner. The embedded connector carries one Remote-Access-owned `connector_identity_ref` per PM Server; it is never Project-, WSL-, runner-, replica-, or Client-scoped, and its secret state never enters this projection.

Every projection is receipt/projection-only, event-silent, and marked `runtime_evidence_claimed=false`. Static schema acceptance does not establish a native handler, provider call, cloud account, OAuth registration, connector process, network route, secret-isolation result, or runtime success.

**September 9 approved authentication-consumer reconciliation (SIR-032 / RAS-015):**
`cmd.authentication.start|resume|cancel` remain the sole shared authentication lifecycle. For the
broker-resolved hosted-Tailscale authorization operation only, current requests and results carry
`client_handoff_policy=server_owned_authorized_client_handoff` and the non-secret `server_owned_handoff`
binding in `Plans/shared_runtime_command_contracts.schema.json`. It references the existing Remote Access
authorization session; it neither duplicates that record nor creates another operation. The outer
`authentication_operation_id` remains the sole authentication identity. `initiating_client_id` and its
session generation retain immutable origin lineage, not a requirement that the original Client remain
connected. All other protected provider flows retain `initiating_active_client_only`.

Before start, resume, cancellation, or result delivery, AuthenticationBroker resolves the named owner
session and checks the same operation and revision, Server/connector, operation generation, current
authorized Client/session and trust, the owner's existing `protected_action_ref`, approval/state and handoff generation, expiry/revocation,
fresh protected-browser session, and exact return target/continuation. Client/session replacement requires
a newly authorized handoff with a strictly newer handoff generation, fresh owner `protected_action_ref`, protected-session and
continuation refs, and an explicitly authorized current-Client return context; it never transfers old
protected content or navigates an arbitrary fallback Client. Repeating the same current request joins or
returns its idempotent result rather than allocating another operation. A caller-provided provider label,
owner reference, policy, or generation is not authority. A stale, revoked, expired, wrong-owner,
wrong-operation, or mismatched return binding fails closed before any protected action. A timeout or
cancellation returns its existing redacted terminal disposition and cannot revive the operation. Closing
the original Client ends its protected browser session but does not cancel Server-owned authorization.

The predecessor hosted-Tailscale initiating-Client-only shape is compatibility/import lineage only:
it must resolve the current owner and obtain a new authorized handoff before dispatch, never merely
rewrite the policy token or reuse an old URL. Each newly opened protected browser session keeps its own
existing human-only Client fence. Protected URLs, cookies, browser contents, and credential bytes remain
outside ordinary commands, results, receipts, events, logs, and durable projections. Schema/fixture checks
exercise the typed boundary only; authoritative joins, handoff-generation comparisons, restart/race
behavior, and native secret isolation still require runtime evidence.

### SIR-032 - Post-Integration Shared Consumer Boundary

```yaml
plan_unit_id: SIR-032
unit_type: integration_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: 'Forgejo, Gitea, repository_automation, Backup destinations, and the embedded Go tsnet connector consume
  the one shared outbox, governor, ObservableWork, lease, authentication-profile/credential-attachment, and exact-return
  primitives through owner references. Provider, automation, Backup, and connector semantics remain with their named
  owners; handler_unavailable, read_only, and protected states fail closed and static projections claim no runtime evidence.
  DL-259 D7 B, Jared 2026-10-31: RAS-015 supplies the owner-qualified connector policy for Server and native Client installations.
  Shared authentication and work primitives consume that policy without broadening identity, egress, trust or work authority.'
gui_related: true
gui_classification_reason: Settings, Actions & Pipelines, Data Backup and Retention, Remote Access, Onboarding, and Doctor render these exact unavailable, read-only, and protected states.
depends_on: [SIR-005, SIR-006, SIR-007, SIR-008, SIR-011, SIR-012, SIR-031]
unblocks: []
acceptance_criteria:
- Forgejo and Gitea remain distinct provider identities while consuming one shared authentication/profile and connection
  lifecycle.
- repository_automation requires an independent AutomationBinding and never derives automation authority from ForgeBinding
  or the selected shell.
- Backup consumes outbox, governor, ObservableWork, lease, and exact auth continuation refs without transferring scheduler,
  crypto, repository, restore, or destination ownership.
- 'DL-259 D7 B: connector_owner=server binds one connector identity to stable server_id; connector_owner=native_client
  binds one to stable client_id and its native installation, never a Project, window, browser tab, WSL/environment, runner,
  replica or session. Keys, IPC, secure state and generations remain owner-isolated under RAS-015.'
- 'DL-259 D7 B: Server-owned hosted-Tailscale authorization retains server_owned_authorized_client_handoff with the exact
  Server operation, current authorized Client/session, new authorized handoff generation, fresh protected session and
  exact current-Client return. Native-Client-owned authorization uses initiating_active_client_only for that same stable
  native owner, with exact operation/session/generation and return fences; other protected providers retain their existing
  policy. No cross-owner protected content is inherited.'
- 'DL-259 D7 B: initiating Client loss never cancels Server-owned authorization; a different Client receives no protected
  content without a fresh Server-authorized handoff. Native ownership stays with its stable native installation. Schema
  acceptance proves no live currentness, revocation, expiry or idempotency join.'
- handler_unavailable and read_only projections have mutation_dispatch_allowed=false; protected projections require the
  human-only boundary and expose no protected content to agents or adapters.
- All records use receipt_projection_only_no_unregistered_eventrecord and runtime_evidence_claimed=false.
- 'DL-259 D7 B, Jared 2026-10-31: RAS-015 supplies the owner-qualified connector policy for Server and native Client
  installations. Shared authentication and work primitives consume that policy without broadening identity, egress, trust
  or work authority.'
- 'DL-259 D7 B: Server nodes alone provide the private listener and hosted-only, explicit off-by-default consent-gated
  Funnel. Native Client nodes provide bounded Dial/stream only to verified PM endpoints, not arbitrary proxying or a
  LAN pivot. A plain browser has no embedded connection and needs Remote Link or its device’s own private Tailscale reachability;
  native apps require no separate Tailscale app install.'
validation_surfaces: [Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/shared_runtime_command_contracts.schema.json, Plans/shared_runtime_command_contract_fixtures.json, tests/test_pm_auth_handoff_contracts.py, python3 scripts/pm-new-contracts-verify.py]
risk_class: shared_consumer_owner_drift_or_false_availability
reasoning_tier: high
context_scope: forge_backup_automation_connector_shared_consumption
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json]
node_compile_hint: {mode: static_owner_consumer_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - user-approval:2026-09-09:first-conflict-batch:authentication-handoff-reconciliation
  - Plans/Remote_Access_System.md#RAS-015
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/01_AUTHORITY_SCOPE_AND_PRESERVATION.md:55-63
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/03_ORIGIN_FORGEJO_GITEA_AND_PROVIDER_PROFILES.md:31-45
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/06_SOURCE_AUTHENTICATION_AND_INTERNAL_ROUTING.md:7-45
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/08_CLOUD_DESTINATIONS_AND_SIGN_IN.md:31-61
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/13_TSNET_INTEGRATION_AND_CROSS_DOMAIN_BOUNDARIES.md:31-45
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/15_DRY_WIRING_AND_PLAN_OWNERS.md:7-45
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_forge_reconciliation.md:8-19
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md:113-127
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_tsnet_reconciliation.md:66-78
preserved_exact_tokens: [Forgejo, Gitea, repository_automation, AutomationBinding, handler_unavailable, read_only, protected, AuthBrowserSession, pm-tailnet-connector]
negative_constraints:
  - Do not create a peer shared supervisor, governor, ObservableWork system, auth broker, Backup scheduler, connector owner, or provider capability owner.
  - Do not infer Git transport availability from hosting API availability or automation authority from repository hosting.
  - Do not expose connector state, credentials, auth URLs/codes, protected content, or raw provider errors.
  - Do not claim native/runtime/provider/network/security evidence from static contracts or fixtures.
```

### SIR-033 - Post-Integration Auth Candidate Normalization

```yaml
plan_unit_id: SIR-033
unit_type: compatibility_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Post-integration packet candidates cmd.auth_session.resume, cmd.auth_session.submit_code, and cmd.credential.add normalize before permission and dispatch to cmd.authentication.resume, cmd.auth_profile.submit_code, and cmd.credential_source.add respectively. The source spellings are unregistered compatibility inputs with no peer handler, availability, persistence, EventRecord, secret payload, or protected-browser authority.
gui_related: false
gui_classification_reason: This is pre-dispatch identity normalization and owner routing, not GUI implementation.
depends_on: [SIR-028, SIR-031]
unblocks: []
acceptance_criteria:
  - The expansion sidecar contains exactly 36 approved aliases and 94 total rows while retaining 44 canonical commands and 14 typed local actions.
  - Each of the three source tokens normalizes to one exact existing owner command before permission, availability, validation, dispatch, receipt, event, or persistence handling.
  - cmd.auth_profile.verify and cmd.auth_profile.sign_out remain exact Multi-Account owner commands and are not duplicated or aliased here.
  - AuthBrowserSession content and raw submitted code/credential material are absent from alias records and unavailable to agents and adapters.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json, python3 scripts/pm-new-contracts-verify.py]
risk_class: duplicate_auth_handler_or_secret_bearing_alias
reasoning_tier: high
context_scope: post_integration_auth_candidate_reconciliation
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json]
node_compile_hint: {mode: compatibility_normalization_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/14_COMMAND_CONTRACTS.md:124-131
  - source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/06_SOURCE_AUTHENTICATION_AND_INTERNAL_ROUTING.md:7-45
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/coverage_verification.md:84-93
preserved_exact_tokens: [cmd.auth_session.resume, cmd.auth_session.submit_code, cmd.credential.add, cmd.authentication.resume, cmd.auth_profile.submit_code, cmd.credential_source.add]
negative_constraints:
  - Do not register any source alias or create a peer handler, availability row, persistence identity, or EventRecord.
  - Do not carry raw codes, tokens, credentials, URLs, cookies, or protected AuthBrowserSession content through normalization.
```

### SIR-034 - Backup Shared Primitives And Common External-Effect Envelope

```yaml
plan_unit_id: SIR-034
unit_type: integration_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  BackupCoordinator and RestoreCoordinator consume, without re-owning, the one durable command outbox, host-local RuntimeResourceGovernor, ObservableWork, LeaseCoordinator, AuthenticationBroker/CredentialBroker, protected human session, and exact-return continuation. Every external-effect request carries common non-secret operation/request, actor/Client, Home Server, Project, repository/source-location/checkout/Host/Environment, instance/connection/profile, expected revision/capability revision, idempotency, and optional Goal/Plan/thread refs when applicable. The host revalidates context and leases. Outcomes are accepted, running, outcome_unknown, observed_complete, failed, partial, or cancelled; read-only observations carry revision/freshness and never claim current state from stale cache. Recovery credentials, OAuth codes/tokens, browser content, and connector secrets use separate protected channels.
gui_related: true
gui_classification_reason: Durable progress, retries, rate/cost deferral, protected handoff, exact return, stale/read-only state, and external-effect outcomes are visible across Backup, Settings, Doctor, and recovery surfaces.
depends_on: [SIR-005, SIR-006, SIR-007, SIR-011, SIR-012, SIR-032, BRS-017, BRS-019]
unblocks: []
acceptance_criteria:
  - Backup consumes the shared outbox, governor, ObservableWork, leases, auth/profile/credential attachments, protected browser/human boundary, and exact-return refs; it creates no peer implementation.
  - RuntimeResourceGovernor accounts capture, compression, encryption, hashing, IO, network, staging, uploads, retries, and process leases while reserving interactive, approval, and recovery capacity.
  - Per-repository mutation and maintenance authority is serialized; restart reconciliation reads persisted intent/phase before effects, and stale locks require proven ownership or explicit recovery override rather than reachability guesses.
  - The non-secret common envelope binds every applicable identity/currentness/idempotency field and forbids raw secrets, arbitrary parameter bags, foreign paths, or stale-cache freshness claims.
  - External-effect receipts distinguish accepted, running, outcome_unknown, observed_complete, failed, partial, and cancelled; receipt/projection truth remains event-silent with "expected_event_types=[]" unless Event Authority admits a family.
  - Source/integration DRY components remain RepositoryContextHeader, CapabilityAction, RevisionBadge, ReviewRequestList, NativeJobTree, StreamingLogView, ArtifactProvenanceRow, and SetupReturnContext; Backup DRY components remain owned by BRS-019 and are only referenced here.
  - Static schema/fixtures retain handler_unavailable and runtime_evidence_claimed=false; PROC-001/PROC-002, native handlers, provider calls, resource behavior, release proof, and GUI execution remain unproved.
validation_surfaces: [Plans/shared_integration_runtime_expansion_contracts.schema.json#/$defs/BackupSharedRuntimeConsumptionRecord, Plans/shared_integration_runtime_expansion_fixtures.json, python3 scripts/pm-new-contracts-verify.py]
risk_class: shared_runtime_duplication_or_external_effect_ambiguity
reasoning_tier: high
context_scope: backup_shared_primitives_and_common_envelope
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime_expansion_contracts.schema.json, Plans/shared_integration_runtime_expansion_fixtures.json]
node_compile_hint: {mode: static_shared_consumer_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_ref:packet:2026-09-01:AUTO-002
  - source_ref:packet:2026-09-01:AUTO-006
  - source_ref:packet:2026-09-01:CMDX-001-CMDX-002
  - source_ref:packet:2026-09-01:OWN-001-OWN-002
  - source_ref:packet:2026-09-01:OWN-005-OWN-006
  - source_ref:packet:2026-09-01:PROC-001-PROC-002
  - source_report:scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4.4
preserved_exact_tokens: [RuntimeResourceGovernor, ObservableWork, LeaseCoordinator, AuthenticationBroker, CredentialBroker, accepted, running, outcome_unknown, observed_complete, failed, partial, cancelled, handler_unavailable, "expected_event_types=[]"]
negative_constraints:
  - Do not create a Backup-specific governor, work system, lease service, auth broker, credential broker, protected browser, outbox, or common command envelope.
  - Do not put Recovery Keys, OAuth codes/tokens, credentials, browser content, connector state, raw provider errors, or foreign absolute paths into the ordinary envelope.
  - Do not claim currentness from stale cache or completion from request acceptance, Client reconnect, process memory, schema acceptance, or target strings.
  - Do not claim PROC-001/PROC-002 execution, runtime, release, provider, native GUI, security, performance, or readiness evidence.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Backup_Restore_System.md, Plans/Contracts_V0.md, Plans/Permissions_System.md]
```

## ConnectionDraft Candidate Closure Addendum - 2026-09-02

`IntegrationConnectionRegistry` remains the canonical persistence and lifecycle owner. Packet action candidates ACT-148 through ACT-153 are compatibility inputs, not a second command namespace:

| Packet action | Candidate spelling | Canonical disposition | Sole future target |
|---|---|---|---|
| ACT-148 | `cmd.connection.draft.create` | normalize before gates to `cmd.integration.connection.add`; add persists an inactive `ConnectionDraft` | `handlers::integration_connection::add` |
| ACT-149 | `cmd.connection.activate` | normalize before gates to `cmd.integration.connection.activate` | `handlers::integration_connection::activate` |
| ACT-150 | `cmd.connection.update` | normalize before gates to `cmd.integration.connection.update` | `handlers::integration_connection::update` |
| ACT-151 | `cmd.connection.test` | normalize before gates to `cmd.integration.connection.test` | `handlers::integration_connection::test` |
| ACT-152 | `cmd.connection.remove` | normalize before gates to `cmd.integration.connection.remove` | `handlers::integration_connection::remove` |
| ACT-153 | `cmd.connection.open_details` | normalize before gates to the existing persisted-connection command `cmd.integration.connection.open_details` | `handlers::integration_connection::open_details` |

The source spellings are unregistered, receive no peer handler, availability identity, persistence identity, or EventRecord, and normalize before schema, capability/currentness, permission, policy, and dispatch gates. Only the canonical target has a sole future handler. Every target remains `handler_unavailable` until source-hashed executable dispatcher and handler proof exists. Requests bind the shared non-secret `CommandContext` by `command_context_ref`; results settle the initiating return context and record only typed receipt/projection evidence; errors carry a closed reason code, safe message, effect state, retry truth, and typed `recovery_action_ref`. The family keeps `expected_event_types=[]`.

First-time Forge, repository-automation, or Backup setup does not require a preexisting authenticated connection. `cmd.integration.connection.add` accepts `connection_kind=forge|automation|backup`, and for an AI service and a container registry `provider_service` and `other_registered` (SIR-077), a validated provider/instance identity, a typed non-secret configuration ref, and nullable profile/credential refs. It atomically persists a non-active `ConnectionDraft` before protected authentication begins and may return only an opaque `auth_continuation_ref`; auth codes, tokens, credential bytes, protected browser content, and raw provider errors never enter the record, command, receipt, projection, logs, capture, agents, or adapters. Cancellation or restart reconciles the persisted draft and removes only uncommitted draft attachments after safe cleanup; it preserves user-owned profiles and provider data. A draft of kind `provider_service` or `other_registered` is not such an uncommitted rest: a restart ends none of them, and each keeps its state and stays in the list as Not set up until the person goes on with it or removes it (SIR-077).

Activation is a separate expected-generation mutation. It fails closed unless the exact draft, provider, topology, authenticated profile (for a `provider_service` without a key there is none, and nothing has to be authenticated, SIR-077), permission snapshot, minimum non-destructive capability requirement, verification evidence, and required lease are current. Success atomically advances the registry generation and returns a non-secret active connection ref, capability snapshot, receipt, ObservableWork correlation, and exact return settlement. Test is a bounded read/projection with currentness and probe evidence and no write probe. Remove never deletes Backup or provider data by implication. FileSafe applies only if a provider-owned plan separately declares a filesystem mutation; these registry commands do not acquire ambient filesystem authority.

The non-packet draft-only spelling `cmd.connection.draft.open_details` is rejected as a domain command and is represented as `ui.integration.connection.draft.open_details`, a typed owner-local navigation action over the current non-secret draft projection. It has no command registration, semantic handler, persistence write, capability grant, ObservableWork mutation, or domain event; it returns a `navigation_receipt_ref` and restores the exact initiating focus/route. ACT-153 remains distinct because it names details for an already persisted connection and therefore continues to normalize to the existing bounded registry command.

Reverse consumers are exactly Settings integration/destination rows, Product Onboarding owner setup, Doctor deep links/remediation, connection managers, and palette/API where the canonical command is exposed. Repository automation remains a separate `AutomationBinding` consumer; Forge and Backup owners retain their provider, repository, scheduler, encryption, and data semantics. Static Plans, schemas, fixtures, catalog rows, and wiring targets prove no provider call, protected-auth execution, capability result, persistence implementation, native UI, dispatch, or runtime success.

### SIR-035 - ConnectionDraft Lifecycle And ACT-148..153 Reconciliation

```yaml
plan_unit_id: SIR-035
unit_type: command_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  IntegrationConnectionRegistry owns one persisted inactive ConnectionDraft lifecycle. ACT-148..153 normalize to the six canonical cmd.integration.connection add/activate/update/test/remove/open_details commands before every gate, source spellings gain no peer route, first-time setup may continue through an opaque protected-auth reference, activation requires current authenticated-profile (except for a provider_service without a key, which has none, SIR-077), capability, verification, permission, and generation proof, and draft-only details remain typed owner-local navigation.
gui_related: true
gui_classification_reason: Settings integration/destination rows, Product Onboarding, Doctor deep links, connection managers, and palette/API expose the draft lifecycle, disabled reasons, progress, and exact return behavior.
depends_on: [SIR-019, SIR-029, SIR-032, SIR-034]
unblocks: []
acceptance_criteria:
  - ACT-148 through ACT-153 each have exactly one machine-validated resolution to an existing canonical command except the newly admitted canonical activation command; no source spelling is registered or receives a peer handler.
  - Draft creation persists an inactive IntegrationConnectionRegistry record before protected authentication and supports a first-time opaque auth continuation without requiring a preexisting profile.
  - Activation requires expected generation, exact identity/topology, current permission, authenticated profile (none for a provider_service without a key, SIR-077), minimum capability requirement, non-destructive verification evidence, and any required lease before atomic registry activation.
  - Update, test, remove, and persisted-connection details retain their exact current owner contracts; test is a bounded no-write read, and remove never implies provider or Backup data deletion.
  - cmd.connection.draft.open_details is not registered; ui.integration.connection.draft.open_details is presentation-only, currentness- and permission-bound, non-persistent, event-silent navigation with deterministic focus/route return.
  - The six canonical commands have one sole future integration_connection handler each, remain handler_unavailable, use receipt/projection-only effects with "expected_event_types=[]", and claim no runtime evidence.
validation_surfaces: [Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json, python3 scripts/pm-new-contracts-verify.py, python3 scripts/pm-plans-verify.py validate-wiring-matrix]
risk_class: duplicate_connection_registry_or_premature_activation
reasoning_tier: high
context_scope: connection_draft_candidate_and_canonical_lifecycle
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/shared_integration_runtime.schema.json, Plans/shared_integration_runtime_fixtures.json, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Wiring_Matrix.production.json, future IntegrationConnectionRegistry and SharedConnectionProfileSupervisor]
node_compile_hint: {mode: static_connection_draft_contract_and_binding_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/14_COMMAND_CONTRACTS.md:192-197"
  - "source_ref:packet:PM_Forge_Backup_Tsnet_Post_Integration_Packet_2026-09-01/machine/command_census.json:8624-8978"
  - "source_ref:packet:2026-09-01:SAUTH-005"
  - "source_ref:packet:2026-09-01:CLOUD-002"
preserved_exact_tokens: [ConnectionDraft, IntegrationConnectionRegistry, ACT-148, ACT-149, ACT-150, ACT-151, ACT-152, ACT-153, cmd.connection.draft.create, cmd.connection.activate, cmd.connection.update, cmd.connection.test, cmd.connection.remove, cmd.connection.open_details, cmd.connection.draft.open_details, ui.integration.connection.draft.open_details, handler_unavailable, "expected_event_types=[]"]
negative_constraints:
  - Do not create a second connection registry, provider namespace, auth broker, capability owner, persistence identity, peer handler, or EventRecord family.
  - Do not activate from request acceptance, stale cache, missing auth/profile proof, a destructive test, or static schema/catalog/wiring evidence.
  - Do not expose auth codes, tokens, credentials, protected browser content, raw provider errors, or unrelated provider/Backup data.
  - Do not claim native dispatch, handler execution, persistence, provider effects, protected-auth completion, capability verification, GUI execution, or runtime readiness.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Multi-Account.md, Plans/Forge_Integrations.md, Plans/Backup_Restore_System.md]
owner_boundary_notes:
  - The former Repository_Automation.md hint named no existing owner document.
```

The ConnectionDraft state machine (added 2026-11-29). The closed state set is `ConnectionDraftRecord.draft_state`, inactive, authentication_pending, verification_pending, activation_ready, activated and cancelled, and the rules above with the record's own field requirements in `Plans/shared_integration_runtime.schema.json` state these transitions, and no other apart from the open question below:

| From | To | Trigger | What the schema requires in that state |
| --- | --- | --- | --- |
| no record (creation) | inactive, or authentication_pending | `cmd.integration.connection.add` persists the non-active draft, before protected authentication begins or with the opaque continuation it returns; `first_time_backup_connection_draft_persists_auth_continuation` in `Plans/shared_integration_runtime_fixtures.json` is the second case, at `connection_generation` 1 | the typed non-secret configuration and `capability_requirement_ref`; `profile_ref` and `credential_ref` carried as supplied or null, exactly as the addendum above allows them to be nullable; `capability_snapshot_ref`, `verification_evidence_ref` and `active_connection_ref` nullable, as `ConnectionDraftRecord` keeps them in both states (null in the first-time fixture, not required null); `auth_continuation_ref` non-null when the state is authentication_pending, which is the schema's only requirement on it before activated |
| inactive | authentication_pending | protected authentication begins for that draft | a non-null `auth_continuation_ref`; no code, token, credential byte or raw provider error enters the record |
| inactive | verification_pending | `cmd.integration.connection.test` on a draft of kind `provider_service` whose key is saved or that needs none (SIR-077): there is no sign-in to wait for | `auth_continuation_ref` null; `profile_ref` and `credential_ref` null for a service without a key |
| authentication_pending | verification_pending | authentication settles for that draft | nothing further: `verification_pending` adds no field requirement of its own, so `auth_continuation_ref` may stay set and `profile_ref`, `credential_ref`, `capability_snapshot_ref` and `verification_evidence_ref` stay nullable |
| verification_pending | activation_ready | the bounded non-destructive verification evidence is recorded | non-null `profile_ref`, `capability_snapshot_ref` and `verification_evidence_ref`, which the schema requires from activation_ready onward; only for a `provider_service` without a key `profile_ref` stays null (SIR-077, after SP-3208); no write probe |
| activation_ready | activated | `cmd.integration.connection.activate` commits under the expected generation with the current profile, capability requirement, verification, permission and lease proof | non-null `active_connection_ref`, `auth_continuation_ref` null, one registry generation advance |
| inactive, authentication_pending, verification_pending, activation_ready | cancelled | cancellation, or restart reconciliation of an uncommitted draft; never a restart for the kinds `provider_service` and `other_registered`, which wait for the person (SIR-077) | nothing beyond the schema's own field requirements; uncommitted draft attachments removed after safe cleanup, user-owned profiles and provider data preserved |

Activated hands over to the persisted connection record.

Open question for this owner, stated nowhere above: which surface carries the draft from authentication_pending through verification_pending to activation_ready (the protected-auth continuation's own settlement, `cmd.integration.connection.update`, or `cmd.integration.connection.test`), whether a failed verification returns it to authentication_pending, whether a cancelled draft reopens, and whether an inactive draft that already carries a supplied `profile_ref` and `credential_ref` may move straight to `verification_pending` on current owner proof without starting protected authentication again, which the Forge `already_connected` path of `Plans/Forge_Integrations.md#FGI-011` proposes by selecting and verifying the current account rather than a second sign-in. This repair states no transition for those pairs, and capability verification and the activation gates stay as written.

## Additive Correction v4 — Provisioning Only After Start (2026-09-03)

`MODAL-016`. Temporary MCP, tool, or package provisioning requested by a collaborative workflow —
BrainStorm in particular — is admitted only **after** the workflow's Start is committed and after
normal permission and provisioning approval. The configuration modal may display which
capabilities are available; displaying availability is not installing, and preflight never mutates
the host or the project.

Provisioning admitted this way stays scoped to the run and is torn down when the run ends, exactly
as the v2 contract already requires. Cancelling the modal installs nothing and leaves no residue.

## Working Notebook Transition Runtime Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Transition policy is owned by `Plans/Prompt_Pipeline.md` (PP-085); this addendum routes the runtime responsibilities through existing Shared Integration Runtime machinery. A fresh context-window transition is orchestrated like any other durable operation: lifecycle records bind `OperationId`, owner generation, topology generation, projection generation, and an idempotency key; stale generations are rejected with an explicit receipt. Admission of the reconstructed request reuses `ProviderDispatchAdmissionService` unchanged — the exact new visible bytes, route, account, permission snapshot, topology, and mutation evidence are admitted and the single-use receipt is consumed atomically at dispatch; any change invalidates the receipt and forces safe re-admission.

Recovery around a transition reuses §14.2 reconciliation, not new semantics: startup reconciles nonterminal transitions and their in-flight operations against receipts, processes, lease generations, and owner truth, with outcomes `resumed | replayed | rolled_back | cleaned | quarantined | manual_recovery_required | terminal_unknown_with_disclosure`; absence of evidence never becomes success. The required cut points and their durable records are: before checkpoint (nothing durable to consult; request stays `requested`), mid-write (partial notebook writes stay uncommitted; commit barrier per `Plans/storage-plan.md`), after commit before admission (committed checkpoint is consulted; re-admission required), after admission before native activation (receipt re-validated against current generations and the current stop epoch; cancelled if a newer stop epoch exists), after native activation before PM observation (last valid PM checkpoint and authoritative history references are kept; the provider operation outcome is reconciled, never blindly replayed or promised as rollback), after PM observation before resumed turn (reconstructed request re-admitted against current state), and after partial resumed output (normal partial-turn reconciliation; no invented completion). A user Stop always wins over a pending fresh-window continuation, and late results are fenced by generation so they cannot reactivate cancelled work.

Host transfer uses actual custody: Project notebooks/checkpoints remain Project Vault data and app scratch uses SIR-037/055 Server/thread-owned app custody. PSB-006/007 expires/fences the source lease into expired_pending_reconciliation and rejects stale renew/release/mutation; destination resumes only after current access/route/root/Stop checks. No app Vault is fabricated and no transfer auto-resumes paused work.

```yaml
plan_unit_id: SIR-036
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Fresh context-window transitions are durable Shared Runtime operations. Their lifecycle records bind OperationId, owner/topology/projection generations, and an idempotency key; admission of the reconstructed request reuses ProviderDispatchAdmissionService with a single-use receipt bound to the exact new bytes, route, account, permission, topology, and mutation state, and any change forces safe re-admission. Crash and in-flight safety reuse §14.2 reconciliation across the seven transition cut points; unknown provider operation outcomes are reconciled, never blindly replayed or promised as rollback. A user Stop wins over a pending continuation, and late results are generation-fenced so they cannot reactivate cancelled work.
gui_related: false
gui_classification_reason: Transition runtime is backend behavior, not GUI work.
depends_on: [SIR-035, PP-085]
unblocks: [SIR-037]
acceptance_criteria:
  - Crash-before/after-commit and crash-after-activation fixtures reconcile deterministically without duplicate mutation or invented completion.
  - Stop between admission and dispatch discards the stale continuation.
  - Late results never reactivate cancelled work.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - Plans/working_notebook_contract_fixtures.json
risk_class: unsafe_recovery
reasoning_tier: high
context_scope: shared_runtime
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Prompt_Pipeline.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C08
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C09
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C15
preserved_exact_tokens: ["ProviderDispatchAdmissionService", "terminal_unknown_with_disclosure", "cut points", "generation-fenced"]
negative_constraints:
  - Do not replay a mutation merely to reconstruct context.
  - Do not issue dispatch admission from an adapter.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Prompt_Pipeline.md]
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Goal_Runtime_System.md

```yaml
plan_unit_id: SIR-037
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Project notebook/checkpoint records remain in the one Project Vault under its existing lease/topology
  authority. WN-021's app notebook/checkpoint edition lives in the actual Server app store with thread/Computer
  and app writer/lease, no Vault before conversion. PSB-006/007 fences old holders and stale
  renewal/release/mutation; destination access/route/currentness verifies before resume. N25 maps carried
  canonical records explicitly, preserving independently retained source history. Notes carry no raw
  credentials or account/host authority.
gui_related: false
gui_classification_reason: Lease fencing is runtime behavior, not GUI work.
depends_on: [SIR-036]
unblocks: []
acceptance_criteria:
  - A late writer on the previous host is rejected after cutover.
  - No raw credential appears in any notebook or checkpoint payload.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: stale_writer
reasoning_tier: standard
context_scope: shared_runtime
implementation_surfaces: [Plans/Shared_Integration_Runtime.md, Plans/Project_Sync_and_Backbone.md, Plans/Multi-Account.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "source_packet:PM-WNC-2026-09-05-v1:WNC-I11"
  - "source_packet:PM-WNC-2026-09-05-v1:WNC-A47"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens: ["expired_pending_reconciliation", "stale holder", "Project Vault data"]
negative_constraints:
  - Do not let an old host keep writing after lease transfer.
  - Do not infer credentials from note or checkpoint content.
owner_hints: [Plans/Shared_Integration_Runtime.md, Plans/Project_Sync_and_Backbone.md]
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/Project_Sync_and_Backbone.md, ContractName:Plans/Multi-Account.md

## Compaction completion replay binding (DL-040)

Define `shared_runtime.thread_detail_compaction_replay.v1`, binding version `1.0.0`, as the delivery binding of existing `ProjectionReplayCoordinator` to ACD-461 consumer `assistant_chat.focused_thread_detail.compaction.v1` and projector `assistant_chat.focused_thread_projector.v1` (both binding version `1.0.0`). This names the previously missing compaction-only binding under explicit EA-S6-001 approval. It creates no new replay service, scheduler, event consumer for other families, or runtime proof.

For the exact original Project replay edition, the exact target/value schema is `thread_detail_projection.v1:{project_id}:{thread_id}:{detail_generation}` / `pm.shared_runtime.thread_detail_projection.v1@1.0.0`. The coordinator's exact checkpoint is `replay_snapshot_checkpoint.v1:{environment_id}:thread_detail:{checkpoint_id}` / `pm.shared_runtime.replay_snapshot_checkpoint.v1@1.0.0`, where SP-259 defines `checkpoint_id` from the actual project/thread pair and binds the verified environment and Storage survivor evidence. Subscribe and buffer live first, establish validated replay/snapshot coverage, apply in sequence, drain, then publish under the existing lifecycle. The shared coordinator and focused-thread projector commit the completion effect and its checkpoint as one redb transaction within the serialized full-detail reducer barrier. That checkpoint certifies only this binding’s coverage; whole-detail cursor/current-state publication also requires verified application of every effect owned by the existing full-detail coordinator and all SP-259 identity, epoch, generation, contiguous-coverage, deletion and currentness predicates. Live buffering and replay share event identity, so overlap cannot add a second activity reference. New scope-aware app detail targets use SIR-055's {scope_partition}:{thread_id}:{generation} identity under a deliberately versioned wrapper/checkpoint; the original Project resource remains readable unchanged.

Use the existing stable `operation_id` and current `operation_generation` for compaction, with LeaseCoordinator fencing. The compaction commit coordinator holds the thread head/deletion fence through the Case L-2 barrier decision and prevents a stale generation from appending. Uncertain append results reconcile by original idempotency identity before helper retry or head selection. Replay is projection-only: no helper dispatch, tools, notifications, billing, canonical mutation or derived completion event. Deleted-thread suppression and typed unavailable refs apply to live, replay, snapshot and restored projections equally. A missing/unknown schema or owner binding, bad snapshot, uncovered gap, epoch conflict or buffer overflow fences publication and preserves the last verified applied checkpoint until the existing resnapshot/degraded path resolves it.

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-461, ContractName:Plans/storage-plan.md#SP-259, ContractName:Plans/Prompt_Pipeline.md#PP-078, SchemaID:pm.shared_runtime.contracts.v1
### SIR-038 - Compaction Completion Replay Binding

```yaml
plan_unit_id: SIR-038
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  ProjectionReplayCoordinator delivers compaction completion to the explicitly named focused-thread consumer/projector using the existing checkpoint family, transactionally advancing projection and replay currentness under SP-259.
gui_related: false
gui_classification_reason: This unit defines persisted-event contracts and owner boundaries.
depends_on: []
unblocks: []
acceptance_criteria:
  - "Live-before-replay, dedupe, snapshot validation and epoch/generation/currentness predicates apply to this exact compaction-only binding."
  - "Operation/lease retries reconcile the original committed record; replay never invokes compaction or recreates deleted content."
validation_surfaces:
  - Plans/context_compaction_completion_contract_fixtures.json
  - reports/event-authority-20260911/step-06-contract-validation.md
risk_class: compaction_completion_authority
reasoning_tier: high
context_scope: compaction_completion_event_authority
implementation_surfaces:
  - Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/Decision_Log.md#DL-039
  - Plans/Decision_Log.md#DL-040
negative_constraints:
  - No runtime, buildability, independent-validator clearance, governance seal, WorkNodes, or NodeSeeds follows from this contract.
owner_hints:
  - Plans/storage-plan.md
  - Plans/assistant-chat-design.md
  - Plans/Prompt_Pipeline.md
```

### SIR-043 - Profile-First Optimization And Portable Kernels

```yaml
plan_unit_id: SIR-043
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Performance optimization follows profile, eliminate work and copies, improve scheduling/layout/locality, select measured libraries and LTO/PGO, then runtime-dispatched SIMD; handwritten assembly requires a remaining measured bottleneck and portable equivalence. Kernel specialization never raises the global CPU baseline or substitutes microbenchmarks for end-to-end proof.
gui_related: false
depends_on: [SIR-004, SIR-015, SIR-017, SIR-018]
unblocks: []
acceptance_criteria:
  - "Retain measured candidate kernels for delimiter/framing, prefix/suffix/diff comparison, checksum/hash, redaction, ANSI, search/vector, image, and bitset work."
  - "Every specialization has capability detection, a portable fallback, differential/equivalence tests, and fuzz coverage of bounds, errors, and security behavior."
  - "Retain portable x86-64 and native arm64 with no global AVX2 or target-cpu=native requirement."
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, tests/test_pm_full_thread_contracts.py, future native startup and whole-process-tree performance captures]
risk_class: unsupported_or_unmeasured_optimization
reasoning_tier: high
context_scope: profile_first_portable_optimization
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: retained_performance_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Settings_Dependency_and_Work_Correction_2026-08-13/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md:8-48
preserved_exact_tokens: ["LTO","PGO","SIMD","portable fallback"]
negative_constraints:
  - "Do not optimize by weakening bounds, redaction, provenance, or security checks."
  - "Do not claim runtime performance from static contract coverage."
```

### SIR-039 - Adaptive Physical-Core And Multi-Resource Admission

```yaml
plan_unit_id: SIR-039
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  The existing RuntimeResourceGovernor adapts admitted parallelism from measured work-family throughput and latency, physical-core and SMT capacity, heterogeneous-core capability, and simultaneous memory, bandwidth, storage, process, GPU/media, and external-pool budgets under one physical parent.
gui_related: false
depends_on: [SIR-004, SIR-015, SIR-017, SIR-018]
unblocks: []
acceptance_criteria:
  - "Physical cores and SMT siblings are not assumed to be equivalent units of usable capacity."
  - "Suitable independent work can use slower cores without placing the interactive critical path behind them; platform QoS rules remain controlling."
  - "External library and domain pools are charged to the same physical parent and no CPU-count formula bypasses another exhausted resource budget."
  - "Required specialists and tests remain queued in admitted waves rather than silently omitted."
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, tests/test_pm_full_thread_contracts.py, future native startup and whole-process-tree performance captures]
risk_class: oversubscription_or_critical_path_starvation
reasoning_tier: high
context_scope: adaptive_physical_resource_admission
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: retained_performance_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Settings_Dependency_and_Work_Correction_2026-08-13/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md:153-163
preserved_exact_tokens: ["RuntimeResourceGovernor","SMT","GPU","media"]
negative_constraints:
  - "Do not create another scheduler or physical resource owner."
  - "Do not treat logical CPU count as a universal concurrency setting."
```

### SIR-040 - Staged Native Startup And Selected-Surface Hydration

```yaml
plan_unit_id: SIR-040
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Startup presents the native window, compact cached shell, live Server/runtime/storage reconciliation, selected visible hydration, and deferred maintenance/inactive-Project work in that order. Cold domain inventories are not an application-wide startup barrier and cached presentation is not readiness.
gui_related: true
gui_classification_reason: Startup presentation or visible hydration and eviction behavior affects the GUI.
depends_on: [SIR-004, SIR-015, SIR-017, SIR-018]
unblocks: []
acceptance_criteria:
  - "Do not wait for all Vaults, providers/CLIs, CEF helpers, indexes, Chat/Goal histories, backups, integration-version checks, or remote hosts before presenting the shell."
  - "Hydrate only the selected visible surface before admitting unrelated deferred work."
  - "Display cached/currentness truth and enforce security and recovery fences before affected actions or mutations."
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, tests/test_pm_full_thread_contracts.py, future native startup and whole-process-tree performance captures]
risk_class: startup_global_hydration_barrier
reasoning_tier: high
context_scope: staged_native_startup
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: retained_performance_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Settings_Dependency_and_Work_Correction_2026-08-13/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md:284-307
preserved_exact_tokens: ["native window","compact cached shell","selected visible surface"]
negative_constraints:
  - "Do not fabricate readiness while presenting cached state."
  - "Do not remove permission or recovery preconditions to accelerate startup."
```

### SIR-041 - Hot Warm Cold Residency And Bounded Representations

```yaml
plan_unit_id: SIR-041
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  Runtime memory uses byte-budgeted hot, warm, and cold residency with demand hydration and explicit eviction/reload. All channels, media, caches, histories, retries, evidence buffers, and connection/process pools are bounded; payloads use lifetime-safe pooled or borrowed buffers and references without redundant raw/normalized/UI/storage/log retention.
gui_related: true
gui_classification_reason: Startup presentation or visible hydration and eviction behavior affects the GUI.
depends_on: [SIR-004, SIR-015, SIR-017, SIR-018]
unblocks: []
acceptance_criteria:
  - "Hot data is visible/active interaction state; warm data is compact IDs, offsets, summaries, thumbnails, projections, and working indexes; full histories and inactive artifact/index bodies remain cold."
  - "Byte caps cover async channels, provider fragments, terminal buffers, images/GPU surfaces, video/capture rings, diff/syntax caches, search/index caches, notifications, Browser artifacts, retries, undo histories, log/receipt buffers, connection pools, and process pools."
  - "Backpressure, safe coalescing, redacted spill, or explicit degradation precedes unbounded growth."
  - "Raw provider bodies are discarded after normalization unless a bounded authorized diagnostic capture retains them; blobs are referenced, media is content-addressed, and ID interning/job arenas are bounded."
  - "Memory optimization preserves canonical event/receipt content, required provenance, durable work, and security/terminal evidence."
validation_surfaces: [Plans/full_thread_runtime_contract_fixtures.json, tests/test_pm_full_thread_contracts.py, future native startup and whole-process-tree performance captures]
risk_class: unbounded_memory_or_evidence_loss
reasoning_tier: high
context_scope: bounded_residency_and_representation
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: retained_performance_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Settings_Dependency_and_Work_Correction_2026-08-13/02_FULL_THREAD_CURRENT_DECISION_REGISTER.md:338-381
preserved_exact_tokens: ["hot","warm","cold","byte caps","content address"]
negative_constraints:
  - "Do not use row counts as a replacement for byte budgets."
  - "Do not discard authority evidence as ordinary repaint traffic."
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-015, ContractName:Plans/Shared_Integration_Runtime.md#SIR-017, ContractName:Plans/DRY_Rules.md, SchemaID:pm.full_thread_runtime.contracts.v1


### SIR-042 - Full Thread Typed Result Binding And Central Response Projection

```yaml
plan_unit_id: SIR-042
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: "Existing Full Thread command outcomes bind separately owned result/error records and feed CV-333. Command, governor and work axes remain independent; only actual owner operations have durable Full Thread identity."
gui_related: false
gui_classification_reason: This governs backend record binding and dispatcher contracts.
depends_on: [SIR-015, CV-333]
unblocks: []
acceptance_criteria:
  - "CommandOutcomeRecord has present owner_result_ref, owner_result_schema_ref and owner_result_sha256 fields, null together only before a result exists and all non-null for terminal outcomes."
  - "Authenticate and validate the actual result before publishing its exact schema identity and canonical-JSON digest; matching shape or hash alone never establishes authority."
  - "Same-frame acknowledgement remains independent of terminal owner verification, and command completion does not fabricate ObservableWork completion."
  - "Application-scope operations do not invent a Project; local-only route/open and pre-dispatch refusals do not invent Server or operation scope."
  - "Replay preserves the original owner result, outcome, receipt and command identity with zero repeated effects; terminal_unknown remains recovery-required."
  - "Schema evolution is a pre-build contract correction; old minimal records remain explicit unbound read/import lineage until actual missing references are resolved."
validation_surfaces: [Plans/ui_command_response_fixtures.json, tests/test_pm_ui_command_response.py, python3 scripts/pm-plans-verify.py validate-ui-command-response, python3 scripts/pm-plan-index.py validate]
risk_class: command_response_identity_or_false_completion
reasoning_tier: high
context_scope: central_command_response_bridge
implementation_surfaces: [Plans/full_thread_runtime_contracts.schema.json, Plans/ui_command_response.schema.json, Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: static_command_response_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [USER-PACKET-GAP-CLOSURE-20260910, Plans/Shared_Integration_Runtime.md#SIR-015]
negative_constraints:
  - No native dispatcher, owner authentication, effect execution, new command, event or physical storage-family admission is proved by static fixtures.
  - No second command outcome owner, fabricated operation scope, automatic retry of unknown effects, or governance/readiness lift.
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/ui_command_response.schema.json, ContractName:Plans/Shared_Integration_Runtime.md#SIR-015


For the installed SP-285 pending recovery route, actual canonical pending custody delegates the original normalized identity/payload digest, original dispatch ID and genuine nonterminal SIR outcome. Initial dispatch authentication occurs before pending publication; restart never downgrades success or recreates raw dispatch payloads. SIR alone advances that same original operation. Preserve an existing acknowledgement; if absent, acknowledge in the actual current recovery frame. Bind current full owner identity, target generation, availability, frame and revision. Resolve the actual SP-286 receipt before the final complete owner-local guard, then publish terminal companion/result/outcome/response atomically with no dependent resolver between guard and publication. Stale completion preserves pending custody and current legitimate holds; no silent redispatch or new operation is allowed.

### SIR-044 - Original create-command outcome delegated custody

```yaml
plan_unit_id: SIR-044
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: For cmd.chat.create_restore_point, Shared Integration Runtime delegates custody of its
  exact original CommandOutcomeRecord to the canonical SP-274 command-result value while retaining exclusive
  semantic production and authentication authority. The resolver returns the same original outcome and
  its separately typed owner-result join for app-root replay. SP-285 preserves first-capture authentication
  and permits later immutable retained-row resolution without disposed raw source/dispatch/transaction
  inputs; combined available-created inspection requires original_create_result_custody.
  Installed SP-285 pending recovery authenticates retained original dispatch custody, uses SP-286 first receipt and publishes only after the final complete owner-local runtime/domain guard.
gui_related: false
gui_classification_reason: This unit defines durable authority, authenticated custody and replay, with
  no visual presentation contract.
split_recommended: false
depends_on:
- SP-274
- CV-333
- DL-045
- SP-285
- SP-286
unblocks: []
acceptance_criteria:
- Only the actual original SIR operation authority can supply or advance its pending outcome; Storage
  cannot synthesize an outcome from a caller, result, event or current topology.
- Terminal outcome bytes, identity, schema and separately computed owner-result hash and references are
  preserved in the same committed SP-274 publication and mandatory backup.
- Historical resolution preserves the original operation, topology and command identity; passive replay
  writes nothing and cannot create a global outcome writer.
- Initial source authentication remains complete; later original-result reads authenticate immutable retained
  canonical custody and current disclosure authority without retired raw source/transaction controls or
  reconstructed outcome/receipt facts.
- For the installed SP-285 pending recovery route, actual canonical pending custody delegates the original normalized identity/payload digest, original dispatch ID and genuine nonterminal SIR outcome. Initial dispatch authentication occurs before pending publication; restart never downgrades success or recreates raw dispatch payloads. SIR alone advances that same original operation. Preserve an existing acknowledgement; if absent, acknowledge in the actual current recovery frame. Bind current full owner identity, target generation, availability, frame and revision. Resolve the actual SP-286 receipt before the final complete owner-local guard, then publish terminal companion/result/outcome/response atomically with no dependent resolver between guard and publication. Stale completion preserves pending custody and current legitimate holds; no silent redispatch or new operation is allowed.
validation_surfaces:
- Plans/restore_point_create_result.schema.json
- Plans/restore_point_create_result_fixtures.json
- Plans/restore_point_create_result_join_fixtures.json
- Plans/restore_point_create_result_native_pairs.json
- Plans/storage_value_registry.json
- Plans/restore_point_retained_read.schema.json
- Plans/restore_point_retained_read_result.schema.json
- Plans/restore_point_retained_creation_read.schema.json
- Plans/restore_point_retained_creation_read_result.schema.json
risk_class: restore_point_original_result_authority
reasoning_tier: high
context_scope: restore_point_create_original_result
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: restore_point_create_result_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/UI_Command_Catalog.md#UCC-164
- Plans/Contracts_V0.md#CV-333
preserved_exact_tokens:
- cmd.chat.create_restore_point
- RP-AUTHORITY-INDEFINITE
- CommandOutcomeRecord
- pre_dispatch_rejection
negative_constraints:
- No new event admission, retention policy, global command architecture, launch-critical promotion, native
  execution proof, readiness clearance or governance seal.
- No guessed original outcome, hidden pre-dispatch writer, point resurrection, source visibility grant
  or passive replay mutation.
owner_hints:
- Plans/storage-plan.md
- Plans/assistant-chat-design.md
- Plans/Shared_Integration_Runtime.md
- Plans/Contracts_V0.md
```

For exactly `cmd.chat.create_restore_point`, Storage SP-274 retains the ORIGINAL SIR-owned CommandOutcomeRecord as delegated app-root command-replay custody within the command-specific canonical value. SIR remains the sole semantic producer/owner; Storage cannot generate an outcome from a typed result, schema-valid caller body, event, receipt ref, current topology or defaults. Native creation authenticates the actual operation owner and current dispatch identity before admitting the initial record and its true terminal successor. Once terminal, preserve the exact original record and schema; no conversion to a newly observed topology or new operation is permitted. The delegated resolver exposes that same original record to CV-333 through the exact stored command_outcome_ref and validates its separately owned typed result/hash/ref join. A retained actual outcome is not a global outcome writer or a substitute for initial native acknowledgement/effect evidence. Pending updates require the original SIR authority; passive replay writes nothing. This narrowly supplies custody for the existing app-root original-owner-result obligation; it does not materialize a global CommandOutcome family or alter RP-DELIVERY-365D. Under SP-285, initial capture/source authentication remains complete. Later source-independent canonical-result resolution uses the exact admitted immutable row and current disclosure authority without disposed original raw payload/dispatch or redb/source controls. When combined with available-created evidence, explicitly require retained_creation read_purpose=original_create_result_custody and its actual SP-274 result; passive_creation cannot substitute or authorize replay.

### Original Home command outcome custody

Shared Integration Runtime delegates custody of the authenticated original Home CommandOutcomeRecord, content-free normalized identity and original CV-333 response to the same canonical Home operation receipt defined by SP-273. SIR retains sole semantic production and authentication authority. The receipt resolves exact original command/operation/instance/topology/target/dispatch identities and the separately typed Home result; copied refs or mutually repaired hashes do not authenticate those records. Pending semantic authority remains with the original SIR owner until the real outcome is resolved; Home3 durably retains the exact delegated nonterminal capsule in its existing slot under the protocol below.

The new Home capture bytes are explicitly serialized from authenticated original typed values under SP-273, not claimed original SIR wire bytes. Existing SIR/CV source schemas and hash meanings remain unchanged. Original terminal values and typed AppendReceipt/publication custody are immutable, content-free and coherently backed up; layout bodies stay in their distinct configuration/temporary operation custody. A read-only retry returns the same original values without synthesizing an outcome or repeating layout mutation. This narrow Home delegation does not reuse the create-only SIR-044 result family or introduce a global result producer. SP-273 owns the physical bytes, exact joins, retention, migration and withdrawal rules.


For current Home3, `owner.sir.home_layout_pending_custody@1.0.0` authenticates the immutable original and current nonterminal source, original Home admission transaction and target-identity binding in `pending_sir_custody`. Capture the actual original request/binding/full identity/clock before candidate copies or validators; exact source/request bytes, distinct Home and original SIR digests, dispatch/outcome/frame and target/topology duplicates must join. A Home event ref or typed owner result cannot create acknowledgement. Actual acknowledged/executing progression uses the real available frame and receipt, preserves existing acknowledgement, and never regresses phase or time. The original source is immutable. Derive the full expected acknowledgement from actual entry source/frame/revision/clock before copying; compare working, installed and returned values, including exact frame types, after all helpers.

Explicit resume after lawful original control disposal rebinds only the same actual Home owner, canonical slot key, operation digest, original admission transaction and original source digest. It does not deep-copy an owner, synthesize original ingress, acquire a fresh restored-operation capability or create another acknowledgement. Current SIR identity/binding/frame/availability/clock and Home permission/target remain required. Carry Home's previously validated actual activation owner/records/enabled/revision pin through SIR rebinding to both Home pending capture publications and their final guards; a withdrawn resolver or replacement handle cannot become a new baseline. Exact returned SIR source and Home candidate values must still equal their independent actual sources.

SIR privately stages the genuine original terminal outcome and CV-333 response only after the actual Home readback and original append proof. Home3 requires SP-286/CV-339's explicit full-value resolver, exact retained shared v2 witness and independently authenticated complete current event/SP-278 token at staging and final terminal publication. Old shared semantic readers or legacy selectors cannot replace that authority. Pending raw-source and retained-witness variants, terminal publication version 2, and unchanged original receipt/hash/result meanings are owned by SP-273. SIR creates no parallel durable outcome store or new Home field. The same terminal Home transaction captures authentic outcome/response/result and clears temporary pending custody before public success.

Final owner, activation, source, staged-value, candidate and transaction comparisons run after dependent helpers and before publication under actual exclusion. After commit, response disclosure separately compares the exact original retained projection and current permission/owner facts after its final copy. A late refusal conserves an already valid Home transaction and independently completed shared source/receipt/backup effects; authorized retry returns the same originals without another layout/event/acknowledgement. Generic Store/BackupVault issuance remains independently authorized while Home's local pending capability is withdrawn.

Exact retained Home1 and frozen external Home2 readers preserve their original authority; external Home2 is not a deployed predecessor and supplies no pending conversion. Fresh Home3 admission requires the installed writer/readers/resolver and original SIR binding in SP-273. Native ingress/source authentication, dispatcher/frame ownership, real activation/leases/redb/fsync, recovery/backup enumeration and UI delivery remain `NOT_RUN`; the bounded move/succeeded model and regression chain do not close other Home command or terminal paths.

```yaml
plan_unit_id: SIR-046
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: For actually admitted Home commands producing workspace.layout_changed under SP-273, Shared
  Integration Runtime delegates custody of its exact authenticated original CommandOutcomeRecord to the
  same canonical Home operation receipt while retaining exclusive semantic production and authentication
  authority. The captured content-free normalized-request identity and exact original CV-333 response
  join that same operation and separately hashed Home owner result. This is NEW Home-only delegated custody;
  create-only SIR-044 and its physical family are not reused. Original terminal typed values, NEW Home
  capture bytes, schema/topology and refs are immutable and mandatory-backup; pending advances require
  original SIR authority; passive retry resolution cannot synthesize outcomes or create a global writer.
  Home3 retains exact original/current nonterminal custody in the existing slot, resumes only the original
  admitted owner tuple, and carries validated activation and independent original-value pins through SIR
  rebinding and final Home publication. Current full event/token plus actual shared v2 custody authenticate
  terminal capture; exact original response disclosure preserves prior lawful effects on late refusal.
gui_related: false
gui_classification_reason: Exact original SIR custody only.
depends_on:
- SIR-042
- CV-333
- DL-045
- SP-286
- CV-339
unblocks: []
acceptance_criteria:
- Shared Integration Runtime remains the sole semantic producer and authenticator of the exact original
  Home CommandOutcomeRecord.
- Original normalized identity, outcome and response join actual command, operation, target generation,
  dispatch identity and separately hashed Home result through the same canonical receipt.
- New Home content-free capture serialization and hashes are explicit; they do not claim original SIR
  wire bytes or change existing owner hash recipes.
- Pending or unresolved original outcome custody cannot synthesize a successful terminal response or bypass
  original Home readback and append durability.
- Authentic original terminal values remain immutable and backed up; read-only retry cannot create a second
  outcome, repeat Home mutation or become a global result store.
- Home3 original/current nonterminal custody binds actual initial request, frame/acknowledgement and admission transaction; original source remains immutable and repeated resume preserves the actual owner tuple.
- Original validated activation handle/records/revision survive dependent SIR rebind and final Home capture; exact returned source, candidate, staged values and output cannot redefine their original expectations.
- Terminal Home3 custody requires complete current event/token and actual shared v2 full-value witness with exact original receipt/result/commitment joins; no semantic fallback or old-source fabrication.
- Valid Home/shared publications survive later local refusal; current authorized disclosure returns original values without another outcome or effect.
validation_surfaces:
- Plans/home_layout_event_contracts.schema.json
- Plans/home_layout_pending_receipt.schema.json
- Plans/home_layout_pending_receipt_v2_reader.schema.json
- Plans/home_layout_value_readers.schema.json
- Plans/home_layout_full_value_contract_fixtures.json
- Plans/event_payloads/workspace_layout_changed.schema.json
- Plans/home_workspace_layout.schema.json
- Plans/home_layout_event_contract_fixtures.json
- reports/event-authority-20260911/step-08-home-validation.md
- reports/event-authority-20260911/step-08-home-full-value-validation.md
- reports/event-authority-20260911/step-08-home-full-value-checks.json
risk_class: home_layout_readback_event_receipt_crash_or_replay_authority_escape
reasoning_tier: high
context_scope: workspace_layout_changed_original_sir_custody
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/home_layout_event_contracts.schema.json
- Plans/home_layout_pending_receipt.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/storage-plan.md#SP-273
- Plans/Shared_Integration_Runtime.md#SIR-042
- Plans/Contracts_V0.md#CV-333
- Plans/Decision_Log.md#DL-045
negative_constraints:
- No event admission, sibling terminal/panel closure, retention value change, runtime claim, global accounting
  change, readiness or seal.
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-046, ContractName:Plans/storage-plan.md#SP-273, ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/Decision_Log.md#DL-045


## Original delete-command delegated custody

The `restore_point_delete_result` physical family is narrow canonical delegated custody for the existing delete owner under SP-272. It retains the genuine original normalized request/IdentityEnvelope, SIR-owned CommandOutcomeRecord and CV-333 response with exact operation/topology/generation/frame/payload/result/receipt/event joins. It creates no peer outcome producer or new UI response contract. Native succeeded/deleted requires genuine original success; owner-admitted refusal/failure requires original no-effect proof. Pre-dispatch errors remain non-durable. Existing SIR normalization and hash meanings remain unchanged; owner_result_sha256 hashes only the separately closed typed owner result, excluding its custody container/outcome/response.

Resolve `restore-point-delete-result:{sha256_utf8(exact_physical_result_key)}#/result` and `#/original_dispatch_custody/original_command_outcome` by authenticated actual-row lookup, rederived exact physical key and member pointer under SP-272. This is no physical alias or digest-to-row authority. The app-root original-result duty requires this complete original custody after RP90 point/operation/event retirement. Replay preserves original request/instance/outcome/result/receipt/event and original response; only the current dispatch wrapper marks replay and original_dispatch_id. It cannot reconstruct current topology in place of original values or rerun deletion.

Original native deletion admission authenticates SP-268's actual B1 and complete fresh lifecycle gates. The initial completed-operation evidence binds B1/B3 and append acknowledgement/group; the explicitly installed SP-285 pending route consumes authentic admitted pending custody and SP-286 receipt to publish B3 without disposed B1 controls. B3 writes only operation/result, preserving the actual point snapshot and independently admitted intervening holds. After lawful retirement, original replay resolves canonical retained result plus authentic SIR/dispatcher custody without re-requiring removed point/companion/source rows. Current disclosure permissions still apply. SP-272 owns retained bytes/lifetime and the exact `Plans/restore_point_deleted_contracts.schema.json#/$defs/command_result_receipt`; SIR remains the semantic owner of the original outcome. Later retained-result resolution explicitly follows SP-285 and authenticates the exact immutable delegated capsule under SIR plus current disclosure permissions; original raw normalized payload/dispatch and B1/B3/append-group controls are not reacquired. No original value, acknowledgement or outcome is reconstructed.

For the installed SP-285 pending recovery route, actual canonical pending custody delegates the original normalized identity/payload digest, original dispatch ID and genuine nonterminal SIR outcome. Initial dispatch authentication occurs before pending publication; restart never downgrades success or recreates raw dispatch payloads. SIR alone advances that same original operation. Preserve an existing acknowledgement; if absent, acknowledge in the actual current recovery frame. Bind current full owner identity, target generation, availability, frame and revision. Resolve the actual SP-286 receipt before the final complete owner-local guard, then publish terminal companion/result/outcome/response atomically with no dependent resolver between guard and publication. Stale completion preserves pending custody and current legitimate holds; no silent redispatch or new operation is allowed.

### SIR-045 — Original delete-command delegated custody

```yaml
plan_unit_id: SIR-045
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: SIR preserves its original delete-command normalized request, outcome and CV-333 response
  through narrow delegated SP-272 custody. Full original receipt/result and identity/topology/generation/frame
  joins remain authentic after lawful RP90 retirement, permitting original-result replay without dispatching
  deletion again. Full original B1/B2/B3/source authentication gates first capture; later SP-285 canonical-row
  resolution does not reacquire disposed raw SIR or transaction/group controls and still requires current
  disclosure authority.
  Installed SP-285 pending recovery authenticates retained original dispatch custody, uses SP-286 first receipt and publishes only after the final complete owner-local runtime/domain guard.
gui_related: false
gui_classification_reason: Defines backend custody, source validation and owner-result authority.
split_recommended: false
depends_on:
- SP-272
- CV-333
- SP-285
- SP-286
unblocks: []
acceptance_criteria:
- Capture actual original request/outcome/response and successful complete append receipt; a self-issued
  hash or schema-valid snapshot is insufficient.
- Exact logical member locators resolve authenticated canonical row identity; no physical alias or peer
  outcome is created.
- No-effect refusal/failure requires owner admission; pending and pre-dispatch rejection cannot fabricate
  terminal custody.
- Replay preserves all original semantics and current disclosure checks after source retirement without
  reexecuting deletion or changing SIR hashes.
- Initial source authentication remains complete; later original-result reads authenticate immutable retained
  canonical custody and current disclosure authority without retired raw source/transaction controls or
  reconstructed outcome/receipt facts.
- For the installed SP-285 pending recovery route, actual canonical pending custody delegates the original normalized identity/payload digest, original dispatch ID and genuine nonterminal SIR outcome. Initial dispatch authentication occurs before pending publication; restart never downgrades success or recreates raw dispatch payloads. SIR alone advances that same original operation. Preserve an existing acknowledgement; if absent, acknowledge in the actual current recovery frame. Bind current full owner identity, target generation, availability, frame and revision. Resolve the actual SP-286 receipt before the final complete owner-local guard, then publish terminal companion/result/outcome/response atomically with no dependent resolver between guard and publication. Stale completion preserves pending custody and current legitimate holds; no silent redispatch or new operation is allowed.
validation_surfaces:
- Plans/restore_point_deleted_contracts.schema.json
- Plans/restore_point_deleted_read_adapter.schema.json
- reports/event-authority-20260911/step-08-restore-pair-validation.md
- Plans/restore_point_retained_read.schema.json
- Plans/restore_point_retained_read_result.schema.json
- Plans/restore_point_retained_creation_read.schema.json
- Plans/restore_point_retained_creation_read_result.schema.json
risk_class: restore_point_terminal_custody_or_false_completion
reasoning_tier: high
context_scope: event_authority_step08_restore_pair
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- EA-BINDINGS-285-RESPONSE-001
```

## Original legal-hold command and pending outcome custody

For exactly `cmd.storage.legal_hold.manage`, SIR-047 installs `owner.sir.storage_legal_hold_pending_custody@1.0.0` as the same-row delegation defined by Storage SP-288. Shared Integration Runtime remains the sole semantic producer and authenticator of the actual original CommandOutcomeRecord and the source of its CV-333 response join. Storage retains authenticated original normalized request, genuine pending progress and terminal outcome/response in the exact HoldV2 transition; it does not create a global Full Thread outcome family or peer producer. Create-only SIR-044, delete-only SIR-045 and Home-only SIR-046 are not authority for this command.

The original normalized request retains its actual full IdentityEnvelope, command/instance/operation, original dispatch ID/request ref, idempotency, actor, accepted time and exact arguments. Application/project/Server/Project Home Server/Host/Environment/topology bindings remain SIR-042's actual original values; no current topology or default identity replaces them. Source target generation is the actual SIR target generation, not a guessed topology generation. Command payload hash remains the existing hash of the normalized arguments. Full original request, outcome ref, target generation, dispatch frame and acknowledgement frame/offset/receipt must join the independently authenticated source, not merely two agreeing supplied objects.

### Durable nonterminal source and explicit resume

Before prepared Hold publication, capture the required closed SP-288 `PendingSIRCustody`, with immutable `original_source`, actual `current_source`, their complete canonical-JSON checksums, schema `pm.storage.legal_hold_pending_sir_custody.v1@1.0.0` and exact owner binding. Both sources carry actual original normalized request, full genuine nonterminal outcome, dispatch/acknowledgement identities, original outcome custody ref, capture authority/time and source stage clock. These are authenticated typed capture values; no claim of original SIR wire bytes or new serialization of the existing outcome is implied. The checksums exclude the containing capsule and are not authentication.

The outcome ref resolves only through the authenticated actual Hold row and selected set/clear slot's `pending_sir_custody.original_source.nonterminal_outcome`, with current progress at the parallel `current_source` path. The owner validates original request/operation identity and exact slot before resolving; caller-made capsule/slot paths or a nonempty ref are insufficient. On committed transition, the same original outcome ref resolves the exact retained terminal `command_outcome`; original/current nonterminal snapshots remain provenance rather than a competing outcome. `accepted`, `acknowledged` and `executing` are the only pending outcomes, with all terminal result/error/owner-result fields null. Accepted without acknowledgement preserves real absence. Acknowledged/executing requires actual receipt and frame; frame equality is equivalent to zero offset and `same_frame_acknowledged`, without inferred same-frame success.

Only an actual SIR-owned nonterminal observation may advance current custody under SP-288's complete pending-row CAS. Preserve original request/dispatch/outcome identity and the first capture; progress and observation/capture times cannot regress, and an existing acknowledgement cannot be relabelled. A first later acknowledgement carries its real frame/offset/receipt, time and capture authority and must commit as current custody before any Hold append or terminal work. No persisted terminal outcome is downgraded into missing pending provenance. Pending admission and acknowledgement publication revalidate actual binding/source plus complete current owner/domain/target/permission/writer facts after every dependent helper and before row/delegation publication; a post-write bind failure is not admission.

The explicit `resume_pending_sir` route authenticates only an actual admitted prepared Hold slot and its current authority, preserving the original operation. It does not silently replace a disappearing live source during an in-flight finish. Capture complete current row/owner/source/delegation/clock observations before dependent resolvers; after the final target/schema/clock helper, revalidate actual installed SIR owner/binding, unchanged source/delegation/clock, current permission/writer/target and complete owner fence before binding or disclosing the recovered source. No resolver follows that binding. Repeated unchanged resume and multiple admitted pending delegations are lawful without durable writes or redispatch; preserve actual authenticated owner bindings and immutable key/action/transition/capsule identities rather than clone or fabricate owner instances. A second crash may explicitly resume the durably advanced real acknowledgement again. The same final live guards apply after every resume. Missing required custody or original authority stays unavailable/protective and never becomes a generic recovery or new-operation capability.

### Terminal production and original replay

After SP-288 has actual original SP-286/CV-339 barrier receipt proof and a genuinely derived typed OwnerResult, SIR authenticates the original operation/result and privately stages its own terminal CommandOutcomeRecord and CV-333 response. This refines SIR-042/CV-333 publication ordering: those owners require authentic owner verification before public completion, not public success before delegated custody is durable. Staging grants Storage no producer authority, changes no public enum and creates no durable peer outbox.

The separate owner result is exactly `Plans/storage_retention_hold_contracts.schema.json#/$defs/OwnerResult`, schema ID `pm.storage.legal_hold_result.v1`, version `1.0.0`. `owner_result_ref` is the actual SP-288 receipt ref plus `/owner_result`; `owner_result_sha256` hashes that closed result object alone under existing RFC8785/SHA-256. Full original request/command/instance/operation/identity, argument hash, idempotency, target generation, dispatch/ack facts, outcome ref, result schema/ref/hash, receipt and sole event ref join the actual source. Clear preserves all original set custody; admitted legacy protection has no invented original set outcome or receipt.

Use a separately actual current SIR terminal clock. It cannot precede retained capture or original append acknowledgement, and must remain unchanged through final terminal admission. Fresh append observation follows its admitted current pending capture; original receipt replay retains historical times after later real progress. A discarded stage may be replaced by a genuinely later observation of the same original operation and original receipt; it is not an immutable public response.

After all receipt/custody/current-source/target validators return, revalidate selected stage/transition binding, complete staged records, captured complete source, actual live SIR source/delegation/binding and clock, then the complete current Storage owner/domain/target/permission/writer and whole-row preimage fence immediately before mutation. Hold actual exclusion through SP-288's one complete terminal row commit/readback, with no dependent resolver between final guard and publication. Source removal/replacement, stage/capture drift, clock or current authority change fails before mutation; postcommit SIR refusal cannot substitute. Publish actual original `succeeded` and CV-333 accepted/succeeded only from that complete committed slot, never an acknowledgement or schema-valid candidate. There is no incomplete immutable terminal row awaiting a later SIR patch.

Original terminal request/outcome/result/response and first receipt remain immutable and mandatory-backup. The delegated receipt/outcome resolver returns those authentic retained values under current disclosure authority without reacquiring disposed original dispatch/staging or transaction/group controls. A replay projection may identify its current transport dispatch and original_dispatch_id, while preserving original topology/time/command/operation/result/outcome/error/receipt/event identities. Passive replay/history writes no outcome, repeats no hold action, releases no protection and performs no cleanup. Current source/event inspection and current protection status remain SP-288/SP-278 duties, distinct from original receipt replay.

SP-288's old-restored-pending restriction remains exact: surviving original receipt replay is allowed; absence cannot authorize a replacement first receipt or classify old work as a fresh operation. This delegation supplies no Hold-specific fresh post-restore owner-acceptance capability. The shared exact frame/header/payload byte contract is defined in Storage Case L-2 / SP-026 / SP-236; normative byte closure supplies no native execution proof. Native authentication, owner/domain exclusion, dispatcher delivery, redb/fsync and restore remain `NOT_RUN`; schema validity and bounded adapters are not native proof or complete event depth.

### SIR-047 - Original Legal Hold Pending And Terminal Delegated Custody

```yaml
plan_unit_id: SIR-047
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  For exactly cmd.storage.legal_hold.manage, Shared Integration Runtime delegates authentic original
  normalized request, actual original/current nonterminal outcome and terminal outcome/CV-333 custody
  to SP-288's same canonical HoldV2 slot through owner.sir.storage_legal_hold_pending_custody@1.0.0.
  SIR retains exclusive semantic production and authentication. Actual acknowledgement progression,
  explicit repeated pending resume and privately staged terminal success preserve original identity
  and use final complete current owner guards before binding, disclosure or row publication. The
  separately hashed typed Hold result and exact first AppendReceipt join the original outcome;
  passive original replay never synthesizes custody or repeats a hold effect.
gui_related: false
gui_classification_reason: Original backend dispatch, owner-result, pending recovery and delegated custody.
split_recommended: false
depends_on:
- SIR-042
- CV-333
- DL-045
unblocks: []
acceptance_criteria:
- Only the exact legal-hold command receives this delegation; other command-specific or global outcome families supply no authority.
- Original/current pending source is captured from actual SIR before publication, with exact identity, real acknowledgement or absence and nonrecursive checksums.
- Real nonterminal progress preserves immutable original request/dispatch/outcome/capture and acknowledgement, with complete final owner checks before pending CAS.
- Explicit repeated/multiple pending resume preserves actual owner bindings and full current source/clock/fence state without implicit in-flight fallback or redispatch.
- SIR alone stages actual terminal outcome and CV-333 after authentic typed Hold result and original receipt proof; all source/stage/current owner helpers precede final guard and complete commit/readback before public success.
- Typed result ref/schema/hash and full original command/operation/topology/generation/frame/receipt/event joins remain exact; original set and truthful legacy absence are preserved.
- Passive original replay retains immutable values and current disclosure authority without disposed original controls, new acknowledgement or repeated hold effect.
- Old restored pending cannot first-mint; shared exact wire codec follows Storage Case L-2 / SP-026 / SP-236 and native authentication, exclusion, durability and recovery remain NOT_RUN.
validation_surfaces:
- Plans/storage_retention_hold_contracts.schema.json
- Plans/storage_retention_hold_evidence.schema.json
- Plans/storage_retention_hold_version_routes.json
- Plans/full_thread_runtime_contracts.schema.json
- Plans/ui_command_response.schema.json
- reports/event-authority-20260911/step-08-hold-validation.md
risk_class: legal_hold_original_sir_custody_or_stale_owner_false_completion
reasoning_tier: high
context_scope: storage_legal_hold_original_pending_and_terminal_sir_binding
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/storage-plan.md#SP-288
- Plans/Shared_Integration_Runtime.md#SIR-042
- Plans/Contracts_V0.md#CV-333
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- cmd.storage.legal_hold.manage
- owner.sir.storage_legal_hold_pending_custody@1.0.0
- CommandOutcomeRecord
- pending_sir_custody
- same_frame_acknowledged
negative_constraints:
- No global outcome family, peer producer, guessed original identity/acknowledgement, redispatch, automatic clear or history action.
- No fresh post-restore admission from old pending or missing receipt, complete event depth, native proof, readiness or seal.
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-047, ContractName:Plans/storage-plan.md#SP-288, ContractName:Plans/Shared_Integration_Runtime.md#SIR-042, ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/storage_retention_hold_contracts.schema.json, ContractName:Plans/Decision_Log.md#DL-045

## Original Goal start pending and terminal source custody

For exactly `cmd.chat.goal.start`, `owner.sir.goal_start_pending_custody@1.0.0` is the original Goal-specific SIR source binding. SP-294 delegates content-free command/source/outcome/result custody to its single canonical command row while SIR retains exclusive source and outcome production/authentication. This is a new explicit Goal binding. Home SIROwner, legal-hold custody and other command-specific routes retain their independent scope; none supplies inferred generic Goal admission.

Original admission authenticates the complete request, normalized owner/topology/command/operation identity, dispatch and target generations, payload digest, exact source surface, original actor/permission/return route, source origin references, creation grant and Stop/owner epochs. The original caller inputs and complete expected candidates are captured before selected validation/copy/owner builders. The source can exist before command enrollment; its own original birth and seals remain required. Once enrolled, the actual original semantic/physical/source/command/root/shared participants must match the original enrollment throughout live operations. Ordinary source/acknowledgement/decision/terminal-stage entries and final disclosures authenticate original custody directly and compare complete expected current values after their dependent helpers.

`SourceCapture` preserves original request/dispatch/outcome/identity and genuine nonterminal acknowledgement state. Original source progression is monotonic and cannot fabricate an acknowledgement, change original scope/input/dispatch, add a second operation or imply terminal success. The content-free command row captures source progression only while pending. Exact objective text is transient original input and existing Goal body/history authority; input disposal clears that transient input's custody without reconstructing it from the original argument digest. Retained audit/replay does not gain a new live input/seal requirement. This contract adds no separate transient-input TTL or source-retention policy.

An original pre-execution abort supplies genuine failed/cancelled/rejected no-effect evidence before the original body execution entry. It creates no body/revision/event and is not inferred from absent rows. An original unknown disposition preserves whether body effect is committed or unresolved and whether event proof is already issued or unresolved. It produces immutable recovery-required command custody and grants no continuation. A body accepted before later failure remains accepted with its pending custody; it is never erased to simulate atomicity across owners. A terminal unknown or no-effect result cannot be resumed into success under the same original command.

For success, SIR derives its terminal stage only from the actual original command/body/shared evidence and acknowledged original source. It independently derives the whole expected owner result and CV-333/CommandOutcomeRecord values before selected result or response builders return. The actual command owner verifies exact result schema/hash/member ref, original outcome/UI response, complete source-stage custody, current participants and the whole candidate before the single terminal publication. Genuine earlier source-stage/body/shared effects survive refusal. Accepted/acknowledged pending is not terminal result success; success is exposed only after original terminal result settlement and readback.

Original typed owner result and creation receipt references use CV-341's named logical members of the wrapped SP-294 row. A passive original read authenticates its immutable result, original body receipt and retained shared witness under current audit/installed-reader authority. The reference resolver never dispatches a command, reacquires disposed body inputs, rewrites a terminal result, or substitutes an event page observation for command result proof.

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-042, ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/Contracts_V0.md#CV-341, ContractName:Plans/storage-plan.md#SP-294, ContractName:Plans/goal_runtime_contracts.schema.json, ContractName:Plans/goal_start_command_custody.schema.json

## SIR-048 - Original Goal start pending and terminal source custody

```yaml
plan_unit_id: SIR-048
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: For the sole original Goal start command, the explicit Goal-only SIR binding owns authenticated
  source, genuine acknowledgement and immutable terminal outcome production while SP-294 holds content-free original
  custody. Independent whole-result expectations and exact logical result/receipt references preserve source and
  effect distinctions through current final authority checks.
gui_related: false
gui_classification_reason: Defines original internal command/source/body/event/result and retained audit authority
  without a visual surface.
depends_on:
- SIR-042
- CV-333
- SP-294
unblocks: []
acceptance_criteria:
- Only owner.sir.goal_start_pending_custody@1.0.0 delegates this exact command; Home and other command-specific
  owners are not generalized.
- Original source inputs and complete expected state precede helpers; source entries authenticate original birth/seals
  and actual enrolled participants.
- Acknowledgement/source progression is genuine and monotonic, preserving original request/dispatch/scope and content-free
  argument identity.
- Proven pre-execution no-effect and original unknown decisions are distinct immutable outcomes; absent rows never
  establish no-effect.
- Actual source stage, full expected result and CV-333 response join original body/shared evidence before terminal
  publication, preserving genuine earlier effects.
- Retained logical-member reads use original custody and current audit authority without acquiring live input authority
  or dispatching.
validation_surfaces:
- reports/event-authority-20260911/step-08-goal-start-validation.md
- Plans/goal_start_command_custody.schema.json
- Plans/goal_runtime_contracts.schema.json
- Plans/event_payloads/goal_runtime/goal_created.schema.json
- Plans/goal_start_command_contract_fixtures.json
risk_class: false_original_goal_creation_or_lost_command_custody
reasoning_tier: high
context_scope: original_goal_start_command_integration
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/goal_start_command_custody.schema.json
- Plans/storage_value_registry.json
node_compile_hint:
  mode: original_goal_start_prerequisite_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- reports/event-authority-20260911/step-08-goal-start-validation.md
- Plans/Decision_Log.md#DL-047
negative_constraints:
- Do not infer original authority from unchanged invalid values, selected helper results, hashes, schema registration
  or installed-role declarations.
- Do not reconstruct disposed objective/source values, roll back genuine earlier effects, restamp first receipts
  or retry an immutable terminal command.
- Do not claim native installation/dispatch/restore, current event traversal/checkpoint coverage, complete event
  depth, readiness or governance clearance.
```

<a id="original-goal-update-source-and-terminal-custody"></a>
## Original Goal update source and terminal custody

SIR-049 adopts only the existing `cmd.chat.goal.update` identity and CV-342 request/result. Actual original SIR dispatch/request/outcome custody and Goal's independently accepted full replacement agree on normalized scope/topology/operation/command instance, payload hash, dispatch frame/target generation, actor, permission, return route and original acceptance. Routing strings, copied request/outcome bytes, a creation source or a constructor map cannot supply that source. U0 retains complete source audit, exact original input and initial immutable progress/head in SP-299's actual absent-key source transaction without mutating the Goal or issuing a terminal result.

Source acknowledgement, producer occurrence, body mutation, observation/persistence and terminal acknowledgement times retain their separate original owners. Genuine Direct Save requires no new confirmation; actual agent instruction/approval resolution remains the existing provider's duty. No source field may be filled by a present default after original custody is lost.

U4 privately stages the authentic typed result, original CommandOutcome and central UICommandResponse through their actual original issuers. It captures the exact current admitted progress head and terminal-selected immutable epoch, checks every complete source/result/outcome/response/physical member join, and atomically publishes those original members plus `StorageTerminal` at the actual original SIR terminal boundary. No SIR outcome becomes terminal before its joined members, and later copying or repair cannot establish the original atomic result. If native topology cannot supply that boundary or an explicitly supported equivalent original member transaction, terminal issuance stays unavailable while earlier body/event effects remain true.

Success requires independently authenticated original body receipt and shared event/first-receipt/full-value custody. No-effect requires proved zero accepted body/event effect and safe original pending release. Unresolved/partial results use the exact existing recovery_required/terminal_unknown meaning only if the original typed result is representable and admitted. CV-333 result hashes remain RFC 8785, separate from SP-299's exact arbitrary-precision physical encoder. Known unsupported numeric routes refuse before coupled work wherever knowable; late discovery preserves exact original progress/effects and leaves terminal unavailable. A committed-body recovery_required result needs the same original numeric body facts and cannot bypass that limitation.

Terminal result/outcome/response and selected progress epoch are immutable. Duplicate identity with different original bytes/source refuses; genuine replay returns exact original members with only CV-333 replay decoration and performs no body/event/source reissue. Later original-owner effect recovery may advance progress/head without changing the old terminal selector/hash/snapshot or turning its unknown command into success. Missing original old epoch/result custody makes replay unavailable, not a lookup against the current head. Audit is content-free and does not reconstruct purged input. Actual current installation and audit checks apply after all returning helpers at final staging, publication and disclosure.

SIR-049 explicitly consumes SP-299's terminal-members audit selection only through the existing original command replay authority. The actual normalized original identity selects exactly the SourceAudit/StorageTerminal and Terminal.terminal_progress_selector/terminal_progress_sha256; compare its complete key/scope/operation/epoch and original snapshot outer hash, source/member origin and unchanged typed result/outcome/CV-333 response joins. No event-to-command reverse lookup, Goal-created member mapping, new command variant or current-head substitution supplies identity. This retained route does not require an ordinarily visible Goal, disposed input/approval controls or the old SP-278 source generation. It still requires original admitted terminal/result/shared-publication custody and current app/Project/audit/root/installation/migration/backup/deletion/hold authority. Actual later owner recovery can advance progress without changing the original unknown terminal, selected epoch, result or response.

Capture the independently authentic original complete terminal response and permitted CV-333 replay decoration before any returned-value resolver/copy/codec; after the last helper compare the full candidate and all exact original members/current authority at the held SIR disclosure boundary, with no helper or callback gap before release. If the exact old epoch/member or original issuer custody is missing, replay is unavailable. A nonterminal operation remains pending/unresolved; neither a genuine event observation nor a later succeeded owner effect invents a terminal response or upgrades an already issued unknown. This is original read/replay composition only: no source/body/progress/event/result reissue, acceptance replay, pending release, checkpoint or runtime continuation occurs. SP-299's separately guarded input reader cannot be called implicitly to bypass current content deletion, and an audit result cannot reconstruct input or become an original dispatch object.


### SIR-049 - Original Goal Update Capture And Immutable Terminal Join
```yaml
plan_unit_id: SIR-049
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  The existing Goal update command retains its genuine original source and publishes authentic typed
  result, SIR outcome, central response and terminal audit in one original atomic member boundary,
  preserving immutable unknown and replay semantics while original effect recovery remains separate.
  Retained replay resolves the exact original terminal-selected epoch and members under current audit
  authority through one complete after-helper disclosure boundary, independently of current body/event
  visibility. The app Goal update sibling uses the same original accepted-operation/result/replay
  discipline under its explicit scope-aware version map. Historical Project V2/V3 typed bytes and all
  partial/unknown source predicates remain exact; null is not cast into their identity domains.
gui_related: false
gui_classification_reason: Defines existing-command source, event, storage and result publication without
  a new visual surface.
depends_on:
- SIR-048
- CV-333
- CV-342
- SP-299
unblocks: []
acceptance_criteria:
- Original SIR source and independently accepted Goal change join complete normalized request/dispatch/scope/topology/actor/permission/return
  facts before U0 admission.
- Producer occurrence, body mutation, original dispatch and terminal acknowledgement times retain their
  independent owner meaning without guessed defaults.
- Authentic result/outcome/response preparation remains unpublished until the exact terminal-selected
  progress snapshot and all original members commit atomically.
- Success, proved no-effect and admitted unknown retain exact effect meanings; unsupported exact RFC-8785
  numeric terminal routes preserve effects with terminal unavailable.
- Immutable terminal-selected epoch/source/result custody survives later original progress recovery; duplicate
  replay cannot re-execute or rewrite a terminal, substitute the current head, or reconstruct disposed input.
- Replay captures exact original members and compares its complete decorated response after the final helper
  under current owner/audit/source custody through release; event inspection and audit read do not issue replay authority.
- Actual current original installation/audit and final after-helper member checks are mandatory; copied
  wrappers, old creation enrollment and unavailable providers grant no source or terminal authority.
validation_surfaces:
- Plans/goal_update_command_custody.schema.json
- Plans/goal_update_schema_resources.json
- Plans/goal_updated_consumer_contracts.schema.json
- Plans/goal_updated_consumer_resources.json
- reports/event-authority-20260911/step-08-goal-update-validation.md
- reports/event-authority-20260911/step-08-goal-update-checks.json
risk_class: false_original_update_or_lost_accepted_effect
reasoning_tier: high
context_scope: original_goal_update_sir_source_and_terminal
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/goal_update_command_custody.schema.json
node_compile_hint:
  mode: original_goal_update_prerequisite_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-039"
  - "Plans/Decision_Log.md#DL-045"
  - "Plans/Decision_Log.md#DL-047"
  - "Plans/Goal_Runtime_System.md#GRS-064"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
negative_constraints:
- Do not infer accepted source or native atomicity from a schema, copied owner map, result-shaped value
  or fixture.
- Do not reconstruct disposed input, change original terminal outcomes, borrow creation authority or claim
  current event-consumer depth.
owner_hints:
- Plans/Goal_Runtime_System.md
- Plans/Shared_Integration_Runtime.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.updated adopts U1-U7/W1 and SIR-1130 original approval/source/result joins. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-049, ContractName:Plans/storage-plan.md#SP-299, ContractName:Plans/Goal_Runtime_System.md#GRS-068, ContractName:Plans/Contracts_V0.md#CV-342

### SIR-050 - Original Cancel acknowledgement terminal and replay

```yaml
plan_unit_id: SIR-050
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: The existing original SIR cancellation dispatch captures its genuine normalized operation and
  acknowledged source, then prepares and publishes original result/outcome/response in the same actual terminal
  transaction. Terminal unknown remains the issued original after later recovery; retained replay selects that
  immutable member and CV-333 decoration only. A successful cancellation uses SIR succeeded, while command
  cancelled/error is not cancellation success.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- SIR-049
- GRS-073
- SP-304
- SP-305
- CV-333
unblocks: []
acceptance_criteria:
- Actual accepted dispatch and original user acceptance precede source capture; caller-built valid request
  or source ref is insufficient.
- Original acknowledged source commits before the exclusive append reservation.
- Private TerminalInput/TerminalPrepared remain complete and unpublished until the actual result/outcome/response/Terminal
  atomic release.
- Known or unknown genuine Stop/receipt/owner/event/control effects cannot return zero effects or success by
  reinterpretation.
- Retained replay preserves exact original terminal and epoch after later head advance, with only CV-333 replay
  decoration.
validation_surfaces:
- Plans/goal_cancel_command_custody.schema.json
- Plans/goal_execution_binding_custody.schema.json
- Plans/goal_cancel_schema_resources.json
- python3 scripts/pm-plan-index.py validate
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: sir-050_original_cancel_contract
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
negative_constraints:
- No fifth Goal state, objective/body revision mutation, child/tool settlement list, new command or peer handler.
- No raw Goal content in indefinite audit, new retention limit, silent codec substitution or fabricated original
  receipt.
- No native execution proof, full event-depth verdict, WorkNode/readiness admission or governance seal.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts W2 and ATS-1117 original no-association source/Stop/first-receipt/control/terminal and immutable replay boundaries; it does not borrow the Plan or Workflow source.


##### Original SIR private prepared input

TerminalInput is the complete actual original source audit, exact selected immutable progress and selector/hash, original current nonterminal CommandOutcomeRecord, authentic typed result/ref/hash and expected SIR owner epoch. TerminalPrepared.input_sha256 is SHA-256 of UTF8(pm.goal.cancel.sir_terminal_input.v1), one actual LF byte and exact local canonical JSON of all TerminalInput fields. It excludes only the later TerminalPrepared because that object is not an input member; no input field is omitted. Actual source/result/owner preimages are captured independently before helper staging. CV-333 owner_result_sha256 is separately verified in its unchanged RFC8785 domain. The actual original SIR method owns the private unpublished prepared candidate and transaction participant; its serialized participant_ref supplies no handle. After all helpers it compares full original input, current source/progress/owner and complete candidate before the one original terminal publication. No input/early source hashes the future terminal; no future source/codec witness commits its containing input. A prepared token cannot be reconstructed to impersonate the original owner.

The exact narrow original owner roles are `owner.sir.goal_cancel@1.0.0` and `owner.goal.cancel@1.0.0`; `owner.goal.host_stop@1.0.0` names the actual effective Goal host epoch owner. They are declarations for this existing operation and original dispatch, not callable alternate constructors. Before first returning helpers each original issuer captures actual accepted action/source/identity and complete permitted result; after the final helper it independently validates the complete actual source/owner/typed candidate/epoch/codec predicate with no helper gap to publication. SP-305 requires genuine original SIR acknowledgement and committed readback before the exclusive append reservation.

Retained replay reads exact immutable Terminal and its original progress epoch, preserving original request/result/outcome/response and applying only CV-333 original_dispatch_id/replayed decoration. It never dispatches again, relatches Stop, emits a new event, republishes control, or changes prior unknown to success. Current-body visibility is not an audit prerequisite; actual current app/Project audit authority and original physical/source/codec/retention installation remain required. Recovery may settle genuine pending effects under their owners but cannot rewrite the original issued terminal result. SP-304 owns the exact source-to-terminal stage predicates, fixed original error profile and no-effect/unknown branches.

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-073, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/Contracts_V0.md#CV-347, ContractName:Plans/storage-plan.md#SP-305

### SIR-051 - Original bound Plan acknowledgement, terminal and retained replay custody

SIR-051 integrates the existing cmd.chat.goal.cancel bound Plan profile with GRS-076 and APR-017 through the same original SIR dispatch/result owner. It adds no public command, peer dispatcher, synthetic PlanCancelRequest or new CommandOutcomeRecord state. The existing complete cancellation result, original owner identity, acknowledgement, outcome/response and immutable terminal schemas remain exact.

Original C-source may have an accepted nonterminal outcome. The actual SIR owner must issue and durably read back its genuine original acknowledgement, or an executing successor that preserves that acknowledgement, before the original append owner acquires the exclusive cancellation reservation. Preserve the actual acknowledgement receipt and frame offset, complete normalized/dispatch/command-instance identity and all target/topology/operation generations. Missing acknowledgement is unavailable before C-stop; an assumed zero or copied matching outcome is not authority. This order permits acknowledgement to use its own original append authority without waiting behind a later cancellation reservation.

C's existing AssignmentInput/AssignmentAudit commits the entire authentic acknowledged source and physical selection, original source/binding, original reservation, event term tree, complete numeric domain, original codecs and exact control/progress bounds. That C assignment is issued before Plan BeforeStopPrepared and never consumes its future hash or effects. Plan preparation then consumes the identical genuine current_cancel_assignment. Preserve SP-305's exact assignment input/domain prefixes, LF and complete local Goal JSON preimages. All actual current original sources/owners and both independently prepared domains must remain valid at C-stop. No Plan preparation work may smuggle an append under the already held fence; genuine release/abandonment and fresh pre-Stop preparation is required if its actual work needs competing append authority.

No-bound Plan-version leaves remain null. Bound SucceededResult's nested OwnerSettlement.original_execution_binding.plan_version is the exact original nonnull positive integer singleton, with no new ceiling or alternate codec. All nested original result, receipt, publication, control, SIR outcome/response generations and acknowledgement offsets preserve the complete existing inventory. The CV-333 whole-result RFC8785 contract, original producer JCS and complete EventRecord MessagePack remain separate. Retained SIR carriers continue to use their existing exact Goal JSON and complete original transport schemas; this integration introduces no extra JCS projection for outcome/response. Unrepresentable exact original values are route unavailability, never rounded/stringified/omitted state.

Original cancellation_id equals SourceAudit.normalized_identity.operation_id; cancellation receipt accepted_at and event payload cancelled_at_utc equal the exact original producer occurred_at_utc bytes. Plan/Scheduler commit times, SourceOrigin issuance, Storage observations, Run settlement and later compaction times are distinct original sources and never overwrite the Goal acceptance time. No new EventRecord field, event or cancellation receipt field is introduced. Progress retains original 0..7 phase/path rules and no retry increment. Actual append consumption replaces the unused-reservation check with genuine original full EventRecord/append/first-receipt custody for later terminal publication; serialized audit is neither an unconsumed native fence nor an effect.

`BoundTerminalEntry` is only the succeeded branch after actual assignment and current original Plan settlement; it requires unchanged TerminalInput with SucceededResult. `BoundUnsettledTerminalEntry` preserves TerminalInput NoEffectResult or RecoveryRequiredResult without requiring AssignmentAudit or Plan effects. A preparation refusal before assignment issuance may still use the authentic original zero-effect proof and original SIR predicate. Unknown truthfully binds its original selected immutable progress and original effect evidence. Prior acknowledgement, sequence allocation, Stop or genuine owner work is not erased, and no_effect never labels this operation's real partial cancellation effects as absent.

`BoundRetainedReplayEntry` is only passive replay of an original succeeded terminal. It joins original SourceAudit, immutable terminal/result/outcome/response/progress identity and APR-017's authentic RetainedEffectReadSuccess from the original published compact Plan/Scheduler effect/result/origin custody. The original normalized command/request/idempotency/operation and current actual SIR replay principal/permission must agree. The retained reader needs the genuine original first-settlement origin, not a newly reconstructed full Run, old Plan preparation or expired action lease. Source retirement does not by itself invalidate those retained immutable original objects. Returned action_authority remains none.

`BoundUnsettledReplayEntry` instead preserves passive immutable no_effect/unknown replay through the original SIR custody/proof/permission route and requires no nonexistent Plan effects. A later genuine owner recovery cannot mutate an original unknown to success. The original terminal-selected progress snapshot and hash remain unchanged even if the current progress head later advances. No retained route reopens C-owners/C-publish, supplies first-publication current settlement, reacquires a consumed append reservation, emits a second event, repeats Plan/Scheduler mutation or fabricates any missing original receipt. Conflicting/missing original custody remains unavailable under the original result vocabulary.

Every independently callable original participant captures complete authentic inputs, native participant/root/registration/operation/currentness/permission/deletion/hold sources, all beforeimages and the independently derived full permissible output before any returning helper. After all returning parsers, builders, codecs, resolvers, copies and comparators, it repeats one pure full-native and whole-candidate predicate with no helper, callback, logger or async gap to its own commit or passive disclosure. The outer publisher also checks the complete joined result. Original readback precedes dependent publication. Shape, detached hashes, matching names and serialized leases do not authenticate authority. Refusal preserves every genuine prior effect and unrelated original member.

This is a source-contract integration. Native installation, original issuer authentication, all-writer enrollment, safe-stop/callback exclusion, exact codec execution, redb atomicity/fsync/crash behavior, source/result replay, backup/restore and Janitor execution remain NOT_RUN. No new public command, event, Goal state, WorkNode, NodeSeed, readiness admission, event-depth pass or governance seal follows.

```yaml
plan_unit_id: SIR-051
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Original bound Plan acknowledgement, terminal and retained replay custody. Genuine original
  acknowledgement and durable readback precede cancellation append reservation and complete C assignment
  precedes Plan preparation.
gui_related: false
gui_classification_reason: Defines original owner, schema, storage or verification contracts.
split_recommended: false
depends_on:
- SIR-050
- GRS-076
- SP-307
unblocks: []
acceptance_criteria:
- Genuine original acknowledgement and durable readback precede cancellation append reservation and complete
  C assignment precedes Plan preparation.
- Bound successful terminal/result hashing preserves every original codec, identity, numeric domain and
  accepted-time byte.
- Success-only retained Plan-effect replay is distinct from original no_effect/unknown terminal and replay
  paths without nonexistent dependencies.
- Replay preserves immutable terminal/result/outcome/response and original progress snapshots, grants
  no current publication authority and never repeats effects.
validation_surfaces:
- Plans/assistant_plan_cancel_bound_entry.schema.json
- Plans/assistant_plan_cancel_contracts/bound-method-adoptions.json
- Plans/assistant_plan_cancel_contracts/bound-semantic-obligations.json
- Plans/goal_cancel_command_custody.schema.json
risk_class: goal_cancellation_original_authority_or_effect_loss
reasoning_tier: high
context_scope: sir_051_bound_plan_custody
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
negative_constraints:
- No public command, event, Goal or Plan lifecycle expansion, peer owner or fabricated original effect.
- No native field redaction, numeric coercion, new retention policy, full runtime archive or automatic
  deployed migration.
- No model/native execution, WorkNode/NodeSeed/readiness admission or governance seal.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts M1-M9/W2 and SIR-1131 original bound-Plan accepted-source/result custody. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.



### SIR-052 - Original Workflow cancellation acceptance, terminal and retained replay

SIR-052 selects the GRS-078 Workflow cancellation profile through the existing `cmd.chat.goal.cancel`, `handlers::goal_runtime::goal_cancel` and original `owner.sir.goal_cancel@1.0.0` / `owner.goal.cancel@1.0.0` owners. It adds no command, peer dispatcher or CommandOutcomeRecord state. Before C-source or any operation effect, the genuine original accepted dispatch selects `pm.goal.cancel.result.v3` with descriptor path `Plans/goal_runtime_workflow_cancel_contracts.schema.json`, pointer `#/$defs/GoalCancelResultV3`. This is the complete seven-definition central successor; all six prior definitions remain exact. The original accepted V2 result selection is immutable. An already accepted old operation cannot switch to V3, use new Workflow keys or consume a new adapter, and new V3 dispatch admits only the actual single Workflow association established by the full original source.

Original normalized command, command-instance, operation, project/thread/Goal, target, producer, source surface, return route, permission and owner epochs remain those actually accepted under SIR-050 and GRS-073. A caller-built valid descriptor, source or normalized envelope grants no acceptance or owner authority. C-source publishes authentic SourceAudit and versioned source_admitted progress/head together, with the genuine original binding selection under the same exclusion. It cannot demand a future progress head. The actual SIR owner durably issues and reads back its original acknowledgement or preserving executing successor before BeforeStopReadiness and C-stop. Preserve complete acknowledged outcome, original receipt/frame offset and all generations; absence is not zero. This acknowledgement may use its own original append authority before any later Goal cancellation append reservation exists.

For this Workflow profile, BeforeStopReadiness qualifies complete known source values and all admitted genuinely runtime-derived numeric/codec domains. It is not an exclusive append or rotation fence and does not reserve a sequence. Full D05 and positive D06 owner disposition run after Stop and receipt under GRS-078; D06 may issue its own original Workflow terminal event and first barrier. Only after those original owner effects and event_ready does Storage acquire this Goal event's one genuine late append/rotation/selection reservation, validate all actual assigned values, issue LateAssignmentAudit and append the original Goal cancellation event. No exclusive Goal append fence spans Stop, D05 or D06. The original bound Plan V2 order in SIR-051 remains its separate profile. Lost/released late reservation does not permit a second assignment or reacquisition in this new profile; actual prior Stop/receipt/owner/event/control facts survive truthful unavailable/unknown disposition.

The existing complete SIR TerminalInput and TerminalPrepared meanings apply through the complete new Goal custody definitions. TerminalInput contains the entire authentic original source audit, selected original immutable progress value and selector/full outer hash, actual original current nonterminal outcome, complete typed V3 result/ref/hash and expected SIR owner epoch. SucceededTerminalEntry and UnsettledTerminalEntry also supply the entire original physical progress epoch wrapper. The selected immutable epoch must agree with the terminal staging input and cannot be replaced by a later mutable head. Each current phase independently fetches the complete head and selected epoch required by GRS-078; historical argument hashes authenticate the actual original issuing phase, not equality with a later fresh current argument.

TerminalPrepared.input_sha256 preserves SIR-050's exact preimage: UTF8(`pm.goal.cancel.sir_terminal_input.v1`), one actual LF byte and the complete exact local Goal JSON of all TerminalInput fields. It excludes only the later TerminalPrepared object, which is not an input member. No source hashes a future terminal or its containing input. CV-333 owner_result_sha256 remains the separate whole-result RFC8785 domain; original producer JCS, stored Goal JSON and full EventRecord MessagePack remain separate codecs. The complete ten-root numeric inventory in `Plans/goal_workflow_cancel_contracts/numeric-paths.json` preserves every original result, outcome/response, nested receipt/publication and progress field and every original null/branch alternative. Original exact values are never rounded, stringified, omitted or narrowed to make a codec pass. Actual late assignment must be representable under every required original codec before Goal append and terminal success, preserving genuine earlier effects if it is not.

Successful terminal publication requires the complete SucceededTerminalEntry, full current native positive disposition in its native realm and OriginalGoalAppendReadback: whole EventRecord, actual full frame, source/sink/manifest/assignment, current generic checkpoint/generation/frontier/read token/index row, full-value result, original first receipt and authenticated custody. All exact original Goal/Workflow/D05/D06/Stop/receipt/operation/source identities agree. C-publish's authentic post-publication control has cleared only cancellation_pending, installed the receipt marker and advanced its control epoch; terminal success verifies that actual state and never requires a vanished earlier pending slot. Original body text, revision/history/timestamps and latched Stop retain their unchanged original obligations. The independently prepared full result, original outcome/response and immutable versioned terminal publish together at the actual SIR transaction boundary. SIR `succeeded` means successful cancellation; command cancelled/error is not success.

UnsettledTerminalEntry instead requires the full original TerminalInput and selected progress with NoEffectResult or RecoveryRequiredResult. It does not require nonexistent D05/D06 settlement, readiness/assignment, append or success records. An original known pre-Stop refusal may use its complete authentic no-effect proof under SIR-050; any genuine partial cancellation effect cannot be erased by that label. Unknown keeps the exact original selected epoch and original effect evidence. A later actual recovery may classify or finish genuinely owned pending effects but cannot rewrite an already issued unknown terminal as success or refresh original accepted time.

SucceededRetainedEntry plus the separate RetainedWorkflowEntry supports passive replay only. It authenticates the complete original SourceAudit, immutable Terminal/result/outcome/response, entire original selected StorageProgress epoch, compact original WorkflowScopeProof and LateAssignmentAudit, and complete retained D06 disposition/result/origin through their actual retained owners. UnsettledRetainedEntry preserves original no_effect/unknown replay without nonexistent success metadata. Actual current passive SIR/Storage/app/Project authority and lawful deletion/hold/backup controls remain mandatory; current Goal/Workflow bodies, current start, current D05 success and former action leases are not retained-audit requirements. CV-333 original_dispatch_id/replayed decoration is the only replay decoration. Neither retained route dispatches, relatches Stop, republishes control, appends, reacquires a reservation, recreates custody or grants action authority. Independent current Event inspection requires its genuine full current SP-278 source and original first append custody; retained terminal/receipt/hash survives only as its own original fact and cannot reconstruct expired Event bytes. SIR-053 selects the explicit GRS-081/SP-313 private source-reader and inspector-v2 graph for this originally accepted Workflow V3 profile; no original command/result acceptance or V2 reader is reinterpreted.

Every upper SIR/Goal boundary and lower returning helper independently obtains its full authentic typed input, whole permissible candidate and actual original native owner/root/registration/operation/codec/epoch/current permission/deletion/hold/backup participants before helpers. After every helper and after all helpers, it reevaluates the complete pure source/owner/candidate predicate with no helper, callback, async gap or unguarded publication before its specific commit or passive release. Actual original readback precedes dependent publication. A caller's JSON, hash, prior validation or serialized participant_ref cannot recreate a capability. Missing/revoked source makes this call unavailable without switching source, entering recovery implicitly or removing genuine prior effects.

This is original source-contract adoption. The separate v3 Workflow event producer/consumer/projector/checkpoint/source-query/backup routes and actual native owner/writer/codec/root/backup enrollment are prerequisites to installation. Native execution, schema instances, codec/transaction/fsync/concurrency/crash/replay/restore qualification, family depth and global safe-stop remain unproved. Original Goal state and command semantics, event membership, policy lifetimes and governance posture do not change through this source adoption.

```yaml
plan_unit_id: SIR-052
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Original Workflow cancellation acceptance, terminal and retained replay. Original acknowledgement
  and immutable result descriptor selection precede readiness and Stop without creating a new command or dispatch
  owner.
gui_related: false
gui_classification_reason: Defines native owner, typed source, physical custody and verification semantics without
  a visual surface.
split_recommended: false
depends_on:
- SIR-050
- SIR-051
- GRS-078
unblocks: []
acceptance_criteria:
- Original acknowledgement and immutable result descriptor selection precede readiness and Stop without creating
  a new command or dispatch owner.
- Whole TerminalInput, original selected immutable progress, exact local Goal JSON input commitment and separate
  CV-333 result commitment retain their original domains.
- Successful publication requires actual current full native and EventRecord custody plus authentic post-publication
  Goal control.
- Unsettled and retained branches keep full phase-specific inputs without invented success metadata or disposed
  historical bodies.
- Each upper and lower owner repeats authentic complete entry and final predicates before its own publication
  or disclosure.
validation_surfaces:
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
- Plans/storage_value_registry.json
risk_class: original_goal_workflow_source_custody_or_native_admission_drift
reasoning_tier: high
context_scope: sir_052_original_source_contract
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/goal_runtime_workflow_cancel_contracts.schema.json
- Plans/goal_workflow_cancel_schema_resources.json
- Plans/goal_workflow_cancel_contracts/entry-boundaries.json
- Plans/goal_workflow_cancel_contracts/methods.json
- Plans/goal_workflow_cancel_contracts/numeric-paths.json
- Plans/goal_workflow_cancel_contracts/physical-profiles.json
- Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json
source_atom_ids: []
negative_constraints:
- No public command, event-membership, Goal lifecycle or retention-policy expansion.
- No fabricated source, absence, original acceptance, native authority, receipt, reservation or retrospective
  enrollment.
- No numeric coercion, lossy codec, stored header relabelling, dropped diagnostic branch or rewritten immutable
  terminal.
- No WorkNode/NodeSeed/runtime/readiness/event-depth/global safe-stop or governance claim from source adoption.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts M1-M9/W2 and SIR-1131 original Workflow accepted-source/result custody. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/goal_runtime_workflow_cancel_contracts.schema.json, ContractName:Plans/goal_workflow_cancel_schema_resources.json, ContractName:Plans/goal_workflow_cancel_contracts/entry-boundaries.json, ContractName:Plans/goal_workflow_cancel_contracts/methods.json, ContractName:Plans/goal_workflow_cancel_contracts/numeric-paths.json, ContractName:Plans/goal_workflow_cancel_contracts/physical-profiles.json, ContractName:Plans/goal_workflow_cancel_contracts/schemas/storage-profile-composition.schema.json


### SIR-053 - Explicit private Workflow cancellation inspector selection

SIR-053 selects the explicit goal_workflow_cancel_current_inspection.v2 private graph from Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json, its complete methods map and Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json for the GRS-081/SP-313 source-reader and inspector. Actual native original Goal/SIR/Storage owners must register and qualify that whole descriptor/resource/codec/private-source/disclosure graph before exposure. The complete request/private entry/success/unavailable/result roots remain explicit; names, schema IDs or source adoption do not install native authority.

The original accepted command remains cmd.chat.goal.cancel and its genuine immutable Workflow acceptance remains goal_workflow_cancel_late_assignment.v1 / pm.goal.cancel.result.v3 with the whole existing GoalCancelResultV3 central descriptor. This passive private graph adds no public dispatch, command result, SIR state, acknowledgment, terminal or replay decoration. A caller, present command catalog, schema-valid bundle or private method selection cannot choose or upgrade an old operation profile. Original no-association/bound Plan V2 selections and their active original readers remain exact. Inspector v1 remains its whole original source lineage; v2 is never an implicit signature widening.

The separately callable private read_original_inspection_custody.v1 authenticates and returns only the complete original inspection custody under SP-313. The calling inspect_current_event.v2 independently authenticates the entire original custody and actual current Event/first/full-value/late-assignment source; it cannot delegate away admission to a successful helper. Whole-source/current-owner/candidate predicates apply before helpers and after the final returning helper with no subsequent callback/logger/copy or mutable disclosure gap. Only the existing narrow EventObservation or typed unavailable leaves the inspector; the complete private producer/source/receipt bundle stays within qualified original owners.

Neither passive method requires a successful terminal, current Goal body, D05/D06/current Start or renewed late reservation to report an authentic preterminal original Event. Current event_ready/event_unknown custody remains admissible only with genuine current append evidence and all original joins. Missing acceptance/source, stale selected head, revoked disclosure or contradictory genuine evidence is unavailable; no recovery, source substitution, second append, acceptance refresh, earlier-effect rewrite or action authority follows. SIR-052 original terminal/retained routes and BRS-026 recovery/source-lifetime obligations remain unchanged. Native installation/execution and Event-depth/codec/crash/restore qualification remain independently unproved.

```yaml
plan_unit_id: SIR-053
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
gui_related: false
title: Explicit private Workflow cancellation inspector selection
canonical_text: SIR-053 selects the explicit goal_workflow_cancel_current_inspection.v2
  private graph from Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json,
  its complete methods map and Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json
  for the GRS-081/SP-313 source-reader and inspector. Actual native original Goal/SIR/Storage
  owners must register and qualify that whole descriptor/resource/codec/private-source/disclosure
  graph before exposure. The complete request/private entry/success/unavailable/result
  roots remain explicit; names, schema IDs or source adoption do not install native
  authority.
unblocks: []
acceptance_criteria:
- Complete original source graph and independently enforced entry/final passive boundaries
  are selected.
- All original accepted profiles, stored wrappers, keys, producer routes and source
  lifetimes remain unchanged.
- Native installation and execution, Event depth, readiness and governance remain
  independently unqualified.
depends_on:
- SIR-052
- GRS-081
- SP-313
validation_surfaces:
- Plans/Goal_Runtime_System.md#GRS-078
- Plans/Shared_Integration_Runtime.md#SIR-052
- Plans/storage-plan.md#SP-304
- Plans/storage-plan.md#SP-310
- Plans/Backup_Restore_System.md#BRS-026
- Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json
- Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json
- Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json
risk_class: original_goal_inspection_source_or_disclosure_drift
reasoning_tier: high
context_scope: sir_053_source_contract
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Goal_Runtime_System.md#GRS-078
- Plans/Shared_Integration_Runtime.md#SIR-052
- Plans/storage-plan.md#SP-304
- Plans/storage-plan.md#SP-310
- Plans/Backup_Restore_System.md#BRS-026
- Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json
- Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json
- Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json
- Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json
source_atom_ids: []
negative_constraints:
- No public command/result/Event/Goal-state or original accepted-profile change.
- No source reconstruction, new archive, lifetime extension, implicit recovery or
  original authority fabrication.
- No native writer/capability, projector/checkpoint, Event depth or runtime qualification
  from source adoption.
```

Amended 2026-11-05 (DG-OWN-C, DL-045): Exactly goal.cancelled adopts W2 and SIR-1131 original private current-inspection source selection and final disclosure. The complete new contract is `Plans/goal_own_c_contracts/protocol.md`; full inherited-root executable coverage remains required. Native execution stays NOT_RUN.


ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-078, ContractName:Plans/Shared_Integration_Runtime.md#SIR-052, ContractName:Plans/storage-plan.md#SP-304, ContractName:Plans/storage-plan.md#SP-310, ContractName:Plans/Backup_Restore_System.md#BRS-026, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-entry-boundaries.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-methods.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/current-inspection-source-routes.v2.json, ContractName:Plans/goal_workflow_cancel_contracts/schemas/current-inspection.v2.schema.json, ContractName:Plans/goal_workflow_cancel_current_inspection_schema_resources.v2.json


### SIR-054 - Process Facts And Server Resource Projection

```yaml
plan_unit_id: SIR-054
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  D2/D7–D13, G4/G5/G7; DL-255. OperationalAwareness consumes ObservableWork across all platform owners;
  add thread Processes, two status items, Agents/Processes/Resources, tray/project badge and composer
  attention as filtered consumers. Agent registry/lineage is the owner link, no view-private list or
  status. Extend process work with owner_thread_id, completion_delivery agent|user|quiet, holds_reply,
  current input_request(prompt, detected_at, generation, quick_answers), stopped_by, and process_facts_ref
  present in subject_refs. Keep non-process work free of process payloads. Executor/terminal owns
  subordinate ProcessFacts: stable process_facts_id, observable_work_id, Project/server/environment
  identity, pid, pid_start_time, process_group, command, cwd, ports, exit_code, ended_reason
  exited|stopped_by_user|stopped_by_agent|stopped_with_owner|lost, output_ref with bounded head/tail and
  omitted_line_count, stoppable and restartable. Bind stop/input/restart to current identity/generation;
  whole-group SIGTERM then SIGKILL after 3 s, Stopping until observed exit, ended stop idempotent. Input
  only safe-first plain yes/no, other prompts to Terminal; protect secret/permission ownership. Host
  monitor owns ServerResourceSample: stable sample_id, project_id/server_id/environment_id, sampled_at,
  freshness current|partial|stale|unavailable|conflicted, cpu_percent,
  memory_used_bytes/memory_total_bytes, per-process CPU/memory and ports. Unknown values are null with
  reason, never synthetic zero; process identity includes pid_start_time. Resources alone subscribes while
  open and visible; close/hidden cancels sampling and stale generations never repaint a newer Project/tab.
  No CPU/RAM status-bar indicator. D9 defaults scripts/tests/builds to agent, servers/watchers/databases
  to user; quiet suppresses delivery. Delivery is idempotent per work completion generation, coalesces
  notices, never wakes a user-stopped thread; holds_reply is independent. Detect/reconcile restart before
  Lost, tell owning agent once, no silent kill on idle unload. System services are read-only and excluded
  from stop sets. New completion/input semantic events remain non-emitting candidates pending Event
  Authority; existing owner state/receipt families are reused without changing admitted event schemas.
  Static companion records are specifications, not native handlers or evidence admission. G6: Clear
  Finished hides finished records in the invoking view only and deletes no owner record, retention state
  or other view. Runtime record ownership and completion delivery are unaffected. D2/D10/G4: ProcessFacts
  and ServerResourceSample inherit the authoritative parent/source scope_kind and identity. Project scope
  requires a nonempty project_id; application scope uses project_id null, including platform services and
  host samples with no active Project. A mismatched scope or owner join refuses before display/control;
  never invent a default Project. Application-wide views do not grant permission over their target
  Projects, servers or environments. QA2 Q12/Q13 (DL-258; GUI 7d586bad18): read-only Resources projects
  shared This computer/Puppet Master service rows plus the current Project’s own server/environment work.
  This does not infer a Project owner for shared services, expose another Project’s private rows or widen
  WorkTarget mutations. Q13 expires only the dock projection’s non-needs process/scheduled line after
  60000 ms per thread/run; the work, source facts, availability and native commands remain owned here.
  Source sampling is still Resources-visible-only and stale/currentness-fenced. Approved app
  Goal/Crew/Assistant Plan/scheduled targets also consume these authoritative app
  ProcessFacts/ObservableWork rows with real thread/Computer and generation. Only later work after
  conversion changes attribution; shared service reads grant no extra control.
gui_related: false
gui_classification_reason: Defines owner authority, record semantics or lifecycle.
split_recommended: false
depends_on:
- DL-255
- EP-043
unblocks: []
acceptance_criteria:
- Process work references subordinate ProcessFacts in subject_refs; non-process records need no process payload,
  and missing joins reject.
- Stop identity includes pid/start/group/owner/generation; 3 s graceful/force sequence is idempotent and stays
  Stopping until observed exit.
- 'Every fact/sample matches its authoritative source scope: project requires a real Project, application requires
  project_id null; unknown values use null/reason and host memory cannot exceed total.'
- Only visible/open Resources subscribes; stale generations cannot repaint a newer scope.
- Current input requests enforce detected safe-answer order/protected-input refusal and exact Terminal fallback.
- Completion delivery is idempotent/coalesced, never wakes stopped threads, and view-local clear/service read-only
  boundaries remain.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm7-build-check.py
- python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: high
context_scope: pm7_build_20261029
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "reports/pm7-build-20261029/IDS.md"
  - "Concepts/background-activity/opus-5.5/README.md"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
- ProcessFacts
- ServerResourceSample
- owner_thread_id
- completion_delivery
- holds_reply
- input_request
- stopped_by
- process_facts_ref
negative_constraints:
- Do not treat concept JavaScript or static fixtures as native runtime certification.
owner_hints:
- Plans/Shared_Integration_Runtime.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-255, ContractName:Plans/Executor_Protocol.md#EP-043

### SIR-055 - Application Execution Custody Attribution And Fairness

```yaml
plan_unit_id: SIR-055
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Application ordinary chat, Goal, Crew, Assistant Plan and scheduled-task work carries explicit application
  scope, null project_id/project_home_server_id/named_plan_id, real server_id/thread_id/run or operation identity,
  execution_host_id/execution_environment_id, topology generation, current permission evidence, working-root identity
  and storage writer/lease. Absent repository/worktree/node is honest absence, not a fabricated target. The connected
  Server owns canonical app content and timers before any Project Vault exists; losing it never elects another writer.
  Fairness admits one app-scope peer alongside Projects and then thread/workflow children under the same physical-parent
  budgets, weighted aging and anti-starvation; app work cannot bypass budgets through new chats. Detail targets
  use {scope_partition}:{thread_id}:{generation}; a new versioned wrapper/checkpoint covers the app variant while
  exact Project historical bindings remain readable. Compaction/revert/recovery and ObservableWork/ProcessFacts/Resources
  preserve actual source scope and generation. Cross-project reads execute on the source Computer through existing
  route/trust custody plus Plans/Permissions_System.md's narrow read authority, never settings.follow or discovery authority. Full Server
  Backup retains coherent canonical app bodies, history/control, notebook, Plan, schedule, consent and occurrence
  custody under their owners; disposable projections stay rebuildable. Conversion consumes PSB-007 and the exact
  destination bindings, re-admits dispatch and attributes only later work to the destination; old Usage and original
  results are unchanged.
gui_related: false
gui_classification_reason: Defines identity, custody, admission or compiler boundaries; visual placement is consumed
  from GUI owners.
depends_on:
- AI-069
- PS-145
unblocks: []
acceptance_criteria:
- App dispatch without a Project proves explicit Computer/roots/permission/writer joins; same-path foreign Host
  fails.
- Concurrent app and Project work obey one governor and scope-fenced detail publication.
- Client close does not stop Server work; owner outage cannot create a second writer or optimistic completion.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N1-N5-N17-N20-N24; Goals-Crew-Plan-schedules
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
preserved_exact_tokens:
- server_id
- thread_id
- project_home_server_id
- '{scope_partition}:{thread_id}:{generation}'
- settings.follow
- PSB-007
negative_constraints:
- Do not create a Project Vault/Home Server lease for an app thread or infer authority from a read-only projection.
- No current Settings reconstruction of frozen permission evidence, no offline write queue, no native-readiness
  claim.
owner_hints:
- Plans/Shared_Integration_Runtime.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-055, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

### SIR-1120 - Original approved exception invocation and immutable result

```yaml
plan_unit_id: SIR-1120
unit_type: owner_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: |-
  Newly authored source/result adapter for exactly GRS-1122. Capture actual original host/caller/continuation and Project/thread/Goal/run/source revision, accepted body currentness, Stop/owner epochs, actor/account/lane/attempt and HITL request/resolution. EP-1120's original Workflow exception result precedes Goal consumption. Resolve that actual original result and receipt, exact approval and residual-risk/disposition set independently; never accept a worker label or caller hash. CV-1122 names the closed source/method/result roots and SP-1122 owns coherent custody.

  Preserve the original invocation identity through restart, retry, model/provider/account changes, pending body/event and final publication. The same operation returns its original content-free result and exact original receipts, including an immutable no_effect or unknown; a semantic mismatch conflicts. A body_committed/event_pending result remains partial and cannot be replayed as a new Goal body CAS. Exact source/receipt/full-event and final approval/currentness checks follow the last helper before a new effect/publication; a current Stop never becomes an automatic resume. Original exception output remains certified_with_approved_exception and completed_with_approved_verification_exception, with approver and residual risks. Ordinary Goal completion and Standard certification never consume it as clean success. No new command, dispatch handler, GoalRun event or source-policy bypass is introduced. Native execution remains NOT_RUN.
gui_related: false
gui_classification_reason: Original lifecycle source, receipt custody and protocol predicates.
depends_on:
- GRS-1122
- EP-1120
- HITL-1120
unblocks: []
acceptance_criteria:
- Independently resolved original source, complete identity and receipt bytes gate every applicable boundary.
- No partial effect is repeated or promoted to success after an unknown outcome.
- Prepared without admission; existing historical resources and policies remain exact.
validation_surfaces:
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
- Plans/goal_lifecycle_host_contracts/methods.json
- python3 scripts/pm_goal_own_b_oracles.py
- python3 scripts/pm-plan-index.py validate
risk_class: goal_lifecycle_original_authority
reasoning_tier: high
context_scope: dg_own_b_20261105
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/goal_lifecycle_host_contracts/schemas/contracts.schema.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md
preserved_exact_tokens: []
negative_constraints:
- No registry/admission, new retention policy, native proof, WorkNode, readiness or governance seal.
```


### SIR-056 - Where Work Runs: Auto, Pins And Safe Reassignment

```yaml
plan_unit_id: SIR-056
unit_type: requirement
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: |-
  A Project has one records home and a separate default Computer. New Project work requests Auto by default. Resolve the requested policy before candidate selection; a candidate's own Settings cannot choose itself. The Project default Computer is a tie-break, not a pin. Registration records the Computer the person confirms for work as the allowed set and default execution_host_id when there is one Computer. Otherwise it records a reviewed allowed set and default. By default (J6) offer All my computers, including ones I add later alongside Only computers I pick. With the first option, the person authorizes the policy explicitly and each later Computer must be separately confirmed for work by the person, within the Project's authority. The owner saves allowed_computers_policy and the actual allowed-ID set together at the same Project policy revision and reopens both together. A historical record without the field reads as explicit. At confirmation, the owner discloses which Projects the addition affects and updates their allowed IDs under current Project and Computer authority. An explicit list stays as selected unless the person also authorizes an edit to that list. Discovery alone adds nothing. Existing verified Project work bindings may supply the initial default without moving work. If that default is later unavailable or removed, disclose it and require a reviewed replacement; never silently substitute the records home.

  Settings owns the reviewed rows in SSYS-059; ExecutionTopologyRegistry/ProjectHostBinding remain the sole runtime policy owners. Everywhere supplies the preset and Advanced weights; each Computer has a level and optional work-kind exceptions, capacity floors, activity policy, paid classification and wake preference; a Project may override the preset, choose Auto or a person-chosen Computer, and has its allowed set/default. A task, WorkNode or child supplies owner-verified work facts and adds minimums, never a priority, preset or weight override. A bounded run/task pin is operational state, not a new Settings level. Device is never a placement level. cmd.execution_host.* and cmd.project.execution_policy.set retain their existing owner routes; the existing scheduler consumes this policy and RuntimeResourceGovernor alone admits resources.

  Eligibility is a conjunction of must-haves, never a score: the Computer is answering with current trusted identity; it is enabled, not drained and allowed for this Project and work; it has the exact required files/baseline or separate permission to prepare them; the exact Environment, provider/account sign-ins and tools are ready; task OS/architecture, SDKs/tools, container or virtualization capability, GPU/VRAM/device, and declared or verified resource minimums and current authority all pass. Check both before ranking and immediately before dispatch. Missing, stale or conflicting required proofs exclude with a reason. A candidate awaiting separately authorized preparation is shown as pending until its source is verified. A fresh candidate without comparable optional telemetry uses the defined fallback or zero for that score measure. Preparation is pending work under its own authority and cannot run a task until verified. Discovery and an allowed-Computer entry grant no protected trust, credentials, source access or external operation.

  The governor computes factory memory floor clamp(20% of installed usable RAM, 1 GB, 6 GB) and disk floor clamp(5% of the actual Project destination volume, 5 GB, 50 GB) in decimal GB (one billion bytes). Explicit owner floors replace those defaults within Managed and governor minimums. Check the actual execution budget and the shared physical parent, once across native, WSL and container users. Use Linux available memory, Windows available physical and commit headroom, and macOS usable headroom with memory pressure. Before this task, subtract floors and the still-unobserved portion of other reservations from owner-measured usable availability. Capacity equal to a verified requirement passes. Count observed memory use through the measurement and outstanding ramp-up through the reservation. Charge the task and acquire its exact browser, encoder, device or exclusive GPU leases atomically at dispatch, including for manual placements. Replan unstarted Auto work on a lost reservation race. Keep Project caps, reserved control capacity, and fair queued waves. Account quota belongs to the account across Computers. Disclose a known shorter quota/sign-in lifetime or an unknown lifetime.

  AU9 and AU11 allow one first piece of work below the automatic memory floor when ordinary choices cannot admit it there or elsewhere in its cost tier. Its physical Computer must have zero running or reserved Puppet Master work and no charged retained service. The physical parent and applicable Environment must have measured room for the verified requirement before the floor, with no critical memory signal or 5% guardrail violation. This exception can apply to the same piece as AU11's permitted activity, battery and load fallback. Keep hands-off, manual-only, disk, explicit owner/Managed memory floors, authority, leases and every other hard requirement. Hold further work until ordinary admission is possible. With a guessed need, bound the speculative reservation by measured available budget for the admitted piece. Recheck at ramp-up and before additional effects or resource growth. Report the first-piece use and remaining headroom.

  Assign a work kind from requested slots or exclusivity, recognized commands, comparable past runs, Project facts and observed work. Precedence for competing sharing profiles is needs the Computer to itself, Screen, Build, then Light. Light covers seats, reviews and reads. Build covers builds and tests. Screen covers browser, recording and phone/device work. Needs the Computer to itself (quiet check) covers timing-sensitive jobs requiring an isolated Computer. Runs long and Keeps running are independent properties. GPU/VRAM, compatible SDKs and environments are requirements, with existing GPU slot ownership for exclusive GPU compute. No custom kind or per-kind scoring weights. N8 default: an unlabelled seat ranks as Build where multiple eligible destinations exist and reserves as Light until heavier work is verified. Build ranking uses the known owner Build level and load signals for that seat, while its initial admission consumes a Light reservation and slot. Apply explicit Build manual-only exceptions for that ranking. Without a qualifying Build-ranked destination, admit a genuinely unlabelled seat as Light where allowed. Reclassify before dispatching a heavier command and reacquire required admission. A bound step that cannot run on its Computer waits with the reason and offers a safe handoff when one is possible.

  Each physical Computer has one shared occupancy and governor across Projects and authorized people. Owner/Managed controls set the base level, per-kind exceptions and caps. For each kind, an explicit level replaces the base. Derived Light cap is at least 1 and otherwise floor((installed usable GB minus effective memory floor) / 2 GB). Derived Build cap is the larger of 1 and the nearest whole count of governor full-speed core equivalents divided by 4 (halves round up), constrained by memory and learned sustainable parallelism. Derive Screen cap from owner screen capacity and require each requested lease. Quiet check cap is 1 and its lease excludes co-admitted work and retained services that would break the isolation proof. A declared cap is a ceiling and never enlarges governor budgets. When actual use grows, retain leases and reconcile governor reservations. Select turns fairly across people, then Projects within each person's turn. Count distinct running/reserved units and ready waiting units already assigned to compete in the same work-kind pool, deduplicated across retries and Projects. Include terminal units with unsettled process or constrained slot ownership. Exclude this candidate unit, blocked and unassigned global work, and retained services from the task count after owner transfer; still charge retained resources. For admission require an immediate slot and fair turn, even when the weighted load measure is zero.

  SIR-056 Auto scoring rule pm.work_placement.scoring_calibration.v1 (1.0.0) applies to new Auto placement decisions and reevaluation before the first effect. First check pins, scope and eligibility. Require governor evidence used at rank and dispatch to be at most 15 seconds old, inclusive, with matching policy, topology, route and owner generations and bounded sample/transport age. Expired, conflicting or unproved required evidence is refreshed or excludes the candidate. Trust, source, provider and actual lease proofs also obey their own validity rules. Score snapshots and receipts use the actual evidence at selection, with no resampling on replay.

  Pressure uses work waiting for CPU, memory or I/O. Linux uses PSI, Windows normalized runnable/processor queue and commit headroom, and macOS governor scheduler evidence, usable memory and OS pressure. For CPU prefer owner CPU-stall fraction at 60 seconds and 5 minutes. CPU-pressed is at least 10% at 60 seconds and steers Build and quiet checks. CPU-overloaded is at least 40% at 60 seconds or at least 95% sustained usable CPU utilization over 60 seconds and steers all kinds. When CPU-stall evidence is unavailable, a 60-second runnable-to-effective-core ratio at least 1 is pressed and at least 1.5 is overloaded. A quiet check requires its isolation lease and verified CPU stall below 5% over 5 minutes. Use a verified runnable-to-effective-core ratio below 1 over the same window only when a valid five-minute CPU-stall reading is unavailable. A valid stall reading governs even when the ratio disagrees. With neither reading, quiet admission waits. File-heavy work ranks as demoted when I/O wait reaches 20% at 60 seconds. For GPU-sensitive work, owner GPU contention steers placement and verified VRAM/slot availability gates it. Guardrails at or below 5% usable memory or at critical OS memory pressure prohibit Auto, as do governor hard safety limits such as critical thermal state. When optional counters are unavailable, disclose it and use remaining valid governor evidence, with at most one PM work item at a time if CPU pressure cannot be classified. Unknown measurements cannot establish a required quiet, slot, resource or readiness proof.

  The Computer owner chooses Carry on, Use it less or Don't use it while someone is there. Only privacy-safe current OS signals count: recent input (keyboard, mouse, controller), fullscreen/presentation status, locked state, whether someone else is signed in at the physical screen, and media/call activity where the OS reports it without extra permission. A verified lock clears that session's use immediately, including when the OS still reports media or a call for it. For an unlocked session, all qualifying active signals must clear and 600 seconds must elapse without qualifying human input. Evaluate other physical-screen sessions independently. Any other active physical-screen session still counts. No typed input, app titles, content, remote logins or activity history are read or retained. Activity caused by Puppet Master's own work never counts as a person. Exclude its injected input, fullscreen windows or games opened by its processes, and its own sign-ins. Where origins cannot be distinguished, Puppet Master's own task running fullscreen supplies no evidence that a person is there. Unattributed/unknown interactive telemetry stays unknown, with the hands-off policy waiting for verified availability or a separate authorized person override. GPU activity belongs to governor pressure. Visible windows and apps still require existing display authority.

  Use it less and battery cap the effective level at Less often without raising manual-only. Battery uses this default whether or not activity protection is on (J7). Don't use it while someone is there is a hands-off gate, including another person's physical-screen session. Explicit manual-only and hands-off restrictions stay in force when there is nowhere else to run. Protect active people, battery and pressure by using an ordinary ready Computer in the same cost tier when one exists. When no otherwise admissible Computer in that tier can take the work without a soft exception, admit at most one piece at a time on its physical parent and explain the activity, battery or load reason, including expected interruption or slow progress. A pin can select an on-battery Computer, subject to admission, and never bypasses display permission, the other person's session protection or governor limits. Only the actual Worker needs the relevant source, tools and sign-ins.

  The paid flag defaults on for a verified cloud-route claim and off for a verified local or other non-cloud claim. The Computer owner resolves this classification before new placement or background fetch, including for claims made before the setting existed. If the own value is absent, derive it from verified claim provenance for that Computer. Preserve an explicit owner value, including false. If neither an own value nor verified provenance is available, leave cost unresolved and wait for classification before Auto placement or background fetch. For Auto, consider paid Computers only when no free Computer can admit this work, including free one-at-a-time fallback, unless the person explicitly chose a paid destination for this scope. Disclose paid placement before dispatch. No Auto start of a stopped cloud Computer. An allowed asleep Computer may be woken only with its owner's explicit wake setting and current authority, and only for pending foreground work that can use it. Recheck all proofs once it answers. Keep a Computer awake on mains during running work only; background fetch and retained services alone do not request a sleep assertion. Notify an authorized owner after 30 continuous minutes of paid-on idle time, once per idle period.

  Repeated owner-attributable timeouts in a Computer/file-route or Computer/work-kind scope demote health even with heartbeat answering. Two distinct operations within 300 seconds trigger demotion; provider/account stalls and cancellations count only with evidence attributing a timeout to the worker. Preserve relevant demotion through reconnect. Recover at least 60 seconds after the most recent timeout and after two distinct verified successes in that same owner scope since that timeout. An authorized light probe may contribute after 60 seconds. Further timeouts restart the recovery clock and success count. Missing required readiness still excludes.

  Rank ready Auto candidates in this order. Within the admitted free or paid tier, choose the ordinary pool before any soft exception pool. Healthy Computers precede demoted Computers in that pool. Apply the effective work-kind level, Prefer > Normal > Less often. Within equal higher ranks, Less often is a last-resort level by default (J2) and can take work as soon as higher levels cannot take an immediate fair turn, including when their kind is full. For Build, prefer a verified warm build within those ranks. Verify the compatible Project revision/target, OS/architecture/toolchain, workspace owner and live artifact/cache availability each time. Suppress warm ordering for a candidate with comparable measured build throughput below half that of the quickest ready peer at the same higher ranks. An unlabelled seat ranked as Build has no warm preference until its actual Build and inputs are known. Higher rounded score wins next, then the Project default among exact ties, then ascending UTF-8 bytes of stable execution_host_id. No candidate means a visible reason and the next reevaluation condition. By default (J9), after five continuous minutes of waiting, notify once per wait episode and offer Run elsewhere when available. A pin or bound chain changes only by current permission and safe reassignment.

  For CPU, RAM and disk, score clamp(free usable headroom / (4 × task need), 0, 1), before debiting the new task. CPU is governor full-speed core equivalents after other outstanding reservations, memory and disk are the effective above-floor quantities. Positive needs use current declared or verified needs first, comparable completed-run peaks next, then the starting estimate. If a declared minimum is zero and there is no positive comparable estimate, use the starting estimate as the score denominator. Use the same needs for each candidate, with governor scope capacity taking care of host and environment differences. Factory CPU/RAM GB/disk GB estimates are Light 0.5/0.5/0.5, Build 2/2/2, Screen 1/2/2 and quiet check 2/4/2. Learn the 90th percentile (nearest rank) of up to 20 most recent compatible completed runs, ordered by owner completion sequence, per Project, kind, command and Environment class. A guess or a statistical estimate alone ranks and informs the reservation; a verified actual bound or a stated minimum can make work wait. Hard proof comes from the governor and work owner.

  The queued_work measure is 1 − clamp((running/reserved plus assigned ready waiting count) / effective kind cap, 0, 1). GPU headroom is the best compatible pool's smaller usable compute/VRAM fraction. File-route speed is clamp(50 / elapsed_ms, 0, 1) from a fresh authorized 4 MiB read on the exact route, with positive elapsed time and comparable cache conditions. Skip optional probes on metered links. For each candidate, capture Has the files already when the decision first evaluates its exact authorized baseline and required inputs, before starting any source preparation for that candidate in this decision. Record source_locality_at_start as verified_present, verified_missing or unknown, with the observation evidence reference or missing-proof reason. It scores 1 for verified_present and 0 otherwise. Keep the captured value when authorized preparation makes a candidate ready within this decision. A fresh decision takes a fresh observation. Pending candidates still wait for verified source readiness before ranking, and dispatch still verifies the exact baseline and inputs. Its built-in weight is 0 for every kind and preset. AU4 warm Build ordering is a separate verified ready-cache preference. Only an explicitly saved Advanced weight makes source availability itself count. Missing optional measurements contribute zero with their weight retained in the denominator and an explanation. A zero weight never disables a hard gate.

  Balanced weights free_cpu/free_memory_gb/free_disk_gb/queued_work equally at 1, other measures at 0. Fastest uses free_cpu 3 and file_route_speed 2 with all others at 0. It still accounts for running and waiting work in fair admission. Advanced accepts integer weights 0 through 10; legacy finite nonnegative ratios continue to read as stored until explicitly replaced. Resolve the preset before ranking. Compute sum(weight × normalized measure) / sum(weight), as exact ratios of canonical inputs, rounded once to 0–10000 basis points with halfway upward. All-zero weights produce 0. An unstarted portable follow-up can retain its eligible last admitted Computer when higher ranks through warm-build order tie and the new leader gains fewer than 1000 basis points. Gains of 1000 or more, a better higher rank or changed eligibility let it move; a new independent unit uses the rank directly. A single admissible Computer can be selected without computing a comparison. The receipt distinguishes that case from a comparison at score zero.

  A valid person's pin wins and constrains delegated work unless that person explicitly lets agents choose. An agent may pin one task/WorkNode/child or request Auto only within current allowed Computers, parent subset and that human constraint. Its pin never changes Project or Everywhere defaults. Both use the same owner admission and record actor, scope, expected policy generation and reason. Clearing a pin returns to inheritance. An unavailable pin waits with its reason; Auto never overrides it. Even in YOLO, adding a new Computer/device identity still asks the person; Auto and agents never widen the allowed set, trust or authority. PS-147/148 authorize a build on the Project's current person-allowed Computers, including a Computer the person allows later, but every dispatch independently checks all remaining authority.

  Resolve every independently dispatchable task, WorkNode and child; keep branch/worktree/scratch-dependent chains on their bound Computer. Favor local disk for Git-heavy preparation through actual file-route observations. Use the versioned move margin for unstarted portable follow-ups. Started attempts retain their original placement. Timing-sensitive work and heavy builds declare work-family requirements so the governor avoids harmful co-admission using load and IO wait. Before the first effect, freeze exactly one Computer/Host, Environment, source/baseline/worktree, account/route, operation/attempt and owner epoch with current policy/topology/permission/build/Plan/Stop/revocation evidence. host_assignment_id references that original decision; no extra fields are added to execution_unit_context 1.0.0. Record the candidate/allowed-set generation actually used without freezing future human changes for the entire build. Recheck approved Plan context and source compatibility on the chosen Computer; location permission is not approval of a different baseline, branch or target. Stale generations and pin races refuse or reevaluate before effects.

  Wait, then safe retry: started work waits and resumes on its Computer. Route or Client loss is not proof the worker stopped. Stop new dependent dispatch to a lost Computer, disclose last verified state and uncertain outcomes, reconnect and reconcile. A later attempt/handoff may move only from a safe checkpoint after fencing the old owner and settling nonportable resources and unknown external effects; lease expiry alone is insufficient proof against duplicate work. Recheck retry policy, source, Plan and authority before the new attempt. Unstarted independent Auto work may choose another eligible Computer. Policy changes affect unstarted work; they never rewrite a frozen attempt. The Home Server never fails over automatically and an offline Home is a separate control-plane outage, not permission for a second Vault writer.

  Each selected Computer needs its own verified Project source/workspace binding at the required immutable baseline. Separately authorized preparation may clone/fetch or stage a verified snapshot, then acquire durable ownership/lease, materialize the required isolated branch/worktree, verify identity/baseline/roots/permissions, attach, and only then start the child (W-080). Honor the work's existing isolation contract; remote placement never weakens it to a shared checkout. Resolve folders against the actual worker's Host-specific configuration, never the viewing Client's home. Verify revision/object availability, filesystem/case behavior, submodules/LFS/backend needs and allowed roots; equal URL/path/name is insufficient. Dirty, generated/untracked files and attachments transfer only as explicitly included reviewed inputs; never silently copy or drop them. Serialize shared Git administration and parent/sibling writes. Returned commits/patches/artifacts keep source/attempt lineage and verify before integration. Cleanup/result custody stays on that Computer; an offline orphan waits for reconciliation rather than being presumed deleted. Working copies are not additional canonical Vaults.

  Sign-ins and tool private roots stay on the actual worker. Computer selection never copies credentials, grants executable/Host trust, signs into a paid account, changes billing route or silently installs a provider CLI. A needed setup uses the existing protected flow on that named Computer. Host/account/route or relevant generation changes invalidate prior readiness, permission evidence and protected return bindings. Placement chooses location, never authority: PS-148 still intersects Managed, Computer/Project, parent/receiver/task ceilings and retained FileSafe/DAE/testing/custody/recovery gates.

  AU5 keeps a Project ready by default when it has at least two approved Computers and the Project setting is on. Fetch only on a compatible, already awake, free, idle Computer on mains and an unmetered route, with verified authority and free disk above twice the effective floor after outstanding reservations. Skip protected active Computers, managed copies without explicit policy approval and large fetches above 5 GB without approval. Revalidate before work and yield when these conditions change. The operation fetches only authorized source objects, never builds, installs, writes the worktree or wakes the Computer. Only independently verified source readiness satisfies dispatch.

  AU7 accounts for every task's owned process group under the host's supported containment, with caps where supported and provenance-checked tracking elsewhere. Disclose missing controls and keep governor accounting; lack of optional capping alone does not ban builds. Start a 30-second grace when a task ends. End only remaining processes proven to belong to that finished task, with owner identity/epoch and process-lifetime evidence rechecked at stop. Hold memory, capacity and constrained slot leases until the corresponding owned resource is verified released. Uncertain leftovers remain charged while reconciliation is pending. Other people's processes appear only in aggregate resource use and have no per-process disclosure or control. AU10 transfers intentionally retained services and recognized reusable build helpers to an owner-tracked service with its resource charge before task cleanup. Show services under the owning chat with reachability/address and Stop where authorized. Stop chat-owned services when the person stops them or closes the chat, and unattended-run services at run end. Get the person's agreement before keeping a service on a paid Computer.

  The existing owner receipt retains the requested/effective mode and Computer, choosing actor/scope, candidate exclusions and ranks, effective kind, counts and caps, actual resource/floor/lease values, observation age, normalized measures, score when applicable, preset, weights and rule identifier/version, source/readiness references, the captured source_locality_at_start and its evidence reference or missing-proof reason, policy/topology/authority generations, original attempt and reevaluation boundary. Persist actual input/decision evidence and later outcomes through the existing ObservableWork/History owners. Explain in plain words the resource or policy reason, state of any missing reading, fallbacks, paid use and wait conditions. Keep requested and effective placement visible if they differ. Visible Resources sampling is distinct from admission telemetry. Store only the derived activity reason needed for the decision, with no activity history or private signal details.

  Before rule 1.0.0, DL-473 fixed the gates, levels, presets and stable tie order while leaving normalization, concrete coefficients and move thresholds unspecified. The draft fleet-maximum formula and queued-only count were proposals. Read an already stored placement with no scoring version as the original DL-473 selection, showing its stored inputs and reason and leaving unknown scores unknown. Keep its host_assignment_id, pins, binding and frozen attempt. A stored older or unsupported explicit version displays its recorded decision with the version, without local recomputation or a version substitution. Unstarted portable reevaluation after upgrade creates a new versioned decision using current proofs. An old assignment can supply a related follow-up's incumbent if eligible, with both candidates compared on a fresh 1.0.0 snapshot.

  AU15 keeps underlying Auto mode for a Project with one approved Computer. It shows This computer for the verified local Computer or the Computer's name for a remote one. Hide the Auto control, Auto arrow and comparison panel until the Project has at least two approved Computers. Genuine waits still tell the person the reason and what can make work start. If the sole approved Computer is set to Only when I choose it for a waiting piece's work kind, explain that it needs an explicit choice. Offer an action on that piece to choose the named destination when current scope and authority permit the choice and the Computer can otherwise admit the piece. Use This computer for the verified local Computer. Send the person's choice through the existing scoped pin owner for that exact unstarted task, WorkNode or child. The owner rechecks the actor, scope, policy and topology generations and all hard gates, including current authority and governor admission, before dispatch. If a gate fails, keep the work waiting with the current reason. The pin covers that piece alone and leaves Project and Computer policy settings intact. At a new claim, count all previously claimed work Computers, including headless ones. The first Computer starts at Use it less if interactive. An added interactive Computer asks how to use it while someone is there, with Don't use it while someone is there preselected for review. Any headless Computer starts at Carry on. When adding a Computer after the first, ask whether it may work on all Projects, including future Projects, or only selected Projects. Review the affected Projects and let that explicit Computer-side choice update their allowed sets in the existing owner transaction. Future Project registrations review the Computer under their own scope. The grant cannot replace trust, per-Project authority or a reviewed default. The SIR-056 visibility conditions apply to the Auto display and reasons in PJCT-012, F3-664 and F3-668. For Projects with at least two approved Computers, show Auto → <Computer> or Chosen: <Computer>, the chooser and Why this computer, with exception lines disclosed on request or when suggested. SRV-017 and general.interaction.no-project-default-computer keep their existing no-project starter behavior.

  Worked example (Dec 1, 2026, pm7-build fleet and round 2). This replay uses the 3:06 PM reported fleet and fills missing values from round 2 or as marked assumptions. It combines readings from different times for illustration. All shown candidates have the necessary current proofs in this example except where a gate is named. Totals and scores are illustrative calculations.

  | Computer | Usable CPU cores / above-floor RAM GB / above-floor disk GB | Light running + queued / cap | Light decision |
  | --- | --- | --- | --- |
  | VM | ~3 / 10 / 54 | 27 / 16 | Full, even though it is the Project default |
  | Alexis's PC | 6.75 / 32 / ~350 | 0 / 21 | Normal, 100.00 |
  | 1070ti | 2 / 11 / ~250 | 0 / 12 | Normal, 100.00 |
  | Odroid | 4 / 20 / 158 | 0 / 12 | Normal, 100.00 |
  | Mac | 6 / 2 / ~100 | 1 / 5 | Normal, 82.50 |
  | Nas1 | load 12, six scheduler threads | — | Manual-only for Light, Normal for quiet checks |
  | Jared's PC | in use, 8 GB memory floor | — | Hands-off |

  The VM's recorded 56 threads share 28 physical cores. The effective CPU values for the SMT hosts are estimates, and the Mac's occupancy and installed 16 GB are replay assumptions. Use the fleet's own RAM floors (VM 10 GB, Jared's PC 8 GB, other hosts 6 GB) and 50 GB disk floors. RAM above floor for Alexis's PC, Odroid and 1070ti comes from 38, 26 and 17 GB available. The Odroid's 158 GB disk headroom comes from 208 GB available. The roles are owner choices for the replay and do not seed other people's Computers.

  The Light task needs 0.5 core, 1 GB of memory and 2 GB of disk, so full marks are 2 cores, 4 GB and 8 GB. Mac gives (1 + 2/4 + 1 + (1 − 1/5)) / 4 = 82.50. The three 100.00 hosts tie on the first dispatch. By illustrative stable IDs alexis-pc, gpu-1070ti, odroid, the first three go there in that order. Recompute before each of twelve starts, holding other readings still and charging each prior start one Light slot and 0.5 core, 1 GB RAM and 2 GB disk of outstanding reservation. Alexis's PC gets 7, 1070ti gets 1 and Odroid gets 4. The 1070ti's CPU headroom drops from 2 to 1.5 after its first start and its next score is 91.67. VM stays full throughout.

  For a subsequent Rust build that needs 4 usable cores, 8 GB memory and 20 GB disk, assume 1070ti has recovered to 5 free cores and both build queues are empty in that separate snapshot. Alexis's PC is Prefer and has a verified compatible warm build. Its Balanced score is (6.75/16 + 1 + 1 + 1) / 4 = 85.55. Normal 1070ti scores (5/16 + 11/32 + 1 + 1) / 4 = 66.41. Alexis's PC gets the first build. Its unobserved 4-core reservation leaves 2.75 cores for the next build, which goes to 1070ti. Nas1 and Odroid are manual-only for Build in this replay. For a later browser/recording job needing 1 usable core, 8 GB RAM and 2 GB disk, assume the required browser and encoder leases are available only on Mac and 1070ti. The Mac has 2 GB above its floor, and 1070ti takes the job at (1 + 11/32 + 1 + 1) / 4 = 83.59 with no competing Screen work. Nas1 is manual-only for Screen. Nas1's own quiet check waits at the reported load. A stated 16 GB minimum also cannot fit Nas1's 19 GB total with the 6 GB owner floor, even after it goes quiet. A genuinely smaller verified requirement may fit on a later quiet reading.

  Worked example (AU15). The only approved Computer is a hypothetical 8 GB laptop with a 256 GB destination drive. The person confirmed it during setup. Factory floors are 1.6 GB RAM and 12.8 GB disk. It is unplugged, the owner was active recently under Use it less, and usable RAM is 1.3 GB and disk availability 18 GB. The OS reports no critical memory, all required proofs pass, and the laptop has no other Puppet Master work or retained service. A Light read with a 0.5 GB verified memory requirement and 0.5 GB disk requirement takes the one first-piece exception. Its memory share is 16.25%, above 5%, its projected usable RAM is 0.8 GB, and it has 5.2 GB of disk above floor before dispatch. The UI says This computer and can explain that battery, activity and tight memory make one-at-a-time work slower. A second piece waits while the first holds the fallback. A 2 GB verified memory requirement or disk headroom below 0.5 GB makes the read wait with the measured reason.
gui_related: true
gui_classification_reason: Defines visible placement choices, controls and explanations.
depends_on: [SIR-025, SIR-026, SIR-039, PS-147, PS-148]
unblocks: []
acceptance_criteria:
- "Gates exclude stale, untrusted, disallowed, drained, resource/slot-exhausted, missing-source/sign-in/tool and incompatible candidates before scoring."
- "Rule 1.0.0 uses job-scaled Balanced measures and running plus waiting occupancy. Source locality weight defaults to zero, and verified warm Build orders within higher ranks. Human pins win inside admission, and agent pins never mutate shared defaults."
- "One-Computer Auto admits one soft-fallback piece when hard proofs pass. Shared, paid, waking, human-use and service rules follow owner authority and auditable decisions."
- "When the sole approved Computer is manual-only for a work kind, the waiting item explains the required choice and offers that Computer to an authorized person when otherwise admissible. An express choice pins and admits only that piece after all hard gates pass. Other unchosen pieces of that kind still wait. A hard gate that fails at dispatch keeps the chosen piece waiting with its reason. Auto and comparison controls stay hidden."
- "Historical placements read their stored state and original reason. New Auto decisions carry the actual rule version and inputs."
- "A previously claimed hourly cloud Computer with no paid own value enters the paid tier and is skipped for background fetch. When an otherwise admissible free battery laptop can take one piece, Auto chooses it ahead of the paid Computer. A verified local claim without an own value enters the free tier."
- "After a headless first Computer, adding the first screened Computer asks for review and preselects hands-off. An existing screened Computer with neither an explicit current nor legacy value upgrades to Use it less."
- "A verified lock immediately clears that session even with residual media or call activity. Another active physical-screen session still blocks hands-off admission. Puppet Master's own activity contributes no human signal."
- "A quiet check with a valid five-minute stall reading of 7% and a runnable ratio of 0.9 waits even with its isolation lease. The ratio qualifies with the lease when stall evidence is unavailable. Either evidence path still needs the lease."
- "With all other ranks and measures equal and a positive Advanced locality weight, a ready Computer verified to have the inputs at the start outranks an otherwise equal Computer that became ready after preparation in the same decision. The receipt retains the captured observation and dispatch verifies both source bindings."
- "Equal ranks use Project default then stable Host id; no ready candidate and unavailable pins explain a wait rather than fallback."
- "Each dispatch freezes one exact selection; offline started work cannot duplicate effects, and Home never automatically fails over."
- "Files/worktree, credentials, current Plan/build/Stop and Computer/Project authority are verified on the actual worker; no-project policy stays unchanged."
validation_surfaces: [Plans/work_placement_policy_fixtures.json, scripts/pm-projects-refresh-contracts.py, scripts/pm-plan-index.py, future native admission/ranking/recovery evidence]
risk_class: placement_authority_and_duplicate_effects
reasoning_tier: high
context_scope: project_work_placement
implementation_surfaces: [Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: owner_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- "share/puppet-master/2026-11-09-settings-feedback/BRIEF-plans-where-work-runs.md; Jared 2026-11-09"
- "share/puppet-master/2026-11-09-settings-feedback/AUTO-CROSSREF.md; SHA-256 f5401f13e33493521202c6ba5c0e88efa0767a2dc19e9e741eb62a3ef02dd81a"
- "share/puppet-master/2026-11-09-settings-feedback/AUTO-INPUT-pm7-build-fleet-20261201.md; SHA-256 49445d47fee7880b6adce8130b6fa7c90e57759e6b2943184d39331ca8f55e06"
- "share/puppet-master/2026-11-09-settings-feedback/AUTO-INPUT-pm7-build-2.md; SHA-256 9d8477c655134eef9050fb114d9dcab181aa6c9a6965b2ee54682a2dd0d81173"
- "share/puppet-master/2026-11-09-settings-feedback/AUTO-SANITY-R2-fable.md; SHA-256 c1fffae5b9d41eb1e7a3b4139c9b7f28d8838806aa0b2814e51faa3391128b90"
- "share/puppet-master/2026-11-09-settings-feedback/AUTO-SANITY-R2-neon.md; SHA-256 da6255d9231ae090fed000a404fe959e13a5cd2a7a93b1558f159ec14c77bcc3"
preserved_exact_tokens: ["pm.work_placement.scoring_calibration.v1", "Auto", "Computer", "Why this computer", "Auto → <Computer>", "Chosen: <Computer>", "RuntimeResourceGovernor", "host_assignment_id"]
negative_constraints:
- Never count Puppet Master work as human activity or expose another person's processes.
- No placement widens authority or changes the Project Home Server.
- No native readiness or governance seal is inferred from accepted prose.
```

## DG-OWN-C original source and boundary contracts (2026-11-05)

### SIR-1130 - Goal update approval source and result joins

```yaml
plan_unit_id: SIR-1130
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.updated, U1-U7 and W1 adopt original
  HITL provider capture/resolution into SIR-049 and SP-299. The original proposal dispatch stays read-only;
  actual approved update dispatch retains its own original identity, input digest, user instruction and still-valid
  approval before source/body acceptance. Join complete original typed request/approval/resolution and whole
  update result at each source/terminal/replay boundary; never let a proposal response stand in for accepted
  mutation or terminal success.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- SIR-049
- HITL-1130
- PS-1130
unblocks: []
acceptance_criteria:
- Independently acquire complete original owner sources before helpers and recheck complete sources and entire
  candidate after the last helper at each own effect or disclosure.
- Preserve genuine earlier effects, original receipts and immutable replay; missing or unknown authority stays
  unavailable.
- Use exact own-family source, scope, selected schema realm and existing retention; no registry admission,
  native runtime or governance proof.
validation_surfaces:
- scripts/pm_goal_own_c_oracles.py
- Plans/goal_own_c_contracts/protocol.md
risk_class: forged_original_authority_or_lost_pending_effect
reasoning_tier: high
context_scope: dg_own_c_20261105
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/goal_own_c_contracts/contracts.schema.json
- Plans/goal_own_c_contracts/protocol.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md#work-the-drafting-lead-can-assign-under-dl-045
negative_constraints:
- No new approval policy, cancellation lifecycle, retention/deletion policy or application goal_run.stopped
  edition.
- No source capability, runtime installation, full oracle PASS, Event Authority or WorkNode from a test adapter.
```

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (Goal update approval source and result joins). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

### SIR-1131 - Goal cancellation migration of original pending command custody

```yaml
plan_unit_id: SIR-1131
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: Newly authored owner contract under DL-045. For exactly goal.cancelled, M1-M9 adopt SIR-051/052/053
  original accepted dispatch, pending operation, command outcome and immutable terminal references into source
  migration. Compare original operation/scope/owner/result custody to Plan, Workflow and Goal originals. Preserve
  unresolved work and original result/replay; migration neither reexecutes Stop nor issues an acknowledgement,
  cancellation result or event. Current inspection remains fenced until complete enrolled original mapping
  exists.
gui_related: false
gui_classification_reason: Defines original source custody, identity, recovery or testing boundaries without
  changing visual presentation.
depends_on:
- SIR-051
- SIR-052
- SIR-053
- SP-1131
unblocks: []
acceptance_criteria:
- Independently acquire complete original owner sources before helpers and recheck complete sources and entire
  candidate after the last helper at each own effect or disclosure.
- Preserve genuine earlier effects, original receipts and immutable replay; missing or unknown authority stays
  unavailable.
- Use exact own-family source, scope, selected schema realm and existing retention; no registry admission,
  native runtime or governance proof.
validation_surfaces:
- scripts/pm_goal_own_c_oracles.py
- Plans/goal_own_c_contracts/protocol.md
risk_class: forged_original_authority_or_lost_pending_effect
reasoning_tier: high
context_scope: dg_own_c_20261105
implementation_surfaces:
- Plans/Shared_Integration_Runtime.md
- Plans/goal_own_c_contracts/contracts.schema.json
- Plans/goal_own_c_contracts/protocol.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- /mnt/Cursor/PuppetMaster-Evidence/event-authority-20261104/reviews/DG-sol/REVIEW-cycle3.md#work-the-drafting-lead-can-assign-under-dl-045
negative_constraints:
- No new approval policy, cancellation lifecycle, retention/deletion policy or application goal_run.stopped
  edition.
- No source capability, runtime installation, full oracle PASS, Event Authority or WorkNode from a test adapter.
```

The complete newly authored contract is `Plans/goal_own_c_contracts/protocol.md` (Goal cancellation migration of original pending command custody). Its schema roots are `Plans/goal_own_c_contracts/contracts.schema.json`; complete original source roots and methods remain selected in their original banks.

ContractRef: ContractName:Plans/goal_own_c_contracts/protocol.md, ContractName:Plans/goal_own_c_contracts/contracts.schema.json

## Screen buttons addendum (2026-12-22)

### SIR-077 - Connection Drafts For AI Services And Registries

```yaml
plan_unit_id: SIR-077
unit_type: schema_contract
status: accepted
owner_doc: Plans/Shared_Integration_Runtime.md
canonical_text: >-
  cmd.integration.connection.add accepts connection_kind provider_service and other_registered for a first
  set-up, as its request schema already does. provider_service is an AI service that is reached at an address the person
  enters: one of the person's own, or the listed Local model server (MS-221).
  other_registered is a container registry (CRAU-141).
  The draft that is saved carries the same kind as the request. The kind never changes afterwards.
  ConnectionDraftRecord in Plans/shared_integration_runtime.schema.json still lists only forge, automation and
  backup. Its connection_kind must take the same values as IntegrationConnectionCommandRequest.
  Both kinds belong to the whole app and are set up without an open project too. So project_id may be null for them in
  the draft, in IntegrationConnectionCommandRequest and in IntegrationConnectionCommandResult. A service without a key has
  no profile. So for provider_service profile_ref may be null in the draft, also when it is activation_ready or activated,
  and in the mutation of cmd.integration.connection.activate. For every other kind both stay required. The result carries the
  connection_kind of its request, so that a reader can tell. That file's
  hash stands in other contracts, so the change has a step of its own, SP-3208.
  A restart ends no draft of these two kinds (SIR-035).
  Until SP-3208 is done cmd.integration.connection.add with one of these kinds answers handler_unavailable before anything is
  saved, and so does every request that has no project or no profile. A connection that is there already is tested, changed
  and removed as before, a registry among them.
gui_related: false
gui_classification_reason: Fixes a data rule that a visible button relies on.
split_recommended: false
depends_on: [SIR-035]
unblocks: []
acceptance_criteria:
  - "After SP-3208 is done, a request with provider_service saves a draft with provider_service. Wrong: the draft says forge to pass the old list."
  - "Before SP-3208 is done, a registry that is there already is tested and gets a new address as before. Wrong: handler_unavailable for every request with its kind."
  - "Before SP-3208 is done, the same request answers handler_unavailable and no draft exists, and a request with forge saves its draft as before. Wrong: a draft without a kind, or a refused forge."
  - "The kinds of the draft and of the request are compared and are the same list. Wrong: the request takes a kind that the draft refuses."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: request_and_draft_disagree_on_kinds
reasoning_tier: standard
context_scope: connection_draft_kinds
implementation_surfaces:
  - Plans/Shared_Integration_Runtime.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 10 and 23"
preserved_exact_tokens:
  - "SIR-077"
  - "connection_kind"
  - "provider_service"
  - "other_registered"
  - "ConnectionDraftRecord"
  - "handler_unavailable"
  - "SP-3208"
negative_constraints:
  - "Do not map a kind to another one to pass validation."
owner_hints:
  - Plans/Shared_Integration_Runtime.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-035, ContractName:Plans/Models_System.md#MS-221, ContractName:Plans/Containers_Registry_and_Unraid.md#CRAU-141, ContractName:Plans/storage-plan.md#SP-3208
