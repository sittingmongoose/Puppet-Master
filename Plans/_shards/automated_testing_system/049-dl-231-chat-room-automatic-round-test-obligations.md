# Shard 049: DL-231 Chat Room automatic round test obligations

Source: `Plans/Automated_Testing_System.md`

Source lines: L6778-L7603

Source SHA256: `c3ab2461defc42d8b1bba9901fa0e3380f4dce944ddbb820516fd3e7f91f2eea`

---

## DL-231 Chat Room automatic round test obligations

| Case | Required proof |
|---|---|
| Start and initial Grill Me | Start begins round 1 with no Ask Everyone or Next Round click. With Grill Me on, no participant turn starts before the current What we agreed Confirm; round 1 starts automatically after it. A Wonderer never delays the round. |
| Automatic rounds | With pause_between_rounds false or absent, completing a round creates no pacing wait. Run every eligible later round without a click under the same moderated, round_robin or free_discussion policy and its deterministic recorded participant order, until the configured limit or stop condition. Existing permission, needs-you and Grill Me gates remain in force, including every later session's current Confirm; only dependent work waits, and eligible round progression continues automatically once the gate clears. No automatic start dispatches cmd.chat_room.next_round or any other command. |
| Mid-run Grill Me and later Confirm | Enable Grill Me during round 2. Running work continues and the session starts at the next round boundary. Only the round or step consuming its answers waits for its current What we agreed Confirm. A later session needs a fresh Confirm; an earlier session's Confirm cannot release its dependent work. Eligible round progression resumes automatically after each current Confirm without a Next Round click when pause_between_rounds is off. |
| Ordinary needs-you gates | With Grill Me off and pause_between_rounds false, raise an ordinary user-decision question and a permission request. Only dependent work waits for the answer or approval; clearing the gate resumes eligible round progression automatically. Questions, approvals and failures keep the needs dock tone even between numbered rounds. |
| Pausing between rounds | With the switch true, wait after each non-final round, show Round N done as the user's move and offer Next Round, Summarize Now and End discussion. One Next Round starts exactly one round under the unchanged policy. |
| Next Round refusal | Return run_state_invalid with no committed work when the switch is false or absent, a round is running, round 1 has not run, all configured rounds are used, the stop condition is met, the room is paused or terminal, it waits for Grill Me or another user action instead of between rounds, the wait position is unknown, or ask_everyone_once has finished. Exercise both chat_room_card and chat_room_panel. |
| Exhaustion and stop condition | Wait after the final round or an earlier stop condition; never finish automatically. Preserve This room used all its rounds at exhaustion. Add 2 more rounds raises add_rounds through reconfigure and starts the next round immediately; added rounds obey the switch. Summarize Now writes a summary and does not end the room. End discussion completes; Cancel cancels. |
| Pause and Resume | Pause wins over automatic continuation and holds at the next safe turn boundary. Resume continues the round in progress, with later automatic rounds unless the switch is on. No turn is cancelled, duplicated or restarted by a switch change. |
| Messages | A message queued mid-round reaches its addressees exactly once when the next round starts, whether automatically or through Next Round. Send now steers without cancelling a turn; the next speaker reads it first and all later speakers in that round see it. |
| Definition and Settings | New definitions persist a boolean pause_between_rounds. Reject it on Crew, Review or BrainStorm. Existing definitions without it read false. The sheet copies assistant.multi_agent.chat_room.pause_between_rounds, factory false; Save as default uses the Settings transaction and later defaults never alter a committed room. |
| Mid-run on and off | Both card and panel raise set_pause_between_rounds through cmd.collaboration.reconfigure. Under revision/currentness checks, bump the definition revision once and write one system entry. Turning on during a round waits only after it finishes; turning off at a between-round wait starts the next round immediately subject to existing gates. Preserve the turn, reject terminal reconfiguration, fence stale revisions and replay, and allow only one actionable host. |
| One-shot policy | ask_everyone_once asks every participant once and then stops starting turns regardless of the switch; no extra round follows from a between-round control. |
| Dock | Between automatic rounds publish live when no existing user gate or manual pause requires attention. Publish yourmove at the switch-on between-round wait, after the final round or stop condition, while paused, and while any Grill Me session waits for its current Confirm, before round 1 or after mid-run activation before the round needing its answers. Questions, approvals and failures remain needs (ACD-476). Round completion alone creates no user attention. |

Schema validation and explicit fixture-only owner-state joins prove static admission constraints. Automatic progression, dispatch counts, transcript writes, actual Settings/storage behavior, UI/dock rendering, provider work, races and recovery remain future runtime obligations. A passing fixture gate is no native implementation proof.

### ATS-079 - Chat Room Automatic Rounds And Pause Boundary Obligations

