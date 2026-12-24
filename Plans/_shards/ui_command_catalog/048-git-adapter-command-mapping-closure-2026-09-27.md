# Shard 048: Git adapter command mapping closure — 2026-09-27

Source: `Plans/UI_Command_Catalog.md`

Source lines: L17147-L17317

Source SHA256: `e9cfb6e884288f20d1d5d26b9b00913f0d0914a95a9a7bddcca9646d335c2e79`

---

## Git adapter command mapping closure — 2026-09-27

The Source Control owner keeps the nineteen backend-neutral primaries closed. The following Git-only commands use `Plans/git_adapter_command_contracts.schema.json` and preserve exact repository, workspace, Git revision, permission, FileSafe, writer-lease, currentness, preview, confirmation, and return context. A disabled command exposes the owner reason; no visible row establishes a native handler. Historical Git-prefixed stash and branch candidates resolve through the existing Source Control primaries shown here.

| Primary | Label | Availability and refusal | Confirmation | Sole future handler |
|---|---|---|---|---|
| `cmd.git.stage` | Stage Files | Git workspace and explicit whole-file `paths[]`; accepts untracked and binary files under FileSafe; stale index, path escape, conflicted/unsafe selection, permission or handler absence disables | none | `handlers::git::stage_files` |
| `cmd.git.unstage` | Unstage Files | Git workspace and explicit indexed whole-file `paths[]`; stale index, path escape, unsafe selection, permission or handler absence disables | none | `handlers::git::unstage_files` |
| `cmd.source_control.remote.update` | Update Remote | Exact selected remote plus separately validated fetch and push URLs; stale configuration, unsafe URL, permission or handler absence disables | none | `handlers::source_control::remote_update` |
| `cmd.source_control.stash.create` | Create Stash | Git dirty tree with exact `include_untracked` and message; stale tree, FileSafe denial, permission or handler absence disables | none | `handlers::source_control::stash_create` |
| `cmd.source_control.stash.apply` | Apply Stash | Exact stash object, current preview and workspace state; conflict/stale preview, FileSafe denial, permission or handler absence disables | current preview | `handlers::source_control::stash_apply` |
| `cmd.source_control.branch.create` | Create Branch | Exact validated branch ref and immutable base commit; name collision, stale base, permission or handler absence disables | none | `handlers::source_control::branch_create` |
| `cmd.source_control.branch.delete` | Delete Branch | Exact branch/head and current destructive preview; protected, checked-out or attached branch, stale head, missing dangerous-action authority or handler absence disables | explicit dangerous action | `handlers::source_control::branch_delete` |
| `cmd.source_control.branch.rename` | Rename Branch | Exact branch and head, and a new name that Git allows and no branch has; protected or moved branch, a worktree another writer holds, permission or handler absence disables | none; the window names each remote that keeps the old name | `handlers::source_control::branch_rename` |
| `cmd.source_control.branch.merge` | Merge Branch | Exact branch and head, exact current branch and current preview; nothing new, no common history, an open merge, uncommitted work in the way, plan files that nobody has answered about (`managed_paths_need_an_answer`), stale preview, permission or handler absence disables. `merge_step` `call_off` ends a merge that stopped at conflicts | current preview; approval for a protected current branch; explicit confirmation to call off | `handlers::source_control::branch_merge` |

The tenth command of the SCS-024 list, `cmd.source_control.stop_tracking_managed_plans`, has its one catalog row under "Addendum — Project planning file commands (2026-12-02)".

`cmd.git.stage_hunks` and `cmd.git.unstage_hunks` keep their hunk-scoped payloads; neither is an alias for a whole-file action. Remote update changes local remote configuration only and does not fetch, publish or grant a credential lease. A branch-create request does not automatically switch the workspace. Every mutation receives an owner-typed result/receipt or typed refusal, with `expected_event_types=[]` pending separate Event Authority admission.

### UCC-167 - Git Adapter Command Mapping And Availability

