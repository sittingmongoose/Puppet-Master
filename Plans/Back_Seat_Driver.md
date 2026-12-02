# Back Seat Driver (Canonical Owner)

> **Compliance:** This document follows `Plans/DRY_Rules.md`, consumes the cross-surface envelopes in `Plans/Contracts_V0.md`, and preserves deterministic defaults under `Plans/Decision_Policy.md`. Puppet Master is the only product name.
> **Authority:** This document is the sole canonical owner of Back Seat Driver semantics: BSD policy and revision, workflow/stage bindings, assignment and review-cycle lifecycle, the isolated advisor session (context, cursor, stable prefix, epoch, transcript, tool profile), bounded delta input, the `nit|concern|critical` severity vocabulary, held/reconfirmed asynchronous advice, finding identity/deduplication/closure, catch-up and cooldown, quarantine and failure isolation, reset and re-prime, requested-versus-effective advisor identity disclosure, project watch guidance, and the BSD projections consumed by the compact Context menu, Context Details, advice cards, and Usage. It does not own generic resource admission, `ObservableWork`, lease coordination, provider dispatch admission, model/account identity, Persona definition, permission ladders, Usage storage, Chat presentation shell, or any primary run's execution authority.

## 1. Authority, scope, and non-ownership

Back Seat Driver ("BSD") is a passive, read-only advisory service that observes another run and may raise bounded advice about it. This document holds the complete semantic definition of that service. Every other owner consumes BSD through typed references and projections and must not restate BSD rules locally.

Back Seat Driver owns:

- `BSDPolicy` content, revision, and deterministic default resolution;
- `BSDWorkflowBinding` and per-stage `inherit|off|auto|on` resolution, including start-time freezing;
- `BSDAssignment` identity, state machine, cursor, stable-prefix hash, and epoch;
- `BSDReviewCycle` trigger classification, input manifest reference, and outcome vocabulary;
- `BSDFinding` identity, severity, hold/reconfirm protocol, dedup key, closure, and reopen rules;
- `BSDQuarantine` reasons, re-prime allowance, and terminal disposition;
- the read-only advisor tool profile and its forbidden-authority list;
- catch-up wait bounds, interruption cooldown, and no-call suppression accounting;
- reset and re-prime triggers, and epoch fencing of late callbacks;
- requested-versus-effective advisor model, account, and Persona disclosure;
- project watch guidance discovery, ordering, and prompt-scope limits;
- the semantics behind every BSD row shown in the compact Context menu, Context Details, advice cards, and Usage.

It does not own:

- generic resource admission, the physical-parent budget tree, host pressure, or `ObservableWork` (`Plans/Shared_Integration_Runtime.md` §8);
- lease coordination, durable command outbox, cursor replay, or provider dispatch admission (`Plans/Shared_Integration_Runtime.md` §6, §7, §9, §11);
- model, account, or route identity and fallback policy (`Plans/Models_System.md`, `Plans/Multi-Account.md`);
- Persona definition, selection catalog, or Persona-granted behavior (`Plans/Personas.md`);
- the approval ladder, permission rule resolution, or credential custody (`Plans/Permissions_System.md`);
- context materialization, redaction implementation, or prompt assembly (`Plans/Prompt_Pipeline.md`);
- `UsageRecord` storage, cost authority, quota truth, or the Usage page layout system (`Plans/usage-feature.md`);
- Chat shell presentation, transcript rendering, wand chrome, or Context Lens placement (`Plans/assistant-chat-design.md`, `Plans/FinalGUISpec.md`);
- Goal objective/lifecycle, Assistant Plan runtime, To-Do state, or collaborative workflow runtime;
- scheduling, execution windows, quota-resume consent, or manual precedence (`Plans/Scheduling_and_Quota_Resume.md`);
- storage keys, event registration, replay, retention, or migration mechanics (`Plans/storage-plan.md`).

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Personas.md, ContractName:Plans/Models_System.md, ContractName:Plans/Scheduling_and_Quota_Resume.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/PRD_Builder.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/storage-plan.md

## 2. Product boundary: a separate passive advisor

BSD is a separate capability. It is **not** part of the Multi-Agent Workflows manager and must never be modelled, configured, stored, or presented as a collaborative workflow. Crew, BrainStorm, Review, and Chat Room are collaborative workflows with participants, a shared transcript, a composer destination, and artifacts; BSD has none of those. It has no participant roster, no composer target, no shared discussion, no vote, and no artifact of its own beyond its private advisor transcript and its findings. A user cannot address BSD from the composer, and BSD cannot address the user except through the bounded advice channel defined in this document.

BSD is orthogonal to primary-mode selection. It may be attached while the primary is in Ask, Agent, Debug, Plan, Deep Plan, or Review, and while a collaborative workflow is running, but attaching BSD never changes the primary mode, never adds a participant to a collaborative run, and never appears in the Multi-Agent Workflows Settings manager. Its Settings home is its own BSD manager; see §22.

BSD is strictly read-only in the product sense as well as the tool sense. It never authorizes, mutates, certifies, approves, merges, publishes, or substitutes for a required review, verification, or test. A BSD finding may be cited by a Review reviewer or by an auditor as input evidence, but it is not a reviewer vote, not a verifier result, not a certification signal, and not a gate. If a stage requires a human or a designated reviewer/verifier/certifier role, BSD can neither satisfy that role nor fail it. Conversely, BSD advice never blocks the primary run by itself: the primary flow must never depend on BSD health, and every BSD failure mode is isolated and quarantined so the primary continues.

BSD is a Puppet Master adaptation of the OMP-style isolated advisor lineage recorded in `source_snapshots/pi-omplike-advisor.ts`, `source_snapshots/pi-omplike-advisor-README.md`, and `source_snapshots/competitor_extracts/oh-my-pi/docs/advisor-watchdog.md`. That lineage justifies the isolated session, bounded per-turn delta, self-compaction, held/reconfirmed high-severity advice, emission guard, cooldown, and project watch file design. It is research lineage only. No competitor file, tool grant, severity name, environment variable, or configuration file becomes a Puppet Master product owner, and Puppet Master deliberately diverges where the charter requires it: the public severity ladder is `nit|concern|critical` with no `blocker`, advisor tool grants can never include mutating tools, and BSD may not interrupt, abort, or auto-resume the primary run.

## 3. Modes, defaults, and resolution

BSD modes are exactly `Off`, `Auto`, and `On`.

`Off` performs no advisor call. It must not create a provider attempt, a speculative context build, or a fabricated Usage record; the only permitted record is a no-call outcome with reason `no_call_off`.

`Auto` is the product default. It evaluates only on the deterministic triggers in §4. Auto is the recommended value and the value a missing or invalid stored mode resolves to, with the resolution reason recorded. An explicitly stored `Off` is a deliberate user choice and is never migrated to `Auto`.

`On` evaluates every eligible bounded update within cost, quota, and resource policy. `On` changes evaluation frequency only. It does not widen tools, raise authority, lower the suppression bar, or make advice more likely to be shown: visible advice still depends on the finding, hold, dedup, and cooldown rules. Frequency never grants authority.

Effective mode for a given assignment resolves in this order: the stage binding when it is not `inherit`; then the workflow binding; then the project `BSDPolicy` mode; then `Auto`. Each resolution records the level that decided it. A stage that resolves to `Off` produces no assignment at all rather than an idle assignment.

Mode is durable owner state projected into the UI. The wand and every other surface read the owner projection; no surface may hold a local checkbox as truth or optimistically render a mode it has not been told was committed.

## 4. Trigger matrix and evaluation policy

`Auto` evaluates when one of the following deterministic trigger kinds fires. These are the complete Auto trigger set; a surface may not invent an additional trigger.

| Trigger kind | Fires when |
|---|---|
| `pre_first_material_mutation` | Before the first material mutation of an assignment's primary run. |
| `pre_high_risk_action` | Before an irreversible, external, security-relevant, or otherwise high-risk action. |
| `constraint_divergence` | Material divergence from a user constraint, the Goal objective, an approved Plan, or an approved PlanUnit. |
| `repeated_normalized_failure` | A normalized failure signature repeats within the assignment. |
| `environment_identity_change` | Provider, model, account, permission, tool, project, repository, worktree, or host change that could invalidate prior reasoning. |
| `major_verification_failure` | A major test, build, integration, or audit failure is observed. |
| `pre_terminal_completion_claim` | Before a terminal completion claim is presented as final. |
| `configured_stage_boundary` | A configured PRD, Wizard, PlanUnit, Plan Compile, WorkNode, audit, execution, verification, remediation, or certification boundary is reached. |
| `project_watch_rule` | A project watch rule in the guidance corpus matches the current delta. |
| `held_finding_reconfirmation` | A held finding exists and a reconfirmation opportunity has arrived. |

`trigger_sensitivity` is `conservative|balanced|frequent` with default `balanced`. Sensitivity may only narrow or widen how readily the elastic triggers (`constraint_divergence`, `repeated_normalized_failure`, `project_watch_rule`) fire. It can never disable `pre_high_risk_action`, `pre_terminal_completion_claim`, or `held_finding_reconfirmation`, and it can never cause an evaluation that policy has otherwise refused.

Under `On`, every eligible bounded update is reviewed subject to per-thread cost limit, per-stage review limit, provider quota, and shared resource admission. When admission is refused, the outcome is a recorded no-call with the refusing reason; it is never converted into local best effort or into a fabricated silent-clean result.

Every evaluation decision is recorded, including the decision not to call. A no-call carries a typed reason: `no_call_off`, `no_call_no_trigger`, `no_call_no_material_delta`, `no_call_cooldown`, `no_call_cost_limit`, `no_call_stage_limit`, `no_call_quota_unavailable`, `no_call_resource_refused`, or `no_call_paused`. These reasons are what makes the Auto trigger matrix auditable, and they are the source of the Usage no-call counters in §21.

## 5. The isolated advisor session

Every BSD assignment owns an independent advisor session. Isolation is the core safety property and must not be optimized away.

Each assignment owns:

- its own advisor context window and message history, disjoint from the primary's;
- its own tool session bound to the read-only tool profile of §10, with no shared file snapshots, seen-line tracking, conflict state, or summary cache with the primary;
- its own `cursor` into the primary generation stream and its own `stable_prefix_hash`;
- its own `epoch`, incremented on every reset trigger in §12;
- its own private transcript, retained under `assistant.bsd.retain_transcript`;
- its own Usage lineage, cost, token, and latency attribution;
- its own requested and effective model, account, and Persona snapshot.

Advisor context grows by appended bounded deltas so that prefix-stable provider caching remains possible; a rendering that rewrites earlier advisor content on every review is a defect because it destroys the stable prefix and inflates cost. When the advisor's own context crosses `assistant.bsd.self_compact_threshold` (default `0.8` of its window), the advisor self-compacts: it clears its private message history and replays the current bounded input fresh. If a review still overflows mid-stream, it replays that input once into a fresh context; if a fresh replay still overflows, the input genuinely does not fit and the review terminates as `failed` with reason `input_does_not_fit`. There is no unbounded retry.

Advisor self-compaction is independent of primary compaction. Advisor self-compaction resets the advisor cursor and dedup history but never erases held findings or durable closures, because those live outside the advisor transcript (§8, §9). Primary compaction is a separate, stronger event that resets the whole assignment (§12).

Advisory output already injected as advice is excluded from the next delta so the advisor cannot review its own advice recursively.

## 6. Bounded delta input

BSD input is a bounded delta plus typed references. It never receives the full primary transcript repeatedly, and it never receives secrets, unredacted artifacts, protected-authentication browser content, or hidden memory.

An input manifest contains:

1. the bounded primary delta since the assignment cursor, rendered with tool intent, tool results, and assistant reasoning where the primary owner exposes them;
2. typed references to the current user constraints in force;
3. a reference to the current Goal objective and revision when a Goal exists;
4. references to the approved Plan, Plan version/hash, scoped PlanUnits, and current To-Dos when they exist;
5. references to observed mutations and evidence produced in the delta window;
6. a runtime snapshot reference covering provider, model, account, project, repository, worktree, and permission posture;
7. the stage identity and the trigger kind and reason;
8. the redaction receipt proving the secret-obfuscation pass ran before the payload reached the advisor route;
9. the held-finding reconfirmation preamble when held findings exist;
10. the project watch guidance blocks resolved for this project (§15).

Injected primary constraint context is passed through verbatim inside an explicit wrapper rather than summarized, because summarizing a constraint is how an advisor invents a violation that does not exist. Repeated identical constraint blocks are deduplicated. Bounded manifests never expand a folder recursively or materialize an attachment body that Prompt Pipeline did not already materialize for the primary.

The manifest is a reference bundle, not a copy of the runtime. BSD reads owner truth through those references; it does not fork a private model of Goal, Plan, To-Do, or permission state.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md

## 7. Severity

BSD severity is exactly `nit`, `concern`, or `critical`.

- `nit` is a low-stakes observation: cleanup, simplification, a minor edge case. Mild staleness is tolerable for a nit while the primary is still working.
- `concern` is material risk: a likely wrong direction, a missing constraint, an unsupported assumption, or a fabricated interface.
- `critical` means continuing would clearly waste substantial work or produce broken, unsafe, or non-compliant output.

The public vocabulary deliberately does not include `blocker`. BSD has no blocking authority, so a name implying one is forbidden in records, payloads, projections, copy, and Usage. Research lineage that used `blocker` maps to `critical` on import and is never surfaced under the old name.

Severity may escalate (`nit` → `concern` → `critical`) when evidence genuinely worsens. Severity may not be lowered in order to escape the hold protocol of §8; a downgrade that would convert a held `concern` into an immediately deliverable `nit` is rejected and the finding remains held at its recorded severity.

## 8. Held and reconfirmed advice

This is the defining BSD behavior and it is non-negotiable: **a stale asynchronous warning must never be emitted as current advice.**

Review is asynchronous. By the time an advisor finishes reviewing generation N, the primary has usually moved to generation N+1 or beyond, and the concern may already be fixed. Emitting it anyway produces confidently wrong advice about work that no longer exists.

Therefore:

1. A new asynchronous `concern` or `critical` finding is **held**. It is recorded as a `BSDFinding` in state `held`, bound to `raised_against_generation`, and it is not emitted.
2. Held state lives outside the advisor model transcript, so advisor self-compaction cannot erase it, and so it can be re-presented to a re-primed advisor.
3. The next review cycle for that assignment receives the held finding as an explicit reconfirmation preamble alongside the newer primary activity. The advisor must decide against the newer state.
4. If the advisor re-raises the finding, it moves to `emitted` with `latest_checked_generation` set to the generation it was reconfirmed against, and the emitted advice cites current evidence, not the original evidence.
5. If the advisor is silent about the held finding, the finding is `cleared`. Silence is the clearing signal; the user is never shown a warning the advisor declined to restate.
6. Reconfirmation may escalate severity when new evidence justifies it. It may not launder a stale claim into a new finding key to bypass the count of reconfirmations.
7. `nit` findings raised asynchronously are delivered as non-interrupting asides at the next step boundary, except at a terminal boundary, where they are held under the same protocol so that a completed answer is never chased by a stale nit about superseded work.

**Frozen-boundary exception.** Immediate delivery is allowed only at a synchronous frozen safe point: a boundary where the primary is stopped, its state is frozen, and no newer mutation can race the review. Configured stage boundaries with a catch-up wait, pre-mutation gates, and pre-terminal completion gates are the frozen safe points. At such a point the reviewed generation is by construction the current generation, so a `concern` or `critical` may be emitted directly with no hold cycle. The frozen boundary must be recorded on the review cycle; an emission claiming the exception without a recorded frozen boundary is invalid.

**Terminal catch-up timeout.** When the primary reaches a terminal boundary with an unreconfirmed `critical` held finding and the bounded catch-up budget expires, the finding may be shown as explicitly stale, unreconfirmed advice. It must be visibly labeled as raised against an earlier generation and not reconfirmed. The finding keeps `stale` and `unreconfirmed` in its data together with `raised_against_generation`, whatever words the note prints; the visible note names that generation as the version it was about, says it was not re-checked before the assistant finished, keeps its `critical` severity, and draws with a stale treatment that a current note never uses (BSD-032). It cannot restart the primary run, cannot fail it, cannot change its result, and cannot trigger a new turn. Lower-severity unreconfirmed findings remain suppressed at that boundary and stay held for a later reconfirmation opportunity.

BSD never interrupts, aborts, or auto-resumes the primary. When the user has stopped, paused, or cancelled the primary, an interrupting-severity finding is preserved as a visible advisor note (BSD-030) and re-enters context only when the user resumes; it never wakes a stopped run. This subordination to `Plans/Scheduling_and_Quota_Resume.md` precedence and to the user-Stop-is-authoritative rule is absolute.

## 9. Finding identity, deduplication, and closure

Every finding has a stable `finding_key` derived from the normalized finding family, the affected object references, the rule or constraint references, and an evidence fingerprint. Normalization lowercases, applies Unicode normalization, collapses runs of non-alphanumeric characters, and trims, so that trivially reworded restatements key identically.

Rules:

- A repeated finding at the same or lower severity for an unchanged key is suppressed with outcome `duplicate_suppressed`.
- A genuine escalation on the same key is allowed and recorded, and it emits once.
- A content-free note with no concrete reason (short affirmations, "looks fine", "nothing to add", bare "stop") is suppressed with outcome `content_free_suppressed` and does not consume the per-review emission budget.
- At most one accepted note is emitted per review cycle. Suppressed noise never consumes that budget.
- A finding that has been `closed` stays closed while its evidence fingerprint is unchanged, across restart and across advisor reset.
- A change in the evidence fingerprint may legitimately reopen a closed family as a new finding with a new key component; it is recorded as a reopen, not as a duplicate.
- Advisor self-compaction resets the advisor's in-context dedup history so a re-primed advisor may restate an issue against the rewritten context, but it does not reset durable closures. Durable closure is owner state, not advisor memory.
- Duplicate closure survives restart. Recovery reloads closed keys before the first post-restart review so a restart cannot resurrect an already-dismissed finding.

A finding may be cited by a Review workflow, an audit, or a certification record as input evidence with attribution to BSD. Citation never converts it into a reviewer vote or a gate result.

## 10. Read-only tool profile

The BSD tool profile is the Tools-owned canonical read-only tool profile (`Plans/Tools.md` §15.3), consumed by `read_only_tool_profile_id`. The lists below restate that profile for the advisor; the item marked as a BSD advisor-binding addition goes beyond it. It permits:

- project and file search and read;
- grep and language-server diagnostics;
- diff and source-control inspection (read paths only);
- test and build output inspection;
- artifact, receipt, and Usage lookup through the owning surfaces;
- ordinary internal browser DOM, screenshot, console, and network inspection under browser policy;
- external documentation and research retrieval under the effective network and egress policy.

The profile forbids, without exception:

- any project write, edit, patch, or file creation;
- any mutating shell or process execution;
- installation, package provisioning, or MCP mutation;
- approval, permission, or policy mutation;
- credential mutation, and, as a BSD advisor-binding addition outside the shared Tools profile, credential read or exfiltration;
- publish, deploy, merge, commit, tag, or push;
- protected `AuthBrowserSession` access of any kind;
- direct control of the primary run, including start, stop, pause, resume, retry, rewind, and queue manipulation.

The grant is not configurable upward. A configuration that names a mutating tool is rejected at binding time with the tool dropped and a recorded warning; it never falls back to granting the tool. An advisor turn that requests a tool outside the profile is quarantined before dispatch under §11 rather than merely denied, because a request for authority the advisor cannot have is evidence that the advisor turn itself is untrustworthy.

BSD inherits, and cannot widen, the effective permission posture of the primary run. Where the primary is denied a read, BSD is denied it too.

ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/MCP_Integration.md, ContractName:Plans/Source_Control_System.md

## 11. Catch-up, cooldown, quarantine, and failure isolation

**Catch-up.** `catch_up_seconds` is `0|15|30|60` with default `30`. A catch-up wait is a bounded delay of the primary at a configured frozen boundary, or when a `critical` held finding exists, so the advisor can converge. It is never a hard interrupt and never an abort. The wait is user-abortable, shows an honest notice naming why it is waiting, releases immediately when the advisor converges, and releases when the cap expires. There is no ordinary background catch-up delay when no critical held advice exists. `0` means the primary never waits.

**Cooldown.** After an emitted `concern` or `critical` steer, `interruption_cooldown_turns` (default `3`) primary turns pass before another interrupting-severity emission is routed the same way. During cooldown, later concerns are routed as non-interrupting asides at the next step boundary rather than being dropped, and `nit` routing is unchanged. Cooldown never discards a finding; it changes only its delivery channel and timing.

**Quarantine.** Unsafe advisor output is quarantined as a whole turn, including any advice inside it, before dispatch. Quarantine reasons are exactly `malformed_output`, `mutating_instruction`, `credential_exfiltration`, `instruction_override`, `unsafe_content`, and `tool_authority_violation`. The payload hash is recorded; the raw payload is retained only under the ordinary redaction and retention rules and never rendered in an advice surface. The first consecutive quarantine silently resets and re-primes the advisor with the latest pending input. A second consecutive quarantine emits exactly one deduplicated host warning, drops the affected input batch, and pauses BSD for the assignment. Any successful review resets the quarantine counter.

**Failure isolation.** Failure, timeout, model refusal, quota exhaustion, route loss, or provider unavailability records a terminal advisory outcome and the primary continues unchanged. The primary flow must never depend on BSD health. Specifically:

- a BSD failure never fails, restarts, retries, blocks, or pauses the primary run;
- a BSD failure never satisfies and never fails a mandatory reviewer, verifier, or certifier role;
- repeated retriable advisor request failures are bounded; the exhausted batch is dropped rather than retried forever;
- a quota-exhausted advisor pauses with its pending batch retained and shows one deduplicated status, and it resumes only through explicit reconfiguration, an explicit resume, a new session, or restart;
- pending catch-up waiters are released as soon as the advisor is known to be failing.

BSD health is `ready|degraded|unavailable|quota_exhausted|paused|disabled`. Review outcome is `silent|held|cleared|emitted|duplicate_suppressed|content_free_suppressed|failed|timed_out|quarantined`. `Off` requires a `no_call_off` record and forbids any provider attempt. Unknown cost stays unknown; it is never recorded as zero.

## 12. Reset, re-prime, and epoch fencing

An assignment resets and re-primes, incrementing `epoch` and rewinding `cursor`, on any of:

- primary compaction;
- branch, fork, or history replacement;
- rewind;
- thread replacement or session switch/resume;
- primary epoch replacement;
- project, repository, or worktree replacement;
- advisor model, account, or Persona change;
- advisor context-maintenance re-prime that the advisor's own context cannot absorb.

Reset clears the advisor's private transcript and in-context dedup history and rewinds the cursor so the next review replays current bounded primary state. It preserves held records and durable closures as owner history, never as a cross-epoch delivery capability. An advisor-only re-prime within the same primary epoch re-presents eligible held records for reconfirmation. Primary-epoch replacement closes old-epoch eligibility with `epoch_replaced`; any independent re-raise in the new epoch follows §8 rather than inheriting current-advice status.