```yaml
plan_unit_id: ATS-079
unit_type: validation_criterion
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  DL-231 and CWR-044 require the test rows above for Start, initial and later Grill Me Confirm,
  ordinary needs-you and permission gates, automatic rounds,
  pausing between rounds, Next Round refusal, exhaustion, stop conditions, Pause/Resume, messages,
  definition/Settings defaults, mid-run switching, ask_everyone_once and ACD-476's dock. Static
  positives cover boolean pause_between_rounds, a missing legacy field, on/off
  set_pause_between_rounds requests from chat_room_card and chat_room_panel, and the existing
  reconfigure results. ParticipantActivity positives express a mid-run Grill Me Confirm and an
  ordinary needs-you question through existing decision_ref fields; they prove shape only.
  Negatives reject non-booleans, the field on other kinds, malformed changes,
  non-Chat Room switching and cmd.chat_room.next_round outside the switch-on between-round wait.
  Fixture-only owner-state joins prove run_state_invalid for switch false or absent, a running
  round, before round 1, exhausted rounds, met stop conditions, paused/terminal state, other or
  unknown user waits and one-shot completion; these context projections are not new durable records or request fields. Native
  acceptance must prove automatic round starts dispatch no command, unchanged deterministic turn
  order, exactly one user-started round, one revision and system entry per switch, boundary
  activation without cancelled work, immediate continuation when switched off at the between-round
  wait, one actionable host, exact-once message delivery, manual pause precedence, nonterminal
  exhaustion and correct needs and live/yourmove dock tones. Only work consuming a gated answer
  waits; each later Grill Me session requires its own current Confirm, and eligible rounds resume
  automatically after an existing permission, needs-you or Confirm gate clears. Replay, stale
  currentness, denial and restart must not duplicate turns, system entries or messages. Passing static schema and fixture joins
  establishes none of these native protocol, dispatch, persistence, provider or visual facts.
gui_related: true
gui_classification_reason: Covers the setup check, run switch, round controls and live/yourmove dock presentation.
depends_on: [CWR-024, CWR-031, CWR-044, ACD-476, ATS-062, UCC-207, WM-095, CV-364]
unblocks: []
acceptance_criteria:
  - Every schema positive passes its selected definition and aggregate root; every negative fails its named shape or fixture-join invariant.
  - All thirteen CWR-044 acceptance criteria have explicit test rows, including no command dispatch for automatic starts.
  - Mid-run Grill Me activation and every later session require a fresh current Confirm for dependent work; clearing it resumes eligible automatic progression.
  - Ordinary needs-you questions and permission requests still gate dependent work with Grill Me off and no pacing pause; clearing them resumes eligible automatic progression, and questions, approvals and failures remain needs.
  - Defaults, mid-run switching, message timing and dock attention obey the same owner boundary.
  - Static fixture success claims no native protocol, UI, persistence or recovery proof.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-new-contracts
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
risk_class: chat_room_round_boundary_coverage
reasoning_tier: standard
context_scope: chat_room_rounds_companions
implementation_surfaces:
  - Plans/Automated_Testing_System.md
  - Plans/collaborative_workflows_contract_fixtures.json
  - scripts/pm-new-contracts-verify.py
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-231
  - Plans/Collaborative_Workflows.md#CWR-044
preserved_exact_tokens:
  - pause_between_rounds
  - set_pause_between_rounds
  - cmd.chat_room.next_round
  - run_state_invalid
  - chat_room_card
  - chat_room_panel
  - ask_everyone_once
  - live/yourmove
negative_constraints:
  - Do not call fixture-only owner-state joins runtime or storage proof.
  - Do not treat automatic round starts as user commands.
owner_hints:
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-231, ContractName:Plans/Collaborative_Workflows.md#CWR-044, ContractName:Plans/assistant-chat-design.md#ACD-476, ContractName:Plans/UI_Command_Catalog.md#UCC-207, ContractName:Plans/Wiring_Matrix.md#WM-095, ContractName:Plans/Contracts_V0.md#CV-364


Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.

### ATS-080 - Settings Layering Copy Readiness And Model Selection Acceptance

```yaml
plan_unit_id: ATS-080
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: 'Acceptance checks every live inventory row against SSYS-059''s reviewed classification, offered-level/key/combine/atomic/not_offered
  contract and the actual census. Seven approved additions use their final canonical IDs in Plans/settings_inventory.json;
  1010 is only the starting count, 12 categories and 38 managers remain. Test host paths versus Project-relative
  paths, no Computer+Device combination, declared scalar careful_order versus per_item maps, custom profile
  fallback, Computer ceilings, Managed limits, atomic theme_pair and Reduce motion plus OS. An Everywhere default
  may be loosened only where the owners allow it; a Computer safety answer/cap and parent mandatory ceiling
  still hold.


  Test the single writer/home/mirror and per-setting CAS: independent edits succeed, same-setting/stale preview
  fails, offline writes queue nothing, join shows alternatives and supports 30-day Undo, home transfer requires
  old-writer fencing, and same raw IDs from different key domains never collide. Stale indexes disclose as-of
  rather than fabricating Varies. No credential/content leakage in mirrors/index/history/events/exports. Q5
  keeps general.interaction.thread-archive-days zero as non-offered compatibility only, never an auto-archive
  offer. Goal worker/verifier rows are retired under Models §2 and GRS-049, not pending independent defaults.
  The five already missing branching.plan/deep-plan subgroup declarations are reported as a pre-existing census
  defect, not repaired by inventing another category or silently changing the denominator. Human origin edits,
  agent narrowest/mode handling and protected Always/source acceptance remain distinct.


  Detached own_values/effective_values copy tests exact disjoint selectors, owner things/readback/eligible
  compensation, chosen account readiness and no install/trust/keys/paths/live-body transfer. New-registry draft
  rebind/listing and Later/connect-only exclusions use real owner joins. Same-Computer unchosen account never
  reuses sign-in. App auth keeps protected pre-identity and exact Client/Host/return.


  Current model acceptance follows Models §2’s fixed named-source order: explicit run model/depth, scoped owner
  policy, surface/stage default, eligible manually selected account default, This project, Everywhere/factory.
  Persona, command-saved model, Computer defaults, last-used state and provider defaults are not model selection
  sources. Conservative/Standard/Aggressive cannot reorder or omit a current rung. Historical tier-version
  bytes and V2 strategy_tier_allowed codec probes remain historical read compatibility only, never proof of
  current routing. Preserve account/capability/authority clamps and owner merge semantics; no new model router
  or native proof follows.'
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract
  acceptance, not visual implementation.
depends_on:
- DR-084
- DR-085
- DR-089
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact
  Project fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating
  omitted scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions; no new runtime proof
  follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/Settings_System.md
- Plans/Models_System.md
- Plans/Multi-Account.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-080
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
- DL-476; settings batch3 fix round r1, 2026-11-12
preserved_exact_tokens:
- own_values
- effective_values
- theme_pair
- 30-day
- Conservative
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse
  failures by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/Settings_System.md#SSYS-059
- Plans/Settings_System.md#SSYS-060
- Plans/Settings_System.md#SSYS-062
- Plans/Settings_System.md#SSYS-065
- Plans/Models_System.md#MS-099
- Plans/Multi-Account.md#MA-074
compatibility_only_notes:
- Conservative/Standard/Aggressive and the old scoped_owner_ladder_v2 numeric matrix survive only as historical
  codecs; current model sources use Models §2.