```yaml
plan_unit_id: UCC-167
unit_type: command_binding
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: >-
  Ten Git-only primaries resolve whole-file staging, local remote configuration, stash create/apply,
  branch create/delete/rename/merge, and stop tracking of managed plan files through the Source Control owner contract. The existing stash and branch-create
  command identities are retained; stage, unstage, remote update and branch delete, rename and merge are distinct primaries.
  Availability is exact Git repository/workspace/currentness/capability/permission state, with FileSafe,
  preview and dangerous-action gates for the relevant effects. Every route remains handler_unavailable
  until native evidence and emits expected_event_types=[].
gui_related: true
gui_classification_reason: Registers visible Source Control actions and exact disabled and confirmation states.
depends_on: [SCS-024, UCC-127]
unblocks: [CS-083, WM-060]
acceptance_criteria:
  - The ten SCS-024 identities each have one catalog row, one owner, sole future handler, typed request/result and production-intent wiring row.
  - Whole-file paths include untracked and binary files and never normalize to hunk commands.
  - Existing stash and branch-create primaries retain their command IDs; historical Git-prefixed spellings are not independently registered.
  - "Rename sends the new name and changes no remote. Merge is sent with its preview, or with call_off and a confirmation. Wrong: a third command that ends a merge, or a merge without a preview."
  - Remote update has no transport side effect and branch deletion fails closed on stale or protected targets.
  - "Stop tracking is offered only while the Source Control status lists managed plan files that Git still tracks. It shows the reviewed paths, asks for its own confirmation and names the reason when it is unavailable."
validation_surfaces: [Plans/git_adapter_command_contracts.schema.json, Plans/git_adapter_command_contract_fixtures.json, Plans/Wiring_Matrix.production.json, scripts/pm_git_adapter_commands.py]
risk_class: wrong_git_target_or_phantom_handler
reasoning_tier: high
context_scope: packet_git_command_mapping
implementation_surfaces: [Plans/UI_Command_Catalog.md, future Git adapter and Source Control panel]
node_compile_hint: {mode: static_command_catalog_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_report:packet-sweep-20260927/cross-contracts/report.md
  - source_report:packet-sweep-20260927/egolite/command_followup.json
  - "Plans/Decision_Log.md#DL-2617"
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 18 and 19 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a branch can be renamed on this computer, and merged into the current one after a preview.'
preserved_exact_tokens: [cmd.git.stage, cmd.git.unstage, cmd.source_control.remote.update, cmd.source_control.stash.create, cmd.source_control.stash.apply, cmd.source_control.branch.create, cmd.source_control.branch.delete, cmd.source_control.branch.rename, cmd.source_control.branch.merge, handler_unavailable, "expected_event_types=[]", cmd.source_control.stop_tracking_managed_plans]
negative_constraints:
  - Do not route whole-file Git staging through hunk commands or through Jujutsu.
  - Do not treat a catalog row, future handler string or planning receipt as runtime proof.
  - Do not infer a repository, remote, branch, stash or selected path from UI focus alone.
owner_boundary_notes:
  - "Registration of cmd.source_control.branch.create, cmd.source_control.stash.apply, cmd.source_control.stash.create: Plans/UI_Command_Catalog.md#UCC-131. This unit refers to that registration and makes no second one."
```

ContractRef: ContractName:Plans/Source_Control_System.md#SCS-024, ContractName:Plans/Commands_System.md#CS-083, ContractName:Plans/Wiring_Matrix.md#WM-060, ContractName:Plans/WorktreeGitImprovement.md#W-096

### Forge review edit and runner read producers

`cmd.forge.review.edit` is the sole primary for a typed title/description patch of an exact provider review at an expected immutable revision. FGI-022 owns currentness, effective authority, remote_side_effect permission, target-bound confirmation and reconciliation guards. `cmd.forge.review.mark_ready` requires `draft=false`; the existing version.open/compare commands supply immutable review diff selection. Runner list and registration preview are FGI-022 owner-local read producers, with typed request/projection or preview/result records; they have no command-palette dispatch ID. Every Forge route remains `handler_unavailable` until native evidence exists.

### Chat busy-send steer command

`cmd.chat.queue.send_now` is the command identity for Send now on a queued composer message (ACD-219, DL-108). `cmd.chat.send` carries `delivery_mode` (`queue` or `steer`), resolved from `general.interaction.queue-behavior` when the composer's switch does not override it.