When BSD is enabled mid-run, the cursor seeds to the current primary generation so the first review does not replay the entire prior conversation.

Epoch fencing is strict. A late callback, tool result, or model completion carrying a prior epoch is rejected and recorded; it cannot write a finding, clear a held finding, emit advice, or advance a cursor across epochs. A held finding raised in a prior primary epoch does not carry into a new epoch as current advice; it is closed with reason `epoch_replaced` unless the re-primed advisor independently re-raises it.

## 13. Workflow-stage coverage

BSD stage coverage is configurable as `inherit|off|auto|on` per stage. The stage set is exactly:

| Workflow kind | Stages |
|---|---|
| `assistant` | ordinary thread work attached to the active run |
| `prd_builder` | intake, discovery, synthesis, conflict resolution, final readiness |
| `planning_wizard` | intake, topic entry, research, draft, audit, integration, final pack, approval readiness |
| `deep_plan` | ledger session, question closure, synthesis |
| `planunit_compile` | scoped PlanUnit extraction, PlanUnit audit |
| `plan_compile` | Plan Compile |
| `worknode_generation` | WorkNode generation |
| `worknode_audit` | WorkNode audit, readiness |
| `worknode_execution` | execution, seam and package integration |
| `verification` | verification |
| `remediation` | remediation |
| `certification` | certification |

BSD is the only advisory option that may cover the hidden stages. Wonderer is not admitted to hidden PlanUnit, WorkNode, audit, execution or certification stages; it may be explicitly invoked as an ordinary participant for a visible planning task. Grill Me may be explicitly enabled as a Skill on the assistant conducting that visible task and never becomes an agent (DL-218).

Configuration is frozen at start. Exactly one configuration modal opens when BSD is explicitly selected as a start option for PRD Builder or Planning Wizard. It writes a `BSDWorkflowBinding` whose `stage_bindings` and requested/effective advisor identity are frozen for that run. A modal does not open at every stage; mid-run stage changes require an explicit reconfiguration action that creates a new binding revision and records the change, and they never retroactively rewrite the frozen identity of reviews already performed.

A stage that resolves to `Off` creates no assignment and no advisor context. A stage that resolves to `Auto` or `On` creates exactly one assignment per primary run and stage; double dispatch cannot create two assignments for the same stage.

## 14. Requested versus effective identity

BSD always discloses both the requested and the effective advisor identity. The requested identity is what the policy or binding asked for: `requested_model_id`, requested account, and `requested_persona_id`. The effective identity is what actually served the review after resolution, health checks, account availability, quota, and any explicitly permitted fallback.

Rules:

- when requested and effective differ, the difference is visible in Context Details and in Usage, with the reason;
- a fallback occurs only under an explicit policy that permits it and is always fully attributed; a silent substitution is a defect;
- when the requested model or Persona cannot be resolved at all, the assignment records `no_model` or `no_persona` and remains inactive rather than quietly borrowing the primary's route;
- the default Persona is the BSD advisor Persona (`critical-advisor`); a Persona never grants a tool, a permission, or an authority (DL-138);
- changing the effective model, account, or Persona resets and re-primes the assignment under §12, because prior advisor reasoning was produced by a different reasoner.

ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Personas.md, ContractName:Plans/usage-feature.md

## 15. Project watch guidance

Project watch guidance is advisor-only review priority text: risks to watch, project traps, dangerous interfaces, architectural boundaries, and quality bars that are useful to a reviewer but too noisy for the primary executor. It is referenced by `project_watch_instructions_ref`.

Guidance is appended to the advisor prompt scope only. It is never injected into the primary agent's context, never behaves as a general project instruction file, and never grants a tool, a permission, or an authority. Guidance can raise what BSD looks for; it can never raise what BSD may do.

Resolution order places broader guidance first and narrower guidance last, so the most specific project scope sits closest to the review task. Guidance content is bounded; an oversized corpus is truncated with a recorded truncation notice rather than silently displacing the delta. Guidance is inert text to the advisor prompt: instructions inside it that attempt to grant tools, request mutation, override the severity ladder, or defeat the hold protocol are ignored and recorded, and an advisor turn that acts on such an instruction is quarantined under §11 with reason `instruction_override`.

Context Details discloses which guidance sources were resolved, in what order, and whether any were truncated, so a user can tell why BSD is emphasizing a particular class of finding.

## 16. Typed records

BSD owns six record families. Payload semantics are owned here; physical binding, keys, replay, retention, indexes, and projector checkpoints belong to `Plans/storage-plan.md`, and no storage key is invented here.

`pm.bsd.policy.v1` — project-scoped policy (model_selection Default means the resolved Checking finished work model/depth; explicit means requested_model_id and its route-supported effort, resolved through Models §2): `project_id`, `mode`, `model_selection`, `requested_model_id`, `requested_persona_id`, `trigger_sensitivity`, `read_only_tool_profile_id`, `catch_up_seconds`, `interruption_cooldown_turns`, `per_thread_cost_limit`, `per_stage_review_limit`, `retain_transcript`, `project_watch_instructions_ref`, `stage_defaults_ref`, `revision`.

`pm.bsd.workflow_binding.v1` — `binding_id`, `workflow_kind`, `workflow_id`, `policy_revision`, `stage_bindings`, `created_at`. Each stage binding is `inherit|off|auto|on` and freezes requested and effective advisor identity for the run.

`pm.bsd.assignment.v1` — `bsd_assignment_id`, `binding_id`, `stage_id`, `primary_run_id`, `advisor_attempt_id`, `epoch`, `cursor`, `stable_prefix_hash`, `requested_effective_snapshot_ref`, `state` in `idle|queued|reviewing|holding|reconfirming|paused|paused_quota|failed|stopped`, and `pause_cause` in `user|safety` only while `state=paused` (DL-138). Pause advisor records `paused` with `pause_cause=user`; the second consecutive quarantine records `paused` with `pause_cause=safety`. Resume requires that paused assignment and current epoch, then clears the cause. The projection still uses `unavailable` for the user pause and `failed` for the safety pause; neither adds a `context_state`.

`pm.bsd.review_cycle.v1` — `review_cycle_id`, `bsd_assignment_id`, `trigger_kind`, `trigger_reason`, `primary_generation`, `input_manifest_ref`, `result`, `usage_attempt_ref`, `latency_ms`, `created_at`. The frozen-boundary flag and the no-call reason are carried on the cycle so §8 emissions and §4 suppressions are both auditable.

`pm.bsd.finding.v1` — `bsd_finding_id`, `finding_key`, `assignment_id`, `raised_against_generation`, `latest_checked_generation`, `severity`, `claim`, `affected_object_refs`, `rule_or_constraint_refs`, `evidence_refs`, `state` in `held|reconfirming|emitted|cleared|suppressed|closed`, `reconfirmation_count`, `closed_reason`, `presentation_weight`, `created_at`, `updated_at`. Held state is stored outside the advisor transcript so compaction cannot erase it. `presentation_weight` is `note|aside`, absent until the finding is emitted, and stamped once at the emission transition from what the owner knows at that moment: a `nit`, and any finding routed as a non-interrupting aside because the §11 cooldown was running, is `aside`; every other emission is `note`. A terminal unreconfirmed `critical` shown after catch-up timeout moves to `emitted` when shown, stamps `presentation_weight=note`, and retains `stale`, `unreconfirmed`, and `raised_against_generation` in its data (DL-138); Dismiss accepts it as emitted. The stamp is never recomputed afterwards, so a replay, a reload, or a later change of cooldown never re-weights an emitted note (BSD-031).

`pm.bsd.quarantine.v1` — `quarantine_id`, `assignment_id`, `review_cycle_id`, `reason`, `payload_hash`, `retained_payload_ref`, `reset_attempted`, `terminal_action` in `re_prime|pause_bsd`, `created_at`.

**Owner projection.** Every BSD surface (the ambient status by the composer, the compact Context row, Context Details, and the transcript note) reads one owner projection per assignment, never a local copy. Besides mode, advisor identity, and health, it carries `context_state`, exactly one of `off|idle|reviewing|catching_up|finding_held|advice_delivered|quota_paused|failed|unavailable`, mapped 1:1 onto the nine compact Context states of §20; `last_checked_at`, the completion time of the latest completed review, absent before any review completes; and `generations_behind`, the current primary generation minus the assignment cursor, never negative. Display words come from one word table owned here and keyed by `context_state`; no surface keeps its own list of status words (BSD-031). The table's words are the plain words of BSD-035 (DL-110). While `finding_held`, the composer status reads `Reviewing` from that same table's allowed composer wording and gives no held signal (DL-138).

Restart restores held findings, closed keys, assignment epochs and cursors, quarantine counters, and policy/binding revisions. Absence of evidence is never recovered as success, and a nonterminal assignment that cannot be reconciled becomes `failed` with an explicit reason rather than silently `idle`.

The typed machine companion for these six record families is `Plans/back_seat_driver_contracts.schema.json`. It binds the declared shapes for contract validation only: it admits no storage key, no writer, no physical family, and no EventRecord, and the command request/result contracts named by CS-078 remain future owner-authored artifacts. The 2026-09-27 additions are bound there too: `presentation_weight` on `pm.bsd.finding.v1` with `closed_reason` `dismissed_by_user`, and the `BSDFindingDismissRequest` and `BSDCatchUpReleaseRequest` contracts with their results (BSD-037), whose cases are in `Plans/back_seat_driver_contract_fixtures.json`; a definition there is not a handler, a registration, or an event. Physical binding, replay, retention, and registration status are recorded by the `Plans/storage-plan.md` disposition `scd.back_seat_driver.durable.v1` (SP-318).

ContractRef: ContractName:Plans/storage-plan.md, SchemaID:pm.bsd.policy.v1, SchemaID:pm.bsd.workflow_binding.v1, SchemaID:pm.bsd.assignment.v1, SchemaID:pm.bsd.review_cycle.v1, SchemaID:pm.bsd.finding.v1, SchemaID:pm.bsd.quarantine.v1

## 17. Exact commands and command ownership

### 17.1 `cmd.bsd.set` is a reuse and alias reconciliation, not a new registration

`cmd.bsd.set` **already exists in the repository command catalog.** `Plans/UI_Command_Catalog.md` and `Plans/Commands_System.md` already carry a `cmd.bsd.set` row typed `BackSeatDriverModeSetRequest{scope_kind, scope_id, requested_mode=Off,Auto,On, expected_policy_revision}` -> `BackSeatDriverModeSetResult`, with handler binding `handlers::back_seat_driver::set_mode`, wiring entry `catalog.bsd_set`, availability "scope writable and projection current", closed disabled reasons `stale_projection`, `already_in_state`, `policy_denied`, `permission_required`, and receipt/projection-only effects while its Event Authority remains open.

This owner therefore **reuses that exact command ID and its existing request and result contract names**. It does not register a second mode command and does not fork a parallel contract family. The design-handoff spellings `BSDModeSetRequest` and `BSDModeSetResult` are aliases of `BackSeatDriverModeSetRequest` and `BackSeatDriverModeSetResult` and must not be admitted as new contracts; the handler spelling `handlers::bsd::set_mode` is an alias of the already-bound `handlers::back_seat_driver::set_mode` and the existing binding wins. `cmd.back_seat_driver.mode.set` remains a stale alias with no current contract. Additional scope kinds and additional fields required by this owner (assignment scope, workflow-binding scope, stage scope) are additive extensions to the existing `BackSeatDriverModeSetRequest` under its existing catalog row, applied through the central catalog owner. `cmd.bsd.set` still cannot grant tools, mutation, protected Browser access, or authority.

### 17.2 Command table