```

ContractRef: ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/Settings_System.md#SSYS-060, ContractName:Plans/Settings_System.md#SSYS-062, ContractName:Plans/Settings_System.md#SSYS-065, ContractName:Plans/Models_System.md#MS-099, ContractName:Plans/Multi-Account.md#MA-074


### ATS-081 - Application Workflow Source Custody And Counterpart Limits

```yaml
plan_unit_id: ATS-081
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Static acceptance requires one explicit app/Project scope union and an exhaustive selected-version/adoption manifest for each admitted family. Application means genuine null Project with real Server/thread/Computer/Host/Environment/roots/permission/writer identity; outer/inner scope, reversible partitions and source joins agree. Preserve every original Project schema resource, physical codec/key, semantic/hash/idempotency domain and accepted source byte-for-byte. A nullable field or all-true client booleans is not an app-source proof. Each active source, create/update/cancel/association/append/first receipt/index/read/backup/retention/restore edge adopts the selected app edition or remains explicitly unavailable.

  Test Goal concise body field count, four states, exact objective/currentness, direct Save versus approved proposal, Stop/cancel/continuation/history and non-rebuildable custody. Ordinary Goal/Plan/Crew updates reject null-to-Project binding mutation. Crew and all existing admitted collaboration kinds test real app parent, frozen participants/ceilings, evaluator/configuration, one scoped message board/coordinator and 16 KiB inline/payload-reference policy. Private notebooks/memory never become cross-read content. Plan/Deep Plan tests all six strategies, one current Plan, immutable approved revisions, adherence/To-Dos, Deep ledger/scoped bundle and Build/Crew/Goal/cancel source joins. Assistant bundles do not produce product Plans, NamedPlans, WorkNodes or Orchestrator activation.

  Scheduling tests exact frozen text/attachments/destination and target version/hash/topology, one atomic Build At/window commit, actual Server timers, occurrence idempotency, DST gap/repeat, grace/missed policy, quota unknown reset/consent, offline/restart and final Stop/pause races. App Pause has a real independent epoch and user-only clear; missing custody is unavailable. No fallback Computer, duplicate timer/backlog burst or latest-target substitution.

  Every app family uses one counterpart Server-wide bucket with the same actual limits, holds/retention/backup, including 2,048 restore points and 500 MB default web cache where their owners declare them; no per-chat cap reset or invented Goal/schedule cap. Test app root/tool/provider/To-Do/artifact/Usage/restore/compaction/notebook/memory/browser/terminal isolation. Retired goal.scheduled/goal.degraded/child/progress/replan/stop/verifier writers remain historical-only. goal_run.certified and actual native-v6/v7 Workflow/certified source paths retain their intrinsic Project-bound subjects and exact frozen banks. CV-329/SP-259 owns compaction; CV-334 is historical child-status exclusion and SP-319 is historical terminal-move inspection. App graph status is specified_unimplemented with runtime_enabled:false. Whole-resource source banks keep goal_runtime_contracts.schema.json, goal_body_custody.schema.json and full_thread_runtime_contracts.schema.json byte-exact; facade/send and local-preview successor definitions live in the new application_workflow_contracts.schema.json root, not by adding fields to those frozen files. Passive replay emits no effect, original Project fixtures stay exact and native/runtime certification remains NOT_RUN.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-091
- DR-092
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact Project
  fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating omitted
  scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions;
  no new runtime proof follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Goal_Runtime_System.md
- Plans/Collaborative_Workflows.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Scheduling_and_Quota_Resume.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-081
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- 2,048
- 500 MB
- NOT_RUN
- goal.scheduled
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse failures
  by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/Contracts_V0.md#CV-365
- Plans/Contracts_V0.md#CV-366
- Plans/Contracts_V0.md#CV-368
- Plans/storage-plan.md#SP-349
- Plans/storage-plan.md#SP-351
- Plans/storage-plan.md#SP-352
- Plans/Goal_Runtime_System.md#GRS-086
- Plans/Collaborative_Workflows.md#CWR-045
- Plans/Assistant_Plan_Runtime.md#APR-073
- Plans/Scheduling_and_Quota_Resume.md#SQR-019
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-365, ContractName:Plans/Contracts_V0.md#CV-366, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/storage-plan.md#SP-349, ContractName:Plans/storage-plan.md#SP-351, ContractName:Plans/storage-plan.md#SP-352, ContractName:Plans/Goal_Runtime_System.md#GRS-086, ContractName:Plans/Collaborative_Workflows.md#CWR-045, ContractName:Plans/Assistant_Plan_Runtime.md#APR-073, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-019


### ATS-082 - Every Conversion Family And Cutover Undo Race