| Command ID | Label | Description | Preconditions | command_kind |
|------------|-------|-------------|----------------|--------------|
| `cmd.chat.queue.send_now` | Send Queued Message Now | Steers one queued, not-yet-dispatched composer message into the running turn at once, without stopping the answer; other queued messages keep their order. | `queued_message_exists` | `domain_action` |

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Wiring_Matrix.md

### UCC-168 - Chat Busy Send Steer Command And Reused Chat Controls

```yaml
plan_unit_id: UCC-168
unit_type: command_contract
status: accepted
owner_doc: Plans/UI_Command_Catalog.md
canonical_text: 'cmd.chat.queue.send_now steers one queued, not-yet-dispatched message into the running turn
  without stopping the answer and emits chat.message.submitted for that message with delivery_mode steer; it
  never advances the rest of the queue. When the message is no longer queued, send_now returns ChatOwnerCommandResultV2
  outcome rejected, declared under the UCC-056 owner-refusal rule as target_not_found (the entry was removed) or
  precondition_failed with detail already_dispatched (it was already sent); it emits no chat.message.submitted and
  leaves the queue unchanged, and may also return permission_denied (2026-11-28 spec completeness repair).
  cmd.chat.send gains delivery_mode (queue or steer), resolved from general.interaction.queue-behavior
  (default Queue, DL-108) unless the composer''s switch overrides it; a queued send becomes an outbox entry
  that later dispatches through the same handler. The other chat controls of ACD-469 through ACD-475 reuse
  existing identities and add none: Stop is cmd.chat.stop; Edit on a queued entry is cmd.chat.queue.remove
  followed by a local composer restore; Remove is cmd.chat.queue.remove; the header sound mute is cmd.settings.transaction.apply
  on general.interaction.sound-effects; approving or declining a needs-you item is cmd.runtime.approve or cmd.runtime.decline;
  jump-to-latest, working card fold, expand, subject pin and follow-live are local view state (CDRY-013).


  Current projects-refresh contract: The six existing cmd.chat.goal.* mutations, Goal editor, four collaboration
  kinds, participant/message actions and Crew Auto admit explicit app siblings and original exact Project contracts.
  Scope, original accepted source/hash, body/control/Stop, parent/receiver authority, roots, roster/config
  revisions and canonical backup join at final dispatch. Ordinary updates never retarget immutable Goal/Plan/Crew
  bindings. No retired goal.scheduled/degraded/child-state producer or Project Workflow/WorkNode certification
  is revived. App Crew Auto uses an app-thread configuration revision, distinct from a thread override and
  Project configuration; the same evaluator/coordination board remains sole owner. Conversion defaults to linked
  new destination records after safe stop/fence. The exact consumer contract is UCC-218/WM-104 and Plans/projects_refresh_command_bindings.json.
  Historical schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses
  remain as specified; unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Registers the Send now command and maps every other chat control to an existing
  identity.
split_recommended: false
depends_on:
- ACD-219
- ACD-471
- DL-108
- UCC-119
unblocks:
- F3-563
acceptance_criteria:
- cmd.chat.queue.send_now has one handler and a production wiring entry.
- cmd.chat.send accepts delivery_mode queue or steer.
- No new command exists for Edit, the header mute, approvals or view-state controls.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-218; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: chat_command_catalog_gap
reasoning_tier: high
context_scope: chat_composer_commands
implementation_surfaces:
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.production.json
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: chat_composer_command_catalog
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-108
- Plans/assistant-chat-design.md#ACD-219
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- cmd.chat.queue.send_now
- delivery_mode
- cmd.chat.send
- cmd.chat.queue.remove
- cmd.runtime.approve
- cmd.runtime.decline
negative_constraints:
- Do not mint a separate edit, mute or steer command.
- Do not let cmd.chat.queue.send_now stop the running answer or advance the rest of the queue.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_boundary_notes:
  - "Registration of cmd.runtime.approve, cmd.runtime.decline: Plans/UI_Command_Catalog.md#UCC-089. This unit refers to that registration and makes no second one."
  - "Registration of cmd.chat.queue.remove: Plans/UI_Command_Catalog.md#UCC-119. This unit refers to that registration and makes no second one."
owner_hints:
- Plans/UI_Command_Catalog.md
- Plans/assistant-chat-design.md
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-471, ContractName:Plans/Decision_Log.md#DL-108