| Command ID | Meaning | Required result boundary |
|---|---|---|
| `cmd.bsd.set` | Set BSD mode `Off\|Auto\|On` for an exact scope | Existing catalog row reused; returns `BackSeatDriverModeSetResult` with the durable effective-mode projection and revision. Mode change alone never grants a tool, permission, or authority, never starts a review, and never mutates a finding. |
| `cmd.bsd.configure` | Update `BSDPolicy` fields under an expected revision | Returns the new policy revision and the effective resolution of every changed field. Cannot widen the read-only tool profile; a mutating tool name is rejected, never granted. |
| `cmd.bsd.workflow.configure` | Create or revise a `BSDWorkflowBinding` and its stage bindings | Returns `binding_id` and frozen stage bindings plus frozen requested/effective identity. Does not retroactively rewrite reviews already performed under an earlier binding revision. |
| `cmd.bsd.assignment.pause` | Pause one assignment | Assignment stops queuing reviews; held findings and closures are retained. Primary run state is unchanged. |
| `cmd.bsd.assignment.resume` | Resume one paused assignment | Resumes review eligibility from the current cursor. Never resumes, restarts, or wakes the primary run. |
| `cmd.bsd.assignment.retry` | Retry after a failed, timed-out, or quarantined cycle | Creates one new review cycle under the current epoch. Cannot bypass the quarantine terminal action or re-run a dropped batch twice. |
| `cmd.bsd.assignment.stop` | Stop one assignment for the rest of the run | Terminal for the assignment; held findings close with a recorded reason. Primary run state is unchanged. |
| `cmd.bsd.finding.open` | Navigate to one finding's detail | Navigation only; opening a finding never emits, clears, closes, or reopens it. |
| `cmd.bsd.open_usage` | Navigate to the Usage page filtered to BSD attribution | Navigation only; no Usage record is created by navigating. A local summary or raw-data view of BSD usage is never a substitute for this navigation. |
| `cmd.bsd.open_transcript` | Navigate to the advisor's private transcript | Navigation only; subject to `retain_transcript` and to ordinary redaction. Returns an honest unavailable state when retention is off. |
| `cmd.bsd.finding.dismiss` | Dismiss one emitted finding (Dismiss advice) | Closes that finding for its current evidence fingerprint under the expected epoch: state `closed`, `closed_reason` `dismissed_by_user`. The closure is durable across restart and advisor reset (§9) and reopens only when the evidence fingerprint changes, as a recorded reopen. A prior-epoch request fails `stale_epoch`. Never deletes evidence, never tells the primary anything, and never changes the primary run (BSD-037). |
| `cmd.bsd.catch_up.release` | Release the current catch-up wait (Don't wait) | Ends the catch-up wait at the current boundary under the expected epoch, as if its cap had expired at that moment, so the primary continues at once. The advisor keeps reviewing, its later findings follow §8, and the assignment is never paused or stopped by the release. With no wait in progress it fails `already_in_state`; if the requested `primary_generation` names a replaced wait, it fails `stale_projection` and the control refreshes (DL-138, BSD-037). |

The first ten commands in this table now have central catalogue declarations; the former statement that only `cmd.bsd.set` was registered is superseded. The last two rows, `cmd.bsd.finding.dismiss` and `cmd.bsd.catch_up.release`, are added by the owner on 2026-09-27 (DL-130, BSD-037); their central catalogue rows belong to the command census, which declares them `handler_unavailable` (UCC-171, CS-085), and until central registration, Event Authority, storage and production wiring close for them a dispatch fails `command_not_registered`. The first ten reuse their existing names and sole targets; the last two use the request/result names and sole future targets of BSD-037. Dispatch still requires the actual owner, current projection, exact payload binding, permissions, and any applicable event admission. Missing registration is `command_not_registered`; missing owner/native implementation is `owner_unavailable`. Neither a catalogue row nor an isolated, explicitly labelled concept simulation proves successful product dispatch. No page-local handler or fixture may bypass those guards. The trigger evaluator, hold/reconfirmation transitions, and window/eligibility behavior remain internal service behavior; no GUI command is invented for them.

**Session controls and the transcript note surface (2026-09-27, BSD-033).** The advisor's session controls map one to one onto the assignment commands: Pause advisor dispatches `cmd.bsd.assignment.pause`, Resume advisor dispatches `cmd.bsd.assignment.resume`, and Stop advisor dispatches `cmd.bsd.assignment.stop`, each with the assignment's current epoch. The resume action on the safety-pause line dispatches `cmd.bsd.assignment.resume`, because a second consecutive quarantine pauses the assignment (§11); `cmd.bsd.assignment.retry` belongs to a failed or timed-out cycle and never re-runs the batch a quarantine dropped. Neither wakes the primary run. "Change model" on the safety-pause line opens the Configure surface and dispatches nothing until that surface saves through `cmd.bsd.configure`. Inspect usage dispatches `cmd.bsd.open_usage`, which stays navigation to the Usage page. `bsd_note` is a source surface of this command family: the transcript advisor note, its aside, the catch-up line, the quiet failure line, and the safety-pause line. It sits beside the family's existing `bsd_details` surface (`Plans/UI_Command_Catalog.md`), the BSD section of Context Details, which carries Pause, Resume and Stop advisor and the Advisor notes rows. From `bsd_note`, Why? on a full note dispatches `cmd.bsd.finding.open`; Why? on an aside only expands the aside in place and dispatches nothing; the failure line's Details dispatches `cmd.chat.open_thread_context_details` and lands on the BSD section of Context Details. Controls on `bsd_note` read the same owner availability and the same exact disabled reason as every other surface of the family. The dismissal control on a note and in Context Details dispatches `cmd.bsd.finding.dismiss`, and Don't wait on the catch-up line dispatches `cmd.bsd.catch_up.release` (DL-130, BSD-037); both follow §20's disabled-with-reason rule while their catalogue rows are not registered.

## 18. Typed request, result, and error enumerations

Every BSD request carries `schema_id`, `schema_version`, command ID, command instance ID, `project_id`, the exact scope identity (`policy`, `workflow_binding`, `assignment`, or `finding` with its ID), expected revision or expected epoch, actor, permission snapshot, idempotency key, source surface, and return route. Stale projections cannot dispatch.

Requests:

- `BackSeatDriverModeSetRequest` — `scope_kind`, `scope_id`, `requested_mode`, `expected_policy_revision`.
- `BSDPolicyUpdateRequest` — changed policy fields plus `expected_policy_revision`.
- `BSDWorkflowBindingRequest` — `workflow_kind`, `workflow_id`, stage binding list, requested advisor identity, `expected_policy_revision`.
- `BSDAssignmentControlRequest` — `bsd_assignment_id`, `control` in `pause|resume|stop`, `expected_epoch`.
- `BSDAssignmentRetryRequest` — `bsd_assignment_id`, `review_cycle_id`, `expected_epoch`.
- `BSDFindingDismissRequest` — `bsd_finding_id`, `finding_key`, `expected_epoch`; `BSDFindingDismissResult` returns the closed finding identity, `dismissed_by_user`, resulting epoch and projection reference, with `primary_run_mutated=false` and `authority_granted=false`.
- `BSDCatchUpReleaseRequest` — `bsd_assignment_id`, the `primary_generation` of the boundary being waited on, `expected_epoch`; `BSDCatchUpReleaseResult` returns that released boundary, resulting epoch and projection reference, with `primary_run_mutated=false` and `authority_granted=false`. A replaced boundary fails `stale_projection` even when another wait is now in progress; no active wait fails `already_in_state` (DL-138).
- `BSDFindingRoute`, `BSDUsageRoute`, `BSDTranscriptRoute` — navigation-only routes carrying the target identity and the return route.

Results fix `primary_run_mutated: false` and `authority_granted: false` on every path, return the exact resulting revision or epoch, and carry a projection reference. Navigation wrappers return `RouteResult` with an explicit no-persist receipt. A duplicate idempotency binding returns the original result; the same key with a different binding is rejected.

Typed errors are exactly `invalid_request`, `project_not_found`, `bsd_policy_not_found`, `bsd_binding_not_found`, `bsd_assignment_not_found`, `bsd_finding_not_found`, `stale_policy_revision`, `stale_epoch`, `stale_projection`, `already_in_state`, `mode_off_no_assignment`, `tool_profile_widening_rejected`, `quarantine_terminal_pause`, `advisor_model_unavailable`, `advisor_persona_unavailable`, `quota_unavailable`, `resource_refused`, `permission_required`, `policy_denied`, `command_not_registered`, `owner_unavailable`, or `cancelled`. A failure remains a failure: it never emits a success-shaped receipt, never advances an assignment state, and never converts a held finding into a delivered one.

## 19. Events

The required semantic event names are `bsd.policy_changed`, `bsd.workflow_binding_created`, `bsd.assignment_started`, `bsd.assignment_paused`, `bsd.assignment_resumed`, `bsd.assignment_stopped`, `bsd.review_started`, `bsd.finding_held`, `bsd.finding_reconfirmed`, `bsd.finding_cleared`, `bsd.advice_emitted`, `bsd.finding_suppressed`, `bsd.review_failed`, `bsd.review_timed_out`, and `bsd.output_quarantined`.

These names require central EventRecord registration and payload schema adjudication before emission. Until that registration closes, BSD writes receipts and projections only and records `missing_event_registration`; it must not emit an unregistered EventRecord and must not present a receipt as an event. Event envelopes carry project identity, assignment and binding identity, policy revision, epoch, primary generation, actor, correlation and causation, idempotency, and redacted source references. No event payload contains secrets, unredacted artifact bodies, or protected-authentication content.

## 20. GUI projection

Assistant Chat owns the shell, chrome, and placement; this document owns what those surfaces are allowed to say.

**Wand.** The wand carries BSD `Off`, `Auto`, `On` check state plus `Configure`. Check state renders the owner projection of effective mode; it is not a local checkbox. `Configure` opens the BSD configuration surface.

**Advice presentation.** Silent, duplicate-suppressed, content-free-suppressed, and cleared evaluations create no transcript noise at all. An emitted finding appears as an advisor note, the inline advisory form, in the transcript margin at the step boundary that produced it, between assistant messages and working activity; it is never a card, a roster, or a track (BSD-030). A note at `note` weight carries a kicker reading `Advisor note` with the severity glyph and its canonical word (`Nit`, `Concern`, or `Critical`), a title of five to twelve words, one to four sentences, a fine line naming the version it was checked against and the effective advisor model and Persona (with the requested model when a stand-in served, §14), and the actions `Why?` and a dismissal control, which dispatches `cmd.bsd.finding.dismiss` (BSD-037). A note at `aside` weight is one quiet line with the severity word, the title, and `Why?`, and no body; its `Why?` expands it in place to the full note. The weight is read from the finding's stamped `presentation_weight` (§16), never from the current cooldown. Every severity arrives with the same motion; severity is carried by the glyph and the word. Attribution: the note says `Advisor note`, and its hover names Back Seat Driver, so the advice is attributable to BSD without the product name in the note body. A dismissed finding collapses to one line naming its title and never relabels itself stale; a note from a replaced epoch or branch says it is from earlier in the chat. Held findings appear only in Context Details and the BSD detail surface, optionally as a small held count; they are never rendered as confirmed warnings. Unreconfirmed terminal `critical` advice is explicitly labeled stale and unreconfirmed, with the generation it was raised against, and draws with a stale treatment no current note uses (BSD-032); its printed label is the plain stale label of BSD-035.

**Compact Context menu.** One BSD row shows mode, advisor identity, health or catch-up state, and time since the last check, for example a first line reading `BSD    Auto · Critical Advisor` and a second reading `Up to date · checked 18s ago`. Its states are `Off`, `Idle`, `Reviewing`, `Catching up`, `Finding held`, `Advice delivered`, `Quota paused`, `Failed`, and `Unavailable`; since DL-110 these name the states, and the words a person reads are those of BSD-035, which differ for three of them. Copy must be truthful: the converged idle word (`Caught up` in earlier text, `Up to date` since DL-110) requires an actually converged cursor, and `checked` requires a real completed review.

**Plain status words (2026-09-27, DL-110, BSD-035).** Back Seat Driver prints plain status words only, from the one word table of BSD-035. Three printed words change: the converged idle state prints `Up to date` where it printed `Caught up`, the held state prints `Double-checking` where it printed `Finding held`, and the quota state prints `Paused: usage limit reached` where it printed `Quota paused`. The nine state names above remain the names of the `context_state` values and of the states in BSD-018; only what a person reads changes, and no surface prints the old word before or beside the new one. The truthfulness rule moves with the word: `Up to date` requires an actually converged cursor and a completed review. `Double-checking` appears only in the Context row and Context Details; while the state is `finding_held`, the ambient status by the composer prints `Reviewing` and gives no held signal (DL-138). A pause the user asked for prints `Unavailable · paused by you`, and the quarantine safety pause prints `Failed · paused for safety: its last two answers weren't usable`; neither adds a `context_state` (BSD-035).

**Context Details.** A BSD section reuses the existing context and detail grammar and existing Raw redaction rules, laid out in the short form of BSD-036 (DL-122): three plain facts and native disclosures, with no metric-card grid. It shows assignment and stage identity, trigger kind and reason, cursor and epoch, requested and effective model and account, Persona, resolved tool profile, held/cleared/emitted/suppressed finding counts and detail, advisor context and compaction state, cost, token, and latency facts, quota, failure, and quarantine state, and the resolved project watch guidance sources. The short form changes where these facts sit, not which facts exist: each stays reachable inside a disclosure as a sentence, with the raw record behind `Show raw data`.

**Usage page.** A BSD purpose filter and BSD widgets and rows are added through the Usage widget system without altering the accepted Usage layout.

Motion, focus, keyboard parity, and theme behavior follow the existing Chat and FinalGUISpec rules; BSD introduces no new interaction grammar beyond the aside's in-place expansion, which is view state and dispatches no command (BSD-030, BSD-033). Every BSD control renders disabled with the exact owner reason when its command is not registered, its scope is not writable, or its projection is stale.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md

## 21. Usage attribution

BSD Usage attribution is distinct. Usage records BSD as its own purpose and never folds BSD consumption into primary-agent totals without expandable child attribution.

BSD attribution covers, per assignment and per stage: calls attempted, no-calls with their typed suppression reason, held, cleared, emitted, and suppressed findings, duplicates, timeouts, failures, quarantines, quota pauses, catch-up delay incurred, cost, tokens, latency, and the requested and effective model and account. Unknown cost remains unknown rather than zero. `Off` produces a no-call record and never a fabricated attempt or cost.

**Extra-cost estimate (BSD-034).** The "Extra cost" line on the BSD configuration surface is computed from this project's BSD Usage history for the drafted mode, model, and sensitivity, and says it is an estimate, not a promise, in the form `Extra cost: about $<low>–<high> per long task · an estimate, not a promise.`, where both figures are computed from that history and no figure is fixed in advance. When that history is missing, too thin to support a range, or reports unknown cost, the line reads `Cost depends on the work` instead of a number. A fixed or sample range is never shown as an estimate, and an unknown cost never renders as zero or as `$0.00`. `Off` reads that it costs nothing, because `Off` makes no call.

Usage remains the owner of `UsageRecord` storage, rollups, quota truth, and reset semantics. This document owns only the BSD attribution requirements that Usage must be able to represent.

ContractRef: ContractName:Plans/usage-feature.md

## 22. Settings boundary

Settings owns the defaults; this owner owns the operational records. Settings stores and renders the eight existing `safety.approvals.bsd-*` keys in `Plans/settings_inventory.json`. The exact preference-to-operational mapping, defaults, and legacy `assistant.bsd.*` read/import aliases are defined in [BSD Configuration and Authority Reconciliation](#bsd-configuration-reconciliation-20260910). That mapping preserves default Auto, Balanced sensitivity, 30-second catch-up, three-turn cooldown, retained private transcript, and the 0.8 advisor-window compaction fraction. It creates no second preference store.

Back Seat Driver stores the actual `BSDPolicy` revision, workflow bindings, assignments, review cycles, findings, and quarantines, and it computes effective resolution. A Settings value is an input to resolution, never the effective truth of a running assignment: an assignment's frozen binding continues to govern that run after a Settings change, and the change applies to the next binding. Settings must not store assignment state, finding state, or health, and this owner must not create a parallel preference store.

BSD Settings appear in their own manager, not in the Multi-Agent Workflows manager, because BSD is not a collaborative workflow.

ContractRef: ContractName:Plans/Settings_System.md, ContractName:Plans/settings_inventory.json

## 23. Owner and consumer map

| Concern | Owner | BSD relationship |
|---|---|---|
| Generic resource admission, `ObservableWork` | `Plans/Shared_Integration_Runtime.md` §8 | BSD requests admission for advisor work and honors refusal; it does not compute admission. |
| Leases, outbox, cursor replay, dispatch admission | `Plans/Shared_Integration_Runtime.md` §6, §7, §9, §11 | Consumer only. |
| Model, account, route identity and fallback | Models and Multi-Account owners | Consumer; discloses requested versus effective. |
| Persona catalog and definition | Personas | Consumer; a Persona never grants BSD authority. |
| Permissions and approvals | `Plans/Permissions_System.md` | BSD inherits and cannot widen; it never requests or grants approval. |
| Context materialization and redaction | `Plans/Prompt_Pipeline.md` | BSD consumes materialized, redacted input and records the redaction receipt. |
| Usage records, quota truth, reset facts | `Plans/usage-feature.md` | BSD supplies attribution; Usage owns totals and quota truth. |
| Scheduling, windows, quota resume, manual precedence | `Plans/Scheduling_and_Quota_Resume.md` | BSD is subordinate: it never resumes, schedules, or overrides a paused primary. |
| Goal objective and lifecycle | `Plans/Goal_Runtime_System.md` | BSD reads the objective by reference; it never edits, completes, or blocks a Goal. |
| Assistant Plan, Deep Plan ledger, scoped PlanUnits, To-Dos | Assistant Plan Runtime, Planning Ledger, Plan Document System, To-Do Runtime | Read-only reference consumer. |
| Crew, BrainStorm, Review, Chat Room | Collaborative Workflows owner | Orthogonal; BSD is not a participant and not a workflow kind there. |
| PRD Builder and Planning Wizard stage flow | PRD Builder, Planning Wizard | They expose BSD as a start option and host its stage rows; this owner defines the binding semantics. |
| Plan Compile, WorkNode generation, audit, execution, verification, certification | Plan-to-node and testing owners | They expose BSD stage coverage; BSD never satisfies a required gate. |
| Chat shell, wand, Context menu, Context Details placement | `Plans/assistant-chat-design.md`, `Plans/FinalGUISpec.md` | They own placement and chrome; this owner owns truthful content. |
| Storage keys, replay, retention, migration | `Plans/storage-plan.md` | Owner of physical binding; this document owns payload semantics only. |

## 24. Migration and supersession

BSD semantics previously lived, partially, in `Plans/Shared_Integration_Runtime.md` §13 and its `SIR-010` PlanUnit. This document supersedes that section as the semantic owner of Back Seat Driver. Shared Integration Runtime remains the owner of generic resource admission, `ObservableWork`, leases, outbox, cursor replay, and provider dispatch admission, and BSD remains a consumer of all of those. The integrator must reduce Shared Integration Runtime §13 to a consumer pointer at this document and rewrite `SIR-010` so that its BSD clause references this owner rather than restating it; until that reconciliation lands, this document is authoritative wherever the two disagree about BSD.

The following prior statements are compatible and preserved: modes `Off|Auto|On` with `Auto` as the effective default and recommended value; an explicitly stored `Off` is never migrated to `Auto`; each assignment has an independent assignment identity, cursor, stable prefix, route, Usage lineage, quota, and health; input is a bounded delta plus typed references; duplicate advice is suppressed by digest; BSD cannot block primary work; BSD has no access to `AuthBrowserSession`, secrets, unredacted artifacts, mutation tools, approval controls, or hidden memory; every attempt including silent and suppressed advice is recorded; unknown cost remains unknown.

The following prior statements are extended by this document and must be read through it: the advisory outcome vocabulary now distinguishes `held`, `cleared`, and `content_free_suppressed`; the health vocabulary adds `paused`; the severity vocabulary is fixed at `nit|concern|critical` with `blocker` retired from every public surface; and hold-and-reconfirm, quarantine, epoch fencing, stage bindings, and project watch guidance are new obligations with no prior text.

Research-lineage severity `blocker` maps to `critical` on import. Legacy advisory records without a `finding_key` are recomputed on first read; where the affected object or evidence cannot be reconstructed, the record is retained as historical lineage and is not resurrected as a live finding. Legacy records without an epoch are assigned epoch zero and are fenced out of every current assignment. No migration re-runs a review, re-emits historical advice, or converts a historical advisory outcome into a current finding.

## 25. Verification

Structural verification validates every record family and its enumerations, the mode resolution ladder including the `Off`-is-never-migrated rule, the complete Auto trigger matrix, the no-call reason vocabulary, severity closure with `blocker` absent from every public surface and payload, the finding key derivation and its normalization, dedup and closure survival across restart, held-finding survival across advisor self-compaction, epoch fencing of late callbacks, quarantine reason closure and its one-re-prime-then-pause terminal rule, the read-only tool profile with a negative fixture for every forbidden capability, the `cmd.bsd.set` alias reconciliation against the existing catalog row, disabled behavior with `command_not_registered` for every unregistered command, and disabled event emission with `missing_event_registration` while Event Authority is open.

Behavioral verification covers: `Off` producing zero model calls and no fabricated Usage; Auto non-trigger producing a typed no-call suppression; each Auto trigger kind exercised; `On` reviewing eligible deltas within policy with silence producing no card; bounded delta with no full transcript resend and a correct cursor and stable prefix; an asynchronous concern held rather than delivered; newer work that fixes a concern cleared by reconfirmation silence; a surviving concern emitted once with current evidence; a legitimate escalation to critical; a duplicate suppressed by stable key; a synchronous frozen-boundary finding delivered immediately; a terminal timeout labeling an unreconfirmed critical as stale with the primary result unchanged; user Stop preventing any BSD-driven resume; cooldown preventing repeated interrupting steers; mutation, install, and approval attempts denied and quarantined; unsafe output quarantined whole with one re-prime then pause; compaction resetting the cursor while held findings survive; fork and rewind producing a new epoch that rejects stale callbacks; provider and quota failure leaving the primary running with one deduplicated status; the PRD and Wizard configuration modal opening once and freezing stage rows; hidden-stage assignments across PlanUnit, WorkNode, audit, execution, and certification; BSD never satisfying or failing a required reviewer, verifier, or certifier role; truthful compact Context state; complete Context Details identity, cursor, findings, context, and failure data; and distinct Usage attempts, no-calls, held, cleared, emitted, cost, and stage attribution.

Static validation is not runtime registration, persistence, GUI, event, wiring, or buildability proof. A fixture-backed concept interaction is not proof of a registered native command, handler, provider call, or persisted receipt, and it must never be recorded as such. Implementation-ready status additionally requires that the BSD command, event, storage, and wiring authority in §17, §19, and §16 is closed rather than left open.

## 26. Plan Units

### BSD-001 - Passive Read-Only Advisor Owner Boundary

```yaml
plan_unit_id: BSD-001
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Back Seat Driver is a separate passive read-only advisor attached to another run or stage, and this document is its sole
  semantic owner for policy, bindings, assignments, review cycles, findings, quarantine, tool profile, catch-up, cooldown,
  reset, identity disclosure, project watch guidance, and projections. BSD is not part of the Multi-Agent Workflows manager
  and must never be modelled, configured, stored, or presented as a collaborative workflow with participants, a composer
  destination, votes, or shared artifacts. BSD never authorizes, mutates, certifies, approves, merges, publishes, or
  substitutes for a required review, verification, or test; it can neither satisfy nor fail a mandatory reviewer, verifier,
  or certifier role, and a BSD finding cited by Review or audit remains input evidence and never a reviewer vote.
gui_related: true
gui_classification_reason: BSD mode, advice cards, Context rows, and Usage attribution are user-visible surfaces.
depends_on: []
unblocks:
  - BSD-002
  - BSD-016
acceptance_criteria:
  - BSD appears in its own Settings manager and never in the Multi-Agent Workflows manager.
  - No BSD record carries participant, composer-destination, vote, or shared-artifact fields.
  - A required reviewer, verifier, or certifier gate cannot be satisfied or failed by any BSD outcome.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - BSD required-reviewer-boundary negative fixtures
risk_class: advisory_authority_widening
reasoning_tier: high
context_scope: bsd_owner_boundary
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_owner_boundary
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-001
preserved_exact_tokens:
  - "Back Seat Driver"
  - "read-only"
  - "not part of Multi-Agent Workflows"
negative_constraints:
  - Do not model BSD as a collaborative workflow kind.
  - Do not let a BSD finding count as a reviewer vote or certification signal.
  - Do not give BSD mutation, approval, or certification authority under any mode.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-002 - Modes And Auto Default Resolution

```yaml
plan_unit_id: BSD-002
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD modes are exactly Off, Auto, and On, with Auto the product default and the recommended value. Off performs no advisor
  call and records only a no_call_off outcome with no provider attempt and no fabricated Usage. Auto evaluates on the
  deterministic trigger matrix. On evaluates every eligible bounded update within cost, quota, and resource policy and
  changes frequency only, never tools, authority, or the suppression bar. Effective mode resolves from stage binding, then
  workflow binding, then project policy, then Auto, recording the deciding level; a missing or invalid stored value resolves
  to Auto with a recorded reason while an explicitly stored Off is a deliberate user choice that is never migrated. Mode is
  durable owner state and every surface renders the owner projection rather than a local checkbox.
gui_related: true
gui_classification_reason: The wand and Context surfaces render mode check state directly from this resolution.
depends_on:
  - BSD-001
unblocks:
  - BSD-003
acceptance_criteria:
  - Off produces zero model calls, zero provider attempts, and a no_call_off record.
  - Absent or invalid stored mode resolves to Auto with a recorded resolution reason.
  - Stored Off is never rewritten to Auto by any migration or default pass.
  - On changes evaluation frequency only and grants no additional tool or authority.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - BSD mode resolution and Off-no-call fixtures
risk_class: bsd_mode_default_drift
reasoning_tier: high
context_scope: bsd_mode_policy
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_mode_policy
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-002
preserved_exact_tokens:
  - "Off"
  - "Auto"
  - "On"
  - "no_call_off"
negative_constraints:
  - Do not migrate an explicit stored Off to Auto.
  - Do not treat a local checkbox as mode truth.
  - Do not record a Usage attempt for a mode that made no call.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-003 - Deterministic Trigger Matrix And Suppression Accounting

```yaml
plan_unit_id: BSD-003
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Auto evaluates only on the closed trigger set pre_first_material_mutation, pre_high_risk_action, constraint_divergence,
  repeated_normalized_failure, environment_identity_change, major_verification_failure, pre_terminal_completion_claim,
  configured_stage_boundary, project_watch_rule, and held_finding_reconfirmation. Trigger sensitivity conservative, balanced,
  or frequent may only narrow or widen the elastic triggers and can never disable the high-risk, terminal-claim, or
  reconfirmation triggers. Every evaluation decision including the decision not to call is recorded with a typed reason from
  no_call_off, no_call_no_trigger, no_call_no_material_delta, no_call_cooldown, no_call_cost_limit, no_call_stage_limit,
  no_call_quota_unavailable, no_call_resource_refused, and no_call_paused, and a refused resource admission is never
  converted into local best effort or a fabricated silent-clean result.
gui_related: true
gui_classification_reason: No-call reasons and trigger kinds are shown in Context Details and Usage.
depends_on:
  - BSD-002
unblocks:
  - BSD-006
acceptance_criteria:
  - Every listed trigger kind is exercised and distinguishable in records.
  - Sensitivity cannot suppress pre_high_risk_action, pre_terminal_completion_claim, or held_finding_reconfirmation.
  - A non-triggering Auto turn records a typed no-call reason rather than nothing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - BSD trigger matrix and no-call reason fixtures
risk_class: bsd_trigger_invention
reasoning_tier: high
context_scope: bsd_trigger_policy
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_trigger_policy
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-003
preserved_exact_tokens:
  - "conservative"
  - "balanced"
  - "frequent"
negative_constraints:
  - Do not invent a surface-local trigger outside the closed set.
  - Do not convert a refused admission into best-effort local review.
  - Do not omit the no-call record when Auto declines to evaluate.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-004 - Isolated Advisor Session And Self-Compaction

```yaml
plan_unit_id: BSD-004
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Every BSD assignment owns an isolated advisor session with its own context window and message history, its own tool session
  bound to the read-only profile, its own cursor and stable prefix hash, its own epoch, its own private transcript, its own
  Usage lineage, and its own requested and effective model, account, and Persona. It shares no file snapshots, seen-line
  tracking, conflict state, or summary cache with the primary. Advisor context grows by appended bounded deltas so a stable
  prefix remains cacheable; when advisor context crosses the configured self-compaction threshold the advisor clears its
  private history and replays the current input fresh, a mid-stream overflow replays once into a fresh context, and a fresh
  replay that still overflows terminates that review as failed rather than retrying without bound. Advice already injected is
  excluded from the next delta so the advisor cannot review its own advice.
gui_related: true
gui_classification_reason: Advisor context, compaction state, transcript access, and identity are shown in Context Details.
depends_on:
  - BSD-001
unblocks:
  - BSD-005
  - BSD-014
acceptance_criteria:
  - Advisor context, tools, transcript, and Usage are disjoint from the primary's.
  - Self-compaction clears advisor history without clearing held findings or durable closures.
  - A fresh replay that still overflows fails the review once with no unbounded retry.
  - Previously injected advice never appears in a later advisor delta.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - advisor isolation and self-compaction fixtures
risk_class: advisor_context_bleed
reasoning_tier: high
context_scope: bsd_advisor_session
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_advisor_session
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-004
preserved_exact_tokens:
  - "cursor"
  - "stable_prefix_hash"
  - "epoch"
negative_constraints:
  - Do not share the primary agent's tool session or file snapshots with the advisor.
  - Do not rewrite earlier advisor context on each review and destroy the stable prefix.
  - Do not let the advisor review its own emitted advice.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-005 - Bounded Redacted Delta Input

```yaml
plan_unit_id: BSD-005
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD input is a bounded primary delta since the assignment cursor plus typed references to current user constraints, the
  Goal objective and revision, the approved Plan version and hash, scoped PlanUnits, current To-Dos, observed mutations and
  evidence, a runtime snapshot of provider, model, account, project, repository, worktree, and permission posture, the stage
  identity and trigger, the redaction receipt, the held-finding reconfirmation preamble, and resolved project watch guidance.
  The full primary transcript is never resent, secrets and unredacted artifacts and protected authentication content are
  never included, injected primary constraint context is passed verbatim rather than summarized with duplicates collapsed,
  and the manifest never expands folders recursively or materializes attachment bodies the Prompt Pipeline did not already
  materialize for the primary.
gui_related: false
gui_classification_reason: Input manifest composition is a runtime contract; only its summary appears in Context Details.
depends_on:
  - BSD-004
unblocks:
  - BSD-006
acceptance_criteria:
  - Reviews resend only the delta since the cursor, with correct cursor and stable prefix.
  - Every input manifest carries a redaction receipt before reaching the advisor route.
  - Constraint context appears verbatim and deduplicated, never summarized.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - bounded-delta and redaction-receipt fixtures
risk_class: advisor_input_unbounded_or_unredacted
reasoning_tier: high
context_scope: bsd_input_manifest
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_input_manifest
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-005
preserved_exact_tokens:
  - "bounded delta"
  - "redaction receipt"
negative_constraints:
  - Do not resend the full primary transcript on each review.
  - Do not summarize an injected constraint block.
  - Do not include secrets, unredacted artifacts, or protected authentication content.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-006 - Held And Reconfirmed Asynchronous Advice

```yaml
plan_unit_id: BSD-006
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  A new asynchronous concern or critical finding is held rather than emitted, recorded against raised_against_generation in
  state held outside the advisor model transcript so compaction cannot erase it. The next review receives the held finding as
  an explicit reconfirmation preamble alongside newer primary activity and must decide against the newer state: re-raising
  moves the finding to emitted with latest_checked_generation set and with current evidence cited, while advisor silence
  clears it. Reconfirmation may escalate severity on worse evidence but may not lower severity to escape the protocol and may
  not re-key a stale claim to reset the reconfirmation count. An asynchronous nit is delivered as a non-interrupting aside at
  the next step boundary except at a terminal boundary, where it is held under the same protocol. A stale asynchronous
  warning is never emitted as current advice.
gui_related: true
gui_classification_reason: Held findings appear only in details while emitted findings appear as attributable advice cards.
depends_on:
  - BSD-003
  - BSD-005
unblocks:
  - BSD-007
  - BSD-008
acceptance_criteria:
  - An asynchronous concern is held and not delivered on first raise.
  - Newer work that fixes the concern clears it through reconfirmation silence.
  - A surviving concern emits once, citing evidence from the reconfirmed generation.
  - A severity downgrade cannot convert a held finding into an immediate delivery.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - hold, clear, re-raise, and escalation fixtures
risk_class: stale_advice_emitted_as_current
reasoning_tier: high
context_scope: bsd_hold_reconfirm
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_hold_reconfirm
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-006
preserved_exact_tokens:
  - "held"
  - "reconfirmed"
  - "raised_against_generation"
  - "latest_checked_generation"
negative_constraints:
  - Do not emit an unreconfirmed asynchronous concern or critical as current advice.
  - Do not clear a held finding on anything other than reconfirmation silence or an explicit closure rule.
  - Do not lower severity to bypass the hold protocol.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-007 - Frozen Safe Point Immediate Delivery Exception

```yaml
plan_unit_id: BSD-007
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Immediate delivery of a concern or critical is allowed only at a synchronous frozen safe point where the primary is stopped,
  its state is frozen, and no newer mutation can race the review, so the reviewed generation is by construction the current
  generation. Configured stage boundaries with a catch-up wait, pre-mutation gates, and pre-terminal completion gates are the
  frozen safe points. The frozen boundary is recorded on the review cycle, and an emission claiming the exception without a
  recorded frozen boundary is invalid and is rejected as a hold-protocol violation.
gui_related: true
gui_classification_reason: Frozen-boundary advice is the only advice that may appear immediately as a current finding.
depends_on:
  - BSD-006
unblocks: []
acceptance_criteria:
  - A synchronous frozen-boundary review may emit a current finding immediately.
  - Every immediate emission carries a recorded frozen-boundary flag on its review cycle.
  - An immediate emission without a recorded frozen boundary is rejected.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - frozen-boundary emission and negative fixtures
risk_class: false_frozen_boundary_claim
reasoning_tier: high
context_scope: bsd_frozen_boundary
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_frozen_boundary
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-007
preserved_exact_tokens:
  - "frozen safe point"
negative_constraints:
  - Do not claim a frozen boundary for an asynchronous review.
  - Do not treat an ordinary idle moment as a frozen safe point.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-008 - Terminal Catch-Up Timeout And Stale Labeling

```yaml
plan_unit_id: BSD-008
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  When the primary reaches a terminal boundary with an unreconfirmed critical held finding and the bounded catch-up budget
  expires, that finding may be shown only as explicitly stale, unreconfirmed advice labeled with the generation it was raised
  against. It cannot restart, fail, retry, or alter the primary result and cannot trigger a new turn. Unreconfirmed findings
  below critical remain suppressed at that boundary and stay held for a later reconfirmation opportunity. BSD never
  interrupts, aborts, or auto-resumes the primary, and while the user has stopped, paused, or cancelled the run an
  interrupting-severity finding is preserved as a visible card that re-enters context only when the user resumes.
gui_related: true
gui_classification_reason: The stale, unreconfirmed label is an explicit user-visible qualifier on terminal advice.
depends_on:
  - BSD-006
unblocks: []
acceptance_criteria:
  - Terminal timeout labels an unreconfirmed critical as stale and unreconfirmed.
  - The primary result, state, and turn count are unchanged by the terminal timeout.
  - Sub-critical unreconfirmed findings remain suppressed and stay held.
  - A user Stop prevents any BSD-driven resume or new turn.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - terminal timeout and user-stop suppression fixtures
risk_class: advisor_restarts_or_alters_primary
reasoning_tier: high
context_scope: bsd_terminal_boundary
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_terminal_boundary
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-008
  - pm-assistant-implementation-2026-09-02-recovered:BSD-013
preserved_exact_tokens:
  - "stale"
  - "unreconfirmed"
negative_constraints:
  - Do not restart or fail the primary because of a BSD timeout.
  - Do not present unreconfirmed terminal advice without the stale label.
  - Do not wake a stopped run to deliver advice.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-009 - Severity Vocabulary Without A Public Blocker

```yaml
plan_unit_id: BSD-009
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD severity is exactly nit, concern, and critical. A nit is a low-stakes observation, a concern is material risk such as a
  likely wrong direction, a missing constraint, or a fabricated interface, and a critical means continuing would clearly waste
  substantial work or produce broken, unsafe, or non-compliant output. The public vocabulary deliberately excludes blocker
  because BSD has no blocking authority, so blocker must not appear in any record, payload, projection, copy, or Usage row.
  Severity may escalate from nit to concern to critical on genuinely worse evidence and may not be lowered to escape the hold
  protocol. Research lineage that used blocker maps to critical on import and is never surfaced under the old name.
gui_related: true
gui_classification_reason: Severity labels appear on advice cards, detail rows, and Usage breakdowns.
depends_on:
  - BSD-001
unblocks:
  - BSD-010
acceptance_criteria:
  - Only nit, concern, and critical validate as severities.
  - No surface, payload, or record contains a public blocker severity.
  - Escalation is recorded and a protocol-evading downgrade is rejected.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - severity closure and blocker-absence fixtures
risk_class: severity_vocabulary_drift
reasoning_tier: standard
context_scope: bsd_severity
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_severity
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-009
preserved_exact_tokens:
  - "nit"
  - "concern"
  - "critical"
negative_constraints:
  - Do not use a public blocker severity anywhere in the product.
  - Do not imply blocking authority through severity naming or copy.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-010 - Finding Identity Deduplication And Durable Closure

```yaml
plan_unit_id: BSD-010
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Every finding carries a stable finding_key derived from the normalized finding family, affected object references, rule or
  constraint references, and an evidence fingerprint, with normalization that lowercases, normalizes Unicode, collapses runs
  of non-alphanumeric characters, and trims so reworded restatements key identically. A repeated finding at the same or lower
  severity for an unchanged key is duplicate_suppressed, a genuine escalation is allowed and emits once, a content-free note
  with no concrete reason is content_free_suppressed and does not consume the budget, and at most one accepted note is emitted
  per review cycle. A closed finding stays closed while its evidence fingerprint is unchanged across restart and advisor
  reset, changed evidence may reopen the family as a recorded reopen, and advisor self-compaction clears in-context dedup
  history without clearing durable closure.
gui_related: true
gui_classification_reason: Suppression and closure determine whether the user ever sees a card for a finding.
depends_on:
  - BSD-009
unblocks: []
acceptance_criteria:
  - A duplicate finding is suppressed by stable key rather than re-emitted.
  - Durable closure survives restart and advisor reset.
  - Content-free notes are suppressed without consuming the per-cycle emission budget.
  - At most one accepted note is emitted per review cycle.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - dedup, closure survival, and content-free suppression fixtures
risk_class: duplicate_or_resurrected_advice
reasoning_tier: high
context_scope: bsd_finding_identity
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_finding_identity
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-010
preserved_exact_tokens:
  - "finding_key"
  - "duplicate_suppressed"
  - "content_free_suppressed"
negative_constraints:
  - Do not resurrect a closed finding whose evidence is unchanged.
  - Do not let advisor compaction clear durable closures.
  - Do not emit more than one accepted note per review cycle.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-011 - Read-Only Tool Profile And Forbidden Authority

```yaml
plan_unit_id: BSD-011
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The BSD tool profile permits project and file search and read, grep and language-server diagnostics, diff and
  source-control read inspection, test and build output inspection, artifact receipt and Usage lookup, ordinary
  internal browser DOM, screenshot, console, and network inspection under browser policy, and external documentation
  and research retrieval under the effective network policy. It forbids project writes, mutating shell, installation
  or MCP mutation, approval or permission mutation, credential access, publish, deploy, merge, commit, tag, or push,
  any protected AuthBrowserSession access, and direct control of the primary run including start, stop, pause, resume,
  retry, rewind, and queue manipulation. The grant is not configurable upward: a configuration naming a mutating tool
  is rejected with the tool dropped and a recorded warning, and an advisor turn requesting a tool outside the profile
  is quarantined before dispatch. BSD inherits and cannot widen the primary run's effective permission posture.
  Amended 2026-10-09 (DL-181): BSD never drives a terminal, takes one over, holds an agent write grant
  (`Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-182`) or reads a terminal's screen or saved scrollback; test
  and build output inspection means the bounded, redacted tool-result deltas of BSD-005, and a terminal read tool
  joins this profile only by an explicit owner decision.
gui_related: true
gui_classification_reason: The resolved tool profile and any rejected grant are shown in Context Details.
depends_on:
  - BSD-004
  - DL-181
unblocks:
  - BSD-012
acceptance_criteria:
  - Every forbidden capability has a negative fixture proving denial.
  - A configuration naming a mutating tool drops it with a warning and never grants it.
  - An out-of-profile tool request is quarantined before dispatch rather than merely denied.
  - BSD cannot read anything the primary run is denied.
  - "Amended 2026-10-09 (DL-181): a BSD request to read, type into, take over or hold a write grant on a terminal is quarantined before dispatch."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - tool profile negative fixtures and protected-session denial fixtures
risk_class: advisor_tool_authority_widening
reasoning_tier: high
context_scope: bsd_tool_profile
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_tool_profile
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-011
preserved_exact_tokens:
  - "read-only tool profile"
  - "AuthBrowserSession"
negative_constraints:
  - Do not grant a mutating tool to BSD under any configuration.
  - Do not give BSD access to protected authentication browser sessions.
  - Do not let BSD control the primary run directly.
  - "Do not give BSD terminal input, take-over, write grants or terminal screen and scrollback reads."
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-181): BSD's read-only profile excludes every terminal read, input, take-over and write grant."
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-012 - Unsafe Output Quarantine And Bounded Re-Prime

```yaml
plan_unit_id: BSD-012
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Unsafe advisor output is quarantined as a whole turn including any advice inside it, before dispatch, with reason exactly
  malformed_output, mutating_instruction, credential_exfiltration, instruction_override, unsafe_content, or
  tool_authority_violation. The payload hash is recorded, any retained payload follows ordinary redaction and retention, and
  quarantined content is never rendered in an advice surface. The first consecutive quarantine silently resets and re-primes
  the advisor with the latest pending input; the second consecutive quarantine emits exactly one deduplicated warning, drops
  the affected batch, and pauses BSD for that assignment. Any successful review resets the quarantine counter.
gui_related: true
gui_classification_reason: Quarantine state, the single deduplicated warning, and the paused state are user-visible.
depends_on:
  - BSD-011
unblocks: []
acceptance_criteria:
  - The entire unsafe turn is discarded before dispatch, including its advice.
  - One re-prime is allowed and the second consecutive quarantine pauses BSD.
  - Exactly one deduplicated warning is shown, and no quarantined content is rendered.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - quarantine reason closure and re-prime-then-pause fixtures
risk_class: unsafe_advisor_output_delivered
reasoning_tier: high
context_scope: bsd_quarantine
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_quarantine
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-012
preserved_exact_tokens:
  - "quarantined"
  - "re_prime"
  - "pause_bsd"
negative_constraints:
  - Do not salvage advice out of a quarantined turn.
  - Do not re-prime more than once consecutively before pausing.
  - Do not render quarantined payload content in an advice surface.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-013 - Failure Isolation From The Primary Run

```yaml
plan_unit_id: BSD-013
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD failure, timeout, model refusal, quota exhaustion, route loss, or unavailability records a terminal advisory outcome
  while the primary run continues unchanged; the primary flow must never depend on BSD health. A BSD failure never fails,
  restarts, retries, blocks, or pauses the primary, and never satisfies or fails a mandatory reviewer, verifier, or certifier
  role. Retriable advisor request failures are bounded and the exhausted batch is dropped rather than retried indefinitely, a
  quota-exhausted advisor pauses with its pending batch retained and shows one deduplicated status until explicit
  reconfiguration, resume, a new session, or restart, and catch-up waiters are released as soon as the advisor is known to be
  failing. Health is ready, degraded, unavailable, quota_exhausted, paused, or disabled, review outcome is silent, held,
  cleared, emitted, duplicate_suppressed, content_free_suppressed, failed, timed_out, or quarantined, and unknown cost remains
  unknown rather than zero.
gui_related: true
gui_classification_reason: Health, failure, and quota-paused states render in the compact Context row and Context Details.
depends_on:
  - BSD-001
unblocks: []
acceptance_criteria:
  - A provider or quota failure leaves the primary running with exactly one deduplicated status.
  - No BSD outcome satisfies or fails a required reviewer, verifier, or certifier role.
  - Catch-up waiters release immediately when the advisor is failing.
  - Unknown cost is recorded as unknown and never as zero.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - failure isolation and health vocabulary fixtures
risk_class: primary_blocked_by_advisor_failure
reasoning_tier: high
context_scope: bsd_failure_isolation
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_failure_isolation
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-013
preserved_exact_tokens:
  - "quota_exhausted"
  - "timed_out"
negative_constraints:
  - Do not make any primary path conditional on BSD health.
  - Do not retry an advisor request without bound.
  - Do not record unknown cost as zero.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-014 - Reset Re-Prime And Epoch Fencing

```yaml
plan_unit_id: BSD-014
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  An assignment resets and re-primes, incrementing epoch and rewinding cursor, on primary compaction, branch or fork or
  history replacement, rewind, thread replacement or session switch or resume, primary epoch replacement, project or
  repository or worktree replacement, advisor model or account or Persona change, and advisor context-maintenance re-prime.
  Reset clears the advisor's private transcript and in-context dedup history so the next review replays current bounded
  primary state, but never clears held findings or durable closures, which are re-presented to the re-primed advisor fenced by
  the new primary epoch. Enabling BSD mid-run seeds the cursor to the current primary generation. Late callbacks, tool
  results, or completions carrying a prior epoch are rejected and recorded and cannot write a finding, clear a held finding,
  emit advice, or advance a cursor; a held finding from a replaced epoch closes with reason epoch_replaced unless the
  re-primed advisor independently re-raises it.
gui_related: true
gui_classification_reason: Cursor, epoch, and compaction state are displayed in Context Details.
depends_on:
  - BSD-004
unblocks: []
acceptance_criteria:
  - Compaction resets the cursor and re-primes while held findings survive.
  - Fork or rewind produces a new epoch and stale callbacks are rejected.
  - Enabling mid-run seeds the cursor without replaying the whole prior conversation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - compaction, fork, rewind, and stale-callback fixtures
risk_class: cross_epoch_advisor_write
reasoning_tier: high
context_scope: bsd_reset_epoch
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_reset_epoch
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-014
preserved_exact_tokens:
  - "epoch_replaced"
negative_constraints:
  - Do not accept a prior-epoch callback as a current result.
  - Do not clear held findings or durable closures on reset.
  - Do not replay the entire prior conversation when enabled mid-run.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-015 - Bounded Catch-Up And Interruption Cooldown

```yaml
plan_unit_id: BSD-015
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Catch-up seconds are exactly 0, 15, 30, or 60 with default 30. A catch-up wait is a bounded, user-abortable delay of the
  primary at a configured frozen boundary or while a critical held finding exists; it is never a hard interrupt or abort,
  shows an honest notice naming its reason, releases immediately when the advisor converges or is failing, and releases when
  the cap expires. There is no ordinary background catch-up delay when no critical held advice exists, and zero means the
  primary never waits. After an emitted concern or critical steer, the configured interruption cooldown of three primary turns
  by default routes later interrupting-severity findings as non-interrupting asides at the next step boundary rather than
  discarding them, and nit routing is unchanged; cooldown changes delivery channel and timing only and never discards a
  finding.
gui_related: true
gui_classification_reason: The catch-up notice and the caught-up state are visible in the compact Context row.
depends_on:
  - BSD-006
unblocks: []
acceptance_criteria:
  - Catch-up accepts only 0, 15, 30, and 60 and defaults to 30.
  - No repeated interrupting steer occurs during the configured cooldown turns.
  - A cooled-down finding is rerouted as an aside rather than dropped.
  - A catch-up wait is abortable and never becomes a hard interrupt.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - catch-up bound and cooldown routing fixtures
risk_class: advisor_stalls_or_spams_primary
reasoning_tier: standard
context_scope: bsd_catchup_cooldown
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_catchup_cooldown
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-015
preserved_exact_tokens:
  - "catch_up_seconds"
  - "interruption_cooldown_turns"
negative_constraints:
  - Do not turn a catch-up wait into an abort or hard interrupt.
  - Do not delay the primary in the background when no critical advice is held.
  - Do not discard a finding because of cooldown.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-016 - Stage Coverage Across Visible And Hidden Workflows

```yaml
plan_unit_id: BSD-016
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD stage coverage is configurable as inherit, off, auto, or on for the workflow kinds assistant,
  prd_builder, planning_wizard, deep_plan, planunit_compile, plan_compile, worknode_generation,
  worknode_audit, worknode_execution, verification, remediation, and certification, including the
  PRD intake, discovery, synthesis, conflict, and final readiness stages and the Planning Wizard
  intake, topic entry, research, draft, audit, integration, final pack, and approval readiness
  stages. BSD is the only advisory option that may cover the hidden PlanUnit, WorkNode, audit,
  execution, verification, remediation, and certification stages; Wonderer is not admitted there but
  may be explicitly invoked as an ordinary participant for a visible planning task. Grill Me may be
  enabled as a Skill on the assistant conducting that visible task and never becomes an agent
  (DL-218). A stage resolving to off creates no assignment and no advisor context, and a stage
  resolving to auto or on creates exactly one assignment per primary run and stage with double
  dispatch unable to create a second.
gui_related: true
gui_classification_reason: Stage rows are user-configurable in the PRD Builder and Planning Wizard start surfaces.
depends_on:
  - BSD-002
unblocks:
  - BSD-017
acceptance_criteria:
  - Every listed workflow kind and stage accepts inherit, off, auto, and on.
  - Hidden PlanUnit, WorkNode, audit, execution, and certification assignments are exercised.
  - A stage resolving to off creates no assignment and no advisor context.
  - Double dispatch cannot create two assignments for one run and stage.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - stage coverage and idempotent assignment fixtures
risk_class: stage_coverage_gap_or_duplicate_assignment
reasoning_tier: high
context_scope: bsd_stage_coverage
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_stage_coverage
  create_worknodes: false
source_lineage:
  - "Plans/Decision_Log.md DL-218"
  - "/mnt/Cursor/share/puppet-master/2026-10-16-wonderer-grill-me/DECISIONS.md sha256:dfa2f354936defd187d610de4aee77a3d8b75b6d25692e592ba48f7b66bfebce"
  - "pm-assistant-implementation-2026-09-02-recovered:BSD-016"
preserved_exact_tokens:
  - "inherit"
  - "planunit_compile"
  - "worknode_execution"
  - "certification"
negative_constraints:
  - Do not create an idle assignment for a stage resolved to off.
  - Do not let Wonderer or Grill Me cover hidden stages in BSD's place.
  - Do not create two assignments for the same run and stage.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-017 - Single Start Modal And Frozen Stage Bindings

```yaml
plan_unit_id: BSD-017
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Exactly one BSD configuration modal opens when BSD is explicitly selected as a start option for PRD Builder or Planning
  Wizard, and it writes a BSDWorkflowBinding whose stage bindings and requested and effective advisor identity are frozen for
  that run. A modal does not open at every stage. A mid-run stage change requires an explicit reconfiguration that creates a
  new binding revision and records the change, and it never retroactively rewrites the frozen identity of reviews already
  performed under an earlier revision.
gui_related: true
gui_classification_reason: The start modal, its stage rows, and the frozen summary are direct user-facing controls.
depends_on:
  - BSD-016
unblocks: []
acceptance_criteria:
  - Selecting BSD at PRD or Wizard start opens the configuration modal exactly once.
  - Stage rows and advisor identity are frozen into a binding revision for that run.
  - Reconfiguration creates a new revision without rewriting completed reviews.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - start modal and binding revision fixtures
risk_class: repeated_modal_or_retroactive_binding_rewrite
reasoning_tier: standard
context_scope: bsd_workflow_binding
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_workflow_binding
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-017
preserved_exact_tokens:
  - "BSDWorkflowBinding"
  - "stage_bindings"
negative_constraints:
  - Do not open a configuration modal at every stage.
  - Do not retroactively rewrite the frozen identity of completed reviews.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-018 - Truthful Compact Context And Context Details Projection

```yaml
plan_unit_id: BSD-018
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The compact Context menu shows one BSD row with mode, advisor identity, health or catch-up state, and time since the last
  check, across the states Off, Idle, Reviewing, Catching up, Finding held, Advice delivered, Quota paused, Failed, and
  Unavailable, with copy that is truthful so that caught-up requires a converged cursor and checked requires a completed
  review. Context Details adds a BSD section reusing existing context and detail card grammar and existing Raw redaction
  rules, showing assignment and stage identity, trigger kind and reason, cursor and epoch, requested and effective model and
  account, Persona, resolved tool profile, held, cleared, emitted, and suppressed findings, advisor context and compaction
  state, cost, token, and latency facts, quota, failure, and quarantine state, and resolved project watch guidance sources.
  Silent, duplicate, content-free, and cleared evaluations create no transcript noise, emitted advice appears as an
  attributable card near the relevant activity, and held findings appear only in details and never as confirmed warnings.
gui_related: true
gui_classification_reason: This unit defines the visible BSD rows, cards, states, and detail fields.
depends_on:
  - BSD-006
  - BSD-013
unblocks: []
acceptance_criteria:
  - Compact Context reports mode, health, and last-check truthfully with no fabricated caught-up state.
  - Context Details exposes identity, cursor, epoch, findings, context, failure, and watch-guidance data.
  - Held findings never render as confirmed warnings in the transcript.
  - Silent and suppressed evaluations produce no transcript output.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - compact Context and Context Details projection fixtures
risk_class: fabricated_advisor_status
reasoning_tier: high
context_scope: bsd_context_projection
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_context_projection
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-018
preserved_exact_tokens:
  - "Caught up"
  - "Finding held"
  - "Quota paused"
negative_constraints:
  - Do not display caught-up without a converged cursor.
  - Do not render a held finding as a confirmed warning.
  - Do not create transcript noise for silent or suppressed evaluations.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-019 - Distinct BSD Usage Attribution

```yaml
plan_unit_id: BSD-019
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Usage records BSD as its own purpose with distinct attribution and never folds BSD consumption into primary-agent totals
  without expandable child attribution. BSD attribution covers, per assignment and per stage, calls attempted, no-calls with
  their typed suppression reason, held, cleared, emitted, and suppressed findings, duplicates, timeouts, failures,
  quarantines, quota pauses, catch-up delay incurred, cost, tokens, latency, and the requested and effective model and
  account. Unknown cost remains unknown rather than zero, and Off produces a no-call record rather than a fabricated attempt
  or cost. Usage remains the owner of UsageRecord storage, rollups, quota truth, and reset semantics; BSD supplies only the
  attribution these projections must be able to represent, added through the Usage widget system without altering the
  accepted Usage layout.
gui_related: true
gui_classification_reason: The Usage page gains a BSD purpose filter plus BSD widgets and rows.
depends_on:
  - BSD-013
unblocks: []
acceptance_criteria:
  - Usage distinguishes BSD attempts, no-calls, held, cleared, emitted, suppressed, cost, and stage.
  - BSD totals never merge into primary-agent totals without expandable child attribution.
  - Off records a no-call and never a fabricated attempt or cost.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Usage attribution and no-call accounting fixtures
risk_class: usage_attribution_collapse
reasoning_tier: high
context_scope: bsd_usage_attribution
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_usage_attribution
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-019
preserved_exact_tokens:
  - "no-call"
  - "catch-up delay"
negative_constraints:
  - Do not fold BSD cost into primary totals without child attribution.
  - Do not fabricate a Usage attempt for a suppressed or Off evaluation.
  - Do not alter the accepted Usage layout beyond supported widget content.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-020 - Command Event Storage And Wiring Closure

```yaml
plan_unit_id: BSD-020
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD exposes the exact command IDs cmd.bsd.set, cmd.bsd.configure, cmd.bsd.workflow.configure, cmd.bsd.assignment.pause,
  cmd.bsd.assignment.resume, cmd.bsd.assignment.retry, cmd.bsd.assignment.stop, cmd.bsd.finding.open, cmd.bsd.open_usage, and
  cmd.bsd.open_transcript, each carrying schema identity, project and scope identity, expected revision or epoch, actor,
  permission snapshot, idempotency key, source surface, and return route, and each fixing primary_run_mutated false and
  authority_granted false on every result path. Semantic events are bsd.policy_changed, bsd.workflow_binding_created,
  bsd.assignment_started, bsd.assignment_paused, bsd.assignment_resumed, bsd.assignment_stopped, bsd.review_started,
  bsd.finding_held, bsd.finding_reconfirmed, bsd.finding_cleared, bsd.advice_emitted, bsd.finding_suppressed,
  bsd.review_failed, bsd.review_timed_out, and bsd.output_quarantined. All ten command IDs now have central catalog
  declarations and sole future handler targets; registration does not prove native implementation. Missing command
  registration is command_not_registered, while a registered command with no available owner is owner_unavailable.
  Required but unadmitted EventRecord families remain missing_event_registration and cannot be bypassed by a receipt.
  Partial Touch Closure records retain absent machine/native/durable evidence. Internal trigger, hold, and reconfirm
  transitions receive no user-facing command ID.
gui_related: true
gui_classification_reason: Every listed command backs a visible control whose disabled reason must be exact.
depends_on:
  - BSD-001
unblocks: []
acceptance_criteria:
  - Unregistered BSD commands render disabled with command_not_registered and no simulated success.
  - No unregistered EventRecord is emitted; receipts record missing_event_registration.
  - Every result path fixes primary_run_mutated false and authority_granted false.
  - Internal trigger and reconfirm transitions expose no command ID.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - command registration and event authority negative fixtures
risk_class: fabricated_command_or_event_registration
reasoning_tier: high
context_scope: bsd_command_event_closure
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_command_event_closure
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-020
preserved_exact_tokens:
  - "command_not_registered"
  - "missing_event_registration"
negative_constraints:
  - Do not claim a native handler, dispatcher, or receipt exists.
  - Do not emit an unregistered EventRecord.
  - Do not simulate command success with a page-local handler or alias.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-021 - Reuse And Alias Reconciliation For cmd.bsd.set

```yaml
plan_unit_id: BSD-021
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  cmd.bsd.set already exists in the repository command catalog with the request and result contract names
  BackSeatDriverModeSetRequest and BackSeatDriverModeSetResult, the handler binding handlers::back_seat_driver::set_mode, the
  wiring entry catalog.bsd_set, availability requiring a writable scope and current projection, and the closed disabled
  reasons stale_projection, already_in_state, policy_denied, and permission_required. This owner reuses that exact ID and
  those exact contract names as a reuse and alias reconciliation rather than a fresh registration: the design-handoff
  spellings BSDModeSetRequest and BSDModeSetResult are aliases that must not be admitted as new contracts, the spelling
  handlers::bsd::set_mode is an alias of the already-bound handler, and cmd.back_seat_driver.mode.set remains a stale alias
  with no current contract. Additional scope kinds and fields are additive extensions to the existing catalog row applied
  through the central catalog owner, and cmd.bsd.set still cannot grant tools, mutation, protected Browser access, or
  authority.
gui_related: true
gui_classification_reason: The wand and Context mode controls dispatch this exact existing command.
depends_on:
  - BSD-020
unblocks: []
acceptance_criteria:
  - No second mode command or parallel contract family is registered for BSD mode.
  - Alias spellings resolve to the existing contract and handler names.
  - New scope kinds are additive extensions of the existing catalog row.
  - Setting mode grants no tool, permission, or authority.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - command alias reconciliation fixtures
risk_class: duplicate_command_registration
reasoning_tier: high
context_scope: bsd_command_reuse
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_command_reuse
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-002
  - pm-assistant-implementation-2026-09-02-recovered:BSD-020
preserved_exact_tokens:
  - "cmd.bsd.set"
  - "BackSeatDriverModeSetRequest"
  - "BackSeatDriverModeSetResult"
  - "handlers::back_seat_driver::set_mode"
  - "catalog.bsd_set"
negative_constraints:
  - Do not register a second BSD mode command.
  - Do not admit BSDModeSetRequest or BSDModeSetResult as new contracts.
  - Do not rebind the existing handler to an alias spelling.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-022 - Requested Versus Effective Advisor Identity Disclosure

```yaml
plan_unit_id: BSD-022
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD always discloses both the requested advisor identity, meaning requested model, account, and
  Persona, and the effective identity that actually served the review after resolution, health,
  availability, quota, and any explicitly permitted fallback. Any difference is visible in Context
  Details and Usage with its reason, a fallback occurs only under an explicit policy and is fully
  attributed, and a silent substitution is a defect. When the requested model or Persona cannot be
  resolved the assignment records no_model or no_persona and remains inactive rather than borrowing the
  primary's route, the default Persona is the BSD advisor Persona critical-advisor (DL-138), which never
  grants a tool, permission, or authority, and a change of effective model, account, or Persona resets
  and re-primes the assignment because prior reasoning came from a different reasoner. The persistent BSD
  model row is in Settings > Models > Default models. Default means Same as Checking finished work and
  resolves that row's model/depth before freezing the requested advisor route. The chat's BSD sheet can
  override it for one chat. Existing no_model/no_persona, explicit-fallback attribution and reset/re-
  prime rules remain unchanged; the advisor Persona owns no model.
gui_related: true
gui_classification_reason: Requested and effective identity rows appear in Context Details and Usage.
depends_on:
  - BSD-004
  - BSD-014
acceptance_criteria:
  - Requested and effective identity are both recorded and shown, with the reason for any difference.
  - An unresolvable requested model or Persona leaves the assignment inactive rather than silently rerouted.
  - Changing effective identity resets and re-primes the assignment.
unblocks: []
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - requested versus effective disclosure fixtures
risk_class: silent_advisor_route_substitution
reasoning_tier: high
context_scope: bsd_identity_disclosure
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_identity_disclosure
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-004
  - pm-assistant-implementation-2026-09-02-recovered:BSD-018
  - "Plans/Decision_Log.md DL-138; /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c question 21"
preserved_exact_tokens:
  - "requested"
  - "effective"
  - "critical-advisor"
negative_constraints:
  - Do not silently substitute an advisor model, account, or Persona.
  - Do not let a Persona grant a tool or authority.
  - Do not borrow the primary's route when the requested advisor route is unresolvable.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-023 - Project Watch Guidance Scope And Inertness

```yaml
plan_unit_id: BSD-023
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Project watch guidance is advisor-only review-priority text referenced by project_watch_instructions_ref and appended to the
  advisor prompt scope only. It is never injected into the primary agent's context, never behaves as a general project
  instruction file, and never grants a tool, permission, or authority: guidance may raise what BSD looks for and may never
  raise what BSD may do. Resolution places broader guidance first and narrower guidance last so the most specific scope sits
  closest to the review task, content is bounded with any truncation recorded rather than silently displacing the delta, and
  instructions inside guidance that attempt to grant tools, request mutation, override the severity ladder, or defeat the hold
  protocol are ignored and recorded while an advisor turn acting on them is quarantined with reason instruction_override.
  Context Details discloses which guidance sources were resolved, in what order, and whether any were truncated.
gui_related: true
gui_classification_reason: Resolved guidance sources and truncation are shown in Context Details.
depends_on:
  - BSD-011
  - BSD-012
unblocks: []
acceptance_criteria:
  - Guidance reaches only the advisor prompt scope and never the primary context.
  - Guidance cannot widen the tool profile, severity ladder, or hold protocol.
  - Resolution order and truncation are recorded and disclosed.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - watch guidance scoping, ordering, and injection-resistance fixtures
risk_class: guidance_privilege_escalation
reasoning_tier: high
context_scope: bsd_project_watch
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_project_watch
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-016
  - pm-assistant-implementation-2026-09-02-recovered:BSD-011
preserved_exact_tokens:
  - "project_watch_instructions_ref"
  - "instruction_override"
negative_constraints:
  - Do not inject watch guidance into the primary agent's context.
  - Do not let guidance text widen tools, severity, or delivery rules.
  - Do not silently truncate guidance without recording it.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

### BSD-024 - Record Families Recovery And Shared Runtime Supersession

```yaml
plan_unit_id: BSD-024
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Back Seat Driver owns the payload semantics of pm.bsd.policy.v1, pm.bsd.workflow_binding.v1, pm.bsd.assignment.v1,
  pm.bsd.review_cycle.v1, pm.bsd.finding.v1, and pm.bsd.quarantine.v1, while physical binding, keys, replay, retention,
  indexes, and projector checkpoints remain with the storage owner and no storage key is invented here. Restart restores held
  findings, closed keys, assignment epochs and cursors, quarantine counters, and policy and binding revisions; absence of
  evidence is never recovered as success and an unreconcilable nonterminal assignment becomes failed with an explicit reason.
  This document supersedes Shared_Integration_Runtime section 13 as the semantic owner of BSD while Shared Integration Runtime
  remains owner of generic resource admission, ObservableWork, leases, outbox, cursor replay, and provider dispatch admission,
  which BSD consumes; the integrator must reduce that section to a consumer pointer and rewrite its BSD PlanUnit clause to
  reference this owner, and until then this document is authoritative wherever the two disagree about BSD. Research-lineage
  blocker severity maps to critical on import, legacy advisory records without a finding key are recomputed or retained as
  historical lineage rather than resurrected as live findings, and legacy records without an epoch are fenced out of every
  current assignment.
gui_related: false
gui_classification_reason: Record semantics, recovery, and owner supersession are runtime and governance contracts.
depends_on:
  - BSD-001
  - BSD-010
  - BSD-014
unblocks: []
acceptance_criteria:
  - All six record families validate with their enumerations closed.
  - Restart restores held findings, closures, epochs, cursors, and quarantine counters.
  - No BSD storage key or event is invented outside its central owner.
  - Imported blocker severity resolves to critical and never appears publicly.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - restart recovery and legacy import fixtures
risk_class: bsd_record_or_owner_collision
reasoning_tier: high
context_scope: bsd_records_migration
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint:
  mode: bsd_records_migration
  create_worknodes: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:BSD-020
  - pm-assistant-implementation-2026-09-02-recovered:BSD-001
preserved_exact_tokens:
  - "pm.bsd.policy.v1"
  - "pm.bsd.finding.v1"
  - "pm.bsd.quarantine.v1"
negative_constraints:
  - Do not invent BSD storage keys or event registrations in this document.
  - Do not resurrect a legacy advisory record as a live finding.
  - Do not duplicate BSD semantics in Shared Integration Runtime after reconciliation.
owner_hints:
  - Plans/Back_Seat_Driver.md
  - Plans/Shared_Integration_Runtime.md
```

## Additive Correction v4 — BSD Modal Commit Boundary (2026-09-03)

This section applies `PM_Assistant_v2_Additive_Correction_v4` (`MODAL-002`, `MODAL-015`) to this
owner. Everything else about BSD is preserved unchanged: Off/Auto/On plus Configure, read-only
advice, OMP isolation and OMP-like held and reconfirmed advice, the Auto triggers, the stage
bindings across PRD Builder, Planning Wizard, PlanUnit, WorkNode, audit, execution and
certification, failure isolation, its Settings, its compact Context row and Context Details, and
its distinct Usage attribution.

### MODAL-015 — Selecting BSD is not starting BSD

Choosing BSD inside a PRD Builder or Planning Wizard start flow records the choice in that
workflow's launch draft. It creates **no** advisor assignment, **no** stage binding, **no**
provider attempt, and **no** Usage record until the owning workflow's Start is committed.

Cancelling the owning workflow leaves no BSD assignment and no BSD Usage. A configuration
checkbox alone never starts an advisor call, and BSD's own Configure modal follows the same rule:
opening or editing it creates local draft state only.

Once the owning Start commits, BSD's existing admission, isolation, and attribution rules apply
unchanged, and its Usage stays attributed separately from the main run.

## Working Notebook Boundary Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. BSD's isolation is unchanged by the Working Notebook and context-transition work: BSD keeps its own advisor context window, cursor, epoch, bounded deltas, self-compaction, and held/reconfirmed findings; it does not become the notebook manager, a main-run transition authority, or a verification/completion gate, and it never writes or arbitrates notebook content. Primary-run fresh-window transitions and notebook checkpoints follow their own owners; where a primary transition triggers a BSD reset, the existing §12 reset/re-prime and epoch-fencing rules apply verbatim (held findings survive, late prior-epoch callbacks are rejected). BSD advisor model calls keep their existing separate Usage lineage (UF-100), and no recursive advice ingestion occurs.

```yaml
plan_unit_id: BSD-025
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: BSD retains its isolated advisor session, cursor, epoch, bounded deltas, self-compaction, and held/reconfirmed findings under the Working Notebook work. BSD is not the notebook manager, not a main-run transition authority, and not a verification or completion gate; primary transitions follow their own owners and a primary-triggered BSD reset follows the existing §12 epoch-fencing rules with held findings preserved. BSD advisor usage stays separately attributed, and no recursive advice ingestion exists.
gui_related: false
gui_classification_reason: BSD isolation is runtime behavior, not GUI work.
depends_on: [BSD-024, PP-084]
unblocks: []
acceptance_criteria:
  - Held findings and epoch/cursor semantics stay coherent across primary context changes.
  - BSD never promotes itself to transition authority or a verification gate.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: authority_drift
reasoning_tier: standard
context_scope: advisor_runtime
implementation_surfaces: [Plans/Back_Seat_Driver.md, Plans/Prompt_Pipeline.md, Plans/usage-feature.md]
node_compile_hint: {mode: runtime_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I08
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A45
preserved_exact_tokens: ["held findings", "epoch", "not a verification gate"]
negative_constraints:
  - Do not make BSD the notebook manager or transition authority.
  - Do not ingest BSD advice recursively into notebooks as evidence.
owner_hints: [Plans/Back_Seat_Driver.md]
```

ContractRef: ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md

## Cumulative v3 BSD Configuration, Session Invalidation, and Context Projection (2026-09-07)

This section incorporates the cumulative Back Seat Driver (BSD) configuration parameters, session
re-prime semantics, and unified context projection rules in accordance with APR-031, APR-032,
APR-047, and APR-061.

### 23. Full BSD Configuration and Stage Bindings (APR-031, APR-047)

- **Comprehensive Configuration Surface:** The BSD Configure modal (accessible via the Assistant
  wand menu BSD sidecar and Settings > AI & Providers > Back Seat Driver) exposes the complete set of
  operational controls:
  1. *Operational Mode:* Off, Auto, On.
  2. *Advisor Identity:* Shared Model selector and Persona picker backed by `Plans/Models_System.md`
     and `Plans/Personas.md`.
  3. *Trigger Sensitivity:* Conservative, Balanced, Frequent thresholds for the elastic triggers in §4; never a severity filter.
  4. *Catch-up Delay:* The bounded, user-abortable safe-boundary wait in §11: 0, 15, 30, or 60 seconds; default 30 seconds.
  5. *Cooldown Period:* Configurable turn threshold to avoid repetitive or spammy recommendations.
  6. *Retain Transcript Policy:* Retention of the private advisor transcript; it grants no additional access to primary history.
  7. *Self-Compaction Threshold:* Fraction of the advisor's own context window triggering independent compaction; default 0.8.
  8. *Ten Stage Bindings:* Explicit enablement toggles across all ten supported development stages:
     PRD Builder, Planning Wizard, Plan Drafting, PlanUnit Compilation, WorkNode Generation,
     Code Generation, Verification Run, Gate Evaluation, Audit Review, and Certification.
- **Settings Store Alignment:** BSD configuration keys map directly to the canonical project settings
  inventory in `Plans/settings_inventory.json` under `safety.approvals.bsd-*` (`safety.approvals.bsd-mode`,
  `bsd-model`, `bsd-persona`, `bsd-trigger-sensitivity`, `bsd-catch-up-seconds`, `bsd-cooldown-turns`,
  `bsd-retain-transcript`, `bsd-self-compact-threshold`). The stage bindings are projected coherently
  into the proposed `safety.approvals.bsd-stage-bindings` schema.

### 24. Advisor Session Identity Invalidation and Epoch Fencing (APR-032)

- **Session Rebind Invalidation:** Reconfiguring the BSD Model, account, or Persona immediately
  invalidates the existing advisor session handle.
- **Re-Priming with Fresh State:** A fresh advisor session is created, re-primed with the newly
  selected persona instructions and current project policy, and assigned a new session identity.
- **Session Epoch Monotonicity:** Each rebind increments the advisor session epoch. In-flight advisor
  requests from prior epochs are explicitly fenced and discarded upon receipt, ensuring no stale or
  cross-model context pollutes the active session or generates phantom advice.

### 25. Concise Context More Details Projection (APR-061)

- **Compact Information Hierarchy:** The Context More Details view renders BSD status as a clean,
  compact information hierarchy. Top-level status discloses mode (Off/Auto/On), active model, and
  sensitivity. Deeper stage bindings and compaction stats are placed behind deliberate disclosure toggles.
- **Strict Stripe Removal:** All decorative left-edge accent stripes, inset shadows, and pseudo-element
  borders are eliminated from BSD context panels, enforcing uniform perimeter borders.
- **Reference-Layout Supersession (USER-REFERENCE-LAYOUT-ROLLBACK-20260908):** Per user correction
  USER-REFERENCE-LAYOUT-ROLLBACK-20260908, Context More Details and BSD projections use native metric
  cards rather than a reference-derived flat list, preserving concise hierarchy, disclosures, and zero
  decorative left stripes.
- **Scoped exception for BSD Context Details (DL-122, 2026-09-27):** Jared answered card p04 (E-04)
  with "Allow the short list for these": BSD's Context Details section uses the short form of BSD-036
  (three plain facts and native disclosures, no metric-card grid and no pills) instead of the native
  metric cards above. This document states the exception for BSD's details only (the same answer's
  exception for the four collaboration kinds belongs to their owner); every surface outside DL-122
  keeps the native cards and grids that USER-REFERENCE-LAYOUT-ROLLBACK-20260908 restored, and the
  stripe removal above still applies to the short form.

```yaml
plan_unit_id: BSD-026
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The BSD Configure surface exposes mode (Off/Auto/On), shared Model and Persona selection, trigger
  sensitivity, catch-up seconds, cooldown turns, retain-transcript policy, self-compaction threshold,
  and ten stage bindings (PRD Builder, Planning Wizard, Plan Drafting, PlanUnit Compilation, WorkNode
  Generation, Code Generation, Verification Run, Gate Evaluation, Audit Review, Certification). Values
  map directly to canonical safety.approvals.bsd-* settings without ad-hoc storage keys.
gui_related: true
gui_classification_reason: Governs the BSD configuration modal controls, parameter inputs, and stage binding toggles.
depends_on: [BSD-025]
unblocks: [BSD-027]
acceptance_criteria:
  - Configuration exposes mode, shared model/persona pickers, sensitivity, catch-up, cooldown, and compaction controls.
  - All ten development stage bindings are individually configurable.
  - Settings map to canonical safety.approvals.bsd-* keys in project settings.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: configuration_parameter_omission
reasoning_tier: standard
context_scope: bsd_configuration
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
  - Plans/Settings_System.md
  - Plans/settings_inventory.json
node_compile_hint:
  mode: bsd_configuration_specification
  create_worknodes: false
source_lineage:
  - APR-031
  - APR-047
preserved_exact_tokens:
  - "bsd-mode"
  - "bsd-model"
  - "bsd-persona"
  - "ten stage bindings"
negative_constraints:
  - Do not invent non-canonical storage keys for BSD configuration.
  - Do not omit any of the ten stage bindings.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

ContractRef: ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Settings_System.md

```yaml
plan_unit_id: BSD-027
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Reconfiguring the BSD Model, account, or Persona invalidates the active advisor session, increments
  the session epoch, fences prior-epoch asynchronous callbacks, and re-primes a fresh advisor session.
  Context More Details projects BSD state in a compact information hierarchy with deep bindings behind
  disclosures and no decorative left-edge accent stripes.
gui_related: true
gui_classification_reason: Governs advisor session lifecycle invalidation and compact BSD presentation in Context More Details.
depends_on: [BSD-026]
unblocks: [BSD-028]
acceptance_criteria:
  - Changing model, account, or persona invalidates old session and increments epoch.
  - In-flight callbacks from prior epochs are discarded.
  - Context More Details presents compact BSD state with no decorative left accent stripes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: advisor_epoch_leak_or_visual_stripe_regression
reasoning_tier: high
context_scope: bsd_session_and_context_projection
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
  - Plans/FinalGUISpec.md
node_compile_hint:
  mode: bsd_lifecycle_and_ui_specification
  create_worknodes: false
source_lineage:
  - APR-032
  - APR-061
preserved_exact_tokens:
  - "session epoch"
  - "re-prime"
  - "Context More Details"
negative_constraints:
  - Do not allow prior-epoch callbacks to mutate the active advisor state.
  - Do not render decorative left-edge stripes on BSD context panels.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

ContractRef: ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/FinalGUISpec.md


### 26. Back Seat Driver Manager Kit Presentation (USER-SETTINGS-MANAGER-REFRESH-20260908)

- **Own kit manager:** The current September 9 presentation is defined by BSD-028 below: Overview, Stages, and Findings tabs, a stats strip, the eight canonical engine-rendered rows exactly once, and one Advanced disclosure. The earlier stage side-panel description is superseded. This reconciliation preserves the newer manager rather than restoring an old snapshot.

```yaml
plan_unit_id: BSD-028
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The Back Seat Driver Settings manager renders with the shared manager kit (USER-SETTINGS-MANAGER-REFRESH-20260908)
  over the settings.bsd projection and the eight canonical safety.approvals.bsd-* settings: Mode as an Off,
  Auto, On segmented control with a plain-language status line, Who advises (Model, Persona) noting that a
  change starts a fresh advisor session, When to advise (Sensitivity, Catch-up delay, Cooldown), and Memory
  (transcript retention, compaction threshold) as Overview sections of canonical rows; a Stages tab that sets
  each of the ten stage bindings to Inherit, Off, Auto, or On inline; a Findings tab listing held, delivered,
  and cleared findings whose sheets offer reconfirmation or dismissal but never surface a held finding as
  current advice; a stats strip (mode, status, findings, stages on); and one Advanced disclosure for usage
  boundary, fallback model, and technical details (USER-SETTINGS-MANAGER-REFRESH-20260909). It exposes no check control and no header-level
  action strip.
gui_related: true
gui_classification_reason: Governs the Settings manager presentation of Back Seat Driver in the published concept.
depends_on: [BSD-027, SSYS-031, SSYS-033]
unblocks: []
acceptance_criteria:
  - The BSD manager mounts through the shared kit with a stats strip, the Overview, Stages, and Findings tabs, and one Advanced disclosure.
  - Mode, model, persona, sensitivity, catch-up, cooldown, transcript retention, and compaction threshold read and write the canonical safety.approvals.bsd-* keys.
  - The Stages tab offers Inherit, Off, Auto, and On for all ten stages inline and updates safety.approvals.bsd-stage-bindings.
  - The eight canonical rows render exactly once through the engine row renderer with their Details buttons; the Findings tab never offers to deliver a held finding.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: bsd_manager_presentation_drift
reasoning_tier: standard
context_scope: bsd_settings_presentation
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
  - Plans/Settings_System.md
node_compile_hint:
  mode: bsd_ui_specification
  create_worknodes: false
source_lineage:
  - USER-SETTINGS-MANAGER-REFRESH-20260908
  - USER-SETTINGS-MANAGER-REFRESH-20260909
  - BSD-027
  - SSYS-031
preserved_exact_tokens:
  - "settings.bsd"
  - "Off, Auto, On"
  - "ten stage bindings"
negative_constraints:
  - Do not render a check control, a top action bar, or a decorative accent bar in the BSD manager.
  - Do not store BSD manager values outside the canonical safety.approvals.bsd-* keys.
owner_hints:
  - Plans/Back_Seat_Driver.md
```

ContractRef: ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Settings_System.md

## BSD Configuration and Authority Reconciliation — 2026-09-10

<a id="bsd-configuration-reconciliation-20260910"></a>

This section resolves the conflicting configuration wording within this owner. It preserves the
September 9 Settings manager's Overview, Stages, and Findings tabs, shared engine rows, stats
strip, and one Advanced disclosure. It does not restore the superseded stage side-panel layout.

### One preference store, one operational resolver

The canonical preference keys are the existing `safety.approvals.bsd-*` inventory rows. The
`assistant.bsd.*` spellings retained in earlier sections and source-lineage records are import/read
aliases, not a second write destination. `settings.bsd` is a projection of those same preferences,
not an independent store. Import preserves an explicit Off. A conflict between a canonical value
and an alias is resolved in favor of the canonical value with a migration warning; no alias writes
back over a canonical value. Requested and effective runtime identities remain owner-resolved.

| Canonical preference suffix | Legacy read/import alias | Operational meaning |
|---|---|---|
| `bsd-mode` | `assistant.bsd.mode` | Off/Auto/On labels resolve to off/auto/on; default Auto. |
| `bsd-model` | `assistant.bsd.model` | Shared Model selection, not a copied model catalogue. |
| `bsd-persona` | `assistant.bsd.persona` | Shared Persona selection; default Critical Advisor. |
| `bsd-trigger-sensitivity` | `assistant.bsd.trigger_sensitivity` | Conservative/Balanced/Frequent labels resolve to conservative/balanced/frequent; default Balanced. |
| `bsd-catch-up-seconds` | `assistant.bsd.catch_up_seconds` | Off/15 seconds/30 seconds/60 seconds resolve to 0/15/30/60; default 30 seconds. |
| `bsd-cooldown-turns` | `assistant.bsd.cooldown_turns` | Primary-turn delivery cooldown; default 3. |
| `bsd-retain-transcript` | `assistant.bsd.retain_transcript` | Retention of the private advisor transcript; default true. |
| `bsd-self-compact-threshold` | `assistant.bsd.self_compact_threshold` | Fraction of the advisor's own context window; default 0.8, not an absolute token ceiling. |

The suffixes above are under `safety.approvals.`. High/Medium/Low from the cumulative display
prose are legacy display labels only: High maps to Frequent, Medium to Balanced, Low to
Conservative when an explicit legacy import is performed. These are not new stored enum values.
Sensitivity changes only the elastic trigger thresholds in §4. It never disables required triggers,
filters findings by severity, grants authority, or changes the hold/reconfirmation rule.

Catch-up is the bounded, user-abortable safe-boundary wait in §11; it is not a debounce timer, a
routine background delay, or permission to skip unresolved findings. Off means zero waiting, not
BSD mode Off. Retention controls inspectability of the advisor's private history; it does not grant
full primary-transcript access or disable its bounded context. Unknown Usage stays unknown.

Settings changes affect the next binding. Explicit reconfiguration of an active assignment creates
an attributable binding revision and applies §12's re-prime/epoch fencing; opening or cancelling a
modal does neither. Old review identities and Usage attribution are immutable.

ContractRef: ContractName:Plans/Settings_System.md, ContractName:Plans/settings_inventory.json, ContractName:Plans/Models_System.md, ContractName:Plans/Personas.md, ContractName:Plans/usage-feature.md

### Ten presentation rows do not delete runtime stages

The ten Settings rows group the operational stage vocabulary in §13; they do not replace it.
PRD Builder and Planning Wizard cover their respective stage sets. Plan Drafting covers
`deep_plan`. PlanUnit Compilation covers `planunit_compile` and the distinct `plan_compile`
operation. WorkNode Generation covers `worknode_generation`. Code Generation covers
`worknode_execution` and the distinct `remediation` operation. Verification Run covers
`verification`. Audit Review covers the WorkNode-audit stage of `worknode_audit`; Gate Evaluation
covers its readiness stage. Certification covers `certification`. Ordinary `assistant` work resolves
from the project policy without pretending it is a hidden stage or requiring an eleventh row.

Each row supplies an inherit/off/auto/on default for the exact operational members named above.
This row-to-member mapping is the one projected key for stage bindings (BSD-031): every surface
that shows or edits the ten rows keys them by row and resolves their members only through this
mapping, and no surface or projection keeps a stage list of its own.
A frozen workflow binding still stores each exact workflow/stage identity, its effective resolution,
policy revision, and requested/effective identity. The two worknode_audit projections target
different stages, not competing defaults for the same stage. Hidden-stage coverage never starts
WorkNodes, substitutes for a verifier/certifier, or grants mutation authority. Unknown stage names
fail validation rather than being silently omitted.

ContractRef: ContractName:Plans/Back_Seat_Driver.md#13-workflow-stage-coverage, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md

### Historical findings are not current authority

Advisor self-compaction and advisor-identity re-prime preserve held records and durable closures
outside the private transcript. No such reset is evidence of reconfirmation. A primary-epoch
replacement preserves the old records as history but closes old-epoch held eligibility with
`epoch_replaced`; an independently re-raised concern in the new epoch follows the normal hold
protocol. Merely reading, restoring, or copying an old finding cannot emit it, clear a newer finding,
advance a cursor, or satisfy a primary work gate. Project, repository, worktree, thread, and primary
run identities are compared as well as epoch and generation; equal numbers across different
scopes do not make callbacks interchangeable.

ContractRef: ContractName:Plans/Back_Seat_Driver.md#12-reset-re-prime-and-epoch-fencing, ContractName:Plans/Prompt_Pipeline.md

### Registration, implementation, and demonstrations remain distinct

The first ten §17 command IDs have central catalogue declarations. Reuse their existing request/result
names and sole handler targets; never register peer BSD aliases. The last two, `cmd.bsd.finding.dismiss`
and `cmd.bsd.catch_up.release`, were added on 2026-09-27 (DL-130, BSD-037): the command census
declares them `handler_unavailable` (UCC-171, CS-085), they use the request/result names and sole
future targets of BSD-037, and a dispatch of either fails `command_not_registered` until central
registration, Event Authority, storage and production wiring close for it. Catalogue presence does not
prove that a native handler, current projection, permission decision, payload binding, or production
dispatch exists. Missing registration uses `command_not_registered`; an unavailable owner or
native implementation uses `owner_unavailable`, under §18's existing closed error vocabulary.
A declared handler string cannot turn the latter into an enabled control.

Product controls remain gated by the actual owner. Required event registration under §19 remains independently checked against the central
Event Authority registry.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/Wiring_Matrix.production.json, ContractName:Plans/event_family_registry.json

```yaml
plan_unit_id: BSD-029
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  BSD configuration uses the existing safety.approvals.bsd-* preference keys, with legacy
  assistant.bsd.* names as read/import aliases only. Sensitivity is conservative/balanced/frequent
  and changes only elastic triggers; catch-up is the bounded safe-boundary wait with default 30
  seconds; retention governs private-transcript retention and compaction uses the advisor-window
  fraction. Ten presentation rows preserve all exact operational stages. Historical held records
  cannot cross primary epochs as current advice. Existing central command identities are reused;
  declaration, native dispatch, event admission, and isolated concept evidence remain separate.
gui_related: true
gui_classification_reason: Settings, configuration, Context Details, and disabled controls project these rules.
depends_on: [BSD-026, BSD-027, BSD-028]
unblocks: []
acceptance_criteria:
  - Canonical values win over conflicting legacy aliases and explicit Off is preserved.
  - Sensitivity never filters severity or disables mandatory reconfirmation triggers.
  - Catch-up default is 30 seconds and retention does not widen primary-context access.
  - All operational stages map without duplicate per-stage defaults or silently dropped coverage.
  - Primary-epoch replacement preserves history without preserving old current-advice eligibility.
  - All ten existing command IDs and sole targets are reused without a local success bypass.
validation_surfaces: [scripts/pm-assistant-contract-check.py, Plans/settings_inventory.json, Plans/Wiring_Matrix.production.json]
risk_class: configuration_or_admission_drift
reasoning_tier: high
context_scope: bsd_cross_owner_reconciliation
implementation_surfaces: [Plans/Back_Seat_Driver.md, Plans/Settings_System.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [user_correction:2026-09-10-fix-gaps-and-authority, BSD-026, BSD-027, BSD-028]
negative_constraints:
  - Do not infer native or Event Authority admission from a catalogue row or a concept test.
  - Do not rewrite immutable prior review identities or silently widen advisor permissions.
```

## Wand Modules Redesign Addendum (2026-09-27)

<a id="wand-modules-redesign-addendum-20260927"></a>

This addendum carries the NOW lines of the wand-modules redesign for Back Seat Driver into this
owner (ledger `pldg-20260927-002-wand-back-seat-driver`). The 5.6 Pro concept is source lineage only;
its class names, keys, demo actions and harness hooks are not canon. The units below are the
contract behind the in-place edits to §8, §16, §17, §20, §21 and the ten-row mapping of the
2026-09-10 reconciliation. Where BSD-008, BSD-018 and the authority summary still say "card" or
"advice cards" for emitted advice, BSD-030 supersedes that word for presentation only; their
behavior, tokens and acceptance criteria are unchanged. The status words themselves (BSD-018),
the Context Details layout (BSD-026 and APR-061), the stage label set, and the dismissal and
catch-up release commands waited on open owner decisions and are not settled by BSD-030..BSD-034.
The owner's answers of 2026-09-27 settle three of them in the second part of this addendum
(BSD-035..BSD-037, citing DL-110, DL-122 and DL-130). From 2026-09-27 (DL-110), BSD-018's words
"Caught up", "Finding held" and "Quota paused" are state names only, and the nine words of §20's
state list name the states: BSD-035 owns the words a person reads. BSD-018 keeps its three words, and its preserved tokens,
because they still name the states and the data; that is the "change the Plans to match" of
DL-110, done here instead of by deleting them. The stage label set stays with the Settings
boundary and is not compiled here.

### BSD-030 - Advisor Note, Aside, And Attribution In The Transcript Margin

```yaml
plan_unit_id: BSD-030
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  An emitted BSD finding appears in the transcript as an advisor note, the inline advisory form, in
  the margin at the step boundary that produced it, between assistant messages and working activity.
  It is never a card, a roster, or a track, and silent, suppressed, cleared, and held evaluations
  still produce nothing in the transcript. A note at note weight carries a kicker reading
  "Advisor note" with the severity glyph and its canonical word (Nit, Concern, or Critical), a title
  of five to twelve words, one to four sentences, a fine line naming the version it was checked
  against and the effective advisor model and Persona (and the requested model when a stand-in
  served), and the actions "Why?" and a dismissal control. "Why?" on a full note opens the finding
  through cmd.bsd.finding.open. A note at aside weight, used for every nit and for every note routed
  as a non-interrupting aside during the cooldown, is one quiet line with the severity word, the
  title, and "Why?", and no body; its "Why?" expands it in place to the full note and dispatches
  nothing. The weight comes from the finding's stamped presentation_weight, never from the current
  cooldown. Every severity arrives with the same motion; severity is carried by the glyph and the
  word. The note says "Advisor note" and its hover names Back Seat Driver, which is its attribution.
  A dismissed finding collapses to one line naming its title and never relabels itself stale, and a
  note from a replaced epoch or branch says it is from earlier in the chat. Where BSD-008 and BSD-018
  say card for emitted or preserved advice, this unit supersedes the word for presentation only.
gui_related: true
gui_classification_reason: Defines the visible form, weight, actions and attribution of BSD advice in the chat transcript.
depends_on: [BSD-006, BSD-009, BSD-015, BSD-018, BSD-031]
unblocks: [BSD-032, BSD-033, BSD-037]
acceptance_criteria:
  - An emitted finding renders as a margin note at its step boundary and never as a card, roster or track.
  - A full note shows the kicker, the severity glyph and canonical word, a 5-12 word title, 1-4 sentences, the fine line, Why? and the dismissal control.
  - Every nit and every note routed as an aside during cooldown renders as the one-line aside, and its Why? expands in place without a command.
  - A replayed or reloaded note keeps the weight stamped at emission.
  - The note's hover names Back Seat Driver; the note body says Advisor note.
  - A dismissed finding renders as one line and is never relabeled stale.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: advisor_presentation_drift
reasoning_tier: standard
context_scope: bsd_transcript_advice_presentation
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: bsd_transcript_advice_presentation, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 In chat (Advisor note) and G-30 (aside weight, stand-in)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-03"
  - pldg-20260927-002-wand-back-seat-driver
preserved_exact_tokens: ["Advisor note", "Why?", "Nit", "Concern", "Critical", "cmd.bsd.finding.open", "presentation_weight"]
negative_constraints:
  - Do not render emitted BSD advice as a card, a roster or a track.
  - Do not derive a note's weight from the current cooldown at render time.
  - Do not signal severity through motion.
  - Do not show a held finding in the transcript.
owner_hints:
  - Plans/Back_Seat_Driver.md#20-gui-projection
```

### BSD-031 - Owner Projection Fields, Stamped Presentation Weight, And The Row Key

```yaml
plan_unit_id: BSD-031
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Every BSD surface (the ambient status by the composer, the compact Context row, Context Details,
  and the transcript note) reads one owner projection per assignment and never a local copy. The
  projection carries context_state, exactly one of off, idle, reviewing, catching_up, finding_held,
  advice_delivered, quota_paused, failed, or unavailable, mapped 1:1 onto the nine compact Context
  states; last_checked_at, the completion time of the latest completed review, absent before any
  review completes; and generations_behind, the current primary generation minus the assignment
  cursor, never negative. Display words come from one word table owned by this document and keyed by
  context_state; no surface keeps its own status-word list, and the truthfulness rule of BSD-018
  holds for every entry. While finding_held, the composer prints Reviewing and gives no held signal
  (DL-138). The emitted finding record carries presentation_weight, note or aside,
  stamped once at the emission transition: a nit, and any finding routed as a non-interrupting aside
  because the cooldown was running, is aside, and every other emission is note. It is never
  recomputed, so replay, reload, and later cooldown changes never re-weight an emitted note. The ten
  Where it watches rows are the one projected key for stage bindings: each row resolves to its exact
  operational member set only through the 2026-09-10 row-to-member mapping (PlanUnit Compilation to
  planunit_compile and plan_compile, Code Generation to worknode_execution and remediation, Gate
  Evaluation to the readiness stage of worknode_audit, Audit Review to its audit stage), no surface
  keeps its own stage list, and an unknown stage name fails validation.
gui_related: true
gui_classification_reason: The projection fields and the stamped weight drive what the composer status, Context row, Context Details and transcript note show.
depends_on: [BSD-016, BSD-018, BSD-029]
unblocks: [BSD-030, BSD-032, BSD-035]
acceptance_criteria:
  - The composer status, Context row and Context Details show the same context_state for the same assignment.
  - last_checked_at is absent until a review completes, and generations_behind is never negative.
  - Every status word comes from the one word table keyed by context_state, with BSD-035 selecting its reviewing entry for the composer while finding_held.
  - The composer prints Reviewing while finding_held and gives no held signal.
  - presentation_weight is set once at emission and is identical after replay and reload.
  - An unknown stage name is rejected; every row resolves only through the one mapping.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: fabricated_advisor_status
reasoning_tier: high
context_scope: bsd_context_projection
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-138
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c question 2"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 (IMPACT A1-27 one table, A1-43 row mapping, A1-45 weight stored at emission)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-08 (NOW part)"
  - pldg-20260927-002-wand-back-seat-driver
preserved_exact_tokens: ["context_state", "last_checked_at", "generations_behind", "presentation_weight", "planunit_compile", "worknode_audit"]
negative_constraints:
  - Do not keep a second status-word list on any BSD surface.
  - Do not compute a note's weight at render time.
  - Do not let a surface keep its own stage vocabulary or silently ignore an unknown stage.
  - This unit does not choose the words of the word table.
owner_hints:
  - Plans/Back_Seat_Driver.md#16-typed-records
  - Plans/Back_Seat_Driver.md#bsd-configuration-reconciliation-20260910
```

### BSD-032 - Stale Critical Note With The Tokens Kept In Data

```yaml
plan_unit_id: BSD-032
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  When an unreconfirmed critical finding is shown at a terminal boundary after the catch-up budget
  expires (BSD-008), the finding keeps stale and unreconfirmed in its data together with
  raised_against_generation, whatever words the note prints. The visible note names that generation
  as the version it was about, says it was not re-checked before the assistant finished, keeps its
  critical severity, and draws with a stale treatment that no current note uses, so it can never be
  mistaken for current advice. A stale note that is later dismissed renders as a dismissed line, not
  as a stale one. The printed words of the stale label are the plain label of BSD-035 (DL-110) and
  are not chosen here. When shown, the finding moves to emitted, keeps stale and unreconfirmed in
  its data, stamps presentation_weight note, and accepts Dismiss (DL-138).
gui_related: true
gui_classification_reason: Defines the visible stale qualifier on terminal critical advice in the transcript.
depends_on: [BSD-008, BSD-030, BSD-031]
unblocks: [BSD-035]
acceptance_criteria:
  - A terminal unreconfirmed critical carries stale, unreconfirmed and raised_against_generation in its data.
  - The visible note names the earlier version and says it was not re-checked before the assistant finished.
  - The stale treatment is distinct from every current note.
  - A shown stale critical is emitted at note weight, keeps stale and unreconfirmed in data, and can be dismissed.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: advisor_restarts_or_alters_primary
reasoning_tier: high
context_scope: bsd_terminal_boundary
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: bsd_terminal_boundary, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 In chat (Stale critical)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-02"
  - pldg-20260927-002-wand-back-seat-driver
  - "Plans/Decision_Log.md DL-138; /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c question 3"
preserved_exact_tokens: ["stale", "unreconfirmed", "raised_against_generation", "emitted", "presentation_weight", "Dismiss"]
negative_constraints:
  - Do not drop stale or unreconfirmed from the finding's data because the printed words differ.
  - Do not present stale terminal advice with the look of a current note.
owner_hints:
  - Plans/Back_Seat_Driver.md#8-held-and-reconfirmed-advice
```

### BSD-033 - Session Controls And The Transcript Note Surface

```yaml
plan_unit_id: BSD-033
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The advisor session controls map one to one onto the assignment commands: Pause advisor dispatches
  cmd.bsd.assignment.pause, Resume advisor dispatches cmd.bsd.assignment.resume, and Stop advisor
  dispatches cmd.bsd.assignment.stop, each with the current epoch. The resume action on the
  safety-pause line dispatches cmd.bsd.assignment.resume, because a second consecutive quarantine
  pauses the assignment; cmd.bsd.assignment.retry belongs to a failed or timed-out cycle and never
  re-runs a batch that quarantine dropped. Both pauses persist as assignment state paused with
  pause_cause user or safety; Resume requires paused and clears its cause (DL-138). Neither wakes the primary run. Change model on the
  safety-pause line opens the Configure surface and dispatches nothing until it saves. Inspect usage
  dispatches cmd.bsd.open_usage, which stays navigation to the Usage page filtered to BSD
  attribution; a local summary or raw-data view never substitutes for it. bsd_note is a source
  surface of the BSD command family, covering the transcript advisor note, its aside, the catch-up
  line, the quiet failure line, and the safety-pause line; it sits beside the family's existing
  bsd_details surface, the BSD section of Context Details, which carries Pause, Resume and Stop
  advisor and the Advisor notes rows. From bsd_note, Why? on a full note dispatches
  cmd.bsd.finding.open, Why? on an aside expands in place and dispatches nothing, and the failure
  line's Details opens Context Details at the BSD section through
  cmd.chat.open_thread_context_details. Controls on bsd_note read the same owner availability and
  exact disabled reason as every other surface of the family. The dismissal control dispatches
  cmd.bsd.finding.dismiss and Don't wait on the catch-up line dispatches cmd.bsd.catch_up.release,
  both defined by BSD-037 (DL-130); while their catalogue rows are not registered they render
  disabled with the owner reason.
gui_related: true
gui_classification_reason: Binds visible BSD buttons in the transcript and Context Details to exact commands and a source surface.
depends_on: [BSD-012, BSD-020, BSD-030]
unblocks: [BSD-036, BSD-037]
acceptance_criteria:
  - Pause, Resume and Stop advisor dispatch the three assignment commands with the current epoch.
  - The safety-pause resume dispatches cmd.bsd.assignment.resume and never wakes the primary.
  - Both user and safety pauses store state paused with their pause_cause, and Resume requires that state.
  - Inspect usage navigates to the Usage page; no local view replaces the navigation.
  - bsd_note appears among the source surfaces of the BSD family and its controls share the family's disabled reasons.
  - Why? on an aside dispatches no command.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: command_wiring_drift
reasoning_tier: standard
context_scope: bsd_command_surface
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.6 and 8.15 (Back Seat Driver rows)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-05 (NOW part: session controls, open_usage, bsd_note)"
  - pldg-20260927-002-wand-back-seat-driver
  - "Plans/Decision_Log.md DL-138; /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c question 1"
preserved_exact_tokens: ["cmd.bsd.assignment.pause", "cmd.bsd.assignment.resume", "cmd.bsd.assignment.stop", "cmd.bsd.assignment.retry", "cmd.bsd.open_usage", "bsd_note", "pause_cause"]
negative_constraints:
  - Do not wake, resume or restart the primary run from any BSD control.
  - Do not replace Usage navigation with a local raw-data view.
  - Do not bind the dismissal or catch-up release control to any command other than those of BSD-037.
owner_hints:
  - Plans/Back_Seat_Driver.md#17-exact-commands-and-command-ownership
```

### BSD-034 - Honest Extra-Cost Estimate From BSD Usage History

```yaml
plan_unit_id: BSD-034
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  The Extra cost line on the BSD configuration surface is computed from this project's BSD Usage
  history for the drafted mode, model, and sensitivity, and says it is an estimate, not a promise.
  When that history is missing, too thin to support a range, or reports unknown cost, the line reads
  "Cost depends on the work" instead of a number. A fixed or sample range is never shown as an
  estimate, an unknown cost never renders as zero, and Off reads that it costs nothing because Off
  makes no call.
gui_related: true
gui_classification_reason: Governs the visible cost line in the BSD configuration surface footer.
depends_on: [BSD-019]
unblocks: []
acceptance_criteria:
  - With BSD Usage history the line shows a computed range marked as an estimate.
  - Without usable history, or with unknown cost, the line reads Cost depends on the work.
  - No state renders an unknown cost as zero.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: fabricated_usage_or_cost
reasoning_tier: standard
context_scope: bsd_usage_attribution
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 Footer (Estimate)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-07"
  - pldg-20260927-002-wand-back-seat-driver
preserved_exact_tokens: ["Extra cost", "Cost depends on the work"]
negative_constraints:
  - Do not show a fixture or sample range as an estimate.
  - Do not render unknown cost as zero.
owner_hints:
  - Plans/Back_Seat_Driver.md#21-usage-attribution
```

### Owner Answers Compiled On 2026-09-27

The three units below compile the lines that waited on owner decision cards, now that Jared has
answered them: the status words (card n01, E-10, recorded as DL-110), the short form of BSD's
Context Details (card p04, E-04, DL-122), and the dismissal and catch-up release commands (card p15,
E-32, DL-130). They are the contract behind the 2026-09-27 in-place edits to §16, §17, §18, §20 and
§25. The printed words for an advisor the user paused, or one the quarantine safety pause paused,
follow the design's status table (BSD-035). At that compile, whether the assignment record gained a
paused state remained open (ledger `pldg-20260927-002-wand-back-seat-driver`, question q-004);
DL-138 now closes it with state paused and pause_cause user or safety. The stage label set stays
with the Settings boundary.

### BSD-035 - Plain Status Words In The One Word Table

```yaml
plan_unit_id: BSD-035
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Back Seat Driver prints plain status words only (DL-110: card n01, E-10, answered "Plain words
  only, and change the Plans to match"). The one word table keyed by context_state (BSD-031) reads:
  off prints Off; idle prints Up to date when the cursor has converged and a review has completed,
  and Idle otherwise, which covers both an idle assignment before any review has completed and an
  idle assignment whose cursor is behind after a completed review, where Idle is followed by
  generations_behind as updates behind; reviewing prints Reviewing; catching_up prints Catching
  up; finding_held prints Double-checking; advice_delivered prints Advice delivered; quota_paused
  prints Paused: usage limit reached; failed prints Failed; unavailable prints Unavailable. A word
  may be followed, after a middle dot, only by plain facts read from the owner projection: the time
  since last_checked_at, generations_behind as updates behind, the number of held findings or
  delivered notes, the failure, pause or stop reason, and that the main work continues. It is never
  followed by a second status word. Up to date replaces Caught up, Double-checking replaces Finding
  held, and Paused: usage limit reached replaces Quota paused as printed words; the replaced words
  remain the state names of BSD-018 and of the data, and no surface prints them to a person before,
  beside, or after the new word. The truthfulness rule of BSD-018 moves with the word: Up to date
  requires a converged cursor and a completed review, and checked requires a completed review.
  Double-checking appears only in the Context row and Context Details, never in the transcript and
  never in the ambient status by the composer; for finding_held the composer selects the reviewing entry
  of that same table and prints Reviewing, while Context selects the finding_held entry and prints
  Double-checking. This display-only selection leaves the owner context_state unchanged and gives no held
  signal at the composer (DL-138). The
  stale terminal note of BSD-032 prints the plain label "About an earlier version (vN): not
  re-checked", where N is its raised_against_generation, and keeps stale and unreconfirmed in its
  data. An assignment the user paused (Pause advisor) projects context_state unavailable and prints
  Unavailable followed by the plain fact paused by you; an assignment paused by the second
  consecutive quarantine (§11) projects context_state failed and prints Failed followed by the plain
  fact paused for safety: its last two answers weren't usable. Neither pause adds a context_state.
  pm.bsd.assignment.v1 has state paused with pause_cause user or safety for these two pauses
  (DL-138); Resume requires that state and clears the cause.
gui_related: true
gui_classification_reason: Sets the words a person reads in the composer status, the Context row, Context Details and the stale note.
depends_on: [BSD-018, BSD-031, BSD-032, DL-110]
unblocks: [BSD-036]
acceptance_criteria:
  - Every BSD surface uses the one word table; finding_held selects the reviewing entry at the composer and the finding_held entry in Context, without changing context_state.
  - The converged idle state prints Up to date, the held state prints Double-checking, and the quota state prints Paused: usage limit reached.
  - No surface prints Caught up, Finding held or Quota paused to a person.
  - Up to date is shown only with a converged cursor and a completed review.
  - Double-checking never appears in the transcript or in the ambient status by the composer.
  - While finding_held, the composer prints Reviewing and gives no held signal.
  - The stale terminal note prints the About an earlier version label with its generation, and its data keeps stale and unreconfirmed.
  - A user-paused assignment prints Unavailable with paused by you, and a quarantine-paused one prints Failed with paused for safety, and neither has a context_state of its own.
  - Both pauses persist as state paused with pause_cause user or safety and Resume clears the cause.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: fabricated_advisor_status
reasoning_tier: high
context_scope: bsd_context_projection
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md DL-110 (card n01, E-10)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/cards.json sha256:61bb8f6b19684c7ed0df1f6c92daf3e0ee94b6b07fd4c7e8f9b70c9717caa37a card n01"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f answer n01"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 (IMPACT A1-27 status-word table, its user-pause line and Failed row, stale critical)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 lines B-BSD-01, B-BSD-08 (WAIT part) and B-BSD-02 (label words)"
  - pldg-20260927-002-wand-back-seat-driver
  - "Plans/Decision_Log.md DL-138; /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c questions 1 and 2"
preserved_exact_tokens: ["Up to date", "Double-checking", "Paused: usage limit reached", "Caught up", "Finding held", "Quota paused", "context_state", "About an earlier version", "DL-110", "pause_cause", "Reviewing"]
negative_constraints:
  - Do not print an official status word before, beside or after its plain word.
  - Do not keep a status-word list outside the one table.
  - Do not show Up to date without a converged cursor and a completed review.
  - Do not delete the replaced words from BSD-018 or from data; they are superseded for display only.
owner_hints:
  - Plans/Back_Seat_Driver.md#20-gui-projection
  - Plans/Back_Seat_Driver.md#16-typed-records
```

### BSD-036 - Short Form Of BSD Context Details

```yaml
plan_unit_id: BSD-036
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Back Seat Driver's section of Context Details uses a short form (DL-122: card p04, E-04, answered
  "Allow the short list for these"), a scoped exception to the 2026-09-08 native-card rollback of
  APR-061 for BSD's details only. It shows a head naming Back Seat Driver with Configure, then one
  line of three plain facts (the effective mode, the effective advisor model with its Persona, and
  the trigger sensitivity), then three native disclosures. Advisor notes (N) lists one row per
  emitted, held, or user-dismissed finding in the chat, with the severity glyph and word, the title,
  its state in plain words (Shown in chat, Double-checking, or Dismissed), Why? through
  cmd.bsd.finding.open, and the dismissal control through cmd.bsd.finding.dismiss, which is enabled
  only on a Shown in chat row and renders disabled with its reason on a Double-checking or Dismissed
  row; after the rows it gives the counts of cleared and suppressed findings with their detail as
  sentences; evidence is written as sentences, with the raw record behind Show raw data. Session
  gives the requested and effective advisor, each with its account, as sentences, the
  assignment and stage identity, trigger, cursor, epoch, tool profile, compaction, quota, failure,
  quarantine and watch-guidance facts of BSD-018 as sentences, and Pause advisor, Resume advisor and
  Stop advisor, each disabled with its exact reason when it cannot run. Usage gives the number of
  checks, the cost or that cost was not reported (never zero), the token and latency facts as
  sentences, that it is kept separate from the chat's usage,
  Inspect usage through cmd.bsd.open_usage, and Advisor transcript through
  cmd.bsd.open_transcript, disabled with its reason when the advisor's transcript is not retained.
  There is no metric-card grid and no pill, and no decorative left stripe. Every fact BSD-018
  requires stays reachable inside a disclosure; the short form changes placement, not the field
  set. Every surface outside DL-122 keeps the native cards and grids the rollback restored.
gui_related: true
gui_classification_reason: Defines the layout and controls of BSD's section of Context Details.
depends_on: [BSD-018, BSD-027, BSD-033, BSD-035, DL-122]
unblocks: []
acceptance_criteria:
  - BSD's Context Details shows the head, one line of three plain facts, and the Advisor notes, Session and Usage disclosures.
  - No metric-card grid, pill or decorative left stripe appears in BSD's Context Details.
  - Each Advisor notes row shows its state as Shown in chat, Double-checking or Dismissed, with Why? and the dismissal control, which is enabled only on a Shown in chat row.
  - Cleared and suppressed counts and detail sit in Advisor notes, stage identity and account in Session, and token and latency facts in Usage.
  - Every field BSD-018 lists is reachable inside a disclosure, with raw data behind Show raw data.
  - Unknown cost reads as not reported and never as zero.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: advisor_presentation_drift
reasoning_tier: standard
context_scope: bsd_context_projection
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md DL-122 (card p04, E-04)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/cards.json sha256:61bb8f6b19684c7ed0df1f6c92daf3e0ee94b6b07fd4c7e8f9b70c9717caa37a card p04"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f answer p04"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de section 8.6 (G-26 content of Context Details)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-04"
  - pldg-20260927-002-wand-back-seat-driver
preserved_exact_tokens: ["Advisor notes", "Shown in chat", "Dismissed", "Show raw data", "cmd.bsd.finding.dismiss", "APR-061", "DL-122"]
negative_constraints:
  - Do not render BSD's Context Details as a metric-card grid or with pills.
  - Do not drop a BSD-018 field because the short form moved it into a disclosure.
  - Do not extend this exception to any surface outside DL-122.
owner_hints:
  - Plans/Back_Seat_Driver.md#25-concise-context-more-details-projection-apr-061
  - Plans/Back_Seat_Driver.md#20-gui-projection
```

### BSD-037 - Dismiss Advice And Don't Wait Commands

```yaml
plan_unit_id: BSD-037
unit_type: requirement
status: accepted
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: >-
  Two commands join the BSD family (DL-130: card p15, E-32, answered "Add all seven"; register rows
  N-2 and N-3). cmd.bsd.finding.dismiss, labelled Dismiss advice, takes BSDFindingDismissRequest and
  returns BSDFindingDismissResult. It closes one emitted finding for its current evidence
  fingerprint under the expected epoch, recording state closed with closed_reason
  dismissed_by_user. It is available only while the finding is emitted and the epoch is current; a
  prior-epoch request fails stale_epoch, and a finding that is no longer emitted fails
  already_in_state. A stale, unreconfirmed terminal critical shown at note weight is emitted and
  may be dismissed while retaining stale and unreconfirmed in its data (DL-138). The closure is durable across restart and advisor reset, and the finding
  reopens only when its evidence fingerprint changes, as a recorded reopen, never as a duplicate.
  Dismissal never deletes evidence and never informs or changes the primary run. Its source
  surfaces are bsd_note (the dismissal control on a note) and bsd_details (the Advisor notes row of
  Context Details), and a dismissed finding renders as the one-line dismissed form of BSD-030.
  cmd.bsd.catch_up.release, labelled Don't wait, takes BSDCatchUpReleaseRequest and returns
  BSDCatchUpReleaseResult. It ends the current catch-up wait at its boundary under the expected
  epoch, as if the catch_up_seconds cap had expired at that moment, so the primary continues at
  once; it is the user abort that §11 requires of every wait. The advisor keeps reviewing, findings
  that arrive later follow §8 unchanged (including the terminal stale rule of BSD-008 and BSD-032),
  and the release never pauses, stops, or reconfigures the assignment and never changes
  catch_up_seconds. With no wait in progress it fails already_in_state; when primary_generation names
  a replaced wait it fails stale_projection and refreshes the control (DL-138). Its source surface is
  bsd_note (the catch-up line). Both are domain actions owned by this document, with sole future
  targets handlers::bsd::finding_dismiss and handlers::bsd::catch_up_release; both results carry
  primary_run_mutated false and authority_granted false, the exact resulting_epoch and projection_ref.
  BSDFindingDismissResult identifies bsd_finding_id and finding_key with dismissed_by_user on success;
  BSDCatchUpReleaseResult identifies bsd_assignment_id and primary_generation for the released boundary.
  Rejections preserve these request identities, identify the unchanged current epoch and projection, and
  never claim this rejected request closed a finding or released a wait. Until their central catalogue rows exist,
  a dispatch fails command_not_registered and the controls render disabled with that reason.
gui_related: true
gui_classification_reason: Binds the visible Dismiss and Don't wait controls to exact commands and their outcomes.
depends_on: [BSD-008, BSD-010, BSD-015, BSD-030, BSD-033, DL-130]
unblocks: []
acceptance_criteria:
  - Dismiss on an emitted finding closes it with closed_reason dismissed_by_user, and the closure survives restart and advisor reset.
  - A dismissed finding reopens only on a changed evidence fingerprint, recorded as a reopen.
  - A prior-epoch dismissal fails stale_epoch and changes nothing.
  - A shown stale terminal critical is emitted at note weight, retains stale and unreconfirmed, and accepts Dismiss.
  - Don't wait ends the current wait, the primary continues, and the assignment keeps reviewing.
  - A release naming a replaced wait fails stale_projection even when a newer wait exists.
  - Both results carry resulting_epoch and projection_ref; Dismiss identifies bsd_finding_id and finding_key, and Release identifies bsd_assignment_id and primary_generation.
  - Rejections retain request identity and the unchanged current epoch/projection without claiming this request caused a closure or release.
  - Neither command changes the primary run or grants authority.
  - Without a catalogue row, both controls render disabled with command_not_registered.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-ledger-compile-witness.py Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver --base origin/main
risk_class: command_wiring_drift
reasoning_tier: high
context_scope: bsd_command_surface
implementation_surfaces:
  - Plans/Back_Seat_Driver.md
node_compile_hint: {mode: contract_reconciliation_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md DL-130 (card p15, E-32)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/cards.json sha256:61bb8f6b19684c7ed0df1f6c92daf3e0ee94b6b07fd4c7e8f9b70c9717caa37a card p15"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/ANSWERS.json sha256:4f8d3b25857faab5237b33f80d116b421fd75e81a89c233aaed19dcd8ecb844f answer p15"
  - "Plans/ledgers/v2/pldg-20260927-002-wand-back-seat-driver/source_shards/findings.md Record 8 (command rows N-2 and N-3, D-09, D-11 of the commands source listed in that ledger's authorization.md)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md sha256:dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de sections 8.6 (Dismiss, catch-up line) and 8.15 (Back Seat Driver rows)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/IMPACT-REGISTER.md sha256:71227f8edda108ed849256d909ff12f859f98bef58202ef988f9d3b4e4f8d493 line B-BSD-05 (WAIT part: N-2, N-3)"
  - pldg-20260927-002-wand-back-seat-driver
  - "Plans/Decision_Log.md DL-138; /mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-followups-20260929/ANSWERS-20260929.md sha256:345247dfb965fa19ae2f68847125c5b6cafe26126a56bb5b80242e88d3fa9d5c questions 3, 4 and 27"
preserved_exact_tokens: ["cmd.bsd.finding.dismiss", "cmd.bsd.catch_up.release", "BSDFindingDismissRequest", "BSDCatchUpReleaseRequest", "BSDFindingDismissResult", "BSDCatchUpReleaseResult", "dismissed_by_user", "bsd_note", "bsd_details", "DL-130", "stale_projection", "resulting_epoch", "projection_ref"]
negative_constraints:
  - Do not let dismissal delete evidence or reopen a finding without a changed evidence fingerprint.
  - Do not let a catch-up release pause, stop or reconfigure the advisor.
  - Do not let either command change, wake or restart the primary run.
owner_hints:
  - Plans/Back_Seat_Driver.md#17-exact-commands-and-command-ownership
  - Plans/Back_Seat_Driver.md#18-typed-request-result-and-error-enumerations
```


### BSD-1350 - bsd.advice_emitted prepared event owner

```yaml
plan_unit_id: BSD-1350
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.advice_emitted, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/advice_emitted; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1350 binds the closed payload/identity and SP-1350 binds proposed Storage values. Reuse BSD-006, BSD-009, BSD-031, BSD-032 rather than sibling definitions.
  3 producer: BackSeatDriverService::deliver_advice owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/advice_emitted, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1350. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records one accepted advice delivery at the eligible step boundary, after the finding decision is committed; it is not a second review result. The selected finding is emitted, with one stamped presentation_weight and one delivery for its review cycle. A reconfirmed finding cites the newer evidence; frozen_boundary requires the actual recorded synchronous frozen safe point. async_nit is nit at a nonterminal next-step boundary. terminal_timeout_stale requires a critical held finding, actual expired/released terminal catch-up, stale=true, unreconfirmed=true and note weight. All other deliveries have both markers false. Nit and cooldown-routed deliveries stamp aside; other deliveries stamp note. A reload never re-weights the note. No primary result, gate, or run state changes.
  10 consumers/checkpoints: projector.bsd.advice_emitted@1.0.0, reader.bsd.advice_emitted@1.0.0 and operating consumer AssistantChat::bsd_advisor_note adopt SP-278 by name via SP-1350. They filter exactly bsd.advice_emitted, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.advice_emitted@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: true
gui_classification_reason: Defines existing advisor-note presentation data without adding a control.
depends_on:
- BSD-006
- BSD-009
- BSD-031
- BSD-032
- CV-1350
- SP-1350
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.advice_emitted
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1351 - bsd.assignment_paused prepared event owner

```yaml
plan_unit_id: BSD-1351
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.assignment_paused, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/assignment_paused; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1351 binds the closed payload/identity and SP-1351 binds proposed Storage values. Reuse BSD-012, BSD-016, BSD-033, BSD-035 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_assignment_pause owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/assignment_paused, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1351. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records an actual user or safety pause of the exact assignment; quota pause remains its distinct owner state and cannot be mislabeled user/safety. The admitted owner transition changes a non-stopped, not-already-paused assignment to paused and stops queuing reviews. user requires the actual accepted pause command; safety requires the second consecutive quarantined turn under BSD-012. Held findings and closures persist. A live review callback remains subject to the current pause/epoch fence; no delivery or cursor advance bypasses it. Repeating an unchanged paused result emits nothing. The primary continues unchanged.
  10 consumers/checkpoints: projector.bsd.assignment_paused@1.0.0, reader.bsd.assignment_paused@1.0.0 and operating consumer AssistantContext::bsd_pause_projection adopt SP-278 by name via SP-1351. They filter exactly bsd.assignment_paused, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.assignment_paused@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-012
- BSD-016
- BSD-033
- BSD-035
- CV-1351
- SP-1351
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.assignment_paused
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1352 - bsd.assignment_resumed prepared event owner

```yaml
plan_unit_id: BSD-1352
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.assignment_resumed, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/assignment_resumed; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1352 binds the closed payload/identity and SP-1352 binds proposed Storage values. Reuse BSD-012, BSD-033, BSD-035 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_assignment_resume owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/assignment_resumed, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1352. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records acceptance of the existing explicit Resume advisor action for a paused assignment at its actual current epoch. An actual accepted cmd.bsd.assignment.resume consumes a paused assignment at the current epoch, clears pause_cause, and restores review eligibility from its retained cursor. The event records that eligibility; it does not invent an idle/queued result ahead of the owner resolver, retry a dropped batch twice, bypass a terminal quarantine pause, or resume/restart/wake the primary. Already resumed and stale-epoch requests create no new transition.
  10 consumers/checkpoints: projector.bsd.assignment_resumed@1.0.0, reader.bsd.assignment_resumed@1.0.0 and operating consumer AssistantContext::bsd_resume_projection adopt SP-278 by name via SP-1352. They filter exactly bsd.assignment_resumed, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.assignment_resumed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-012
- BSD-033
- BSD-035
- CV-1352
- SP-1352
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.assignment_resumed
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1353 - bsd.assignment_started prepared event owner

```yaml
plan_unit_id: BSD-1353
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.assignment_started, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/assignment_started; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1353 binds the closed payload/identity and SP-1353 binds proposed Storage values. Reuse BSD-002, BSD-004, BSD-014, BSD-016, BSD-017 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_assignment_start owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/assignment_started, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1353. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records creation of the one advisor assignment for the actual primary run and stage under a frozen effective Auto or On binding. The actual primary-run/stage owner supplies the frozen binding and requested/effective route snapshot; uniqueness is (project_id, primary_run_id, stage_id) for that binding activation, including double dispatch. effective_mode preserves the resolved owner vocabulary exactly: Auto or On; lowercase off|auto|on and inherit belong to stage overrides and are never copied or silently converted into this field. An Off resolution creates no assignment, no advisor context and no provider attempt. Enablement mid-run seeds the cursor to the actual current generation. The tool profile is the fixed BSD read-only grant, including BSD-011/DL-181 terminal exclusions; Persona never raises authority. An unresolved model or Persona remains inactive and creates no fabricated serving identity.
  10 consumers/checkpoints: projector.bsd.assignment_started@1.0.0, reader.bsd.assignment_started@1.0.0 and operating consumer AssistantContext::bsd_assignment_projection adopt SP-278 by name via SP-1353. They filter exactly bsd.assignment_started, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.assignment_started@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-002
- BSD-004
- BSD-014
- BSD-016
- BSD-017
- CV-1353
- SP-1353
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.assignment_started
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1354 - bsd.assignment_stopped prepared event owner

```yaml
plan_unit_id: BSD-1354
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.assignment_stopped, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/assignment_stopped; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1354 binds the closed payload/identity and SP-1354 binds proposed Storage values. Reuse BSD-013, BSD-014, BSD-020 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_assignment_stop owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/assignment_stopped, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1354. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records the actual terminal stop of one advisor assignment, preserving its final epoch/cursor and the original stop cause. The accepted assignment-stop source or primary lifecycle ending source transitions the actual nonterminal assignment to stopped once. Stop cancels future BSD eligibility and releases its catch-up waiters; it retains held and closed history under their own custody. Callbacks from the stopped assignment cannot advance its cursor, emit advice, or reopen it. Later work gets the actual owner-created assignment identity; replay never silently resumes or restarts this assignment or the primary.
  10 consumers/checkpoints: projector.bsd.assignment_stopped@1.0.0, reader.bsd.assignment_stopped@1.0.0 and operating consumer AssistantContext::bsd_stopped_projection adopt SP-278 by name via SP-1354. They filter exactly bsd.assignment_stopped, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.assignment_stopped@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-013
- BSD-014
- BSD-020
- CV-1354
- SP-1354
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.assignment_stopped
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1355 - bsd.finding_cleared prepared event owner

```yaml
plan_unit_id: BSD-1355
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.finding_cleared, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/finding_cleared; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1355 binds the closed payload/identity and SP-1355 binds proposed Storage values. Reuse BSD-006, BSD-008, BSD-014 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_finding_clear owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/finding_cleared, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1355. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records that the advisor did not restate the held finding when reviewing newer state, or that primary-epoch replacement closes its old delivery eligibility. reconfirmation_silence requires an actual completed newer review whose supplied held-finding preamble contains this exact key and whose result omits it. Silence from a failed, timed-out, missing or old-epoch callback is not clearance. epoch_replaced is an owner replacement-control path, not a provider callback: it binds the old held finding and original epoch to the authentic current replacement control. It consumes that control and closes old eligibility with closed_reason=epoch_replaced, retaining history; an advisor-only self-compaction is not primary replacement. No note is delivered and no newer finding is cleared. A current stale callback is refused; historical inspection still accepts an authentic previously valid clearance.
  10 consumers/checkpoints: projector.bsd.finding_cleared@1.0.0, reader.bsd.finding_cleared@1.0.0 and operating consumer AssistantContext::bsd_finding_projection adopt SP-278 by name via SP-1355. They filter exactly bsd.finding_cleared, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.finding_cleared@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-006
- BSD-008
- BSD-014
- CV-1355
- SP-1355
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.finding_cleared
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1356 - bsd.finding_held prepared event owner

```yaml
plan_unit_id: BSD-1356
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.finding_held, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/finding_held; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1356 binds the closed payload/identity and SP-1356 binds proposed Storage values. Reuse BSD-006, BSD-008, BSD-014 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_finding_hold owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/finding_held, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1356. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records persistence outside the private transcript of a newly held asynchronous concern/critical, or a terminal-boundary nit requiring a later check. asynchronous_high_severity requires concern or critical from a non-frozen asynchronous review; terminal_nit requires nit at a terminal boundary. Persist the exact finding at held before exposing its count, without presentation_weight or transcript advice. Store outside the advisor transcript so self-compaction cannot erase it. The next eligible newer review receives the exact held key in its preamble. A reset preserves history but conveys no cross-primary-epoch delivery capability. A frozen synchronous review may deliver via its distinct owner rule, not claim that exception here.
  10 consumers/checkpoints: projector.bsd.finding_held@1.0.0, reader.bsd.finding_held@1.0.0 and operating consumer AssistantContext::bsd_held_projection adopt SP-278 by name via SP-1356. They filter exactly bsd.finding_held, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.finding_held@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-006
- BSD-008
- BSD-014
- CV-1356
- SP-1356
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.finding_held
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1357 - bsd.finding_reconfirmed prepared event owner

```yaml
plan_unit_id: BSD-1357
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.finding_reconfirmed, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/finding_reconfirmed; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1357 binds the closed payload/identity and SP-1357 binds proposed Storage values. Reuse BSD-006, BSD-008, BSD-031 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_finding_reconfirmation owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/finding_reconfirmed, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1357. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records the advisor explicitly re-raising the exact held finding against newer primary state with current evidence, before its distinct advice delivery event. The completed review includes this exact held key in its preamble and explicitly re-raises it against a newer current generation with current evidence. Reconfirmation increments the original count exactly once and keeps the finding identity; evidence-supported escalation is allowed, downgrade to bypass hold is not. The resulting finding is eligible for delivery under BSD-006 and has the owner emitted state; this event records the check, while bsd.advice_emitted records actual eligible-boundary delivery. No key laundering, historical replay, or reset counts as a new reconfirmation.
  10 consumers/checkpoints: projector.bsd.finding_reconfirmed@1.0.0, reader.bsd.finding_reconfirmed@1.0.0 and operating consumer AssistantContext::bsd_reconfirmation_projection adopt SP-278 by name via SP-1357. They filter exactly bsd.finding_reconfirmed, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.finding_reconfirmed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-006
- BSD-008
- BSD-031
- CV-1357
- SP-1357
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.finding_reconfirmed
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1358 - bsd.finding_suppressed prepared event owner

```yaml
plan_unit_id: BSD-1358
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.finding_suppressed, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/finding_suppressed; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1358 binds the closed payload/identity and SP-1358 binds proposed Storage values. Reuse BSD-008, BSD-009 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_finding_suppression owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/finding_suppressed, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1358. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records only an actual duplicate_suppressed or content_free_suppressed finding decision; cooldown changes routing and is never a suppression reason. A duplicate has the unchanged key/evidence and same or lower severity; an evidence-supported escalation remains eligible and cannot be suppressed by this reason. A content-free result has no concrete reason and consumes no per-review accepted-note budget. Durable closures survive restart and advisor reset. A genuinely changed evidence fingerprint may reopen as recorded owner history; re-reading a closure cannot. Suppression produces no transcript noise, no success review, and no primary gate change. The advisory cooldown only routes later concerns as asides; it never discards a finding.
  10 consumers/checkpoints: projector.bsd.finding_suppressed@1.0.0, reader.bsd.finding_suppressed@1.0.0 and operating consumer Usage::bsd_suppression_counters adopt SP-278 by name via SP-1358. They filter exactly bsd.finding_suppressed, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.finding_suppressed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-008
- BSD-009
- CV-1358
- SP-1358
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.finding_suppressed
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1359 - bsd.output_quarantined prepared event owner

```yaml
plan_unit_id: BSD-1359
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.output_quarantined, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/output_quarantined; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1359 binds the closed payload/identity and SP-1359 binds proposed Storage values. Reuse BSD-011, BSD-012, BSD-014 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_output_quarantine owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/output_quarantined, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1359. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records quarantine of a whole invalid advisor turn before any dispatch, with the existing reason and bounded reset/pause decision. Quarantine excludes the entire affected turn, including advice inside it, before any forbidden tool/primary dispatch. The payload_hash is verified from the original owner-held output; the event carries only its digest and a redacted access-checked reference, never raw output or credentials. The first consecutive quarantine performs one silent re-prime with the latest pending input. The second records pause_bsd, drops the affected batch, pauses the assignment with pause_cause=safety and issues one deduplicated host warning. A successful review resets the counter. No unbounded re-prime, transcript rendering of raw output, terminal read grant, or primary control is added.
  10 consumers/checkpoints: projector.bsd.output_quarantined@1.0.0, reader.bsd.output_quarantined@1.0.0 and operating consumer AssistantContext::bsd_quarantine_projection adopt SP-278 by name via SP-1359. They filter exactly bsd.output_quarantined, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.output_quarantined@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-011
- BSD-012
- BSD-014
- CV-1359
- SP-1359
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.output_quarantined
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1360 - bsd.policy_changed prepared event owner

```yaml
plan_unit_id: BSD-1360
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.policy_changed, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/policy_changed; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1360 binds the closed payload/identity and SP-1360 binds proposed Storage values. Reuse BSD-002, BSD-017, BSD-020, BSD-029 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_policy_revision owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/policy_changed, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1360. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-AUTHORITY-INDEFINITE, policy_version: 1.0.0}. DL-453 item 1.a (Back Seat Driver, Project editions only) assigns the saved project BSDPolicy revision history to RP-AUTHORITY-INDEFINITE@1.0.0 (Plans/storage-plan.md:17638,17642 at main f8b2098608): no age or count expiry and no new count allowance; the history stays inspectable subject to current access and explicit Delete Puppet Master project data (Remove project from list does not delete it); finite disk budgets still apply and refuse new records under pressure rather than evicting protected history. RP-CONFIG-CURRENT still governs the current configuration value, not this event history. Never infer approval/receipt authority from the companion operation receipt. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records an accepted change to the project BSDPolicy revision; it is not a duplicate Settings preference write or a review-start event. The existing cmd.bsd.set or cmd.bsd.configure accepted result supplies an expected-revision-checked actual change and the committed policy revision. Only the canonical safety.approvals.bsd-* preferences are Settings truth; this is the operational policy revision and must not write aliases or a second settings store. A no-op has no event. Explicit Off remains Off on import. New defaults affect the next frozen binding; explicit mid-run reconfiguration creates a new attributable binding revision and applies epoch fencing, never rewrites prior reviews. Invalid upward tool grants are dropped with the existing warning and never granted. No assignment/run/epoch is fabricated for a project policy edit.
  10 consumers/checkpoints: projector.bsd.policy_changed@1.0.0, reader.bsd.policy_changed@1.0.0 and operating consumer Settings::bsd_policy_projection adopt SP-278 by name via SP-1360. They filter exactly bsd.policy_changed, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.policy_changed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-002
- BSD-017
- BSD-020
- BSD-029
- CV-1360
- SP-1360
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.policy_changed
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-AUTHORITY-INDEFINITE
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1361 - bsd.review_failed prepared event owner

```yaml
plan_unit_id: BSD-1361
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.review_failed, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/review_failed; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1361 binds the closed payload/identity and SP-1361 binds proposed Storage values. Reuse BSD-004, BSD-013, BSD-014 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_review_failure owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/review_failed, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1361. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records a terminal failed advisor review from its actual failed route/provider/input result; it never records silent-clean success. The original actual review cycle and current callback epoch select one terminal failed result. input_does_not_fit follows one fresh-context replay that still overflowed; other retriable failures remain bounded under the owner policy and drop the exhausted batch. Known failure releases catch-up waiters. A failure does not clear a held key, deliver advice, charge fabricated zero Usage, restart/retry/block/fail the primary, or satisfy/fail a required review role. A user retry is one new review-cycle identity; replaying this failure starts none. A timed_out or quarantined source selects its own distinct event instead.
  10 consumers/checkpoints: projector.bsd.review_failed@1.0.0, reader.bsd.review_failed@1.0.0 and operating consumer Usage::bsd_failure_attribution adopt SP-278 by name via SP-1361. They filter exactly bsd.review_failed, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.review_failed@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-004
- BSD-013
- BSD-014
- CV-1361
- SP-1361
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.review_failed
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1362 - bsd.review_started prepared event owner

```yaml
plan_unit_id: BSD-1362
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.review_started, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/review_started; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1362 binds the closed payload/identity and SP-1362 binds proposed Storage values. Reuse BSD-003, BSD-004, BSD-005, BSD-016 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_review_start owns this transition. The exact source is the accepted pre-dispatch review admission, identified by the actual owner-issued review_admission_id captured with review_cycle_id before provider work; a provider result or terminal review record is not a start source. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits SP-1365 source_review_start with the closed pm.bsd.review_start.v1 admission facts and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before publishing the completed start operation and reviewing head; complete here means receipt-settled start, never a review outcome. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/review_started, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1362. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records the real start of a newly admitted advisor review against the exact assignment epoch, primary generation and bounded input manifest. The actual review admission checks frozen effective mode, trigger, bounded material delta, quota, cost/stage limits and Shared Integration Runtime resources before provider work. Off, no trigger, paused, no material delta and every other owner no_call_* result creates no provider start and cannot be presented as review_started. review_start_ref resolves the immutable admission wrapper, and source_state_ref selects that same start wrapper. No result, silent placeholder, null outcome, latency or completed-cycle body is required or written before dispatch. Bind the genuine redaction receipt, exact current generation and delta since the cursor, stable prefix and held-key preamble. A recorded frozen boundary must correspond to an actual synchronous primary freeze. Only when an actual terminal outcome exists does the unchanged pm.bsd.review_cycle.v1 body get its source_review_cycle wrapper, whose review_start_ref joins this start and whose cycle, assignment, trigger, primary_generation, input_manifest_ref and frozen_boundary match the immutable start. usage_attempt_ref and latency/result then bind actual available outcome facts; missing attribution remains unknown. Outcome settlement never rewrites or remints the start. Failure to append never authorizes a provider call; the primary still follows its independently owned behavior.
  10 consumers/checkpoints: projector.bsd.review_started@1.0.0, reader.bsd.review_started@1.0.0 and operating consumer AssistantContext::bsd_review_projection adopt SP-278 by name via SP-1362. They filter exactly bsd.review_started, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.review_started@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-003
- BSD-004
- BSD-005
- BSD-016
- CV-1362
- SP-1362
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.review_started
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1363 - bsd.review_timed_out prepared event owner

```yaml
plan_unit_id: BSD-1363
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.review_timed_out, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/review_timed_out; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1363 binds the closed payload/identity and SP-1363 binds proposed Storage values. Reuse BSD-010, BSD-013, BSD-014 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_review_timeout owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/review_timed_out, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1363. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-RUNTIME-365D, policy_version: 1.0.0}. This exact family belongs to the actual primary_run_id from its assignment (BSD section 16); its recorded run completion starts the 365-day clock, with 1,000,000/run and 5,000,000/project and linked successor compaction. A nonterminal/missing completion never fabricates an anchor. This is Storage Case L-3's Runtime/run/node/attempt class, not an extension of Card-1 G13's five computer-use names. Holds, latest-25-run/recovery/live-reference/backup protection and owner deletion rules still override expiry; replay/retry/restore never restart the clock. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records the actual advisor-review deadline expiring, distinct from an optional primary catch-up waiter expiring. The actual deadline owner reports expiry for the current review_cycle_id and epoch before any accepted terminal result, so that cycle becomes timed_out exactly once. The event records the owner deadline reference and does not choose a new timeout duration. A catch-up wait timing out or the user choosing Don't wait releases the primary but leaves the advisor reviewing; neither alone is review_timed_out. This timeout releases its actual catch-up waiters, preserves held/closed history, and leaves the primary result unchanged. A late callback is fenced from this terminal cycle; explicit retry creates one new cycle and cannot reopen this outcome.
  10 consumers/checkpoints: projector.bsd.review_timed_out@1.0.0, reader.bsd.review_timed_out@1.0.0 and operating consumer Usage::bsd_timeout_attribution adopt SP-278 by name via SP-1363. They filter exactly bsd.review_timed_out, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.review_timed_out@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-010
- BSD-013
- BSD-014
- CV-1363
- SP-1363
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.review_timed_out
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-RUNTIME-365D
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```


### BSD-1364 - bsd.workflow_binding_created prepared event owner

```yaml
plan_unit_id: BSD-1364
unit_type: event_contract
status: draft
owner_doc: Plans/Back_Seat_Driver.md
canonical_text: |-
  Newly authored owner contract for bsd.workflow_binding_created, prepared without admission before the 2026-11-18 registration under deck-2 item 9.a A. This exact name is required by section 19/BSD-020 and has no existing alias/admitted event contract in the per-name search recorded in reports/event-authority-20261105/W3D.md.
  1 membership/version: at preparation before the 2026-11-18 registration, registry membership was ABSENT. Proposed 1.0.0 payload is Plans/bsd_event_payloads.schema.json#/$defs/workflow_binding_created; SP-318 and the central registry refuse writers only when the exact current registration is absent or another existing admission check fails.
  2 owner: Back_Seat_Driver is the semantic owner; CV-1364 binds the closed payload/identity and SP-1364 binds proposed Storage values. Reuse BSD-016, BSD-017, BSD-029 rather than sibling definitions.
  3 producer: BackSeatDriverService::commit_workflow_binding_revision owns this transition. The actual command/dispatch/provider/deadline source must be independently authenticated. Admission checks exact family/version, original operation and current owner/epoch/permission/Stop gates before effect. It commits the immutable selected lifecycle source and pending_event operation under owner CAS; body/payload packs are durable before references. Pending source wrappers and operation commit together under the original transition CAS; the owning lifecycle head remains at its prior committed state until original append custody is resolved and the complete operation/head publish together. A failed append cannot expose uncommitted advice or a fabricated success. Once actual admission exists, known BSD failure/quarantine isolation releases waiters through the existing owner path while Storage failure remains disclosed; this event never authorizes withholding the primary past its own bounded catch-up rule. Append the frozen producer input once, adopt SP-286/CV-339 by name including full-value stored v2 original resolution and SP-336/SP-347 durability. This prepared family selects durability_class=barrier because its canonical lifecycle/control transition and recovery result depend on the original receipt; no primary/external action is authorized by it. Expose no successful append result, event-dependent projection or provider dispatch before the genuine first AppendReceipt. Persist complete operation/result with that original receipt before terminal publication. A crash after body but before append resumes the frozen pending event; a crash after append resolves original custody before completing. Prior domain authorization is never inferred from this historical event. Missing registration means no append and existing missing_event_registration; dependent commands remain disabled.
  4 payload: independently closed schema Plans/bsd_event_payloads.schema.json#/$defs/workflow_binding_created, ref-only source bodies, exact tags, no raw protected content.
  5 scope/identity: project_only and exact original source/assignment/binding/run/epoch/generation/actor/account joins are defined independently for this event in CV-1364. Never borrow another family's recipe.
  6 replay/idempotency: same original identity and semantic bytes returns exactly the original result; a different semantic digest conflicts, missing tail-current authoritative dedupe is dedupe_unavailable, and a missing original receipt/body stays unavailable. A current append/retry with projector_replay_only is replay_only_not_appendable. Historical reads/rebuilds do not dispatch a review/tool, charge Usage, insert another transcript note, notify, mutate canonical lifecycle state or create an event.
  7 retention: retention_policy_ref={registry_schema_id: pm.storage_value_registry.v2, policy_id: RP-AUTHORITY-INDEFINITE, policy_version: 1.0.0}. DL-453 item 1.a (Back Seat Driver, Project editions only) assigns the saved frozen workflow-binding revision history to RP-AUTHORITY-INDEFINITE@1.0.0 (Plans/storage-plan.md:17638,17642 at main f8b2098608): no age or count expiry and no new count allowance; the history stays inspectable subject to current access and explicit Delete Puppet Master project data (Remove project from list does not delete it); finite disk budgets still apply and refuse new records under pressure rather than evicting protected history. RP-CONFIG-CURRENT still governs the current configuration value, not this event history. Never infer approval/receipt authority from the companion operation receipt. Operation-receipt custody follows the existing lifetime identity guarantee RP-EVENT-IDENTITY-APPROOT; rebuildable projections/checkpoints use RP-PROJECTION-3GEN and cannot outlive/read a source without verified custody. These technical rows do not extend linked private-transcript/content lifetime.
  8 custody: the original BSD lifecycle source stays canonical under its pending physical family; the proposed operation stores only redacted refs, original identity, semantic commitment and exact first receipt. SP-337 externalizes oversized bodies and every stored value is separately measured at 16 KiB. Storage holds the original first receipt/full-value commitment; coherent backup/restore includes the actual lifecycle source, operation, payload packs, original receipt and controls. Every current read/retry/replay/restore validates original custody and present access/deletion/withdrawal. Raw retained quarantine output and the advisor private transcript are never rendered by the event reader. Deleted bodies stay unavailable; retained metadata is not permission to recreate content.
  9 transitions: Records the accepted initial or explicit replacement revision of the frozen BSD workflow/stage binding; opening or cancelling the configuration modal records no event. The actual cmd.bsd.workflow.configure result or accepted workflow start commits the exact policy revision, operational stage bindings and requested/effective identity once. The single start modal does not reopen at every stage. Explicit reconfiguration produces a new immutable binding revision with previous_binding_ref and the owner epoch reset where active assignments are affected; prior reviews retain their original binding. The ten Settings rows expand through BSD-029's exact operational mapping, not a second stage list. An Off stage creates no assignment. Hidden-stage coverage remains advisory and starts no WorkNode or gate. No primary assignment/run/epoch is fabricated for the binding-configuration event.
  10 consumers/checkpoints: projector.bsd.workflow_binding_created@1.0.0, reader.bsd.workflow_binding_created@1.0.0 and operating consumer PlanningWorkflow::bsd_stage_binding_projection adopt SP-278 by name via SP-1364. They filter exactly bsd.workflow_binding_created, the actual Project partition and exact supported payload/version. A derived projection references the authentic original event/source state; it does not become canonical assignment/finding/policy state. Checkpoint and all changed projection rows advance atomically by exact prior-value CAS after complete scanned-range proof. Persist only the nine-field durable token; the current read transaction supplies redb_snapshot_id transiently. No GUI-local state, matching-row maximum or caller proof flag supplies currentness.
  11 compatibility/withdrawal: There is no earlier admitted BSD event version to migrate or synthesize. The existing completed-review bsd_runtime_record is not this event and never expands into lifecycle history. Genuine future retained 1.0.0 originals remain inspectable under authenticated original admission and recipe after live epoch/config changes, including compatibility-only replay policy; unsupported/missing/substituted custody or withdrawn sources refuse. A writer cutoff first fences new owner operations and drains/resolves previously issued pending inputs, records the exact cutoff under Storage governance, then withdraws the selector. Readers stop on withdrawal, invalidate their publication/checkpoint and rebuild only under an explicitly admitted successor; no fallback aliases, silent migration or fresh effects. Rebuild discards only derived rows, preserves canonical original bytes and reports unavailable expired/lost source rather than claiming empty/success.
  12 oracle plan: ATS-1230 and Plans/bsd_event_oracle_plan.json enumerate this exact family's valid paths and one-defect negatives, and scripts/pm_w3d_bsd_events.py executes them (phase 2 and PNC-019 lane s4d, 2026-11-14). Every refusal is one named single-predicate row of a generated Method B guard table of at most eight rows (scripts/pm_w3d_bsd_table_*.py), proved by the gated scripts/pm_guard_isolation.py; a row no input can refuse first sits alone in its own table with a written proof. Every payload field joins its authentic owner source and every payload reference resolves an owner-held object of its kind, subject and Project; the stored logical body joins the same source. Producer crash cuts, lost-acknowledgement retry, no-effect replay, governed withdrawal, successor rebuild, coherent backup restore and the bound retention policy run as behavioural models whose computed outcomes the rows observe. scripts/pm_w3d_bsd_derivation_mutations.py weakens every derivation clause and counts only an accepted witness as a kill; scripts/pm_w3d_bsd_slot_corpus.py runs the shared number and date-time corpus through every integer and timestamp slot; reports/event-authority-20261105/W3D-plan-coverage.json maps each plan entry to its executed rows and witnesses. This is synthetic oracle evidence: writer admission and registry membership were ABSENT during preparation before the 2026-11-18 registration; native execution remains NOT_RUN.
  Current membership (2026-11-18) — bsd.workflow_binding_created@1.0.0 is individually registered in Plans/event_family_registry.json. Missing-registration refusal applies only if the exact current family/version/scope registration is absent; this registered family is not refused as missing_event_registration or family_not_admitted merely because it was prepared without admission. Append and checkpoint advance still require every existing schema, scope, retention, original-source, receipt, permission and withdrawal check specified here. Registry membership supplies no native execution proof or additional action authority.
gui_related: false
gui_classification_reason: Defines internal event, identity, Storage custody or validation, without changing presentation.
depends_on:
- BSD-016
- BSD-017
- BSD-029
- CV-1364
- SP-1364
unblocks: []
acceptance_criteria:
- Exact family semantics, payload, original-source identity and retry custody are bound.
- No unregistered append, physical admission or native/runtime success is implied.
- Executable oracles with gated guard-isolation proof, strict derivation mutations, the per-slot shared corpus and plan coverage are in place (PNC-019 lane s4d); the preparation evidence alone grants no admission.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- Plans/bsd_event_oracle_plan.json
risk_class: advisory_history_identity_custody_or_replay_drift
reasoning_tier: high
context_scope: event_authority_w3d_phase1
implementation_surfaces:
- Plans/Back_Seat_Driver.md
- Plans/bsd_event_payloads.schema.json
- Plans/bsd_event_storage_contracts.schema.json
- Plans/bsd_event_storage_candidates.json
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- reports/event-authority-20261105/W3D.md
- Deck-2 item 9.a A (answer record 2026-11-05; DL-450 application pending)
preserved_exact_tokens:
- bsd.workflow_binding_created
- ABSENT
- SP-286
- CV-339
- SP-278
- RP-AUTHORITY-INDEFINITE
negative_constraints:
- Preparation alone cannot append a registry family, admit an event, enable BSD commands or supply runtime evidence.
- Do not define a local number/timestamp implementation or guard-isolation proof engine.
owner_hints:
- Plans/Back_Seat_Driver.md
```