```yaml
plan_unit_id: ATS-082
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Acceptance covers both equal conversion choices, new/existing Project, local/cross-Server and Regular/guarded YOLO using the same manifest engine. Require a named destination, current preview and picked files before conversion. Unpicked files stay outside the conversion. Every current NOPROJECT section 7.12 and TOUCHPOINTS-L2 section 8 row has an exact disposition: thread/messages/composer/questions; folder/files/attachments; immutable events/receipts/Usage/payloads; restore/revert/safe points/attention/handoff/Lens; Goal body/control/history/association/continuation; Crew definition/run/participant/transcript/board/lineage; coordination claims/keys/checkpoints; Plan/revisions/PlanRun/adherence/To-Dos/Deep ledger/bundle; schedules/windows/consents/occurrences; Project-only Wizard/PRD/Orchestrator state; native repository/worktree/forge/conflict identity; artifacts/shared refs; live terminal/dev/process/ports; browser/debug/testing; editor/buffers/absolute links; search/log/chat indexes and builder slots; Home/boards/panels/rail/dock/layout; memory/Teach/capsule/notebook/Persona; MCP/skills/plugins/custom commands/provider choices; permission/Always/FileSafe/trust; Server/Home Server/Vault/routes/WS auth/fairness; app/Project Stop/pause/History; backup/deletion/retention/quotas; and each inverse Undo. Goals, Crew, Plans and schedules cannot be marked nothing-to-move.

  Positive cases require explicit statement/current preview/named apply/report/Undo, real new-Project listing before cutover, copy/hash verification before source removal, full destination-owned history, one live writer/index and preserved thread/source lineage. N25 defaults linked new records; a separately admitted rebind needs its complete owner transaction. Test active-task safe-stop/fence, pending approval settlement, exact target/step/To-Do maps and schedule hold/replacement with fresh consent and both stop contexts.

  Inject failure at each copy/check/owner/commit/cutover/index boundary, cross-Server interruption/restart/resume/cancel, stale claim generation, late source writer and timer race. Duplicate apply/replay returns the original result; no repeated remote create, usage charge, source send or dual continuation occurs. Test keep-both/same/different/unsaved conflict, direct-main Advanced versus default separate draft, ambiguous/stale YOLO refusal and fresh destination authority. Undo rejects first new work or seven-day expiry, needs both Computers remotely, removes only eligible unchanged local effects, never remote repo/branch/backup/modified work or independent canonical/audit/shared custody, and never clears Stop. Restoring an old app backup consults lineage and cannot revive the sealed source.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-087
- DR-091
- DR-092
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact Project
  fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating omitted
  scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions;
  no new runtime proof follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/assistant-chat-design.md
- Plans/Project_Sync_and_Backbone.md
- Plans/Goal_Runtime_System.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-082
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- N25
- Undo
- seven-day
- one live writer
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse failures
  by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/assistant-chat-design.md#ACD-510
- Plans/assistant-chat-design.md#ACD-511
- Plans/Project_Sync_and_Backbone.md#PSB-007
- Plans/Goal_Runtime_System.md#GRS-087
- Plans/Assistant_Plan_Runtime.md#APR-074
- Plans/Backup_Restore_System.md#BRS-033
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-510, ContractName:Plans/assistant-chat-design.md#ACD-511, ContractName:Plans/Project_Sync_and_Backbone.md#PSB-007, ContractName:Plans/Goal_Runtime_System.md#GRS-087, ContractName:Plans/Assistant_Plan_Runtime.md#APR-074, ContractName:Plans/Backup_Restore_System.md#BRS-033


### ATS-083 - Mode Grant Read Receiver And Computer Use Authority

```yaml
plan_unit_id: ATS-083
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Positive cases cover Regular actual human approval and admitted YOLO ordinary Git/JJ/package/image/template push/publish/create with no extra ordinary yes, preserving exact target/privacy/currentness/capability and unknown-effect reconciliation. Distinguish human, mode and build_grant receipt/source editions; automation can never serialize as human_confirmed=true. Y1 success needs a current expected-head lease and a verified branch create receipt for this work; foreign/imported/unrelated/main/default/protected branch or lost lease refuses with no force fallback. The ordinary asks for prune, delete, discard, Kubernetes and withdrawing or deleting a published package or release remain without an exact grant.

  Build-grant tests join exact Plan/revision/hash/build, allowed operation/resource selectors, current permission/account/Stop/revocation and verified created-resource UID/generation/receipt. Allow listed CI/deploy/container/publish operations and cleanup of grant-created resources only. Reject named pre-existing/same-name replacement/unlisted child/broad namespace or prune/modified-referenced/unrelated resource cleanup. Agent self-issue/expand/renew, wider children, app/cross-Project borrowed grant, changed Plan/target, restore/revocation and final-dispatch Stop races fail. FileSafe, safe points, source trust/loosening, durable Always, protected input, secrets, paid sign-up and human-only administration remain independent guards. Run-owner Stop and truthful Undo/compensation/No safe Undo use shared work/History.

  App tool approval binds actual thread/run/Computer/tool/target and separate versioned app envelope, never fake node/blocked sequence. Read tests cover all/named/empty/offline/denied/partial/archived-skipped/missing index, source switch revoked during read, source-Computer route, scrubbed exposure/outward provenance and protected Project/PM-data/credential symlink exclusions. Sender/receiver Regular/YOLO pairs retain independent Off/Ask me/mode ceilings, exact approved body, expiry/order and three-round-trip cap. No read or settings.follow grant permits mutation. FileSafe-on listed home reads differ from FileSafe-off/no grant. Computer-use negatives cover absent desktop/DAE/provider namespace/disclosure, wrong app/Host/controller, protected auth and raw-frame persistence; targeted Stop/double-Esc fences only its own controller. N27 requires the exact explicit destination and fresh preview/authority, not a person-only approval click.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-090
- DR-088
- UIW-051
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact Project
  fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating omitted
  scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions;
  no new runtime proof follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/Permissions_System.md
- Plans/Tools.md
- Plans/Run_Modes.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-083
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- human_confirmed=true
- Y1
- No safe Undo
- settings.follow
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse failures
  by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/Permissions_System.md#PS-144
- Plans/Permissions_System.md#PS-145
- Plans/Permissions_System.md#PS-146
- Plans/Permissions_System.md#PS-147
- Plans/Permissions_System.md#PS-148
- Plans/Tools.md#T-185
- Plans/Tools.md#T-186
- Plans/Run_Modes.md#RM-053
```

ContractRef: ContractName:Plans/Permissions_System.md#PS-144, ContractName:Plans/Permissions_System.md#PS-145, ContractName:Plans/Permissions_System.md#PS-146, ContractName:Plans/Permissions_System.md#PS-147, ContractName:Plans/Permissions_System.md#PS-148, ContractName:Plans/Tools.md#T-185, ContractName:Plans/Tools.md#T-186, ContractName:Plans/Run_Modes.md#RM-053


### ATS-084 - Shared Setup Forge Starter Backup And Project Action Acceptance

```yaml
plan_unit_id: ATS-084
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Verify the six ingress ways against the current PJCT-009/PWIZ-037 draft and actual owner joins, all ten offered API profiles plus transport-only generic Git, equal native Git/JJ choices and precommit read/auth versus mutation fences. Preserve nine historical registration kinds, add mounted_existing only through current mount/device proof, and keep online_import/fork_contribute as closed native clone provenance. Every create/fork chain verifies exact reviewed setup/consumer/real reserved identity, tagged remote effect result, local source, Settings rebind and registry receipts. Wrong original digest, fork-as-create, new_local remote receipt, booleans without joins, unknown retry/delete and repeat create refuse. Fresh fenced resume executes only remaining effects; original replay never resumes.

  Read-only inspection covers local/Server/SSH/PM/SMB/NFS/mount, native revision/dirty/remotes/submodules/LFS/hooks and duplicate-copy evidence. Stale/partial/denied never means clean or none; inspection cannot bind origin, snapshot JJ or execute hooks/helpers. remote.add is local config only, rejects unsafe/taken names/credentials/stale leases and never publishes. GH/GHES fork/head/base/upstream and local_reconcile_only sync freeze both repositories/revisions/strategy, while other forges remain typed unsupported for contribution forks. DL-273, GHES host-policy, Dedicated unoffered, TFVC and token deferral stay enforced at entry/resume/activation.

  Test spaces, invalid names, private-most Review, duplicate-copy Open suggestion, team branch default/direct alternative and display-name-only rename with CAS. Starters versus detached Saved setups uses exact content/version/scan/path manifest and no secrets/history/live bodies; other-app import stays unavailable. Source-location repoint and actual content move remain distinct. Backup tests destination before sign-in, exact device/NAS identity across transports, safe test/Use existing, first-policy absent-key CAS/replay, Standard 7/4/6 seed and Advanced counts/time/zone. Archive pauses schedule and keeps last-good without prune; unarchive restores eligibility without run or Stop clear. Full Server app custody/old-restore lineage and Project converted history remain coherent. Remove is list-only and Delete data has its own strong owner. Keep all FO-22, protected return and historical exact fixtures; native provider/media/backup proof remains NOT_RUN.
gui_related: false
gui_classification_reason: This unit defines decision history, vocabulary, owner boundaries or data-contract acceptance,
  not visual implementation.
depends_on:
- DR-085
- DR-086
- DR-089
- DR-090
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact Project
  fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating omitted
  scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions;
  no new runtime proof follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/Project_System.md
- Plans/Planning_Wizard.md
- Plans/Source_Control_System.md
- Plans/Forge_Integrations.md
- Plans/Jujutsu_Integration.md
- Plans/Backup_Restore_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-084
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- mounted_existing
- online_import
- fork_contribute
- Standard
- NOT_RUN
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse failures
  by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/Project_System.md#PJCT-009
- Plans/Project_System.md#PJCT-010
- Plans/Project_System.md#PJCT-011
- Plans/Project_System.md#PJCT-012
- Plans/Planning_Wizard.md#PWIZ-037
- Plans/Source_Control_System.md#SCS-025
- Plans/Forge_Integrations.md#FGI-023
- Plans/Forge_Integrations.md#FGI-024
- Plans/Jujutsu_Integration.md#JJI-023
- Plans/Backup_Restore_System.md#BRS-032
- Plans/Backup_Restore_System.md#BRS-033
```

ContractRef: ContractName:Plans/Project_System.md#PJCT-009, ContractName:Plans/Project_System.md#PJCT-010, ContractName:Plans/Project_System.md#PJCT-011, ContractName:Plans/Project_System.md#PJCT-012, ContractName:Plans/Planning_Wizard.md#PWIZ-037, ContractName:Plans/Source_Control_System.md#SCS-025, ContractName:Plans/Forge_Integrations.md#FGI-023, ContractName:Plans/Forge_Integrations.md#FGI-024, ContractName:Plans/Jujutsu_Integration.md#JJI-023, ContractName:Plans/Backup_Restore_System.md#BRS-032, ContractName:Plans/Backup_Restore_System.md#BRS-033


### ATS-085 - Complete Touch GUI Motion And Truthful Evidence Boundaries

```yaml
plan_unit_id: ATS-085
unit_type: acceptance_gate
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Every command/agent/typed local producer and reverse consumer in UIW-048 through UIW-052 has one exact disposition and a source-extracted touch row. Validate primary/alias/sole-handler/request/result/schema edition, owner/PlanUnit/DRY route, exact scope/state selector/closed disabled reason, permission/currentness, effect/receipt-or-event/no-persist, ObservableWork, persistence, return/focus and meaningful positive/negative cases. Aliases normalize before admission with no peer rows; rejected command spellings and unavailable P11 Import stay inert. Existing Project switch/open-new-tab and continuity/request primaries are amended once. An excluded control cannot conceal an incomplete required behavior.

  Scenario evidence covers all changed Settings rows/panel/managers/copy; Split Projects/New Project and owner recovery; No project/draft/folder/Computer/offline; explicit read coverage/incoming requests; both conversions/report/Undo; app Goal/Crew/Plan/Deep Plan/Build At/Schedule Manager/pause; grant review/live targets/Stop/Undo; and allowed computer-use strip/Stop. Check all ten look variants, effective Reduced Motion, narrow/long-content reflow, accessible labels/reasons, keyboard/pointer equivalence, stale/late returns and stable focus. Keep the one Assistant node, board/rail/menu/hover/overlay/sound/loader owners, all PM7 Glass/FO-22/service-refusal rules and native source/composer capture-return fences. Cached/partial/offline/unknown data never presents healthy/zero/none or completed effects.

  Report exact card/register row → owner unit → companion → command/touch → check/evidence mapping, plus each omitted/not_run/native gap. TCME-007 owns exact subject/configuration/artifact hashes, delivered frames, review findings/repair/replacement and raw/derived distinction. Static schema/semantic fixtures, source checks, browser concept review, native runtime/custody, rendering/motion, actual providers/media/WAN/hardware and assistive technology have separate verdicts. A passing contract or concept never proves native handler/Event Authority/readiness. Run the adopted static contract, Settings, wiring and touch checks against the current owner and companion editions; these checks provide no new runtime proof, and no raw capture, baseline excuse or governance reseal is introduced here.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-040
- DR-041
- UIW-048
- UIW-049
- UIW-050
- UIW-051
- UIW-052
- TCME-007
unblocks: []
acceptance_criteria:
- The owner/companion matrix includes meaningful successful and refusing app/Project joins, with original exact Project
  fixtures unchanged.
- Coverage reports distinguish missing/blocked/not_run and static/concept/native evidence instead of treating omitted
  scenarios as pass.
- Run the adopted static contract checks against the current owner and companion editions;
  no new runtime proof follows from these checks.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-settings-layering-check.py
- scripts/pm-plans-verify.py
- scripts/pm7-build-check.py
- scripts/pm7-canon-check.py
risk_class: missing_scope_semantics_or_false_certification
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/Automated_Testing_System.md
- Plans/UI_Wiring_Rules.md
- Plans/Test_Capture_and_Motion_Evidence.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#ATS-085
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- UIW-048
- UIW-052
- FO-22
- not_run
negative_constraints:
- Do not relax historical codecs, infer native authority from fixtures, write raw captures into canon, excuse failures
  by refreshing a baseline, or reseal governance in this pass.
owner_hints:
- Plans/UI_Wiring_Rules.md#UIW-048
- Plans/UI_Wiring_Rules.md#UIW-052
- Plans/Test_Capture_and_Motion_Evidence.md#TCME-007
- Plans/FinalGUISpec.md#F3-668
- Plans/FinalGUISpec.md#F3-674
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md#UIW-048, ContractName:Plans/UI_Wiring_Rules.md#UIW-052, ContractName:Plans/Test_Capture_and_Motion_Evidence.md#TCME-007, ContractName:Plans/FinalGUISpec.md#F3-668, ContractName:Plans/FinalGUISpec.md#F3-674

### ATS-360 — DO exact-family static and native oracles

```yaml
plan_unit_id: ATS-360
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Each of OSI-680 through OSI-704 independently adopts its exact-family fixture in
  Plans/orchestrator_event_contract_fixtures.json and python3 scripts/pm-orchestrator-event-contracts.py.
  Run its positive payloads for every admitted scope, then individually remove every required field,
  add an unknown field, change schema version, use a foreign scope, zero occurrence, invalid UTC,
  absent Project identity or fabricated application Project. Every negative refuses.
  Identity vectors preserve a retry and distinguish operation, occurrence, Server, thread, run and family.
  OSI-681..683 and OSI-686..704 application vectors decode CV-366's exact application@1 Server and
  original-operation observation component; the incompatible do1 application key refuses. Project
  identity and project~base64url partitions remain exact. Same identity with changed full semantics
  conflicts. OSI-681 tests inline content at 16,384 UTF-8 bytes, oversized ASCII and multibyte text,
  missing/both body representations, closed SP-337 BLAKE3/byte-size/media-type references and secrets.
  Each board family validates both scope editions against its actual coordination_event_records
  member (SP-720..722), preserving all old members and rejecting missing members, source/append
  edition drift, foreign Server/thread/crew/run/operation/message joins and false Run anchors.
  OSI-699 tests a new attempt after failure, blockage and interruption independently, with terminal,
  permission, parent-ceiling, Stop, deadline, resume/reroute/replacement and attempt-counter refusals.
  All twenty-five families have full selected EventRecord@2.0.0 append/retry and joined generic
  checkpoint/read-token vectors. Reject replay_only_not_appendable before append or retry; compare
  each recorded project~ partition with its actual Project encoding. Use the exact EventRecord
  producer-semantic RFC8785 field set, exclude Storage sequence/observed/persisted metadata, return
  the original complete result on equal semantics and reject changed caller semantics without append.
  Run every family's S1..S10 authored failure (each requires exit 1); success-labelled failures reject.
  Enforce the complete inline MessagePack payload budget, exact ASCII/multibyte boundaries and
  valid external SP-337 pack bytes, digest/length/media and bytes/index durability witnesses.
  Missing/forged references, foreign Storage checkpoints, every changed token member, source/index
  mismatch and a nonmatching append's frontier advance refuse. Enforce the phase count predicate,
  retry counter/cause/current-source join, truncation ordering and existing board priority enum on
  the actual selected payload. Validate full closed application originals/input/wrappers for every
  board contract, including missing/foreign fields. Application posts select CV-740/SP-723's complete
  governed V2 message/source/wrapper graph with genuine original headers/body/routing and separate
  accepted-source/stage/semantic/physical commitments; frozen Project/V1 resources remain exact.
  All V1/V2 application board consumers require accepted original pre-publication stages and resolved
  original stage request/result/evidence joins; refuse each refused/not-reached/unknown stage,
  absent request/result/evidence, foreign witness/method/operation and forged accepted-source/physical hash.
  Admission-dependent event append/first receipt stays not_reached until actual admission.
  Every family/scope runs 1.0, -0, 1e0 and 01 number-input refusals, synchronized event/retry controls,
  actual RFC8785 identity/observation preimages and equal-semantic JCS digest checks.
  Apply the shared CV-1100 calls only at current input boundaries before schema, identity, source
  hash and retry comparison: `loads_current_json` at raw ingress, `current_integer` at every schema
  integer slot with its own bounds, and `qualified_jcs` on the producer projection and identity preimage. The fixture loader preserves retained EventRecords, receipts and
  typed source/wrapper values under their original selected codec without rewriting their numbers.
  For every family, file-backed retained originals resolve through the SP-1101 RetainedDispatcher:
  sealed custody authenticates the exact original bytes and selects ea-do-json-v1 or ea-do-rfc8785-v2,
  whose frozen verifier recomputes key/ID and source commitment; the disclosed recipe label and evidence
  are joined against custody, and a coherent forgery of the original's bytes refuses. Recompute with that
  recipe only; unknown or unproven fallback refuses. The shared number corpus runs through the complete
  append and retry routes, CV-1101 profiles are witnessed per payload and Storage timestamp field, and
  `python3 scripts/pm_event_numbers.py --self-test --scope numbers` passes.
  Exercise old 1.0, 1e0 and 1e20 originals, both recipes and compatibility reads through complete main,
  exact original-result recovery/retry bytes, and forged IDs/keys with every Storage observation synced.
  Foreign/unverified recipe evidence, withdrawn readers and invalid current number inputs still refuse.
  Sweep all families for exact types before comparisons: string booleans/numbers, null, arrays and
  nested objects; include payload/schema, producer context, receipt, durability and exit-code boundaries.
  Join each board's declared family/schema/envelope to its unchanged selected complete EventRecord.
  Eagerly resolve every declared selected $ref, including dormant optional branches and actual stored
  compositions, with exact offline URIs and scoped JSON Pointers; unresolved resources/fragments refuse.
  Every family runs retained originally-valid history after live producer state/writer admission changes,
  supported compatibility reads, forged/unproven/foreign originals and exact-family withdrawal/publication
  fences with an unchanged valid generic checkpoint. Current disclosure access/deletion/hold still applies.
  Prove every lane guard by removing it in an isolated in-memory checker, showing its own single-defect
  negatives pass and unrelated negatives still refuse; keep the full guard-removal table in the report.
  Restore all production guards; no bypass flag or weakened production guard is permitted.
  Native obligations remain NOT_RUN per family: race the exact producer predicate with cancellation,
  commit referenced content before append, crash before and after first receipt, resolve full value on
  uncertain acknowledgment, reject same-key changed semantics, replay without its semantic effect,
  reject stale full SP-278 token even on nonmatching append, and fence changed permissions/deletion/hold,
  restore and withdrawn/unsupported editions. Each fixture contract names its own predicate and reader;
  a sibling pass supplies no evidence. Static success grants no admission or native execution proof.
gui_related: false
gui_classification_reason: Contract and source-authority verification.
depends_on: [OSI-680, OSI-681, OSI-682, OSI-683, OSI-684, OSI-685, OSI-686, OSI-687, OSI-688, OSI-689, OSI-690, OSI-691, OSI-692, OSI-693, OSI-694, OSI-695, OSI-696, OSI-697, OSI-698, OSI-699, OSI-700, OSI-701, OSI-702, OSI-703, OSI-704]
unblocks: []
acceptance_criteria:
- Every exact family has positive and negative static cases; native obligations stay NOT_RUN until executed.
validation_surfaces: [python3 scripts/pm-orchestrator-event-contracts.py]
risk_class: event_authority
reasoning_tier: high
context_scope: exact_event_family
implementation_surfaces: [scripts/pm-orchestrator-event-contracts.py]
node_compile_hint: {mode: contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [Plans/Decision_Log.md#DL-045]
preserved_exact_tokens: [NOT_RUN, SP-278, SP-286]
negative_constraints: [No registry admission or native proof follows.]
owner_hints: [Plans/Automated_Testing_System.md]
```


<a id="ATS-335"></a>
### ATS-335 - DG6B per-family oracle obligations

```yaml
plan_unit_id: ATS-335
unit_type: contract
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  DG6B per-family oracle obligations. This is a newly authored owner contract under DL-045, prepared without admission.

  Current selected assignment (2026-11-19): every auth.github.* family this unit covers is individually registered in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2145, Plans/Decision_Log.md#DL-2146, Plans/Decision_Log.md#DL-2147, Plans/Decision_Log.md#DL-2148 and Plans/Decision_Log.md#DL-2149. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
gui_related: false
gui_classification_reason: Defines persisted contract behavior and no visual presentation.
depends_on: [CV-690, SP-670, SP-671]
unblocks: []
acceptance_criteria:
- Exact-family schema and semantic checks pass; no event is emitted before separate admission.
validation_surfaces: [scripts/pm-dg6b-event-contracts.py]
risk_class: event_authority
reasoning_tier: high
context_scope: event_authority_dg6b
source_lineage:
- Plans/Decision_Log.md#DL-045
- reports/event-authority-20261104/DG6B.md
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/dg6b_event_contracts.schema.json]
node_compile_hint: {mode: contract_only, create_worknodes: false}
```

Each following family owns its own cases in Plans/dg6b_event_contract_fixtures.json; scripts/pm-dg6b-event-contracts.py validates schemas, exact-family identity, original retry stability, changed-payload conflict, wrong scope/identity, and poll slow_down cadence. These static models do not execute native producers.

- `auth.github.authenticated`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `auth.github.device_code.issued`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `auth.github.disconnected`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `auth.github.failed`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `auth.github.token.polling`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.hook.blocked`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.hook.error`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.hook.invoked`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.load_failed`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.loaded`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.permission.override`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.tool.collision`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.
- `plugin.tool.registered`: positive closed payload and original-identity retry; negatives raw secret/extension field, missing operation ID, unsupported version, revision zero, raw redaction, malformed UTC, scope substitution, event-ID substitution and changed original payload. Native obligations: real owner effect→append→first receipt→terminal publication; crash at each cut; unavailable original custody; coherent backup/restore; withdrawal and stale-read refusal. All native obligations **NOT_RUN**. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. The `auth.github.authenticated` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `auth.github.device_code.issued` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `auth.github.disconnected` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `auth.github.failed` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `auth.github.token.polling` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.hook.blocked` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.hook.error` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.hook.invoked` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.load_failed` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.loaded` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.permission.override` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.tool.collision` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. The `plugin.tool.registered` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives change only requested_account_ref or effective_account_ref against its authenticated source; the peer stays unchanged and independent Storage bytes match the changed envelope.

For `plugin.hook.blocked` (PLUG-131), ATS-335 also requires positive cases for `pre_tool_invoke`, `pre_attempt_start`, `pre_node_dispatch` and schema/semantic rejection of `post_tool_invoke` and `post_attempt_complete` Block-shaped observations. Such observations never block execution or append this event. The full DG6B checker executes these negatives. Native observation/dispatch proof remains NOT_RUN.


<a id="ATS-336"></a>
### ATS-336 - DG6B Persona exact-family oracle obligations

```yaml
plan_unit_id: ATS-336
unit_type: contract
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  DG6B Persona exact-family oracle obligations. Newly authored exact-family technical contracts under DL-045, prepared without admission;
  existing P-060, UCC-214, CV-365 and canonical runtime identity govern behavior.

  Current selected assignment (2026-11-19): every persona.* family this unit covers is individually registered in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2341, Plans/Decision_Log.md#DL-2342, Plans/Decision_Log.md#DL-2343, Plans/Decision_Log.md#DL-2344, Plans/Decision_Log.md#DL-2345 and Plans/Decision_Log.md#DL-2346. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
gui_related: false
gui_classification_reason: Defines persisted owner contracts, not new visual presentation.
depends_on: [DL-045, SP-672, CV-691]
unblocks: []
acceptance_criteria:
- Exact-family positive and negative oracles pass; admission and retention remain separately gated.
validation_surfaces: [scripts/pm-dg6b-event-contracts.py]
risk_class: event_authority
reasoning_tier: high
context_scope: event_authority_dg6b
source_lineage:
- Plans/Decision_Log.md#DL-045
- reports/event-authority-20261104/DG6B.md
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/dg6b_event_contracts.schema.json]
node_compile_hint: {mode: contract_only, create_worknodes: false}
```

- `persona.created`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. The `persona.created` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.

- `persona.deleted`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. The `persona.deleted` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.

- `persona.exported`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Event writer_current=false refuses independently of source access and definition_writer_current; authorized read-only source export with current event writer passes. The `persona.exported` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.

- `persona.imported`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. The `persona.imported` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.

- `persona.selected`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Coherent frozen-source tier/tier_id and wrong thread/run/node/attempt/actor lineage refuse; metadata-only null and five actual lineage-owner positives pass. The `persona.selected` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.

- `persona.updated`: valid library application and real Project payload/result joins; original-identity retry; exact home/reach/source/revision/readback custody. Negatives: raw body/extension, missing operation, unsupported version, scope/Server/Project/partition substitution, mirrored write, unauthorized source/access, stale original/result, changed semantic bytes, unknown version, withdrawn writer/reader and missing original receipt. Family-specific protected-ID, confirmation, CAS, export/import receipt and frozen selection tests are in the fixture row and full checker. Native owner effect -> result/readback -> append -> first-receipt custody -> terminal publication, each crash cut, coherent backup/restore, withdrawal and deletion/access tests remain NOT_RUN. The full append/retry oracle validates the canonical EventRecord and actual original-source actor/Server/scope/receipt joins; current replay_policy=dedupe_by_idempotency_key, projector_replay_only rejection as replay_only_not_appendable, exact CV-366 application keys (including 4111-character UTF-8 boundary), permitted encoded Project scope, SP-337 16383/16384/16385 byte transport stages and authenticated reference integrity/currentness, trailing-LF identifiers, storage metadata excluded from semantic retry and generic durable-token storage joins. Every negative must fail the full checker with a nonzero exit when inserted as a positive; a success exit cannot certify a refusal. Separate complete append and retained-history negatives isolate each requested/effective account join with authentic matching Storage bytes; protected target IDs cannot be marked unprotected for mutation, and selection uses the owner source enum.
 The `persona.updated` full checker eagerly resolves every $ref/$dynamicRef across all selected schema resources, including unused definitions and unselected branches, before instance validation; any unresolved reference fails. It measures every constructed physical operation in canonical MessagePack, tests inline and closed SP-337 operation-reference recovery, and refuses oversized physical values, missing/corrupt references and authenticated wrong payload/receipt custody. Full logical operation boundaries at 16383/16384/16385 bytes are separately exercised for auth.github.authenticated; all nineteen exercise the byte-stage cutoff and real physical operation values. Frozen-at-write retained-history positives survive changed current live state; forged provenance, missing retention, revoked access, deleted body and withdrawn family/consumer negatives refuse. Each of standing checks 1 through 10 has an independent full-process negative mutation per family; exit 0 never counts as refusal.

### ATS-285 - Debug family independent event oracles

```yaml
plan_unit_id: ATS-285
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: Nine prepared exact families in Plans/debug_investigation_event_fixtures.json have independent closed-payload,
  identity, Project join, replay/idempotency, original-receipt, custody, compatibility and withdrawal oracles in
  scripts/pm-debug-investigation-events.py. DL-428 state_changed covers all six Failed reasons and rejects every
  other failure pairing, separates failed_cleanup, compares original before-state/phase, refuses terminal in-place
  restart and preserves historical opening/new-linked-work semantics. DL-429 instrumentation_state_changed covers
  every approved transition row and each source alternative, all eight legal pairs, whole-lane never-needed proof,
  verified removal including detach, exact visible leftovers/recovery, retry authorization/count/attempt ceiling,
  pending handoff acceptance, retained responsibility on failure, no second unaccepted handoff, no cleaned restart,
  restore/permission/overlap guards and immutable original detail joins. Each current writer/retry refuses projector_replay_only;
  every family has its own missing-field/version/unknown-field, encoded project partition, changed semantic digest,
  native custody/CAS/permission/withdrawal obligations and none_required transient-checkpoint assertion. The pre-existing
  seven contracts and mode-resolution cases retain their prior scope. Eagerly resolve every schema reference, including
  unvisited definitions; malformed references fail the whole checker. Retained original positives ignore current
  live transition state and current-writer replay policy while forged or withdrawn originals refuse. scripts/pm-debug-investigation-standing-checks.py
  promotes each family's bad candidates and rejects successful exits masquerading as failure. Static fixtures use
  projected original facts; they never prove native receipt, proof dereference, payload-pack, writer exclusion,
  recovery, CAS or effects. Those obligations remain authored and NOT_RUN. Number, physical and date-time checks
  call the shared helpers of CV-1100, SP-1100 and CV-1101 (current_integer at every companion-schema integer slot
  with its schema bounds, qualified RFC 8785 identity and producer digests, EVENT_VALUE inline sizes, exact uint64
  Storage metadata, date_time with the EventRecord profile and with CV-253 storage_utc_z), and the shared number
  corpus runs through the complete checker. Every refusal is a named guard-table row proved by the shared guard-isolation
  tool. No local number, date-time or proof helper is introduced.
gui_related: false
gui_classification_reason: Event persistence and reader contract; existing UI behavior remains owned by its surface.
depends_on:
- CV-570
- CV-571
- CV-572
- CV-573
- CV-574
- CV-575
- CV-576
- CV-577
- SP-570
- CV-578
unblocks: []
acceptance_criteria:
- 'Historical preparation snapshot (2026-11-19, received 2bda6aeed0): «Exact family remains unadmitted until its
  own integration landing and all open product cells close».'
- Named positive and negative static oracles pass; native execution is NOT_RUN.
validation_surfaces:
- python3 scripts/pm-debug-investigation-events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_authority_contract
reasoning_tier: high
context_scope: event_authority_debug_20261104
implementation_surfaces:
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- Plans/Contracts_V0.md#CV-123
- reports/event-authority-20261104/DDBG.md
- Plans/Decision_Log.md#DL-428
- Plans/Decision_Log.md#DL-429
preserved_exact_tokens:
- ATS-285
negative_constraints:
- No admission, retention decision, native readiness or governance seal.
```

<a id="collaboration-event-oracles-dl-090-2026-11-04"></a>

Current selected assignment (2026-11-19): debug.investigation.context_item_added@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2283. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.context_item_state_changed@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2284. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.exported@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2285. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.imported@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2286. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.started@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2287. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.target_bound@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2288. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.

Current selected assignment (2026-11-19): debug.investigation.verification_recorded@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2289. Its event history selects RP-OPERATIONAL-2555D@1.0.0; exact original and checkpoint bindings retain their existing Storage assignments. Registry membership supplies no producer adoption or native-installation proof. Missing-registration refusal applies only if the exact current registration is absent.
